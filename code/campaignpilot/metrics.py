"""Cutoff-aware metric reconstruction.

One rule governs everything here: a record is visible only when its
``reported_on`` is on or before the request's ``as_of``. A report published at
the cutoff with a NULL count is *pending*, not zero, and a later settled report
for the same delivery is invisible until its own publication date.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Sequence

from .dataset import Dataset
from .model import (
    Ad,
    AdLimit,
    Delivery,
    OutcomeReport,
    Request,
    Scope,
    SecondaryReport,
)

CONFIRMED = "confirmed"
PENDING = "pending"
UNAVAILABLE = "unavailable"
PARTIAL_WINDOW = "partial_window"
PROJECTED = "projected"


def round2(value: Optional[float]) -> Optional[float]:
    if value is None:
        return None
    return round(value + 0.0, 2)


def latest_visible(reports: Sequence, as_of: str):
    """The most recently published report on or before the cutoff."""
    visible = [r for r in reports if r.reported_on <= as_of]
    if not visible:
        return None
    return max(visible, key=lambda r: (r.reported_on, r.report_id))


@dataclass
class MetricValue:
    name: str
    unit: str
    value: Optional[float]
    status: str

    def to_json(self) -> dict:
        return {
            "name": self.name,
            "unit": self.unit,
            "value": self.value,
            "status": self.status,
        }


@dataclass
class SecondaryValue(MetricValue):
    operator: str = "<="
    limit: Optional[float] = None
    meets_limit: Optional[bool] = None
    numerator: Optional[int] = None
    denominator: Optional[int] = None
    window_days: Optional[int] = None
    settles_on: Optional[str] = None

    def to_json(self) -> dict:
        payload = super().to_json()
        payload.update(
            {
                "operator": self.operator,
                "limit": self.limit,
                "meets_limit": self.meets_limit,
            }
        )
        return payload


@dataclass
class Candidate:
    """One ad variant in one scope, measured at the cutoff."""

    ad: Ad
    scope: Scope
    deliveries: List[Delivery] = field(default_factory=list)
    spend_usd: Optional[float] = None
    qualifying_outcomes: Optional[int] = None
    outcome_status: str = UNAVAILABLE
    funnel: Dict[str, Optional[int]] = field(default_factory=dict)
    primary: Optional[MetricValue] = None
    secondary: Optional[SecondaryValue] = None
    outcome_report_ids: List[str] = field(default_factory=list)
    secondary_report_ids: List[str] = field(default_factory=list)
    pending_outcome_reports: List[OutcomeReport] = field(default_factory=list)
    pending_secondary_reports: List[SecondaryReport] = field(default_factory=list)
    ad_limit: Optional[AdLimit] = None
    cap_usd: float = 0.0
    cap_reason: str = ""
    blocked_reason: Optional[str] = None
    # Forward-projection bookings (requests that reserve a full-budget block)
    reservation_price_usd: Optional[float] = None
    projected_outcomes: Optional[int] = None
    contribution_per_outcome_usd: Optional[float] = None

    @property
    def key(self) -> tuple:
        return (self.ad.ad_id, self.scope.scope_id)

    @property
    def is_fundable(self) -> bool:
        """Settled evidence, inside the secondary limit, and capacity to spend."""
        return (
            self.blocked_reason is None
            and self.primary is not None
            and self.primary.status == CONFIRMED
            and self.primary.value is not None
            and self.secondary is not None
            and self.secondary.meets_limit is True
            and self.cap_usd > 0
        )

    def decision_metrics_json(self) -> dict:
        payload: dict = {
            "ad_variant_id": self.ad.ad_id,
            "scope": {"scope_id": self.scope.scope_id},
        }
        if self.spend_usd is not None:
            payload["spend_usd"] = self.spend_usd
        if self.qualifying_outcomes is not None:
            payload["qualifying_outcomes"] = self.qualifying_outcomes
        payload["primary"] = self.primary.to_json() if self.primary else None
        payload["secondary"] = self.secondary.to_json() if self.secondary else None
        return payload


def _pool_outcomes(
    data: Dataset, deliveries: Sequence[Delivery], event: str, as_of: str
):
    """Pool the qualifying-outcome counts visible at the cutoff."""
    total = 0
    status = UNAVAILABLE
    report_ids: List[str] = []
    pending: List[OutcomeReport] = []
    seen_any = False
    all_pending = True

    for delivery in deliveries:
        reports = [
            r
            for r in data.outcomes_by_delivery.get(delivery.delivery_id, [])
            if r.event == event and r.stage == "outcome"
        ]
        report = latest_visible(reports, as_of)
        if report is None:
            continue
        seen_any = True
        report_ids.append(report.report_id)
        if report.count is None:
            pending.append(report)
        else:
            total += report.count
            all_pending = False

    if not seen_any:
        return None, UNAVAILABLE, report_ids, pending
    if all_pending:
        return None, PENDING, report_ids, pending
    status = PARTIAL_WINDOW if pending else CONFIRMED
    return total, status, report_ids, pending


def _pool_funnel(data: Dataset, deliveries: Sequence[Delivery], as_of: str) -> Dict[str, Optional[int]]:
    funnel: Dict[str, Optional[int]] = {}
    for delivery in deliveries:
        by_event: Dict[str, List[OutcomeReport]] = {}
        for report in data.outcomes_by_delivery.get(delivery.delivery_id, []):
            if report.stage != "funnel":
                continue
            by_event.setdefault(report.event, []).append(report)
        for event, reports in by_event.items():
            report = latest_visible(reports, as_of)
            if report is None:
                continue
            if report.count is None:
                funnel.setdefault(event, None)
            else:
                funnel[event] = (funnel.get(event) or 0) + report.count
    return funnel


def _pool_secondary(
    data: Dataset,
    deliveries: Sequence[Delivery],
    metric: str,
    as_of: str,
    operator: str,
    limit: Optional[float],
) -> SecondaryValue:
    numerator = 0
    denominator = 0
    report_ids: List[str] = []
    pending: List[SecondaryReport] = []
    window_days: Optional[int] = None
    settles_on: Optional[str] = None
    seen_any = False
    settled_any = False

    for delivery in deliveries:
        reports = [
            r
            for r in data.secondary_by_delivery.get(delivery.delivery_id, [])
            if r.metric == metric
        ]
        report = latest_visible(reports, as_of)
        if report is None:
            continue
        seen_any = True
        report_ids.append(report.report_id)
        window_days = report.window_days if window_days is None else window_days
        if report.numerator is None:
            pending.append(report)
            if report.settles_on and (settles_on is None or report.settles_on < settles_on):
                settles_on = report.settles_on
            continue
        settled_any = True
        numerator += report.numerator
        denominator += report.denominator or 0

    value = SecondaryValue(
        name=metric,
        unit="percent",
        value=None,
        status=UNAVAILABLE,
        operator=operator,
        limit=limit,
        meets_limit=None,
        window_days=window_days,
        settles_on=settles_on,
    )
    value.report_ids = report_ids  # type: ignore[attr-defined]
    value.pending_reports = pending  # type: ignore[attr-defined]

    if not seen_any:
        return value
    if not settled_any:
        value.status = PENDING
        return value
    if denominator == 0:
        value.status = UNAVAILABLE
        return value

    value.numerator = numerator
    value.denominator = denominator
    value.value = round2(100.0 * numerator / denominator)
    value.status = PARTIAL_WINDOW if pending else CONFIRMED
    value.meets_limit = check_limit(value.value, operator, limit)
    return value


def check_limit(value: Optional[float], operator: str, limit: Optional[float]) -> Optional[bool]:
    if value is None or limit is None:
        return None
    if operator == "<=":
        return value <= limit
    if operator == ">=":
        return value >= limit
    if operator == "<":
        return value < limit
    if operator == ">":
        return value > limit
    return None


def primary_metric(
    request: Request,
    spend_usd: Optional[float],
    outcomes: Optional[int],
    outcome_status: str,
    value_per_outcome: Optional[float],
) -> MetricValue:
    """Primary metric for the request's objective.

    ``cost_per_outcome``      delivery spend / qualifying outcomes, in USD
    ``net_value``             outcomes * unit value - spend, in USD
    ``max_confirmed_outcomes`` the settled qualifying-outcome count
    """
    objective = request.objective
    if objective == "max_confirmed_outcomes":
        return MetricValue(
            name=objective,
            unit="count",
            value=outcomes if outcome_status in (CONFIRMED, PARTIAL_WINDOW) else None,
            status=outcome_status,
        )

    if objective == "net_value":
        unit_value = value_per_outcome
        if unit_value is None or outcomes is None or spend_usd is None:
            status = outcome_status if outcomes is None else UNAVAILABLE
            return MetricValue(name=objective, unit="USD", value=None, status=status)
        return MetricValue(
            name=objective,
            unit="USD",
            value=round2(outcomes * unit_value - spend_usd),
            status=outcome_status,
        )

    # cost_per_outcome
    if outcomes is None or spend_usd is None:
        return MetricValue(
            name="cost_per_outcome", unit="USD", value=None, status=outcome_status
        )
    if outcomes == 0:
        return MetricValue(
            name="cost_per_outcome", unit="USD", value=None, status=UNAVAILABLE
        )
    return MetricValue(
        name="cost_per_outcome",
        unit="USD",
        value=round2(spend_usd / outcomes),
        status=outcome_status,
    )


def build_candidates(
    data: Dataset,
    request: Request,
    value_per_outcome: Optional[float] = None,
    per_ad_value: Optional[Dict[str, float]] = None,
) -> List[Candidate]:
    """Every ad variant with delivery evidence in this case's client scopes."""
    per_ad_value = per_ad_value or {}
    candidates: List[Candidate] = []

    for scope in data.client_scopes(request.case_id):
        by_ad: Dict[str, List[Delivery]] = {}
        for delivery in data.deliveries_for_scope(scope.scope_id):
            if delivery.delivery_date > request.as_of:
                continue
            by_ad.setdefault(delivery.ad_id, []).append(delivery)

        for ad_id, deliveries in by_ad.items():
            ad = data.ads.get(ad_id)
            if ad is None or ad.campaign_id != request.campaign_id:
                continue

            candidate = Candidate(ad=ad, scope=scope, deliveries=deliveries)
            candidate.spend_usd = round2(sum(d.spend_usd for d in deliveries))

            outcomes, status, report_ids, pending = _pool_outcomes(
                data, deliveries, request.success_event, request.as_of
            )
            candidate.qualifying_outcomes = outcomes
            candidate.outcome_status = status
            candidate.outcome_report_ids = report_ids
            candidate.pending_outcome_reports = pending
            candidate.funnel = _pool_funnel(data, deliveries, request.as_of)

            unit_value = per_ad_value.get(ad_id, value_per_outcome)
            candidate.primary = primary_metric(
                request,
                candidate.spend_usd,
                outcomes,
                status,
                unit_value,
            )

            secondary = _pool_secondary(
                data,
                deliveries,
                request.secondary_metric,
                request.as_of,
                request.secondary_operator,
                request.secondary_limit_pct,
            )
            candidate.secondary = secondary
            candidate.secondary_report_ids = getattr(secondary, "report_ids", [])
            candidate.pending_secondary_reports = getattr(secondary, "pending_reports", [])

            _apply_caps(data, request, candidate)
            candidates.append(candidate)

    return candidates


def _apply_caps(data: Dataset, request: Request, candidate: Candidate) -> None:
    """Spendable room: the tighter of the scope cap and any ad-level limit."""
    scope = candidate.scope
    reasons: List[str] = []

    if not scope.is_eligible:
        candidate.blocked_reason = f"{scope.scope_id} is not an eligible placement for this case."
        candidate.cap_usd = 0.0
        return

    cap = scope.max_spend_usd
    if cap is None:
        cap = float(request.budget_usd)
        reasons.append("no scope cap recorded; bounded by the request budget")
    else:
        reasons.append(f"{scope.scope_id} cap ${_money(cap)}")

    limit = data.limit_for(scope.scope_id, candidate.ad.ad_id, request.as_of)
    candidate.ad_limit = limit
    if limit is not None and limit.max_spend_usd is not None:
        if limit.max_spend_usd < cap:
            reasons.append(f"{limit.limit_id} caps this variant at ${_money(limit.max_spend_usd)}")
        cap = min(cap, limit.max_spend_usd)

    candidate.cap_usd = max(0.0, float(cap))
    candidate.cap_reason = "; ".join(reasons)
    if candidate.cap_usd == 0:
        candidate.blocked_reason = (
            f"No spendable room in {scope.scope_id} for {candidate.ad.ad_id}"
            + (f" ({limit.reason})" if limit is not None and limit.max_spend_usd == 0 else "")
        )


def _money(value: float) -> str:
    return f"{value:,.0f}" if float(value).is_integer() else f"{value:,.2f}"

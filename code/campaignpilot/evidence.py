"""Evidence citation assembly.

Every number that reaches the client is traceable to a supplied record. This
module turns the planner's working set into ``evidence_refs_json`` and into the
compact evidence pack handed to the language model.
"""

from __future__ import annotations

from datetime import date
from typing import Dict, List, Optional

from .dataset import Dataset
from .metrics import CONFIRMED, PENDING, Candidate
from .model import Request
from .planner import Rollout

_MONTHS = [
    "Jan", "Feb", "Mar", "Apr", "May", "Jun",
    "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
]


def pretty_date(iso: Optional[str]) -> str:
    if not iso:
        return "an unstated date"
    try:
        parsed = date.fromisoformat(iso)
    except ValueError:
        return iso
    return f"{_MONTHS[parsed.month - 1]} {parsed.day}"


def money(value: Optional[float]) -> str:
    if value is None:
        return "n/a"
    return f"${value:,.0f}" if float(value).is_integer() else f"${value:,.2f}"


def metric_label(metric: str) -> str:
    return metric.replace("_", " ").replace("seven day", "seven-day").capitalize()


def objective_label(request: Request) -> str:
    event = request.success_event.replace("_", " ")
    if request.objective == "cost_per_outcome":
        return f"Lower cost per {event}"
    if request.objective == "net_value":
        return f"Higher net value per {event}"
    return f"More confirmed {event}"


class EvidenceBuilder:
    """Collects citations in a stable order, without duplicates."""

    def __init__(self, data: Dataset, request: Request):
        self.data = data
        self.request = request
        self._refs: Dict[str, str] = {}
        self._order: List[str] = []

    def add(self, source_id: Optional[str], detail: str) -> None:
        if not source_id or source_id in self._refs:
            return
        self._refs[source_id] = detail
        self._order.append(source_id)

    def to_json(self) -> List[dict]:
        return [{"source_id": sid, "detail": self._refs[sid]} for sid in self._order]

    # ----------------------------------------------------------- collectors

    def add_request(self) -> None:
        self.add(
            self.request.case_id,
            f"{objective_label(self.request)}. The budget is "
            f"{money(self.request.budget_usd)} and the evidence cutoff is "
            f"{pretty_date(self.request.as_of)}.",
        )

    def add_scope(self, candidate_scope) -> None:
        scope = candidate_scope
        place = scope.place_label()
        if scope.is_eligible:
            cap = (
                f" Spend cap {money(scope.max_spend_usd)}."
                if scope.max_spend_usd is not None
                else ""
            )
            self.add(scope.scope_id, f"Eligible placement in {place}.{cap}")
        else:
            self.add(
                scope.scope_id,
                f"{place} placement for the {scope.audience} audience is not "
                f"eligible for this case, so its results cannot support a booking.",
            )

    def add_candidate(self, candidate: Candidate) -> None:
        place = candidate.scope.place_label()

        for report_id in candidate.outcome_report_ids:
            report = self.data.outcome_reports.get(report_id)
            if report is None:
                continue
            if report.count is None:
                detail = (
                    f"{place} qualifying outcome report for {candidate.ad.ad_id} is "
                    f"pending. Expected {pretty_date(report.settles_on)}."
                )
            else:
                detail = f"{place} qualifying outcome report for {candidate.ad.ad_id}"
            self.add(report_id, detail)

        label = metric_label(self.request.secondary_metric)
        for report_id in candidate.secondary_report_ids:
            report = self.data.secondary_reports.get(report_id)
            if report is None:
                continue
            if report.numerator is None:
                detail = (
                    f"{label} is pending. Expected {pretty_date(report.settles_on)}."
                )
            else:
                detail = (
                    f"{label} was {report.numerator} of {report.denominator} over "
                    f"{report.window_days} days."
                )
            self.add(report_id, detail)

        limit = candidate.ad_limit
        if limit is not None and limit.max_spend_usd is not None:
            self.add(
                limit.limit_id,
                f"{place} {candidate.ad.ad_id} is capped at "
                f"{money(limit.max_spend_usd)}. {limit.reason}",
            )

    def add_delivery(self, candidate: Candidate) -> None:
        place = candidate.scope.place_label()
        for delivery in candidate.deliveries:
            self.add(
                delivery.delivery_id,
                f"{candidate.ad.ad_id} ran in {place} on "
                f"{pretty_date(delivery.delivery_date)}. "
                f"{money(delivery.spend_usd)} spent, "
                f"{delivery.impressions:,} impressions, {delivery.clicks:,} clicks.",
            )

    def add_ad(self, candidate: Candidate, detail: str) -> None:
        self.add(candidate.ad.ad_id, detail)


def build_evidence(
    data: Dataset, request: Request, rollout: Rollout
) -> EvidenceBuilder:
    """Cite the brief, every eligible placement, and every measured variant."""
    builder = EvidenceBuilder(data, request)
    builder.add_request()

    by_scope: Dict[str, List[Candidate]] = {}
    for candidate in rollout.reported:
        by_scope.setdefault(candidate.scope.scope_id, []).append(candidate)

    funded = rollout.funded_keys
    for scope_id in sorted(by_scope):
        scope_candidates = by_scope[scope_id]
        builder.add_scope(scope_candidates[0].scope)
        # Funded variants first: they carry the decision.
        ordered = sorted(
            scope_candidates,
            key=lambda c: (c.key not in funded, c.ad.ad_id),
        )
        for candidate in ordered:
            builder.add_candidate(candidate)

    for scope in rollout.ineligible_scopes:
        builder.add_scope(scope)

    for allocation in rollout.allocations:
        builder.add_delivery(allocation.candidate)

    return builder

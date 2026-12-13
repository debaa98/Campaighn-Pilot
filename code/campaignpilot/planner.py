"""Deterministic rollout construction.

The planner never invents a number. It ranks the candidates that survive the
client's secondary limit, funds the best variant in each eligible placement,
and stops at the tighter of the placement cap, the ad-level limit, and the
remaining budget. Everything it leaves unfunded carries a reason.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Optional

from .metrics import (
    CONFIRMED,
    PENDING,
    PROJECTED,
    UNAVAILABLE,
    Candidate,
    MetricValue,
    round2,
)
from .model import Request, Scope
from .requirements import (
    Directives,
    parse_contribution_terms,
    project_outcomes,
)


@dataclass
class Allocation:
    ad_variant_id: str
    scope_id: str
    allocation_usd: float
    cap_usd: float
    cap_reason: str
    candidate: Candidate

    def to_json(self) -> dict:
        amount = self.allocation_usd
        if float(amount).is_integer():
            amount = int(amount)
        return {
            "ad_variant_id": self.ad_variant_id,
            "scope": {"scope_id": self.scope_id},
            "allocation_usd": amount,
        }


@dataclass
class Rollout:
    allocations: List[Allocation] = field(default_factory=list)
    unallocated_budget_usd: float = 0.0
    considered: List[Candidate] = field(default_factory=list)
    reported: List[Candidate] = field(default_factory=list)
    withheld: Dict[str, str] = field(default_factory=dict)
    runner_up: Dict[str, Candidate] = field(default_factory=dict)
    ineligible_scopes: List[Scope] = field(default_factory=list)
    notes: List[str] = field(default_factory=list)
    cross_check_disagreement: bool = False

    @property
    def allocated_usd(self) -> float:
        return round2(sum(a.allocation_usd for a in self.allocations)) or 0.0

    @property
    def funded_keys(self) -> set:
        return {(a.ad_variant_id, a.scope_id) for a in self.allocations}


def objective_score(request: Request, candidate: Candidate) -> Optional[float]:
    """Higher is always better, whatever the objective."""
    if candidate.primary is None or candidate.primary.value is None:
        return None
    value = candidate.primary.value
    if request.objective == "cost_per_outcome":
        return -value
    return value


def efficiency_score(request: Request, candidate: Candidate) -> Optional[float]:
    """Return per dollar of observed spend, used to order the funding queue.

    For cost per outcome the natural per-dollar reading is outcomes per dollar,
    which is the reciprocal of the cost. For net value it is net contribution
    per dollar of observed spend, the figure the worked Barnes & Noble sample
    uses to order its two markets.
    """
    if candidate.primary is None or candidate.primary.value is None:
        return None
    spend = candidate.spend_usd or 0.0
    if request.objective == "cost_per_outcome":
        return 1.0 / candidate.primary.value if candidate.primary.value else None
    if spend <= 0:
        return candidate.primary.value
    return candidate.primary.value / spend


def _sort_key(request: Request, candidate: Candidate):
    """Funding order: return per dollar of observed spend, best first.

    This is one yardstick across all three objectives. For cost per outcome it
    is outcomes per dollar, the exact reciprocal of the cost, so the order is
    identical to ranking by cost ascending. For net value it is net
    contribution per dollar of observed spend - the figure the worked Barnes &
    Noble sample uses to order its two markets, and the "efficiency order" the
    worked JBL sample names.
    """
    score = efficiency_score(request, candidate)
    if score is None:
        score = objective_score(request, candidate)
    return (
        -(score if score is not None else float("-inf")),
        candidate.ad.ad_id,
        candidate.scope.scope_id,
    )


def build_rollout(
    request: Request,
    candidates: List[Candidate],
    directives: Optional[Directives] = None,
) -> Rollout:
    """Fund the best settled, compliant variant in each eligible placement."""
    directives = directives or Directives()
    rollout = Rollout()
    rollout.considered = list(candidates)
    rollout.reported = [c for c in candidates if c.scope.is_eligible]
    rollout.ineligible_scopes = sorted(
        {c.scope.scope_id: c.scope for c in candidates if not c.scope.is_eligible}.values(),
        key=lambda s: s.scope_id,
    )

    # An explicit evidence bar in the request keeps thin cohorts unfunded.
    bar = directives.min_confirmed_outcomes
    if bar is not None:
        for candidate in rollout.reported:
            outcomes = candidate.qualifying_outcomes
            if candidate.blocked_reason is None and (outcomes is None or outcomes < bar):
                candidate.blocked_reason = (
                    f"{candidate.ad.ad_id} has "
                    f"{0 if outcomes is None else outcomes} confirmed outcomes in "
                    f"{candidate.scope.scope_id}, under the {bar} the request "
                    f"requires before funding an unproven option."
                )
        rollout.notes.append(
            f"The request sets an evidence bar of {bar} confirmed outcomes."
        )

    by_scope: Dict[str, List[Candidate]] = {}
    for candidate in rollout.reported:
        by_scope.setdefault(candidate.scope.scope_id, []).append(candidate)

    # One global funding queue ordered by the client's own objective. Each
    # placement carries its own room and each variant its own ad-level limit, so
    # a capped leader frees the balance for the next best compliant variant -
    # in the same placement or another one.
    compliant = [c for c in rollout.reported if c.is_fundable]
    queue = sorted(compliant, key=lambda c: _sort_key(request, c))

    scope_room: Dict[str, float] = {}
    for candidate in rollout.reported:
        scope_room.setdefault(
            candidate.scope.scope_id, _scope_room(request, candidate.scope)
        )

    funded_scopes: set = set()
    remaining = float(request.budget_usd)
    for candidate in queue:
        scope_id = candidate.scope.scope_id
        room = min(candidate.cap_usd, scope_room.get(scope_id, 0.0), remaining)
        if room <= 0:
            continue
        amount = float(int(room)) if room >= 1 else round2(room) or 0.0
        if amount <= 0:
            continue
        rollout.allocations.append(
            Allocation(
                ad_variant_id=candidate.ad.ad_id,
                scope_id=scope_id,
                allocation_usd=amount,
                cap_usd=candidate.cap_usd,
                cap_reason=candidate.cap_reason,
                candidate=candidate,
            )
        )
        scope_room[scope_id] = round2(scope_room[scope_id] - amount) or 0.0
        remaining = round2(remaining - amount) or 0.0
        funded_scopes.add(scope_id)

    # Record why each unfunded placement stayed unfunded.
    for scope_id, scope_candidates in by_scope.items():
        if scope_id in funded_scopes:
            continue
        fundable = [c for c in scope_candidates if c.is_fundable]
        if not fundable:
            rollout.withheld[scope_id] = _withhold_reason(request, scope_candidates)
        elif remaining <= 0:
            rollout.withheld[scope_id] = (
                "The budget was used by placements that rank better on the "
                "client's objective."
            )
        else:
            rollout.withheld[scope_id] = "No spendable room inside the cap."

    # Best compliant alternative that did not get the money, per placement.
    for scope_id, scope_candidates in by_scope.items():
        funded_here = {
            a.ad_variant_id for a in rollout.allocations if a.scope_id == scope_id
        }
        rejected = sorted(
            (c for c in scope_candidates if c.ad.ad_id not in funded_here),
            key=lambda c: _sort_key(request, c),
        )
        if rejected:
            rollout.runner_up[scope_id] = rejected[0]

    rollout.allocations.sort(key=lambda a: (a.scope_id, a.ad_variant_id))
    rollout.unallocated_budget_usd = round2(
        float(request.budget_usd) - rollout.allocated_usd
    ) or 0.0
    return rollout


def _scope_room(request: Request, scope: Scope) -> float:
    """How much the placement itself can absorb, before ad-level limits."""
    if scope.max_spend_usd is None:
        return float(request.budget_usd)
    return max(0.0, float(scope.max_spend_usd))


def _withhold_reason(request: Request, scope_candidates: List[Candidate]) -> str:
    """Why nothing in this placement could be funded today."""
    scope_id = scope_candidates[0].scope.scope_id if scope_candidates else "the placement"

    if all(c.cap_usd == 0 for c in scope_candidates):
        blocked = next((c.blocked_reason for c in scope_candidates if c.blocked_reason), None)
        return blocked or f"No spendable room remains in {scope_id}."

    failing = [
        c
        for c in scope_candidates
        if c.secondary is not None and c.secondary.meets_limit is False
    ]
    pending = [
        c
        for c in scope_candidates
        if c.secondary is not None and c.secondary.status == PENDING
    ]
    unsettled = [c for c in scope_candidates if c.primary and c.primary.status != CONFIRMED]

    parts: List[str] = []
    if failing:
        worst = max(failing, key=lambda c: c.secondary.value or 0)
        parts.append(
            f"every settled option in {scope_id} misses the "
            f"{request.secondary_metric} limit of {_fmt(request.secondary_limit_pct)}%"
            f" (best settled {worst.ad.ad_id} at {_fmt(worst.secondary.value)}%)"
        )
    if pending:
        soonest = min(
            (c for c in pending if c.secondary.settles_on),
            key=lambda c: c.secondary.settles_on,
            default=None,
        )
        if soonest is not None:
            parts.append(
                f"{soonest.ad.ad_id} is still pending and settles on "
                f"{soonest.secondary.settles_on}"
            )
        else:
            parts.append("the remaining options are still pending at the cutoff")
    if unsettled and not parts:
        parts.append(f"no settled qualifying-outcome evidence in {scope_id} at the cutoff")
    if not parts:
        parts.append(f"no compliant option in {scope_id} at the cutoff")
    return "; ".join(parts).capitalize() + "."


def _fmt(value: Optional[float]) -> str:
    if value is None:
        return "n/a"
    return f"{value:g}"


def build_projection_rollout(
    request: Request,
    candidates: List[Candidate],
    directives: Directives,
    data,
) -> Rollout:
    """Full-budget reservations judged on projected net contribution.

    These requests state their own arithmetic: project whole qualifying
    outcomes by multiplying the reservation price by historical outcomes per
    historical ad dollar and rounding down, take the signed contribution per
    qualifying order from the terms in force at the cutoff, subtract the
    per-order incentive, then subtract the reservation price. At most one
    reservation is taken, and only when its projected net value is positive.
    """
    rollout = Rollout()
    rollout.considered = list(candidates)
    rollout.reported = [c for c in candidates if c.scope.is_eligible]
    rollout.ineligible_scopes = sorted(
        {c.scope.scope_id: c.scope for c in candidates if not c.scope.is_eligible}.values(),
        key=lambda s: s.scope_id,
    )
    rollout.notes.append(
        "The reservations are full-budget alternatives, so at most one is taken "
        "and the money stays unallocated unless a projection is positive."
    )

    incentive = request.incentive_cost_usd or 0.0
    priced: List[Candidate] = []

    for candidate in rollout.reported:
        limit = candidate.ad_limit
        contribution = parse_contribution_terms(limit.reason if limit else "")
        price = limit.max_spend_usd if limit else None
        if price is None:
            price = candidate.scope.max_spend_usd
        if price is None:
            price = float(request.budget_usd)
        price = min(float(price), float(request.budget_usd))

        projected = project_outcomes(price, candidate.qualifying_outcomes, candidate.spend_usd)
        candidate.reservation_price_usd = price
        candidate.projected_outcomes = projected
        candidate.contribution_per_outcome_usd = contribution

        if contribution is None or projected is None:
            candidate.primary = MetricValue(
                name="net_value", unit="USD", value=None, status=UNAVAILABLE
            )
            candidate.blocked_reason = (
                f"No signed contribution terms in force at the cutoff for "
                f"{candidate.ad.ad_id} in {candidate.scope.scope_id}."
            )
            continue

        net = round2(projected * (contribution - incentive) - price)
        candidate.primary = MetricValue(
            name="net_value", unit="USD", value=net, status=PROJECTED
        )
        if candidate.secondary is None or candidate.secondary.meets_limit is not True:
            candidate.blocked_reason = (
                f"The settled {request.secondary_metric} for {candidate.ad.ad_id} does "
                f"not clear the limit."
            )
            continue
        if net is None or net <= 0:
            candidate.blocked_reason = (
                f"{candidate.ad.ad_id} projects {_fmt_money(net)} of net value, which "
                f"is not positive, so the reservation is not worth taking."
            )
            continue
        priced.append(candidate)

    if not priced:
        for scope_id in {c.scope.scope_id for c in rollout.reported}:
            scope_candidates = [c for c in rollout.reported if c.scope.scope_id == scope_id]
            blocked = next((c.blocked_reason for c in scope_candidates if c.blocked_reason), None)
            rollout.withheld[scope_id] = blocked or "No reservation projects positive net value."
        rollout.unallocated_budget_usd = round2(float(request.budget_usd)) or 0.0
        return rollout

    priced.sort(key=lambda c: (-(c.primary.value or 0.0), c.ad.ad_id))
    winner = priced[0]
    if len(priced) > 1:
        rollout.runner_up[winner.scope.scope_id] = priced[1]
    else:
        others = [c for c in rollout.reported if c is not winner]
        if others:
            rollout.runner_up[winner.scope.scope_id] = others[0]

    amount = min(float(winner.reservation_price_usd or 0.0), float(request.budget_usd))
    amount = float(int(amount)) if amount >= 1 else round2(amount) or 0.0
    rollout.allocations.append(
        Allocation(
            ad_variant_id=winner.ad.ad_id,
            scope_id=winner.scope.scope_id,
            allocation_usd=amount,
            cap_usd=winner.cap_usd,
            cap_reason=winner.cap_reason,
            candidate=winner,
        )
    )
    rollout.unallocated_budget_usd = round2(float(request.budget_usd) - amount) or 0.0
    return rollout


def _fmt_money(value: Optional[float]) -> str:
    if value is None:
        return "no"
    return f"${value:,.2f}"

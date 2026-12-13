"""Bridge the compiled optimum back into a reportable rollout.

The MILP is the decision. The greedy efficiency queue runs alongside it as an
independent second method, and any disagreement is recorded on the case rather
than hidden: two methods that agree is evidence, one that silently overrides the
other is not.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from campaignpilot.metrics import Candidate
from campaignpilot.planner import (
    Allocation,
    Rollout,
    _sort_key,
    build_projection_rollout,
    build_rollout,
)
from math_engine.precision import cents_to_usd
from schemas import AllocationResult, Policy, SolverError

from .allocator import Allocator
from .compiler import CompiledProblem, compile_problem, option_id_for
from .objective import policy_for_request


def optimize_rollout(
    request,
    candidates: List[Candidate],
    directives,
    data=None,
    cross_check: bool = True,
) -> Tuple[Rollout, CompiledProblem, AllocationResult]:
    """Solve the allocation with HiGHS and return a populated rollout."""
    problem = compile_problem(
        request, candidates, directives, unit_value_usd_for=directives.per_ad_value_usd
    )
    policy = policy_for_request(request.objective, request.question)
    result = Allocator(problem.options, problem.budget_cents, problem.group_caps).solve(policy)

    rollout = Rollout()
    rollout.considered = list(candidates)
    rollout.reported = [c for c in candidates if c.scope.is_eligible]
    rollout.ineligible_scopes = sorted(
        {c.scope.scope_id: c.scope for c in candidates if not c.scope.is_eligible}.values(),
        key=lambda s: s.scope_id,
    )
    rollout.notes.extend(problem.notes)
    rollout.notes.append(f"Solved under the {policy.value} policy with HiGHS.")

    by_key = {option_id_for(c.ad.ad_id, c.scope.scope_id): c for c in candidates}
    for option_id, cents in sorted(result.spend_cents.items()):
        candidate = by_key.get(option_id)
        if candidate is None:
            raise SolverError(f"solution references an unknown option: {option_id}")
        rollout.allocations.append(
            Allocation(
                ad_variant_id=candidate.ad.ad_id,
                scope_id=candidate.scope.scope_id,
                allocation_usd=cents_to_usd(cents),
                cap_usd=candidate.cap_usd,
                cap_reason=candidate.cap_reason,
                candidate=candidate,
            )
        )
    rollout.allocations.sort(key=lambda a: (a.scope_id, a.ad_variant_id))
    rollout.unallocated_budget_usd = cents_to_usd(result.unallocated_cents) or 0.0

    _explain_unfunded(request, rollout, problem, result)

    if cross_check:
        _cross_check(request, candidates, directives, rollout, result, data)

    return rollout, problem, result


def _explain_unfunded(
    request, rollout: Rollout, problem: CompiledProblem, result: AllocationResult
) -> None:
    """Record why every unfunded placement stayed unfunded."""
    funded_scopes = {a.scope_id for a in rollout.allocations}
    by_scope: Dict[str, List[Candidate]] = {}
    for candidate in rollout.reported:
        by_scope.setdefault(candidate.scope.scope_id, []).append(candidate)

    for scope_id, scope_candidates in by_scope.items():
        if scope_id in funded_scopes:
            continue
        reasons = [
            problem.rejections.get(option_id_for(c.ad.ad_id, scope_id))
            for c in scope_candidates
        ]
        reasons = [r for r in reasons if r]
        if reasons:
            rollout.withheld[scope_id] = " ".join(dict.fromkeys(reasons))[:600]
        elif result.unallocated_cents <= 0:
            rollout.withheld[scope_id] = (
                "The budget was taken by placements that rank better on the client's "
                "objective."
            )
        else:
            rollout.withheld[scope_id] = "No spendable room inside the cap."

    # Best compliant alternative that did not get the money, per placement.
    for scope_id, scope_candidates in by_scope.items():
        funded_here = {a.ad_variant_id for a in rollout.allocations if a.scope_id == scope_id}
        rejected = sorted(
            (c for c in scope_candidates if c.ad.ad_id not in funded_here),
            key=lambda c: _sort_key(request, c),
        )
        if rejected:
            rollout.runner_up[scope_id] = rejected[0]


def _cross_check(
    request,
    candidates: List[Candidate],
    directives,
    rollout: Rollout,
    result: AllocationResult,
    data=None,
) -> None:
    """Compare the solver against the greedy efficiency queue.

    A full-budget reservation is a different decision problem, so the
    comparison runs the reservation path rather than the flexible queue.
    """
    try:
        if getattr(directives, "projection_mode", False):
            greedy = build_projection_rollout(request, list(candidates), directives, data)
        else:
            greedy = build_rollout(request, list(candidates), directives)
    except Exception as exc:  # the cross-check must never break the run
        rollout.notes.append(f"Cross-check unavailable: {type(exc).__name__}: {exc}")
        return

    solver_plan = sorted(
        (a.ad_variant_id, a.scope_id, round(a.allocation_usd, 2)) for a in rollout.allocations
    )
    greedy_plan = sorted(
        (a.ad_variant_id, a.scope_id, round(a.allocation_usd, 2)) for a in greedy.allocations
    )
    if solver_plan == greedy_plan:
        rollout.notes.append("Cross-check: the greedy efficiency queue agrees with HiGHS.")
    else:
        rollout.notes.append(
            "Cross-check DISAGREEMENT between HiGHS and the greedy efficiency queue. "
            f"HiGHS: {solver_plan}. Greedy: {greedy_plan}. The verified solver result "
            "stands and this case is flagged for review."
        )
        rollout.cross_check_disagreement = True  # type: ignore[attr-defined]

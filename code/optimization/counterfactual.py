"""Counterfactuals that need the budget re-solved (section 3.8, items 6 and 7).

Each one re-runs the real optimizer on a modified problem. Nothing is estimated:
if the alternative cannot be solved, it is reported as unavailable rather than
guessed.
"""

from __future__ import annotations

import sys
from dataclasses import replace
from fractions import Fraction
from pathlib import Path
from typing import List, Optional, Sequence

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from schemas import CounterfactualResult, GroupCap, Option, Policy, SolverError

from .allocator import Allocator


def _solve(options, budget_cents, policy, group_caps):
    return Allocator(list(options), budget_cents, list(group_caps)).solve(policy)


def impact_of_extra_budget(
    options: Sequence[Option],
    budget_cents: int,
    policy: Policy,
    group_caps: Sequence[GroupCap],
    extra_cents: int,
) -> CounterfactualResult:
    """What a larger budget would buy, holding every other restriction fixed."""
    base = _solve(options, budget_cents, policy, group_caps)
    try:
        raised = _solve(options, budget_cents + extra_cents, policy, group_caps)
    except SolverError as exc:
        return CounterfactualResult(
            question=f"what would ${extra_cents / 100:.2f} more buy",
            available=False,
            detail=f"the alternative could not be solved: {exc}",
        )
    gained = raised.expected_outcomes - base.expected_outcomes
    deployed = sum(raised.spend_cents.values()) - sum(base.spend_cents.values())
    if deployed == 0:
        detail = (
            "A larger budget changes nothing: the placement caps, not the budget, are "
            "what bind here."
        )
    else:
        detail = (
            f"${deployed / 100:.2f} more would be deployed for about "
            f"{float(gained):.2f} more qualifying outcomes."
        )
    return CounterfactualResult(
        question=f"what would ${extra_cents / 100:.2f} more buy",
        available=True,
        delta_outcomes=gained,
        delta_spend_cents=deployed,
        delta_net_value_cents=raised.net_value_cents - base.net_value_cents,
        detail=detail,
        binding_before=list(base.binding_constraints),
        binding_after=list(raised.binding_constraints),
    )


def impact_of_reopening(
    options: Sequence[Option],
    budget_cents: int,
    policy: Policy,
    group_caps: Sequence[GroupCap],
    blocked_options: Sequence[Option],
    reopened_cap_cents: int,
    scope_id: str,
) -> CounterfactualResult:
    """What reopening one closed placement would change.

    The closed placement's options are added back at the stated cap. This is a
    hypothetical: it does not reopen anything, and the recommendation on the
    case stays as solved.
    """
    base = _solve(options, budget_cents, policy, group_caps)
    reopened = [o for o in blocked_options if o.scope_id == scope_id]
    if not reopened:
        return CounterfactualResult(
            question=f"what would reopening {scope_id} change",
            available=False,
            detail=f"no measured option in {scope_id} could be funded even if it reopened",
        )
    caps = [cap for cap in group_caps if cap.group_id != scope_id]
    caps.append(GroupCap(scope_id, reopened_cap_cents, f"{scope_id} reopened, hypothetically"))
    try:
        widened = _solve(list(options) + reopened, budget_cents, policy, caps)
    except SolverError as exc:
        return CounterfactualResult(
            question=f"what would reopening {scope_id} change",
            available=False,
            detail=f"the alternative could not be solved: {exc}",
        )
    gained = widened.expected_outcomes - base.expected_outcomes
    took_money = any(
        option_id in widened.spend_cents for option_id in (o.option_id for o in reopened)
    )
    if not took_money:
        detail = (
            f"Reopening {scope_id} would change nothing: its measured options still do not "
            f"rank above the placements already funded."
        )
    else:
        detail = (
            f"Reopening {scope_id} at ${reopened_cap_cents / 100:.2f} would shift the plan "
            f"and change the projection by about {float(gained):.2f} qualifying outcomes."
        )
    return CounterfactualResult(
        question=f"what would reopening {scope_id} change",
        available=True,
        delta_outcomes=gained,
        delta_spend_cents=sum(widened.spend_cents.values()) - sum(base.spend_cents.values()),
        delta_net_value_cents=widened.net_value_cents - base.net_value_cents,
        detail=detail,
        binding_before=list(base.binding_constraints),
        binding_after=list(widened.binding_constraints),
    )

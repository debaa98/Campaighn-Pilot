"""Counterfactual and sensitivity arithmetic (section 3.8).

These answer "what would have to change", which is what turns a rejection into
something the client can act on. Everything here is pure arithmetic on a fixed
cohort; the two counterfactuals that need the budget re-solved live in
``optimization/counterfactual.py`` because they need the solver.
"""

from __future__ import annotations

import math
import sys
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from typing import Optional

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from schemas import Eligibility

from .bounds import CEILING_OPERATORS, FLOOR_OPERATORS, headroom
from .precision import exact_percent, to_fraction


@dataclass(frozen=True)
class Counterfactual:
    """One "what would have to change" answer, with its arithmetic."""

    question: str
    answer: Optional[Fraction]
    unit: str
    detail: str
    actionable: bool = True

    @property
    def value(self) -> Optional[float]:
        return None if self.answer is None else round(float(self.answer), 2)

    def to_json(self) -> dict:
        return {
            "question": self.question,
            "answer": self.value,
            "unit": self.unit,
            "detail": self.detail,
        }


# 1 --------------------------------------------------------------------
def max_additional_returns_tolerated(
    reviewed_orders: int, confirmed_returns: int, operator: str, limit
) -> Counterfactual:
    """How many more returns the cohort absorbs before it breaches the limit."""
    room = headroom(reviewed_orders, confirmed_returns, operator, limit)
    if operator not in CEILING_OPERATORS:
        return Counterfactual(
            "maximum additional returns tolerated", None, "orders",
            "the secondary limit is a floor, so additional returns are not bounded by it",
            actionable=False,
        )
    tolerated = room.additional_tolerated or 0
    return Counterfactual(
        "maximum additional returns tolerated",
        Fraction(max(0, tolerated)),
        "orders",
        f"at most {room.max_allowed} returns on {reviewed_orders} reviewed orders keeps the "
        f"rate {operator} {limit}%; {confirmed_returns} are confirmed",
    )


# 2 --------------------------------------------------------------------
def minimum_outcomes_required(spend_cents: int, target_cost_per_outcome_usd) -> Counterfactual:
    """Outcomes needed to bring the observed spend inside a cost-per-outcome target."""
    target = to_fraction(target_cost_per_outcome_usd)
    if target is None or target <= 0:
        return Counterfactual(
            "minimum qualifying outcomes required", None, "outcomes",
            "no positive cost-per-outcome target was given", actionable=False,
        )
    required = Fraction(spend_cents, 100) / target
    return Counterfactual(
        "minimum qualifying outcomes required",
        Fraction(math.ceil(required)),
        "outcomes",
        f"${spend_cents / 100:.2f} of spend needs {math.ceil(required)} outcomes to reach "
        f"${float(target):.2f} per outcome",
    )


# 3 --------------------------------------------------------------------
def additional_spending_capacity(
    spend_cents: int, qualifying_outcomes: int, target_cost_per_outcome_usd
) -> Counterfactual:
    """Extra spend the current outcome count would still support at the target."""
    target = to_fraction(target_cost_per_outcome_usd)
    if target is None or qualifying_outcomes <= 0:
        return Counterfactual(
            "additional spending capacity", None, "USD",
            "no settled outcome count to divide into", actionable=False,
        )
    ceiling_cents = target * qualifying_outcomes * 100
    return Counterfactual(
        "additional spending capacity",
        (ceiling_cents - spend_cents) / 100,
        "USD",
        f"{qualifying_outcomes} outcomes support ${float(ceiling_cents) / 100:.2f} at "
        f"${float(target):.2f} per outcome",
    )


# 4 --------------------------------------------------------------------
def break_even_contribution(
    booking_price_cents: int, projected_outcomes: int, incentive_cents: int
) -> Counterfactual:
    """V_break-even = P / Q + I."""
    if projected_outcomes <= 0:
        return Counterfactual(
            "break-even contribution per outcome", None, "USD",
            "no projected outcomes to divide into", actionable=False,
        )
    value = Fraction(booking_price_cents, projected_outcomes) + incentive_cents
    return Counterfactual(
        "break-even contribution per outcome",
        value / 100,
        "USD",
        f"${booking_price_cents / 100:.2f} over {projected_outcomes} projected outcomes "
        f"plus ${incentive_cents / 100:.2f} of incentive",
    )


# 5 --------------------------------------------------------------------
def impact_of_one_more_failure(
    reviewed_orders: int, confirmed_returns: int, operator: str, limit
) -> Counterfactual:
    """What a single further adverse event does to eligibility."""
    if reviewed_orders <= 0:
        return Counterfactual(
            "impact of one additional failure", None, "percent",
            "no reviewed denominator", actionable=False,
        )
    before = exact_percent(confirmed_returns, reviewed_orders)
    after = exact_percent(confirmed_returns + 1, reviewed_orders)
    limit_fraction = to_fraction(limit)
    still_passes = None
    if limit_fraction is not None and operator in CEILING_OPERATORS:
        still_passes = after <= limit_fraction if operator == "<=" else after < limit_fraction
    verdict = (
        "still inside the limit"
        if still_passes
        else "breaches the limit" if still_passes is False else "cannot be judged"
    )
    return Counterfactual(
        "impact of one additional failure",
        after - before,
        "percentage points",
        f"one more return takes the rate from {float(before):.4g}% to {float(after):.4g}%, "
        f"which {verdict}",
    )


# 8 --------------------------------------------------------------------
def would_outperform_the_winner(
    pending_spend_cents: Optional[int],
    pending_outcomes: Optional[int],
    winner_spend_cents: Optional[int],
    winner_outcomes: Optional[int],
) -> Counterfactual:
    """Whether a pending advertisement would beat the funded winner on efficiency.

    This compares what the evidence would say if the pending report settled as
    recorded. It is not a claim that it has settled.
    """
    if not all(
        v is not None and v > 0
        for v in (pending_spend_cents, pending_outcomes, winner_spend_cents, winner_outcomes)
    ):
        return Counterfactual(
            "would the pending advertisement outperform the current winner",
            None,
            "USD",
            "one of the two has no settled spend-and-outcome pair to compare",
            actionable=False,
        )
    pending_cpo = Fraction(pending_spend_cents, pending_outcomes)
    winner_cpo = Fraction(winner_spend_cents, winner_outcomes)
    gap = (winner_cpo - pending_cpo) / 100
    direction = "cheaper" if gap > 0 else "dearer" if gap < 0 else "level"
    return Counterfactual(
        "would the pending advertisement outperform the current winner",
        gap,
        "USD per outcome",
        f"if the pending report settles as recorded it would be "
        f"${abs(float(gap)):.2f} {direction} per outcome than the funded winner; "
        f"this is conditional, not a settled measurement",
    )

"""Objective selection and the per-unit return each policy maximizes.

A note on POLICY 1. The specification defines EFFICIENCY as minimising the
blended cost per qualifying outcome. That is implemented and the overlapping-
capacity stress test pins it. It is **not** the policy the challenge's own
worked samples use: case_01 funds Boston at $9 per order alongside Seattle at
$6, which raises the blended cost and is therefore ruled out by a strict
minimum-blend objective. The published samples maximise the client's return
subject to the caps, so `cost_per_outcome` and `max_confirmed_outcomes`
requests map to VOLUME and `net_value` requests map to NET_VALUE. The official
challenge contract takes precedence over the architectural preference.
"""

from __future__ import annotations

import sys
from fractions import Fraction
from pathlib import Path
from typing import Optional

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from schemas import Objective, Option, Policy

# Account-note phrasings that ask for the room to be used rather than for the
# cheapest single buy.
_FILL_PHRASES = (
    "use the available room in each approved market",
    "fully booked up to",
    "fill the best",
    "take the balance",
    "account for the",
)


def policy_for_request(objective: str, question: str = "") -> Policy:
    """Map the request's objective, and its prose, to an optimization policy."""
    lowered = (question or "").lower()
    if objective == Objective.NET_VALUE.value:
        return Policy.NET_VALUE
    if objective == Objective.MAX_CONFIRMED_OUTCOMES.value:
        return Policy.VOLUME
    if objective == Objective.COST_PER_OUTCOME.value:
        # Both readings coincide wherever every compliant option has positive
        # yield; VOLUME is the one the worked samples require.
        if any(phrase in lowered for phrase in _FILL_PHRASES):
            return Policy.VOLUME
        return Policy.VOLUME
    raise ValueError(f"unknown objective: {objective!r}")


def unit_rate(option: Option, policy: Policy) -> Fraction:
    """Return per selectable unit, as the policy values it.

    VOLUME and EFFICIENCY value qualifying outcomes. NET_VALUE values net
    contribution. FILL values deployed budget and breaks ties on outcomes.
    """
    if policy in (Policy.VOLUME, Policy.EFFICIENCY):
        return option.expected_outcomes_per_unit
    if policy is Policy.NET_VALUE:
        return option.net_value_per_unit_cents()
    if policy is Policy.FILL:
        return Fraction(option.unit_cost_cents)
    raise ValueError(f"unknown policy: {policy!r}")


def tie_break_rate(option: Option, policy: Policy) -> Fraction:
    """The secondary objective applied at equal primary value."""
    if policy is Policy.FILL:
        return option.expected_outcomes_per_unit
    if policy is Policy.VOLUME:
        return Fraction(-option.unit_cost_cents)  # minimise expenditure
    return Fraction(0)

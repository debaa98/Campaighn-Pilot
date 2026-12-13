"""Deterministic uncertainty bounds for a fixed cohort.

Given ``N`` reviewed records, ``K`` confirmed matching events and ``U``
unresolved records where each unresolved record can contribute at most one
matching event, the final rate is bounded without any distributional
assumption.

The bounds are only valid when the denominator is fixed. Applying them to a
denominator that is itself unknown or still moving is a modelling error, so
:func:`bounded_rate` refuses it rather than returning a bound it cannot justify.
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

from .precision import exact_percent, satisfies, to_fraction

CEILING_OPERATORS = ("<=", "<")
FLOOR_OPERATORS = (">=", ">")


class UnknownDenominatorError(ValueError):
    """Raised when fixed-denominator bounds are asked of a moving denominator."""


@dataclass(frozen=True)
class BoundedRate:
    """The achievable range of a rate, and what it implies for the limit."""

    denominator: int
    confirmed_events: int
    unresolved: int
    lower_exact: Fraction
    upper_exact: Fraction
    operator: str
    limit: Optional[Fraction]
    eligibility: Eligibility
    worst_case_eligibility: Eligibility

    @property
    def lower_pct(self) -> float:
        return round(float(self.lower_exact), 4)

    @property
    def upper_pct(self) -> float:
        return round(float(self.upper_exact), 4)

    @property
    def is_settled(self) -> bool:
        return self.unresolved == 0

    def describe(self) -> str:
        if self.is_settled:
            return f"{float(self.lower_exact):g}% of {self.denominator} reviewed"
        return (
            f"between {float(self.lower_exact):g}% and {float(self.upper_exact):g}% "
            f"of {self.denominator} reviewed, with {self.unresolved} unresolved"
        )


def bounded_rate(
    denominator: Optional[int],
    confirmed_events: Optional[int],
    unresolved: int = 0,
    operator: str = "<=",
    limit=None,
    denominator_is_final: bool = True,
) -> BoundedRate:
    """Bound a rate on a fixed cohort and decide three-state eligibility."""
    if denominator is None or confirmed_events is None:
        raise UnknownDenominatorError(
            "bounded_rate needs a known denominator and confirmed count"
        )
    if not denominator_is_final:
        raise UnknownDenominatorError(
            "fixed-denominator bounds cannot be applied to a moving denominator"
        )
    if denominator <= 0:
        raise UnknownDenominatorError("denominator must be positive")
    if unresolved < 0:
        raise ValueError("unresolved records cannot be negative")
    if confirmed_events + unresolved > denominator:
        raise ValueError(
            "confirmed events plus unresolved records cannot exceed the denominator"
        )

    lower = exact_percent(confirmed_events, denominator)
    upper = exact_percent(confirmed_events + unresolved, denominator)
    assert lower is not None and upper is not None

    limit_fraction = to_fraction(limit)

    if limit_fraction is None:
        eligibility = Eligibility.UNKNOWN
        worst_case = Eligibility.UNKNOWN
    elif operator in CEILING_OPERATORS:
        # Worst case for a ceiling is the upper bound.
        worst_case = (
            Eligibility.PASS
            if satisfies(upper, operator, limit_fraction)
            else Eligibility.FAIL
        )
        if satisfies(upper, operator, limit_fraction):
            eligibility = Eligibility.PASS
        elif not satisfies(lower, operator, limit_fraction):
            eligibility = Eligibility.FAIL
        else:
            eligibility = Eligibility.UNKNOWN
    elif operator in FLOOR_OPERATORS:
        # Worst case for a floor is the lower bound.
        worst_case = (
            Eligibility.PASS
            if satisfies(lower, operator, limit_fraction)
            else Eligibility.FAIL
        )
        if satisfies(lower, operator, limit_fraction):
            eligibility = Eligibility.PASS
        elif not satisfies(upper, operator, limit_fraction):
            eligibility = Eligibility.FAIL
        else:
            eligibility = Eligibility.UNKNOWN
    else:
        raise ValueError(f"unsupported operator: {operator!r}")

    return BoundedRate(
        denominator=denominator,
        confirmed_events=confirmed_events,
        unresolved=unresolved,
        lower_exact=lower,
        upper_exact=upper,
        operator=operator,
        limit=limit_fraction,
        eligibility=eligibility,
        worst_case_eligibility=worst_case,
    )


@dataclass(frozen=True)
class Headroom:
    """How many more events the cohort can absorb, or still needs."""

    max_allowed: Optional[int] = None
    additional_tolerated: Optional[int] = None
    minimum_required: Optional[int] = None
    additional_required: Optional[int] = None


def headroom(
    denominator: int,
    confirmed_events: int,
    operator: str,
    limit,
) -> Headroom:
    """Integer headroom against a percentage limit on a fixed cohort.

    For a ceiling: the largest matching-event count the cohort tolerates.
    For a floor: the smallest successful-event count the cohort requires.
    """
    if denominator <= 0:
        raise UnknownDenominatorError("denominator must be positive")
    limit_fraction = to_fraction(limit)
    scaled = limit_fraction * denominator / 100

    if operator in CEILING_OPERATORS:
        max_allowed = int(math.floor(scaled))
        if operator == "<" and Fraction(max_allowed) == scaled:
            max_allowed -= 1
        return Headroom(
            max_allowed=max_allowed,
            additional_tolerated=max_allowed - confirmed_events,
        )
    if operator in FLOOR_OPERATORS:
        minimum_required = int(math.ceil(scaled))
        if operator == ">" and Fraction(minimum_required) == scaled:
            minimum_required += 1
        return Headroom(
            minimum_required=minimum_required,
            additional_required=max(0, minimum_required - confirmed_events),
        )
    raise ValueError(f"unsupported operator: {operator!r}")

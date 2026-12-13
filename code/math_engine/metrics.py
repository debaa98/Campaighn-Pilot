"""Performance metrics, computed exactly.

Every function returns a :class:`Quantity`: an exact Fraction, a status, a unit
and the records behind it. A zero or missing denominator yields ``unavailable``
rather than zero, and never raises.
"""

from __future__ import annotations

import sys
from fractions import Fraction
from pathlib import Path
from typing import Optional, Sequence

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from schemas import MeasurementStatus, Quantity

from .precision import exact_percent, exact_ratio

_UNAVAILABLE = MeasurementStatus.UNAVAILABLE


def _quantity(
    exact: Optional[Fraction],
    unit: str,
    status: MeasurementStatus,
    provenance: Sequence[str] = (),
    detail: str = "",
) -> Quantity:
    resolved = status if exact is not None else _UNAVAILABLE
    return Quantity(exact, resolved, unit, tuple(provenance), detail)


# 10.1 ------------------------------------------------------------------
def cost_per_outcome(
    spend_cents: Optional[int],
    qualifying_outcomes: Optional[int],
    status: MeasurementStatus = MeasurementStatus.CONFIRMED,
    provenance: Sequence[str] = (),
) -> Quantity:
    """Historical spend divided by confirmed qualifying outcomes, in USD."""
    ratio = exact_ratio(spend_cents, qualifying_outcomes)
    if ratio is not None:
        ratio = ratio / 100  # cents -> dollars
    return _quantity(ratio, "USD", status, provenance, "spend / qualifying outcomes")


# 10.2 ------------------------------------------------------------------
def click_through_rate(
    clicks: Optional[int],
    impressions: Optional[int],
    status: MeasurementStatus = MeasurementStatus.CONFIRMED,
    provenance: Sequence[str] = (),
) -> Quantity:
    return _quantity(
        exact_percent(clicks, impressions), "percent", status, provenance,
        "clicks / impressions",
    )


# 10.3 ------------------------------------------------------------------
def funnel_conversion_rate(
    qualifying_outcomes: Optional[int],
    eligible_population: Optional[int],
    status: MeasurementStatus = MeasurementStatus.CONFIRMED,
    provenance: Sequence[str] = (),
) -> Quantity:
    return _quantity(
        exact_percent(qualifying_outcomes, eligible_population),
        "percent",
        status,
        provenance,
        "qualifying outcomes / relevant eligible population",
    )


# 10.4 ------------------------------------------------------------------
def yield_per_dollar(
    qualifying_outcomes: Optional[int],
    spend_cents: Optional[int],
    status: MeasurementStatus = MeasurementStatus.CONFIRMED,
    provenance: Sequence[str] = (),
) -> Quantity:
    ratio = exact_ratio(qualifying_outcomes, spend_cents)
    if ratio is not None:
        ratio = ratio * 100  # per dollar, not per cent
    return _quantity(ratio, "outcomes_per_usd", status, provenance,
                     "qualifying outcomes / spend")


# 10.5 ------------------------------------------------------------------
def outcomes_per_hundred_dollars(
    qualifying_outcomes: Optional[int],
    spend_cents: Optional[int],
    status: MeasurementStatus = MeasurementStatus.CONFIRMED,
    provenance: Sequence[str] = (),
) -> Quantity:
    per_dollar = yield_per_dollar(qualifying_outcomes, spend_cents, status, provenance)
    scaled = None if per_dollar.exact is None else per_dollar.exact * 100
    return _quantity(scaled, "outcomes_per_100_usd", status, provenance,
                     "yield per dollar x 100")


# 10.6 ------------------------------------------------------------------
def secondary_rate(
    numerator: Optional[int],
    reviewed_denominator: Optional[int],
    status: MeasurementStatus = MeasurementStatus.CONFIRMED,
    provenance: Sequence[str] = (),
) -> Quantity:
    return _quantity(
        exact_percent(numerator, reviewed_denominator),
        "percent",
        status,
        provenance,
        "numerator / reviewed denominator",
    )


# 10.7 ------------------------------------------------------------------
def pooled_rate(
    numerators: Sequence[Optional[int]],
    denominators: Sequence[Optional[int]],
    status: MeasurementStatus = MeasurementStatus.CONFIRMED,
    provenance: Sequence[str] = (),
) -> Quantity:
    """Pool compatible cohorts by summing counts, never by averaging rates.

    Averaging two percentages computed on unequal denominators is wrong unless
    equal weighting is explicitly required, so this sums numerators and
    denominators and divides once.
    """
    pairs = [
        (n, d)
        for n, d in zip(numerators, denominators)
        if n is not None and d is not None
    ]
    if not pairs:
        return _quantity(None, "percent", _UNAVAILABLE, provenance, "pooled rate")
    total_numerator = sum(n for n, _ in pairs)
    total_denominator = sum(d for _, d in pairs)
    return _quantity(
        exact_percent(total_numerator, total_denominator),
        "percent",
        status,
        provenance,
        f"pooled {total_numerator} / {total_denominator} over {len(pairs)} cohorts",
    )


# 10.8 ------------------------------------------------------------------
def combined_cost_per_outcome(
    spends_cents: Sequence[Optional[int]],
    outcomes: Sequence[Optional[int]],
    status: MeasurementStatus = MeasurementStatus.CONFIRMED,
    provenance: Sequence[str] = (),
) -> Quantity:
    """Pool spend and outcomes, then divide once."""
    pairs = [
        (s, o)
        for s, o in zip(spends_cents, outcomes)
        if s is not None and o is not None
    ]
    if not pairs:
        return _quantity(None, "USD", _UNAVAILABLE, provenance, "combined cost per outcome")
    total_spend = sum(s for s, _ in pairs)
    total_outcomes = sum(o for _, o in pairs)
    return cost_per_outcome(total_spend, total_outcomes, status, provenance)

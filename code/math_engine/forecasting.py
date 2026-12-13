"""Outcome estimation.

Three modes, each applied only where the request justifies it. Projections are
tagged ``projected`` and never pooled with confirmed counts, and the unrounded
inputs are kept alongside the result so the arithmetic can be re-checked.
"""

from __future__ import annotations

import math
import sys
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path
from typing import Optional, Sequence

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from schemas import MeasurementStatus

from .precision import exact_ratio


class UnsupportedExtrapolation(ValueError):
    """Raised when a forecast would reach beyond the supported range."""


@dataclass(frozen=True)
class Forecast:
    mode: str
    projected_outcomes: Optional[int]
    exact_outcomes: Optional[Fraction]
    rate_per_cent: Optional[Fraction]
    spend_cents: int
    historical_outcomes: Optional[int]
    historical_spend_cents: Optional[int]
    status: MeasurementStatus = MeasurementStatus.PROJECTED
    provenance: tuple = ()
    detail: str = ""

    def to_json(self) -> dict:
        return {
            "mode": self.mode,
            "projected_outcomes": self.projected_outcomes,
            "spend_usd": round(self.spend_cents / 100, 2),
            "historical_outcomes": self.historical_outcomes,
            "historical_spend_usd": (
                None
                if self.historical_spend_cents is None
                else round(self.historical_spend_cents / 100, 2)
            ),
            "outcomes_per_usd": (
                None if self.rate_per_cent is None else round(float(self.rate_per_cent * 100), 6)
            ),
            "status": self.status.value,
            "detail": self.detail,
        }


def _rate(historical_outcomes, historical_spend_cents) -> Optional[Fraction]:
    return exact_ratio(historical_outcomes, historical_spend_cents)


def linear_yield(
    spend_cents: int,
    historical_outcomes: Optional[int],
    historical_spend_cents: Optional[int],
    max_extrapolation_multiple: Optional[Fraction] = None,
    provenance: Sequence[str] = (),
) -> Forecast:
    """Mode A: proposed spend x historical outcomes per historical ad dollar."""
    rate = _rate(historical_outcomes, historical_spend_cents)
    if rate is None:
        return Forecast("linear_yield", None, None, None, spend_cents,
                        historical_outcomes, historical_spend_cents,
                        MeasurementStatus.UNAVAILABLE, tuple(provenance),
                        "no matched historical delivery to extrapolate from")
    if (
        max_extrapolation_multiple is not None
        and historical_spend_cents
        and Fraction(spend_cents, historical_spend_cents) > max_extrapolation_multiple
    ):
        raise UnsupportedExtrapolation(
            f"{spend_cents} cents is more than {max_extrapolation_multiple}x the "
            f"{historical_spend_cents} cents of matched history"
        )
    exact = rate * spend_cents
    return Forecast(
        "linear_yield",
        int(math.floor(exact)),
        exact,
        rate,
        spend_cents,
        historical_outcomes,
        historical_spend_cents,
        MeasurementStatus.PROJECTED,
        tuple(provenance),
        "spend x historical outcomes / historical spend",
    )


def whole_outcome_block(
    booking_price_cents: int,
    historical_outcomes: Optional[int],
    historical_spend_cents: Optional[int],
    provenance: Sequence[str] = (),
) -> Forecast:
    """Mode B: whole outcomes for a fixed-price booking, rounded down.

    This is the arithmetic the full-budget reservation requests prescribe:
    multiply the reservation price by historical outcomes per historical ad
    dollar and round down to whole outcomes at the booking level.
    """
    rate = _rate(historical_outcomes, historical_spend_cents)
    if rate is None:
        return Forecast("whole_outcome_block", None, None, None, booking_price_cents,
                        historical_outcomes, historical_spend_cents,
                        MeasurementStatus.UNAVAILABLE, tuple(provenance),
                        "no matched historical delivery to project from")
    exact = rate * booking_price_cents
    return Forecast(
        "whole_outcome_block",
        int(math.floor(exact)),
        exact,
        rate,
        booking_price_cents,
        historical_outcomes,
        historical_spend_cents,
        MeasurementStatus.PROJECTED,
        tuple(provenance),
        "floor(booking price x historical outcomes / historical spend)",
    )


def quoted_booking(
    booking_price_cents: int,
    quoted_outcomes: int,
    provenance: Sequence[str] = (),
    detail: str = "quantity quoted in the request",
) -> Forecast:
    """Mode C: the documented booking quantity, used verbatim."""
    return Forecast(
        "quoted_booking",
        quoted_outcomes,
        Fraction(quoted_outcomes),
        None,
        booking_price_cents,
        None,
        None,
        MeasurementStatus.PROJECTED,
        tuple(provenance),
        detail,
    )

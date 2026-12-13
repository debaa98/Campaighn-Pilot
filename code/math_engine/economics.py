"""Contribution economics.

Net contribution, net per dollar, and the break-even contribution that would
make a booking worth taking.
"""

from __future__ import annotations

import sys
from fractions import Fraction
from pathlib import Path
from typing import Optional, Sequence

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from schemas import MeasurementStatus, Quantity

from .precision import exact_ratio


def net_value_cents(
    qualifying_outcomes: Optional[int],
    unit_contribution_cents: Optional[int],
    spend_cents: Optional[int],
    incentive_cents: int = 0,
    contribution_already_nets_incentive: bool = False,
    status: MeasurementStatus = MeasurementStatus.CONFIRMED,
    provenance: Sequence[str] = (),
) -> Quantity:
    """``outcomes * (contribution - incentive) - spend``, in USD.

    ``contribution_already_nets_incentive`` guards against double deduction:
    where the signed terms state the contribution is already net of the
    per-order incentive, the incentive is not subtracted again. The ad-limit
    note says which costs it covers, and the parser records that.
    """
    if (
        qualifying_outcomes is None
        or unit_contribution_cents is None
        or spend_cents is None
    ):
        return Quantity(None, MeasurementStatus.UNAVAILABLE, "USD", tuple(provenance),
                        "net contribution")
    effective_incentive = 0 if contribution_already_nets_incentive else incentive_cents
    margin = unit_contribution_cents - effective_incentive
    total_cents = Fraction(qualifying_outcomes) * margin - Fraction(spend_cents)
    return Quantity(
        total_cents / 100,
        status,
        "USD",
        tuple(provenance),
        f"{qualifying_outcomes} x (contribution - incentive) - spend",
    )


def net_value_per_dollar(
    net_value_usd: Optional[Fraction],
    spend_cents: Optional[int],
    status: MeasurementStatus = MeasurementStatus.CONFIRMED,
    provenance: Sequence[str] = (),
) -> Quantity:
    """Net contribution per dollar of observed advertising spend."""
    if net_value_usd is None or not spend_cents:
        return Quantity(None, MeasurementStatus.UNAVAILABLE, "USD_per_USD",
                        tuple(provenance), "net value per dollar")
    spend_usd = Fraction(spend_cents, 100)
    return Quantity(
        net_value_usd / spend_usd,
        status,
        "USD_per_USD",
        tuple(provenance),
        "net value / observed spend",
    )


def break_even_contribution_cents(
    spend_cents: Optional[int],
    qualifying_outcomes: Optional[int],
    incentive_cents: int = 0,
    status: MeasurementStatus = MeasurementStatus.CONFIRMED,
    provenance: Sequence[str] = (),
) -> Quantity:
    """The unit contribution at which the booking exactly pays for itself."""
    per_outcome = exact_ratio(spend_cents, qualifying_outcomes)
    if per_outcome is None:
        return Quantity(None, MeasurementStatus.UNAVAILABLE, "USD", tuple(provenance),
                        "break-even contribution")
    return Quantity(
        (per_outcome + incentive_cents) / 100,
        status,
        "USD",
        tuple(provenance),
        "spend / outcomes + incentive",
    )

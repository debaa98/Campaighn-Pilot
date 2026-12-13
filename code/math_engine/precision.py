"""Exact arithmetic primitives.

Money is integer cents. Ratios are ``Fraction`` so a limit comparison is exact:
1/30 is 3.3333...%, which fails a 3.33% ceiling even though its rounded display
reads 3.33. Rounding happens once, at the output edge, and never before a
decision.
"""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal
from fractions import Fraction
from typing import Optional, Sequence

HUNDRED = Fraction(100)


def usd_to_cents(amount: float | int | str | Decimal | None) -> Optional[int]:
    """Dollars to integer cents, half-up, with no binary rounding drift."""
    if amount is None:
        return None
    quantized = Decimal(str(amount)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return int(quantized * 100)


def cents_to_usd(cents: Optional[int]) -> Optional[float]:
    """Cents back to a dollar figure for display."""
    if cents is None:
        return None
    return float(Decimal(cents) / Decimal(100))


def to_fraction(value) -> Optional[Fraction]:
    """Coerce a number to an exact Fraction without going through binary float.

    Accepts a Fraction unchanged, and routes int/float/str/Decimal through the
    decimal string form so 3.33 means exactly 333/100.
    """
    if value is None:
        return None
    if isinstance(value, Fraction):
        return value
    if isinstance(value, int):
        return Fraction(value)
    return Fraction(Decimal(str(value)))


def exact_ratio(numerator, denominator) -> Optional[Fraction]:
    """numerator / denominator as an exact Fraction, or None if undefined.

    A zero or missing denominator is undefined, never zero.
    """
    if numerator is None or denominator is None:
        return None
    denominator = Fraction(denominator)
    if denominator == 0:
        return None
    return Fraction(numerator) / denominator


def exact_percent(numerator, denominator) -> Optional[Fraction]:
    """The ratio as an exact percentage."""
    ratio = exact_ratio(numerator, denominator)
    return None if ratio is None else ratio * HUNDRED


def satisfies(value: Optional[Fraction], operator: str, limit) -> Optional[bool]:
    """Compare an exact value against a limit. None when undecidable.

    The comparison is performed on the Fraction, so a value whose two-decimal
    display equals the limit still fails a strict ceiling when the exact value
    exceeds it.
    """
    if value is None or limit is None:
        return None
    limit = to_fraction(limit)
    if operator == "<=":
        return value <= limit
    if operator == "<":
        return value < limit
    if operator == ">=":
        return value >= limit
    if operator == ">":
        return value > limit
    raise ValueError(f"unsupported operator: {operator!r}")


def pp_cushion(value: Optional[Fraction], operator: str, limit) -> Optional[Fraction]:
    """Percentage-point headroom against the limit.

    Positive means inside the limit. For a ceiling it is limit - value; for a
    floor it is value - limit.
    """
    if value is None or limit is None:
        return None
    limit = to_fraction(limit)
    if operator in ("<=", "<"):
        return limit - value
    if operator in (">=", ">"):
        return value - limit
    raise ValueError(f"unsupported operator: {operator!r}")


def round_half_up(value: Optional[Fraction], places: int = 2) -> Optional[float]:
    """Round for display only, half-up, matching the published samples."""
    if value is None:
        return None
    quant = Decimal(1).scaleb(-places)
    decimal_value = Decimal(value.numerator) / Decimal(value.denominator)
    return float(decimal_value.quantize(quant, rounding=ROUND_HALF_UP))


def sum_or_none(values: Sequence[Optional[int]]) -> Optional[int]:
    """Sum that refuses to treat a missing value as zero."""
    present = [v for v in values if v is not None]
    if not present:
        return None
    return sum(present)

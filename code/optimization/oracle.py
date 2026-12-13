"""Independent exhaustive-search optimum for small instances.

Deliberately written without the solver, and without sharing any code path with
it, so that agreement between the two is real evidence rather than a tautology.
Only usable where the product of the unit ranges is small.
"""

from __future__ import annotations

import itertools
import sys
from fractions import Fraction
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from schemas import BookingType, Eligibility, GroupCap, Option, Policy

MAX_COMBINATIONS = 2_000_000


class OracleTooLarge(ValueError):
    """Raised when the instance is too big to enumerate honestly."""


def _feasible(
    units: Sequence[int],
    options: Sequence[Option],
    budget_cents: int,
    group_caps: Sequence[GroupCap],
) -> bool:
    spend = [units[i] * options[i].unit_cost_cents for i in range(len(options))]
    if sum(spend) > budget_cents:
        return False
    for index, option in enumerate(options):
        if units[index] > option.max_units:
            return False
        if option.booking_type is BookingType.FULL_BUDGET_RESERVATION:
            if units[index] not in (0, option.max_units):
                return False
        if option.fulfillment_capacity is not None:
            if option.expected_outcomes_per_unit * units[index] > option.fulfillment_capacity:
                return False
    for cap in group_caps:
        spent = sum(
            spend[i] for i, option in enumerate(options) if cap.group_id in option.group_ids
        )
        if spent > cap.cap_cents:
            return False
    exclusive: Dict[str, int] = {}
    for index, option in enumerate(options):
        if option.exclusive_group and units[index] > 0:
            exclusive[option.exclusive_group] = exclusive.get(option.exclusive_group, 0) + 1
    return all(count <= 1 for count in exclusive.values())


def _score(
    units: Sequence[int], options: Sequence[Option], policy: Policy
) -> Tuple:
    """A sortable score, highest-is-best, matching each policy's definition."""
    spend = sum(units[i] * options[i].unit_cost_cents for i in range(len(options)))
    outcomes = sum(
        options[i].expected_outcomes_per_unit * units[i] for i in range(len(options))
    )
    net = sum(options[i].net_value_per_unit_cents() * units[i] for i in range(len(options)))

    if policy is Policy.VOLUME:
        # Maximize outcomes; among ties minimize expenditure.
        return (outcomes, Fraction(-spend))
    if policy is Policy.FILL:
        # Maximize deployed budget; among ties maximize outcomes.
        return (Fraction(spend), outcomes)
    if policy is Policy.NET_VALUE:
        return (net, Fraction(-spend))
    if policy is Policy.EFFICIENCY:
        # Minimize blended cost per outcome over positive allocations; among
        # equally efficient solutions, maximize supported spend.
        if spend <= 0 or outcomes <= 0:
            # Spending nothing has no blended cost. It must rank worst, not
            # best: a -1 sentinel would beat any genuine blend above $1.
            return (Fraction(-10**12), Fraction(0))
        blended = Fraction(spend) / outcomes
        return (-blended, Fraction(spend))
    raise ValueError(f"unknown policy: {policy!r}")


def exhaustive_optimum(
    options: Sequence[Option],
    budget_cents: int,
    policy: Policy,
    group_caps: Sequence[GroupCap] = (),
) -> Tuple[List[int], Tuple]:
    """Best feasible unit vector by brute force, with its score."""
    selectable = [o for o in options if o.is_selectable]
    if not selectable:
        return [], (Fraction(0), Fraction(0))

    ranges = []
    total = 1
    for option in selectable:
        if option.booking_type is BookingType.FULL_BUDGET_RESERVATION:
            values = [0, option.max_units]
        else:
            affordable = min(option.max_units, budget_cents // option.unit_cost_cents)
            values = list(range(affordable + 1))
        ranges.append(values)
        total *= len(values)
        if total > MAX_COMBINATIONS:
            raise OracleTooLarge(
                f"{total} combinations exceeds the {MAX_COMBINATIONS} enumeration budget"
            )

    best_units: Optional[List[int]] = None
    best_score: Optional[Tuple] = None
    for combination in itertools.product(*ranges):
        if not _feasible(combination, selectable, budget_cents, group_caps):
            continue
        score = _score(combination, selectable, policy)
        if best_score is None or score > best_score:
            best_score = score
            best_units = list(combination)

    if best_units is None:
        return [0] * len(selectable), (Fraction(0), Fraction(0))
    return best_units, best_score

"""Optimizer tests: the specified stress test, plus oracle agreement."""

from __future__ import annotations

import random
import sys
from fractions import Fraction
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT / "code"))

from optimization.allocator import Allocator
from optimization.objective import unit_rate
from optimization.oracle import OracleTooLarge, exhaustive_optimum
from schemas import BookingType, Eligibility, GroupCap, Option, Policy, SolverError


def dollar_option(
    option_id: str,
    outcomes_at_50: int,
    max_dollars: int = 50,
    groups: tuple = (),
    contribution_cents: int = 0,
) -> Option:
    """One option priced in whole dollars, as the stress test specifies."""
    return Option(
        option_id=option_id,
        ad_id=f"ad_{option_id}",
        scope_id=f"scope_{option_id}",
        booking_type=BookingType.FLEXIBLE,
        unit_cost_cents=100,
        max_units=max_dollars,
        expected_outcomes_per_unit=Fraction(outcomes_at_50, 50),
        contribution_per_outcome_cents=contribution_cents,
        group_ids=groups,
    )


@pytest.fixture
def stress_instance():
    """Section 15: overlapping capacity constraints A+B <= $50, A+C <= $50."""
    a = dollar_option("A", 10, groups=("AB", "AC"))
    b = dollar_option("B", 9, groups=("AB",))
    c = dollar_option("C", 8, groups=("AC",))
    caps = [GroupCap("AB", 5000), GroupCap("AC", 5000)]
    return [a, b, c], 10000, caps


def spend_dollars(result, option_id: str) -> int:
    return result.spend_cents.get(option_id, 0) // 100


def test_stress_efficiency(stress_instance):
    options, budget, caps = stress_instance
    result = Allocator(options, budget, caps).solve(Policy.EFFICIENCY)
    assert spend_dollars(result, "A") == 50
    assert spend_dollars(result, "B") == 0
    assert spend_dollars(result, "C") == 0
    assert result.unallocated_cents == 5000
    assert result.expected_outcomes == 10


def test_stress_volume(stress_instance):
    options, budget, caps = stress_instance
    result = Allocator(options, budget, caps).solve(Policy.VOLUME)
    assert spend_dollars(result, "A") == 0
    assert spend_dollars(result, "B") == 50
    assert spend_dollars(result, "C") == 50
    assert result.unallocated_cents == 0
    assert result.expected_outcomes == 17


def test_stress_fill(stress_instance):
    options, budget, caps = stress_instance
    result = Allocator(options, budget, caps).solve(Policy.FILL)
    assert spend_dollars(result, "A") == 0
    assert spend_dollars(result, "B") == 50
    assert spend_dollars(result, "C") == 50
    assert result.unallocated_cents == 0


def test_stress_matches_oracle(stress_instance):
    options, budget, caps = stress_instance
    for policy in (Policy.EFFICIENCY, Policy.VOLUME, Policy.FILL, Policy.NET_VALUE):
        solver = Allocator(options, budget, caps).solve(policy)
        oracle_units, _ = exhaustive_optimum(options, budget, policy, caps)
        selectable = [o for o in options if o.is_selectable]
        oracle_spend = {
            selectable[i].option_id: oracle_units[i] * selectable[i].unit_cost_cents
            for i in range(len(selectable))
            if oracle_units[i] > 0
        }
        assert solver.spend_cents == oracle_spend, (policy, solver.spend_cents, oracle_spend)


# --------------------------------------------------------------- randomized


def _random_instance(rng: random.Random):
    count = rng.randint(2, 4)
    options = []
    group_ids = ["G1", "G2"]
    for index in range(count):
        groups = tuple(g for g in group_ids if rng.random() < 0.5)
        options.append(
            Option(
                option_id=f"O{index}",
                ad_id=f"ad_{index}",
                scope_id=f"scope_{index}",
                booking_type=BookingType.FLEXIBLE,
                unit_cost_cents=100,
                max_units=rng.randint(1, 8),
                expected_outcomes_per_unit=Fraction(rng.randint(1, 20), rng.randint(1, 10)),
                contribution_per_outcome_cents=rng.choice([0, 500, 1200, 2600]),
                incentive_per_outcome_cents=rng.choice([0, 55, 200]),
                group_ids=groups,
            )
        )
    budget = 100 * rng.randint(2, 15)
    caps = [GroupCap(g, 100 * rng.randint(1, 12)) for g in group_ids]
    return options, budget, caps


@pytest.mark.parametrize("seed", list(range(100)))
def test_randomized_scenarios_match_oracle(seed):
    """100 seeded scenarios, all four policies, against the exhaustive oracle."""
    rng = random.Random(seed)
    options, budget, caps = _random_instance(rng)
    for policy in (Policy.VOLUME, Policy.FILL, Policy.NET_VALUE, Policy.EFFICIENCY):
        try:
            oracle_units, oracle_score = exhaustive_optimum(options, budget, policy, caps)
        except OracleTooLarge:
            pytest.skip("instance too large to enumerate")
        solver = Allocator(options, budget, caps).solve(policy)
        selectable = [o for o in options if o.is_selectable]
        solver_units = [solver.units.get(o.option_id, 0) for o in selectable]
        from optimization.oracle import _score

        solver_score = _score(solver_units, selectable, policy)
        # The objective value must match; distinct optima with the same score
        # are both correct.
        assert solver_score[0] == oracle_score[0], (
            seed,
            policy,
            solver_units,
            oracle_units,
            solver_score,
            oracle_score,
        )


# -------------------------------------------------------------- guard rails


def test_reservation_is_all_or_nothing():
    option = Option(
        option_id="R",
        ad_id="ad_R",
        scope_id="scope_R",
        booking_type=BookingType.FULL_BUDGET_RESERVATION,
        unit_cost_cents=13500,
        max_units=1,
        expected_outcomes_per_unit=Fraction(21),
        contribution_per_outcome_cents=920,
        incentive_per_outcome_cents=55,
    )
    result = Allocator([option], 13500).solve(Policy.NET_VALUE)
    assert result.spend_cents in ({}, {"R": 13500})
    if result.spend_cents:
        assert result.spend_cents["R"] == 13500


def test_ineligible_option_receives_nothing():
    good = dollar_option("A", 10)
    blocked = dollar_option("B", 99)
    blocked.eligibility = Eligibility.FAIL
    blocked.rejection_reason = "closed placement"
    result = Allocator([good, blocked], 10000).solve(Policy.VOLUME)
    assert "B" not in result.spend_cents


def test_zero_cap_is_a_hard_block():
    blocked = dollar_option("Z", 10, max_dollars=0)
    result = Allocator([blocked], 10000).solve(Policy.VOLUME)
    assert result.spend_cents == {}
    assert result.unallocated_cents == 10000


def test_verify_rejects_a_tampered_solution():
    option = dollar_option("A", 10, max_dollars=10)
    allocator = Allocator([option], 10000)
    result = allocator.solve(Policy.VOLUME)
    result.spend_cents["A"] = 999999
    with pytest.raises(SolverError):
        allocator.verify(result)


def test_budget_is_never_exceeded():
    options = [dollar_option(name, 10, max_dollars=50) for name in ("A", "B", "C")]
    result = Allocator(options, 7000).solve(Policy.FILL)
    assert sum(result.spend_cents.values()) <= 7000
    assert result.unallocated_cents == 7000 - sum(result.spend_cents.values())


def test_fulfillment_capacity_binds():
    option = dollar_option("A", 10, max_dollars=50)
    option.fulfillment_capacity = 3
    result = Allocator([option], 10000).solve(Policy.VOLUME)
    assert result.expected_outcomes <= 3

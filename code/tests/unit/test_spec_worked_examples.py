"""Every worked example from the mathematical specification, pinned.

Each test names the section it comes from and asserts the exact published
figure, so a regression in the arithmetic fails here rather than in a report.
"""

from __future__ import annotations

import sys
from datetime import date
from fractions import Fraction
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT / "code"))

from experiments import compare_completed, design_proposed_test
from math_engine import (
    click_through_rate,
    cost_per_outcome,
    funnel_conversion_rate,
    net_value_cents,
    secondary_rate,
    usd_to_cents,
    yield_per_dollar,
)
from math_engine.bounds import bounded_rate
from math_engine.forecasting import whole_outcome_block
from math_engine.sensitivity import (
    additional_spending_capacity,
    break_even_contribution,
    impact_of_one_more_failure,
    max_additional_returns_tolerated,
    minimum_outcomes_required,
    would_outperform_the_winner,
)
from optimization.allocator import Allocator
from optimization.counterfactual import impact_of_extra_budget, impact_of_reopening
from schemas import BookingType, Eligibility, GroupCap, Option, Policy


# 3.1 -------------------------------------------------------------------
def test_s31_the_six_formulas():
    assert click_through_rate(50, 1000).exact == Fraction(5)
    assert funnel_conversion_rate(12, 400).exact == Fraction(3)
    assert cost_per_outcome(usd_to_cents(72), 8).exact == Fraction(9)
    assert yield_per_dollar(8, usd_to_cents(72)).exact == Fraction(8, 72)
    assert secondary_rate(3, 25).exact == Fraction(12)
    # Net contribution Q(V - I) - S.
    assert net_value_cents(10, usd_to_cents(13), usd_to_cents(100), usd_to_cents(0.55)).exact == (
        Fraction(10 * (1300 - 55) - 10000, 100)
    )


# 3.2 -------------------------------------------------------------------
def test_s32_the_worked_bounds_example():
    """100 observations, 98 reviewed, 2 unresolved, 1 confirmed error, limit 2%.

    R_min = 1/100 = 1%, R_max = (1+2)/100 = 3%, so the worst-case authorization
    requirement fails. The denominator is the 100 total observations, which is
    what the published arithmetic divides by.
    """
    bound = bounded_rate(100, 1, 2, "<=", 2)
    assert bound.lower_exact == Fraction(1)
    assert bound.upper_exact == Fraction(3)
    assert bound.worst_case_eligibility is Eligibility.FAIL
    assert bound.eligibility is Eligibility.UNKNOWN
    assert not bound.is_settled


def test_s32_the_three_decision_states_are_all_reachable():
    assert bounded_rate(100, 0, 2, "<=", 2).eligibility is Eligibility.PASS
    assert bounded_rate(100, 5, 0, "<=", 2).eligibility is Eligibility.FAIL
    assert bounded_rate(100, 1, 2, "<=", 2).eligibility is Eligibility.UNKNOWN


# 3.3 -------------------------------------------------------------------
def test_s33_the_worked_forecast():
    """Historical $80 and 7 outcomes, proposed booking $135: floor = 11."""
    forecast = whole_outcome_block(usd_to_cents(135), 7, usd_to_cents(80))
    assert forecast.projected_outcomes == 11
    assert forecast.exact_outcomes == Fraction(13500 * 7, 8000)
    assert float(forecast.exact_outcomes) == pytest.approx(11.8125)


# 3.4 -------------------------------------------------------------------
@pytest.mark.parametrize(
    "contribution_usd,expected", [(13, 1.95), (12, -9.05)]
)
def test_s34_the_worked_net_contribution(contribution_usd, expected):
    """11 outcomes, $0.55 incentive, $135 booking: $13 -> $1.95, $12 -> -$9.05."""
    net = net_value_cents(
        11, usd_to_cents(contribution_usd), usd_to_cents(135), usd_to_cents(0.55)
    )
    assert net.value == expected


def test_s34_a_negative_booking_is_rejected_when_positive_is_required():
    option = Option(
        option_id="R",
        ad_id="ad_R",
        scope_id="scope_R",
        booking_type=BookingType.FULL_BUDGET_RESERVATION,
        unit_cost_cents=usd_to_cents(135),
        max_units=1,
        expected_outcomes_per_unit=Fraction(11),
        contribution_per_outcome_cents=usd_to_cents(12),
        incentive_per_outcome_cents=usd_to_cents(0.55),
    )
    result = Allocator([option], usd_to_cents(135)).solve(Policy.NET_VALUE)
    assert result.spend_cents == {}
    assert result.unallocated_cents == usd_to_cents(135)


def test_s34_a_positive_booking_is_taken():
    option = Option(
        option_id="R",
        ad_id="ad_R",
        scope_id="scope_R",
        booking_type=BookingType.FULL_BUDGET_RESERVATION,
        unit_cost_cents=usd_to_cents(135),
        max_units=1,
        expected_outcomes_per_unit=Fraction(11),
        contribution_per_outcome_cents=usd_to_cents(13),
        incentive_per_outcome_cents=usd_to_cents(0.55),
    )
    result = Allocator([option], usd_to_cents(135)).solve(Policy.NET_VALUE)
    assert result.spend_cents == {"R": usd_to_cents(135)}
    assert result.net_value_cents == Fraction(195)


# 3.5 -------------------------------------------------------------------
def test_s35_every_constraint_type_is_enforced():
    """All eight rows of the constraint table, in one instance."""
    flexible = Option(
        option_id="F",
        ad_id="ad_F",
        scope_id="G",
        booking_type=BookingType.FLEXIBLE,
        unit_cost_cents=1,
        max_units=4000,  # individual cap: x_F <= $40
        expected_outcomes_per_unit=Fraction(1, 500),
        group_ids=("G",),
    )
    ineligible = Option(
        option_id="X",
        ad_id="ad_X",
        scope_id="G",
        booking_type=BookingType.FLEXIBLE,
        unit_cost_cents=1,
        max_units=10000,
        expected_outcomes_per_unit=Fraction(1),  # would dominate if allowed
        group_ids=("G",),
        eligibility=Eligibility.FAIL,
    )
    booking_one = Option(
        option_id="B1",
        ad_id="ad_B1",
        scope_id="G",
        booking_type=BookingType.FULL_BUDGET_RESERVATION,
        unit_cost_cents=2000,  # x = P.z, z binary
        max_units=1,
        expected_outcomes_per_unit=Fraction(6),
        group_ids=("G",),
        exclusive_group="bookings",
        fulfillment_capacity=10,
    )
    booking_two = Option(
        option_id="B2",
        ad_id="ad_B2",
        scope_id="G",
        booking_type=BookingType.FULL_BUDGET_RESERVATION,
        unit_cost_cents=2000,
        max_units=1,
        expected_outcomes_per_unit=Fraction(5),
        group_ids=("G",),
        exclusive_group="bookings",
    )
    caps = [GroupCap("G", 5000)]  # shared cap: sum over G <= $50
    allocator = Allocator([flexible, ineligible, booking_one, booking_two], 10000, caps)
    result = allocator.solve(Policy.VOLUME)

    assert "X" not in result.spend_cents  # x_i = 0 for an ineligible ad
    assert sum(result.spend_cents.values()) <= 10000  # total budget
    assert result.spend_cents.get("F", 0) <= 4000  # individual cap
    assert sum(result.spend_cents.values()) <= 5000  # shared cap
    taken = [oid for oid in ("B1", "B2") if oid in result.spend_cents]
    assert len(taken) <= 1  # mutually exclusive
    for oid in taken:
        assert result.spend_cents[oid] == 2000  # x_i = P_i z_i, z_i binary
    allocator.verify(result)  # fulfillment capacity, re-checked exactly


# 3.6 -------------------------------------------------------------------
@pytest.fixture
def overlapping_instance():
    def make(name, orders, groups):
        return Option(
            option_id=name,
            ad_id=f"ad_{name}",
            scope_id=f"scope_{name}",
            booking_type=BookingType.FLEXIBLE,
            unit_cost_cents=100,
            max_units=50,
            expected_outcomes_per_unit=Fraction(orders, 50),
            group_ids=groups,
        )

    options = [make("A", 10, ("AB", "AC")), make("B", 9, ("AB",)), make("C", 8, ("AC",))]
    return options, 10000, [GroupCap("AB", 5000), GroupCap("AC", 5000)]


@pytest.mark.parametrize(
    "policy,expected_spend,expected_outcomes,expected_unallocated",
    [
        (Policy.EFFICIENCY, {"A": 5000}, 10, 5000),
        (Policy.VOLUME, {"B": 5000, "C": 5000}, 17, 0),
        (Policy.FILL, {"B": 5000, "C": 5000}, 17, 0),
    ],
)
def test_s36_the_published_policy_table(
    overlapping_instance, policy, expected_spend, expected_outcomes, expected_unallocated
):
    """The exact allocations, outcomes and unallocated balances published."""
    options, budget, caps = overlapping_instance
    result = Allocator(options, budget, caps).solve(policy)
    assert result.spend_cents == expected_spend
    assert result.expected_outcomes == expected_outcomes
    assert result.unallocated_cents == expected_unallocated


def test_s36_greedy_would_have_taken_a_first(overlapping_instance):
    """The point of the example: A has the best unit rate, and taking it costs
    both shared capacities and seven outcomes."""
    options, budget, caps = overlapping_instance
    rates = {o.option_id: o.expected_outcomes_per_unit for o in options}
    assert max(rates, key=lambda k: rates[k]) == "A"
    volume = Allocator(options, budget, caps).solve(Policy.VOLUME)
    assert "A" not in volume.spend_cents
    assert volume.expected_outcomes == 17 > 10


# 3.7 -------------------------------------------------------------------
def test_s37_completed_comparison_deltas():
    """dCPA = CPA_B - CPA_A and dR = R_B - R_A."""
    comparison = compare_completed(
        "ab-test_01", "arm_a", "arm_b",
        usd_to_cents(72), 12, usd_to_cents(72), 8,
        returns_a=3, reviewed_a=25, returns_b=1, reviewed_b=25,
    )
    assert comparison.cpa_a_cents == Fraction(600)
    assert comparison.cpa_b_cents == Fraction(900)
    assert comparison.delta_cpa_usd == 3.0
    assert comparison.delta_rate == -8.0
    assert comparison.winner_arm_id == "arm_a"


def test_s37_a_half_settled_comparison_yields_no_delta():
    comparison = compare_completed(
        "ab-test_02", "arm_a", "arm_b", usd_to_cents(72), 12, usd_to_cents(72), None
    )
    assert comparison.delta_cpa_cents is None
    assert comparison.winner_arm_id is None


def test_s37_proposed_test_cost_and_shortfall():
    """C_test = C_A + C_B + C_setup, shortfall = max(0, C_test - B_remaining)."""
    design = design_proposed_test(
        arm_media_cents=usd_to_cents(40),
        arm_count=2,
        setup_fee_cents=usd_to_cents(15),
        remaining_budget_cents=usd_to_cents(60),
    )
    assert design.total_cost_usd == 95.0
    assert design.shortfall_usd == 35.0
    assert design.budget_feasible is False


def test_s37_proposed_test_inside_the_remaining_budget():
    design = design_proposed_test(
        arm_media_cents=usd_to_cents(20),
        arm_count=2,
        setup_fee_cents=usd_to_cents(15),
        remaining_budget_cents=usd_to_cents(60),
    )
    assert design.total_cost_usd == 55.0
    assert design.shortfall_usd == 0.0
    assert design.budget_feasible is True


def test_s37_deadline_feasibility():
    """T_result = T_start + T_delivery + T_reporting."""
    design = design_proposed_test(
        arm_media_cents=usd_to_cents(20),
        remaining_budget_cents=usd_to_cents(100),
        start_on=date(2026, 7, 1),
        delivery_days=14,
        reporting_days=7,
        deadline=date(2026, 7, 20),
    )
    assert design.result_on == date(2026, 7, 22)
    assert design.deadline_feasible is False
    assert design.feasible is False

    in_time = design_proposed_test(
        arm_media_cents=usd_to_cents(20),
        remaining_budget_cents=usd_to_cents(100),
        start_on=date(2026, 7, 1),
        delivery_days=14,
        reporting_days=7,
        deadline=date(2026, 8, 1),
    )
    assert in_time.result_on == date(2026, 7, 22)
    assert in_time.deadline_feasible is True
    assert in_time.feasible is True


def test_s37_a_proposed_test_is_labelled_as_proposed():
    design = design_proposed_test(arm_media_cents=usd_to_cents(20))
    assert design.to_json()["status"] == "proposed_test"
    assert design.budget_feasible is None  # no remaining budget stated


# 3.8 -------------------------------------------------------------------
def test_s38_break_even_contribution_formula():
    """V_break-even = P / Q + I: $135 over 11 outcomes plus $0.55 is $12.82."""
    answer = break_even_contribution(usd_to_cents(135), 11, usd_to_cents(0.55))
    assert answer.answer == Fraction(13500, 11) / 100 + Fraction(55, 100)
    assert answer.value == 12.82


def test_s38_maximum_additional_returns_tolerated():
    answer = max_additional_returns_tolerated(25, 3, "<=", 20)
    assert answer.answer == 2  # 5 returns on 25 is 20%; 3 are confirmed


def test_s38_minimum_outcomes_required():
    answer = minimum_outcomes_required(usd_to_cents(90), 6.0)
    assert answer.answer == 15


def test_s38_additional_spending_capacity():
    answer = additional_spending_capacity(usd_to_cents(72), 12, 9.0)
    assert answer.value == 36.0  # 12 outcomes support $108 at $9


def test_s38_impact_of_one_more_failure():
    answer = impact_of_one_more_failure(25, 3, "<=", 20)
    assert answer.answer == Fraction(4)  # 12% -> 16%
    assert "still inside the limit" in answer.detail
    breach = impact_of_one_more_failure(25, 4, "<=", 16)
    assert "breaches the limit" in breach.detail


def test_s38_pending_versus_the_winner_is_conditional():
    answer = would_outperform_the_winner(usd_to_cents(60), 12, usd_to_cents(72), 12)
    assert answer.value == 1.0  # $5.00 against $6.00
    assert "conditional" in answer.detail
    assert would_outperform_the_winner(None, 12, usd_to_cents(72), 12).answer is None


def test_s38_extra_budget_counterfactual(overlapping_instance):
    options, budget, caps = overlapping_instance
    answer = impact_of_extra_budget(options, budget, Policy.VOLUME, caps, usd_to_cents(50))
    assert answer.available
    # The shared caps bind, not the budget, so more money buys nothing.
    assert answer.delta_spend_cents == 0
    assert "caps, not the budget" in answer.detail


def test_s38_reopening_counterfactual():
    def make(name, orders, cap_units):
        return Option(
            option_id=name,
            ad_id=f"ad_{name}",
            scope_id=f"scope_{name}",
            booking_type=BookingType.FLEXIBLE,
            unit_cost_cents=100,
            max_units=cap_units,
            expected_outcomes_per_unit=Fraction(orders, 50),
            group_ids=(f"scope_{name}",),
        )

    live = [make("A", 8, 50)]
    closed = [make("B", 20, 50)]
    caps = [GroupCap("scope_A", 5000)]
    answer = impact_of_reopening(
        live, 10000, Policy.VOLUME, caps, closed, 5000, "scope_B"
    )
    assert answer.available
    assert answer.delta_outcomes == 20
    assert answer.to_json()["status"] == "hypothetical"

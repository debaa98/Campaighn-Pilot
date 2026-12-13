"""Math engine tests. The package must pass these standalone, with no dataset,
no model and no network.
"""

from __future__ import annotations

import subprocess
import sys
from fractions import Fraction
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT / "code"))

from math_engine import (
    break_even_contribution_cents,
    click_through_rate,
    combined_cost_per_outcome,
    cost_per_outcome,
    funnel_conversion_rate,
    net_value_cents,
    net_value_per_dollar,
    outcomes_per_hundred_dollars,
    pooled_rate,
    secondary_rate,
    usd_to_cents,
    yield_per_dollar,
)
from math_engine.bounds import UnknownDenominatorError, bounded_rate, headroom
from math_engine.forecasting import (
    UnsupportedExtrapolation,
    linear_yield,
    quoted_booking,
    whole_outcome_block,
)
from math_engine.precision import exact_percent, pp_cushion, satisfies, to_fraction
from schemas import Eligibility, MeasurementStatus


def test_the_engine_runs_standalone_in_a_fresh_interpreter():
    """A hard requirement: no dataset, no agents, no solver, no network client.

    Checked in a separate process so modules another test imported cannot mask
    a real dependency.
    """
    probe = (
        "import sys, math_engine;"
        "bad=[m for m in sys.modules if m.split('.')[0] in "
        "{'campaignpilot','optimization','httpx','sqlite3','cv2','scipy','numpy'}];"
        "print('|'.join(sorted(bad)))"
    )
    completed = subprocess.run(
        [sys.executable, "-c", probe],
        cwd=str(REPO_ROOT / "code"),
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert completed.returncode == 0, completed.stderr
    assert completed.stdout.strip() == "", f"engine pulled in {completed.stdout.strip()}"


def test_the_engine_computes_without_any_of_them():
    assert cost_per_outcome(usd_to_cents(72), 8).value == 9.0


# ------------------------------------------------------------------ money


def test_money_is_exact_in_cents():
    assert usd_to_cents(0.1) + usd_to_cents(0.2) == 30
    assert usd_to_cents("1340.64") == 134064
    assert usd_to_cents(9.995) == 1000  # half-up, not banker's rounding
    assert usd_to_cents(None) is None


def test_to_fraction_never_routes_through_binary_float():
    assert to_fraction(3.33) == Fraction(333, 100)
    assert to_fraction(Fraction(1, 3)) == Fraction(1, 3)
    assert to_fraction(7) == Fraction(7)


# ---------------------------------------------------------------- metrics


@pytest.mark.parametrize(
    "spend_usd,outcomes,expected",
    [(72, 12, 6.0), (72, 8, 9.0), (90, 15, 6.0), (90, 9, 10.0)],
)
def test_cost_per_outcome_matches_the_published_deliveries(spend_usd, outcomes, expected):
    assert cost_per_outcome(usd_to_cents(spend_usd), outcomes).value == expected


@pytest.mark.parametrize(
    "numerator,denominator,expected", [(3, 25, 12.0), (1, 25, 4.0), (1, 30, 3.33)]
)
def test_secondary_rate_matches_the_published_reports(numerator, denominator, expected):
    assert secondary_rate(numerator, denominator).value == expected


def test_a_zero_denominator_is_unavailable_not_zero():
    quantity = cost_per_outcome(7200, 0)
    assert quantity.exact is None
    assert quantity.status is MeasurementStatus.UNAVAILABLE
    assert quantity.value is None
    assert secondary_rate(None, 25).status is MeasurementStatus.UNAVAILABLE


def test_pooling_sums_counts_rather_than_averaging_rates():
    pooled = pooled_rate([1, 1], [14, 11])
    assert pooled.exact == Fraction(200, 25)  # 2/25 as a percentage
    naive_average = (Fraction(100, 14) + Fraction(100, 11)) / 2
    assert pooled.exact != naive_average


def test_combined_cost_per_outcome_divides_once():
    combined = combined_cost_per_outcome([5100, 5400], [18, 19])
    assert combined.exact == Fraction(10500, 37) / 100


def test_rate_family():
    assert click_through_rate(168, 6400).value == 2.62
    assert funnel_conversion_rate(12, 400).value == 3.0
    assert yield_per_dollar(12, usd_to_cents(72)).exact == Fraction(12, 72)
    assert outcomes_per_hundred_dollars(12, usd_to_cents(72)).exact == Fraction(1200, 72)


# -------------------------------------------------------------- economics


def test_net_value_matches_the_published_samples():
    assert net_value_cents(19, usd_to_cents(26), usd_to_cents(58)).value == 436.0
    assert net_value_cents(19, usd_to_cents(42), usd_to_cents(71)).value == 727.0


def test_the_incentive_is_not_deducted_twice():
    already_net = net_value_cents(
        21, usd_to_cents(9.20), usd_to_cents(135), usd_to_cents(0.55),
        contribution_already_nets_incentive=True,
    )
    deducted = net_value_cents(
        21, usd_to_cents(9.20), usd_to_cents(135), usd_to_cents(0.55)
    )
    assert already_net.value == 58.2
    assert deducted.value == 46.65  # the case_59 figure


def test_break_even_contribution():
    assert break_even_contribution_cents(7200, 8, usd_to_cents(0.55)).value == 9.55


def test_net_value_per_dollar():
    per_dollar = net_value_per_dollar(Fraction(436), usd_to_cents(58))
    assert per_dollar.exact == Fraction(436) / Fraction(58)


# ------------------------------------------------------------ the bounds


def test_scenario_a_two_unresolved_at_the_limit_passes():
    """N=100, K=0, U=2, limit 2%: worst case is exactly 2%, which passes."""
    bound = bounded_rate(100, 0, 2, "<=", 2)
    assert bound.upper_exact == Fraction(2)
    assert bound.worst_case_eligibility is Eligibility.PASS
    assert bound.eligibility is Eligibility.PASS


def test_scenario_b_one_confirmed_plus_two_unresolved_fails_in_the_worst_case():
    """N=100, K=1, U=2, limit 2%: worst case is 3%, which fails."""
    bound = bounded_rate(100, 1, 2, "<=", 2)
    assert bound.upper_exact == Fraction(3)
    assert bound.worst_case_eligibility is Eligibility.FAIL
    assert bound.eligibility is Eligibility.UNKNOWN  # 1% passes, 3% does not


@pytest.mark.parametrize(
    "confirmed,expected", [(47, Eligibility.PASS), (46, Eligibility.FAIL)]
)
def test_scenario_c_floor_at_ninety_four_percent(confirmed, expected):
    """N=50, floor 94%: 47 matches exactly and passes, 46 is 92% and fails."""
    bound = bounded_rate(50, confirmed, 0, ">=", 94)
    assert bound.eligibility is expected


def test_scenario_d_the_rounded_display_does_not_save_it():
    """N=30, K=1, ceiling 3.33%: the exact rate is 3.3333...%, so it fails."""
    bound = bounded_rate(30, 1, 0, "<=", 3.33)
    assert bound.lower_exact == Fraction(100, 30)
    assert bound.lower_exact > Fraction(333, 100)
    assert round(float(bound.lower_exact), 2) == 3.33  # the display matches
    assert bound.eligibility is Eligibility.FAIL  # the decision does not


def test_a_straddling_range_is_undecidable():
    bound = bounded_rate(100, 1, 2, "<=", 2.5)
    assert bound.eligibility is Eligibility.UNKNOWN


def test_bounds_refuse_a_moving_denominator():
    with pytest.raises(UnknownDenominatorError):
        bounded_rate(100, 1, 2, "<=", 2, denominator_is_final=False)
    with pytest.raises(UnknownDenominatorError):
        bounded_rate(None, 1, 0, "<=", 2)
    with pytest.raises(UnknownDenominatorError):
        bounded_rate(0, 0, 0, "<=", 2)


def test_bounds_reject_impossible_counts():
    with pytest.raises(ValueError):
        bounded_rate(10, 8, 5, "<=", 50)
    with pytest.raises(ValueError):
        bounded_rate(10, 1, -1, "<=", 50)


def test_headroom_is_integer_and_strictness_aware():
    assert headroom(25, 3, "<=", 10).max_allowed == 2
    assert headroom(25, 3, "<=", 10).additional_tolerated == -1
    assert headroom(50, 47, ">=", 94).minimum_required == 47
    assert headroom(50, 45, ">=", 94).additional_required == 2
    # A strict ceiling at a rate the cohort can hit exactly drops one event.
    assert headroom(100, 0, "<", 2).max_allowed == 1
    assert headroom(100, 0, "<=", 2).max_allowed == 2


def test_cushion_in_percentage_points():
    assert pp_cushion(exact_percent(3, 25), "<=", 15) == Fraction(3)
    assert pp_cushion(exact_percent(1, 30), "<=", 3.33) < 0


def test_satisfies_returns_none_when_undecidable():
    assert satisfies(None, "<=", 5) is None
    assert satisfies(exact_percent(1, 30), "<=", None) is None
    with pytest.raises(ValueError):
        satisfies(Fraction(1), "~=", 5)


# ------------------------------------------------------------ forecasting


def test_whole_outcome_block_reproduces_the_case_59_projections():
    """floor(135 x 160 / 1024.20) = 21 and floor(135 x 220 / 1024.20) = 28."""
    assert (
        whole_outcome_block(usd_to_cents(135), 160, usd_to_cents(1024.20)).projected_outcomes
        == 21
    )
    assert (
        whole_outcome_block(usd_to_cents(135), 220, usd_to_cents(1024.20)).projected_outcomes
        == 28
    )


def test_a_forecast_without_matched_history_is_unavailable():
    forecast = whole_outcome_block(usd_to_cents(135), None, usd_to_cents(1024.20))
    assert forecast.projected_outcomes is None
    assert forecast.status is MeasurementStatus.UNAVAILABLE


def test_linear_yield_refuses_to_extrapolate_too_far():
    with pytest.raises(UnsupportedExtrapolation):
        linear_yield(
            usd_to_cents(10_000), 12, usd_to_cents(72), max_extrapolation_multiple=Fraction(5)
        )


def test_a_projection_is_never_labelled_confirmed():
    for forecast in (
        linear_yield(usd_to_cents(100), 12, usd_to_cents(72)),
        whole_outcome_block(usd_to_cents(135), 160, usd_to_cents(1024.20)),
        quoted_booking(usd_to_cents(135), 21),
    ):
        assert forecast.status is MeasurementStatus.PROJECTED

"""Tests for CampaignPilot.

The headline test replays the 37 worked sample plans and requires an exact match
on the allocations, the unallocated budget and every decision-metric figure.
Run from the repository root:

    python -m pytest code/tests -q
"""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "code"))

from campaignpilot.agent import CampaignAgent
from campaignpilot.dataset import Dataset
from campaignpilot.evaluator import evaluate_plan
from campaignpilot.metrics import build_candidates, check_limit, round2
from campaignpilot.planner import build_projection_rollout, build_rollout
from campaignpilot.requirements import (
    parse_contribution_terms,
    parse_directives,
    project_outcomes,
)
from campaignpilot.writer import HEADER

DATASET = REPO_ROOT / "dataset"
csv.field_size_limit(10**7)


@pytest.fixture(scope="session")
def data() -> Dataset:
    return Dataset(DATASET)


@pytest.fixture(scope="session")
def sample_requests(data):
    return {r.case_id: r for r in data.load_requests(DATASET / "sample_marketing_requests.csv")}


@pytest.fixture(scope="session")
def sample_output():
    with (DATASET / "sample_output.csv").open("r", encoding="utf-8", newline="") as handle:
        return {row["case_id"]: row for row in csv.DictReader(handle)}


@pytest.fixture(scope="session")
def agent(data):
    return CampaignAgent(data, model=None, use_model=False)


def _plan_for(agent, request):
    return agent.plan(request)


# ----------------------------------------------------------------- loading


def test_dataset_loads_every_table(data):
    assert len(data.scopes) == 1239
    assert len(data.ads) == 221
    assert len(data.deliveries) == 2155
    assert len(data.outcome_reports) == 4571
    assert len(data.secondary_reports) == 2193
    assert len(data.briefs) == 30


def test_scored_requests_count(data):
    assert len(data.load_requests(DATASET / "marketing_requests.csv")) == 500


# ------------------------------------------------------------- cutoff rules


def test_pending_report_is_not_read_as_zero(data, sample_requests):
    """delivery_04's uninstall count is pending at the Jun 5 cutoff."""
    request = sample_requests["case_01"]
    candidates = {c.key: c for c in build_candidates(data, request)}
    seattle_text = candidates[("ad_12", "scope_29")]
    assert seattle_text.secondary.status == "pending"
    assert seattle_text.secondary.value is None
    assert seattle_text.secondary.meets_limit is None


def test_later_settled_report_is_invisible_before_its_date(data, sample_requests):
    """secondary-report_05 settles Jun 8 and must not reach a Jun 5 decision."""
    request = sample_requests["case_01"]
    visible = [
        r
        for r in data.secondary_by_delivery["delivery_04"]
        if r.reported_on <= request.as_of
    ]
    assert [r.report_id for r in visible] == ["secondary-report_04"]


def test_ad_limit_effective_after_cutoff_is_ignored(data):
    """case_59's next-cycle revision takes effect the day after the cutoff."""
    before = data.limit_for("scope_340", "ad_101", "2026-07-24")
    after = data.limit_for("scope_340", "ad_101", "2026-07-25")
    assert before.limit_id == "ad-limit_737"
    assert after.limit_id == "ad-limit_738"


# -------------------------------------------------------------- eligibility


def test_ineligible_scopes_are_never_funded(data, sample_requests, agent):
    """case_02's Chicago trap: the same city, an ineligible audience."""
    plan = _plan_for(agent, sample_requests["case_02"])
    eligible = {s.scope_id for s in data.eligible_scopes("case_02")}
    funded = {a["scope"]["scope_id"] for a in plan.allocations_json}
    assert funded <= eligible
    assert "scope_35" not in funded
    reported = {entry["scope"]["scope_id"] for entry in plan.decision_metrics_json}
    assert reported <= eligible


# --------------------------------------------------------------- arithmetic


def test_metric_helpers():
    assert round2(72 / 8) == 9.0
    assert round2(100.0 * 1 / 14) == 7.14
    assert check_limit(7.14, "<=", 8.0) is True
    assert check_limit(9.09, "<=", 8.0) is False
    assert check_limit(None, "<=", 8.0) is None
    assert check_limit(12.0, ">=", 10.0) is True


def test_projection_formula(data):
    """case_59: 160 outcomes over $1,024.20 of spend on a $135 reservation."""
    assert project_outcomes(135.0, 160, 1024.2) == 21
    assert parse_contribution_terms(
        "Contribution is $9.20 per qualifying order, before the per-order incentive."
    ) == 9.2
    assert parse_contribution_terms("no terms here") is None


def test_directive_parsing(data):
    requests = {r.case_id: r for r in data.load_requests(DATASET / "marketing_requests.csv")}
    projection = parse_directives(requests["case_59"])
    assert projection.projection_mode is True

    per_ad = parse_directives(requests["case_36"])
    assert per_ad.per_ad_value_usd == {"ad_09": 22.0, "ad_11": 25.0}

    priced = parse_directives(requests["case_121"])
    assert priced.test_media_per_arm_usd == 27.0
    assert priced.test_setup_fee_usd == 6.0
    assert priced.estimated_test_cost_usd == 60.0

    bar = parse_directives(requests["case_43"])
    assert bar.min_confirmed_outcomes == 9


# ------------------------------------------------- the calibration contract


def test_worked_samples_reproduce_exactly(data, sample_requests, sample_output, agent):
    """Every published sample plan, matched figure for figure."""
    allocation_mismatches = []
    metric_mismatches = []

    for case_id, request in sample_requests.items():
        plan = _plan_for(agent, request)
        expected = sample_output[case_id]

        got = sorted(
            (a["ad_variant_id"], a["scope"]["scope_id"], float(a["allocation_usd"]))
            for a in plan.allocations_json
        )
        want = sorted(
            (a["ad_variant_id"], a["scope"]["scope_id"], float(a["allocation_usd"]))
            for a in json.loads(expected["allocations_json"])
        )
        if got != want:
            allocation_mismatches.append((case_id, got, want))
        if abs(float(plan.unallocated_budget_usd) - float(expected["unallocated_budget_usd"])) > 0.011:
            allocation_mismatches.append(
                (case_id, plan.unallocated_budget_usd, expected["unallocated_budget_usd"])
            )

        mine = {
            (e["ad_variant_id"], e["scope"]["scope_id"]): e
            for e in plan.decision_metrics_json
        }
        gold = {
            (e["ad_variant_id"], e["scope"]["scope_id"]): e
            for e in json.loads(expected["decision_metrics_json"])
        }
        if set(mine) != set(gold):
            metric_mismatches.append((case_id, "candidate set", sorted(set(mine) ^ set(gold))))
            continue
        for key, want_entry in gold.items():
            got_entry = mine[key]
            for field in ("spend_usd", "qualifying_outcomes"):
                if want_entry.get(field) is not None:
                    assert got_entry.get(field) == pytest.approx(want_entry[field], abs=0.011), (
                        case_id,
                        key,
                        field,
                    )
            for side in ("primary", "secondary"):
                want_metric = want_entry[side]
                got_metric = got_entry[side]
                if want_metric["value"] is None:
                    if got_metric["value"] is not None:
                        metric_mismatches.append((case_id, key, f"{side} should be null"))
                elif got_metric["value"] is None or abs(
                    got_metric["value"] - want_metric["value"]
                ) > 0.011:
                    metric_mismatches.append(
                        (case_id, key, f"{side} {got_metric['value']} != {want_metric['value']}")
                    )
                if got_metric["status"] != want_metric["status"]:
                    metric_mismatches.append(
                        (case_id, key, f"{side} status {got_metric['status']} != {want_metric['status']}")
                    )
            if got_entry["secondary"]["meets_limit"] != want_entry["secondary"]["meets_limit"]:
                metric_mismatches.append((case_id, key, "meets_limit"))

    assert not allocation_mismatches, allocation_mismatches[:5]
    assert not metric_mismatches, metric_mismatches[:8]


# --------------------------------------------------------------- the output


def test_writer_header_matches_the_contract():
    expected = (DATASET / "output.csv").read_text(encoding="utf-8").splitlines()[0]
    assert ",".join(HEADER) == expected


def test_plans_pass_the_evaluator(data, sample_requests, agent):
    for request in sample_requests.values():
        verdict = evaluate_plan(data, _plan_for(agent, request))
        assert not verdict.objective_failures, (request.case_id, verdict.objective_failures)


def test_json_cells_are_single_line_arrays_of_objects(data, sample_requests, agent):
    for request in sample_requests.values():
        row = _plan_for(agent, request).row()
        for column in HEADER:
            if not column.endswith("_json"):
                continue
            assert "\n" not in row[column]
            value = json.loads(row[column])
            assert isinstance(value, list)
            assert all(isinstance(item, dict) for item in value)


def test_budget_identity_holds_on_every_sample(data, sample_requests, agent):
    for request in sample_requests.values():
        plan = _plan_for(agent, request)
        allocated = sum(float(a["allocation_usd"]) for a in plan.allocations_json)
        assert allocated + float(plan.unallocated_budget_usd) == pytest.approx(
            float(request.budget_usd), abs=0.011
        )
        assert float(plan.unallocated_budget_usd) >= -0.011


def test_proposed_comparisons_carry_a_null_id(data, sample_requests, agent):
    for request in sample_requests.values():
        for comparison in _plan_for(agent, request).comparisons_json:
            if comparison["status"] == "proposed":
                assert comparison["comparison_id"] is None
                assert len(comparison["arms"]) >= 2
                assert comparison["decision_rule"]
            else:
                assert comparison["comparison_id"]
                assert comparison["finding"]

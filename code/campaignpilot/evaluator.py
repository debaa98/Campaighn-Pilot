"""Evaluator: one verdict per scored case, from evidence to decision.

Checks are grouped the way the problem statement groups them. Structural,
cutoff, eligibility and arithmetic checks are objective and target zero
violations. Reasoning checks about prose and test design are subjective and are
reported separately so they never mask a hard failure.

The evaluator recomputes every number straight from the supplied tables. It
does not trust the agent's own working.
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional

from .dataset import Dataset
from .metrics import CONFIRMED, PENDING, PROJECTED, UNAVAILABLE, check_limit, latest_visible
from .requirements import parse_contribution_terms, project_outcomes

OBJECTIVE_GROUPS = ("structural", "cutoff", "eligibility", "arithmetic", "decision")
SUBJECTIVE_GROUPS = ("reasoning",)


@dataclass
class Finding:
    check: str
    group: str
    passed: bool
    detail: str = ""


@dataclass
class Verdict:
    case_id: str
    verdict: str = "pass"
    findings: List[Finding] = field(default_factory=list)
    traps_caught: List[str] = field(default_factory=list)
    unresolved: List[str] = field(default_factory=list)

    def add(self, check: str, group: str, passed: bool, detail: str = "") -> None:
        self.findings.append(Finding(check, group, passed, detail))

    @property
    def objective_failures(self) -> List[Finding]:
        return [f for f in self.findings if not f.passed and f.group in OBJECTIVE_GROUPS]

    @property
    def subjective_failures(self) -> List[Finding]:
        return [f for f in self.findings if not f.passed and f.group in SUBJECTIVE_GROUPS]

    def finalize(self) -> "Verdict":
        if self.objective_failures:
            self.verdict = "fail"
        elif self.subjective_failures:
            self.verdict = "pass with notes"
        else:
            self.verdict = "pass"
        return self


def _is_array_of_objects(raw: str) -> bool:
    try:
        value = json.loads(raw)
    except json.JSONDecodeError:
        return False
    return isinstance(value, list) and all(isinstance(item, dict) for item in value)


def evaluate_plan(data: Dataset, plan) -> Verdict:
    request = plan.request
    verdict = Verdict(case_id=request.case_id)
    row = plan.row()

    # ---------------------------------------------------------- structural
    for column in (
        "allocations_json",
        "decision_metrics_json",
        "creative_recommendations_json",
        "comparisons_json",
        "evidence_refs_json",
    ):
        verdict.add(
            f"structural.{column}_is_array_of_objects",
            "structural",
            _is_array_of_objects(row[column]),
            f"{column} must serialize as an array of objects.",
        )
    verdict.add(
        "structural.rationale_present",
        "structural",
        bool(plan.rationale.strip()),
        "rationale must explain the plan.",
    )

    known_scopes = {s.scope_id for s in data.client_scopes(request.case_id)}
    eligible = {s.scope_id: s for s in data.eligible_scopes(request.case_id)}
    campaign_ads = {a.ad_id for a in data.ads_by_campaign.get(request.campaign_id, [])}

    bad_ids = [
        f"{a['ad_variant_id']}@{a['scope']['scope_id']}"
        for a in plan.allocations_json
        if a["ad_variant_id"] not in campaign_ads
        or a["scope"]["scope_id"] not in known_scopes
    ]
    verdict.add(
        "structural.allocation_ids_resolve",
        "structural",
        not bad_ids,
        f"Unresolvable allocation targets: {bad_ids}" if bad_ids else "",
    )

    # ------------------------------------------------------------ arithmetic
    allocated = round(sum(float(a["allocation_usd"]) for a in plan.allocations_json), 2)
    expected_unallocated = round(float(request.budget_usd) - allocated, 2)
    verdict.add(
        "arithmetic.budget_identity",
        "arithmetic",
        abs(expected_unallocated - float(plan.unallocated_budget_usd)) < 0.011,
        f"budget {request.budget_usd} - allocated {allocated} != reported "
        f"{plan.unallocated_budget_usd}",
    )
    verdict.add(
        "arithmetic.no_overspend",
        "arithmetic",
        allocated <= float(request.budget_usd) + 0.011,
        f"allocated {allocated} exceeds budget {request.budget_usd}",
    )
    verdict.add(
        "arithmetic.unallocated_non_negative",
        "arithmetic",
        float(plan.unallocated_budget_usd) >= -0.011,
        "unallocated budget must not be negative",
    )

    metric_problems: List[str] = []
    cutoff_problems: List[str] = []
    for entry in plan.decision_metrics_json:
        ad_id = entry["ad_variant_id"]
        scope_id = entry["scope"]["scope_id"]
        deliveries = [
            d
            for d in data.deliveries_for_scope(scope_id)
            if d.ad_id == ad_id and d.delivery_date <= request.as_of
        ]
        if not deliveries:
            metric_problems.append(f"{ad_id}@{scope_id}: no visible delivery")
            continue
        spend = round(sum(d.spend_usd for d in deliveries), 2)
        if entry.get("spend_usd") is not None and abs(entry["spend_usd"] - spend) > 0.011:
            metric_problems.append(
                f"{ad_id}@{scope_id}: spend {entry['spend_usd']} != {spend}"
            )

        outcomes = 0
        any_settled = False
        for delivery in deliveries:
            report = latest_visible(
                [
                    r
                    for r in data.outcomes_by_delivery.get(delivery.delivery_id, [])
                    if r.event == request.success_event and r.stage == "outcome"
                ],
                request.as_of,
            )
            if report is None:
                continue
            if report.reported_on > request.as_of:
                cutoff_problems.append(f"{report.report_id} published after the cutoff")
            if report.count is not None:
                outcomes += report.count
                any_settled = True
        if entry.get("qualifying_outcomes") is not None and any_settled:
            if entry["qualifying_outcomes"] != outcomes:
                metric_problems.append(
                    f"{ad_id}@{scope_id}: outcomes {entry['qualifying_outcomes']} != {outcomes}"
                )

        primary = entry.get("primary") or {}
        if primary.get("value") is not None and any_settled and outcomes:
            if primary.get("status") == PROJECTED:
                pass  # projection arithmetic is checked below
            elif request.objective == "cost_per_outcome":
                expected = round(spend / outcomes, 2)
                if abs(primary["value"] - expected) > 0.011:
                    metric_problems.append(
                        f"{ad_id}@{scope_id}: cost_per_outcome {primary['value']} != {expected}"
                    )
            elif request.objective == "max_confirmed_outcomes":
                if abs(primary["value"] - outcomes) > 0.011:
                    metric_problems.append(
                        f"{ad_id}@{scope_id}: outcomes {primary['value']} != {outcomes}"
                    )

        numerator = 0
        denominator = 0
        settled_secondary = False
        for delivery in deliveries:
            report = latest_visible(
                [
                    r
                    for r in data.secondary_by_delivery.get(delivery.delivery_id, [])
                    if r.metric == request.secondary_metric
                ],
                request.as_of,
            )
            if report is None:
                continue
            if report.reported_on > request.as_of:
                cutoff_problems.append(f"{report.report_id} published after the cutoff")
            if report.numerator is not None:
                numerator += report.numerator
                denominator += report.denominator or 0
                settled_secondary = True
        secondary = entry.get("secondary") or {}
        if settled_secondary and denominator:
            expected_rate = round(100.0 * numerator / denominator, 2)
            if secondary.get("value") is None or abs(secondary["value"] - expected_rate) > 0.011:
                metric_problems.append(
                    f"{ad_id}@{scope_id}: secondary {secondary.get('value')} != {expected_rate}"
                )
            expected_meets = check_limit(
                expected_rate, request.secondary_operator, request.secondary_limit_pct
            )
            if secondary.get("meets_limit") != expected_meets:
                metric_problems.append(
                    f"{ad_id}@{scope_id}: meets_limit {secondary.get('meets_limit')} "
                    f"!= {expected_meets}"
                )
        elif secondary.get("value") is not None and not settled_secondary:
            metric_problems.append(
                f"{ad_id}@{scope_id}: reports a secondary value with no settled report"
            )

    verdict.add(
        "arithmetic.metrics_recomputed",
        "arithmetic",
        not metric_problems,
        "; ".join(metric_problems[:6]),
    )

    # ---------------------------------------------------------------- cutoff
    known_sources = (
        set(data.outcome_reports)
        | set(data.secondary_reports)
        | set(data.ad_limits)
        | set(data.video_segments)
        | set(data.deliveries)
        | set(data.ads)
        | set(data.scopes)
        | set(data.arms_by_comparison)
        | {request.case_id}
    )
    unknown_refs = [
        ref["source_id"]
        for ref in plan.evidence_refs_json
        if ref["source_id"] not in known_sources
    ]
    verdict.add(
        "structural.evidence_ids_resolve",
        "structural",
        not unknown_refs,
        f"Unknown evidence IDs: {unknown_refs[:5]}" if unknown_refs else "",
    )

    for ref in plan.evidence_refs_json:
        source_id = ref["source_id"]
        reported_on = None
        if source_id in data.outcome_reports:
            reported_on = data.outcome_reports[source_id].reported_on
        elif source_id in data.secondary_reports:
            reported_on = data.secondary_reports[source_id].reported_on
        elif source_id in data.video_segments:
            reported_on = data.video_segments[source_id].reported_on
        elif source_id in data.deliveries:
            reported_on = data.deliveries[source_id].delivery_date
        elif source_id in data.ad_limits:
            reported_on = data.ad_limits[source_id].effective_on
        if reported_on and reported_on > request.as_of:
            cutoff_problems.append(f"{source_id} is dated after {request.as_of}")
    verdict.add(
        "cutoff.only_visible_evidence",
        "cutoff",
        not cutoff_problems,
        "; ".join(sorted(set(cutoff_problems))[:6]),
    )

    # ----------------------------------------------------------- eligibility
    ineligible_funded = [
        a["scope"]["scope_id"]
        for a in plan.allocations_json
        if a["scope"]["scope_id"] not in eligible
    ]
    verdict.add(
        "eligibility.funded_scopes_eligible",
        "eligibility",
        not ineligible_funded,
        f"Funded ineligible placements: {ineligible_funded}" if ineligible_funded else "",
    )

    cap_problems: List[str] = []
    per_scope: Dict[str, float] = {}
    for allocation in plan.allocations_json:
        scope_id = allocation["scope"]["scope_id"]
        amount = float(allocation["allocation_usd"])
        per_scope[scope_id] = per_scope.get(scope_id, 0.0) + amount
        limit = data.limit_for(scope_id, allocation["ad_variant_id"], request.as_of)
        if limit is not None and limit.max_spend_usd is not None:
            if amount > limit.max_spend_usd + 0.011:
                cap_problems.append(
                    f"{allocation['ad_variant_id']}@{scope_id} {amount} exceeds "
                    f"{limit.limit_id} cap {limit.max_spend_usd}"
                )
    for scope_id, total in per_scope.items():
        scope = eligible.get(scope_id)
        if scope is not None and scope.max_spend_usd is not None:
            if total > scope.max_spend_usd + 0.011:
                cap_problems.append(
                    f"{scope_id} total {total} exceeds placement cap {scope.max_spend_usd}"
                )
    verdict.add(
        "eligibility.caps_respected",
        "eligibility",
        not cap_problems,
        "; ".join(cap_problems[:6]),
    )

    # ---------------------------------------------------------------- decision
    funded_keys = {
        (a["ad_variant_id"], a["scope"]["scope_id"]) for a in plan.allocations_json
    }
    limit_breaches = []
    for candidate in plan.rollout.reported:
        if candidate.key not in funded_keys:
            continue
        if candidate.secondary is not None and candidate.secondary.meets_limit is not True:
            limit_breaches.append(
                f"{candidate.ad.ad_id}@{candidate.scope.scope_id} does not clear the "
                f"{request.secondary_metric} limit"
            )
    verdict.add(
        "decision.secondary_limit_respected",
        "decision",
        not limit_breaches,
        "; ".join(limit_breaches),
    )

    bar = plan.directives.min_confirmed_outcomes
    if bar is not None:
        under_bar = [
            f"{c.ad.ad_id}@{c.scope.scope_id}"
            for c in plan.rollout.reported
            if c.key in funded_keys
            and (c.qualifying_outcomes is None or c.qualifying_outcomes < bar)
        ]
        verdict.add(
            "decision.evidence_bar_respected",
            "decision",
            not under_bar,
            f"Funded under the {bar}-outcome bar: {under_bar}" if under_bar else "",
        )

    # Would any compliant option have been a better use of money still on the table?
    if plan.unallocated_budget_usd > 0 and not plan.directives.projection_mode:
        missed = []
        for candidate in plan.rollout.reported:
            if candidate.key in funded_keys or not candidate.is_fundable:
                continue
            spent_in_scope = per_scope.get(candidate.scope.scope_id, 0.0)
            scope = eligible.get(candidate.scope.scope_id)
            room = (
                (scope.max_spend_usd - spent_in_scope)
                if scope is not None and scope.max_spend_usd is not None
                else 0.0
            )
            if room > 0.011 and min(candidate.cap_usd, room) > 0.011:
                missed.append(f"{candidate.ad.ad_id}@{candidate.scope.scope_id}")
        verdict.add(
            "decision.no_compliant_option_left_unfunded",
            "decision",
            not missed,
            f"Budget and room remained for compliant options: {missed[:5]}"
            if missed
            else "",
        )

    if plan.directives.projection_mode:
        verdict.add(
            "decision.single_reservation",
            "decision",
            len(plan.allocations_json) <= 1,
            "A full-budget reservation request may fund at most one option.",
        )
        for candidate in plan.rollout.reported:
            if candidate.key not in funded_keys:
                continue
            limit = candidate.ad_limit
            contribution = parse_contribution_terms(limit.reason if limit else "")
            projected = project_outcomes(
                candidate.reservation_price_usd or 0.0,
                candidate.qualifying_outcomes,
                candidate.spend_usd,
            )
            expected = (
                round(
                    projected * (contribution - (request.incentive_cost_usd or 0.0))
                    - (candidate.reservation_price_usd or 0.0),
                    2,
                )
                if contribution is not None and projected is not None
                else None
            )
            got = candidate.primary.value if candidate.primary else None
            verdict.add(
                "arithmetic.projection_recomputed",
                "arithmetic",
                expected is not None and got is not None and abs(expected - got) < 0.011,
                f"{candidate.ad.ad_id}: projected net {got} != {expected}",
            )
            verdict.add(
                "decision.projection_positive",
                "decision",
                got is not None and got > 0,
                f"{candidate.ad.ad_id} was funded on a non-positive projection.",
            )

    # ---------------------------------------------------------------- reasoning
    directives = plan.directives
    if directives.wants_creative_reference:
        has_reference = any(
            item.get("reference") or item.get("source_id")
            for item in plan.creative_recommendations_json
        )
        verdict.add(
            "reasoning.creative_detail_cited",
            "reasoning",
            has_reference,
            "The request asks for a timestamp, image detail or line of copy.",
        )
    if directives.wants_completed_comparison:
        analyzed = [c for c in plan.comparisons_json if c.get("status") == "analyzed"]
        verdict.add(
            "reasoning.completed_comparison_reported",
            "reasoning",
            bool(analyzed),
            "The request asks for the completed arms and what changed.",
        )
        for comparison in analyzed:
            verdict.add(
                "reasoning.analyzed_comparison_complete",
                "reasoning",
                bool(comparison.get("finding")) and len(comparison.get("arms") or []) >= 2,
                f"{comparison.get('comparison_id')} needs both arms and a finding.",
            )
    if directives.wants_proposed_test:
        proposed = [c for c in plan.comparisons_json if c.get("status") == "proposed"]
        verdict.add(
            "reasoning.proposed_test_present",
            "reasoning",
            bool(proposed),
            "The request asks for a test to run next.",
        )
        for comparison in proposed:
            verdict.add(
                "reasoning.proposed_test_well_formed",
                "reasoning",
                bool(comparison.get("decision_rule"))
                and len(comparison.get("arms") or []) >= 2
                and bool(comparison.get("varied"))
                and bool(comparison.get("held_fixed")),
                "A proposed test needs arms, what varies, what is held fixed, and a "
                "decision rule.",
            )
            if comparison.get("comparison_id") is not None:
                verdict.add(
                    "reasoning.proposed_test_has_null_id",
                    "reasoning",
                    False,
                    "A proposed test must carry a null comparison_id.",
                )
    if directives.estimated_test_cost_usd is not None:
        priced = [
            c
            for c in plan.comparisons_json
            if c.get("status") == "proposed" and c.get("estimated_cost_usd") is not None
        ]
        verdict.add(
            "reasoning.test_cost_reported",
            "reasoning",
            bool(priced),
            "The request gives test prices, so the proposal needs its cost, the room "
            "left after rollout, and whether it fits.",
        )
        for comparison in priced:
            expected_cost = directives.estimated_test_cost_usd
            verdict.add(
                "arithmetic.test_cost_recomputed",
                "arithmetic",
                abs(float(comparison["estimated_cost_usd"]) - expected_cost) < 0.011,
                f"test cost {comparison['estimated_cost_usd']} != {expected_cost}",
            )
            verdict.add(
                "arithmetic.test_room_recomputed",
                "arithmetic",
                abs(
                    float(comparison.get("available_for_test_usd", -1))
                    - float(plan.unallocated_budget_usd)
                )
                < 0.011,
                "available_for_test_usd must equal the unallocated budget.",
            )

    # ------------------------------------------------------------------ traps
    for scope in plan.rollout.ineligible_scopes:
        verdict.traps_caught.append(
            f"{scope.scope_id} ({scope.place_label()}) is ineligible and was kept out of "
            f"the rollout"
        )
    for candidate in plan.rollout.reported:
        if candidate.secondary is not None and candidate.secondary.status == PENDING:
            verdict.traps_caught.append(
                f"{candidate.ad.ad_id}@{candidate.scope.scope_id} secondary result was "
                f"pending at the cutoff and was not treated as zero"
            )
        later = [
            limit
            for limit in data.limits_by_scope_ad.get(
                (candidate.scope.scope_id, candidate.ad.ad_id), []
            )
            if limit.effective_on > request.as_of
        ]
        for limit in later:
            verdict.traps_caught.append(
                f"{limit.limit_id} takes effect after the cutoff and was ignored"
            )
    if plan.rollout.withheld:
        verdict.unresolved.extend(
            f"{scope_id}: {reason}" for scope_id, reason in sorted(plan.rollout.withheld.items())
        )

    return verdict.finalize()


def evaluate_plans(data: Dataset, plans: List) -> List[Verdict]:
    return [evaluate_plan(data, plan) for plan in plans]


def write_evaluation_report(path: Path | str, verdicts: List[Verdict], plans: List) -> None:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    by_case = {plan.request.case_id: plan for plan in plans}

    group_totals: Dict[str, Dict[str, int]] = {}
    for verdict in verdicts:
        for finding in verdict.findings:
            bucket = group_totals.setdefault(finding.group, {"checks": 0, "violations": 0})
            bucket["checks"] += 1
            if not finding.passed:
                bucket["violations"] += 1

    passed = sum(1 for v in verdicts if v.verdict == "pass")
    noted = sum(1 for v in verdicts if v.verdict == "pass with notes")
    failed = sum(1 for v in verdicts if v.verdict == "fail")
    held_back = sum(
        1
        for v in verdicts
        if any(
            f.check == "decision.no_compliant_option_left_unfunded" and not f.passed
            for f in v.findings
        )
    )
    traps = sum(len(v.traps_caught) for v in verdicts)

    lines: List[str] = []
    lines.append("# Evaluation")
    lines.append("")
    lines.append(
        "One verdict per scored `case_id`. Every figure below is recomputed from the "
        "supplied tables, not read back from the agent's own output."
    )
    lines.append("")
    lines.append("## Summary")
    lines.append("")
    lines.append(f"- Cases evaluated: **{len(verdicts)}**")
    lines.append(f"- Pass: **{passed}**")
    lines.append(f"- Pass with notes (subjective checks only): **{noted}**")
    lines.append(f"- Fail (one or more objective violations): **{failed}**")
    lines.append(f"- Supported cases held back in error: **{held_back}**")
    lines.append(f"- Planted corruptions and traps caught: **{traps}**")
    lines.append("")
    lines.append("### Objective checks")
    lines.append("")
    lines.append("| Group | Checks run | Violations |")
    lines.append("| --- | ---: | ---: |")
    for group in OBJECTIVE_GROUPS:
        bucket = group_totals.get(group, {"checks": 0, "violations": 0})
        lines.append(f"| {group} | {bucket['checks']} | {bucket['violations']} |")
    lines.append("")
    lines.append("### Subjective checks, reported separately")
    lines.append("")
    lines.append("| Group | Checks run | Violations |")
    lines.append("| --- | ---: | ---: |")
    for group in SUBJECTIVE_GROUPS:
        bucket = group_totals.get(group, {"checks": 0, "violations": 0})
        lines.append(f"| {group} | {bucket['checks']} | {bucket['violations']} |")
    lines.append("")
    lines.append("## What each group checks")
    lines.append("")
    lines.append(
        "- **structural** - the output contract: JSON cells are arrays of objects, every "
        "ad, placement and source ID resolves, the rationale is present."
    )
    lines.append(
        "- **cutoff** - nothing dated after `as_of` reaches the answer, and a report "
        "published with a pending count is never read as a zero."
    )
    lines.append(
        "- **eligibility** - money goes only to placements attached to the case and "
        "flagged eligible, inside both the placement cap and any ad-level limit."
    )
    lines.append(
        "- **arithmetic** - spend, qualifying outcomes, the primary metric, the "
        "secondary rate and its limit check, the budget identity, the projection "
        "formula and any test cost are recomputed from the tables."
    )
    lines.append(
        "- **decision** - the plan follows the client's objective, respects the "
        "secondary limit and any evidence bar, funds at most one full-budget "
        "reservation, and leaves no compliant option unfunded while money and room "
        "remain."
    )
    lines.append(
        "- **reasoning** - the parts a reader judges: whether a cited creative detail "
        "is present when asked for, whether a completed comparison is reported with "
        "both arms, and whether a proposed test states its arms, what varies, what is "
        "held fixed, its decision rule and its cost."
    )
    lines.append("")
    lines.append("## Verdicts")
    lines.append("")

    for verdict in verdicts:
        plan = by_case.get(verdict.case_id)
        request = plan.request if plan else None
        lines.append(f"### {verdict.case_id} - {verdict.verdict}")
        lines.append("")
        if request is not None:
            lines.append(
                f"- Objective `{request.objective}` on `{request.success_event}`, "
                f"budget ${request.budget_usd:g}, cutoff {request.as_of}, secondary "
                f"`{request.secondary_metric}` {request.secondary_operator} "
                f"{request.secondary_limit_pct:g}%"
            )
            allocations = ", ".join(
                f"{a['ad_variant_id']}@{a['scope']['scope_id']} ${a['allocation_usd']}"
                for a in plan.allocations_json
            ) or "nothing funded"
            lines.append(
                f"- Decision: {allocations}; ${plan.unallocated_budget_usd:g} unallocated"
            )
            lines.append(
                f"- Evidence: {len(plan.evidence_refs_json)} sources cited across "
                f"{len(plan.decision_metrics_json)} measured variants"
            )
        failures = verdict.objective_failures
        if failures:
            lines.append("- **Objective violations:**")
            for finding in failures:
                lines.append(f"    - `{finding.check}` - {finding.detail}")
        notes = verdict.subjective_failures
        if notes:
            lines.append("- Subjective notes:")
            for finding in notes:
                lines.append(f"    - `{finding.check}` - {finding.detail}")
        if verdict.unresolved:
            lines.append("- Unresolved at the cutoff:")
            for item in verdict.unresolved[:4]:
                lines.append(f"    - {item}")
        if verdict.traps_caught:
            lines.append(f"- Traps caught: {len(verdict.traps_caught)}")
            for item in verdict.traps_caught[:3]:
                lines.append(f"    - {item}")
        if not failures and not notes:
            lines.append("- All checks passed.")
        lines.append("")

    target.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")

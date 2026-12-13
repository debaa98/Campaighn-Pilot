"""The agent loop: one campaign plan per scored request.

Order of work per case, which is also the order the evaluator checks:
retrieve the brief and scopes, measure every variant at the cutoff, decide the
rollout deterministically, inspect the creative, then write the client-facing
narrative - with a model when one is configured, from the computed plan when
not.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from typing import Dict, List, Optional

from .creative import campaign_reads, completed_comparisons, peer_reads
from .dataset import Dataset
from .evidence import build_evidence
from .metrics import Candidate, build_candidates
from .model import Request
from .narrative import (
    SYSTEM_PROMPT,
    build_pack,
    deterministic_narrative,
    sanitize_model_output,
)
from .planner import Rollout, build_projection_rollout, build_rollout

try:
    from optimization.plan import optimize_rollout

    _SOLVER_AVAILABLE = True
except ImportError:  # scipy absent: the greedy queue still runs
    optimize_rollout = None  # type: ignore[assignment]
    _SOLVER_AVAILABLE = False
from .requirements import Directives, parse_directives


@dataclass
class CasePlan:
    """The finished plan plus the trace the evaluator reads."""

    request: Request
    directives: Directives
    rollout: Rollout
    allocations_json: List[dict] = field(default_factory=list)
    unallocated_budget_usd: float = 0.0
    decision_metrics_json: List[dict] = field(default_factory=list)
    creative_recommendations_json: List[dict] = field(default_factory=list)
    comparisons_json: List[dict] = field(default_factory=list)
    evidence_refs_json: List[dict] = field(default_factory=list)
    rationale: str = ""
    trace: dict = field(default_factory=dict)

    def row(self) -> dict:
        return {
            "case_id": self.request.case_id,
            "allocations_json": _compact(self.allocations_json),
            "unallocated_budget_usd": _number(self.unallocated_budget_usd),
            "decision_metrics_json": _compact(self.decision_metrics_json),
            "creative_recommendations_json": _compact(self.creative_recommendations_json),
            "comparisons_json": _compact(self.comparisons_json),
            "evidence_refs_json": _compact(self.evidence_refs_json),
            "rationale": self.rationale,
        }


def _compact(value) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def _number(value: float):
    if value is None:
        return 0
    return int(value) if float(value).is_integer() else round(float(value), 2)


class CampaignAgent:
    def __init__(
        self,
        data: Dataset,
        model=None,
        use_model: bool = True,
        use_solver: bool = True,
    ):
        self.data = data
        self.model = model
        self.use_model = use_model and model is not None and getattr(model, "available", False)
        self.solver_enabled = use_solver and _SOLVER_AVAILABLE

    def plan(self, request: Request) -> CasePlan:
        data = self.data
        directives = parse_directives(request)

        # 1. Retrieve and measure.
        candidates: List[Candidate] = build_candidates(
            data,
            request,
            value_per_outcome=request.outcome_value_usd,
            per_ad_value=directives.per_ad_value_usd,
        )

        # 2. Decide the rollout.
        #
        # The reservation path runs first because it fills the projection
        # fields the compiler reads. The decision itself is then made by the
        # mixed-integer solver, with the greedy queue running alongside as an
        # independent second method; any disagreement is recorded on the case.
        if directives.projection_mode:
            build_projection_rollout(request, candidates, directives, data)
        if self.solver_enabled:
            rollout, problem, allocation = optimize_rollout(
                request, candidates, directives, data
            )
            solver_detail = {
                "policy": allocation.policy.value,
                "status": allocation.status,
                "binding_constraints": allocation.binding_constraints,
                "expected_outcomes": round(float(allocation.expected_outcomes), 4),
                "net_value_usd": round(float(allocation.net_value_cents) / 100, 2),
                "options_compiled": len(problem.options),
                "options_rejected": len(problem.rejections),
                "cross_check_disagreement": rollout.cross_check_disagreement,
            }
        else:
            if directives.projection_mode:
                rollout = build_projection_rollout(request, candidates, directives, data)
            else:
                rollout = build_rollout(request, candidates, directives)
            solver_detail = {"policy": "greedy_efficiency_queue", "status": "solver disabled"}

        # 3. Inspect the creative.
        reads = campaign_reads(data, request, rollout.reported)
        peers = peer_reads(data, request) if directives.wants_peer_idea else []

        # 4. Write the narrative.
        fallback = deterministic_narrative(
            data, request, rollout, directives, reads, peers
        )
        narrative = fallback
        model_note: Optional[str] = None
        if self.use_model:
            pack, images = build_pack(
                data, request, rollout, directives, reads, peers
            )
            payload, record = self.model.complete_json(
                system=SYSTEM_PROMPT,
                user_text=pack,
                purpose=f"plan:{request.case_id}",
                images=images,
            )
            if payload is not None:
                narrative = sanitize_model_output(
                    payload, data, request, rollout, directives, fallback
                )
            else:
                model_note = record.error or "no usable model response"

        # 5. Assemble the record.
        plan = CasePlan(
            request=request,
            directives=directives,
            rollout=rollout,
            allocations_json=[a.to_json() for a in rollout.allocations],
            unallocated_budget_usd=rollout.unallocated_budget_usd,
            decision_metrics_json=[
                c.decision_metrics_json()
                for c in sorted(
                    rollout.reported, key=lambda c: (c.scope.scope_id, c.ad.ad_id)
                )
            ],
            creative_recommendations_json=narrative["creative_recommendations"],
            comparisons_json=narrative["comparisons"],
            rationale=narrative["rationale"],
        )

        builder = build_evidence(data, request, rollout)
        for addition in narrative.get("evidence_additions", []):
            builder.add(addition["source_id"], addition["detail"])
        for item in plan.creative_recommendations_json:
            source_id = item.get("source_id")
            if source_id:
                builder.add(source_id, f"Creative detail behind the {item['element']} recommendation.")
        for comparison in plan.comparisons_json:
            if comparison.get("comparison_id"):
                builder.add(
                    comparison["comparison_id"],
                    "Completed comparison used to explain what the arms showed.",
                )
        plan.evidence_refs_json = builder.to_json()

        plan.trace = {
            "case_id": request.case_id,
            "campaign_id": request.campaign_id,
            "as_of": request.as_of,
            "objective": request.objective,
            "directives": directives.as_dict(),
            "retrieved": {
                "brief": data.briefs.get(request.campaign_id).path
                if request.campaign_id in data.briefs
                else None,
                "client_scopes": [s.scope_id for s in data.client_scopes(request.case_id)],
                "eligible_scopes": [s.scope_id for s in data.eligible_scopes(request.case_id)],
                "candidates": [f"{c.ad.ad_id}@{c.scope.scope_id}" for c in rollout.reported],
                "delivery_ids": sorted(
                    {d.delivery_id for c in rollout.reported for d in c.deliveries}
                ),
                "outcome_report_ids": sorted(
                    {r for c in rollout.reported for r in c.outcome_report_ids}
                ),
                "secondary_report_ids": sorted(
                    {r for c in rollout.reported for r in c.secondary_report_ids}
                ),
                "completed_comparisons": [
                    f["comparison_id"]
                    for f in completed_comparisons(data, request, rollout.reported)
                ],
            },
            "decision": {
                "allocations": plan.allocations_json,
                "unallocated_budget_usd": plan.unallocated_budget_usd,
                "why_unfunded": rollout.withheld,
                "notes": rollout.notes,
                "solver": solver_detail,
            },
            "narrative_source": narrative.get("source", "deterministic"),
            "model_note": model_note,
        }
        return plan

"""Client-facing narrative: rationale, creative recommendations, comparisons.

Two producers share one shape. :func:`deterministic_narrative` writes directly
from the computed plan and always runs; the model layer may then replace the
prose and add creative judgement. Numbers are never taken from the model - the
prompt supplies them already computed, and anything the model returns that is
not a recognised ad, scope, or source ID is dropped.
"""

from __future__ import annotations

import json
from typing import Dict, List, Optional, Tuple

from .creative import CreativeRead, completed_comparisons
from .dataset import Dataset
from .evidence import EvidenceBuilder, metric_label, money, objective_label, pretty_date
from .metrics import CONFIRMED, PENDING, PROJECTED, Candidate
from .model import Request
from .planner import Rollout
from .requirements import Directives

SYSTEM_PROMPT = """You advise a marketing agency on where to spend a client's remaining campaign budget.

An allocation engine has already decided the rollout and computed every number \
from the client's own records. Your job is the judgement the records cannot \
settle: reading the creative, designing a comparison, and writing the client's \
explanation.

Rules you must follow.
1. Never contradict, recompute or restate a different value than the figures in \
EVIDENCE. They are authoritative. Quote them as given.
2. Use only evidence dated on or before the cutoff. Anything later does not exist \
for today's decision.
3. Cite real identifiers only: ad IDs, scope IDs, report IDs and segment IDs that \
appear in EVIDENCE. Never invent one.
4. A completed comparison supports a claim about a specific element only when the \
arms isolate that element. If several things changed, say the result compares the \
full ads.
5. A proposed test is a plan for later, never a commitment of today's money.
6. Write for a busy account lead: plain sentences, concrete figures, no filler and \
no restating the question.

Reply with a single JSON object and nothing else:
{
  "rationale": "2-4 sentences: what to fund, why it fits the objective, and how the secondary limit is respected. Name the binding constraint when money is left unallocated.",
  "creative_recommendations": [
    {"ad_variant_id": "ad_12 or null for a brand-new idea",
     "element": "the exact part, e.g. video opening, primary copy, cup count, CTA label",
     "proposed_change": "what to do, in one sentence",
     "reference": "the timestamp, image detail or line of copy that supports it, or null",
     "reason": "the evidence-backed reason, or null",
     "source_id": "the EVIDENCE id behind it, or null"}
  ],
  "comparisons": [
    {"status": "analyzed or proposed",
     "comparison_id": "the real id for analyzed, null for proposed",
     "arms": ["arm_01","arm_02"] for analyzed, or two short arm names for proposed,
     "varied": ["what differs"],
     "held_fixed": ["what stays the same"],
     "finding": "analyzed only: what the test showed, with both arms' primary and secondary results",
     "decision_rule": "proposed only: the result on the primary and secondary metrics that would change the plan"}
  ],
  "evidence_additions": [{"source_id": "an EVIDENCE id you relied on", "detail": "the claim it supports"}]
}
Use [] for a section the request does not ask for. Do not pad."""


# --------------------------------------------------------------- the pack


def _candidate_pack(request: Request, candidate: Candidate, funded: bool) -> dict:
    payload = {
        "ad_variant_id": candidate.ad.ad_id,
        "scope_id": candidate.scope.scope_id,
        "place": candidate.scope.place_label(),
        "funded": funded,
        "observed_spend_usd": candidate.spend_usd,
        "qualifying_outcomes": candidate.qualifying_outcomes,
        "primary": candidate.primary.to_json() if candidate.primary else None,
        "secondary": candidate.secondary.to_json() if candidate.secondary else None,
        "spendable_cap_usd": candidate.cap_usd,
        "outcome_report_ids": candidate.outcome_report_ids,
        "secondary_report_ids": candidate.secondary_report_ids,
        "delivery_ids": [d.delivery_id for d in candidate.deliveries],
    }
    if candidate.blocked_reason:
        payload["not_fundable_because"] = candidate.blocked_reason
    if candidate.ad_limit is not None:
        payload["ad_limit"] = {
            "limit_id": candidate.ad_limit.limit_id,
            "max_spend_usd": candidate.ad_limit.max_spend_usd,
            "reason": candidate.ad_limit.reason,
        }
    if candidate.projected_outcomes is not None:
        payload["projection"] = {
            "reservation_price_usd": candidate.reservation_price_usd,
            "projected_outcomes": candidate.projected_outcomes,
            "contribution_per_outcome_usd": candidate.contribution_per_outcome_usd,
            "incentive_per_outcome_usd": request.incentive_cost_usd,
        }
    if candidate.secondary is not None and candidate.secondary.numerator is not None:
        payload["secondary_counts"] = {
            "numerator": candidate.secondary.numerator,
            "denominator": candidate.secondary.denominator,
            "window_days": candidate.secondary.window_days,
        }
    if candidate.secondary is not None and candidate.secondary.settles_on:
        payload["secondary_settles_on"] = candidate.secondary.settles_on
    return payload


def build_pack(
    data: Dataset,
    request: Request,
    rollout: Rollout,
    directives: Directives,
    reads: Dict[str, CreativeRead],
    peers: List[CreativeRead],
) -> Tuple[str, List[str]]:
    """The evidence pack and the image paths worth showing the model."""
    funded = rollout.funded_keys
    brief = data.briefs.get(request.campaign_id)

    pack: dict = {
        "request": {
            "case_id": request.case_id,
            "campaign_id": request.campaign_id,
            "question": request.question,
            "cutoff_as_of": request.as_of,
            "decision_deadline": request.decision_deadline,
            "budget_usd": request.budget_usd,
            "objective": request.objective,
            "objective_meaning": objective_label(request),
            "success_event": request.success_event,
            "secondary_metric": request.secondary_metric,
            "secondary_operator": request.secondary_operator,
            "secondary_limit_pct": request.secondary_limit_pct,
        },
        "brief": (
            {
                "brand": brief.brand,
                "title": brief.title,
                "total_budget_usd": brief.budget_usd,
                "testing_allowance_usd": brief.testing_allowance_usd,
                "sections": brief.sections,
            }
            if brief
            else None
        ),
        "decided_plan": {
            "allocations": [a.to_json() for a in rollout.allocations],
            "unallocated_budget_usd": rollout.unallocated_budget_usd,
            "why_unfunded": rollout.withheld,
            "notes": rollout.notes,
        },
        "measured_candidates": [
            _candidate_pack(request, c, c.key in funded)
            for c in sorted(rollout.reported, key=lambda c: (c.scope.scope_id, c.ad.ad_id))
        ],
        "ineligible_placements": [
            {
                "scope_id": s.scope_id,
                "place": s.place_label(),
                "audience": s.audience,
                "language": s.language,
                "note": "Not eligible for this case; its results cannot justify a booking.",
            }
            for s in rollout.ineligible_scopes
        ],
        "creatives": [reads[ad_id].to_pack() for ad_id in sorted(reads)],
        "asks": directives.as_dict(),
    }

    if peers:
        pack["peer_creatives"] = [p.to_pack() for p in peers]
        pack["peer_benchmark_caveat"] = (
            "Peer figures are a benchmark only when the goal, audience and "
            "measurement window are comparable. Say so when they are not."
        )

    comparisons = completed_comparisons(data, request, rollout.reported)
    if comparisons:
        pack["completed_comparisons"] = comparisons

    if directives.estimated_test_cost_usd is not None:
        pack["test_feasibility"] = {
            "media_per_arm_usd": directives.test_media_per_arm_usd,
            "setup_fee_usd": directives.test_setup_fee_usd,
            "estimated_cost_usd": directives.estimated_test_cost_usd,
            "available_for_test_usd": rollout.unallocated_budget_usd,
            "fits_budget": directives.estimated_test_cost_usd
            <= rollout.unallocated_budget_usd,
        }

    images: List[str] = []
    if directives.wants_creative_reference or directives.wants_peer_idea:
        for ad_id in sorted(reads):
            read = reads[ad_id]
            if read.image_file and (ad_id in {a.ad_variant_id for a in rollout.allocations}):
                images.append(read.image_file)
        for peer in peers:
            if peer.image_file:
                images.append(peer.image_file)
    images = images[:3]

    text = "EVIDENCE\n" + json.dumps(pack, ensure_ascii=False, separators=(",", ":"))
    return text, images


# ------------------------------------------------------- deterministic path


def deterministic_narrative(
    data: Dataset,
    request: Request,
    rollout: Rollout,
    directives: Directives,
    reads: Dict[str, CreativeRead],
    peers: List[CreativeRead],
) -> dict:
    """A complete, evidence-backed answer written without a model."""
    sentences: List[str] = []
    label = metric_label(request.secondary_metric)
    limit_text = f"{request.secondary_operator} {_num(request.secondary_limit_pct)}%"

    if rollout.allocations:
        parts = []
        for allocation in rollout.allocations:
            candidate = allocation.candidate
            place = candidate.scope.place_label()
            parts.append(
                f"{money(allocation.allocation_usd)} to {allocation.ad_variant_id} in "
                f"{place} ({allocation.scope_id})"
            )
        sentences.append("Fund " + "; ".join(parts) + ".")

        best = rollout.allocations[0].candidate
        if best.primary is not None and best.primary.value is not None:
            if request.objective == "cost_per_outcome":
                shape = (
                    f"{best.ad.ad_id} is the cheapest settled option that clears the "
                    f"limit at {money(best.primary.value)} per "
                    f"{request.success_event.replace('_', ' ')}"
                )
            elif request.objective == "net_value":
                verb = "projects" if best.primary.status == PROJECTED else "returned"
                shape = (
                    f"{best.ad.ad_id} {verb} {money(best.primary.value)} of net value"
                )
            else:
                shape = (
                    f"{best.ad.ad_id} produced {best.primary.value} confirmed "
                    f"{request.success_event.replace('_', ' ')}"
                )
            if best.secondary is not None and best.secondary.value is not None:
                shape += (
                    f", with {label.lower()} at {_num(best.secondary.value)}% against a "
                    f"{limit_text} limit"
                )
            sentences.append(shape + ".")
    else:
        sentences.append(
            f"Hold the {money(request.budget_usd)}. No placement has settled evidence "
            f"that clears the {label.lower()} limit of {limit_text} at the "
            f"{pretty_date(request.as_of)} cutoff."
        )

    for scope_id in sorted(rollout.withheld):
        sentences.append(rollout.withheld[scope_id])

    if rollout.unallocated_budget_usd > 0 and rollout.allocations:
        binding = _binding_constraint(rollout)
        sentences.append(
            f"{money(rollout.unallocated_budget_usd)} stays unallocated because "
            f"{binding}."
        )

    rationale = " ".join(s for s in sentences if s)[:1200]

    creative: List[dict] = []
    if directives.wants_creative_reference or directives.wants_proposed_test:
        creative = _deterministic_creative(request, rollout, reads, peers, directives)

    comparisons: List[dict] = []
    # A finished comparison on this case's own deliveries is evidence the client
    # is entitled to, whether or not the question names it.
    for found in completed_comparisons(data, request, rollout.reported):
        comparisons.append(_analyzed_comparison(request, found))
    if directives.wants_proposed_test:
        proposed = _proposed_comparison(request, rollout, reads, directives)
        if proposed:
            comparisons.append(proposed)

    return {
        "rationale": rationale,
        "creative_recommendations": creative,
        "comparisons": comparisons,
        "evidence_additions": [],
        "source": "deterministic",
    }


def _binding_constraint(rollout: Rollout) -> str:
    capped = [
        a
        for a in rollout.allocations
        if a.candidate.ad_limit is not None
        and a.candidate.ad_limit.max_spend_usd is not None
        and a.allocation_usd >= a.candidate.ad_limit.max_spend_usd
    ]
    if capped:
        limit = capped[0].candidate.ad_limit
        return (
            f"{capped[0].ad_variant_id} is capped at "
            f"{money(limit.max_spend_usd)} by {limit.limit_id}"
        )
    if rollout.withheld:
        return "the remaining placements have no option that clears the limit today"
    return "the approved placement caps are already filled"


def _deterministic_creative(
    request: Request,
    rollout: Rollout,
    reads: Dict[str, CreativeRead],
    peers: List[CreativeRead],
    directives: Directives,
) -> List[dict]:
    read = _inspection_target(rollout, reads)
    if read is None:
        return []

    if read.segments:
        best = read.best_cta_segment
        opening = read.opening_segment
        if best is not None and opening is not None and best.segment is not opening.segment:
            return [
                {
                    "ad_variant_id": read.ad.ad_id,
                    "element": "video opening",
                    "proposed_change": (
                        f"Open with the moment currently at {best.timestamp} instead of "
                        f"the present first frames."
                    ),
                    "reference": best.timestamp,
                    "reason": (
                        f"That window drew {best.cta_clicks} CTA clicks from "
                        f"{best.segment.playbacks_at_start:,} playbacks "
                        f"({_num(best.cta_per_100_playbacks)} per 100), against "
                        f"{_num(opening.cta_per_100_playbacks)} per 100 at the opening."
                    ),
                    "source_id": best.segment.segment_report_id,
                }
            ]

    if peers and directives.wants_peer_idea:
        peer = peers[0]
        line = peer.copy_lines[0] if peer.copy_lines else peer.scene_hint
        if line:
            return [
                {
                    "ad_variant_id": read.ad.ad_id,
                    "element": "primary copy",
                    "proposed_change": (
                        "Test the peer's angle, reworded to an offer the client can "
                        "actually make."
                    ),
                    "reference": line[:200],
                    "reason": (
                        f"{peer.ad.brand} leads with this angle. Its own performance is "
                        f"not a fair benchmark here, so treat it as an idea to test."
                    ),
                    "source_id": peer.ad.ad_id,
                }
            ]

    if read.copy_lines:
        return [
            {
                "ad_variant_id": read.ad.ad_id,
                "element": "primary copy",
                "proposed_change": (
                    "Keep the current opening line; it is the version the settled "
                    "result was measured on."
                ),
                "reference": read.copy_lines[0][:200],
                "reason": (
                    "Nothing in the evidence at the cutoff contradicts the funded "
                    "creative, so hold it and change one thing at a time."
                ),
                "source_id": read.ad.ad_id,
            }
        ]
    return []


def _inspection_target(
    rollout: Rollout, reads: Dict[str, CreativeRead]
) -> Optional[CreativeRead]:
    """The creative worth inspecting: funded first, and inspectable before not.

    A funded text ad with no asset tells the client nothing new, while a funded
    video with segment reporting carries a timestamp we can cite. Rank by how
    much of the creative can actually be read.
    """
    funded = [a.ad_variant_id for a in rollout.allocations]

    def richness(ad_id: str) -> tuple:
        read = reads.get(ad_id)
        if read is None:
            return (0, 0, 0, ad_id)
        return (
            1 if read.segments else 0,
            1 if read.image_file else 0,
            1 if read.copy_lines else 0,
            ad_id,
        )

    pool = funded or sorted(reads)
    pool = [ad_id for ad_id in pool if ad_id in reads]
    if not pool:
        return None
    best = max(pool, key=richness)
    return reads.get(best)


def _analyzed_comparison(request: Request, found: dict) -> dict:
    arms = found["arms"]
    varied = _varied_from(arms)
    held = _held_from(arms)
    bits = []
    for arm in arms:
        piece = f"{arm['arm_id']} ({arm['ad_variant_id']}) spent {money(arm['spend_usd'])}"
        if arm["qualifying_outcomes"] is not None:
            piece += f" for {arm['qualifying_outcomes']} qualifying outcomes"
        if arm["cost_per_outcome_usd"] is not None:
            piece += f" at {money(arm['cost_per_outcome_usd'])} each"
        if arm["secondary_value_pct"] is not None:
            piece += (
                f", {metric_label(request.secondary_metric).lower()} "
                f"{_num(arm['secondary_value_pct'])}%"
            )
        elif arm["secondary_status"] == "pending":
            piece += ", secondary result still pending"
        bits.append(piece)
    finding = ". ".join(bits) + "."
    if len(varied) > 1:
        finding += (
            " More than one element changed, so the result compares the full ads rather "
            "than any single element."
        )
    return {
        "status": "analyzed",
        "comparison_id": found["comparison_id"],
        "arms": [a["arm_id"] for a in arms],
        "varied": varied,
        "held_fixed": held,
        "finding": finding,
    }


def _varied_from(arms: List[dict]) -> List[str]:
    # "The caption opens with ..." is the arm's description, not a change, so the
    # phrases below match only wording that names what actually differed.
    text = " ".join(a.get("changed_element") or "" for a in arms)
    found: List[str] = []
    for phrase, label in (
        ("attachment changed from video to text", "video attached versus text only"),
        ("product image changed", "product image"),
        ("cup composition", "cup composition"),
        ("featured flavor", "featured flavor"),
        ("CTA changed", "CTA label"),
        ("Added an opening line", "opening line of the copy"),
    ):
        if phrase.lower() in text.lower() and label not in found:
            found.append(label)
    return found or ["the full ad as tested"]


def _held_from(arms: List[dict]) -> List[str]:
    text = " ".join(a.get("held_fixed") or "" for a in arms).lower()
    labels = []
    for phrase, label in (
        ("copy", "copy"),
        ("cta label", "CTA"),
        ("offer", "offer"),
        ("audience", "audience"),
        ("placement", "placement"),
        ("delivery dates", "delivery dates"),
        ("arm spend", "spend per arm"),
        ("media asset", "media asset"),
        ("caption", "caption"),
    ):
        if phrase in text and label not in labels:
            labels.append(label)
    return labels or ["audience", "placement", "spend per arm"]


def _proposed_comparison(
    request: Request,
    rollout: Rollout,
    reads: Dict[str, CreativeRead],
    directives: Directives,
) -> Optional[dict]:
    read = _inspection_target(rollout, reads)
    if read is None:
        return None
    ad_id = read.ad.ad_id
    scope = next(
        (
            a.candidate.scope
            for a in rollout.allocations
            if a.ad_variant_id == ad_id
        ),
        rollout.allocations[0].candidate.scope if rollout.allocations else None,
    )
    place = scope.place_label() if scope else "the approved market"

    if read is not None and read.segments and read.best_cta_segment:
        varied = ["opening scene"]
        arms = ["current opening", f"open on the {read.best_cta_segment.timestamp} moment"]
    else:
        varied = ["primary copy line"]
        arms = [f"current {ad_id} copy", f"{ad_id} with the revised opening line"]

    held = ["audience", "placement", "offer", "CTA", "spend per arm"]
    if directives.keep_fixed_boilerplate:
        held = ["approved cue", "audience", "placement", "offer", "destination", "CTA"]
    else:
        held = [f"{place} audience"] + held[1:]

    better = (
        "lowers cost per " + request.success_event.replace("_", " ")
        if request.objective == "cost_per_outcome"
        else "raises net value per " + request.success_event.replace("_", " ")
        if request.objective == "net_value"
        else "raises confirmed " + request.success_event.replace("_", " ")
    )
    proposal = {
        "status": "proposed",
        "comparison_id": None,
        "arms": arms,
        "varied": varied,
        "held_fixed": held,
        "decision_rule": (
            f"Switch if the change {better} and "
            f"{metric_label(request.secondary_metric).lower()} stays "
            f"{_operator_words(request.secondary_operator)} "
            f"{_num(request.secondary_limit_pct)}% after both arms settle."
        ),
    }

    estimated = directives.estimated_test_cost_usd
    if estimated is not None:
        available = rollout.unallocated_budget_usd
        proposal["estimated_cost_usd"] = (
            int(estimated) if float(estimated).is_integer() else estimated
        )
        proposal["available_for_test_usd"] = (
            int(available) if float(available).is_integer() else available
        )
        proposal["fits_budget"] = estimated <= available
        if directives.test_setup_fee_usd:
            proposal["cost_basis"] = (
                f"{money(directives.test_media_per_arm_usd)} of media per arm across two "
                f"arms plus a one-time {money(directives.test_setup_fee_usd)} fee."
            )
    if directives.test_result_due:
        proposal["fits_deadline"] = None
    return proposal


def _operator_words(operator: str) -> str:
    return {
        "<=": "at or below",
        "<": "below",
        ">=": "at or above",
        ">": "above",
    }.get(operator, operator)


def _num(value: Optional[float]) -> str:
    if value is None:
        return "n/a"
    return f"{value:g}"


# ------------------------------------------------------------ model merge


def sanitize_model_output(
    payload: dict,
    data: Dataset,
    request: Request,
    rollout: Rollout,
    directives: Directives,
    fallback: dict,
) -> dict:
    """Keep only what the model is allowed to decide, with real IDs."""
    known_ads = {c.ad.ad_id for c in rollout.considered} | set(data.ads)
    known_scopes = {c.scope.scope_id for c in rollout.considered}
    known_sources = (
        set(data.outcome_reports)
        | set(data.secondary_reports)
        | set(data.ad_limits)
        | set(data.video_segments)
        | set(data.deliveries)
        | known_ads
        | set(data.scopes)
        | {request.case_id}
    )

    out = dict(fallback)
    out["source"] = "model"

    rationale = (payload.get("rationale") or "").strip()
    out["rationale"] = rationale if rationale else fallback["rationale"]

    creative: List[dict] = []
    for item in payload.get("creative_recommendations") or []:
        if not isinstance(item, dict):
            continue
        ad_id = item.get("ad_variant_id")
        if ad_id is not None and ad_id not in known_ads:
            continue
        element = (item.get("element") or "").strip()
        change = (item.get("proposed_change") or "").strip()
        if not element or not change:
            continue
        entry = {
            "ad_variant_id": ad_id,
            "element": element,
            "proposed_change": change,
        }
        reference = item.get("reference")
        if isinstance(reference, str) and reference.strip():
            entry["reference"] = reference.strip()
        reason = item.get("reason")
        if isinstance(reason, str) and reason.strip():
            entry["reason"] = reason.strip()
        source_id = item.get("source_id")
        if isinstance(source_id, str) and source_id in known_sources:
            entry["source_id"] = source_id
        creative.append(entry)
    if creative or not directives.wants_creative_reference:
        out["creative_recommendations"] = creative

    valid_comparison_ids = {
        found["comparison_id"]
        for found in completed_comparisons(data, request, rollout.reported)
    }
    comparisons: List[dict] = []
    for item in payload.get("comparisons") or []:
        if not isinstance(item, dict):
            continue
        status = item.get("status")
        if status not in ("analyzed", "proposed"):
            continue
        arms = [str(a) for a in (item.get("arms") or []) if str(a).strip()]
        varied = [str(v) for v in (item.get("varied") or []) if str(v).strip()]
        held = [str(h) for h in (item.get("held_fixed") or []) if str(h).strip()]
        if len(arms) < 2 or not varied or not held:
            continue
        entry: dict = {
            "status": status,
            "comparison_id": None,
            "arms": arms,
            "varied": varied,
            "held_fixed": held,
        }
        if status == "analyzed":
            comparison_id = item.get("comparison_id")
            if comparison_id not in valid_comparison_ids:
                continue
            entry["comparison_id"] = comparison_id
            finding = (item.get("finding") or "").strip()
            if not finding:
                continue
            entry["finding"] = finding
        else:
            rule = (item.get("decision_rule") or "").strip()
            if not rule:
                continue
            entry["decision_rule"] = rule
            estimated = directives.estimated_test_cost_usd
            if estimated is not None:
                available = rollout.unallocated_budget_usd
                entry["estimated_cost_usd"] = (
                    int(estimated) if float(estimated).is_integer() else estimated
                )
                entry["available_for_test_usd"] = (
                    int(available) if float(available).is_integer() else available
                )
                entry["fits_budget"] = estimated <= available
        comparisons.append(entry)
    if comparisons or not directives.wants_any_comparison():
        out["comparisons"] = comparisons

    additions: List[dict] = []
    for item in payload.get("evidence_additions") or []:
        if not isinstance(item, dict):
            continue
        source_id = item.get("source_id")
        detail = (item.get("detail") or "").strip()
        if isinstance(source_id, str) and source_id in known_sources and detail:
            additions.append({"source_id": source_id, "detail": detail})
    out["evidence_additions"] = additions
    return out

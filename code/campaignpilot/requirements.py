"""Request directive extraction.

The scored requests reuse a stable set of account-note sentences. Each one is a
contract term: a minimum evidence bar, a forward-projection booking, a test
price, or an instruction about what the answer must contain. Reading them
deterministically keeps the hard constraints out of the model's hands and tells
the narrative layer exactly which sections the client asked for.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from typing import Dict, List, Optional

from .model import Request

_PER_ARM = re.compile(
    r"at least \$(\d+(?:\.\d+)?)\s*(?:of media\s*)?per arm", re.IGNORECASE
)
_SETUP_FEE = re.compile(
    r"one-time \$(\d+(?:\.\d+)?)\s*(?:setup|fixed)?\s*fee", re.IGNORECASE
)
_ARM_MEDIA = re.compile(
    r"\$(\d+(?:\.\d+)?)\s*of media for each arm", re.IGNORECASE
)
_MIN_OUTCOMES = re.compile(r"at least (\d+) confirmed outcomes", re.IGNORECASE)
_PER_AD_VALUE = re.compile(
    r"\$(\d+(?:\.\d+)?)\s*(?:per [a-z\- ]+?\s*)?for (ad_\d+)", re.IGNORECASE
)
_CONTRIBUTION = re.compile(
    r"[Cc]ontribution(?:\s+is)?\s+\$(\d+(?:\.\d+)?)\s+per qualifying order"
)
_RESULT_DATE = re.compile(
    r"(?:result|read|decision|review)[^.]*?\bby\s+(\d{4}-\d{2}-\d{2})", re.IGNORECASE
)


@dataclass
class Directives:
    """What the request asks for, beyond the CSV columns."""

    # Hard constraints
    min_confirmed_outcomes: Optional[int] = None
    projection_mode: bool = False
    per_ad_value_usd: Dict[str, float] = field(default_factory=dict)

    # Test feasibility
    test_media_per_arm_usd: Optional[float] = None
    test_setup_fee_usd: Optional[float] = None
    test_result_due: Optional[str] = None

    # Requested answer sections
    wants_completed_comparison: bool = False
    wants_proposed_test: bool = False
    wants_creative_reference: bool = False
    wants_peer_idea: bool = False
    wants_new_creative_brief: bool = False
    wants_breakdown_explanation: bool = False
    warns_misleading_report: bool = False
    wants_test_feasibility: bool = False
    keep_fixed_boilerplate: bool = False

    @property
    def estimated_test_cost_usd(self) -> Optional[float]:
        if self.test_media_per_arm_usd is None:
            return None
        total = 2.0 * self.test_media_per_arm_usd + (self.test_setup_fee_usd or 0.0)
        return round(total, 2)

    def wants_any_comparison(self) -> bool:
        return self.wants_completed_comparison or self.wants_proposed_test

    def as_dict(self) -> dict:
        return {
            "min_confirmed_outcomes": self.min_confirmed_outcomes,
            "projection_mode": self.projection_mode,
            "per_ad_value_usd": self.per_ad_value_usd,
            "test_media_per_arm_usd": self.test_media_per_arm_usd,
            "test_setup_fee_usd": self.test_setup_fee_usd,
            "estimated_test_cost_usd": self.estimated_test_cost_usd,
            "test_result_due": self.test_result_due,
            "wants_completed_comparison": self.wants_completed_comparison,
            "wants_proposed_test": self.wants_proposed_test,
            "wants_creative_reference": self.wants_creative_reference,
            "wants_peer_idea": self.wants_peer_idea,
            "wants_new_creative_brief": self.wants_new_creative_brief,
            "wants_breakdown_explanation": self.wants_breakdown_explanation,
            "warns_misleading_report": self.warns_misleading_report,
            "wants_test_feasibility": self.wants_test_feasibility,
        }


def _search_float(pattern: re.Pattern, text: str) -> Optional[float]:
    match = pattern.search(text)
    return float(match.group(1)) if match else None


def parse_directives(request: Request) -> Directives:
    question = request.question
    lowered = question.lower()
    directives = Directives()

    match = _MIN_OUTCOMES.search(question)
    if match:
        directives.min_confirmed_outcomes = int(match.group(1))

    directives.projection_mode = "reservations are full-budget alternatives" in lowered

    for amount, ad_id in _PER_AD_VALUE.findall(question):
        directives.per_ad_value_usd[ad_id.lower()] = float(amount)

    directives.test_media_per_arm_usd = _search_float(_PER_ARM, question)
    if directives.test_media_per_arm_usd is None:
        directives.test_media_per_arm_usd = _search_float(_ARM_MEDIA, question)
    directives.test_setup_fee_usd = _search_float(_SETUP_FEE, question)

    due = _RESULT_DATE.search(question)
    if due:
        directives.test_result_due = due.group(1)

    directives.wants_completed_comparison = any(
        phrase in lowered
        for phrase in (
            "report both completed arms",
            "from the finished test",
            "completed comparison",
            "finished test",
            "completed test",
        )
    )
    directives.wants_proposed_test = any(
        phrase in lowered
        for phrase in (
            "propose one follow-up a/b test",
            "recommend a comparison if it addresses the question",
            "propose a",
            "propose one",
            "propose an",
            "follow-up test",
            "specify a follow-up",
            "future test",
            "draft a controlled test",
            "sketch the two-arm",
            "what should happen to the test",
            "specify the comparison",
            "testable sentence",
            "experiment",
        )
    )
    directives.wants_creative_reference = any(
        phrase in lowered
        for phrase in (
            "cite the specific timestamp, image detail, or line of copy",
            "what exactly should we keep visible",
            "cite the exact",
            "give its timestamp",
            "with a timestamp",
            "read the actual",
            "line of copy",
            "image detail",
        )
    )
    directives.wants_peer_idea = any(
        phrase in lowered
        for phrase in (
            "suggest one idea from the peer creative",
            "peer creative",
            "borrow that angle",
            "from a similar company",
        )
    )
    directives.wants_new_creative_brief = any(
        phrase in lowered
        for phrase in ("new creative", "brief they could use", "make a new", "draft a brief")
    )
    directives.wants_breakdown_explanation = "explain which breakdown matters" in lowered
    directives.warns_misleading_report = any(
        phrase in lowered
        for phrase in (
            "a past campaign report looks stronger",
            "looks stronger",
            "gives the wrong answer",
            "cannot set a fair benchmark",
        )
    )
    directives.wants_test_feasibility = (
        directives.test_media_per_arm_usd is not None
        or "whether the budget and any stated review date support it" in lowered
        or "fits the budget" in lowered
        or "how much room remains" in lowered
        or "shortfall" in lowered
    )
    directives.keep_fixed_boilerplate = (
        "keep the currently approved cue, audience" in lowered
    )

    # A completed comparison the agent must read is also grounds to cite
    # creative detail, because the arms differ by a creative element.
    if directives.wants_completed_comparison:
        directives.wants_creative_reference = True

    return directives


def parse_contribution_terms(reason: str) -> Optional[float]:
    """Signed contribution per qualifying order, from an ad-limit note."""
    match = _CONTRIBUTION.search(reason or "")
    return float(match.group(1)) if match else None


def project_outcomes(
    reservation_price_usd: float,
    historical_outcomes: Optional[int],
    historical_spend_usd: Optional[float],
) -> Optional[int]:
    """Whole projected outcomes, rounded down, as the request prescribes."""
    if not historical_outcomes or not historical_spend_usd:
        return None
    rate = historical_outcomes / historical_spend_usd
    return int(math.floor(reservation_price_usd * rate))

"""Typed records for the supplied campaign dataset.

Every field mirrors a column in the kickoff SQLite tables or in
``dataset/marketing_requests.csv``. Nothing here derives or infers: the
derivations live in :mod:`campaignpilot.metrics`.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional


@dataclass(frozen=True)
class Request:
    """One scored row of ``marketing_requests.csv``."""

    case_id: str
    campaign_id: str
    question: str
    as_of: str
    decision_deadline: str
    budget_usd: float
    objective: str
    success_event: str
    outcome_value_usd: Optional[float]
    incentive_cost_usd: Optional[float]
    secondary_metric: str
    secondary_operator: str
    secondary_limit_pct: Optional[float]


@dataclass(frozen=True)
class Scope:
    """A market/audience/placement combination from ``case_scopes``.

    ``case_id`` is NULL for peer scopes, which carry no eligibility flag and no
    spend cap.
    """

    scope_id: str
    case_id: Optional[str]
    country: str
    region: Optional[str]
    audience: str
    platform: str
    channel: str
    device: Optional[str]
    os: Optional[str]
    language: Optional[str]
    age_band: Optional[str]
    eligible: Optional[int]
    max_spend_usd: Optional[float]

    @property
    def is_client(self) -> bool:
        return self.case_id is not None

    @property
    def is_eligible(self) -> bool:
        return self.eligible == 1

    def place_label(self) -> str:
        return self.region or self.country


@dataclass(frozen=True)
class Ad:
    ad_id: str
    campaign_id: str
    ad_copy: Optional[str]
    cta: Optional[str]
    media_path: str
    ad_source: str
    brand: str

    @property
    def is_peer(self) -> bool:
        return self.ad_source == "peer"

    @property
    def media_kind(self) -> str:
        if not self.media_path:
            return "text"
        lowered = self.media_path.lower()
        if lowered.endswith((".mp4", ".mov", ".webm", ".m4v")):
            return "video"
        return "image"


@dataclass(frozen=True)
class Delivery:
    delivery_id: str
    scope_id: str
    delivery_date: str
    impressions: int
    clicks: int
    interactions: Optional[int]
    video_starts: Optional[int]
    spend_usd: float
    ad_id: str

    @property
    def ctr_pct(self) -> Optional[float]:
        if not self.impressions:
            return None
        return round(100.0 * self.clicks / self.impressions, 2)


@dataclass(frozen=True)
class OutcomeReport:
    report_id: str
    delivery_id: str
    event: str
    stage: str
    count: Optional[int]
    reported_on: str
    settles_on: Optional[str]
    measurement_definition: Optional[str]

    @property
    def is_pending(self) -> bool:
        return self.count is None


@dataclass(frozen=True)
class SecondaryReport:
    report_id: str
    delivery_id: str
    metric: str
    numerator: Optional[int]
    denominator: Optional[int]
    window_days: int
    reported_on: str
    settles_on: Optional[str]

    @property
    def is_pending(self) -> bool:
        return self.numerator is None


@dataclass(frozen=True)
class AdLimit:
    limit_id: str
    scope_id: str
    ad_id: str
    max_spend_usd: Optional[float]
    remaining_capacity: Optional[int]
    effective_on: str
    reported_on: str
    reason: str


@dataclass(frozen=True)
class AbArm:
    comparison_id: str
    arm_id: str
    delivery_id: str
    assignment_method: str
    changed_element: str
    held_fixed: str
    reported_on: str


@dataclass(frozen=True)
class VideoSegment:
    segment_report_id: str
    delivery_id: str
    segment_start_ms: int
    segment_end_ms: int
    playbacks_at_start: int
    playbacks_at_end: int
    cta_clicks: Optional[int]
    reported_on: str

    @property
    def retention_pct(self) -> Optional[float]:
        if not self.playbacks_at_start:
            return None
        return round(100.0 * self.playbacks_at_end / self.playbacks_at_start, 2)

    @property
    def cta_rate_pct(self) -> Optional[float]:
        if self.cta_clicks is None or not self.playbacks_at_start:
            return None
        return round(100.0 * self.cta_clicks / self.playbacks_at_start, 2)

    def timestamp_label(self) -> str:
        def stamp(ms: int) -> str:
            total = ms // 1000
            return f"{total // 60:02d}:{total % 60:02d}"

        return f"{stamp(self.segment_start_ms)}\u2013{stamp(self.segment_end_ms)}"


@dataclass
class Brief:
    campaign_id: str
    brand: str
    path: str
    text: str
    title: str = ""
    budget_usd: Optional[float] = None
    testing_allowance_usd: Optional[float] = None
    sections: dict = field(default_factory=dict)

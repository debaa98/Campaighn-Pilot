"""Creative inspection.

What the viewer actually saw: the lines of copy, the CTA label, the still, and
for video the segment where playback and CTA engagement diverge. Segment
timestamps are measured from the start of the linked original video, as the
problem statement requires.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional

from .dataset import Dataset
from .metrics import Candidate, latest_visible
from .model import Ad, Request, VideoSegment

_IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".webp", ".gif"}


@dataclass
class SegmentRead:
    segment: VideoSegment
    delivery_id: str
    timestamp: str
    retention_pct: Optional[float]
    cta_clicks: Optional[int]
    cta_per_100_playbacks: Optional[float]

    def describe(self) -> str:
        parts = [f"{self.timestamp}"]
        if self.cta_clicks is not None:
            parts.append(
                f"{self.cta_clicks} CTA clicks from "
                f"{self.segment.playbacks_at_start:,} playbacks at the start of the "
                f"window"
            )
        if self.cta_per_100_playbacks is not None:
            parts.append(f"{self.cta_per_100_playbacks:g} clicks per 100 playbacks")
        if self.retention_pct is not None:
            parts.append(f"{self.retention_pct:g}% of playbacks reached the end")
        return "; ".join(parts)


@dataclass
class CreativeRead:
    """Everything inspectable about one ad variant at the cutoff."""

    ad: Ad
    copy_lines: List[str] = field(default_factory=list)
    cta: Optional[str] = None
    media_kind: str = "text"
    media_path: str = ""
    image_file: Optional[str] = None
    segments: List[SegmentRead] = field(default_factory=list)
    scene_hint: str = ""

    @property
    def best_cta_segment(self) -> Optional[SegmentRead]:
        scored = [s for s in self.segments if s.cta_per_100_playbacks is not None]
        if not scored:
            return None
        return max(scored, key=lambda s: s.cta_per_100_playbacks or 0.0)

    @property
    def opening_segment(self) -> Optional[SegmentRead]:
        if not self.segments:
            return None
        return min(self.segments, key=lambda s: s.segment.segment_start_ms)

    def to_pack(self) -> dict:
        payload: dict = {
            "ad_variant_id": self.ad.ad_id,
            "brand": self.ad.brand,
            "ad_source": self.ad.ad_source,
            "media_kind": self.media_kind,
            "cta": self.cta,
            "copy_lines": self.copy_lines,
        }
        if self.scene_hint:
            payload["scene_from_filename"] = self.scene_hint
        if self.segments:
            payload["video_segments"] = [
                {
                    "segment_report_id": s.segment.segment_report_id,
                    "delivery_id": s.delivery_id,
                    "timestamp": s.timestamp,
                    "playbacks_at_start": s.segment.playbacks_at_start,
                    "playbacks_at_end": s.segment.playbacks_at_end,
                    "cta_clicks": s.segment.cta_clicks,
                    "cta_per_100_playbacks": s.cta_per_100_playbacks,
                    "retention_pct": s.retention_pct,
                }
                for s in self.segments
            ]
        return payload


def _scene_hint(media_path: str) -> str:
    """The asset filename names the scene; the numeric asset ID is dropped."""
    if not media_path:
        return ""
    stem = Path(media_path).stem
    words = [part for part in stem.split("-") if not part.isdigit()]
    return " ".join(words).strip()


def read_creative(
    data: Dataset, request: Request, ad: Ad, deliveries: Optional[List] = None
) -> CreativeRead:
    read = CreativeRead(ad=ad)
    read.copy_lines = [
        line.strip() for line in (ad.ad_copy or "").split("\n") if line.strip()
    ]
    read.cta = ad.cta or None
    read.media_kind = ad.media_kind
    read.media_path = ad.media_path
    read.scene_hint = _scene_hint(ad.media_path)

    if ad.media_path and Path(ad.media_path).suffix.lower() in _IMAGE_SUFFIXES:
        if data.media_exists(ad.media_path):
            read.image_file = str(data.media_root / ad.media_path)

    delivery_ids = [d.delivery_id for d in (deliveries or data.deliveries_by_ad.get(ad.ad_id, []))]
    for delivery_id in delivery_ids:
        for segment in data.segments_by_delivery.get(delivery_id, []):
            if segment.reported_on > request.as_of:
                continue
            read.segments.append(
                SegmentRead(
                    segment=segment,
                    delivery_id=delivery_id,
                    timestamp=segment.timestamp_label(),
                    retention_pct=segment.retention_pct,
                    cta_clicks=segment.cta_clicks,
                    cta_per_100_playbacks=(
                        round(100.0 * segment.cta_clicks / segment.playbacks_at_start, 2)
                        if segment.cta_clicks is not None and segment.playbacks_at_start
                        else None
                    ),
                )
            )
    read.segments.sort(key=lambda s: (s.delivery_id, s.segment.segment_start_ms))
    return read


def peer_reads(data: Dataset, request: Request, limit: int = 3) -> List[CreativeRead]:
    """Peer creatives attached to the same campaign, for idea generation only."""
    peers = [a for a in data.ads_by_campaign.get(request.campaign_id, []) if a.is_peer]
    return [read_creative(data, request, ad) for ad in peers[:limit]]


def campaign_reads(
    data: Dataset, request: Request, candidates: List[Candidate]
) -> Dict[str, CreativeRead]:
    """One read per ad variant that appears in the decision set."""
    by_ad: Dict[str, List] = {}
    for candidate in candidates:
        by_ad.setdefault(candidate.ad.ad_id, []).extend(candidate.deliveries)
    reads: Dict[str, CreativeRead] = {}
    for ad_id, deliveries in by_ad.items():
        ad = data.ads.get(ad_id)
        if ad is not None:
            reads[ad_id] = read_creative(data, request, ad, deliveries)
    return reads


def completed_comparisons(
    data: Dataset, request: Request, candidates: List[Candidate]
) -> List[dict]:
    """Comparisons whose arms are deliveries in this case, reported by the cutoff."""
    delivery_ids = {d.delivery_id for c in candidates for d in c.deliveries}
    by_comparison: Dict[str, List] = {}
    for delivery_id in delivery_ids:
        for arm in data.arms_by_delivery.get(delivery_id, []):
            if arm.reported_on > request.as_of:
                continue
            by_comparison.setdefault(arm.comparison_id, [])

    found: List[dict] = []
    for comparison_id in sorted(by_comparison):
        arms = [
            arm
            for arm in data.arms_by_comparison.get(comparison_id, [])
            if arm.reported_on <= request.as_of
        ]
        if len(arms) < 2:
            continue
        arm_payloads = []
        for arm in sorted(arms, key=lambda a: a.arm_id):
            delivery = data.deliveries.get(arm.delivery_id)
            if delivery is None:
                continue
            outcome = latest_visible(
                [
                    r
                    for r in data.outcomes_by_delivery.get(arm.delivery_id, [])
                    if r.event == request.success_event and r.stage == "outcome"
                ],
                request.as_of,
            )
            secondary = latest_visible(
                [
                    r
                    for r in data.secondary_by_delivery.get(arm.delivery_id, [])
                    if r.metric == request.secondary_metric
                ],
                request.as_of,
            )
            outcomes = outcome.count if outcome else None
            rate = None
            if secondary and secondary.numerator is not None and secondary.denominator:
                rate = round(100.0 * secondary.numerator / secondary.denominator, 2)
            arm_payloads.append(
                {
                    "arm_id": arm.arm_id,
                    "delivery_id": arm.delivery_id,
                    "ad_variant_id": delivery.ad_id,
                    "scope_id": delivery.scope_id,
                    "spend_usd": delivery.spend_usd,
                    "qualifying_outcomes": outcomes,
                    "cost_per_outcome_usd": (
                        round(delivery.spend_usd / outcomes, 2) if outcomes else None
                    ),
                    "secondary_value_pct": rate,
                    "secondary_status": (
                        "pending"
                        if secondary and secondary.numerator is None
                        else ("confirmed" if rate is not None else "unavailable")
                    ),
                    "secondary_numerator": secondary.numerator if secondary else None,
                    "secondary_denominator": secondary.denominator if secondary else None,
                    "secondary_report_id": secondary.report_id if secondary else None,
                    "outcome_report_id": outcome.report_id if outcome else None,
                    "changed_element": arm.changed_element,
                    "held_fixed": arm.held_fixed,
                }
            )
        if len(arm_payloads) < 2:
            continue
        found.append(
            {
                "comparison_id": comparison_id,
                "reported_on": min(a.reported_on for a in arms),
                "arms": arm_payloads,
            }
        )
    return found

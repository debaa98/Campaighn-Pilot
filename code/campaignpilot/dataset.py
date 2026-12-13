"""Read-only access layer over the supplied kickoff inputs.

The whole dataset is a few thousand rows, so it is loaded once into memory and
indexed. Every lookup used by the planner is O(1), which keeps a 500-case run
free of repeated SQLite work.
"""

from __future__ import annotations

import csv
import re
import sqlite3
from collections import defaultdict
from pathlib import Path
from typing import Dict, Iterable, List, Optional

from .model import (
    Ad,
    AbArm,
    AdLimit,
    Brief,
    Delivery,
    OutcomeReport,
    Request,
    Scope,
    SecondaryReport,
    VideoSegment,
)

_MONEY = re.compile(r"USD\s*([0-9][0-9,]*(?:\.[0-9]+)?)", re.IGNORECASE)
_CAMPAIGN_ID = re.compile(r"`(campaign_\d+)`")


def _to_float(value) -> Optional[float]:
    if value is None:
        return None
    text = str(value).strip().replace(",", "")
    if text == "":
        return None
    try:
        return float(text)
    except ValueError:
        return None


def _rows(db_path: Path, table: str) -> List[dict]:
    connection = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    try:
        connection.row_factory = sqlite3.Row
        return [dict(row) for row in connection.execute(f'SELECT * FROM "{table}"')]
    finally:
        connection.close()


class Dataset:
    """Indexed view of ``dataset/``."""

    def __init__(self, root: Path | str):
        self.root = Path(root)
        self.media_root = self.root

        self.scopes: Dict[str, Scope] = {}
        self.ads: Dict[str, Ad] = {}
        self.deliveries: Dict[str, Delivery] = {}
        self.outcome_reports: Dict[str, OutcomeReport] = {}
        self.secondary_reports: Dict[str, SecondaryReport] = {}
        self.ad_limits: Dict[str, AdLimit] = {}
        self.ab_arms: Dict[str, AbArm] = {}
        self.video_segments: Dict[str, VideoSegment] = {}
        self.briefs: Dict[str, Brief] = {}

        self.scopes_by_case: Dict[str, List[Scope]] = defaultdict(list)
        self.ads_by_campaign: Dict[str, List[Ad]] = defaultdict(list)
        self.deliveries_by_scope: Dict[str, List[Delivery]] = defaultdict(list)
        self.deliveries_by_ad: Dict[str, List[Delivery]] = defaultdict(list)
        self.outcomes_by_delivery: Dict[str, List[OutcomeReport]] = defaultdict(list)
        self.secondary_by_delivery: Dict[str, List[SecondaryReport]] = defaultdict(list)
        self.limits_by_scope_ad: Dict[tuple, List[AdLimit]] = defaultdict(list)
        self.arms_by_delivery: Dict[str, List[AbArm]] = defaultdict(list)
        self.arms_by_comparison: Dict[str, List[AbArm]] = defaultdict(list)
        self.segments_by_delivery: Dict[str, List[VideoSegment]] = defaultdict(list)

        self._load()

    # ------------------------------------------------------------------ load

    def _load(self) -> None:
        self._load_scopes()
        self._load_ads()
        self._load_deliveries()
        self._load_outcome_reports()
        self._load_secondary_reports()
        self._load_ad_limits()
        self._load_ab_tests()
        self._load_video_segments()
        self._load_briefs()

    def _load_scopes(self) -> None:
        for row in _rows(self.root / "case_scopes.sqlite", "case_scopes"):
            scope = Scope(
                scope_id=row["scope_id"],
                case_id=row["case_id"],
                country=row["country"],
                region=row["region"],
                audience=row["audience"],
                platform=row["platform"],
                channel=row["channel"],
                device=row["device"],
                os=row["os"],
                language=row["language"],
                age_band=row["age_band"],
                eligible=row["eligible"],
                max_spend_usd=_to_float(row["max_spend_usd"]),
            )
            self.scopes[scope.scope_id] = scope
            if scope.case_id:
                self.scopes_by_case[scope.case_id].append(scope)

    def _load_ads(self) -> None:
        for row in _rows(self.root / "ads.sqlite", "ads"):
            ad = Ad(
                ad_id=row["ad_id"],
                campaign_id=row["campaign_id"],
                ad_copy=row["ad_copy"],
                cta=row["cta"],
                media_path=row["media_path"] or "",
                ad_source=row["ad_source"],
                brand=row["brand"],
            )
            self.ads[ad.ad_id] = ad
            self.ads_by_campaign[ad.campaign_id].append(ad)

    def _load_deliveries(self) -> None:
        for row in _rows(self.root / "delivery_report.sqlite", "delivery_report"):
            delivery = Delivery(
                delivery_id=row["delivery_id"],
                scope_id=row["scope_id"],
                delivery_date=row["delivery_date"],
                impressions=row["impressions"],
                clicks=row["clicks"],
                interactions=row["interactions"],
                video_starts=row["video_starts"],
                spend_usd=float(row["spend_usd"]),
                ad_id=row["ad_id"],
            )
            self.deliveries[delivery.delivery_id] = delivery
            self.deliveries_by_scope[delivery.scope_id].append(delivery)
            self.deliveries_by_ad[delivery.ad_id].append(delivery)

    def _load_outcome_reports(self) -> None:
        for row in _rows(self.root / "outcome_reports.sqlite", "outcome_reports"):
            report = OutcomeReport(
                report_id=row["report_id"],
                delivery_id=row["delivery_id"],
                event=row["event"],
                stage=row["stage"],
                count=row["count"],
                reported_on=row["reported_on"],
                settles_on=row["settles_on"],
                measurement_definition=row["measurement_definition"],
            )
            self.outcome_reports[report.report_id] = report
            self.outcomes_by_delivery[report.delivery_id].append(report)

    def _load_secondary_reports(self) -> None:
        for row in _rows(self.root / "secondary_reports.sqlite", "secondary_reports"):
            report = SecondaryReport(
                report_id=row["report_id"],
                delivery_id=row["delivery_id"],
                metric=row["metric"],
                numerator=row["numerator"],
                denominator=row["denominator"],
                window_days=row["window_days"],
                reported_on=row["reported_on"],
                settles_on=row["settles_on"],
            )
            self.secondary_reports[report.report_id] = report
            self.secondary_by_delivery[report.delivery_id].append(report)

    def _load_ad_limits(self) -> None:
        for row in _rows(self.root / "ad_limits.sqlite", "ad_limits"):
            limit = AdLimit(
                limit_id=row["limit_id"],
                scope_id=row["scope_id"],
                ad_id=row["ad_id"],
                max_spend_usd=_to_float(row["max_spend_usd"]),
                remaining_capacity=row["remaining_capacity"],
                effective_on=row["effective_on"],
                reported_on=row["reported_on"],
                reason=row["reason"],
            )
            self.ad_limits[limit.limit_id] = limit
            self.limits_by_scope_ad[(limit.scope_id, limit.ad_id)].append(limit)

    def _load_ab_tests(self) -> None:
        for row in _rows(self.root / "ab_tests.sqlite", "ab_tests"):
            arm = AbArm(
                comparison_id=row["comparison_id"],
                arm_id=row["arm_id"],
                delivery_id=row["delivery_id"],
                assignment_method=row["assignment_method"],
                changed_element=row["changed_element"],
                held_fixed=row["held_fixed"],
                reported_on=row["reported_on"],
            )
            key = f"{arm.comparison_id}:{arm.arm_id}:{arm.delivery_id}"
            self.ab_arms[key] = arm
            self.arms_by_delivery[arm.delivery_id].append(arm)
            self.arms_by_comparison[arm.comparison_id].append(arm)

    def _load_video_segments(self) -> None:
        for row in _rows(self.root / "video_segment_metrics.sqlite", "video_segment_metrics"):
            segment = VideoSegment(
                segment_report_id=row["segment_report_id"],
                delivery_id=row["delivery_id"],
                segment_start_ms=row["segment_start_ms"],
                segment_end_ms=row["segment_end_ms"],
                playbacks_at_start=row["playbacks_at_start"],
                playbacks_at_end=row["playbacks_at_end"],
                cta_clicks=row["cta_clicks"],
                reported_on=row["reported_on"],
            )
            self.video_segments[segment.segment_report_id] = segment
            self.segments_by_delivery[segment.delivery_id].append(segment)
        for items in self.segments_by_delivery.values():
            items.sort(key=lambda s: s.segment_start_ms)

    def _load_briefs(self) -> None:
        briefs_dir = self.root / "campaign_briefs"
        if not briefs_dir.is_dir():
            return
        for path in sorted(briefs_dir.glob("*.md")):
            text = path.read_text(encoding="utf-8")
            match = _CAMPAIGN_ID.search(text)
            if not match:
                continue
            campaign_id = match.group(1)
            title = ""
            for line in text.splitlines():
                if line.startswith("# "):
                    title = line[2:].strip()
                    break
            brand = title.split("\u00b7")[0].strip() if title else path.stem
            brief = Brief(
                campaign_id=campaign_id,
                brand=brand,
                path=f"campaign_briefs/{path.name}",
                text=text,
                title=title,
                sections=self._split_sections(text),
            )
            budgets = _MONEY.findall(text)
            if budgets:
                brief.budget_usd = _to_float(budgets[0])
            if len(budgets) > 1:
                brief.testing_allowance_usd = _to_float(budgets[1])
            self.briefs[campaign_id] = brief

    @staticmethod
    def _split_sections(text: str) -> Dict[str, str]:
        sections: Dict[str, str] = {}
        heading = ""
        buffer: List[str] = []
        for line in text.splitlines():
            if line.startswith("## "):
                if heading:
                    sections[heading] = "\n".join(buffer).strip()
                heading = line[3:].strip()
                buffer = []
            else:
                buffer.append(line)
        if heading:
            sections[heading] = "\n".join(buffer).strip()
        return sections

    # --------------------------------------------------------------- queries

    def client_scopes(self, case_id: str) -> List[Scope]:
        """Scopes attached to this case, eligible ones first, ID-stable."""
        return sorted(
            self.scopes_by_case.get(case_id, []),
            key=lambda s: (not s.is_eligible, _numeric_suffix(s.scope_id)),
        )

    def eligible_scopes(self, case_id: str) -> List[Scope]:
        return [s for s in self.client_scopes(case_id) if s.is_eligible]

    def deliveries_for_scope(self, scope_id: str) -> List[Delivery]:
        return sorted(
            self.deliveries_by_scope.get(scope_id, []),
            key=lambda d: (d.delivery_date, _numeric_suffix(d.delivery_id)),
        )

    def limit_for(self, scope_id: str, ad_id: str, as_of: str) -> Optional[AdLimit]:
        """Most recent ad limit in force at the cutoff."""
        candidates = [
            limit
            for limit in self.limits_by_scope_ad.get((scope_id, ad_id), [])
            if limit.effective_on <= as_of
        ]
        if not candidates:
            return None
        return max(candidates, key=lambda limit: (limit.effective_on, limit.reported_on))

    def peer_scope_matches(self, scope: Scope) -> List[Scope]:
        """Peer scopes comparable to a client scope on place and audience."""
        return [
            other
            for other in self.scopes.values()
            if not other.is_client
            and other.country == scope.country
            and other.region == scope.region
            and other.audience == scope.audience
        ]

    def media_exists(self, media_path: str) -> bool:
        return bool(media_path) and (self.media_root / media_path).is_file()

    # ---------------------------------------------------------------- loader

    def load_requests(self, csv_path: Path | str) -> List[Request]:
        path = Path(csv_path)
        requests: List[Request] = []
        with path.open("r", encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle):
                requests.append(
                    Request(
                        case_id=row["case_id"].strip(),
                        campaign_id=row["campaign_id"].strip(),
                        question=row["question"],
                        as_of=row["as_of"].strip(),
                        decision_deadline=row["decision_deadline"].strip(),
                        budget_usd=_to_float(row["budget_usd"]) or 0.0,
                        objective=row["objective"].strip(),
                        success_event=row["success_event"].strip(),
                        outcome_value_usd=_to_float(row.get("outcome_value_usd")),
                        incentive_cost_usd=_to_float(row.get("incentive_cost_usd")),
                        secondary_metric=row["secondary_metric"].strip(),
                        secondary_operator=row["secondary_operator"].strip(),
                        secondary_limit_pct=_to_float(row.get("secondary_limit_pct")),
                    )
                )
        return requests


def _numeric_suffix(identifier: str) -> int:
    match = re.search(r"(\d+)$", identifier or "")
    return int(match.group(1)) if match else 0

"""Submission CSV writer.

UTF-8, LF line endings, the published header in order, compact single-line JSON
in every populated JSON cell.
"""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Iterable, List

HEADER: List[str] = [
    "case_id",
    "allocations_json",
    "unallocated_budget_usd",
    "decision_metrics_json",
    "creative_recommendations_json",
    "comparisons_json",
    "evidence_refs_json",
    "rationale",
]


def write_output_csv(path: Path | str, rows: Iterable[dict]) -> int:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    written = 0
    with target.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle, fieldnames=HEADER, lineterminator="\n", extrasaction="raise"
        )
        writer.writeheader()
        for row in rows:
            writer.writerow({key: row[key] for key in HEADER})
            written += 1
    return written

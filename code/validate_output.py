#!/usr/bin/env python3
"""Release check for output.csv against the published submission contract.

Run after generating the CSV:

    python code/validate_output.py

It reads the generated file the way a grader would and reports every structural
problem it finds. It never edits the CSV: when a check fails, fix the solution
and rerun ``python code/main.py``.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from campaignpilot.writer import HEADER

REPO_ROOT = Path(__file__).resolve().parent.parent
JSON_COLUMNS = [c for c in HEADER if c.endswith("_json")]
STATUSES = {"confirmed", "pending", "unavailable", "partial_window", "projected"}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--output", default=str(REPO_ROOT / "output.csv"))
    parser.add_argument("--requests", default=str(REPO_ROOT / "dataset" / "marketing_requests.csv"))
    args = parser.parse_args(argv)

    output_path = Path(args.output)
    problems: list[str] = []
    notes: list[str] = []

    raw = output_path.read_bytes()
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        print(f"FAIL: output.csv is not valid UTF-8 ({exc})")
        return 1
    if b"\r\n" in raw:
        problems.append("file contains CRLF line endings; the contract requires LF")
    if raw.startswith(b"\xef\xbb\xbf"):
        problems.append("file starts with a UTF-8 BOM")

    header_line = text.split("\n", 1)[0]
    if header_line != ",".join(HEADER):
        problems.append(f"header mismatch:\n  found:    {header_line}\n  expected: {','.join(HEADER)}")

    csv.field_size_limit(10**7)
    with output_path.open("r", encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))

    with Path(args.requests).open("r", encoding="utf-8", newline="") as handle:
        requests = {r["case_id"]: r for r in csv.DictReader(handle)}

    if len(rows) != len(requests):
        problems.append(f"record count {len(rows)} does not match {len(requests)} scored requests")

    seen = [r["case_id"] for r in rows]
    missing = sorted(set(requests) - set(seen))
    extra = sorted(set(seen) - set(requests))
    duplicates = sorted({c for c in seen if seen.count(c) > 1})
    if missing:
        problems.append(f"{len(missing)} scored case IDs are missing, e.g. {missing[:5]}")
    if extra:
        problems.append(f"{len(extra)} case IDs are not in the scored set, e.g. {extra[:5]}")
    if duplicates:
        problems.append(f"duplicate case IDs: {duplicates[:5]}")

    empty_allocations = 0
    for row in rows:
        case_id = row["case_id"]
        request = requests.get(case_id)

        for column in JSON_COLUMNS:
            cell = row[column]
            if "\n" in cell or "\r" in cell:
                problems.append(f"{case_id}.{column} is not single-line JSON")
            try:
                value = json.loads(cell)
            except json.JSONDecodeError as exc:
                problems.append(f"{case_id}.{column} is not valid JSON ({exc})")
                continue
            if not isinstance(value, list):
                problems.append(f"{case_id}.{column} is not an array")
                continue
            if any(not isinstance(item, dict) for item in value):
                problems.append(f"{case_id}.{column} contains a non-object entry")

        allocations = json.loads(row["allocations_json"])
        if not allocations:
            empty_allocations += 1
        total = 0.0
        for item in allocations:
            for key in ("ad_variant_id", "scope", "allocation_usd"):
                if key not in item:
                    problems.append(f"{case_id}.allocations_json entry lacks {key}")
            scope = item.get("scope")
            if not isinstance(scope, dict) or "scope_id" not in scope:
                problems.append(f"{case_id}.allocations_json scope must carry scope_id")
            amount = item.get("allocation_usd")
            if not isinstance(amount, (int, float)) or isinstance(amount, bool):
                problems.append(f"{case_id}.allocation_usd must be numeric, got {amount!r}")
            else:
                total += float(amount)

        unallocated = row["unallocated_budget_usd"]
        try:
            unallocated_value = float(unallocated)
        except ValueError:
            problems.append(f"{case_id}.unallocated_budget_usd is not numeric: {unallocated!r}")
            unallocated_value = 0.0
        if request is not None:
            budget = float(request["budget_usd"])
            if abs(budget - total - unallocated_value) > 0.011:
                problems.append(
                    f"{case_id}: budget {budget:g} - allocated {total:g} != "
                    f"unallocated {unallocated_value:g}"
                )
            if unallocated_value < -0.011:
                problems.append(f"{case_id}: negative unallocated budget")

        for entry in json.loads(row["decision_metrics_json"]):
            for side in ("primary", "secondary"):
                metric = entry.get(side)
                if metric is None:
                    problems.append(f"{case_id}: decision metric entry lacks {side}")
                    continue
                if metric.get("status") not in STATUSES:
                    problems.append(
                        f"{case_id}: {side} status {metric.get('status')!r} is not one of "
                        f"{sorted(STATUSES)}"
                    )
                if metric.get("status") == "pending" and metric.get("value") is not None:
                    problems.append(f"{case_id}: a pending {side} must report null, not a value")
            secondary = entry.get("secondary") or {}
            if secondary.get("value") is None and secondary.get("meets_limit") is not None:
                problems.append(
                    f"{case_id}: meets_limit must be null when the secondary value is null"
                )

        for comparison in json.loads(row["comparisons_json"]):
            status = comparison.get("status")
            if status not in ("analyzed", "proposed"):
                problems.append(f"{case_id}: comparison status {status!r} is invalid")
            if status == "proposed" and comparison.get("comparison_id") is not None:
                problems.append(f"{case_id}: a proposed comparison must carry a null ID")
            if status == "analyzed" and not comparison.get("comparison_id"):
                problems.append(f"{case_id}: an analyzed comparison needs its real ID")
            for key in ("arms", "varied", "held_fixed"):
                value = comparison.get(key)
                if not isinstance(value, list) or not all(isinstance(v, str) for v in value):
                    problems.append(f"{case_id}: comparison {key} must be a list of strings")

        if not row["rationale"].strip():
            problems.append(f"{case_id}: rationale is empty")

    notes.append(f"records parsed: {len(rows)}")
    notes.append(f"case ID coverage: {len(set(seen) & set(requests))}/{len(requests)}")
    notes.append(f"cases with nothing funded: {empty_allocations}")
    notes.append("line endings: LF")
    notes.append(f"encoding: UTF-8 without BOM")

    print("output.csv release check")
    print("-" * 40)
    for note in notes:
        print(f"  {note}")
    print("-" * 40)
    if problems:
        print(f"FAIL: {len(problems)} problem(s)")
        for problem in problems[:60]:
            print(f"  - {problem}")
        if len(problems) > 60:
            print(f"  ... and {len(problems) - 60} more")
        print("\nFix the solution and rerun `python code/main.py`. Never edit output.csv by hand.")
        return 1
    print("PASS: output.csv satisfies the published submission contract.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

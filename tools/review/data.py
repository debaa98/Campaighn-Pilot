"""Load the artifacts of the last run.

Everything the UI shows is read from output.csv, the generated reports, the
per-case traces and the supplied dataset. Nothing is simulated: where a figure
is not present in the artifacts it is reported as unavailable rather than
filled in with a plausible number.
"""

from __future__ import annotations

import csv
import json
import re
import sqlite3
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Tuple

REPO = Path(__file__).resolve().parents[2]
OUTPUT_CSV = REPO / "output.csv"
TRACES = REPO / "code" / "evaluation" / "traces"
EVALUATION = REPO / "code" / "evaluation" / "evaluation.md"
USAGE = REPO / "code" / "evaluation" / "usage_report.md"
REQUESTS_CSV = REPO / "dataset" / "marketing_requests.csv"
SCOPES_DB = REPO / "dataset" / "case_scopes.sqlite"

csv.field_size_limit(10 ** 7)

JSON_COLUMNS = (
    "allocations_json",
    "decision_metrics_json",
    "creative_recommendations_json",
    "comparisons_json",
    "evidence_refs_json",
)


@dataclass
class Metric:
    """One figure for a KPI card. ``value`` is None when it is not measurable."""

    label: str
    value: Optional[str]
    icon: str
    tone: str = ""          # "is-green", "is-orange" or empty
    note: str = ""
    spark: List[float] = field(default_factory=list)
    spark_color: str = "var(--viz-allocated)"


class Run:
    def __init__(self) -> None:
        self.records: List[Dict[str, str]] = []
        self.parsed: Dict[str, Dict] = {}
        self.requests: Dict[str, Dict[str, str]] = {}
        self.scopes: Dict[str, Dict[str, object]] = {}
        self.traces: Dict[str, Dict] = {}
        self.problems: List[str] = []
        self.load()

    # ------------------------------------------------------------- loading

    def load(self) -> None:
        if not OUTPUT_CSV.exists():
            self.problems.append(
                "output.csv is not present. Run `python code/main.py` to produce it."
            )
            return
        with OUTPUT_CSV.open(encoding="utf-8", newline="") as handle:
            self.records = list(csv.DictReader(handle))
        for row in self.records:
            case_id = row.get("case_id", "")
            fields: Dict[str, object] = {}
            for column in JSON_COLUMNS:
                raw = (row.get(column) or "").strip()
                try:
                    fields[column] = json.loads(raw) if raw else []
                except json.JSONDecodeError as exc:
                    fields[column] = []
                    self.problems.append(f"{case_id}: {column} did not parse ({exc})")
            self.parsed[case_id] = fields

        if REQUESTS_CSV.exists():
            with REQUESTS_CSV.open(encoding="utf-8", newline="") as handle:
                for row in csv.DictReader(handle):
                    self.requests[row["case_id"]] = row

        if SCOPES_DB.exists():
            connection = sqlite3.connect(f"file:{SCOPES_DB}?mode=ro", uri=True)
            connection.row_factory = sqlite3.Row
            for row in connection.execute("select * from case_scopes"):
                self.scopes.setdefault(row["scope_id"], dict(row))
            connection.close()

        if TRACES.exists():
            for path in TRACES.glob("*.json"):
                try:
                    self.traces[path.stem] = json.loads(path.read_text(encoding="utf-8"))
                except json.JSONDecodeError:
                    self.problems.append(f"{path.name} did not parse")

    # ------------------------------------------------------------ helpers

    def allocations(self, case_id: str) -> List[Dict]:
        return self.parsed.get(case_id, {}).get("allocations_json", [])

    def funded_usd(self, case_id: str) -> float:
        return sum(float(a.get("allocation_usd") or 0) for a in self.allocations(case_id))

    def unallocated_usd(self, case_id: str) -> float:
        row = next((r for r in self.records if r["case_id"] == case_id), None)
        return float((row or {}).get("unallocated_budget_usd") or 0)

    def budget_usd(self, case_id: str) -> float:
        return self.funded_usd(case_id) + self.unallocated_usd(case_id)

    def placement(self, scope_id: str) -> Tuple[Optional[str], Optional[str], bool]:
        scope = self.scopes.get(scope_id)
        if not scope:
            return None, None, True
        place = scope.get("region") or scope.get("country")
        return place, scope.get("audience"), bool(scope.get("eligible"))

    # ------------------------------------------------------------- totals

    @property
    def total_allocated(self) -> float:
        return sum(self.funded_usd(cid) for cid in self.parsed)

    @property
    def total_unallocated(self) -> float:
        return sum(float(r.get("unallocated_budget_usd") or 0) for r in self.records)

    @property
    def total_budget(self) -> float:
        return self.total_allocated + self.total_unallocated

    @property
    def cases_with_funding(self) -> int:
        return sum(1 for cid in self.parsed if self.allocations(cid))

    # ------------------------------------------------------ parsed reports

    def evaluation_figures(self) -> Dict[str, int]:
        if not EVALUATION.exists():
            return {}
        text = EVALUATION.read_text(encoding="utf-8")
        found: Dict[str, int] = {}
        for key, pattern in (
            ("evaluated", r"Cases evaluated: \*\*(\d+)\*\*"),
            ("passed", r"\n- Pass: \*\*(\d+)\*\*"),
            ("notes", r"Pass with notes[^:]*: \*\*(\d+)\*\*"),
            ("failed", r"Fail \(one or more objective violations\): \*\*(\d+)\*\*"),
            ("held_back", r"held back in error: \*\*(\d+)\*\*"),
            ("traps", r"traps caught: \*\*(\d+)\*\*"),
        ):
            match = re.search(pattern, text)
            if match:
                found[key] = int(match.group(1))
        return found

    def evaluation_groups(self) -> List[Tuple[str, int, int]]:
        """(group, checks run, violations) for each objective check group."""
        if not EVALUATION.exists():
            return []
        text = EVALUATION.read_text(encoding="utf-8")
        groups: List[Tuple[str, int, int]] = []
        for match in re.finditer(
            r"^\| (structural|cutoff|eligibility|arithmetic|decision|reasoning) \| "
            r"(\d+) \| (\d+) \|$",
            text,
            re.MULTILINE,
        ):
            groups.append((match.group(1), int(match.group(2)), int(match.group(3))))
        return groups

    def usage_figures(self) -> Dict[str, str]:
        if not USAGE.exists():
            return {}
        text = USAGE.read_text(encoding="utf-8")
        found: Dict[str, str] = {}
        for key, pattern in (
            ("calls", r"\| Model calls attempted \| ([\d,]+) \|"),
            ("billed", r"\| Model calls billed \| ([\d,]+) \|"),
            # The totals row is emphasised in the generated report, so the
            # asterisks are optional in both the label and the value.
            ("tokens", r"\|\s*\*{0,2}Total tokens\*{0,2}\s*\|\s*\*{0,2}([\d,]+)"),
            ("cost", r"Estimated total cost \(USD\)\*{0,2}\s*\|\s*\*{0,2}\$([\d.,]+)"),
            ("provider", r"Provider: \*{0,2}([^\n.*]+)"),
        ):
            match = re.search(pattern, text)
            if match:
                found[key] = match.group(1).strip()
        return found

    # --------------------------------------------------------- trace rollups

    def solver_rollup(self) -> Dict[str, object]:
        policies: Counter = Counter()
        compiled = rejected = 0
        outcomes = 0.0
        disagreements: List[str] = []
        for case_id, trace in self.traces.items():
            solver = (trace.get("decision") or {}).get("solver") or {}
            if not solver:
                continue
            policies[str(solver.get("policy", "unknown"))] += 1
            compiled += int(solver.get("options_compiled") or 0)
            rejected += int(solver.get("options_rejected") or 0)
            outcomes += float(solver.get("expected_outcomes") or 0)
            if solver.get("cross_check_disagreement"):
                disagreements.append(case_id)
        return {
            "policies": policies,
            "options_compiled": compiled,
            "options_rejected": rejected,
            "expected_outcomes": outcomes,
            "disagreements": sorted(disagreements),
        }

    def evidence_status_mix(self) -> Counter:
        """How the reported metrics are classified across the whole run."""
        mix: Counter = Counter()
        for fields in self.parsed.values():
            for entry in fields.get("decision_metrics_json", []):
                for slot in ("primary", "secondary"):
                    block = entry.get(slot) or {}
                    status = block.get("status")
                    if status:
                        mix[str(status)] += 1
        return mix

    def deployment_distribution(self, bands: int = 10) -> List[Tuple[str, int]]:
        """Share of each case's budget that was deployed, bucketed."""
        counts = [0] * bands
        for case_id in self.parsed:
            budget = self.budget_usd(case_id)
            if budget <= 0:
                continue
            share = min(0.9999, self.funded_usd(case_id) / budget)
            counts[int(share * bands)] += 1
        return [
            (f"{int(index * 100 / bands)}", count) for index, count in enumerate(counts)
        ]

    # ---------------------------------------------------------------- KPIs

    def kpis(self) -> List[Metric]:
        allocated = self.total_allocated
        unallocated = self.total_unallocated
        budget = self.total_budget
        rollup = self.solver_rollup()
        evaluation = self.evaluation_figures()
        usage = self.usage_figures()
        spread = [float(count) for _, count in self.deployment_distribution()]

        metrics: List[Metric] = [
            Metric(
                "Total campaign budget",
                f"${budget:,.0f}",
                "wallet",
                note=f"across {len(self.records):,} scored requests",
            ),
            Metric(
                "Allocated budget",
                f"${allocated:,.0f}",
                "coins",
                "is-green",
                note=(
                    f"{allocated / budget * 100:.1f}% of the budget deployed"
                    if budget
                    else "no budget recorded"
                ),
                spark=spread,
            ),
            Metric(
                "Unallocated budget",
                f"${unallocated:,.0f}",
                "inbox",
                "is-orange",
                note=(
                    f"held back on {len(self.records) - self.cases_with_funding:,} "
                    f"cases with nothing fundable, and as residue elsewhere"
                ),
                spark_color="var(--viz-unallocated)",
            ),
        ]

        expected = float(rollup["expected_outcomes"] or 0)
        if expected > 0:
            metrics.append(
                Metric(
                    "Cost per outcome",
                    f"${allocated / expected:,.2f}",
                    "target",
                    note="blended over the solver's projected outcomes, not a measured result",
                )
            )
        else:
            metrics.append(
                Metric("Cost per outcome", None, "target",
                       note="no projected outcome total in the traces")
            )

        if budget:
            metrics.append(
                Metric(
                    "Optimization efficiency",
                    f"{allocated / budget * 100:.1f}%",
                    "trending",
                    "is-green",
                    note="budget deployed against budget available",
                )
            )

        compiled = int(rollup["options_compiled"])
        rejected = int(rollup["options_rejected"])
        if compiled or rejected:
            metrics.append(
                Metric(
                    "Eligible advertisements",
                    f"{compiled:,}",
                    "megaphone",
                    note=f"compiled as fundable; {rejected:,} ruled out with a recorded reason",
                )
            )

        if evaluation.get("evaluated"):
            passed = evaluation.get("passed", 0)
            total = evaluation["evaluated"]
            failed = evaluation.get("failed", 0)
            metrics.append(
                Metric(
                    "Evaluation pass rate",
                    f"{passed / total * 100:.1f}%",
                    "circle-check",
                    "is-green" if not failed else "is-orange",
                    note=f"{passed:,} of {total:,} cases, {failed:,} failed",
                )
            )

        if usage:
            calls = usage.get("calls", "0")
            cost = usage.get("cost")
            no_calls = calls in ("0", "0,0", "")
            metrics.append(
                Metric(
                    "AI inference cost",
                    f"${cost}" if cost else None,
                    "cpu",
                    "" if no_calls else "is-green",
                    note=(
                        "no model call was attempted in this run, so nothing was billed"
                        if no_calls
                        else f"{calls} model calls, {usage.get('tokens', '0')} tokens"
                    ),
                )
            )
        return metrics

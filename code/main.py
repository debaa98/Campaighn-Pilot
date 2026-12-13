#!/usr/bin/env python3
"""CampaignPilot - HackerRank Orchestrate, December 2026.

One command produces the submission:

    python code/main.py

It writes ``output.csv`` at the repository root, the scored agent traces, the
per-case evaluator verdicts in ``code/evaluation/evaluation.md``, and the token
and cost report in ``code/evaluation/usage_report.md``.

A model is used only when ``ANTHROPIC_API_KEY`` is set. Without one the agent
runs its deterministic path, and the usage report says so rather than inventing
numbers.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from campaignpilot.agent import CampaignAgent
from campaignpilot.dataset import Dataset
from campaignpilot.evaluator import evaluate_plans, write_evaluation_report
from campaignpilot.llm import DEFAULT_MODEL, UsageLedger, build_model
from campaignpilot.reporting import write_usage_report
from campaignpilot.writer import write_output_csv

REPO_ROOT = Path(__file__).resolve().parent.parent


def parse_args(argv=None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="campaignpilot", description=__doc__.splitlines()[0]
    )
    parser.add_argument(
        "--dataset", default=str(REPO_ROOT / "dataset"), help="kickoff dataset directory"
    )
    parser.add_argument(
        "--requests",
        default=None,
        help="requests CSV (default: <dataset>/marketing_requests.csv)",
    )
    parser.add_argument(
        "--output", default=str(REPO_ROOT / "output.csv"), help="submission CSV path"
    )
    parser.add_argument(
        "--traces",
        default=str(REPO_ROOT / "code" / "evaluation" / "traces"),
        help="directory for the scored agent traces",
    )
    parser.add_argument(
        "--evaluation",
        default=str(REPO_ROOT / "code" / "evaluation" / "evaluation.md"),
        help="evaluator report path",
    )
    parser.add_argument(
        "--usage-report",
        default=str(REPO_ROOT / "code" / "evaluation" / "usage_report.md"),
        help="token and cost report path",
    )
    parser.add_argument("--model", default=os.environ.get("CAMPAIGNPILOT_MODEL", DEFAULT_MODEL))
    parser.add_argument(
        "--cache-dir",
        default=str(REPO_ROOT / ".cache" / "model"),
        help="response cache directory; pass empty to disable",
    )
    parser.add_argument("--max-output-tokens", type=int, default=2000)
    parser.add_argument(
        "--offline",
        action="store_true",
        help="force the deterministic path and make no model calls",
    )
    parser.add_argument("--limit", type=int, default=0, help="plan only the first N requests")
    parser.add_argument(
        "--case", action="append", default=[], help="plan only these case IDs"
    )
    parser.add_argument(
        "--no-traces", action="store_true", help="skip writing per-case trace files"
    )
    parser.add_argument("--quiet", action="store_true")
    return parser.parse_args(argv)


def main(argv=None) -> int:
    args = parse_args(argv)
    started = time.time()

    dataset_dir = Path(args.dataset)
    requests_csv = Path(args.requests) if args.requests else dataset_dir / "marketing_requests.csv"

    data = Dataset(dataset_dir)
    requests = data.load_requests(requests_csv)
    if args.case:
        wanted = set(args.case)
        requests = [r for r in requests if r.case_id in wanted]
    if args.limit:
        requests = requests[: args.limit]

    ledger = UsageLedger()
    model = build_model(ledger, args)
    agent = CampaignAgent(data, model=model, use_model=not args.offline)

    if not args.quiet:
        backend = (
            f"{model.provider} / {getattr(model, 'model', 'none')}"
            if getattr(model, "available", False)
            else "deterministic (no model configured)"
        )
        print(f"CampaignPilot: {len(requests)} requests, backend: {backend}", flush=True)

    trace_dir = Path(args.traces)
    if not args.no_traces:
        trace_dir.mkdir(parents=True, exist_ok=True)

    plans = []
    rows = []
    for index, request in enumerate(requests, start=1):
        plan = agent.plan(request)
        plans.append(plan)
        rows.append(plan.row())
        if not args.no_traces:
            (trace_dir / f"{request.case_id}.json").write_text(
                json.dumps(plan.trace, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
                newline="\n",
            )
        if not args.quiet and (index % 50 == 0 or index == len(requests)):
            print(f"  planned {index}/{len(requests)}", flush=True)

    written = write_output_csv(args.output, rows)
    if not args.quiet:
        print(f"wrote {written} records to {args.output}", flush=True)

    verdicts = evaluate_plans(data, plans)
    write_evaluation_report(args.evaluation, verdicts, plans)
    write_usage_report(
        args.usage_report,
        ledger=ledger,
        requests_in_run=len(requests),
        model=model,
        dataset_dir=dataset_dir,
        requests_csv=requests_csv,
        args=args,
        elapsed_s=time.time() - started,
    )

    failures = [v for v in verdicts if v.verdict == "fail"]
    if not args.quiet:
        print(
            f"evaluator: {len(verdicts) - len(failures)} pass, {len(failures)} fail "
            f"-> {args.evaluation}",
            flush=True,
        )
        print(f"usage report -> {args.usage_report}", flush=True)
        print(f"done in {time.time() - started:.1f}s", flush=True)

    if getattr(model, "close", None):
        try:
            model.close()
        except Exception:
            pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

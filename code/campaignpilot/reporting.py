"""Token usage and cost report for the run that produced the submitted CSV."""

from __future__ import annotations

import hashlib
import os
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import List

from .llm import UsageLedger


def _digest(path: Path) -> str:
    try:
        return hashlib.sha256(path.read_bytes()).hexdigest()[:16]
    except OSError:
        return "unavailable"


def write_usage_report(
    path: Path | str,
    ledger: UsageLedger,
    requests_in_run: int,
    model,
    dataset_dir: Path,
    requests_csv: Path,
    args,
    elapsed_s: float,
) -> None:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    stats = ledger.to_dict(requests_in_run)
    available = bool(getattr(model, "available", False))
    model_name = getattr(model, "model", "none")
    provider = getattr(model, "provider", "none")

    lines: List[str] = []
    lines.append("# Token usage and cost")
    lines.append("")
    lines.append(
        "This report covers the single full-dataset run that produced the submitted "
        "`output.csv`. Separate development experiments and any cached assets computed "
        "in earlier runs are listed at the end and are not folded into these totals."
    )
    lines.append("")
    lines.append("## Run")
    lines.append("")
    lines.append(f"- Completed (UTC): {datetime.now(timezone.utc).isoformat(timespec='seconds')}")
    lines.append(f"- Requests in the run: **{requests_in_run}**")
    lines.append(f"- Wall clock: {elapsed_s:.1f}s")
    lines.append(f"- Python: {platform.python_version()} on {platform.system()}")
    lines.append(f"- Requests file: `{requests_csv.name}` (sha256:{_digest(requests_csv)})")
    lines.append(f"- Dataset directory: `{dataset_dir.name}`")
    # Report the cache as a repository-relative path: an absolute one would put
    # the participant's local account name into a submitted file.
    cache_dir = getattr(args, "cache_dir", None)
    if cache_dir:
        try:
            shown = Path(cache_dir).resolve().relative_to(Path.cwd().resolve()).as_posix()
        except ValueError:
            shown = Path(cache_dir).name
        lines.append(f"- Response cache: enabled at `{shown}`")
    else:
        lines.append("- Response cache: disabled")
    lines.append(f"- Retry policy: up to 4 attempts per call with exponential backoff and jitter")
    lines.append("")

    lines.append("## Models")
    lines.append("")
    if not available:
        lines.append(
            "- Provider: **none**. No model call was attempted in this run, so there are "
            "no tokens and no cost to report."
        )
        lines.append(
            "- The agent produced every plan on its deterministic path: metrics, "
            "allocations, caps, evidence citations, creative selection from the video "
            "segment and copy records, test design and rationale are all computed from "
            "the supplied tables."
        )
        lines.append(
            "- To run the same agent against a model, set `ANTHROPIC_API_KEY` and rerun "
            "`python code/main.py`. The model is then asked only for creative judgement "
            "and the client-facing prose; the arithmetic stays deterministic either way."
        )
    else:
        lines.append(f"- Provider: **{provider}**")
        lines.append(f"- Model: **{model_name}**")
        lines.append(f"- Max output tokens per call: {getattr(model, 'max_output_tokens', 'n/a')}")
        lines.append("- Temperature: 0.0")
    lines.append("")

    lines.append("## Totals")
    lines.append("")
    lines.append("| Measure | Value |")
    lines.append("| --- | ---: |")
    lines.append(f"| Model calls attempted | {stats['attempted_calls']} |")
    lines.append(f"| Model calls billed | {stats['billed_calls']} |")
    lines.append(f"| Cache hits (no call made) | {stats['cache_hits']} |")
    lines.append(f"| Input tokens | {stats['input_tokens']:,} |")
    lines.append(f"| Output tokens | {stats['output_tokens']:,} |")
    lines.append(f"| Cache write tokens | {stats['cache_creation_tokens']:,} |")
    lines.append(f"| Cache read tokens | {stats['cache_read_tokens']:,} |")
    lines.append(f"| **Total tokens** | **{stats['total_tokens']:,}** |")
    lines.append(f"| **Estimated total cost (USD)** | **${stats['total_cost_usd']:.4f}** |")
    lines.append("")
    lines.append(f"Per-request averages over {requests_in_run} requests:")
    lines.append("")
    lines.append("| Measure | Value |")
    lines.append("| --- | ---: |")
    lines.append(f"| Tokens per request | {stats['avg_tokens_per_request']:,.2f} |")
    lines.append(f"| Estimated cost per request (USD) | ${stats['avg_cost_per_request_usd']:.6f} |")
    lines.append("")

    if stats["by_model"]:
        lines.append("## Per-model breakdown")
        lines.append("")
        lines.append(
            "| Model | Provider | Calls | Input | Output | Cache write | Cache read | Cost (USD) |"
        )
        lines.append("| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |")
        for name, row in sorted(stats["by_model"].items()):
            lines.append(
                f"| {name} | {row['provider']} | {row['calls']} | {row['input_tokens']:,} | "
                f"{row['output_tokens']:,} | {row['cache_creation_tokens']:,} | "
                f"{row['cache_read_tokens']:,} | ${row['cost_usd']:.4f} |"
            )
        lines.append("")

    lines.append("## Cost basis and assumptions")
    lines.append("")
    lines.append(
        "- Cost is computed per call from the provider's reported `usage` block, not "
        "estimated from character counts."
    )
    lines.append(
        "- Published list prices in USD per million tokens are applied per model, with "
        "cache writes and cache reads priced separately from ordinary input."
    )
    lines.append(
        "- A call that failed every retry is counted as attempted and not billed, since "
        "no usage block was returned for it."
    )
    lines.append(
        "- A cache hit makes no request and is counted separately from billed calls."
    )
    lines.append(
        "- One model call is made per scored request at most. The system prompt is "
        "marked cacheable, so repeated runs read it from cache rather than re-sending it."
    )
    lines.append(
        "- Figures are an estimate of list-price cost. Negotiated rates, batch discounts "
        "and taxes are not modelled."
    )
    lines.append("")

    errors = [r for r in ledger.records if r.error]
    if errors:
        lines.append("## Calls needing attention")
        lines.append("")
        for record in errors[:20]:
            lines.append(
                f"- `{record.purpose}`: {record.error} (attempts: {record.attempts}, "
                f"billed: {record.billed})"
            )
        lines.append("")

    lines.append("## Separate from this run")
    lines.append("")
    lines.append(
        "- Development experiments, calibration against the 37 worked sample plans and "
        "the repeated sample replays used while building the planner are development "
        "activity and are excluded from the totals above."
    )
    lines.append(
        "- Responses already in the cache directory from an earlier run are reported as "
        "cache hits with zero cost, and the tokens they originally cost belong to that "
        "earlier run."
    )
    lines.append("")
    lines.append("No API keys, credentials or configuration secrets appear in this report.")

    target.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")

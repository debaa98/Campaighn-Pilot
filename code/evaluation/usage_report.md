# Token usage and cost

This report covers the single full-dataset run that produced the submitted `output.csv`. Separate development experiments and any cached assets computed in earlier runs are listed at the end and are not folded into these totals.

## Run

- Completed (UTC): 2026-12-13T09:24:27+00:00
- Requests in the run: **500**
- Wall clock: 4.2s
- Python: 3.14.0 on Windows
- Requests file: `marketing_requests.csv` (sha256:bd60db76ca825e5e)
- Dataset directory: `dataset`
- Response cache: enabled at C:\Users\Debabrata\hackerrank-orchestrate-december26\.cache\model
- Retry policy: up to 4 attempts per call with exponential backoff and jitter

## Models

- Provider: **none**. No model call was attempted in this run, so there are no tokens and no cost to report.
- The agent produced every plan on its deterministic path: metrics, allocations, caps, evidence citations, creative selection from the video segment and copy records, test design and rationale are all computed from the supplied tables.
- To run the same agent against a model, set `ANTHROPIC_API_KEY` and rerun `python code/main.py`. The model is then asked only for creative judgement and the client-facing prose; the arithmetic stays deterministic either way.

## Totals

| Measure | Value |
| --- | ---: |
| Model calls attempted | 0 |
| Model calls billed | 0 |
| Cache hits (no call made) | 0 |
| Input tokens | 0 |
| Output tokens | 0 |
| Cache write tokens | 0 |
| Cache read tokens | 0 |
| **Total tokens** | **0** |
| **Estimated total cost (USD)** | **$0.0000** |

Per-request averages over 500 requests:

| Measure | Value |
| --- | ---: |
| Tokens per request | 0.00 |
| Estimated cost per request (USD) | $0.000000 |

## Cost basis and assumptions

- Cost is computed per call from the provider's reported `usage` block, not estimated from character counts.
- Published list prices in USD per million tokens are applied per model, with cache writes and cache reads priced separately from ordinary input.
- A call that failed every retry is counted as attempted and not billed, since no usage block was returned for it.
- A cache hit makes no request and is counted separately from billed calls.
- One model call is made per scored request at most. The system prompt is marked cacheable, so repeated runs read it from cache rather than re-sending it.
- Figures are an estimate of list-price cost. Negotiated rates, batch discounts and taxes are not modelled.

## Separate from this run

- Development experiments, calibration against the 37 worked sample plans and the repeated sample replays used while building the planner are development activity and are excluded from the totals above.
- Responses already in the cache directory from an earlier run are reported as cache hits with zero cost, and the tokens they originally cost belong to that earlier run.

No API keys, credentials or configuration secrets appear in this report.

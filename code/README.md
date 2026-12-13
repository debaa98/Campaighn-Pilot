# CampaignPilot

Agent and evaluator for **HackerRank Orchestrate, December 2026 - "Are the Campaigns Working?"**

It reads 500 scored marketing requests, reconstructs what each client's records
actually showed on the request's decision date, and writes one campaign plan per
request to `output.csv` at the repository root.

---

## Setup

Python 3.10 or newer. The deterministic path needs nothing but the standard
library, so the solution runs with no install at all.

```bash
python -m pip install -r code/requirements.txt
```

`httpx` is needed only to call a model. `pytest` is needed only to run the tests.

Optional environment:

| Variable | Effect |
| --- | --- |
| `ANTHROPIC_API_KEY` | Enables the model layer. Unset, the agent runs its deterministic path and the usage report says so. |
| `ANTHROPIC_BASE_URL` | Alternate API endpoint. Defaults to `https://api.anthropic.com`. |
| `CAMPAIGNPILOT_MODEL` | Model ID. Defaults to `claude-opus-5`. |

No key, token or endpoint is read from a file in this archive, and none is
written to any output.

## One command to reproduce `output.csv`

From the repository root, with `dataset/` in place:

```bash
python code/main.py
```

That single run writes all four artifacts:

| Artifact | Path |
| --- | --- |
| Submission CSV | `output.csv` (repository root) |
| Scored agent traces | `code/evaluation/traces/<case_id>.json` |
| Evaluator verdicts | `code/evaluation/evaluation.md` |
| Token and cost report | `code/evaluation/usage_report.md` |

Then check the generated file against the published contract:

```bash
python code/validate_output.py
```

Useful flags: `--offline` forces the deterministic path, `--case case_01`
plans a single request, `--limit 20` plans the first twenty, and
`--requests dataset/sample_marketing_requests.csv` replays the worked samples.

## Tests

```bash
python -m pytest code/tests -q
```

The headline test replays all 37 published sample plans and requires an exact
match on the allocations, the unallocated budget, and every decision-metric
figure. The rest pin the cutoff rules, the eligibility rules, the projection
arithmetic, the directive parser and the output shape.

---

## How it works

### Deterministic core, model at the edge

Every number that reaches the client is computed from the supplied tables. The
model is asked only for judgement the records cannot settle: reading a creative,
designing a comparison, and writing the client-facing prose. The prompt hands it
figures already computed and forbids recomputing them, and the sanitiser drops
any ad, placement or source ID that did not come from the evidence pack. A model
failure therefore degrades the prose, never the plan.

```
request -> scopes & briefs -> measure every variant at the cutoff
        -> rollout (deterministic) -> inspect creative -> narrative -> row
```

| Module | Responsibility |
| --- | --- |
| `campaignpilot/dataset.py` | Loads and indexes all eight SQLite databases, the briefs and the media manifest once per run |
| `campaignpilot/metrics.py` | Cutoff-aware reconstruction of spend, qualifying outcomes, the primary metric and the secondary rate |
| `campaignpilot/requirements.py` | Reads the account-note directives carried in the question text |
| `campaignpilot/planner.py` | Builds the rollout, including the full-budget reservation mode |
| `campaignpilot/creative.py` | Reads copy, CTA, stills and video segments; recovers completed comparisons |
| `campaignpilot/narrative.py` | The evidence pack, the deterministic narrative, and the model-output sanitiser |
| `campaignpilot/evidence.py` | Citation assembly for `evidence_refs_json` |
| `campaignpilot/agent.py` | One plan per request, plus the trace the evaluator reads |
| `campaignpilot/evaluator.py` | Recomputes every figure and issues one verdict per case |
| `campaignpilot/llm.py` | Model client, usage metering, disk cache, retries, offline fallback |
| `campaignpilot/reporting.py` | `usage_report.md` |
| `campaignpilot/writer.py` | `output.csv`: UTF-8, LF, compact single-line JSON |

### The cutoff rule

A record exists for a decision only when its `reported_on` falls on or before the
request's `as_of`. Three consequences the dataset tests directly:

- A report published at the cutoff with a NULL count is **pending**, not zero. It
  gets `"status": "pending"`, `"value": null` and `"meets_limit": null`.
- A later settled report for the same delivery stays invisible until its own
  publication date, even though it sits in the same table.
- An ad limit whose `effective_on` is after the cutoff does not bind. One
  campaign carries a "next-cycle finance revision" dated the day after the
  cutoff; using it would change the answer.

### Reconstructing the metrics

For each ad variant in each of the case's own placements, pooled over that
variant's visible deliveries:

| Objective | Primary metric |
| --- | --- |
| `cost_per_outcome` | delivery spend / qualifying outcomes, in USD |
| `net_value` | qualifying outcomes x unit value - spend, in USD |
| `max_confirmed_outcomes` | the settled qualifying-outcome count |

The secondary metric is `numerator / denominator` as a percentage, checked
against the request's own operator and limit. The unit value for `net_value`
comes from the `outcome_value_usd` column, or from per-ad contribution terms
stated in the question, or - for full-budget reservations - from the signed
finance terms recorded in the ad-limit note in force at the cutoff.

### Building the rollout

Only placements attached to the case **and** flagged eligible can be reported or
funded. A placement in the right city with the wrong audience is a trap the
dataset plants repeatedly, and its results never justify a booking.

A variant is fundable when its primary metric is settled, its secondary metric
is settled and inside the limit, and it has spendable room. Those survivors form
**one global queue ordered by return per dollar of observed spend**, and each
draw is bounded by the tighter of the ad-level limit, the placement cap, and the
remaining balance.

One yardstick covers all three objectives. For cost per outcome it is outcomes
per dollar, the exact reciprocal of the cost, so the order is identical to
ranking by cost ascending. For net value it is net contribution per dollar of
observed spend. Because the queue is global rather than per placement, an
ad-level cap on the leader frees the balance for the next best compliant variant
anywhere - which is what the worked JBL sample calls "efficiency order", and what
the worked Barnes & Noble sample uses to order its two markets.

Money with no compliant home stays in `unallocated_budget_usd`, and the rationale
names the constraint that bound it.

Two request directives change the shape of the plan:

- **Evidence bar.** "Require at least N confirmed outcomes before funding an
  unproven option" blocks any variant under the bar, whatever its cost.
- **Full-budget reservations.** These requests state their own arithmetic:
  project whole qualifying outcomes by multiplying the reservation price by
  historical outcomes per historical ad dollar and rounding down, take the signed
  contribution per qualifying order, subtract the per-order incentive, then
  subtract the reservation price. At most one reservation is taken, and only on a
  positive projection. The primary metric is marked `projected`.

### How the solution uses comparison results

A **completed** comparison whose arms are deliveries in the case's own placements
is reported whenever it is visible at the cutoff, whether or not the question
names it. Both arms are recovered from the delivery, outcome and secondary
tables, so the finding carries each arm's spend, qualifying outcomes, cost per
outcome and secondary rate, and says which arms are still pending.

Credit for a specific element is given only when the arms isolate it. The arm
records name what changed; when more than one thing changed, the finding says the
result compares the full ads rather than any single element. This is why the
Starbucks comparison is reported as video-versus-text rather than as evidence
about the copy.

A **proposed** test is a plan for later and never moves today's money. It states
its arms, what varies, what is held fixed, and the decision rule - the result on
both the primary and the secondary metric that would change the plan. Where the
request gives prices, the proposal also carries `estimated_cost_usd` (both arms
plus any one-time fee), `available_for_test_usd` (the budget left after the
rollout) and `fits_budget`. `unallocated_budget_usd` is computed from the rollout
allocations alone, exactly as the contract requires.

Video segment timestamps are measured from the start of the linked original
video. When a later window out-earns the opening on CTA clicks per playback, the
recommendation is to test that moment as the opener, citing the segment report
and its timestamp.

### How the evaluator reviews decisions

`code/evaluation/evaluation.md` carries one verdict per scored `case_id`. The
evaluator recomputes every figure straight from the tables; it does not trust the
agent's working. Checks are grouped, and objective violations are kept apart from
subjective notes so prose can never mask a hard failure.

| Group | Checks |
| --- | --- |
| structural | JSON cells are arrays of objects; every ad, placement and source ID resolves; the rationale is present |
| cutoff | Nothing dated after `as_of` reaches the answer; a pending count is never read as a zero |
| eligibility | Money goes only to eligible placements of the case, inside both the placement cap and any ad-level limit |
| arithmetic | Spend, outcomes, the primary metric, the secondary rate and its limit check, the budget identity, the projection formula and any test cost |
| decision | The objective is followed, the secondary limit and evidence bar hold, at most one full-budget reservation is funded, and no compliant option is left unfunded while money and room remain |
| reasoning | *Subjective:* a cited creative detail when one was asked for, a completed comparison reported with both arms, a well-formed proposed test with its cost |

It also counts the planted traps caught - ineligible placements kept out of the
rollout, pending results not read as zeros, post-cutoff ad limits ignored - and
lists what remains unresolved at the cutoff for each case.

### Token and cost analysis

`code/evaluation/usage_report.md` covers the single full-dataset run that
produced the submitted CSV. Cost is computed per call from the provider's own
`usage` block, never estimated from character counts, with cache writes and cache
reads priced separately from ordinary input. Attempted and billed calls are
tracked separately, so a call that failed every retry is counted as attempted and
not billed. Development experiments and cached responses from earlier runs are
called out and excluded from the totals.

### Reproducibility and nondeterminism

The plan itself is fully deterministic: the same dataset and the same requests
file always produce the same allocations, metrics, caps, evidence citations and
evaluator verdicts, with or without a model.

Only the prose varies. The model runs at temperature 0 with a cacheable system
prompt and a disk cache keyed on the exact request body, so a rerun over a warm
cache reproduces the previous wording at no cost; a cold run against a hosted
model can word the rationale differently. To remove the variation entirely, run
`python code/main.py --offline`.

### Cost and token efficiency

- At most one model call per scored request, never a chain.
- The evidence pack is pre-reduced: the model receives computed figures and the
  records behind them, not the raw tables.
- The system prompt is marked cacheable, so it is written once and read
  thereafter.
- Stills are attached only when the request actually turns on an image detail,
  and at most three per call.
- Responses are cached on disk by content hash, so reruns and retries cost
  nothing for unchanged work.

## Layout

```
code/
├── README.md
├── main.py                      # the documented run command
├── validate_output.py           # release check for output.csv
├── requirements.txt
├── prompts/
│   └── plan_system_prompt.md    # the system prompt, as shipped
├── campaignpilot/               # agent, planner, evaluator, reporting
├── tests/
│   └── test_campaignpilot.py
└── evaluation/
    ├── evaluation.md            # one verdict per scored case
    ├── usage_report.md          # tokens and cost for the submitted run
    └── traces/                  # scored agent traces, one file per case
```

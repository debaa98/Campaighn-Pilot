# ARCHITECTURE

## Principle

**Money is decided by mathematics, never by a language model.**

The LLM reads creatives, designs comparisons and writes the client's
explanation. It never produces an allocation, a measurement, a source ID or a
statistic. Everything it is shown is already computed; everything it returns is
re-checked against the evidence set and dropped if it names anything the pack did
not contain. A total model outage degrades prose and nothing else.

## Pipeline

```
marketing request
  |
  v
[01] request understanding ....... requests/policy.py      typed DecisionPolicy
  |                                                        + obligation checklist
  v
[02] evidence retrieval .......... evidence/retrieval.py   read-only, per case_id
  |
  v
[03] temporal filtering .......... evidence/temporal.py    as_of point-in-time
  |                                                        version resolution
  v
[04] normalization + provenance .. evidence/normalization  EvidenceRecord, cents
  |
  v
[05] performance analytics ....... math_engine/metrics.py  exact, Fraction-based
  |
  v
[06] multimodal investigation .... multimodal/*           stateful workspace
  |
  v
[07] experiment analysis ......... experiments/*          arm reconstruction
  |
  v
[08] uncertainty analysis ........ math_engine/bounds.py  PASS / FAIL / UNKNOWN
  |
  v
[09] eligibility validation ...... evidence/eligibility   hard gates
  |
  v
[10] constraint compilation ...... optimization/compiler  typed Option set
  |
  v
[11] optimization ................ optimization/allocator MILP (HiGHS) + oracle
  |
  v
[12] counterfactual analysis ..... math_engine/sensitivity re-solve under change
  |
  v
[13] decision generation ......... agents/*               narrative only
  |
  v
[14] independent evaluation ...... evaluation/evaluator   5 layers, can disagree
  |
  v
[15] targeted correction ......... agents/orchestrator    bounded, logged
  |
  v
output.csv + traces + evaluation.md + usage_report.md
```

Stages 01-12 and 14 are deterministic and run with no network. Stages 06 and 13
are the only ones that may call a model, and both have deterministic fallbacks.

## Module dependency graph

```
                         config / schemas
                                |
        +-----------------+-----+--------+------------------+
        |                 |              |                  |
    ingestion         math_engine     runtime           multimodal
        |                 |              |                  |
        v                 |              |                  |
    evidence  <-----------+              |                  |
        |                 |              |                  |
        +--------+--------+              |                  |
                 |                       |                  |
                 v                       |                  |
           optimization                  |                  |
                 |                       |                  |
                 +---------+-------------+------------------+
                           |
                           v
                        agents
                           |
            +--------------+--------------+
            |                             |
            v                             v
        evaluation                     output
```

Edges point from dependency to dependent. There are no cycles. `math_engine`
imports nothing from `evidence`, `optimization`, `agents` or any model code, so
it is independently testable and runs standalone - a hard requirement.

## Package layout

```
code/
  main.py                    one documented command
  config.py                  typed runtime configuration
  schemas.py                 shared enums and typed contracts
  ingestion/                 request/brief loading, schema inspection, profiling
  evidence/                  retrieval, temporal, normalization, provenance,
                             eligibility
  math_engine/               metrics, aggregation, precision, bounds,
                             forecasting, economics, sensitivity
  optimization/              objective, constraints, compiler, allocator,
                             feasibility, solver_validation
  experiments/               arm reconstruction, comparison, test design
  multimodal/                image, video, frames, creative grounding
  agents/                    orchestrator, specialists, decision generation
  evaluation/               evaluator + five check layers, mutation tests
  runtime/                   model provider, cache, tracing, tokens, retry
  output/                    serializer, csv writer, schema validator
  tests/                     unit, integration, property, regression, adversarial
  prompts/                   versioned prompt templates
  docs/                      these engineering documents
```

`campaignpilot/` is retained as the thin facade the earlier calibration was
built against, and now re-exports from the modules above so that the 37-sample
regression fixture keeps running unchanged.

## Trust boundaries

| Source | Trust | Handling |
| --- | --- | --- |
| SQLite tables, briefs | trusted data | read-only, never mutated |
| Ad copy, CTA labels, `ad_limits.reason` | **untrusted text** | parsed by fixed regex for known contract terms only; never executed, never treated as instruction |
| Media assets | **untrusted bytes** | decoded in-process, no shell, path-confined under `dataset/media/` |
| Model output | **untrusted** | schema-validated, then every ad, scope and source ID checked against the case's own evidence set |
| API credentials | secret | read from environment only; never logged, never written to any artifact |

Prompt injection: text inside ad copy, image OCR, audio transcripts or business
documents cannot change tool permissions, eligibility, caps or allocations. The
optimizer never reads prose. Instruction-shaped strings recovered from creatives
are quoted as evidence, never followed.

## Determinism

Identical dataset plus identical requests file yields byte-identical
`output.csv` on the deterministic path. Guarantees:

- money in integer cents; comparisons in `Fraction`, never float
- stable total ordering on every sort, with ID tie-breakers
- MILP solution verified by exact arithmetic, and on small instances against an
  exhaustive oracle
- model calls at temperature 0, cacheable system prompt, responses cached by
  content hash
- `--offline` removes the model entirely

## Failure policy

A solver timeout, an infeasible model, a constraint violation found in
post-check, a non-integral booking or an unparseable model response is an
**execution error recorded against the case**. None of them is converted into a
financial recommendation. The run reports them; it does not paper over them.

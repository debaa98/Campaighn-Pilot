# IMPLEMENTATION_PLAN

## Status of the pre-existing baseline

A deterministic baseline was built and calibrated before this plan: it
reproduces all 37 worked sample plans exactly (270/270 decision-metric figures,
37/37 allocations and unallocated budgets) and runs 500 cases in 4.5 s with zero
objective violations. That calibration is the regression floor. **No phase below
may regress it**, and `tests/regression/test_worked_samples.py` enforces that on
every change.

What the baseline already has: cutoff-correct metric reconstruction, eligibility
gating, versioned ad-limit resolution, the global efficiency queue, the
full-budget reservation mode, the evidence-bar gate, evidence citation assembly,
creative reads from copy and video-segment records, completed-comparison
recovery, metered model access with an offline fallback, a grouped evaluator, the
CSV writer and the release check.

What this plan adds: exact arithmetic in cents, MILP optimization with four
explicit policies and an independent oracle, the uncertainty engine, forecasting
modes, counterfactuals, real multimodal inspection, experiment intelligence,
specialist components with selective support, the five-layer independent
evaluator, mutation and property testing, and the runtime engineering.

## Phases

| Phase | Deliverable | Acceptance |
| --- | --- | --- |
| 1 | Repository intelligence, the five engineering documents, profiler | Both dataset claims verified by measurement; docs reflect measured facts |
| 2 | `evidence/` with exact normalization and provenance | Worked samples still exact; every figure carries a source |
| 3 | `math_engine/` standalone, in cents | Bounds scenarios A-D pass; metrics match the samples to the cent; package imports with no network |
| 4 | `optimization/` MILP + 4 policies + oracle | Stress test matches; 100 seeded randomised scenarios agree with the oracle across all policies |
| 5 | case_01 end-to-end regression fixture | All eight expected findings reproduced from raw records; the planted mutation is caught |
| 6 | Five-layer evaluator, mutation + property suites | Mutation detection rate reported with denominator; property tests pass |
| 7 | `multimodal/` real frame extraction and grounding | Cited timestamps resolve to decoded frames; no claim without an inspected asset |
| 8 | `experiments/` reconstruction and feasibility | Both arms recomputed; single-element claims rejected when several things changed |
| 9 | `agents/` orchestration, specialists, selective support | Bounded rounds, full support logs, no majority override of a hard rule |
| 10 | Full 37 then 500 runs | Discrepancies analysed and systematic defects fixed, not special-cased |
| 11 | Packaging | code.zip and chat_transcript.zip per the official instructions |

## Dependency decisions

| Dependency | Decision | Reason |
| --- | --- | --- |
| `scipy` 1.18 + HiGHS | **adopted** | `scipy.optimize.milp` is the specified solver and is available |
| `numpy` 2.4 | adopted | oracle and randomised scenario generation |
| `hypothesis` | adopted | property tests |
| `opencv-python-headless` 5.1 | **adopted** | decodes the supplied mp4s and seeks by timestamp, verified |
| `Pillow` | adopted | still inspection and authorized crops |
| `pydantic` 2.12 | adopted for boundary contracts | schema validation of model output |
| `polars` | **declined** | the whole dataset is ~11k rows and loads in under a second; it would add a dependency and no measurable benefit |
| `OR-Tools` | **declined** | every constraint in this dataset is linear with integer cents; HiGHS is sufficient. Revisit only if a non-linear constraint appears |
| `ffmpeg` binary | **unavailable in this environment** | OpenCV decodes the assets without it; audio transcription is therefore out of reach and is declared as a gap rather than faked |
| `anthropic` SDK | declined | `httpx` against the Messages API keeps the provider interface thin and swappable |

## Declared gaps

Reported honestly rather than stubbed:

1. **Audio transcription.** No `ffmpeg` and no audio model in this environment.
   The video assets are inspected visually and through the supplied
   `video_segment_metrics`. No audio claim is made anywhere in the output.
2. **Model-backed run.** No `ANTHROPIC_API_KEY` is configured. All independent
   engineering work is complete and the model path is implemented, metered and
   cached; `usage_report.md` reports zero calls honestly until a key is
   supplied. This is a configuration gap, not a code gap.
3. **Shapley specialist study.** Implemented as an offline evaluation
   experiment over the 37 worked samples with the sample rubric as utility. It
   measures agreement with the worked plans, not advertising performance, and
   says so.

## Working agreements

- Every phase ends with: what was implemented, which files changed, the tests
  run, the **actual** results, and what remains unresolved.
- No hardcoded answers, no case-ID lookup tables, no sample-answer leakage into
  the decision path. The worked samples are used by tests only.
- Constraints are never weakened to make a case pass.
- Failures are reported, not hidden.

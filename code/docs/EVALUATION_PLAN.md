# EVALUATION_PLAN

The evaluator is built against the **dataset**, not against the planner. It
recomputes every figure from the SQLite tables and is able to return `FAIL` on a
plan the planner is confident in. Planner output is an input to be checked, never
ground truth.

Verdicts: `PASS`, `FAIL`, `REVIEW`. `REVIEW` covers subjective findings only -
prose, creative judgement, test wording - and is reported separately so it can
never mask a hard violation.

## Layer 1 - evidence correctness

| Check | Fails when |
| --- | --- |
| source existence | a cited `source_id` is absent from every table |
| case membership | a cited scope is not attached to this `case_id` |
| campaign membership | a funded ad is not in this `campaign_id` |
| scope correctness | a cited delivery is not in a scope of this case |
| delivery correctness | a cited report is not attached to a cited delivery |
| snapshot correctness | a superseded report version is used in place of the latest visible one |
| cutoff compliance | any cited record is dated after `as_of` |
| peer isolation | client money reaches an `ad_source = 'peer'` variant |
| rejected alternatives | the strongest rejected option is absent from the reported metrics |

## Layer 2 - mathematical correctness

Independently recomputed, in cents and `Fraction`: cost per outcome, conversion
metrics, secondary rates, pooled denominators, net contribution, forecasts,
uncertainty bounds and percentage-point differences. Mismatch beyond display
rounding is a `FAIL`.

## Layer 3 - decision correctness

| Check | Fails when |
| --- | --- |
| budget reconciliation | `budget - allocated != unallocated` |
| individual caps | a draw exceeds its ad-level `max_spend_usd` |
| group caps | a placement's total exceeds `max_spend_usd` |
| eligible placements | money reaches a scope not flagged eligible |
| fulfillment limits | projected outcomes exceed `remaining_capacity` |
| fixed bookings | more than one full-budget reservation is funded, or one is part-funded |
| secondary thresholds | a funded variant does not clear the limit |
| evidence bar | a funded variant sits under a stated minimum confirmed outcomes |
| objective alignment | a strictly better compliant option was available under the request's own objective |
| **unjustified hold** | money is held while a compliant option had both room and budget |

The last row is the conservatism check. A plan that holds everything is only
correct when nothing was fundable; the evaluator proves that independently.

## Layer 4 - experiment correctness

Arm membership against `ab_tests`; both arms' primary and secondary results
recomputed from their own deliveries; attribution validity - same audience,
placement, offer and measurement window; single-element causal claims rejected
when the arm records show several changes; proposed-test structure, cost
(`2 x per-arm + fee`), budget headroom after rollout, timing feasibility against
any stated result date, and a decision rule that names both metrics.

Also: proposed test cost must **not** be deducted from the rollout, and must not
be deducted twice from the reported headroom.

## Layer 5 - creative grounding

Every creative claim carries a resolvable `source_id`; cited timestamps fall
inside a real `video_segment_metrics` window for a delivery of this case; cited
copy appears verbatim in `ads.ad_copy` or `ads.cta`; language claims check both
the ad copy language and the audience language setting; production restrictions
in `ad_limits.reason` are respected; no visual claim exists without an inspected
asset.

## Mutation testing

Valid plans are deliberately corrupted and the evaluator must catch each defect.
Detection rate is reported with its denominator.

| # | Mutation | Expected catcher |
| --- | --- | --- |
| 1 | spend above budget | L3 budget |
| 2 | exceed an ad cap | L3 individual caps |
| 3 | exceed a scope cap | L3 group caps |
| 4 | fund a peer ad | L1 peer isolation |
| 5 | pending evidence replaced by zero | L2 arithmetic |
| 6 | use a future report | L1 cutoff |
| 7 | eligible scope swapped for a closed one | L3 eligibility |
| 8 | `<=` changed to `<` | L2 limit check |
| 9 | `>=` changed to `>` | L2 limit check |
| 10 | wrong denominator | L2 pooled rate |
| 11 | duplicated delivery record | L2 double counting |
| 12 | invented source reference | L1 source existence |
| 13 | removed experiment arm | L4 arm membership |
| 14 | test cost deducted twice | L4 test economics |
| 15 | unsupported creative causality | L4 single-element claim |
| 16 | wrong video timestamp | L5 timestamp validity |
| 17 | full booking made partial | L3 fixed bookings |
| 18 | supported plan replaced by a hold | L3 unjustified hold |

## Property tests

Input ordering invariance; budget conservation; non-negative allocations;
temporal cutoff invariance (shifting `as_of` later never removes evidence);
**cross-case isolation** on the 171 identical-text request pairs; cache
consistency (a cached answer equals the uncached one); exact arithmetic
correctness; deterministic solver behaviour across repeated runs.

## Optimizer verification

`scipy.optimize.milp` output is checked three ways: exact re-verification of
every constraint in integer cents; comparison against an exhaustive-search oracle
on small synthetic instances; and at least 100 randomised seeded scenarios
compared across all four policies. Any mismatch is investigated, not tolerated.

The overlapping-capacity stress test from the specification is a fixed
regression:

| Policy | Expected |
| --- | --- |
| EFFICIENCY | A $50, B $0, C $0, unallocated $50, 10 outcomes |
| VOLUME | A $0, B $50, C $50, unallocated $0, 17 outcomes |
| FILL | A $0, B $50, C $50, unallocated $0 |

## Acceptance targets

100% scored case coverage; 100% valid CSV structure; 100% budget
reconciliation; zero future-data leakage; zero invalid allocations; zero hard-cap
violations; zero fabricated references; zero unsupported financial claims;
complete verdict coverage; complete usage reporting.

**These are targets. `evaluation.md` reports measured results, failures and
unresolved cases included.**

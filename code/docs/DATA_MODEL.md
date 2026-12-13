# DATA_MODEL

Profiled from the supplied kickoff inputs. Every count below was measured, not
assumed; the profiler that reproduces them is `code/ingestion/data_profiler.py`.

## Table grain, keys and volume

| Source | Grain | Primary key | Rows |
| --- | --- | --- | ---: |
| `marketing_requests.csv` | one scored decision | `case_id` | 500 |
| `sample_marketing_requests.csv` | one worked decision | `case_id` | 37 |
| `case_scopes.sqlite` | one market/audience/placement | `scope_id` | 1,239 |
| `ads.sqlite` | one ad variant | `ad_id` | 221 |
| `delivery_report.sqlite` | one ad in one scope on one date | `delivery_id` | 2,155 |
| `outcome_reports.sqlite` | one event per delivery per publication date | `report_id` | 4,571 |
| `secondary_reports.sqlite` | one metric per delivery per publication date | `report_id` | 2,193 |
| `ad_limits.sqlite` | one limit version per scope/ad | `limit_id` | 792 |
| `ab_tests.sqlite` | one delivery inside one arm | `(comparison_id, arm_id, delivery_id)` | 210 |
| `video_segment_metrics.sqlite` | one timestamp window per delivery | `segment_report_id` | 594 |
| `campaign_briefs/*.md` | one campaign | `campaign_id` in the body | 30 |
| `media/` | one creative asset | path | 88 (60 jpg, 28 mp4) |

No table declares a SQL foreign key. The joins are by convention:

```
campaign_id  -> campaign_briefs/*.md, ads.campaign_id
case_id      -> case_scopes.case_id            (NULL for peer scopes)
scope_id     -> delivery_report.scope_id, ad_limits.scope_id
ad_id        -> delivery_report.ad_id, ads.ad_id, ad_limits.ad_id
delivery_id  -> outcome_reports, secondary_reports, ab_tests,
                video_segment_metrics
```

## Request fields

`case_id`, `campaign_id`, `question`, `as_of`, `decision_deadline`,
`budget_usd`, `objective`, `success_event`, `outcome_value_usd`,
`incentive_cost_usd`, `secondary_metric`, `secondary_operator`,
`secondary_limit_pct`.

Measured distributions over the 500 scored rows:

| Field | Values |
| --- | --- |
| `objective` | `cost_per_outcome` 418, `net_value` 52, `max_confirmed_outcomes` 30 |
| `secondary_operator` | `<=` 490, `>=` 10 |
| `secondary_metric` | 33 distinct |
| `campaign_id` | 30 distinct, 16-20 cases each |
| `budget_usd` | $120 - $215 |
| `outcome_value_usd` | populated on 36 rows |
| `incentive_cost_usd` | populated on 10 rows, all `net_value` |

## Scope semantics

`case_scopes` holds two populations distinguished by a table CHECK:

- **Client scopes** - `case_id` is set, `eligible` is set, `max_spend_usd` may
  be set. Only these can be reported or funded.
- **Peer scopes** - `case_id`, `eligible` and `max_spend_usd` are all NULL.
  Benchmark context only.

Per scored case: 1 scope (44 cases), 2 (355), 3 (92), 4 (9). Of those, the
**eligible** count is 1 (344), 2 (154), 3 (2). Every case therefore carries at
least one ineligible client scope in the majority of rows, and those are the
planted traps - typically the right city with the wrong audience, or the right
audience in an unapproved language market.

29 scopes carry `max_spend_usd = 0`: a closed placement, eligible but unbookable.

## Measurement status

Both report tables encode an unsettled measurement the same way, enforced by a
CHECK: `count`/`numerator` is NULL and `settles_on >= reported_on`. This is the
single most important semantic in the dataset.

- A report published on or before `as_of` with a NULL count is **pending**.
- A later report for the same delivery that settles the number is a *separate
  row* with its own `reported_on`, and is invisible until that date.
- `delivery_04` in the Starbucks campaign is the canonical case:
  `secondary-report_04` is pending at the Jun 5 cutoff and
  `secondary-report_05` settles it on Jun 8. A decision dated Jun 5 must see
  only the first.

Reports per delivery+event: 167 deliveries carry more than one outcome report
for the same event, and 76 carry more than one secondary report for the same
metric. Version resolution by `max(reported_on)` on or before the cutoff is
mandatory, not optional.

## Ad limits: versioned contract terms

`ad_limits` is not a flat cap table. Measured versions per `(scope_id, ad_id)`:
1 version (230 pairs), 2 (20), 3 (174). Each row carries `effective_on`, and
`reason` carries the signed business term in prose.

Two distinct uses:

1. **Spend caps.** 771 rows set `max_spend_usd`; 21 of those set it to 0, which
   is a hard block, often "the creative names the other market's parlour".
2. **Signed contribution terms.** For full-budget reservations the per-order
   contribution is stated in `reason`, e.g. *"Contribution is $9.20 per
   qualifying order, after merchandise and fulfillment costs and before the
   per-order incentive."* The campaign that uses this also carries a
   **next-cycle revision effective the day after the cutoff**, explicitly marked
   "Not approved for the current booking". Reading it would change the answer.

`remaining_capacity` appears on 18 rows. On 17 it accompanies
`max_spend_usd = 0` and is itself 0 - a fulfillment block. `ad-limit_01` is the
only row where it is a live bound (12 units against a $55 cap).

**No shared cap table exists.** `limit_id` is unique per row and never spans
multiple ads. The genuine shared constraint in this dataset is the *scope cap*:
one `max_spend_usd` that all ad variants in that placement draw against. The
optimizer models it as a group constraint for exactly this reason.

## Cross-case isolation: the 171 paired requests

**Verified.** 171 groups of exactly 2 scored requests are identical on every
field except `case_id` - identical question text included, 342 rows in all.
**All 171 groups resolve to different scope sets.** The two cases are different
decisions that read the same, so any cache keyed on question text, campaign or
objective would silently answer one case with the other's evidence.

Measured on the current run: all 171 pairs produce different allocations.
`tests/property/test_isolation.py` pins this.

## Creative assets

| Media kind | Ad variants |
| --- | ---: |
| image (`.jpg`) | 121 |
| video (`.mp4`) | 92 |
| text only | 8 |

Six ad variants name a `media_path` with no file behind it; inspection must
degrade rather than fail. 14 of the 221 ads are `ad_source = 'peer'`.

Videos decode at 30 fps, 640x360, 10 s, and seek by timestamp, so frame
extraction at a cited millisecond is real rather than nominal. Asset filenames
also encode the scene (`scheduled-pickup`, `payment-and-rewards`), which gives a
text handle on video content independent of any vision model.

## Request directives carried in prose

The questions reuse a stable set of account-note sentences. These are contract
terms, parsed deterministically:

| Directive | Cases |
| --- | ---: |
| "Explain which breakdown matters" | 44 |
| "A past campaign report looks stronger" | 38 |
| "Account note: Use the available room in each approved market..." | 34 |
| "Give the current rollout allocation and recommend a comparison..." | 34 |
| "Require at least N confirmed outcomes before funding an unproven option" | 40 |
| "Report both completed arms and what actually changed" | 30 |
| "Propose one follow-up A/B test on the rollout-ready creative" | 30 |
| "Decide what can go live today and cite the specific timestamp..." | 30 |
| "Keep the currently approved cue, audience, placement, offer..." | 30 |
| "Suggest one idea from the peer creative..." | 19 |
| "The reservations are full-budget alternatives" | 10 |
| "at least $N of media per arm plus a one-time $M setup fee" | 6 |

The evidence bar takes values 8, 9, 10 and 11. Test prices appear as
`$27/arm + $6 fee`, `$24/arm + $12`, `$20/arm + $16`.

## Known ambiguities

| Ambiguity | Resolution |
| --- | --- |
| No declared foreign keys | Join by convention, then assert referential integrity in the profiler |
| Several deliveries per `(ad, scope)` on 10 pairs | Pool spend and outcomes; pool the secondary as numerator/denominator sums, never as an average of percentages |
| `interactions` and `video_starts` are nullable | Treated as unavailable, never as zero |
| Unit value absent for `net_value` on 16 rows | From per-ad terms in the question (6) or the signed ad-limit note (10) |
| `fits_deadline` needs a stated result date | Emitted only when the request gives one; otherwise omitted |
| 6 ads reference missing media | Inspection returns `unavailable`; no claim is made about the asset |

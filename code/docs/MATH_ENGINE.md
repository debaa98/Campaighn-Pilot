# MATH_ENGINE

A standalone package under `code/math_engine/`. It imports nothing from the
evidence layer, the optimizer, the agents or any model client, and runs with no
network.

## Numeric policy

| Quantity | Representation | Why |
| --- | --- | --- |
| Money | `int` cents | no binary rounding; exact addition |
| Rates and ratios | `fractions.Fraction` | exact comparison against a limit |
| Reported values | `float`, rounded to 2 dp **at the edge only** | matches the published output format |
| Counts | `int` | never coerced from a NULL |

Eligibility is decided on the exact `Fraction`, never on the rounded display
value. This matters: 1/30 is 3.3333...%, which **fails** a 3.33% ceiling even
though the rounded display equals it. `Scenario D` in the bounds suite pins that
behaviour.

## Status lattice

`confirmed`, `pending`, `unavailable`, `partial_window`, `projected`.

A missing measurement is never zero. A pooled value is `partial_window` when any
contributing report is still pending, and `confirmed` only when all of them have
settled.

## Metrics

With `S` = spend in cents, `Q` = confirmed qualifying outcomes, `I` =
impressions, `C` = clicks, `P` = relevant eligible population, `v` = unit
contribution, `d` = incremental incentive per outcome:

| # | Quantity | Definition |
| --- | --- | --- |
| 10.1 | cost per outcome | `S / Q` |
| 10.2 | click-through rate | `C / I * 100` |
| 10.3 | funnel conversion rate | `Q / P * 100` |
| 10.4 | yield per dollar | `Q / S` |
| 10.5 | outcomes per $100 | `Q / S * 100` |
| 10.6 | secondary rate | `numerator / reviewed_denominator * 100` |
| 10.7 | pooled rate | `sum(num) / sum(den) * 100` |
| 10.8 | combined cost per outcome | `sum(S) / sum(Q)` |
| 10.9 | net contribution | `Q * (v - d) - S` |
| 10.10 | net per dollar | `net_value / S` |
| 10.11 | cushion (pp) | `limit - rate` for a ceiling; `rate - limit` for a floor |
| 10.12 | break-even contribution | `S / Q + d` |

**Pooling never averages percentages.** Numerators and denominators are summed
and divided once (10.7), and spend and outcomes are summed and divided once
(10.8). Averaging the two rates of unequal cohorts is a defect the mutation
suite plants deliberately.

**No double deduction.** Where the signed contribution already nets merchandise,
fulfillment and returns, only the request's per-order incentive is subtracted.
The ad-limit note states which costs it already covers, and the parser records
that so the incentive is applied exactly once.

Every operation returns `(value, status, provenance)`. A zero denominator yields
`(None, 'unavailable', ...)` and never raises.

## Uncertainty and bounds

For a **fixed** cohort of `N` reviewed records with `K` confirmed matching
events and `U` unresolved records, where each unresolved record can contribute at
most one matching event:

```
lower = 100 * K / N
upper = 100 * (K + U) / N
```

Worst-case eligibility:

```
ceiling (<=):  PASS iff upper <= limit
floor   (>=):  PASS iff lower >= limit
```

Headroom:

```
max_allowed          = floor(limit * N / 100)
additional_tolerated = max_allowed - K
minimum_required     = ceil(limit * N / 100)
additional_required  = max(0, minimum_required - K)
```

Three-state eligibility is `PASS`, `FAIL`, `UNKNOWN`. `UNKNOWN` is returned
whenever the bounds straddle the limit, and it never silently becomes a `PASS`.
A worst-case decision is used **only** where the request authorises one.

Fixed-denominator bounds are refused when the denominator is itself unknown or
still moving; the engine raises rather than producing a bound it cannot justify.

### Required regression scenarios

| Scenario | N | K | U | Limit | Expected |
| --- | ---: | ---: | ---: | --- | --- |
| A | 100 | 0 | 2 | `<= 2%` | upper 2%, worst case **PASS** |
| B | 100 | 1 | 2 | `<= 2%` | upper 3%, worst case **FAIL** |
| C | 50 | 47 | 0 | `>= 94%` | 94%, **PASS**; 46/50 = 92%, **FAIL** |
| D | 30 | 1 | 0 | `<= 3.33%` | exact 3.333...% > 3.33%, **FAIL** despite the rounded display matching |

## Forecasting

| Mode | Formula | When |
| --- | --- | --- |
| A - linear yield | `spend * Q_hist / S_hist` | flexible budget, matched history |
| B - whole-outcome block | `floor(price * Q_hist / S_hist)` | full-budget reservations |
| C - quoted booking | the documented quantity | the request states it |

Rules: forecasts apply only to matched historical deliveries, the unrounded
inputs are preserved alongside the result, projected outcomes are tagged
`projected` and never pooled with confirmed ones, and whole-outcome rounding is
applied at the booking level the request names - not per delivery. Extrapolation
beyond the supported range is refused rather than extended.

## Sensitivity and counterfactuals

Each counterfactual re-solves the optimization under one explicitly modified
assumption and returns a `CounterfactualResult`. The original evidence and the
current plan are never mutated; the modified world is a copy.

Supported perturbations: one more returned order, one fewer verified outcome,
+$1 of budget, a raised individual cap, a reopened placement, a different
contribution value (solving for break-even), and the arrival of a named pending
report. Only the ones that bear on the client's question are emitted.

The binding constraint is reported with its shadow price in the units the client
cares about - outcomes or dollars of net value per extra dollar of cap.

## Verification

- 100% branch coverage target on `math_engine/`
- property tests: pooling is order-invariant; money conserves; no negative
  allocation; exact and float paths agree to within display rounding
- the four bounds scenarios above as fixed regressions
- every metric cross-checked against the 37 worked sample plans, which match to
  the cent

## As built (phases 3 and 4)

The engine now exists as a standalone package. `code/tests/unit/test_math_engine.py`
proves the isolation claim in a separate interpreter: importing `math_engine`
must not load `campaignpilot`, `optimization`, `httpx`, `sqlite3`, `cv2`,
`scipy` or `numpy`. That test passes.

| Module | Section | Contents |
| --- | --- | --- |
| `precision.py` | 3.1 | integer cents, `to_fraction`, `satisfies`, `pp_cushion`, display rounding |
| `metrics.py` | 3.1 | the six published formulas, plus pooling and combined cost per outcome |
| `economics.py` | 3.1, 3.4 | `Q(V - I) - S`, net per dollar, break-even contribution |
| `bounds.py` | 3.2 | fixed-cohort bounds, PASS / FAIL / UNKNOWN, integer headroom |
| `forecasting.py` | 3.3 | linear yield, whole-outcome block, quoted booking |
| `sensitivity.py` | 3.8 | the six pure-arithmetic counterfactuals |

`optimization/` holds the parts that need a solver: `compiler.py` (section 3.5),
`allocator.py` (3.6), `oracle.py`, `counterfactual.py` (3.8 items 6 and 7).
`experiments/mathematics.py` holds section 3.7.

### Measured results

- The four named bounds scenarios A to D pass, including scenario D, where
  1/30 displays as 3.33 and still fails a 3.33% ceiling because the exact value
  is 3.3333...%.
- The published 3.2 example reproduces exactly: 100 observations, 1 confirmed
  error, 2 unresolved gives 1% to 3%, and the worst case fails a 2% ceiling.
- The 3.3 forecast reproduces exactly: `floor(135 x 7 / 80) = 11`.
- The 3.4 economics reproduce exactly: $1.95 at $13 contribution, and -$9.05 at
  $12, which the solver then declines.
- The 3.6 policy table reproduces exactly on the overlapping-capacity instance:
  EFFICIENCY gives A = $50 with 10 outcomes and $50 unallocated; VOLUME and
  FILL give B = $50 and C = $50 with 17 outcomes and nothing unallocated.
- 100 seeded randomized scenarios agree with an independent exhaustive-search
  oracle on all four policies.

### A documented disagreement with POLICY 1

The specification defines EFFICIENCY as the lowest blended cost per outcome.
The challenge's own worked samples do not use it. `case_01` funds Boston at
$9.00 per order alongside Seattle at $6.00; adding Boston raises the blend, so a
strict minimum-blend objective would fund Seattle alone and leave $55 idle. The
published answer funds both. The samples therefore maximise the client's return
subject to the caps, so `cost_per_outcome` and `max_confirmed_outcomes` map to
VOLUME and `net_value` maps to NET_VALUE. EFFICIENCY is implemented and tested,
and is selectable, but it is not what a scored request resolves to. The official
contract takes precedence over the architectural preference.

### Determinism

Two ad variants in one placement can carry identical spend and identical
confirmed outcomes, which makes several allocations exactly equally good. HiGHS
picks among them arbitrarily, so the solve is lexicographic in three stages:
primary objective, then the policy's tie-break, then the lowest option-id rank.
Before that third stage, 12 of the 500 scored cases disagreed with the greedy
cross-check; after it, none do.

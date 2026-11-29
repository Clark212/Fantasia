# 0.5.2 Counterfactual Reasoning pre-registration: what would Y have been, for this unit? (gate G52)

Written and committed to git before any held-out world below was generated or run. Stage 5, after 0.5.0 and 0.5.1 (G50
and G51 passed). The project owner: "yes go ahead with 0.5.2" (2026-11-29). If G52 passes, milestone 0.5.2 is marked
reached (`promoted_in_progress`); `asm.__version__` is unchanged. Anything not listed here is exploratory.

## Question
For a specific unit, with all its observed values known: had X been x' instead, what would Y have been? This differs
from 0.5.0's P(Y | do(X)). The unit's own values carry information about its hidden randomness, and an answer must use
it.

## The mechanism (`asm/causal_layer.py`: `mechanism`, `counterfactual`; engine `counterfactual`)
- **The graph:** the direct edges found by 0.5.1's randomized designs (status `direct` only).
- **The mechanisms:** each variable's P(v = 1 | do(parents)), estimated from the design records in which v was a target
  (its parents randomized). Configurations are smoothed toward v's design mean with 2 pseudo-records.
- **Abduction, action, prediction:**
  - **The noise model:** a threshold model, v = [u < P(v = 1 | parents)] with uniform u. An observed v = 1 puts u below
    its factual probability; v = 0 puts it above.
  - **The action:** x is set to x'.
  - **The prediction:** x's descendants are recomputed with the same u, enumerating their counterfactual values.
    Everything else keeps its observed value.
- **Tests:** `tests/test_alpha8_causal_layer.py` (9). One checks a hand-computed case: abduction gives .259 where the
  interventional answer is .206.

## The battery (`benchmarks/causal_counterfactual.py`; analysis and gate `benchmarks/causal_counterfactual_analyze.py --gate`)
- **Worlds:** 0.5.0's generator, with v = [u_v < p(parents)] and uniform u_v.
- **Learning:** every arm learns from the same 1000 passive records and 400 samples of 0.5.1's designs.
- **Queries:** 50 fresh units per world, each with one query. X and Y are random (X ≠ Y), and x' = 1 − X's value.
- **The truth is exact:** a posterior over the hidden causes given the unit, every noise interval kept, then the
  recomputation. It agrees with rejection-sampling simulation (seed 7: .204 vs .198 from 20,000 samples; seeds 3 and
  11 exact).
- **Arms:**

  | arm | what it predicts |
  |---|---|
  | asm | the mechanism above |
  | asm_no_abduction | the same model with fresh noise: the interventional answer, the unit's non-descendants held |
  | true_mechanisms | exploratory: the true observed graph and true mechanisms (marginalised over the hidden causes), same abduction |
  | conditional | passive P(Y = 1 \| X = x') |
  | factual | Y keeps its observed value |
- **Scores:** mean absolute error per world, over all queries and over changing queries (the truth differs from the
  observed value by at least 0.1); paired per-world differences with a 95% bootstrap interval (10,000 resamples, seed 0).

## Development (worlds 0-99, seen; `benchmarks/results/causal_counterfactual/development/`)
| arm | error, all queries | error, changing queries (635) |
|---|---|---|
| asm | .0348 | .265 |
| asm_no_abduction | .0440 | .263 |
| true_mechanisms | .0123 | .092 |
| conditional | .4930 | .203 |
| factual | .0798 | .626 |

- **All queries, error − asm:** factual +.045 [.038, .053]; asm_no_abduction +.009 [.007, .012]; conditional +.458
  [.446, .470].
- **Changing queries:** factual +.364 [.317, .409]. asm_no_abduction −.002 [−.009, .006], no difference. Conditional
  −.061 [−.096, −.027]: conditional is better.
- **Exploratory diagnosis, changing queries, 60 worlds:**

  | graph | mechanisms | error |
  |---|---|---|
  | learned | learned | .262 |
  | true | learned | .155 |
  | learned | true | .233 |
  | true | true | .092 |

  Missed edges (0.5.1's recall .65) cause most of the error: an unrecognized descendant keeps its observed value.
- **Tried and rejected:** keeping undetermined edges too made it worse (.151 all, .335 changing).

## Held-out worlds
- Seeds 30000-30199 (200 worlds), generated only after this commit, in shards.
- Analysed with `causal_counterfactual_analyze.py --gate` (`gate_g52`, committed with this file).
- Nothing is dropped or re-run.

## Gate G52 (all must hold over the 200 held-out worlds; every interval is of error(arm) − error(asm))
- **A1:** all queries, against factual: interval above 0.
- **A2:** all queries, against asm_no_abduction: interval above 0 (abduction helps).
- **A3:** all queries, against conditional: interval above 0.
- **B:** changing queries, against factual: interval above 0.

## Reported, not gated
- On changing queries, asm against conditional, against asm_no_abduction and against true_mechanisms.
- The learning gap.

## Limitations, stated in advance
- **Binary variables, lab worlds,** and a noise model (threshold with uniform noise) that matches the generator's.
  Counterfactuals are not identifiable without such an assumption; real systems may violate it.
- **Hidden confounders couple the noises of different variables,** which ASM's abduction treats as independent.
- **The thresholds come from development,** and the battery was written with the mechanism.

# 0.5.2 Counterfactual Reasoning: what would Y have been, for this unit? (gate G52 passed, 2026-11-29)

**G52 passed on 200 held-out worlds; milestone 0.5.2 is reached.** It is recorded as `promoted_in_progress`, since 0.4.9
is still open. `asm.__version__` is unchanged.

## Objective
0.5.0 answered "what happens on average if I set X?" and 0.5.1 found the direct causal edges. 0.5.2 asks about one
specific case: given all its observed values, what would Y have been had X been different? The answer must use what
the case's own values reveal about its hidden randomness.

## Implementation (`asm/causal_layer.py`: `mechanism`, `counterfactual`; engine `counterfactual`)
- **Mechanisms:** P(v = 1 | do(parents)) is estimated from 0.5.1's design records in which v was a target, so its
  parents were randomized. Configurations are smoothed toward v's design mean.
- **Abduction, action, prediction** over the discovered graph, under a threshold model with uniform noise:
  - an observed value pins the case's noise to one side of its factual probability;
  - X is set to the other value;
  - its descendants are recomputed with that noise, and everything else keeps its observed value.
- **Tests:** `tests/test_alpha8_causal_layer.py`, 9 in all. One hand-computed case: abduction gives .259 where the
  population answer is .206.
- **Battery:** `benchmarks/causal_counterfactual.py`.
  - The truth is exact: a posterior over the hidden causes, every noise interval kept. It agrees with
    rejection-sampling simulation.
  - Analysis and gate: `benchmarks/causal_counterfactual_analyze.py --gate`.
- **Pre-registration:** `benchmarks/preregistration/causal_counterfactual_study.md`, commit 73c5e42.
- **Development** (worlds 0-99): a variant that also kept "undetermined" edges was worse (.151 against .035), so it
  was rejected.

## Results: held-out worlds 30000-30199 (`benchmarks/results/causal_counterfactual/heldout/`)
50 fresh cases per world, with one query each.

| arm | error, all 10,000 queries | error, 1255 changing queries |
|---|---|---|
| **asm** | **.0327** | .246 |
| asm_no_abduction (ASM's model, the case's randomness ignored) | .0406 | .244 |
| true_mechanisms (exploratory: true graph and mechanisms, same abduction) | .0112 | .083 |
| conditional (correlation, P(Y \| X = x')) | .4937 | .198 |
| factual ("nothing would change") | .0792 | .628 |

### Gate G52 (`heldout/gate.txt`): all four criteria hold
Error of the arm minus ASM's, over 200 worlds (95% bootstrap):

| criterion | interval | ASM better / worse |
|---|---|---|
| A1: against factual, all queries | +.047 [.041, .052] | 188 / 4 |
| A2: against no abduction, all queries | +.008 [.006, .010] | 156 / 38 |
| A3: against conditional, all queries | +.461 [.453, .469] | 200 / 0 |
| B: against factual, changing queries | +.397 [.367, .427] | 189 / 2 |

## What it shows, and what it does not
- **ASM reasons about the case, not just the population.**
  - Using the case's own randomness (abduction) lowers the error compared with the same model without it.
  - It knows when the answer would not change (non-descendants keep their values), which correlation does not: its
    error is .49.
  - It knows when the answer would change, which "nothing would change" does not.
- **Its weak spot is the questions whose answer actually changes:**
  - error .246, against .198 for correlation and .083 for the true-model ceiling;
  - abduction makes no difference there (−.003 [−.009, .003]).
- **The development diagnosis explains it:** most of the error comes from edges 0.5.1 missed (recall .65). A missed
  descendant keeps its observed value. The learned mechanisms add the rest.
- **What would close the gap:** better discovery (recall) and better mechanism estimates. These belong to 0.5.3
  (controlled experimentation) and 0.5.4 (intervention learning).

## Limitations
- **Binary variables, lab worlds,** and a noise model that matches the generator's. Counterfactuals are not
  identifiable without some such assumption, and real systems may violate it.
- **Hidden confounders couple the noise of different variables,** which ASM's abduction treats as independent.
- **The thresholds come from development,** and the battery was written with the mechanism.
- **The causal layer is in-memory,** not in the snapshot.

## Regression
- `test_alpha8_*`: 649 passed, 3 skipped.
- Historical `tests/`: 470 passed, 1 skipped.

The change is additive.

## Next
- **0.5.3 Controlled Experimentation:** experiments that spend the budget where the graph and mechanisms are still
  uncertain, aimed at the recall and estimation gaps above.
- **0.4.9 stays open** (deferred until after 0.5).

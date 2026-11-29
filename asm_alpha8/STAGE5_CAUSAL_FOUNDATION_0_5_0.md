# 0.5.0 Causal Reasoning Foundation: seeing versus doing (gate G50 passed, 2026-11-29)

**G50 passed on 200 held-out worlds; milestone 0.5.0 is reached.** It is recorded in `progress.json` as
`promoted_in_progress` because 0.4.9 is still open. `asm.__version__` stays 0.4.0-alpha.7.9. 0.4.9 remains open: the
owner deferred its three-door two-step fix until after 0.5.

## Objective
Stage 5 begins: "Move beyond recognizing correlations. Learn cause and effect." The owner chose "Do vs see" as the first
step (2026-11-29). ASM must:
- keep P(Y | X = x), learned from passive records, apart from P(Y | do(X = x)), learned from its own interventions;
- call a link causal only with intervention evidence;
- predict the outcomes of interventions better than correlation does, in worlds where hidden common causes make
  correlation mislead.

## Investigation
- ASM had no causal layer. `PersistentWorldModel` carries a `causal` flag that is always false: it records language
  events, not variables.
- `asm/coding/causal.py` (DEV35) intervenes on programs, not on world variables.
- The evidence models (`adaptive_evidence`, `evidence_dependency`) are engine-owned in-memory components; the new layer
  follows that pattern.

## Implementation
- **`asm/causal_layer.py`, `CausalLayer`:**
  - **Two separate count tables:** seeing (pairwise counts from passive records, plus marginals) and doing (counts
    under each do(X = x)).
  - **`effect(x, y)`:** `causal` when interventions on x shift y beyond an Agresti-Caffo interval, at family-wise
    α = 0.05 (Bonferroni over the pairs tested) with at least 20 records per value. `no_effect` when the interval lies
    below 0.1, otherwise `undetermined`.
  - **Passive data alone** give only `associated_untested` or `not_associated`.
  - **`predict_do`:** for an established effect, the intervention frequencies shrunk toward P(y) (20
    pseudo-observations); everywhere else, the no-effect default P(y), never the association.
  - **`next_experiment`:** the variable with the most unresolved associations, at its least-tested value.
- **Engine:**
  - methods `observe_variables`, `observe_intervention`, `predict_intervention`, `causal_effect`,
    `next_causal_experiment`;
  - config `causal_min_support`, `causal_alpha`, `causal_negligible`, `causal_prior_strength`.
- **Tests:** `tests/test_alpha8_causal_layer.py`, 5 tests: confounding without interventions, too little data staying
  undetermined, interventions separating confounding from effect, experiment choice, and the engine methods.
- **Battery:** `benchmarks/causal_foundation.py`; analysis and gate: `benchmarks/causal_foundation_analyze.py`.
- **Pre-registration:** `benchmarks/preregistration/causal_foundation_study.md`, commit ad83085.

### Development (worlds 0-99, seen; three versions, all kept)
1. **Normal interval, raw intervention frequencies:** 16.5% false claims, all at true-zero effects. The interval
   collapses at 0/20 and 20/20, and about 30 pairs per world were tested after every round. Error .059, worse than
   passive-only (.048).
2. **Agresti-Caffo, Bonferroni, shrinkage:** 2.3% false claims; error .052, still worse than passive-only, because
   about 80% of pairs have no effect and each got a noisy estimate.
3. **Effects predicted only where established (pre-registered):** error .033, against passive-only .048 and
   correlation .110; 2.3% false claims; recall .545.

## Results: held-out worlds 10000-10199 (`benchmarks/results/causal_foundation/heldout/`)
The truth is exact, by enumeration. Each world has 5-7 observed binary variables and 1-2 hidden confounders. ASM gets
1000 passive records and 400 interventions.

| arm | error, all pairs | error, true-effect pairs | claims | false-claim rate | recall |
|---|---|---|---|---|---|
| **asm** | **.0356** | .132 | 648 | **.028** | **.516** |
| random_experiments | .0374 | .144 | 474 | .013 | .384 |
| passive_only | .0505 | .210 | 0 | — | 0 |
| see (correlation) | .1120 | .072 | 4070 | .722 | .905 |

Paired error differences, arm − asm, over 200 worlds (95% bootstrap):

| arm | all pairs | ASM better / worse | true-effect pairs |
|---|---|---|---|
| see | +.0763 [.0709, .0819] | 200 / 0 | −.062 [−.070, −.054] |
| passive_only | +.0149 [.0138, .0160] | 194 / 1 | +.085 [.080, .090] |
| random_experiments | +.0017 [.0006, .0029] | 117 / 79 | +.013 [.006, .020] |

### Gate G50 (`heldout/gate.txt`): all five criteria hold
| criterion | result |
|---|---|
| A1: doing beats seeing (interval above 0) | [.071, .082] |
| A2: interventions help (interval above 0) | [.014, .016] |
| B1: no causal claim from passive data | 0 claims |
| B2: false-claim rate ≤ .05 | .028 |
| C: recall ≥ .40 | .516 |

## What it shows, and what it does not
- **ASM no longer confuses association with causation.** Correlation calls 72% of its links causal falsely; ASM 2.8%.
  Over all pairs ASM's intervention predictions have a third of correlation's error.
- **ASM's own experiment choice beats random experiments** (not gated): lower error, and 629 vs 468 true effects found.
  Its false-claim rate is higher (.028 vs .013), as more tests also mean more false positives.
- **On pairs with a true effect, correlation predicts better** (.072 vs .132). Many effects are not confounded, and the
  budget tests only about half of the variables. Correlation pays for this with 2940 false claims.
- **What would close that gap:** adjustment from passive data, which 0.5.1 (causal relationship discovery) can enable.

## Limitations
- **Lab worlds:** binary variables, a known variable set, a stationary world, clean interventions. The effects are
  total effects, not graph structure.
- **The thresholds come from development**, and the battery was written with the mechanism.
- **The layer is in-memory.** It is not yet persisted in the engine's snapshot; persistence and integration with the
  planner come later.

## Regression
- `test_alpha8_*`: 645 passed, 3 skipped.
- Historical `tests/`: 470 passed, 1 skipped.

The change is additive: a new module, new engine methods and new config settings.

## Next
- **0.5.1 Causal Relationship Discovery:** structure from observational and interventional data, which would enable
  backdoor adjustment for untested pairs.
- **0.4.9 stays open:** its three-door two-step fix comes after 0.5, by the owner's decision.

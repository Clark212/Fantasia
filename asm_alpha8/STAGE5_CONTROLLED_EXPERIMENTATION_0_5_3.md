# 0.5.3 Controlled Experimentation: more causal structure and better counterfactuals from the same budget (gate G53 passed, 2026-11-29)

**G53 passed on 400 held-out worlds; milestone 0.5.3 is reached.** It is recorded as `promoted_in_progress`, since 0.4.9
is still open. `asm.__version__` is unchanged.

## Objective
0.5.1's randomized designs found 65% of the direct causal edges, limited by statistical power. In 0.5.2 the missed edges
caused most of the counterfactual error. 0.5.3 asks whether, with the same data budget, controlled experimentation
finds more of the causal structure and answers counterfactuals better.

## Implementation (`asm/causal_layer.py`; `CausalLayer(controlled=True)`, `ASMConfig.causal_controlled`, default off)
- **Balanced assignment** (`CausalLayer.assignments`): in each batch every randomized variable is 1 in exactly half of
  the records.
- **Controlled (stratified) tests:** the test of x → y is repeated within strata of y's direct causes already found
  (pooled Agresti-Caffo difference), iterated until no new cause appears.
  - It is valid because every variable is randomized independently.
  - It removes the found causes' share of y's variance.
- **Off by default,** so 0.5.1's and 0.5.2's results reproduce unchanged.
- **Tests:** `tests/test_alpha8_causal_layer.py` (11). Stratification narrows a weak cause's interval from .14 to .08
  and reveals it.
- **Battery:** `benchmarks/causal_experimentation.py`. Analysis and gate: `benchmarks/causal_experimentation_analyze.py
  --gate`.
- **Pre-registration:** `benchmarks/preregistration/causal_experimentation_study.md`, commit 6267dda.
- **Development** (worlds 0-399): two further ideas were tried and rejected.
  - Grouping targets by design knowledge never triggered.
  - Allocating the budget to unresolved targets lowered recall.

## Results: held-out worlds 40000-40399 (`benchmarks/results/causal_experimentation/heldout/`)
Every arm gets the same 1000 passive records and 400 design samples.

| arm | precision | recall | edge F1 | counterfactual error, all | counterfactual error, changing |
|---|---|---|---|---|---|
| 0.5.1's designs | .974 | .620 | .762 | .0353 | .262 |
| **controlled** | **.980** | **.702** | **.813** | **.0301** | **.225** |
| stratified only | .976 | .663 | .788 | .0332 | .245 |
| balanced only | .979 | .654 | .784 | .0326 | .245 |

Gains of controlled over 0.5.1's designs, paired over 400 worlds (95% bootstrap):

| measure | gain |
|---|---|
| edge F1 | +.051 [.033, .069] |
| recall | +.065 [.044, .086] |
| counterfactual error, all queries | −.0052 [.0033, .0071] |
| counterfactual error, changing queries | −.035 [.020, .050] |

### Gate G53 (`heldout/gate.txt`): all four criteria hold
| criterion | result |
|---|---|
| A1: F1 gain, interval above 0 | [.033, .069] |
| A2: counterfactual gain, all queries, interval above 0 | [.0033, .0071] |
| A3: counterfactual gain, changing queries, interval above 0 | [.020, .050] |
| B: precision ≥ .95 | .980 |

## What it shows, and what it does not
- **The same budget now finds 70% of the direct edges instead of 62%, without more false ones** (precision .980).
  Counterfactuals improve with it.
- **Both components contribute** (stratified +.026 F1, balanced +.022), and together they roughly add.
- **The gain is incremental.**
  - Counterfactuals on changing queries (.225) are still behind correlation (0.5.2: .198) and far from the true-model
    ceiling (.083).
  - Recall stays at 70%: the budget (about 60 design records per target) still limits power.

## Limitations
- **Lab worlds,** binary variables (the stratified test is binary).
- **The thresholds come from development** (400 seen worlds).
- **The causal layer is in-memory,** not in the snapshot.

## Regression
- `test_alpha8_*`: 651 passed, 3 skipped.
- Historical `tests/`: 470 passed, 1 skipped.

The change is opt-in and additive.

## Next
- **0.5.4 Intervention Learning:** learning the mechanisms themselves from interventions. This is the other half of
  the counterfactual gap: with the true graph, learned mechanisms still cost .155 against .092 (0.5.2's diagnosis).
- **0.4.9 stays open** (deferred until after 0.5).

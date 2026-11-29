# 0.5.6 Causal Generalization: carrying a causal model to a related system (gate G56 passed, 2026-11-29)

**G56 passed on 400 held-out source/target pairs in two families; milestone 0.5.6 is reached.** It is recorded as
`promoted_in_progress`, since 0.4.9 is still open. `asm.__version__` is unchanged.

## Objective
ASM learns a causal world model of one system. It then meets a related system: the same variables and graph, but one
or two mechanisms changed, and a shifted background. Hidden causes' base rates move, which also changes their
children's mechanisms. With a quarter of the data, can ASM reuse what still holds and re-learn what changed? This is
the causal form of M4's structural-transfer question.

## Implementation (`asm/causal_layer.py` `transfer_from`; engine `transfer_causal_model`)
- **The graph:** the source's edges, minus those the target's designs confidently reject, plus those they find.
- **The mechanisms:** each combines the target's own (fused) estimate with the source's, by precision.
  - The source is discounted by the squared bias the two systems show for that variable, measured two ways: target
    design frequencies against the source mechanism, and target against source passive frequencies.
  - A changed mechanism shifts the passive data too, so a change is visible even where the target ran no experiment.
- **Tests:** `tests/test_alpha8_causal_layer.py` (15). In the transfer test, the invariant mechanism keeps the source's
  sharper estimate and the flipped one is re-learned.
- **Battery:** `benchmarks/causal_generalization.py`; analysis and gate: `benchmarks/causal_generalization_analyze.py
  --gate`.
- **Pre-registration:** `benchmarks/preregistration/causal_generalization_study.md`, commit d5d11de.
- **Development:** additive worlds only. The interaction family was held out.

## Results: held-out worlds (`benchmarks/results/causal_generalization/heldout/`)
- **Source:** 1000 passive records and 400 design samples.
- **Target:** 300 passive records and 100 design samples, the same for every arm.
- Errors are in the target.

**Additive (seeds 70000-70199):**

| arm | single | joint | mechanism, changed | mechanism, unchanged |
|---|---|---|---|---|
| **transfer** | **.0399** | **.0478** | .1099 | .0506 |
| target data only | .0589 | .0885 | .1113 | .0942 |
| source model unchanged | .0818 | .0940 | .3519 | .0557 |
| both systems' data pooled | .0641 | .0729 | .2831 | .0468 |

**Interaction (seeds 71000-71199):**

| arm | single | joint | mechanism, changed | mechanism, unchanged |
|---|---|---|---|---|
| **transfer** | **.0419** | **.0515** | .1095 | .0505 |
| target data only | .0545 | .0841 | .0991 | .1024 |
| source model unchanged | .0895 | .1006 | .3481 | .0519 |
| both systems' data pooled | .0707 | .0789 | .2819 | .0440 |

### Gate G56 (`heldout/gate.txt`): all 20 criteria hold
Error of the arm minus transfer's, 95% bootstrap:

| criterion | additive | interaction |
|---|---|---|
| single, vs target only | +.019 [.017, .021] | +.013 [.010, .015] |
| single, vs source only | +.042 [.038, .046] | +.048 [.044, .052] |
| single, vs pooled | +.024 [.021, .027] | +.029 [.026, .032] |
| joint, vs target only | +.041 [.036, .045] | +.033 [.028, .037] |
| joint, vs source only | +.046 [.041, .052] | +.049 [.044, .054] |
| joint, vs pooled | +.025 [.021, .030] | +.027 [.023, .032] |
| changed mechanisms, vs source only | +.242 [.208, .277] | +.239 [.207, .271] |
| changed mechanisms, vs pooled | +.173 [.144, .203] | +.172 [.148, .198] |
| changed mechanisms, vs target only (not worse by more than .02) | +.001 [−.009, .013] | **−.010 [−.018, −.001]** |
| unchanged mechanisms, vs target only | +.044 [.036, .052] | +.052 [.043, .061] |

## What it shows, and what it does not
- **ASM carries a causal model to a related system and is better there than any alternative,** on single and joint
  intervention queries, in both families: better than starting over with the new system's data, reusing the old model
  unchanged, or pooling both systems' data naively.
- **It re-learns what changed.** Reusing or pooling makes the changed mechanisms 2.5-3 times worse.
- **It keeps what did not change,** with half the error of starting over.
- **In the interaction family, the changed mechanisms come out slightly worse than starting over** (.110 vs .099; the
  interval [−.018, −.001] is inside the pre-registered .02 margin). Some of the source's discounted estimate still
  leaks into a changed mechanism.
- **Pooling is slightly better on unchanged mechanisms** (by .004-.007), but much worse on changed ones and on every
  query.

## Limitations
- **The target has the same variables (same names) and the same graph.** Mapping a renamed or restructured system
  onto a known one, the analogical part of M4, is not tested.
- **Lab worlds,** binary variables, and a single source.
- **One bias estimate per variable.**
- **The causal layer is in-memory,** not in the snapshot.

## Regression
- `test_alpha8_*`: 655 passed, 3 skipped.
- Historical `tests/`: 470 passed, 1 skipped.

The change is additive.

## Next
- **0.5.7 Causal Planning:** using the causal world model to choose interventions that achieve a goal.
- **0.4.9 stays open** (deferred until after 0.5).

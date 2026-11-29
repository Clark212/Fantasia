# 0.5.5 Causal World Models: one model for every intervention query (gate G55 passed, 2026-11-29)

**G55 passed on 400 held-out worlds in two families; milestone 0.5.5 is reached.** It is recorded as
`promoted_in_progress`, since 0.4.9 is still open. `asm.__version__` is unchanged.

## Objective
0.5.0-0.5.4 gave ASM separate pieces: what causes what (0.5.1, 0.5.3) and how each variable responds to its causes
(0.5.4). 0.5.5 joins them into one causal world model that answers any "what if I set these variables?" query. That
includes pairs ASM never intervened on singly, and joint interventions on several variables, which 0.5.0's layer
cannot answer.

## Implementation (`asm/causal_layer.py` `simulate_do`; engine `simulate_intervention`)
- **The query:** P(y = 1 | do(setting)), for any variables and any joint setting.
- **The computation** goes over y's ancestors in the discovered graph, stopping at the set variables, in topological
  order:
  - ancestors with no learned causes are drawn jointly from the passive records, keeping their shared hidden causes;
  - every other ancestor is enumerated through its learned (fused) mechanism.
- **Tests:** `tests/test_alpha8_causal_layer.py` (14). A chain with a hidden confounder checks that:
  - P(y | do x) is right within .05;
  - a joint intervention is answered;
  - the model does not reproduce correlation's exaggerated effect.
- **Development bug, found by that test and fixed:** with no root ancestors, the passive records were still counted
  as weights, which divided the answer by their number.
- **Battery:** `benchmarks/causal_world_model.py`; analysis and gate: `benchmarks/causal_world_model_analyze.py --gate`.
- **Pre-registration:** `benchmarks/preregistration/causal_world_model_study.md`, commit 1cd7a1b.
- **Development:** additive worlds only. The interaction family was kept for the held-out run.

## Results: held-out worlds (`benchmarks/results/causal_world_model/heldout/`)
Every arm gets 1000 passive records and 400 further samples. Mean absolute error against the exact truth:

**Additive worlds 60000-60199:**

| arm | single queries | true-effect pairs | joint queries |
|---|---|---|---|
| **world model** | **.0284** | .0817 | **.0361** |
| 0.5.0 layer (single interventions) | .0352 | .1329 | .0542 |
| model learned from passive data (PC) | .0612 | .1244 | .0946 |
| correlation | .1073 | .0717 | .1477 |

**Interaction worlds 61000-61199:**

| arm | single queries | true-effect pairs | joint queries |
|---|---|---|---|
| **world model** | **.0284** | .0771 | **.0381** |
| 0.5.0 layer | .0354 | .1296 | .0577 |
| model learned from passive data (PC) | .0590 | .1169 | .0953 |
| correlation | .1060 | .0678 | .1527 |

### Gate G55 (`heldout/gate.txt`): all 14 criteria hold
In each family the world model is better than every other arm on single and joint queries, and better than 0.5.0's
layer on true-effect pairs. Error of the arm minus the world model's, 95% bootstrap:

| arm | additive, single | additive, joint | interaction, single | interaction, joint |
|---|---|---|---|---|
| 0.5.0 layer | +.0068 [.005, .008] | +.018 [.015, .021] | +.0070 [.005, .009] | +.020 [.016, .023] |
| passive model | +.033 [.029, .037] | +.059 [.052, .065] | +.031 [.027, .034] | +.057 [.050, .064] |
| correlation | +.079 [.073, .084] | +.112 [.105, .119] | +.078 [.072, .083] | +.115 [.108, .122] |

On true-effect pairs, against 0.5.0's layer: +.057 [.049, .065] additive, +.058 [.051, .065] interaction.

## What it shows, and what it does not
- **One learned model now answers every intervention query** better than 0.5.0's direct interventions, better than a
  world model learned without interventions, and far better than correlation. That holds for joint interventions too.
- **0.5.0's main limitation is largely closed.** On pairs with a true effect, 0.5.0 could only fall back to "no
  effect" when untested (.133). The world model composes the effect through the graph (.082).
- **Correlation still predicts true-effect pairs about as well** (.072 vs .082 additive; the interval of the
  difference, [−.015, .000], just touches 0). It pays for that with far worse answers everywhere else.
- **The remaining error comes from** missed edges, which still cap recall at about 70%, and from hidden causes shared
  below the model's roots.

## Limitations
- **Lab worlds,** binary variables.
- **Joint queries cover pairs of set variables only.**
- **The causal layer is in-memory,** not in the snapshot.

## Regression
- `test_alpha8_*`: 654 passed, 3 skipped. Run alone, the load-sensitive DEV10 test passed.
- Historical `tests/`: 470 passed, 1 skipped.

The change is additive.

## Next
- **0.5.6 Causal Generalization:** carrying causal knowledge to new but related systems, the structural-transfer
  question of M4 on causal models.
- **0.4.9 stays open** (deferred until after 0.5).

# 0.5.5 Causal World Models pre-registration: one model for every intervention query (gate G55)

Written and committed to git before any held-out world below was generated or run. Stage 5, after 0.5.0-0.5.4 (G50-G54
passed). The project owner: "yes update main and go ahead with 0.5.5" (2026-11-29). If G55 passes, milestone 0.5.5 is
marked reached (`promoted_in_progress`); `asm.__version__` is unchanged. Anything not listed here is exploratory.

## Question
Can ASM join what it has learned (the discovered graph, 0.5.1/0.5.3, and the fused mechanisms, 0.5.4) into one causal
world model that answers every intervention query? That includes queries on pairs it never intervened on singly, and
joint interventions on several variables, which 0.5.0's layer cannot answer.

## The mechanism (`asm/causal_layer.py` `simulate_do`; engine `simulate_intervention`)
- **The query:** P(y = 1 | do(setting)) for any variables and any joint setting.
- **The computation** goes over y's ancestors in the discovered graph, stopping at the set variables, in topological
  order:
  - ancestors with no learned parents are drawn jointly from the passive records, so their shared hidden causes are
    kept;
  - every other ancestor is enumerated through its learned mechanism.
- **The approximation:** hidden causes shared below those roots are averaged out.
- **Tests:** `tests/test_alpha8_causal_layer.py` (14). One is a chain with a hidden confounder: the model gets
  P(y | do x) right within .05, gives a joint intervention, and does not reproduce correlation's exaggerated effect.

## The battery (`benchmarks/causal_world_model.py`; analysis and gate `benchmarks/causal_world_model_analyze.py --gate`)
- **Worlds:** 0.5.4's two families, additive and interaction.
- **The data:** every arm gets 1000 passive records and 400 further samples.
- **Arms:**

  | arm | data | how it answers |
  |---|---|---|
  | `world_model` | 0.5.3's controlled designs | 0.5.4's fused mechanisms, `simulate_do` |
  | `layer_0_5_0` | 0.5.0's single interventions | the no-effect default unless established; a joint query uses the first set variable with an established effect |
  | `passive_model` | 1400 passive records | a world model learned without interventions: PC's graph (undirected edges oriented by name), passive P(v \| parents) tables, the same simulation |
  | `correlation` | 1400 passive records | P(y \| the set values observed) |
- **Queries per world:**
  - every ordered pair and both values (single);
  - 20 random joint settings of two variables, with a third as y (joint).
- **The truth is exact,** by enumeration with the set variables' mechanisms replaced.
- **Scores:** mean absolute error on single queries, on single queries with a true effect of at least .1, and on joint
  queries. Paired per-world differences, with a 95% bootstrap interval (10,000 resamples, seed 0).

## Development (additive worlds 0-199, seen; `benchmarks/results/causal_world_model/development/`)
| arm | single | true-effect pairs | joint |
|---|---|---|---|
| world_model | .0260 | .0696 | .0334 |
| layer_0_5_0 | .0339 | .1359 | .0531 |
| passive_model | .0592 | .1261 | .0931 |
| correlation | .1064 | .0627 | .1494 |

Error minus the world model's:
- single: layer_0_5_0 +.0079 [.006, .010]; passive_model +.033 [.029, .037]; correlation +.080 [.075, .086];
- joint: layer_0_5_0 +.020 [.016, .023]; passive_model +.060 [.053, .067]; correlation +.116 [.109, .123];
- true-effect pairs: layer_0_5_0 +.066 [.058, .075], 0.5.0's limitation largely closed; correlation −.007 [−.013, −.000],
  correlation is slightly better there.

The interaction family is not run in development; it is the generalization test.

## Held-out worlds (generated only after this commit)
- additive: seeds 60000-60199 (200 worlds);
- interaction: seeds 61000-61199 (200 worlds).

Analysed with `causal_world_model_analyze.py --gate` (`gate_g55`, committed with this file). Nothing is dropped or re-run.

## Gate G55 (all must hold, in each family; error(arm) − error(world_model), 95% interval above 0)
- **Single queries:** better than layer_0_5_0, passive_model and correlation.
- **Joint queries:** better than layer_0_5_0, passive_model and correlation.
- **True-effect pairs:** better than layer_0_5_0.

That is 7 criteria per family, 14 in all.

## Reported, not gated
True-effect pairs against correlation (slightly better in development), and every arm's numbers.

## Limitations, stated in advance
- **Lab worlds,** binary variables.
- **Hidden causes shared below the model's roots are averaged out.**
- **Joint queries:** only pairs of set variables.
- **The comparison arms use their own milestone's methods,** not every possible improvement.

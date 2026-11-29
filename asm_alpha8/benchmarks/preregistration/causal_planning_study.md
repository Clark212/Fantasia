# 0.5.7 Causal Planning pre-registration: choosing interventions that achieve a goal (gate G57)

Written and committed to git before any held-out world below was generated or run, and before any planner ran on an
interaction world. Stage 5, after 0.5.0-0.5.6 (G50-G56 passed).

The project owner (2026-11-29) asked to run 0.5.7 to 0.6.0 in one go:
- each milestone is pre-registered and gated;
- a failed gate stops the run for the owner's decision;
- the third 0.4.9 attempt comes after 0.5.9 and before 0.6.0;
- `main` is fast-forwarded after every milestone.

If G57 passes, milestone 0.5.7 is marked reached (`promoted_in_progress`); `asm.__version__` is unchanged. Anything not
listed here is exploratory.

## Question
Given a goal (make a target variable y take a desired value), does ASM choose good interventions by planning with its
causal world model (0.5.5)?

## The mechanism (`asm/causal_layer.py` `plan`; engine `plan_causal_intervention`)
- **How it chooses:** every setting of one other variable (single plans), or of at most two (joint plans), is scored
  by `simulate_do`, and the one with the highest predicted P(y = desired) is chosen.
- **Ties:** fewer variables, then name order.
- **Tests:** `tests/test_alpha8_causal_layer.py` (16). In a chain with a hidden confounder, the planner picks the
  causal lever m (predicted .8, truth .8), where correlation rates x about as high.

## The battery (`benchmarks/causal_planning.py`; analysis and gate `benchmarks/causal_planning_analyze.py --gate`)
- **Worlds:** 0.5.4's families, additive and interaction.
- **The data:** every planner gets 1000 passive records and 400 further samples.
- **Goals:** 3 per world, each a random target and a random desired value.
- **The score:** regret = the true score of the best action minus that of the chosen one (exact enumeration).
- **Planners:**

  | planner | data | how it estimates an action |
  |---|---|---|
  | `causal` | 0.5.3's designs | 0.5.4's fused mechanisms, 0.5.5's `simulate_do` |
  | `layer_0_5_0` | 0.5.0's single interventions | 0.5.5's estimate |
  | `passive_model` | 1400 passive records | PC's graph with passive tables, simulated |
  | `correlation` | 1400 passive records | P(y \| the action's values observed) |
  | `random` | — | a random action |
- **Comparison:** paired per-world differences (arm − causal), 95% bootstrap (10,000 resamples, seed 0).

## Development (additive worlds 0-199, seen; `benchmarks/results/causal_planning/development/`)
| planner | regret, single | regret, joint |
|---|---|---|
| causal | .0186 (best chosen in 532/600) | .0284 (510/600) |
| layer_0_5_0 | .0244 | .0499 |
| passive_model | .0655 | .0731 |
| correlation | .0272 | .0255 |
| random | .1305 | .1665 |

Regret minus causal's:
- **single:** layer +.006 [−.0004, .012]; passive +.047 [.037, .058]; correlation +.009 [.001, .016]; random +.112.
- **joint:** layer +.022 [.014, .029]; passive +.045 [.033, .057]; correlation −.003 [−.011, .005]; random +.138.

Further development findings:
- **Correlation is a strong planner in these worlds,** even for confounded targets (single +.009 [−.001, .018], joint
  −.004 [−.014, .007]; the subset is defined by structure, not by any planner's outcome). The most associated variable
  is usually also a good lever. The causal planner's remaining regret comes mostly from edges it missed.
- **Tried and rejected:** shortlist-and-verify (300 design samples, and about 100 to test the top 3 plans per goal) was
  worse (.025-.031 single, .042 joint). It costs design data, and 5 samples per plan are too noisy.

## Held-out worlds (generated only after this commit)
- additive: seeds 80000-80199 (200 worlds);
- interaction: seeds 81000-81199 (200 worlds).

Analysed with `causal_planning_analyze.py --gate` (`gate_g57`, committed with this file). Nothing is dropped or re-run.

## Gate G57 (all must hold, in each family; differences are arm − causal, 95% intervals)
- **Single and joint plans:** better than passive_model and random (intervals above 0).
- **Joint plans:** better than layer_0_5_0 (interval above 0).
- **Single plans:** not worse than layer_0_5_0 by more than .01 (interval's lower end > −.01).
- **Single and joint plans:** not worse than correlation by more than .02 (lower end > −.02).
- **Near-optimal:** mean regret ≤ .03 (single) and ≤ .045 (joint).

That is 10 criteria per family, 20 in all. Against correlation and on single plans against 0.5.0's layer, the claim is
non-inferiority, not superiority: development does not support more.

## Limitations, stated in advance
- **Lab worlds,** binary variables, one-shot plans of at most two interventions.
- **No costs or sequential plans.**
- **The comparison planners use their own milestone's methods.**

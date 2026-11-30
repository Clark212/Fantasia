# 0.5.7 Causal Planning, second attempt (gate G57b): interaction tests, the same criteria on fresh worlds

Written and committed to git before any held-out world below was generated or run.
- **The owner's decision on G57's failure** (2026-11-30): option 1, "fix and re-run 0.5.7, then continue the run
  (0.5.8 → 0.5.9 → 0.4.9 → 0.6.0) if it passes".
- **If G57b passes,** milestone 0.5.7 is marked reached (`promoted_in_progress`), `asm.__version__` is unchanged, and
  the run continues.
- **If it fails,** the run stops again for the owner.

Anything not listed here is exploratory.

## What failed in G57 (`ALPHA8`-era report `STAGE5_CAUSAL_PLANNING_0_5_7.md`)
- **The failures:** 18 of 20 criteria held. Both failures were joint plans in interaction worlds: regret .058 > .045,
  and correlation better by .031.
- **The cause** (exploratory diagnosis): the direct-cause tests average a candidate's effect across conditions. In an
  interaction that effect changes sign across another parent's values, so it cancels, and interacting parents were
  found 43% of the time against 71% for the others.

## The fix (`asm/causal_layer.py`; `CausalLayer(interactions=True)`, `ASMConfig.causal_interactions`, default off)
- **The test:** a candidate x not yet shown direct is also tested within the two strata of every other randomized
  variable z.
  - The statistic is the sum of the two squared standardized differences, chi-square with 2 degrees of freedom, so
    the p-value is exp(−stat/2).
  - Bonferroni over the z and the pairs.
  - It is valid because every variable involved is randomized independently.
- **Also:** `causal_graph` is now cached per data size. Re-running 0.5.5's, 0.5.6's and 0.5.7's development worlds 0-9
  reproduced their committed records exactly.
- **Tests:** `tests/test_alpha8_causal_layer.py` (17). For y = a XOR b, the plain tests miss a and b; the interaction
  test finds both, and an unrelated c stays out.
- **The battery:** `benchmarks/causal_planning.py --interaction-tests` gives the causal planner's layer
  `interactions=True`. Everything else is unchanged from G57, including the other planners and the analysis and gate
  (`causal_planning_analyze.py --gate`, `gate_g57`).

## Development (seen; `benchmarks/results/causal_planning/development_v2/`)
- **Edge discovery** (worlds 100-199, 0.5.3's designs, exploratory):

  | family | without the test | with the test |
  |---|---|---|
  | interaction: interacting edges found | 113/220 | 197/220 |
  | interaction: recall | .628 | .830 |
  | interaction: precision | .975 | .966 |
  | additive: precision | .978 | .960 |
  | additive: recall | .701 | .710 |
- **Planning with the test** (worlds 0-199 per family):

  | | single | joint |
  |---|---|---|
  | additive: causal regret | .0172 | .0266 |
  | additive: correlation − causal | +.010 [.003, .018] | −.001 [−.009, .007] |
  | interaction: causal regret | .0143 | .0167 |
  | interaction: correlation − causal | +.012 [.005, .018] | +.011 [.002, .019] |

  In interaction worlds, without the test, the causal regret was .0224 single and .0442 joint. The test lowers it by
  .008 [.005, .012] and .028 [.020, .036].

## Held-out worlds (generated only after this commit)
- additive: seeds 82000-82199 (200 worlds);
- interaction: seeds 83000-83199 (200 worlds).

Run with `--interaction-tests`. Nothing is dropped or re-run.

## Gate G57b
G57's 20 criteria, unchanged (`gate_g57`), on these worlds:
- in each family, single and joint plans better than passive_model and random;
- joint plans better than layer_0_5_0;
- single plans not worse than layer_0_5_0 by more than .01;
- not worse than correlation by more than .02 on single and joint plans;
- mean regret ≤ .03 single and ≤ .045 joint.

## Limitations, stated in advance
- **The fix was developed after seeing G57's failure,** and G57's held-out worlds are not reused.
- **It only finds interactions with a single other variable.**
- **Discovery precision drops slightly** (by about .01-.02).
- **Lab worlds,** binary variables.

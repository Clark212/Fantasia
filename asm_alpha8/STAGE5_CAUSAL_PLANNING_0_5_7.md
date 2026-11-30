# 0.5.7 Causal Planning: choosing interventions that achieve a goal (G57 not passed 2026-11-29; G57b passed 2026-11-30)

**G57 did not pass: 18 of 20 criteria hold. Milestone 0.5.7 is not promoted.** Both failures are joint plans in the
interaction family. By the owner's instruction for the 0.5.7-0.6.0 run ("stop and report"), the run stops here for the
owner's decision.

## Objective
Given a goal (make a target variable take a desired value), ASM should choose good interventions by planning with its
causal world model (0.5.5).

## Implementation (`asm/causal_layer.py` `plan`; engine `plan_causal_intervention`)
- **How it chooses:** every setting of one other variable (single plans), or of at most two (joint plans), is scored
  by `simulate_do`, and the highest predicted P(y = desired) is chosen.
- **Tests:** `tests/test_alpha8_causal_layer.py` (16). In a chain with a hidden confounder, the planner picks the
  causal lever.
- **Battery:** `benchmarks/causal_planning.py`; analysis and gate: `benchmarks/causal_planning_analyze.py --gate`.
- **Pre-registration:** `benchmarks/preregistration/causal_planning_study.md`, commit 00d8fcd.
- **Development** (additive worlds 0-199):
  - Correlation was a strong rival, so G57 asked only non-inferiority against it (margin .02).
  - Shortlist-and-verify planning was tried and rejected: worse.

## Results: held-out worlds (`benchmarks/results/causal_planning/heldout/`)
3 goals per world, so 600 goals per family. Regret is the true best action's score minus the chosen action's.

| planner | additive, single | additive, joint | interaction, single | interaction, joint |
|---|---|---|---|---|
| **causal (ASM)** | **.0235** (best in 520/600) | .0382 (482/600) | .0255 (518/600) | **.0576** (481/600) |
| 0.5.0 layer | .0271 | .0581 | .0352 | .0776 |
| passive model (PC) | .0733 | .0808 | .0644 | .0861 |
| correlation | .0405 | .0304 | .0306 | **.0269** (526/600) |
| random | .1440 | .1649 | .1296 | .1703 |

### Gate G57 (`heldout/gate.txt`): 18 of 20 criteria hold
| criterion | additive | interaction |
|---|---|---|
| single: beats passive model | ✓ +.050 [.038, .062] | ✓ +.039 [.029, .049] |
| single: beats random | ✓ | ✓ |
| joint: beats passive model | ✓ +.043 [.030, .056] | ✓ +.029 [.015, .043] |
| joint: beats random | ✓ | ✓ |
| joint: beats 0.5.0 layer | ✓ +.020 [.011, .029] | ✓ +.020 [.010, .030] |
| single: not worse than 0.5.0 layer by .01 | ✓ +.004 [−.004, .012] | ✓ +.010 [.002, .018] |
| single: not worse than correlation by .02 | ✓ +.017 [.009, .025] (better) | ✓ +.005 [−.002, .012] |
| joint: not worse than correlation by .02 | ✓ −.008 [−.018, .002] | **✗ −.031 [−.043, −.018]** |
| single: regret ≤ .03 | ✓ .0235 | ✓ .0255 |
| joint: regret ≤ .045 | ✓ .0382 | **✗ .0576** |

## What it shows
- **Causal planning works for single interventions in both families.** It beats every other planner or ties within
  the margins. It even beats correlation in additive worlds (+.017).
- **Joint plans in interaction worlds are the failure.** There correlation, which reads both set values' joint
  association directly from data, is clearly better.

## Why (exploratory diagnosis, after the run, on interaction development worlds 0-99)
- **ASM misses interacting causes.** Its direct-cause tests found 43% (95/220) of the edges from parents involved in
  an interaction, against 71% (158/223) of the others.
- **The cause is the test statistic.** Both the plain and the stratified (0.5.3) tests average a candidate's effect
  across conditions. In an interaction the effect changes sign across another parent's values, so the average cancels.
- **A missing edge breaks joint plans.** The world model never links the pair, so the joint plan on two interacting
  parents is mispredicted.

## Candidate fix (needs its own pre-registered attempt)
Add an interaction-sensitive test. Within strata of the causes already found, ask whether x shifts y in any stratum,
using a sum of squared standardized differences that does not cancel, rather than only whether the pooled average
differs. Then re-run G57, on fresh held-out worlds, with the same criteria.

## Limitations
Lab worlds, binary variables, one-shot plans of at most two interventions, no costs.

## Regression
- `test_alpha8_*`: 656 passed, 3 skipped.
- Historical `tests/`: 470 passed, 1 skipped.

## Status of the 0.5.7-0.6.0 run
Stopped at 0.5.7, as the owner instructed. Not started: 0.5.8, 0.5.9, the third 0.4.9 attempt, and 0.6.0.

---

# Second attempt (2026-11-30): gate G57b PASSED; milestone 0.5.7 reached

The owner chose option 1: fix and re-run, then continue the run. G57b is G57's 20 criteria, unchanged, on fresh
worlds. It is recorded as `promoted_in_progress`; `asm.__version__` is unchanged.

## The fix (`CausalLayer(interactions=True)`, `ASMConfig.causal_interactions`, default off)
- **The test:** a candidate x not yet shown direct is also tested within the two strata of every other randomized
  variable z. The statistic is non-cancelling: the sum of the squared standardized within-stratum differences,
  chi-square with 2 degrees of freedom. Bonferroni covers the z and the pairs.
- **Also:** `causal_graph` is cached. Three committed batteries reproduce exactly with the cache.
- **Tests:** 17. In the new one, y = a XOR b is found by the interaction test and missed by the plain one.
- **Pre-registration:** `benchmarks/preregistration/causal_planning_v2_study.md`, commit b484309.
- **Development** (exploratory, worlds 100-199):
  - interacting edges found: 113/220 → 197/220;
  - recall in interaction worlds: .628 → .830;
  - precision: −.01 to −.02.

## Held-out results (`benchmarks/results/causal_planning/heldout_v2/`; additive 82000-82199, interaction 83000-83199)
| planner | additive, single | additive, joint | interaction, single | interaction, joint |
|---|---|---|---|---|
| **causal (ASM)** | **.0155** (best in 542/600) | **.0234** (518/600) | **.0138** (538/600) | **.0208** (530/600) |
| 0.5.0 layer | .0293 | .0565 | .0270 | .0660 |
| passive model (PC) | .0665 | .0734 | .0676 | .0775 |
| correlation | .0305 | .0256 | .0327 | .0264 |
| random | .1269 | .1692 | .1270 | .1652 |

**Gate G57b (`heldout_v2/gate.txt`): all 20 criteria hold.** Regret of the arm minus causal's:

| arm | additive, single | additive, joint | interaction, single | interaction, joint |
|---|---|---|---|---|
| passive model | +.051 [.041, .062] | +.050 [.039, .062] | +.054 [.043, .065] | +.057 [.043, .071] |
| 0.5.0 layer | +.014 [.007, .021] | +.033 [.025, .042] | +.013 [.007, .020] | +.045 [.035, .056] |
| correlation | +.015 [.008, .022] | +.002 [−.005, .010] | +.019 [.012, .026] | +.006 [−.003, .014] |

All regret limits hold.

## What it shows
- **The planner now finds the truly best intervention in 86-90% of goals.**
- **It is better than correlation on single plans** in both families, and level with it on joint plans.
- **The failure G57 found was a real gap in discovery,** not in planning. Closing it fixed joint plans in interaction
  worlds: regret .058 → .021.

## Limitations
- Interactions with more than one other variable are not targeted.
- Discovery precision drops slightly with the test.
- Lab worlds, binary variables.

## Regression
- `test_alpha8_*`: 657 passed, 3 skipped.
- Historical `tests/`: 470 passed, 1 skipped.

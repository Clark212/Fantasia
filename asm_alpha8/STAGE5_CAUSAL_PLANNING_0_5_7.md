# 0.5.7 Causal Planning: choosing interventions that achieve a goal (gate G57 NOT passed, 2026-11-29)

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

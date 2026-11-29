# 0.5.1 Causal Relationship Discovery: direct causal edges from randomized designs (gate G51 passed, 2026-11-29)

**G51 passed on 200 held-out worlds; milestone 0.5.1 is reached.** It is recorded as `promoted_in_progress`, since 0.4.9
is still open. `asm.__version__` is unchanged.

## Objective
0.5.0 taught ASM to tell seeing from doing, and to find total effects ("does setting X change Y?"). 0.5.1 asks for the
causal relationships themselves: which observed variables are direct causes of which, and in which direction. It asks
this in worlds where hidden common causes mislead passive-data methods.

## Implementation (`asm/causal_layer.py`; engine `observe_design`, `next_causal_design`, `causal_graph`)
- **The design:** ASM sets every observed variable except the targets to independent random values, then observes the
  targets.
- **Why it works:** a randomized x that still shifts a target y is a direct cause of y among the observed variables.
  The randomization cuts every path into x, hidden confounders included, and every path through another randomized
  variable.
- **The test:** 0.5.0's Agresti-Caffo interval at family-wise α = .05, Bonferroni over the pairs.
- **`next_design`:** the least-covered variable is the first target. Further variables join as targets when passive
  data show them confidently unassociated with every target, so that one design tests several.
- **Tests:** `tests/test_alpha8_causal_layer.py`, 7 tests. One is a chain with a hidden confounder: x→m and m→y are
  found, while x→y, indirect and confounded, is not.
- **Development** (`benchmarks/results/causal_discovery/development*/`):
  - Choosing targets by the most unresolved candidate causes was slightly worse (F1 .763 vs .776), so it was reverted.
  - The reverted code reproduces the first development run exactly.
- **Pre-registration:** `benchmarks/preregistration/causal_discovery_study.md`, commit 1ae9faf.

## Results: held-out worlds 20000-20199 (`benchmarks/results/causal_discovery/heldout/`)
- **The worlds:** 0.5.0's family, with 5-7 observed binary variables and 1-2 hidden common causes. There are 858 true
  direct edges in all.
- **The data:** every arm gets 1000 passive records and 400 more samples.

| arm | directed precision | directed recall | directed F1 | skeleton F1 |
|---|---|---|---|---|
| **asm** (designs) | **.979** | **.648** | **.773** | **.773** |
| asm_single_target | .979 | .639 | .768 | .769 |
| layer_0_5_0 (single interventions, total effects) | .897 | .610 | .729 | .735 |
| pc (1400 passive records) | .443 | .427 | .404 | .727 |
| correlation (1400 passive records) | — (no directions) | 0 | .025 | .602 |

Paired per-world F1 differences, asm − arm (95% bootstrap over 200 worlds):

| arm | directed F1 | ASM better / worse | skeleton F1 |
|---|---|---|---|
| pc | +.369 [.316, .422] | 158 / 27 | +.046 [.005, .088] |
| correlation | +.748 | 189 / 0 | +.172 [.130, .214] |
| layer_0_5_0 | +.044 [.005, .080] | 90 / 60 | |
| asm_single_target | +.005 [−.009, .015] | | |

### Gate G51 (`heldout/gate.txt`): all five criteria hold
| criterion | result |
|---|---|
| A1: directed F1, asm − pc, interval above 0 | [.316, .422] |
| A2: skeleton F1, asm − pc, interval above 0 | [.005, .088] |
| A3: skeleton F1, asm − correlation, interval above 0 | [.130, .214] |
| B: directed precision ≥ .95 | .979 |
| C: directed recall ≥ .50 | .648 |

## What it shows, and what it does not
- **ASM finds direct causal relationships with their direction, and almost never a false one** (2% of its edges).
- **Passive-data methods do much worse here.** PC finds most adjacencies, with skeleton recall .88, but only 44% of
  the edges it orients are right; hidden confounders mislead it. Correlation finds associations and no directions.
- **A2 passed narrowly.** On adjacencies alone ASM is only slightly better than PC (+.046, interval starting at .005):
  PC's recall is higher, ASM's precision much higher.
- **Against 0.5.0's interventions, ASM is better** (not gated), mainly because 0.5.0's claims include indirect paths
  (precision .897).
- **The passive-data guidance for multi-target designs adds nothing measurable here** (not gated). In these dense
  worlds pairs are rarely confidently unassociated.
- **Recall (.65) is limited by power:** about 60 design records per target at this budget.

## Limitations
- **Lab worlds:** binary variables, 5-7 of them, a known variable set, and every variable randomizable.
- **Direct means direct among the observed variables;** hidden mediators are invisible.
- **The thresholds come from development,** and the generator was written with the mechanism.
- **The causal layer is still in-memory,** not in the engine's snapshot.

## Regression
- `test_alpha8_*`: 647 passed, 3 skipped.
- Historical `tests/`: 470 passed, 1 skipped.

The change is additive.

## Next
- **0.5.2 Counterfactual Reasoning:** with the discovered graph and the learned mechanisms, answer "what would Y have
  been had X been different, for this unit?".
- **0.4.9 stays open** (deferred by the owner until after 0.5).

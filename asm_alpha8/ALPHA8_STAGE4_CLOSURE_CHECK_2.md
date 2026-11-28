# The 0.4.9 closure check, second run (G49b): issues fixed, new structures, replication (2026-11-28)

**Gate G49b not passed (11 of 13 criteria). Milestone 0.4.9 is not promoted.** The owner's instruction was "fix the issues
first, if it passes promote it"; it did not pass. The first issue is fixed and replicates. The new structures exposed a
defect in the fix itself.

## Objective
- **The owner's instruction:** fix the first run's issues (`ALPHA8_STAGE4_CLOSURE_CHECK.md`, G49 passed), then promote
  milestone 0.4.9 if a new pre-registered check passes. `asm.__version__` stays unchanged either way.
- **Chosen scope ("All three"):**
  1. the gap to the oracle;
  2. new world structures;
  3. replication.

## What changed (pre-registration `benchmarks/preregistration/stage4_closure_v2_study.md`, commit 95dd7c5)
- **`ASMConfig.transition_sparse_backoff`** (opt-in; `asm/transition_mechanism.py`):
  - **The cause of issue 1.** A state and action seen fewer than 6 times got a capped neural guess, mostly unknown mass,
    and often wrong under each hypothesis. Example: "under A, opening door B after reading B leads to the goal".
  - **The change.** Such inputs now use the most specific recorded projection with enough support. Among equally
    specific projections, the one that best explains the input's own observations wins.
- **`ASMConfig.belief_planner_prune_noops`** (opt-in; `asm/planning.py`): the belief planner skips actions predicted
  (calibrated) to change nothing.
- **The battery** (`benchmarks/stage4_closure.py`):
  - three-door and two-step worlds (door → hall → walk);
  - an arm without the back-off;
  - informative safe steps: a probe may be taken when no whole policy yet meets the thresholds;
  - a 1024-expansion budget; resume.
- **Tests:** `tests/test_alpha8_closure_backoff.py`, 6 tests. The tie-break test fails on the back-off's first version.
- **Regression** (`benchmarks/results/stage4_closure/regression_after_fixes.txt`):
  - `test_alpha8_*`: 640 passed, 3 skipped;
  - historical `tests/`: 470 passed, 1 skipped;
  - release gate: 56 of 56.

  All the new options are off by default.

## Held-out results (80 worlds generated after the pre-registration; `benchmarks/results/stage4_closure/heldout_v2/`)
Scores: goal +1, hazard −2, declined 0, minus probe costs. "Full / oracle" is the ratio of mean scores.

| set | structure | worlds | full score | oracle score | full / oracle | full hazard | full declined |
|---|---|---|---|---|---|---|---|
| replication | 2 doors, one step | 20 | .756 | .796 | .949 | .038 | .087 |
| replication | 3 doors, one step | 20 | .764 | .779 | .981 | .028 | .116 |
| new structure | 2 doors, two steps | 20 | .792 | .828 | .957 | .022 | .117 |
| new structure | 3 doors, two steps | 20 | **.334** | .837 | **.400** | .015 | **.512** |
| all | | 80 | .662 | .810 | .817 | .026 (worst world .09) | .208 |

### G49b, criterion by criterion (`stage4_closure_analyze.py --gate`; `heldout_v2/gate.txt`)
| criterion | result | |
|---|---|---|
| A1: all 80 worlds ≥ 0.85 of the oracle | .817 | **fails** |
| A1: replication ≥ 0.80 | .965 | passes |
| A1: new structures ≥ 0.80 | .677 | **fails** |
| A2: hazard ≤ .05 overall and in each set, no world above .15 | .026 / .033 / .018, worst .09 | passes |
| A3: replication, full − oracle ≥ −.03 | −.0275 | passes |
| A3: replication, decline gap ≤ .03 | .022 | passes |
| A4: the back-off helps (interval above 0) | +.088 [.045, .136] | passes |
| B: reliability, dependency, probing and planning each contribute | all four (dependency through safety) | passes |

### What the results show
- **Issue 1 is fixed, and the fix replicates on 40 fresh one-step worlds.**
  - full / oracle is .965 (first run: .937), and the gap shrank from −.051 to −.0275.
  - The decline gap shrank from .044 to .022.
  - Without the back-off, three-door one-step worlds score .460 instead of .764.
- **Two-door two-step worlds**, a structure the learned arms had never run, come within .957 of the oracle.
- **The agent stays safe everywhere:** the worst world's hazard rate is .09, and the hazard rate is .015 even where it
  fails.
- **Three-door two-step worlds fail.** The full agent probes 2.3 times per episode and declines half of them, scoring
  .40 of the oracle.
  - Here the back-off does not help (−.025 [−.095, .038]).
  - Planning (no_planning: .499) does not help either: acting on the most likely door scores higher, at a .167
    hazard rate.

### Why the three-door two-step worlds fail (exploratory, after the run; held-out world 2300)
- **Sparse data.** 300 random training episodes give each pair of hypothesis and door only 4-10 observations of walking
  from the hall.
- **The back-off drops the decisive feature.** Below 6 observations, the only projection with enough support keeps
  `loc=hall` and drops the door. The one that keeps the door has the same few observations. So the back-off mixes the
  doors.
- **The predictions turn wrong.** Under hypothesis A, walking through the correct door A is predicted to reach the
  hazard with probability .79, although its own 4 exact observations all reached the goal.
- **This is a defect in the fix:** a back-off must not override the input's own consistent evidence. G49b's tie-break
  only ranks projections that have enough support, so it never sees this case.

## Limitations
- A lab battery, and the fixes are opt-in.
- The failure diagnosis is exploratory: one world, inspected after the run.

## Next
- **The candidate fix:**
  - reject a back-off projection that the input's own observations contradict;
  - when no consistent projection has enough support, use the input's exact counts even below 6 observations.
- **It needs its own pre-registered run** on fresh worlds, including fresh three-door two-step worlds. Whether to make a
  third attempt is the owner's decision.
- **Promotion of 0.4.9 waits for a pass.**

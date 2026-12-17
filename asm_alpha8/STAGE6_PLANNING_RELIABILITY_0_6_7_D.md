# 0.6.7 gate G67d: changed-world planning with direct plan evaluation (2026-12-14) — not passed (11 of 12)

**The owner's decision:** "A" (2026-12-14):
- an opt-in library method with tests;
- a pre-registered gate (G67's C4 and C5 rules, plus revert and stable checks);
- one run on lithium and lab 15200-15279.

**Pre-registration:** `benchmarks/preregistration/planning_direct_study.md`, committed at 34153b2 before any held-out
world was run.

**Records:** `benchmarks/results/planning_reliability/heldout_d/`.

## Summary
- **G67d is not passed: 11 of 12.** D1, planning in a changed world with the goal known, misses its pooled "better"
  rule: +.0048 [−.0022, .0118]. The other 11 checks pass.
- **The candidate is never worse than unbounded memory beyond the margin.** It is better on lab in every setting,
  significantly only in stable worlds. lithium has almost no headroom: deltas within ±.001, all intervals inside
  [−.003, 0].
- **A defect in the battery was found during this run and fixed.** It also affects G67's records, but changes no
  verdict there. Details below.
- **0.6.7 stays open.** Work stops for the owner's decision.

## What was built (opt-in; nothing becomes a default)
- **`CausalLayer.direct_plan(y, desired)`:** the single setting with the highest add-half-smoothed
  P(y = desired | do(x = a)), read from the goal's own active design records. Every other variable is randomized
  there, so no graph is needed.
- **`CausalLayer.plan_report(..., fallback="direct")`:** an unidentified plan is replaced by `direct_plan`, and the
  report says so (`direct`). The default `fallback="none"` is unchanged, apart from a new `direct: False` key.
- **Tests:** two in `tests/test_alpha8_planning_067.py`. Full `test_alpha8_*`: 704 passed, 3 skipped.
- **The battery uses the library method.** The development records reproduce with it exactly (lab 15100-15105 changed
  streams, 15100-15103 top-up).
- **New scripts:**
  - `benchmarks/planning_gate_d.py` applies the gate;
  - `benchmarks/planning_rescore.py` re-scores old records (see the defect below).

## The defect, found during this run
**What went wrong:** the gate first printed 12 of 12. Checking the lithium regrets against the gate's deltas showed
that some candidate lists held 5 or 9 scores for 3 goals.

**The cause:** `planning_battery.run_stream` trained one layer per goal for goal-directed arms. With each layer, it
scored every goal that shares that goal's variable. So whenever two goals shared a variable:
- their scores were duplicated;
- unless those goals were adjacent in the goal list, the scores were also out of goal order.

The gates pair the control's list with the candidate's by position (`zip`), so they truncated the extra scores and,
in misordered worlds, compared one goal's control with another goal's candidate.

**How common it is:**

| records | worlds with duplicated scores | worlds misordered |
|---|---|---|
| G67 lab | 49 of 80 | 35 |
| G67 bankruptcy | 24 of 40 | 14 |
| G67 onlinerisk | 21 of 40 | 10 |
| G67d lab | 53 of 80 | 31 |
| G67d lithium | 21 of 40 | 11 |

It affects every goal-directed stream arm since G67 (`consolidated_goal`, `split_goal`, `adaptive_goal`, `*_mixed`).

**The fix:**
- **The battery:** one layer per distinct goal variable, and one score per goal, in goal order.
- **`planning_gate.deltas`** now refuses lists that are not one score per goal, so the defect cannot pass silently
  again.

**Re-scoring:**
- The scores themselves were right: each goal's own score is in the old list, from its variable's first pass.
- `planning_rescore.py` keeps exactly that score, in goal order, and writes new files (`rescored/`). The committed
  records are not changed.
- **The check:** the re-scored records equal a rerun with the fixed battery on 14 worlds (11 of them misordered: lab
  stream 15200-15204, lab stable 15211-15213, lithium stream 0-5).

**The effect on earlier results:**

| result | as recorded | re-scored |
|---|---|---|
| G67 | 28 of 32 | 28 of 32, the same four checks failing |
| G67 C4 pooled | +.0029 [−.0064, .0122] | +.0033 [−.0060, .0126] |
| G67 C5 pooled | −.0021 | −.0021 (unchanged: the top-up arm uses coverage designs) |
| G67d development rehearsal | 20 of 20 | 20 of 20 (D1 +.0115 [.0038, .0207]) |

The development numbers of G67b and G67c (`development_b/`, `development_c/`) were computed the same way and may shift
slightly. They were not re-scored, because nothing was decided on them beyond "no variant beats split".

**Which G67d result counts:** the re-scored one, because the pre-registered delta is per goal. The defective first
reading (12 of 12) is kept in `heldout_d/gate_defective.txt` and is not a result.

## The result (re-scored; `heldout_d/rescored/gate.json`)
Delta is unbounded memory's regret less the candidate's (positive = the candidate is better), per world, with a 95%
bootstrap interval.

| check | rule | pooled (120) | lab (80) | lithium (40) |
|---|---|---|---|---|
| D1 changed, goal known | pooled better; sets > −.02 | **+.0048 [−.0022, .0118] FAIL** | +.0072 [−.0034, .0177] | −.0001 [−.0002, .0] |
| D2 changed, goal revealed | no loss | +.0021 [−.0042, .0084] | +.0035 [−.0059, .0131] | −.0008 [−.0024, .0] |
| D3 changed then reverted | no loss | +.0038 [−.0036, .0111] | +.0058 [−.0052, .0164] | −.0001 [−.0002, .0] |
| D4 stable | no loss | +.0047 [−.0001, .0102] | +.0073 [.0001, .0153] | −.0005 [−.0014, .0] |

Mean regret per goal:

| condition | set | all (control) | consolidated_goal (G67) | split_goal (G67b) | split_goal_mixed (candidate) |
|---|---|---|---|---|---|
| changed | lab | .0296 | .0231 | .0240 | .0223 |
| changed | lithium | .0055 | .0005 | .0056 | .0056 |
| revert | lab | .0237 | — | .0208 | .0179 |
| stable | lab | .0202 | — | .0195 | .0128 |

**Goal revealed (top-up), lab:**
- all .0296;
- split_topup_goal .0297;
- the candidate .0260.

Reference comparisons, pooled (paired; not gated):

| comparison | changed | top-up | revert | stable |
|---|---|---|---|---|
| split alone − candidate | +.0011 [−.0031, .0051] | +.0022 [−.0031, .0073] | +.0018 [−.0000, .0042] | +.0043 [.0005, .0094] |
| G67 consolidated − candidate | −.0012 [−.0088, .0064] | | | |

The fallback could act on 56% of plans in streams and 65% in top-ups.

## Reading
- **The direct fallback helps a little where plans are unidentified.** On fresh lab worlds it beats split memory alone
  in every setting. It helps most in stable worlds (+.004, the interval clears 0), where the development data showed a
  small cost. The changed-world gain over unbounded memory is about half the development estimate (+.007 lab against
  +.010), and too small for the pooled "better" rule.
- **lithium contributes nothing either way.** Only 7.5% of its goals are plannable in changed streams (3% in stable
  ones). Its deltas are within ±.001, so it dilutes the pooled mean. This was named as a risk before the run.
- **On lithium, G67's consolidation is the best changed-world arm** (.0005 against .0055 for the others). That is the
  opposite of onlinerisk in G67, so this is not a general result.
- **The underlying limit is unchanged.** Unbounded memory's changed-world regret is small (.03 on lab, .006 on
  lithium). Every memory and plan variant tried since G67 moves it by about .005, while the test needs a lower bound
  above 0 on 120 noisy worlds.

## Unfavourable results, in full
- D1 fails.
- D2, D3 and D4 pass only through "no loss"; none is significantly better pooled.
- On lithium the candidate is slightly worse than the control in all four settings: −.0001 to −.0008, inside the
  margin.
- The defect means G67's recorded C4 numbers were slightly wrong; its verdict is not.

## Next (the owner's decision)
- **(a) Accept 0.6.7 as not reached in changed worlds**, and keep the method opt-in.
- **(b) A non-inferiority framing for changed worlds** (G67's option (c)): a pre-registered rule asking "no loss against
  unbounded memory at a fraction of the storage". On this run that would pass: every lower bound is above −.02, and
  memory is consolidated as in 0.6.6 (about a third of the storage).
- **(c) A different direction for 0.6.7** or the next milestone.

## The owner's decision (2026-12-17)
"a": 0.6.7 is accepted as not reached in changed worlds and stays open. The direct-plan fallback stays opt-in;
nothing becomes a default.

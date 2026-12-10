# The 0.6.6 planning loss in changed worlds: development diagnosis (2026-12-10; development data only)

**The owner's decision (2026-12-10):** fix the planning loss before 0.6.7. G66's held-out records showed that Track 1
changed-world regret is worse than unbounded memory on asia (−.031 [−.063, −.004]) and lab (−.026). That result was
not gated. All work here uses development sets that were already used: lab bases 12000-12019 and alarm 0-19. No
held-out data was touched.

## Running the scripts
Run them from `asm_alpha8/` (they put `benchmarks/` and `.` on the path), with `PYTHONHASHSEED=0 python3 -P -s`. The
network is a local copy of bnlearn's `alarm.bif`.

## Records
- `t1_projected_{lab,alarm}.jsonl`: `consolidation_battery.py --track=1 --t1-extra=projected`.
  - Every committed arm reproduces `development/t1_final_lab.jsonl` and `development/alarm_track1_final.jsonl` exactly.
  - `t1cmp.py` prints the comparison.
- `diag_plan.py`, `diag_plan_alarm.txt`: per goal, the plan chosen with unbounded memory and with consolidation, and
  the edges each found into the goal.
- `diag_w.py`: one world, session by session (design records, passive records, edges into a variable).
- `diag_alloc.py`, `alloc_*.jsonl`: stale design records still count for allocation (`design_n`), not for estimates.
- `diag_fallback.py`, `fb_*.jsonl`: plan from a view that includes stale epochs when the guarded graph has no
  established cause of the goal.

## What was found
- **The loss is not forgetting.** In alarm's changed worlds, the plans that differ almost always differ because
  consolidation has *no established edge into the goal*, while unbounded memory has one. Without a cause, every
  action predicts the same and the choice is arbitrary. The goal often did not change (world 3: MINVOL changed;
  VENTTUBE lost its edge from VENTMACH).
- **The edges are "untested", not rejected.** A cause is tested once two of its levels have `min_support` design
  records. VENTMACH has 4 levels. Unbounded memory reached 80 design records of VENTTUBE; consolidation had 60.
- **The reason is the experiment budget.** Experiments go to the least-covered variable. After a change, the stale
  variable's records stop counting, so it is chosen first and takes rounds from the others. Unbounded memory's old
  records keep counting as evidence for edges the change never touched.
- **Descendants are sometimes flagged too.** When an upstream mechanism changes, a descendant's passive distribution
  shifts if the recent graph misses one of its parents. Unchanged variables flagged stale in changed worlds:
  - alarm dev: 9 of 70;
  - held-out asia: 30 of 142;
  - held-out lab: 9 of 120.

## Variants tried (changed worlds, regret; positive = the variant is better)
| variant | alarm, vs consolidated | lab, vs consolidated | alarm, vs unbounded |
|---|---|---|---|
| `consolidate(project=True)`: stale epochs lend passive records without the stale variables | −.014 [−.043, .000] | .000 | −.073 [−.148, −.002] |
| stale design records count for allocation | +.015 [−.039, +.070] | −.008 [−.019, −.001] | −.043 [−.106, +.011] |
| plan from stale epochs when no cause is established | −.010 [−.040, +.012] | .000 | −.069 [−.132, −.013] |

- **tv:** `project` improves tv slightly (alarm +.004, lab +.004 against consolidated). The allocation variant improves
  alarm tv (+.012) and lab is level.
- **The verdict:** none fixes planning. `project=True` stays in the code as an opt-in (off). The other two were scratch
  experiments, and the code is unchanged for them.

## What it means
The planning loss is a trade-off between re-learning a change and testing the causes a later plan needs, under a
fixed experiment budget. Fixing it means choosing experiments for the decisions ahead, or planning under untested
causes. That is planning reliability, the subject of 0.6.7.

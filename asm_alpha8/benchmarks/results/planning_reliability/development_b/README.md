# G67b development: the changed-world second attempt (the owner's "b", 2026-12-10; development only)

**Data:** G67's held-out sets, now used (lab 15100-15179, onlinerisk 0-39); 0.6.6's (lab 13000-13039, asia 0-39,
alarm 0-19); and inverters (a bnRep development network, binary). The fresh held-out network lithium
(`../bnrep_selection_b.json`) was not run.

**Battery:** `planning_battery.py --stream` (0.6.6 Track 1's changed stream); `--stable` is the same stream without
the change. The comparisons are unbounded memory with today's designs (`all`) less each arm, in regret (positive =
the arm is better).

## Variants
1. **split v1** (`consolidate(split=True)`, opt-in, kept): design and passive records judged apart.
   - An epoch's design records serve y while y's design records agree.
   - Its passive records serve without the variables whose passive records disagree.
   - Records: `stream_*` (with `_split1` for onlinerisk and inverters).
2. **split v2** (not kept): v1, plus a passively stale variable with no stale ancestor counts as the change's source,
   so its design records go too.
   - The motivation (`diag_stale.py`, `diag_stale_lab151.txt`): the changed variable's design test fails in only 19
     of 122 epoch checks, its passive test in 80; 35 of 366 checks on unchanged variables are passively stale.
   - The result: identical to the old consolidation (`split2_*`), because the falsely flagged variables have no
     stale ancestor in the learned graph either.
3. **projected** (`consolidate(project=True)`, 0.6.6's option; `proj_*`): the same as the old consolidation.
4. **split with a lenient design test** (`design_alpha` .01 / .05, opt-in; `sa_*`): no better (lab151 −.004, −.006).

## Pooled over six sets (260 worlds), all − arm
| arm | goal known | goal revealed (top-up) | worst set (lower bound) |
|---|---|---|---|
| G67's candidate (consolidated) | +.015 [.007, .024] | +.006 [−.002, .014] | onlinerisk −.023 / −.031 |
| split v1 | +.012 [.004, .020] | +.007 [.002, .012] | lab151 −.020 / −.007 |
| split, design_alpha .01 | +.012 [.004, .020] | +.006 [.001, .011] | lab151 −.021 / onlinerisk −.014 |
| projected | +.015 [.007, .024] | +.006 [−.002, .015] | as consolidated |

Per set, goal known, consolidated → split v1:
- onlinerisk −.005 → +.005; asia +.001 → +.005; lab130 +.023 → +.025;
- inverters +.030 → +.028; lab151 +.008 → −.003; alarm +.065 → +.042.

Stable worlds (`stable_*`): split is identical to consolidation (lab151 +.017, onlinerisk +.000, inverters +.007 with
goal-directed designs).

## Rehearsal of the G67b gate (`rehearsal/`, `benchmarks/planning_gate_b.py`)
- lab151 + inverters: 7 of 9;
- lab151 + onlinerisk: 6 of 9.

C4 "pooled better" fails both times (lab151's goal-known delta is −.003).

## Conclusion
- In changed worlds, no variant beats unbounded memory reliably: the advantage is about ±.01 and depends on the set.
- split v1 makes the worst case safer, and the goal-revealed setting is the only one whose pooled interval clears 0.
  It does not make the goal-known case better.
- The held-out run (lab 15200+, lithium) was not started; the decision goes back to the owner.

## Re-scored after the G67d battery fix (2026-12-18)
The goal-directed arms here carry the pairing defect found in G67d (`asm_alpha8/STAGE6_PLANNING_RELIABILITY_0_6_7_D.md`).
`benchmarks/planning_rescore_compare.py` writes the re-scored records to `rescored/` and every delta, first and
re-scored, to `rescored_comparison.txt`. The records above are unchanged.
- Pooled over the six sets, goal known: split +.012 [.004, .020] → +.013 [.005, .021]; consolidated +.015 → +.015.
  Goal revealed (coverage designs) is unaffected.
- lab151 goal known: split −.003 → −.001 [−.017, .014]; consolidated +.008 → +.009. alarm split +.042 → +.048; asia
  split +.005 → +.004, consolidated +.001 → −.001.
- The rehearsal (`rescored/rehearsal/gate_*.json`): lab151 + inverters 7 → **8 of 9**, lab151 + onlinerisk 6 → **7 of
  9**. C4 "pooled better" still fails in both (+.009 [−.005, .023]; +.001 [−.010, .012]); lab151's per-set C4 now
  passes.
- **The conclusion is unchanged:** no variant beats unbounded memory reliably in changed worlds.

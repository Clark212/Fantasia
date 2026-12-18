# G67c Adaptive Memory Preservation: development (2026-12-10; used sets only)

## The owner's idea
ASM learns which memories stay immediately accessible and which go to a recoverable archive.

## The method (opt-in)
`CausalLayer.consolidate(adaptive=True, help_margin=m)`:
- **Judged apart:** each epoch, per variable, for design and passive records separately.
- **Stays active:** while it helps predict the recent records. "Helps" means 5-fold cross-validated log-likelihood
  under counts per parent cell, with or without the epoch.
- **Archived:** when the epoch lowers that log-likelihood by more than `m` nats.
- **Recovered:** every consolidation re-judges every epoch. A unit test covers this:
  `test_adaptive_consolidation_archives_unhelpful_epochs_and_recovers_them`.

## Sets
These were all used before:
- lab 15100-15139;
- onlinerisk 0-39;
- inverters 0-39;
- asia 0-39.

The battery is `planning_battery.py --stream`, run three ways:
- the changed stream (`stream_*`, `margin_*`);
- `--revert` (`revert_*`): the change is undone at 3/4 of the stream, and plans are scored against the first world;
- `--stable` (`stable_*`).

Commands: `run.sh`. Summary: `summary.py`.

## Result (all − arm regret, pooled over the 4 sets; lower bound of the 95% interval)
| arm | changed | revert | stable |
|---|---|---|---|
| split_goal (G67b) | +.009 [+.001] | +.010 [+.004] | — |
| split_topup_goal (G67b) | +.002 [−.001] | +.003 [+.001] | — |
| adaptive_goal (m = 0) | +.000 [−.011] | +.006 [.000] | +.003 [−.002] |
| adaptive_topup_goal (m = 0) | −.009 [−.025] | −.007 [−.023] | +.000 [−.006] |
| adaptive2_goal / adaptive5_goal | +.005 / +.006 [−.001] | not run | not run |
| adaptive2_topup / adaptive5_topup | +.002 / +.003 [−.001] | not run | not run |

## Diagnosis (`diag_archive.py`, lab 15100-15114)
With m = 0, the noisy predictive rule archives too much:
- epochs after the change: only about 80% of design records and 75% of passive records stay active (split: 100%);
- other variables' passive records from before the change: 61% stay active (split: 89%).

The rule does drop more of the changed variable's stale design records (62% kept, against 83%). Tolerance (m = 2, 5)
moves it toward split but not past it.

## Conclusion
- **No G67c variant beats G67b's split memory, or unbounded memory, on development data.** Even the revert condition,
  built for recovery, shows no gain.
- **Not pre-registered; no held-out run.** lithium and lab 15200+ stay fresh. The decision goes back to the owner.

## Re-scored after the G67d battery fix (2026-12-18)
The goal-directed arms here carry the pairing defect found in G67d (`asm_alpha8/STAGE6_PLANNING_RELIABILITY_0_6_7_D.md`).
`benchmarks/planning_rescore_compare.py` writes the re-scored records to `rescored/` and every delta to
`rescored_comparison.txt` (pooled lines for changed, revert, stable and margin at the end). Every pooled delta moves
by at most .0005:
- changed: split +.0092 → +.0090; adaptive +.0004 → +.0008;
- revert: split +.0102 → +.0097; adaptive +.0061 → +.0062;
- stable: adaptive +.0030 → +.0030;
- margins: adaptive 2 +.0052 → +.0052; adaptive 5 +.0055 → +.0052.

**The conclusion is unchanged:** no adaptive variant beats G67b's split.

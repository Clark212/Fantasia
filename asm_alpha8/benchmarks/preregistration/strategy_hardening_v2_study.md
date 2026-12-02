# 0.6.1, second attempt (G61b): a noise-corrected shift test, re-run on a fresh external network (munin)

Written and committed to git before any multi-level world of munin or any held-out lab seed was cut or run.
- **The owner (2026-12-02):** option (a), "a shift test that doesn't rely on the discovered graph, then re-run G61 on
  a fresh external network".
- **G61 (first attempt, commit 15317a1):** 16 of 22. Lab 11/11, child 5/11.

## What changed (`asm/strategy.py` `passive_features`, feature 6)
- **Likely roots:** a variable counts as a root only if no randomized variable shifts it, even at 5% unadjusted. It
  no longer depends on the discovered graph at its family-wise level, which missed parents on child.
- **Noise correction:** the shift is the squared distance between a likely root's passive and design-target
  distributions, less both sampling variances (CAP2's bias estimator). The raw distance used before is inflated by
  noise for variables with many values and few records: .11 on child with no shift, against .05 on alarm.
- **ASM's experience:** practice worlds as before (lab, alarm, water 0-39, rebuilt with the new feature), plus child
  worlds 0-149. child became development data with G61; adding it goes slightly beyond option (a).
- **Stored before this commit:** `results/strategy_hardening/development_v2/selector.json` (SHA-256 in
  `selector.sha256`).
- **Unchanged:** the strategies, conditions, battery and gate.

## Development (`development_v2/`; worlds 100-139, child 0-149)
| set | best fixed | select, G61 version | select, this version |
|---|---|---|---|
| lab | .1135 none | .1098 | .1114 |
| alarm | .1821 none | .1786 | .1732 |
| water | .0962 none | .0917 | .0894 |
| pigs | .0911 pool+corrob | .0885 | .0891 |
| hailfinder | .1186 none | .1103 | .1141 |
| child (leave one world out) | .1709 pool | .1833 | .1744 |

- **The known risk: on child, ASM's choice still trails pooling** (.1744 against .1709). Undetected tool pushes on a
  network whose variables are mostly associated look like a passive shift, so H1 against pool may fail on a similar
  network.

## Held-out (generated only after this commit)
- **External: munin** (bnlearn; `--max-states=6`), worlds 0-149. munin's binary part was used by EXT3 (claim prior);
  no multi-level or strategy work has used it.
- **Lab family:** seeds 4000-4149.
- **Run:** `PYTHONHASHSEED=0`, with `--selector=development_v2/selector.json`.

## Gate G61b
- **The criteria:** G61's 22 criteria (`strategy_hardening_study.md`), with munin in place of child.
- **Analysis:** `benchmarks/strategy_hardening_analyze.py <munin dir> <lab dir>`.
- **What a pass means:** 0.6.1 is reached, with external replication on munin.

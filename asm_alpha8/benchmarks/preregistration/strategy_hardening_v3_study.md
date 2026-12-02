# 0.6.1, third attempt (G61c): a calibrated shift test guards the choice; re-run on hepar2

Written and committed to git before any multi-level world of hepar2 or any lab seed 5000-5149 was cut or run.
- **The owner (2026-12-02):** option (a), "when ASM is unsure, lean toward ignoring passive data", with a pre-registered
  third run on a fresh network.
- **G61b (commit 25e3a1c):** 20 of 22. Every per-condition criterion passed on munin and lab, but ASM only tied "never
  use passive data" overall: rare wrong pooling under a shift is expensive.

## What changed
- **`asm/strategy.py` `shift_test`:** for each likely root, a chi-square test of whether its passive and design-target
  distributions are the same, Bonferroni over the roots.
  - In the battery's `select_test` arm, the choice is restricted to the strategies that use no passive data
    (none, none+corrob) when the test rejects at .01 (`SHIFT_ALPHA`). Otherwise the learned choice stands.
  - A test with error control replaces learned features as the decider for "passive data come from another
    environment", and wrong pooling is the expensive mistake.
- **`_likely_roots`, a defect found in development:** an untestable pair (fewer than `min_support` records per value)
  counted as "does not move v". Variables with strong parents that had too few records per value were called roots,
  and the shift test fired falsely (p < 1e-20 in clean munin worlds). Untestable now counts as possibly moved. This
  also changes `passive_features` feature 6.
- **ASM's experience, regenerated with the fix and stored before this commit:**
  - practice worlds lab, alarm, water 0-39, child 0-149, munin 0-149;
  - stored as `results/strategy_hardening/development_v3/selector.json` (SHA-256 in `selector.sha256`).
  - child and munin are development data since G61 and G61b.
- **The gated arm is `select_test`.** The analysis runs with `--arm=select_test`. The criteria are G61's 22, unchanged.

## Development (`development_v3/`; each set scored by a selector built without it)
| set | best fixed | select (learned) | **select_test** | clean: select_test − safe |
|---|---|---|---|---|
| lab | .1135 none | .1090 | **.1094** | −.003 |
| alarm | .1821 none | .1779 | **.1766** | +.004 |
| water | .0962 none | .0974 | **.0887** | −.003 |
| pigs | .0911 pool+corrob | .0894 | **.0890** | −.006 |
| hailfinder | .1186 none | .1067 | **.1054** | .000 |
| munin | .1869 none | .1819 | **.1777** | −.001 |
| child | .1709 pool | .1756 | **.1758** | +.001 |

- **Thresholds tried:** .01, 1e-4 and 1e-8 for the test. .01 was best or level on most sets.
- **The known risk: child.** On child pooling remains best overall. Shifts hurt pooling less there, so H1 against
  pool would fail on a child-like network.

## Held-out (generated only after this commit)
- **External: hepar2** (bnlearn; `--max-states=6`), worlds 0-149. hepar2's binary part was used by EXT5 (engine
  defaults); no multi-level or strategy work has used it.
- **Lab family:** seeds 5000-5149.
- **Run:** `PYTHONHASHSEED=0`, with `--selector=development_v3/selector.json`.
- **Analysis:** `benchmarks/strategy_hardening_analyze.py <hepar2 dir> <lab dir> --arm=select_test`.

## Gate G61c
- **G61's 22 criteria for `select_test`:** H1 against each fixed strategy, and H2-H5 per condition, for hepar2 and
  lab.
- **What a pass means:** 0.6.1 is reached, with external replication on hepar2.

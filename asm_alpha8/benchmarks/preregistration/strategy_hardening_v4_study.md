# 0.6.1, fourth attempt (G61d): fresh passive records tell a passive shift from a tool's push; held-out on covid1

Written and committed to git before any multi-level world of covid1 or any lab seed 17000-17149 was cut or run.

## The owner's choices (2026-12-18)
- "0.6.1 — Learning Strategy Selection + Generalization Hardening".
- The approved method: fresh passive records as the third reference; equal passive-data access across all arms.
- **The held-out network: covid1** ("covid1 (Recommended)"). It replaces mildew, which the owner first chose: mildew
  cannot host the battery at G61c's 6-state limit (its variables with at most 6 states all have parents with more),
  and barley has the same problem. covid1 is from bnRep (CRAN, the 0.6.7 source); no study has used it. The structure
  scan (`results/planning_reliability/bnrep_scan.json`, 0.6.7) gives 39 distinct worlds of 40 at 6 states. That scan
  only cut world structures; nothing was learned or scored on covid1.

## G61c, the third attempt (commit 6d3be43): 21 of 22
- The only miss: H3 on hepar2 (off-target tools, same environment), −.006 [−.026, .013] against the default.
- With only passive and design records, "the passive data moved" and "the tool pushed a variable" look the same.

## What changed (commit e5d1894, development in `results/strategy_hardening/development_v4/`)
- **`asm/strategy.py` `fresh_test`** (opt-in): per variable, a chi-square test of whether the last `fresh` passive
  records and the earlier passive records share one distribution; Bonferroni over the variables.
- **Battery `--fresh=N`:** after learning, N fresh passive records from the current (unshifted) environment go into the
  layer. Every fixed strategy and every arm uses that same layer, so all arms see the same passive data.
- **The gated arm: `select_fresh_pass`.**
  - If `fresh_test` rejects at .01, the learned choice is restricted to the strategies that use no passive data
    (none, none+corrob).
  - Otherwise it is restricted to the strategies that use passive data (safe, pool, safe+corrob, pool+corrob).
  - The learned choice is 0.6.1's `StrategySelector` (k 15).
- **ASM's experience:** all 770 development worlds (lab, alarm, water, pigs, hailfinder, child, munin, hepar2; records in
  `development_v4/`). Stored as `development_v4/selector.json`, SHA-256
  `5a0430b3f10e8c3d9c51f1f39db2c1a0f305ede61833edde60d67483d2d1afb5`.
- **Development (each network scored by a selector built from the other seven):** `select_fresh_pass` passes G61's 11
  criteria on all eight networks. On hepar2, H3 is +.063 [.053]. The tightest criterion is H2 (margin .01): child
  +.0013 [−.0000], hepar2 −.0000 [−.0009].

## Held-out (generated only after this commit)
- **External: covid1** (`tools/bnrep_to_bif.py` from bnRep_0.0.6.tar.gz, SHA-256 `dfd9b28e...56ae`, as in 0.6.7).
  - covid1.bif SHA-256: `557a91e6121c49d67f128c1c4e9edc2a314c13ecc40563d439d3f1c7dc68b309`.
  - Worlds 0-149, `--max-states=6`.
- **Lab family:** seeds 17000-17149 (unused by any study).
- **Run:** `PYTHONHASHSEED=0 python3 -P -s benchmarks/strategy_hardening.py <covid1.bif | lab> <out> --worlds=a:b
  --max-states=6 --fresh=100 --selector=benchmarks/results/strategy_hardening/development_v4/selector.json`.
- **Records:** `results/strategy_hardening/heldout_v4_covid1/` and `heldout_v4_lab/`.
- **Analysis:** `benchmarks/strategy_hardening_analyze.py <covid1 dir> <lab dir> --arm=select_fresh_pass`.

## Gate G61d
- **G61's 22 criteria, unchanged, for `select_fresh_pass`:** 11 per set, on covid1 and on lab.
  - H1: over all four conditions, better than each of the six fixed strategies (lower bound > 0).
  - H2: clean, no worse than safe by more than .01 (lower bound > −.01).
  - H3: off-target tools, better than safe.
  - H4: shifted passive data, better than safe and than pool.
  - H5: both at once, better than safe.
  - Paired differences over worlds, 95% bootstrap intervals (10,000 resamples, seed 0).
- **What a pass means:** 0.6.1 is reached, with external replication on covid1.
  - It is recorded in `progress.json`; nothing becomes a default without the owner.
  - `fresh_test` and the arm stay opt-in.
- **A failed criterion stops the work for the owner's decision.** Every result is reported.

## Known risks (named before the run)
- **Weak shifts are not tested.** The battery's shifted environment mixes every table half-way with a random one, which
  100 fresh records detect almost always. A milder shift would be missed more often, and the arm would then pool.
- **H2 is tight on some networks:** the clean condition leaves little room between safe and pooling.
- **covid1 is a new source for this battery:** no bnRep network was in development.

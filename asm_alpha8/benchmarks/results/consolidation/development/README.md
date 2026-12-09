# 0.6.6 development records (Track 2, across systems; lab bases 12000-12019; development only)

`benchmarks/consolidation_battery.py lab <file> --bases=12000:12020 [--spread=loose] [--corrupt]`. Each file is one
version of `ConsolidatedPrior` during development:
- `t2_maxp_*`: groups by a distance-gap rule, and the group with the highest guard p-value serves. Group choice was
  close to random.
- `t2_surprise_gap_*`: the same groups, and the group under which the new system's records are least surprising
  serves. Loose populations were mostly not split.
- `t2_loo_*`: the groups are the cut of the average-linkage tree with the least leave-one-out surprise (the version
  committed with these records).

## Track 1 (within one system; `--track=1`, lab bases 12000-12019)
`CausalLayer.consolidate`: older records become lossless epochs, used while they agree with the recent records.
- `t1_alpha01.jsonl`: stale test at .01. Stable worlds lost .0028 tv against unbounded memory (2 false flags in 60
  variables).
- `t1_alpha001.jsonl`: at .001 (the default since). Stable worlds equal unbounded memory; changed worlds .0558 against
  .0793 (unbounded), .0831 (fifo) and .0748 (records after the change only); the changed variable flagged in 16/20.

## Track 2, the guard (lab bases 12000-12019 and alarm bases 0-19; alarm was used before, by 0.6.4's development)
Every file is `consolidation_battery.py` with one `ConsolidatedPrior` variant; `summarize.py <file>` prints the table.
On alarm, the group guards (0.6.3's, with the passive check) refused shifted-passive systems, which the wide single
prior let through, so the single prior planned better there. Variants tried, in order:
- `*_pooled_structure_*`: consensus edges from all systems (no help; reverted);
- `*_no_passive_guard_*`: group guards on design records only (related gains, but foreign −.020);
- `*_predictive_sum_*`: borrow only if the group predicts the system's design records better than the system does
  (leave one out), per variable and summed over all; foreign protected, changed systems weaker;
- `*_predictive_pervar_*`, `*_predictive_majority_*`: per variable only, or a majority (foreign −.018 to −.022);
- `*_predictive_trimmed_*`: the sum without the variable predicted worst (three or more variables). The default.
`t2_final_corrupt` and `t2_final_loose` re-check the default; `alarm_track1` is Track 1 on alarm.

## Before the gate
- `t1_final_lab.jsonl`, `alarm_track1_final.jsonl`: Track 1 with the accounting field (the committed battery).
- `t2_final_combined_corrupt.jsonl`: `--corrupt --combined` (earlier systems learned with bounded memory).
- A dry run of `consolidation_analyze.py` on these records (lab in two slots, alarm in one): 70 of 71. The miss was
  alarm Track 1 changed worlds against unbounded memory (+.0075 [−.013, +.028]).
- 0.6.3's and 0.6.5's batteries reproduce their committed alarm records for bases 100-101 byte for byte.

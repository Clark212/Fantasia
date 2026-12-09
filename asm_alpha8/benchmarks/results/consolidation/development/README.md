# 0.6.6 development records (Track 2, across systems; lab bases 12000-12019; development only)

`benchmarks/consolidation_battery.py lab <file> --bases=12000:12020 [--spread=loose] [--corrupt]`. Each file is one
version of `ConsolidatedPrior` during development:
- `t2_maxp_*`: groups by a distance-gap rule, and the group with the highest guard p-value serves. Group choice was
  close to random.
- `t2_surprise_gap_*`: the same groups, and the group under which the new system's records are least surprising
  serves. Loose populations were mostly not split.
- `t2_loo_*`: the groups are the cut of the average-linkage tree with the least leave-one-out surprise (the version
  committed with these records).

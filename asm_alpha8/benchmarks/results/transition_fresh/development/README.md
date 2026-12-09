# GT1 development records (not part of the gate)
- `old_rule_100_119.jsonl`: transition battery, worlds 100-119, native guess backing off through the shared
  `_backoff_distribution` (online +.136, seen +.004, unseen −.101 against the network).
- `purity_rule_100_119.jsonl` and `purity_rule_summary.json`: the committed native guess (most consistent recorded
  projection); 9 of 11 transition checks (T3 unseen and T4 seen, clean condition, fail).
- `closure_neural_3000.jsonl`, `closure_native_3000.jsonl`: Stage 4 closure, full arm, world 3000, through
  `tools/with_transition_options.py neural_vote=1|0`. Every episode is the same in both modes. The runs for worlds
  3001-3003 were stopped (about 30 minutes per world under load) to free the machine for the held-out runs.

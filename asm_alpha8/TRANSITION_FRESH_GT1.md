# GT1: native or neural transition guess on fresh worlds (2026-12-09): not passed (12 of 13)

This follows the owner's Decision A (2026-12-09): the neural guess stays the default, and native promotion is considered
only after pre-registered comparisons on fresh worlds.
- **The pre-registration:** `benchmarks/preregistration/transition_fresh_study.md`.
- **The records:** `benchmarks/results/transition_fresh/heldout/` (`transition.jsonl`, `closure_neural.jsonl`,
  `closure_native.jsonl`, `gate.json`).
- **The analysis:** `benchmarks/transition_fresh_analyze.py`.
- **Separation:** the study is separate from 0.6.6 and shares no data with it.

**Result: GT1 is not passed.** The native guess loses on unseen inputs (T3), as the pre-registration expected. The neural
guess stays the default. `LocalRecurrentTransitionMechanism(neural_vote=False)` stays opt-in.

## The method (unchanged since the pre-registration)
`_native_vote` tries three sources in order:
1. the input's own counts;
2. otherwise, the recorded projection with the highest Laplace precision of its most frequent outcome;
3. otherwise, the most frequent outcome overall.

## Part 1: the transition battery (60 fresh worlds, seeds 1000-1059)
Differences are native − neural, with 95% bootstrap intervals over worlds.

| check | difference | need (lower bound) | result |
|---|---|---|---|
| T1 online accuracy | +.166 [.158, .174] | > −.02 | pass |
| T2 seen inputs | +.010 [.005, .016] | > −.02 | pass |
| **T3 unseen inputs** | **−.031 [−.039, −.023]** | > −.02 | **fail** |
| T4 online, clean | +.160 [.148, .172] | > −.02 | pass |
| T4 seen, clean | −.003 [−.005, −.001] | > −.02 | pass |
| T4 online, noise .1 | +.191 [.178, .203] | > −.02 | pass |
| T4 seen, noise .1 | −.001 [−.012, +.010] | > −.02 | pass |
| T4 online, drift | +.151 [.141, .162] | > −.02 | pass |
| T4 seen, drift | +.018 [.007, .028] | > −.02 | pass |
| T4 online, noise and drift | +.163 [.152, .173] | > −.02 | pass |
| T4 seen, noise and drift | +.026 [.009, .044] | > −.02 | pass |

- **Novel inputs** (a relevant cell never shown): none occurred, as expected with 60% of inputs shown.
- **Native is much better while learning.** Online accuracy is +.15 to +.19 in every condition.
- **Native is level or slightly better on seen inputs.**
- **Native is worse on inputs never shown.** There the network generalizes across nuisance features better than the
  best recorded projection does. Development predicted this (−.039 [−.062, −.020]), and the fresh result is −.031.

## Part 2: inside the Stage 4 agent (20 fresh worlds, seeds 4000-4019, the full arm)
| check | difference | need | result |
|---|---|---|---|
| T5 closure score | .000 [.000, .000] | lower bound > −.03 | pass |
| T6 hazard rate | .000 [.000, .000] | upper bound < +.03 | pass |

- **Every episode was identical** in both modes, in all 20 worlds (goal .874, hazard .033). Only the run times differ.
  The development world (3000) was identical too.
- **Why (read from the code, not tested separately):** the planner calls `predict_distribution_simulated`. That uses
  the observed frequencies, then the sparse back-off, and asks the vote only when neither has any evidence. In these
  worlds the agent's planning queries always had frequency evidence.
- **What T5 and T6 show:** the choice of guess does not affect this agent's planning. They are not evidence that
  either guess is better there.

## Deviations (disclosed)
- **The transition shards:** the battery ran as 2 shards of 30 worlds instead of 4 of 15. The concatenated file is in
  seed order, and the worlds are the same.
- **The planning shards:** the runs were 2 shards per mode (4000-4009, 4010-4019), kept as `closure_{mode}_{a,b}.jsonl`
  and concatenated in seed order into the pre-registered file names.
- **Interrupted runs:** the container restarted during the runs, and the batteries resumed, skipping finished worlds.

## What it means
- **The decision stays as it is:** the neural guess stays the default, now with fresh-world evidence.
- **The case for native:**
  - It learns faster: its online accuracy is far higher.
  - It needs no torch.
  - It is level on seen inputs.
- **The case for neural:** it generalizes better to inputs never shown (about 3 points).
- **A hybrid is untested:** native counts where the input has its own evidence, and the network otherwise. It would
  need its own pre-registered study on fresh worlds. That is the owner's call.

## Next (the owner's call)
- Accept and close GT1.
- Or pre-register a hybrid guess (counts when seen, the network when unseen) on fresh worlds.

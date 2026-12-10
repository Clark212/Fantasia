# GT1b: hybrid transition guess on fresh worlds (2026-12-10)

**Gate GT1b passed: 13 of 13.**

## The owner's decision
On 2026-12-10, after GT1 (12 of 13), the owner chose a pre-registered hybrid experiment.

## The method (opt-in)
`LocalRecurrentTransitionMechanism(hybrid_vote=True)`:
- an input with counts of its own uses those counts (native);
- every other input uses the network's guess (neural).

The default stays `neural_vote=True`.

## Pre-registration and data
- **Pre-registration:** `benchmarks/preregistration/transition_hybrid_study.md`, committed before the fresh worlds
  existed.
- **Development worlds:** 100-119 (`benchmarks/results/transition_fresh/development_hybrid/`).
- **Held-out worlds:**
  - transition battery: 2000-2059, 60 worlds, in 3 shards concatenated into `transition.jsonl`;
  - Stage 4 agent: 4020-4029, 10 worlds.
- **Records:** `benchmarks/results/transition_hybrid/heldout/` (`gate.json`).
- **Interpreter:** `PYTHONHASHSEED=0 python3 -P -s`.

## Result (hybrid − neural; 95% bootstrap interval)
| check | delta | interval | requirement | pass |
|---|---|---|---|---|
| T1 online | +.106 | [.101, .111] | lower > −.02 | yes |
| T2 seen | +.010 | [.004, .016] | lower > −.02 | yes |
| T3 unseen | .000 | [.000, .000] | lower > −.02 | yes (GT1's native: −.031) |
| T4 online, 4 conditions | +.091 to +.124 | lowest lower bound .083 | lower > −.02 | 4 of 4 |
| T4 seen, 4 conditions | +.001 to +.028 | lowest lower bound −.007 | lower > −.02 | 4 of 4 |
| T5 closure score | .000 | [.000, .000] | lower > −.03 | yes |
| T6 closure hazard | .000 | [.000, .000] | upper < +.03 | yes |

**Reported, not gated:** novel inputs, .347 in both modes (8 cases).

## Reading
- **The gain is real.** The hybrid keeps native's online gain (+.106) and its gain on seen inputs.
- **Unseen inputs are identical to neural, by construction.** That fixes GT1's T3 failure.
- **The pre-named risk did not appear.** Drift on seen inputs was feared, but seen inputs gain under drift
  (+.028 at 0.1,1).
- **The Stage 4 agent is identical in every episode,** as predicted. The planner uses frequencies first, so the
  transition vote never decides an action.

## Limits
- One lab battery family, of 60 worlds.
- The agent check has 10 worlds and shows no difference in either direction.
- The network is still needed for unseen inputs, so the hybrid is not torch-free.

## Status
- **Opt-in;** nothing is promoted.
- **Making `hybrid_vote` the default is the owner's call.** Under the release discipline it is now supported by one
  pre-registered fresh-world gate.

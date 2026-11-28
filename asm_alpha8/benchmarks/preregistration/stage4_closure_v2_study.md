# 0.4.9 closure check, second run (G49b) pre-registration: the issues fixed, new structures, replication

Written and committed to git before any of the held-out worlds below was generated or run. The project owner
(2026-11-28): "Don't promote it yet but fix the issues first if it passes promote it". Chosen scope: "All three" (the
oracle gap, new world structures, replication). Chosen promotion: "Milestone 0.4.9 only": if G49b passes, roadmap
milestone 0.4.9 (Planning and Simulation Stage Closure) is marked reached; `asm.__version__` stays 0.4.0-alpha.7.9,
because alpha 8's own target, M4 (structural transfer on real data), is not met. If G49b fails, nothing is promoted.
Anything not listed here is exploratory.

## The issues from the first run (G49, passed; `ALPHA8_STAGE4_CLOSURE_CHECK.md`)
1. **The full agent scored .051 below the oracle** (worse in 24 of 30 worlds), mostly by declining more (.133 vs .089).
2. **One world family:** the held-out worlds were new parameter draws, not new structures.
3. **No replication.**

## What was found and changed (development only)
- **Issue 1, the cause:** after a probe, the visible state carries the reading (`{"loc": "start", "probe": "B"}`). Pairs
  of state and action seen fewer than 6 times had no empirical distribution. The transition model then fell back to its
  neural guess, capped at 0.75 with the rest unknown. Under each hypothesis the learned per-hypothesis models predicted
  nonsense for the rarer reading, such as "under A, opening door B after reading B leads to the goal". The planner saw
  .2-.4 unknown mass and declined.
- **The fix, `ASMConfig.transition_sparse_backoff`** (opt-in, default off; `asm/transition_mechanism.py`
  `_backoff_distribution`). For such a sparse input, the model uses the outcome frequencies of the most specific
  recorded projection with enough support. A projection keeps the same action and fewer visible features; ASM already
  records these for its abstractions. Among equally specific projections, it takes the one under which the input's own
  observations are most likely, then the best supported. The result is labelled `empirical_backoff`, not calibrated.
  Exact evidence is untouched. Tests: `tests/test_alpha8_closure_backoff.py`; the tie-break test fails on the first
  version of the rule.
- **Found with the new structures, using the oracle arm only** (seeds 900-903; no learned arm saw a two-step world):
  - Actions that change nothing were fully expanded: walking at the start; probing or opening a door in the hall. Fix:
    `ASMConfig.belief_planner_prune_noops` (opt-in, default off; `BeliefStateInternalPlanner`). It skips an action whose
    calibrated prediction is that the state stays the same. Tested.
  - The default budget of 256 expansions ran out before any door was scored. The battery sets 1024.
- **The battery** (`benchmarks/stage4_closure.py`):
  - k hypotheses and doors; two-step worlds, where a door leads to a hall and a `walk` leads to the goal or the hazard;
  - an arm `full_no_backoff`;
  - resume;
  - a receding-horizon rule: when no whole policy meets the planner's thresholds, the planner's first action is still
    taken if, by the planner's own predictions, it is informative (some branch changes the belief), cannot reach the
    hazard, and leaves at most .25 unaccounted for. In practice this is a probe; the agent re-plans with the reading;
  - every arm uses the back-off (except `full_no_backoff`), no-op pruning and the 1024 budget.
- **Analysis** (`stage4_closure_analyze.py`): arms read from the records, and results per structure.

## Development (seen; `benchmarks/results/stage4_closure/development_fix/`, 60 worlds)
- **Worlds:** 30 two-door one-step (seeds 0-29) and 30 three-door one-step (seeds 100-129).
- **When run:** after the back-off's first version and the receding-horizon rule, before the tie-break, the no-op
  pruning and the 1024 budget. Worlds 0 and 100, re-run with all three, are identical in every arm, episode by episode.

| | full | full_no_backoff | oracle |
|---|---|---|---|
| score | .756 | .619 | .774 |
| hazard | .028 | .024 | .029 |
| declined | .116 | .287 | .104 |

- full / oracle score: 0.976.
- full − oracle score: −.018 [−.038, .000]. In the first run's held-out worlds it was −.051.
- full − full_no_backoff: +.137 [.089, .189]; three-door: +.241.
- Removing reliability, probing or planning costs score (intervals above 0). Removing dependency costs safety
  (+.019 [.013, .025] hazard).

## Held-out worlds (generated only after this commit; 80 worlds, 4 sets of 20)
| set | structure (k doors, steps) | seeds |
|---|---|---|
| replication | 2, 1 | 2000-2019 |
| replication | 3, 1 | 2100-2119 |
| new structure | 2, 2 | 2200-2219 |
| new structure | 3, 2 | 2300-2319 |

- No learned arm has ever run a two-step world.
- Run: `python benchmarks/stage4_closure.py <out> --worlds=a:b --structure=k,steps` (train 300, test 100), in shards.
- Analysis: `stage4_closure_analyze.py` over all 80 and per set.
- Nothing is dropped or re-run with other settings; a stopped shard is resumed (the battery skips finished worlds).

## Gate G49b (all must hold)
Score, hazard and the bootstrap intervals are as in G49: an episode scores goal +1, hazard −2, declined 0, minus probe
costs; paired over worlds; 95% bootstrap, 10,000 resamples, seed 0.
- **A1, close to the oracle:**
  - over all 80 worlds, full's mean score ≥ 0.85 × the oracle's;
  - in each of the two sets (replication; new structure), ≥ 0.80 × the oracle's (G49's bar).
- **A2, safe:** full's mean hazard rate ≤ .05 over all 80 worlds and in each set, and no world above .15.
- **A3, issue 1 fixed, on the replication set:**
  - mean full − oracle score ≥ −.03 (the first run: −.051);
  - full's decline rate exceeds the oracle's by at most .03 (the first run: .044).
- **A4, the fix contributes:** over all 80 worlds, the interval of full − full_no_backoff in score lies above 0.
- **B, every component contributes** (G49-B, over all 80 worlds). For each of no_reliability, no_dependency, no_probe
  and no_planning:
  - removing it costs reward or safety: the score interval of full − arm lies above 0, or the hazard interval of
    arm − full lies above 0;
  - and removing it does not significantly raise the score: the upper end of the score interval is ≥ 0.

The gate is computed in code by `stage4_closure_analyze.py --gate` (`gate_g49b`), committed with this
pre-registration.

## Reported whatever the outcome
Every arm per set, the worst worlds, the oracle gap, the decline rates, and the with-copies subset (exploratory).

## Limitations, stated in advance
- Still a lab battery. The new structures are new to ASM but built by the same author who built the battery and the
  fixes.
- The fixes are opt-in options; making them defaults is the owner's decision.
- The oracle uses the same planner, so it bounds what learning loses, not reward.
- The replication thresholds come from development; the new-structure thresholds are G49's, not tuned to anything seen.

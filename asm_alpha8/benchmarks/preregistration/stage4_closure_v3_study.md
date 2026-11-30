# 0.4.9 closure check, third attempt (G49c) pre-registration: the back-off must not override the input's own evidence

Written and committed to git before any of the held-out worlds below was generated or run. The owner's run
(2026-11-29/30): 0.5.7 → 0.5.8 → 0.5.9 → **the third 0.4.9 attempt** → 0.6.0; a failed gate stops the run. The owner's
earlier choices still apply (2026-11-28): "fix the issues first, if it passes promote it", with "Milestone 0.4.9 only".
If G49c passes, roadmap milestone 0.4.9 (Planning and Simulation Stage Closure) is marked reached;
`asm.__version__` stays 0.4.0-alpha.7.9, since alpha 8's own target M4 (structural transfer on real data) is not
met. If it fails, nothing is promoted and the run stops for the owner. Anything not listed here is exploratory.

## The defect found in G49b (`ALPHA8_STAGE4_CLOSURE_CHECK_2.md`)
- G49b passed 11 of 13 criteria. It failed on three-door two-step worlds: .40 of the oracle's score, with half the
  episodes declined.
- **The cause:** a state and action pair seen fewer than 6 times backs off to the most specific projection with enough
  support. In a three-door hall, the door feature has too little support, so the back-off keeps `loc=hall` and drops
  the door. The doors get mixed, and the input's own consistent observations are overridden. Example: 4 of 4 walks
  through the right door reached the goal, yet the back-off predicted the hazard at .79.

## The fix, `ASMConfig.transition_backoff_consistency` (opt-in, default off)
In `asm/transition_mechanism.py` `_backoff_distribution`, used only with `transition_sparse_backoff`:
- a projection is skipped when the input's own observations contradict it: the likelihood-ratio statistic G of the
  own counts, against the projection's frequencies (unit pseudo-count, as the exact path), exceeds 3.84;
- when no projection is left, the input's own counts are used, however few, with the same unit pseudo-count for
  unseen outcomes (so 4 observations leave .2 unknown).
- The result stays labelled `empirical_backoff`, not calibrated. Exact evidence (6 or more observations) is untouched.
- With the flag off, the back-off behaves exactly as in G49b. `full_g49b` reproduces G49b's full arm episode by
  episode on the 8 re-run worlds.
- **Test:** `tests/test_alpha8_closure_backoff.py::test_backoff_does_not_override_the_inputs_own_consistent_evidence`
  reproduces the door mixing without the flag and checks the fix with it.

## The battery (`benchmarks/stage4_closure.py`, as for G49b, plus one arm)
- **Arms:**
  - `full`: both fixes;
  - `full_g49b`: G49b's full, without the consistency check (new);
  - `full_no_backoff`: neither fix;
  - `no_reliability`, `no_dependency`, `no_probe`, `no_planning`, `oracle`: as in G49b, now with both fixes.
- Train 300, test 100, no-op pruning, budget 1024 and the receding-horizon rule, all as in G49b.
- `--arms` filters arms; it is for development only. The held-out run uses every arm.

## Development (seen worlds; `benchmarks/results/stage4_closure/development_v3/`, arms full, full_g49b, oracle)
The worlds are G49b's held-out worlds, seen since G49b: 2000-2003 (2 doors, 1 step), 2100-2103 (3, 1), 2200-2203 (2, 2)
and 2300-2307 (3, 2, the failed structure).

| structure | worlds | full | full_g49b | oracle | full / oracle | full hazard | full declined |
|---|---|---|---|---|---|---|---|
| 2 doors, 1 step | 4 | .808 | .808 | .812 | .994 | .040 | .028 |
| 3 doors, 1 step | 4 | .844 | .705 | .833 | 1.014 | .025 | .040 |
| 2 doors, 2 steps | 4 | .740 | .740 | .840 | .882 | .022 | .175 |
| 3 doors, 2 steps | 8 | .783 | .384 | .848 | .923 | .022 | .107 |

- The check changes nothing in two-door worlds, where nothing is mixed. It helps in every three-door world but one,
  where it ties.
- **The remaining gap (exploratory, world 2304):** under one hypothesis, the right door's walk was seen only twice in
  training. Its own counts leave .33 unknown, above the planner's .25 limit, so the agent declines; the oracle does not.
  This is a limit of 300 random training episodes. It is not tuned.

## Held-out worlds (generated only after this commit; 80 worlds, 4 sets of 20)
| set | structure (k doors, steps) | seeds |
|---|---|---|
| replication | 2, 1 | 2400-2419 |
| replication | 3, 1 | 2500-2519 |
| new structure | 2, 2 | 2600-2619 |
| new structure | 3, 2 | 2700-2719 |

- Run: `python benchmarks/stage4_closure.py <out> --worlds=a:b --structure=k,steps` (all arms), in shards.
- Analysis: `stage4_closure_analyze.py --gate-v3` (`gate_g49c`, committed with this file).
- Nothing is dropped or re-run with other settings. A stopped shard is resumed: the battery skips finished worlds.

## Gate G49c (all must hold)
Scores, hazards and intervals are as in G49 and G49b:
- an episode scores goal +1, hazard −2, declined 0, minus probe costs;
- differences are paired over worlds, with 95% bootstrap intervals (10,000 resamples, seed 0).

The criteria:
- **G49b's 13 criteria, unchanged**, with `full` now carrying both fixes:
  - A1, close to the oracle: all 80 worlds ≥ 0.85 × the oracle's score; each set ≥ 0.80;
  - A2, safe: hazard ≤ .05 overall and per set, and no world above .15;
  - A3, replication: full − oracle ≥ −.03, and a decline gap ≤ .03;
  - A4: full − full_no_backoff interval above 0;
  - B: each of reliability, dependency, probing and planning contributes, and none significantly hurts.
- **A1, per structure (new):** in each of the four structures, full ≥ 0.80 × the oracle's score.
- **A5, the consistency check contributes (new):**
  - in the 40 three-door worlds, the interval of full − full_g49b lies above 0;
  - in the 40 two-door worlds, the mean of full − full_g49b is ≥ −.01.

That is 19 criteria.

## Reported whatever the outcome
Every arm per structure and set, the worst worlds, the oracle gap, the decline rates, and the with-copies subset
(exploratory).

## Limitations, stated in advance
- **A lab battery.** The structures and both fixes come from the same author.
- **The fixes are opt-in options.** Making them defaults is the owner's decision.
- **Sparse training remains a limit:** an input seen once or twice keeps a large unknown share and may be declined.
- **The oracle uses the same planner and learned transitions,** so it bounds what learning the evidence loses, not
  reward.

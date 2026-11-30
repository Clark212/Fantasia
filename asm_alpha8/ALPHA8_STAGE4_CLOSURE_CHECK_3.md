# The 0.4.9 closure check, third attempt (G49c): the back-off consistency check (2026-11-30)

**Gate G49c not passed (17 of 19 criteria). Milestone 0.4.9 is not promoted, and the owner's run stops here for the
owner's decision.** The defect G49b found is fixed: three-door two-step worlds go from .40 to .968 of the oracle's score.
The two failed criteria are both A3, replication on one-step worlds. There the full agent trails the oracle by .045
(limit .03) and declines .035 more often (limit .03). In two-door one-step worlds the new check changes nothing:
`full` and `full_g49b` are identical, episode by episode. So these misses come from the fresh one-step worlds, not
from the fix.

## Objective
- **The owner's run (2026-11-29/30):** 0.5.7 → 0.5.8 → 0.5.9 → **the third 0.4.9 attempt** → 0.6.0; a failed gate stops
  the run.
- **The owner's earlier instruction (2026-11-28):** "fix the issues first, if it passes promote it", promoting milestone
  0.4.9 only. `asm.__version__` stays 0.4.0-alpha.7.9 either way.

## What changed (pre-registration `benchmarks/preregistration/stage4_closure_v3_study.md`, commit 01955cc)
- **`ASMConfig.transition_backoff_consistency`** (opt-in, default off; `asm/transition_mechanism.py`
  `_backoff_distribution`):
  - a projection is skipped when the input's own observations contradict it (likelihood-ratio G > 3.84);
  - with no projection left, the input's own counts are used, with a unit pseudo-count for unseen outcomes.
- **Test:** `tests/test_alpha8_closure_backoff.py::test_backoff_does_not_override_the_inputs_own_consistent_evidence`.
  Without the flag it reproduces the door mixing; with it, the right door predicts the goal (.8, unknown .2).
- **The battery:** `benchmarks/stage4_closure.py` gains the arm `full_g49b` (G49b's full: back-off without the check).
  `stage4_closure_analyze.py --gate-v3` evaluates G49c.

## Verification
- **Regression, before the held-out run** (sequential):
  - `tests/test_alpha8_*.py`: 661 passed, 3 skipped;
  - the historical suite with CPU PyTorch: 470 passed, 1 skipped.
- **Development** (seen worlds, `benchmarks/results/stage4_closure/development_v3/`): `full_g49b` reproduces G49b's
  records exactly. The check helps in three-door worlds and changes nothing in two-door ones.
- **Held-out run:**
  - 80 fresh worlds, 4 shards, all 8 arms, at commit 01955cc (`heldout_v3/environment.txt`: Python 3.13.18,
    torch 2.15.0+cpu);
  - nothing dropped or re-run;
  - command: `python3 benchmarks/stage4_closure_analyze.py heldout_v3/*.jsonl --gate-v3 --json=heldout_v3/analysis.json`
    (`gate.txt`, `analysis.json`).

## Results (held-out, 80 worlds; score = goal +1, hazard −2, declined 0, minus probe costs)
| set / structure | worlds | full | full_g49b | full_no_backoff | oracle | full / oracle | full hazard | full declined | oracle declined |
|---|---|---|---|---|---|---|---|---|---|
| all | 80 | .779 | .681 | .632 | .814 | .957 | .030 | .099 | .080 |
| replication (one step) | 40 | .771 | .764 | .685 | .817 | .944 | .032 | .109 | .074 |
| new structure (two steps) | 40 | .786 | .599 | .579 | .811 | .969 | .029 | .090 | .085 |
| 2 doors, 1 step | 20 | .764 | .764 | .740 | .807 | .947 | .030 | .122 | .083 |
| 3 doors, 1 step | 20 | .779 | .763 | .630 | .827 | .942 | .034 | .095 | .066 |
| 2 doors, 2 steps | 20 | .774 | .774 | .764 | .798 | .970 | .028 | .114 | .109 |
| 3 doors, 2 steps | 20 | .798 | .423 | .393 | .824 | .968 | .030 | .067 | .062 |

Paired differences, full − arm, all 80 worlds (95% bootstrap interval):
| arm | score | hazard (arm − full) |
|---|---|---|
| full_g49b | +.098 [.052, .150] | −.001 [−.003, .001] |
| full_no_backoff | +.147 [.101, .199] | −.004 [−.008, −.001] |
| no_reliability | +.311 [.236, .389] | +.078 [.055, .103] |
| no_dependency | +.003 [−.012, .017] | +.014 [.010, .018] |
| no_probe | +.188 [.149, .229] | −.010 [−.014, −.006] |
| no_planning | +.171 [.123, .222] | +.101 [.080, .122] |
| oracle | −.035 [−.052, −.020] | −.005 [−.009, −.001] |

### Gate G49c, criterion by criterion
| criterion | value | pass |
|---|---|---|
| A1 all ≥ .85 of oracle | .957 | yes |
| A1 replication ≥ .80 | .944 | yes |
| A1 new structure ≥ .80 | .969 | yes |
| A1 per structure ≥ .80 (4 criteria) | .947, .942, .970, .968 | yes (4) |
| A2 safe: all, replication, new structure (hazard ≤ .05, no world > .15) | .030, .032, .029; worst world .09 | yes (3) |
| **A3 replication full − oracle ≥ −.03** | **−.045 [−.071, −.022]** | **no** |
| **A3 replication decline gap ≤ .03** | **.109 − .074 = .035** | **no** |
| A4 full − full_no_backoff interval above 0 | [.101, .199] | yes |
| B no_reliability, no_dependency, no_probe, no_planning | score or hazard interval above 0, none hurts | yes (4) |
| A5 three-door full − full_g49b interval above 0 | +.195 [.113, .286] (24 worlds better, 6 worse) | yes |
| A5 two-door mean ≥ −.01 | .000 (identical in all 40) | yes |

## Why A3 failed (exploratory, not part of the gate)
- **The fix is not the cause.** In the 20 two-door one-step worlds, `full` equals `full_g49b` in every episode, and the
  gap to the oracle is −.043 there too. In three-door one-step worlds the check narrows the gap: −.063 for `full_g49b`,
  −.048 for `full`.
- **A few worlds carry the gap.**
  - Seeds 2500, 2401, 2400, 2410 and 2501 trail the oracle by .18-.26.
  - In each, the full agent declines far more often than the oracle: .40 vs .06, .41 vs .10, .56 vs .34, .57 vs .30
    and .33 vs .12.
  - 23 of the 40 one-step worlds are within .03 of the oracle.
- **The likely cause** is the limit stated in advance and seen in development world 2304. An input seen only once or
  twice in 300 random training episodes keeps a large unknown share. It exceeds the planner's .25 limit, so the agent
  declines where the oracle, which knows the truth about the sources, does not. G49b's one-step replication (other
  seeds) met A3 with −.028; these 40 fresh worlds did not. This is not verified episode by episode.
- **Nothing was tuned on these worlds.**

## Regressions
- None. The new option defaults to off, and with it off the back-off behaves exactly as in G49b (`full_g49b`).
- The suites above passed before the run; no library code changed after it.

## Limitations
- A lab battery: the structures, the fixes and the gate come from the same author.
- The oracle uses the same planner and learned transitions, so it bounds what learning the evidence loses, not reward.
- The cause of the A3 gap is a diagnosis on held-out records, not tested.
- `transition_sparse_backoff`, `belief_planner_prune_noops` and `transition_backoff_consistency` are opt-in; making them
  defaults is the owner's decision.

## Decision needed from the owner
The run (→ 0.6.0) stops here. Options:
1. **Leave 0.4.9 open** and continue to 0.6.0 (as after G49b).
2. **A fourth attempt on the decline gap:**
   - more training, or a decline limit that depends on how much evidence an input has;
   - pre-registered on fresh worlds;
   - it would be developed on these 80 worlds, which are now seen.
3. **Revisit A3's margins.** They are the owner's decision; changing them after seeing this result would not count as a
   pass for G49c.

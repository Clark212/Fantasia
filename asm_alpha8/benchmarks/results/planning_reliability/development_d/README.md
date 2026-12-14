# Direct plan evaluation (2026-12-14; development only, used sets)

## The owner's decision
On 2026-12-14 the owner decided: keep 0.6.7 open, and choose a different research approach before touching the
held-out sets. lithium and lab 15200+ are still untouched.

## Why this approach
- Unbounded memory's changed-world regret on asia, inverters and lab 15100+ comes 80-100% from *unidentified* plans:
  there is no established cause of the goal, so every action predicts the same.
- onlinerisk is the exception (10%): its regret is mostly wrong "identified" plans.
- No memory policy can fix an unidentified plan, which is why G67b and G67c only came level.

## The method
The goal's own design records randomize every other variable. So P(y = goal | do(x = a)) can be read from them
directly, without the causal graph.

Prototype: `planning_battery.direct_plan` (add-half smoothing), with two arm suffixes:
- `*_direct`: always plan from the direct estimate;
- `*_mixed`: use the model's plan when it is identified, and the direct estimate otherwise.

The library is not changed.

## Sets and records
| Item | Value |
|---|---|
| Sets | lab 15100-15139; onlinerisk, inverters, asia 0-39 |
| Records | `stream_*`, `revert_*` (`run.sh`); `topup_*` and `stable_*` (the C5 and safety checks) |
| Summary | `summary.py` |

## Result
Regret saved, pooled over the 4 sets, with the 95% interval or its lower bound in brackets. Positive = better.

Against unbounded memory:

| arm | changed (C4) | revert | goal revealed + top-up (C5) | stable |
|---|---|---|---|---|
| all_direct | −.013 [−.024] | −.001 | — | — |
| all_mixed | +.004 [.001] | +.005 [−.001] | — | — |
| split (G67b) | +.009 [.001]; lab lower −.020 | +.010 [.004] | +.002 [−.001] | +.006 [.002] |
| **split + mixed** | **+.012 [.004]**; every set > −.02 | +.009 [.004] | **+.005 [.001]** | +.005 [.001] |

Against split, paired:

| condition | split + mixed vs split |
|---|---|
| changed | +.0025 [−.000, .006] |
| top-up | +.0028 [−.000] |
| revert | −.0008 [−.002, −.000] |
| stable | −.0009 [−.002, −.000] |

## Reading
- **The direct estimate alone is too noisy** with this few records per setting. asia loses .038.
- **Used only for unidentified plans, it helps where plans are unidentified.** The gain is mostly on lab 15100+, the
  set where G67b's rehearsal failed C4.
- **It is the first variant whose development data clear every C4- and C5-style check against unbounded memory.**
- **Its edge over split is small.** It is about +.003 in changed worlds, and costs about .001 in stable and reverted
  worlds, where an occasional direct pick is worse than the model's arbitrary one.
- **Not done:** library code, pre-registration and any held-out run. That is the owner's decision.

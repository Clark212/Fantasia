# 0.6.1, third attempt (G61c): a calibrated shift test guards the choice, hepar2 (2026-12-02)

**Gate G61c not passed (21 of 22), so 0.6.1 is not reached after three attempts. Stopped for the owner's decision.**
- **The only miss:** H3 on hepar2 (off-target tools, same environment). ASM's choice is level with today's default
  (−.006, interval [−.026, .013]) where it should beat it.
- **Everything else passes,** including the criterion the second attempt missed. On hepar2 and lab, ASM's choice
  beats all six fixed strategies overall (hepar2 .074 against .083 for the best; lab .111 against .116).
- **Why (exploratory):** a tool whose push sends its side variable to nearly the same value whatever it is set to
  leaves no detectable effect. It only moves that variable's distribution in the experiments, which is exactly what a
  shifted passive environment looks like from the other side.
  - In 63 of 150 off-target hepar2 worlds the shift test fired, and ASM chose 'none' (93 times in all) where
    pool+corrob was right (.019 against .110).
  - With only the passive and design records, "the passive data moved" and "the tool pushed" cannot be told apart.
    That needs a third reference: fresh passive data, a second tool for the same variable, or a measured tool
    footprint.

## Implementation (pre-registration `benchmarks/preregistration/strategy_hardening_v3_study.md`, commit 6d3be43)
- **`shift_test`:** a chi-square test per likely root, Bonferroni. When it rejects at .01, `select_test` chooses only
  among the strategies with no passive data.
- **A defect fixed:** in `_likely_roots`, an untestable pair (too few records per value) counted as "does not move".
  It made false roots and false shift alarms (p < 1e-20 in clean munin worlds).
- **ASM's experience, regenerated and stored before the run:** lab, alarm, water, child, munin.

## Results (`benchmarks/results/strategy_hardening/heldout_v3_*`, `heldout_v3_hepar2/gate.json`; 150 worlds each, 99 distinct hepar2 worlds)
| condition (hepar2 / lab) | none | safe (default) | pool | pool+corrob | **select_test** | oracle |
|---|---|---|---|---|---|---|
| clean | .034 / .055 | .015 / .047 | .014 / .039 | .014 / .039 | .018 / .045 | .014 / .038 |
| off-target tools | .110 / .121 | .084 / .182 | .023 / .092 | .019 / .084 | **.090** / .100 | .019 / .083 |
| shifted passive data | .044 / .113 | .180 / .153 | .188 / .184 | .189 / .184 | .046 / .121 | .044 / .102 |
| shifted + off-target | .142 / .176 | .211 / .243 | .187 / .203 | .189 / .202 | .144 / .180 | .119 / .159 |
| **all** | .083 / .116 | .122 / .157 | .103 / .129 | .102 / .129 | **.074 / .111** | .049 / .097 |

| criterion | hepar2 | lab |
|---|---|---|
| H1, beats each fixed strategy (6) | 6 | 6 |
| H2, clean, non-inferior to the default | yes (−.003) | yes |
| H3, off-target, beats the default | **no** (−.006, [−.026, .013]) | yes (+.082) |
| H4, shifted, beats safe / pool | yes / yes (+.135 / +.142) | yes / yes |
| H5, shifted + off-target | yes (+.067) | yes |

## The three attempts
| attempt | external network | external | lab | what failed |
|---|---|---|---|---|
| G61 | child | 5/11 | 11/11 | shift signal fooled by missed parents and noise |
| G61b | munin | 10/11 | 10/11 | wrong pooling under a shift; tied 'none' |
| G61c | hepar2 | 10/11 | 11/11 | off-target pushes taken for a shift |

## The six generalization axes after G61c
| axis | result |
|---|---|
| structural | lab graphs, hepar2: overall criteria pass |
| environmental | shifted passive data: passes, large margins |
| intervention | lab passes; hepar2 level with the default |
| compositional | both at once: passes |
| negative transfer | passes: harmful passive data recognized in 146 of 150 shifted hepar2 worlds |
| external replication | 10 of 11 on hepar2 |

## Regressions
- **New code and opt-in arms only.** Full suites after the run: alpha-8 681 passed, 3 skipped; historical 470 passed, 1 skipped.

## Next step (the owner's call)
- **(a) A third reference that separates a push from a shift:**
  - a small batch of fresh passive records (if they match the old passive data, the push explanation wins);
  - or a second intervention mechanism per variable.
  - Either needs a battery change and a fourth attempt on a fresh network.
- **(b) Accept that 0.6.1 is not reached** (21/22, with the limit identified) and go to 0.6.2.

# 0.6.1 Learning Strategy Selection + Generalization Hardening (2026-12-02)

**Gate G61 not passed (16 of 22), so 0.6.1 is not reached; stopped for the owner's decision.**
- **On fresh lab worlds, all 11 criteria pass.** ASM's learned strategy choice beats every fixed strategy (.110
  against .114 for the best, .155 for today's default). Per condition it beats the default, including harmful old
  passive data, off-target interventions and both together.
- **On child (the external network, never used before), 5 of 11 pass.** Negative-transfer protection and the
  compositional condition pass. Overall, though, it loses to simply pooling passive data (.183 against .171). It is
  worse than the default in the clean condition (.121 against .106), and no better with off-target tools.
- **Why (exploratory):** the selector learned to read "this passive data is shifted" from a signal that is unreliable
  on an unfamiliar network. On child, roots of ASM's discovered graph often have missed parents, so their experimental
  distribution differs from the passive one even with no shift. The selector distrusts good passive data. It also
  rarely detects tool pushes there.

## Objective
- **The owner:** "continue to 0.6.1 now"; Stage 6 plan "0.6.1 Learning Strategy Selection + Generalization
  Hardening".
- **The six mandatory generalization gates,** from 0.6.1 on.
- **"Wider strategies",** after the first design failed in development.

## Investigation and the first design (development only)
- **The strategies:** own, single transfer, pooled and the 0.6.0 population prior.
- **The result:** the prior is near the ceiling (best-in-hindsight ~8% better), and per-task evidence was too noisy.
  The selector lost to always using the prior, and blends did not help
  (`benchmarks/results/strategy_selection/development/`).

## Implementation (pre-registration `benchmarks/preregistration/strategy_hardening_study.md`, commit 7bdd7a0)
- **`asm/strategy.py`:**
  - `StrategySelector`: k nearest earlier tasks, with an optional self-check override;
  - `passive_features`: bias, pushes, root shift;
  - `holdout_losses`, `task_features`.
- **`CausalLayer(passive_fusion='none')`:** no passive data at all, so roots come from their own design records. The
  other values are unchanged.
- **The six strategies:** none / safe / pool × corroborate.
- **The four conditions:** same or shifted passive data × perfect or off-target tools.
- **The selector's experience:** stored before the held-out run (lab, alarm, water practice worlds).
- **A change from "Learned + self-check":** the self-check misled in development, because held-back design records do
  not test how far passive data can be trusted. It is reported as `select_check`, not gated.
- **Tests:** `tests/test_alpha8_strategy.py`.

## Results (`benchmarks/results/strategy_hardening/heldout_*`, `heldout_child/gate.json`; 150 worlds each, 57 distinct child worlds; PYTHONHASHSEED=0)
| set | none | safe (default) | pool | pool+corrob | **select** | select_check | oracle |
|---|---|---|---|---|---|---|---|
| lab, all conditions | .1142 | .1554 | .1319 | .1306 | **.1097** | .1246 | .0971 |
| child, all conditions | .1906 | .1880 | .1709 | .1710 | **.1833** | .1897 | .1541 |

| condition (child / lab) | safe | best fixed | select |
|---|---|---|---|
| clean | .106 / .048 | .104 pool / .042 pool | .121 / .045 |
| off-target tools | .188 / .178 | .127 pool+corrob / .091 pool+corrob | .191 / .108 |
| shifted passive data | .203 / .155 | .182 none / .113 none | .187 / .113 |
| shifted + off-target | .256 / .241 | .230 pool / .171 none | .234 / .173 |

| criteria | child | lab |
|---|---|---|
| H1, beats each fixed strategy overall (6) | 2 (none, none+corrob) | 6 |
| H2, clean, non-inferior to the default | no (−.015) | yes |
| H3, off-target, beats the default | no (−.003, interval spans 0) | yes |
| H4, shifted, beats safe and pool | both | both |
| H5, shifted + off-target, beats the default | yes | yes |

## The six generalization axes, as measured
| axis | result |
|---|---|
| structural | lab graphs: passed; child's expert structure: not |
| environmental | shifted passive data: passed on both |
| intervention | off-target tools: passed in the lab, not on child |
| compositional | shifted + off-target: passed on both |
| negative transfer | it recognizes harmful passive data on both, but over-protects on child (distrusts good data) |
| external replication | not passed: 5 of 11 on child |

## Why it fails on child (exploratory)
- **The selector's choices on child:** 'none' in 40 of 150 clean worlds and 108 of 150 off-target worlds; pool+corrob,
  the right choice with off-target tools, almost never.
- **The root-shift feature does not separate:** .126 with the same environment against .158 shifted on child, while
  practice worlds separate clearly.
- **The push feature is rare on child** (.016 against .07 in practice), so off-target tools go unnoticed.
- **The lesson:** the protection works where its evidence is valid. Its evidence (root shift, pushes) depends on
  discovering the right graph, which fails more on unfamiliar, deeper networks with up to 6 states.

## Regressions
- **New code and a new option only;** CAP records reproduce.
- **The full suites after the run:** alpha-8 681 passed, 3 skipped; historical 470 passed, 1 skipped.

## Limitations
- **Simulated shifts and tools.**
- **Experience from three development sources.**
- **57 distinct child worlds.**

## Next step (the owner's call)
- **(a)** A shift test that does not depend on the discovered graph: compare passive and design distributions of
  every variable under matched randomized settings. Then re-run G61 on a fresh external network.
- **(b)** Record 0.6.1 as not reached and go to 0.6.2.
- **(c)** Widen the selector's experience to more varied networks before a re-run.

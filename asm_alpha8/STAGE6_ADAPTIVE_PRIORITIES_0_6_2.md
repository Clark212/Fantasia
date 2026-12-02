# 0.6.2 Adaptive Priorities: where ASM's next experiments go (2026-12-02)

**Gate G62 not passed (19 of 22), so 0.6.2 is not reached; stopped for the owner's decision.**
- **On fresh lab worlds, all 11 criteria pass.** Choosing experiments by their value lowers query error (+.008 against
  today's rule) and plan regret (+.023). It beats random targets and is better in every condition: clean, shifted
  passive data, off-target tools, both.
- **On andes (external), it is never clearly worse:** all 8 per-condition criteria pass. But it gains nothing
  overall: error +.002 [−.0003, .004], regret −.005 [−.012, .001], level with random targets.
- **Why (exploratory): andes worlds leave no headroom.** With today's rule, clean error is .025 and regret .027,
  against lab .074 / .126 and munin (development) .114 / .339. The value rule does reallocate experiments (their spread
  over variables rises from 7 to 47 records), but there is little left to learn. EXT5 found the same on hepar2.

## Objective
- **The owner (2026-12-02):** "B" (0.6.1 left open; go to 0.6.2), then "Adaptive priorities".
- **The six mandatory generalization gates** apply.

## Implementation (pre-registration `benchmarks/preregistration/priorities_study.md`, commit 0f2721b)
- **`CausalLayer(design_priority='value')`:** opt-in; 'coverage' stays the default; kept in `state()`.
  - `design_values` scores each variable: the uncertainty left in its mechanism × (1 + the variables it reaches) +
    the share of its causes still undetermined.
  - The design choice uses half of `min_support`, and the lenient graphs it builds are set aside, so the model's own
    answers keep full support.
- **Development:**
  - The first version (switching only at full support) helped less.
  - Variants: the reach weight barely matters; the discovery term matters; the lenient choice is best (all recorded
    in `results/priorities/development/`).
- **Battery:** `benchmarks/priority_battery.py`. Analysis: `priority_analyze.py`. Test in
  `tests/test_alpha8_causal_layer.py`.

## Results (`benchmarks/results/priorities/heldout_*`, `heldout_andes/gate.json`; 150 worlds each, 126 distinct andes worlds)
| criterion | andes | lab |
|---|---|---|
| P1 tv vs today's rule | +.0021 [−.0003, .0043] **no** | +.0083 [.0046, .0120] yes |
| P2 regret vs today's rule | −.0051 [−.0119, .0012] **no** | +.0230 [.0116, .0353] yes |
| P3 tv vs random | .0000 [−.0023, .0024] **no** | +.0072 [.0024, .0119] yes |
| P4 tv per condition, ≥ −.02 (4) | 4 | 4 |
| P5 regret per condition, ≥ −.02 (4) | 4 | 4 |

## The six axes
| axis | result |
|---|---|
| structural | lab graphs: gains; andes structure: no gain, no loss |
| environmental, negative transfer | shifted passive data do not mislead the priorities (per-condition criteria pass on both) |
| intervention | off-target tools: lab gains (+.014 tv); andes better on tv (+.010) |
| compositional | both together: passes on both |
| external replication | no gain on andes, from lack of headroom |

## Regressions
- **Opt-in; the default is unchanged.** CAP1 records reproduce.
- **Tests:** causal-layer, memory and strategy tests pass (31). The full suites run before the next step.

## Limitations
- **The conditions and budgets are ASM's own simulation choices.**
- **Development showed gains on 7 of 8 seen sets, largest on munin and alarm,** which have the most to learn.

## Next step (the owner's call)
- **(a) Accept 0.6.2 as not reached** and go to 0.6.3 Learning From Few Examples. Priorities matter most when the
  budget is small, so it may be retested there.
- **(b) A second attempt on a harder fresh external network** (link, win95pts), or with a smaller budget. Only after
  pre-registering why that is the right test, not to find a network where it passes.
- **(c) Make 'value' the default anyway:** it never lost in any condition, external or lab.

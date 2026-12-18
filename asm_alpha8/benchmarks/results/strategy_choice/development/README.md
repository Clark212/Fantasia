# 0.6.8 Learned Strategy Choice Across the Stage 6 Toolkit: development (2026-12-18; used sets only)

**The owner's scope:** "A" (learned strategy choice across the Stage 6 toolkit).

**The task:** 0.6.7's planning stream, run in three modes, none of them announced:
- changed;
- stable (`--stable`);
- changed and reverted (`--revert`).

Per goal variable, ASM runs goal-directed designs on a split-consolidated layer.

**The strategies:** at plan time, 12 strategies are built from the same records. They need no extra experiments,
because every epoch is lossless (`CausalLayer.view`, new, opt-in):
- memory: all, consolidated or split;
- passive data: safe or none;
- plan: model, or mixed (G67d's direct fallback).

**Records:** `<mode>_<set>.jsonl` hold, per goal, every strategy's plan, its regret (evaluation only) and `executed`.
`executed` is the number of successes in 30 simulated executions of the plan in the final world, which is the practice
signal.

**Scripts:** `benchmarks/strategy_choice_battery.py`; `benchmarks/strategy_choice_analyze.py` (output: `analysis.txt`).

**Sets (all used before):**
- lab 15100-15179 and 15200-15279;
- onlinerisk, lithium, inverters, asia and bankruptcy, bases 0-39;
- alarm, bases 0-19.

That is 1140 world-mode streams in all.

**The chooser:** 0.6.1's `StrategySelector`, with k nearest earlier goals. It sees 8 plan-time features: y's design
records, epochs stale for y, the share of stale epoch-variables, whether the kept plan is identified, its predicted
gain, the number of distinct plans, the passive shift test, and y's levels. It learns from the other sets' practice
losses (1 − successes/30), evaluated leave-one-set-out. "fixed" is the single strategy with the best practice loss on
the other sets.

## Result
| comparison (pooled, per world; positive = the first is worse) | delta |
|---|---|
| learned choice per goal (k 15) vs fixed | chosen worse by .0018 [.0006, .0031] |
| k 50 / 200 / 1000 | worse by .0013 / .0005 / level (+.0001) |
| k 200, keep fixed unless predicted better by ≥ .01 | always fixed |
| **diagnostic:** trained on the true regret (k 15 / 50 / 200) | still worse: .0021 / .0009 / .0006 |

Pooled regret: learned .0103, fixed .0085, per-goal oracle .0043.

- **The per-goal oracle gap is not learnable from these features.** Even with true-regret labels the chooser loses to
  the fixed strategy, so the gap is mostly chance (which equally good plan happened to be lucky), not structure.
- **Even knowing the mode would add little.** The best strategy per mode differs: changed `split/none/mixed` .0106;
  stable `all/safe/mixed` .0063; revert `consolidated/safe/model` .0071 (`fixed_choice.txt`). But the mode-oracle
  mean (.0080) is only .0005 below the fixed strategy's (.0085).
- **What works is choosing one strategy from practice.** Every fold picks `split/none/mixed` (split memory, no
  passive data, direct fallback). Leave-one-set-out:
  - against the default view (`all/safe/model`): +.0022 [.0006, .0038];
  - against G67d's candidate (`split/safe/mixed`): +.0010 [−.0004, .0024];
  - per set it loses slightly on onlinerisk, lithium and asia (−.0003 to −.0015), and gains on lab, inverters and
    alarm.
  - Its advantage comes from changed worlds: there, passive data from before the change mislead, and dropping them
    helps (.0106 against .0145 with `safe`).

## Decision point
- **No pre-registration and no held-out run were made.** The stated rule was to stop if a real chooser recovered
  little of the gap, and it recovers none of it.
- **The code:** `CausalLayer.view` is kept, opt-in and tested. `StrategySelector.predict` computes each column's mean
  once instead of per element (identical results; the analysis was quadratic before).

## The owner's decision (2026-12-18)
"a": 0.6.8 is recorded as not reached (no gate run) and stays open. `CausalLayer.view` stays opt-in.

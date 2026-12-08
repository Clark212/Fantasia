# 0.6.5 Integrated Stage 6 Learner: reached (gate G65 passed, 28 of 28; sachs external)

- **Date:** 2026-12-07.
- **The owner:** "Accept, go to 0.6.5"; for 0.6.5, "Integrated stack". The six mandatory generalization gates apply.
- **Pre-registration:** `benchmarks/preregistration/integrated_study.md` (commit 8c84fa6, before any held-out world
  existed).
- **Battery:** `benchmarks/integrated_battery.py`.
- **Analysis:** `benchmarks/integrated_analyze.py`.
- **Records:** `benchmarks/results/integrated/` (`development/`, `heldout_sachs/` with `gate.json`, `heldout_lab/`).

## The question
Does ASM's engine (`ASMEngine`), with the Stage 6 abilities on together, learn new systems from few records better than
its current defaults? Two conditions make this harder than a battery-built layer: knowledge must survive restarts, and
the systems and conditions are unfamiliar.

## What changed in ASM
- **Engine options (opt-in):**
  - `ASMConfig.causal_multi_prior` puts 0.6.3's `MultiPopulationPrior(passive_guard=True)` in the engine.
    `new_causal_system` records each finished system into it.
  - Causal memory saves it under `"multi"` and restores it when the engine reopens.
  - `causal_design_priority` passes 0.6.2's priority to the engine's layer.
- **A fix** in `CausalLayer._borrowing`: the default binary `PopulationPrior` crashed on multi-valued data. It now
  declines to pool values beyond 0 and 1. Regression test: `test_engine_defaults_survive_multi_valued_data`.
- No default changed.

## The battery
- **Earlier systems:** per arm, the engine learns 10 earlier systems of a population (0.6.3's: tables mixed with random
  ones, tight .15, loose .4). It is closed and reopened after each one.
- **New systems:** a copy of the reopened engine learns each new system from 100 passive and 40 or 80 design records,
  under 0.6.1's four conditions (passive same or shifted; tools perfect or off-target).
- **Kinds:** related, changed (one variable redrawn) and foreign (every table redrawn).
- **Arms:**
  - integrated: `causal_multi_prior`, `causal_design_priority='value'`, and the defaults (memory, safe passive data);
  - default: today's `ASMConfig`;
  - no_memory: integrated with `causal_memory=False`.

## Held-out result (40 populations per spread on each set)
Mean default − integrated (positive = integrated better), with the 95% interval:

| | sachs tight | sachs loose | lab tight | lab loose |
|---|---|---|---|---|
| related tv | .0063 [.0047, .0080] | .0047 [.0030, .0065] | .0097 [.0073, .0122] | .0060 [.0040, .0082] |
| related regret | .0146 [.0071, .0230] | .0150 [.0080, .0229] | .0224 [.0096, .0380] | .0228 [.0099, .0374] |
| changed tv | .0058 [.0036, .0081] | .0042 [.0025, .0061] | .0055 [.0031, .0081] | .0036 [.0010, .0063] |
| foreign tv | −.0018 [−.0038, −.0005] | −.0023 [−.0038, −.0009] | −.0016 [−.0034, −.0002] | −.0022 [−.0041, −.0005] |

- **Every condition gains** (I6), on sachs by .005-.006 and on lab by .007-.010.
- **In plain numbers:** on sachs, related-system error falls from .119 to .113 (tight) and .103 to .098 (loose).
  Regret falls from .107 to .093 and .087 to .072.
- **G65:** 14 of 14 on sachs and 14 of 14 on lab. **0.6.5 is reached** (external replication on sachs).

## What the result does and does not show
- **The gain is the prior from past systems, carried across restarts in memory.** no_memory equals default in all
  1,920 cases per set, as in development (3,600 cases). The 0.6.2 value priority never changed a design at these
  budgets: it starts only once every variable has 10 design records as a target. The run gives it no credit.
- **Foreign systems pay a small, consistent cost.** It is .002 on average, inside the .02 margin, but its interval is
  below 0 on every set. The engine borrowed in 89-92% of foreign cases. With 100 passive and 40-80 design records,
  the guards cannot tell a foreign system from a related one per variable. The cost stays small because the precision
  weighting leans on the system's own data where it is informative.
- **The effects are modest.** About 5% of the error and 15-25% of the regret.
- **sachs is small.** It has 11 variables, so 80 populations cover 16 distinct observed sets. The systems drawn from
  them differ. Its graph was seen in CAP3's check and its real data in EXT4. No world had been cut from its tables.
- **Lab worlds and expert-network tables only:** no real interventional data.

## Development (before the pre-registration)
- **Sets:** lab, alarm, water, pigs and munin; bases 100-114 per spread.
- **Related tv:** gains on every set, with lower bounds above 0 on 8 of 10.
- **Foreign tv:** worst −.004 mean, lower bound −.007.
- **The gate's dry run** (alarm as "external"): 27 of 28. Lab loose regret had a lower bound of 0.0 on 15 populations;
  on 40 held-out populations it is .0099.

## Regression
- **Commands:** `cd asm_alpha8 && python3 -m pytest -q tests/test_alpha8_*.py`; 685 passed, 3 skipped (20 min).

## Next
- 0.6.6 (0.6.5-0.6.8 validate generalization across increasingly complex learning capabilities). The scope is the
  owner's call.
- **Candidates:**
  - a guard that refuses foreign systems at few records (the remaining cost);
  - a priority that acts at small budgets;
  - the open 0.6.1, 0.6.2 and 0.6.4.

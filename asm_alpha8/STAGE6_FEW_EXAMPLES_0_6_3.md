# 0.6.3 Learning From Few Examples: a prior from past systems (2026-12-02)

**Gate G63 passed (28 of 28) on win95pts (external) and fresh lab worlds, so 0.6.3 is reached.** It is the first
Stage 6 milestone whose gate includes an external network, and it carries the owner's six generalization axes.
- **Related systems:** with 100 passive and 40-80 design records, ASM borrows what 10 earlier related systems taught.
  Query error falls by .006-.022 and plan regret by .034-.093, in every condition (clean, shifted passive data,
  off-target tools, both).
- **Changed systems** (one variable redrawn) also gain (.004-.015).
- **Foreign systems:** the guards keep the cost within .006 of learning alone. Borrowing without guards would cost up
  to .033.

## Objective
- **The owner (2026-12-02):** "a" (0.6.2 left open; go to 0.6.3), then "Prior from past systems".
- **The six mandatory generalization gates** apply.

## Implementation (pre-registration `benchmarks/preregistration/few_examples_study.md`, commit b77a37b)
- **`asm/meta_learning.py` `MultiPopulationPrior`:** a consensus graph, and random-effects pooled distributions per
  mechanism cell, for variables with any number of values.
- **Its guards (`misfit`):**
  - a record-level surprise z-test on the system's design records, which works with one record per cell;
  - `passive_guard`: a random-effects chi-square on each variable's passive frequencies.
  - Bonferroni, at .01.
- **`CausalLayer.mechanism_dist`:** combines the system's own estimate (`_own_dist`, with its variance) with the pooled
  cell by precision. Without a multi-level prior nothing changes, and CAP1 records reproduce.
- **Development** (lab and eight seen networks; `results/few_examples/development/`):
  - The first guard (chi-square per cell, n ≥ 2) let foreign systems borrow in 65-97% of cases. With few examples
    most cells hold one record.
  - A passive guard without the between-system variance cut related gains.
  - The adopted version protects foreign systems and keeps most related gains.
- **Battery:** `benchmarks/few_examples.py`. Analysis: `few_examples_analyze.py`. Test in
  `tests/test_alpha8_meta_learning.py`.

## Results (`benchmarks/results/few_examples/heldout_*`, `heldout_win95pts/gate.json`; 40 populations per spread per set, 8 conditions × budgets each)
| set, spread | related: own → meta | changed: own → meta | foreign: own / meta / unguarded |
|---|---|---|---|
| win95pts tight | .140 → **.126** | .127 → **.119** | .101 / .107 / .136 |
| win95pts loose | .102 → **.097** | .102 → **.097** | .101 / .106 / .112 |
| lab tight | .135 → **.113** | .135 → **.120** | .132 / .137 / .169 |
| lab loose | .117 → **.105** | .119 → **.111** | .132 / .136 / .148 |

| criterion (own − meta unless stated) | win95pts | lab |
|---|---|---|
| Q1 related tv (tight / loose) | +.014 / +.006 | +.022 / +.012 |
| Q2 related regret | +.093 / +.043 | +.056 / +.034 |
| Q3 changed tv | +.008 / +.004 | +.015 / +.008 |
| Q4 foreign tv, above −.02 | −.006 / −.004 | −.005 / −.005 |
| Q5 foreign, unguarded − meta | +.029 / +.006 | +.033 / +.012 |
| Q6 related tv per condition (clean, off-target, shifted, both), above −.005 | +.015 / +.010 / +.008 / +.006 | +.020 / +.016 / +.018 / +.015 |

All 28 intervals lie on the passing side.

## The six generalization axes
| axis | evidence |
|---|---|
| structural | lab random graphs and win95pts's expert structure |
| environmental | shifted passive data, and two population spreads |
| intervention | off-target tools |
| compositional | shifted passive data with off-target tools |
| negative transfer | changed systems gain; foreign systems cost ≤ .006, against up to .033 unguarded |
| external replication | win95pts (not used by any multi-level or meta-learning step) |

## Limitations
- **Unguarded pooling beats the guarded prior on related systems** (e.g. lab tight .097 against .113). The guards pay
  for protection with some of the gain.
- **Foreign systems still cost a little** (.004-.006): with 40-80 records the guards cannot always tell.
- **Networks with little to learn gain about nothing** (andes, hepar2 in development).
- **Simulated populations:** related systems are table perturbations of one expert sub-network; real related systems
  may differ in structure.
- **The binary path's 0.6.0 prior is unchanged;** this one serves the multi-level path.

## Regressions
- **New class and opt-in use only.** CAP1 records reproduce.
- **Full suites after the run:** alpha-8 683 passed, 3 skipped; historical 470 passed, 1 skipped.

## Release decision
- **0.6.3 is reached,** and externally validated (win95pts). The version stays 0.4.0-alpha.7.9.
- **0.6.1 and 0.6.2 remain open.**

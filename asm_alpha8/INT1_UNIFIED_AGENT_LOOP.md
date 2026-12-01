# INT1: one agent loop connecting causal learning, memory, meta-learning and planning (2026-12-01)

**Gate INT1 passed (9 of 9) on 300 fresh lab populations.**
- **The loop:** through one `ASMEngine`, restarted after every system. It learns each system's causes, keeps that
  knowledge in the engine's own memory, turns earlier systems into a prior for the next one, and plans an intervention
  for a goal.
- **Effect on regret:** with memory and meta-learning, regret on a new system falls to about a fifth (tight
  populations) or a third (loose) of what it is without them.
- **Restoration:** exact after every restart.
- **Status:** lab-only, so no milestone changes.

## Objective
- **Item 4 of the owner's "1 to 4 in one go":** a unified cognitive architecture that connects causal reasoning,
  meta-learning, memory and planning.

## Implementation (pre-registration `benchmarks/preregistration/int1_agent_study.md`, commit 722d819)
- **`ASMConfig.causal_memory`** (opt-in): the engine saves the causal layer and the population prior in its memory with
  the snapshot (SQLite KV `causal_memory_v1`), and restores them when it opens.
  - `CausalLayer.state` / `from_state` replay the records, so restoration is exact.
  - `PopulationPrior.state` / `from_state` do the same for the population.
- **A defect found and fixed:** in 0.6.0's engine path, the population stored the engine's current layer, which
  borrows from the same population, so the next graph query recursed forever. `PopulationPrior.record` now keeps a
  detached copy. The battery's earlier systems never had a population, so lab results are unchanged.
- **Tests:** `tests/test_alpha8_causal_memory.py`, 3 tests: exact round trip, engine restart, off by default.
- **The loop:** `benchmarks/int1_agent.py`, everything through `ASMEngine`.
  - 10 earlier systems of a population, each learned from passive records and ASM's own designs, ended with
    `new_causal_system`, then a restart.
  - Then a new system with 100 passive and 40 design records, and a goal chosen by `plan_causal_intervention`.

## Results (held-out bases 3000-3149 per spread; `benchmarks/results/int1/heldout/summary.json`)
| spread | regret full | no_memory | no_meta | no_planning | mae full | no_memory |
|---|---|---|---|---|---|---|
| tight (150) | **.019** | .126 | .126 | .141 | **.047** | .073 |
| loose (150) | **.036** | .118 | .118 | .130 | **.053** | .066 |

- **Paired differences, arm − full** (95% bootstrap intervals), all above 0:
  - tight: regret against no_memory +.108 [.080, .137], against no_planning +.122 [.093, .153]; mae +.026 [.023, .029];
  - loose: regret +.082 [.057, .109] and +.094 [.067, .124]; mae +.013 [.010, .016].
- **Restoration:** exact in all 300 populations.
- **no_meta equals no_memory:** across systems, memory pays off through the population prior, as development showed.

## Regression
`python3 -m pytest -q tests/test_alpha8_*.py` after the run: 672 passed, 3 skipped (+4 new tests in the 1-4 run).

## Release decision
- **No roadmap milestone changes:** lab populations, and integration has no numbered milestone.
- **The options stay opt-in:** `causal_memory`, `causal_meta_learning`, `causal_meta_passive_bias`.

## Limitations
- **Lab populations only:** the external networks were not run through the loop.
- **One goal per population; one agent type.** Language, procedures and the engine's other systems are not part of the
  loop.
- **Memory stores whole records,** so it grows with experience.

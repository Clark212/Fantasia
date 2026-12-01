# INT1 pre-registration: one agent loop connecting causal learning, memory, meta-learning and planning

Written and committed to git before the held-out populations below were generated.
- **Item 4 of the owner's "1 to 4 in one go" (2026-12-01):** a unified cognitive architecture.

## The integration (opt-in; defaults unchanged)
- **Memory** (`ASMConfig.causal_memory`): the causal layer and the population prior are saved in the engine's own
  memory (SQLite, with the snapshot) and restored when the engine opens.
  - `CausalLayer.state` / `from_state` replay the records, so restoration is exact.
  - `PopulationPrior.state` / `from_state` do the same for the population.
- **A defect fixed:** `PopulationPrior.record` now keeps a detached copy of a layer that itself borrows from the
  population. The engine's current layer does; before this fix, the next graph query recursed forever (0.6.0's engine
  path, not its battery).
- **Tests:** `tests/test_alpha8_causal_memory.py`, 3 tests: exact round trip, engine restart, off by default.
- **The loop** (`benchmarks/int1_agent.py`, all through `ASMEngine`), for a population of related systems (0.6.0's
  generator):
  - 10 earlier systems, each learned from passive records and ASM's own designs. Each is ended with
    `new_causal_system`, and the process is restarted (the engine closed and reopened) after every one.
  - Then a new system with a small budget (100 passive, 40 design records) and a goal: make y = 1 as likely as possible
    with one intervention, chosen by `plan_causal_intervention`.

## Arms
- full: memory, meta-learning with the passive bias, and planning;
- no_memory: nothing kept across restarts;
- no_meta: memory, no population prior;
- no_planning: full, but a random intervention.
- **Scores:**
  - regret: the best action's true P(y = 1) minus the chosen one's;
  - mae_single: 0.5.5's queries on the new system;
  - whether the restored engine answers exactly as before each restart.

## Development (seen populations 0-29 per spread)
| spread | regret full / no_memory / no_meta / no_planning | mae full / no_memory |
|---|---|---|
| tight | .022 / .165 / .165 / .161 | .045 / .071 |
| loose | .076 / .141 / .141 / .130 | .051 / .062 |

- **Restoration:** exact in every population.
- **no_meta equals no_memory here:** across systems, memory matters through the population prior. These ablations are
  not independent.

## Held-out (generated only after this commit)
- **Populations:** bases 3000-3149 for each spread (150 tight, 150 loose), with 10 earlier systems.
- **Run:** `python benchmarks/int1_agent.py <out> --populations=a:b --spread=tight|loose`, in shards. Nothing is
  dropped or re-run.

## Gate INT1 (all nine)
Differences are arm − full, paired over populations, with 95% bootstrap intervals (10,000 resamples, seed 0).
- **I1-I3, per spread:** the regret interval lies above 0 against each of no_memory, no_meta and no_planning
  (6 criteria).
- **I4, per spread:** the mae_single interval against no_memory lies above 0 (2 criteria).
- **I5:** the full arm's restored engine answers exactly as before, in every population (1 criterion).

## What a pass means
- **Evidence that the parts work together through one engine.** In lab populations the restart-persistent memory is
  what lets meta-learning and planning pay off.
- **No roadmap milestone changes:** this is lab-only. It is not external, and there is no numbered milestone for
  integration.

## Limitations, stated in advance
- **Lab populations only.**
- **One goal per population.**
- **Memory stores whole records,** so it grows with experience.
- **One agent type:** a causal-planning agent. Language, procedures and the other engine systems are not part of
  this loop.

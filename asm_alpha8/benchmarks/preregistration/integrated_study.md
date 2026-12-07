# 0.6.5 pre-registration: the integrated Stage 6 learner (ASM's engine, abilities together)

Written and committed to git before any multi-level world of sachs or any lab base 9000-9039 was cut or run.
- **The owner (2026-12-07):** "Accept, go to 0.6.5"; for 0.6.5, "Integrated stack". The six mandatory generalization
  gates apply.

## The capability
ASM's engine (`ASMEngine`), not a battery-built layer, learns new systems with the Stage 6 abilities together:
- 0.6.3's prior from past systems (`ASMConfig.causal_multi_prior=True`: `MultiPopulationPrior(passive_guard=True)` in
  the engine, recorded by `new_causal_system`);
- causal memory across restarts (`causal_memory`, a default since EXT5): the prior is saved under `"multi"` and
  restored when the engine reopens;
- CAP2's safe passive data (a default);
- 0.6.2's experiment priorities (`causal_design_priority='value'`).
- **A fix made in development** (`CausalLayer._borrowing`): the default binary `PopulationPrior` crashed on
  multi-valued data; it now declines to pool values beyond 0 and 1. Test:
  `test_engine_defaults_survive_multi_valued_data`.

## The battery (`benchmarks/integrated_battery.py`; PYTHONHASHSEED=0)
- **Populations:** 0.6.3's (a base multi-level world; tables mixed with random ones, tight .15, loose .4).
- **Per arm:** the engine learns 10 earlier systems (1000 passive, 400 design records each) and is closed and reopened
  after each, so only what survives in memory carries over. A copy of it then learns a new system with 100 passive and
  40 or 80 design records under 0.6.1's four conditions (passive same or shifted; tools perfect or off-target).
- **Kinds of new system:** related, changed (one variable redrawn), foreign (every table redrawn).
- **Arms:** integrated (the abilities above), default (today's `ASMConfig`), no_memory (integrated with
  `causal_memory=False`).
- **Scores:** tv over the clean do-queries and plan regret, through the engine's own model.
- **Analysis:** `benchmarks/integrated_analyze.py`.

## Development (`results/integrated/development/`; lab, alarm, water, pigs, munin bases 100-114, both spreads)
Means of default − integrated (lower 95% bound in brackets):
- **Related tv:** .003-.018 on every set; the lower bound is above 0 on 8 of 10 (pigs loose 0.0, water loose −.0005).
- **Related regret:** .012-.100; lower bound ≥ 0 on all.
- **Changed tv:** .000 to .010; lower bounds from −.003.
- **Foreign tv:** −.004 to .000; worst lower bound −.007 (munin loose).
- **Two findings that change what is claimed:**
  - no_memory equals default in all 3,600 cases: the value priority never changed a design at these budgets (every
    variable must first have 10 design records). The gain comes from the prior and its survival in memory. The value
    priority stays in the arm, as the owner's integrated stack, but it is not credited.
  - The engine borrowed in 80-100% of foreign cases (some variables pass the guards with few records). The cost stays
    small (above).
- **A dry run of the gate below** with alarm as "external" and lab: 27 of 28. The miss is lab loose regret (lower bound
  0.0 on 15 populations), the pre-named risk.

## Held-out (generated only after this commit)
- **External: sachs** (bnlearn `sachs.bif`, 11 variables, 3 states each; `--max-states=6`), bases 0-39 per spread.
  - **Disclosure:** EXT4 used Sachs et al.'s real measurements, and CAP3's check used the network's graph. No world
    has been cut from its tables, and no Stage 6 work has used it.
  - It is the only unused bnlearn network that yields multi-level worlds: barley, mildew, pathfinder and diabetes have
    too few variables with 2-6 states (checked on their structure only).
  - With 11 variables, many bases repeat a world; the systems drawn from them differ.
- **Lab family:** bases 9000-9039 per spread.

## Gate G65 (all 28; for sachs and for lab)
Differences are default (or no_memory) − integrated, paired over populations. Each population is averaged over its
conditions and budgets. Intervals are 95% bootstrap (10,000 resamples, seed 0).
- **Per spread (tight, loose):**
  - I1: related tv, above 0;
  - I2: related regret, above 0;
  - I3: changed tv, above −.01;
  - I4: foreign tv, above −.02 (negative-transfer protection);
  - I5: related tv against no_memory, above 0 (the gain survives restarts only through memory).
- **I6 (4 conditions, both spreads together):** related tv per condition, above −.005.
- **The six axes:**
  - structural: lab and an expert graph;
  - environmental: shifted passive data, and population spreads;
  - intervention: off-target tools;
  - compositional: both together;
  - negative transfer: changed and foreign systems;
  - external replication: sachs.
- **What a pass means:** 0.6.5 is reached. A failure stops the run for the owner.

# 0.6.3 pre-registration: Learning From Few Examples (a prior from past systems, any number of values)

Written and committed to git before any multi-level world of win95pts or any lab base 7000-7039 was cut or run.
- **The owner (2026-12-02):**
  - "a": 0.6.2 is not reached and left open; go on to 0.6.3.
  - For 0.6.3, "Prior from past systems".
  - The six mandatory generalization gates apply.

## The capability
- **`asm/meta_learning.py` `MultiPopulationPrior`:** 0.6.0's population prior for variables with any number of
  values.
  - From earlier related systems it learns a consensus graph and, per mechanism cell, the random-effects pooled
    distribution of the variable's values.
- **The guards** (`misfit`) decide whether a variable, or the whole system, may borrow:
  - **design records:** each record's surprise under the pooled cell distribution, against its expectation (one-sided
    z). This works with one record per cell, which the first version's chi-square per cell (n ≥ 2) could not do with
    few examples.
  - **passive records (`passive_guard=True`):** a chi-square of the variable's passive frequencies against the earlier
    systems' pooled passive distribution, with the between-system variance allowed for.
  - Per variable: Bonferroni over the two tests and over variables, at .01. Per system: z over the variables kept.
- **`CausalLayer.mechanism_dist`:** the system's own estimate (`_own_dist`, with its variance), combined by precision
  with the pooled cell when the system and the variable belong. `causal_graph` borrows the consensus edges as 0.6.0
  does.
- **Test:** `test_multi_population_prior_lends_to_related_systems_and_refuses_foreign_ones`.

## The battery (`benchmarks/few_examples.py`; PYTHONHASHSEED=0)
- **Populations:** a base multi-level world, with systems whose tables are mixed with random ones (tight .15,
  loose .4).
- **Earlier systems:** 10, each learned with the full budget.
- **New systems:** 100 passive and 40 or 80 design records, under 0.6.1's four conditions.
- **Kinds of new system:**
  - related;
  - changed: one variable redrawn;
  - foreign: every table redrawn, so the population's knowledge is harmful.
- **Arms:** own (no prior), meta (guards, passive guard on), pooled (no guards).
- **Scores:** tv and plan regret.
- **Analysis:** `benchmarks/few_examples_analyze.py`.

## Development (`results/few_examples/development/`; lab, alarm, water, pigs, hailfinder bases 100-119; child, munin, hepar2, andes 300-319; both spreads)
- **Related systems:**
  - tv gains .009-.038 and regret gains .04-.12 on lab, alarm, water, pigs, hailfinder and munin;
  - small on child and andes; none on hepar2 (little headroom, as in 0.6.2).
  - Every condition gains on every set (hepar2 level).
- **Changed systems:** gains of .005-.021, except andes and hepar2 (level).
- **Foreign systems:** within .011 of learning alone; the worst lower bound is −.019 (alarm, loose). Unguarded
  pooling is much worse (up to .12), so the guards matter.
- **Guard variants tried** (`development/guard_variants/`):
  - the chi-square per cell: foreign systems borrowed in 65-97%;
  - the record-level z alone: about the same;
  - alpha .05: about the same;
  - a passive guard without the between-system variance: protected foreign systems but cut related gains (alarm
    tight .174 against .131).
  - The adopted version keeps most related gains and protects foreign systems.
- **The cost:** under a passive shift, tight populations borrow less (the passive guard rejects), so their gains are
  smaller.
- **A dry run of the gate below** with alarm as the "external" set and lab: see the commit message.

## Held-out (generated only after this commit)
- **External: win95pts** (bnlearn; `--max-states=6`), bases 0-39 for each spread. win95pts's binary part was used by
  EXT1 (development); no multi-level or meta-learning work has used it.
- **Lab family:** bases 7000-7039 for each spread.

## Gate G63 (all 28; for win95pts and for lab)
Differences are own (or pooled) − meta, paired over populations, each averaged over its conditions and budgets, with
95% bootstrap intervals (10,000 resamples, seed 0).
- **Per spread (tight, loose):**
  - Q1: related tv, above 0;
  - Q2: related regret, above 0;
  - Q3: changed tv, above 0;
  - Q4: foreign tv, above −.02 (negative-transfer protection);
  - Q5: foreign tv against unguarded pooling, above 0 (the guards work).
- **Q6 (4 conditions, both spreads together):** related tv per condition, above −.005.
- **The six axes:**
  - structural: lab and expert graphs;
  - environmental: shifted passive data, and population spreads;
  - intervention: off-target tools;
  - compositional: both together;
  - negative transfer: changed and foreign systems;
  - external replication: win95pts.
- **What a pass means:** 0.6.3 is reached.

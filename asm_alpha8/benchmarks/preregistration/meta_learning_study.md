# 0.6.0 Meta-Learning Foundation (G60) pre-registration: a prior learned from related systems

Written and committed to git before any of the held-out populations below was generated or run.
- **The owner's decisions (2026-11-30):**
  - after G49c failed: "Leave open, go to 0.6.0";
  - for 0.6.0's first ability: "Learned priors". ASM records the tasks it has learned and builds a prior from them. It
    uses that prior to learn a new task of the same kind from fewer examples, and must not be hurt when the new task is
    different.
- **If G60 passes:** roadmap milestone 0.6.0 is marked reached (`promoted_in_progress`), like 0.5.0-0.5.9.
  `asm.__version__` stays 0.4.0-alpha.7.9.
- **If it fails:** nothing is promoted, and the result is reported for the owner's decision.
- Anything not listed here is exploratory.

## How the design was reached (development only, seen data; records kept)
1. **A prior over mechanism cell probabilities, across unrelated worlds of one family** (rejected;
   `benchmarks/results/meta_learning/development_mechanism_prior/`). Even the true prior lowers mechanism error by at
   most .008. The guard let a wrong family's prior through at small budgets.
2. **A prior over effect sizes, for direct-cause decisions** (rejected; `development_effect_prior/`). The learned
   prior, a wrong family's and the true one give nearly the same results. The only gain came from testing with fewer
   records.
3. **This design: a population prior over related systems.** Related systems share their variables and causal
   structure, while their mechanisms differ. Here what earlier tasks learned can carry over, and how much it should is
   itself learnable.

## The method (`asm/meta_learning.py` `PopulationPrior`; `CausalLayer(population=...)`; opt-in)
- **Learned from the earlier systems' own records** (never the truth):
  - the consensus graph: the edges found in at least half of them;
  - per mechanism cell P(v = 1 | do(parents = c)): the population mean and the between-system variance tau^2, by
    random-effects meta-analysis (DerSimonian-Laird) of their design frequencies.
- **A new system:**
  - adds the consensus edges that its own designs do not reject;
  - combines each mechanism estimate with the population's by precision. The population counts with variance
    tau^2 + the variance of its mean. The system's own variance is the fitted estimate's (fused: design and passive
    parts).
- **Guards,** at level .01:
  - variable: per variable, a chi-square of its own design cells (grouped by the consensus graph) against the
    population's, Bonferroni over the variables. A rejected variable keeps its own estimate and borrows no edges;
  - system: a chi-square over the cells of the variables that were not rejected, plus their passive frequencies
    (each P(v = 1) and each pair's P(a = b), pooled across systems the same way). A rejected system borrows nothing.
- **Engine:** `ASMConfig.causal_meta_learning` (default off). `ASMEngine.new_causal_system(variables)` records the
  finished system and starts a new one that uses the population.
- **Tests:** `tests/test_alpha8_meta_learning.py`, 5 tests.
- **Default off:** behaviour is unchanged. Three committed 0.5.9 held-out worlds were re-run and are identical.

## The battery (`benchmarks/meta_learning.py`; analysis `benchmarks/meta_learning_analyze.py --gate`)
- **A population** is a base world of 0.5.0's generator. Each system adds normal noise to every causal weight and bias
  of the base: standard deviation .3 (tight) or 1.0 (loose).
- **Earlier systems:** ASM learns 20 systems with the standard budget, then records them. The budget is 1000 passive
  and 400 design records, with the Stage 5 stack: balanced designs, stratified and interaction tests, fused mechanisms.
- **New systems:**
  - related: another system;
  - changed: a system with one variable's mechanism redrawn from the generator;
  - foreign: a system of the next base world with the same variable names.
- **New-system budgets:** (passive, design) = (100, 40), (200, 80), (400, 160) small; (1000, 400) large.
- **Arms on the same data:**
  - own (no prior);
  - single (0.5.6's transfer from the last earlier system);
  - pooled (complete pooling, no spread, no guard);
  - meta;
  - meta_unguarded.
- **Score:** mae_single, 0.5.5's intervention queries (every ordered pair, both values) through the learned world
  model, against the exact truth. mech_error, F1 and false claims are reported, not gated.

## Development (seen populations 0-9 per spread; `benchmarks/results/meta_learning/development/`)
mae_single by arm (budget = design records):

| spread, kind | budget | own | single | pooled | meta | unguarded |
|---|---|---|---|---|---|---|
| tight related | 40 | .074 | .055 | .052 | .051 | .051 |
| tight related | 160 | .060 | .048 | .039 | .040 | .037 |
| tight related | 400 | .028 | .027 | .030 | .024 | .024 |
| loose related | 40 | .062 | .063 | .084 | .058 | .062 |
| loose related | 160 | .048 | .044 | .061 | .036 | .039 |
| loose related | 400 | .023 | .024 | .046 | .022 | .022 |
| tight foreign | 40 | .070 | .078 | .110 | .070 | .108 |
| loose foreign | 40 | .066 | .079 | .135 | .081 | .118 |
| loose changed | 40 | .074 | .069 | .097 | .078 | .082 |

- **Weak spots seen in development:**
  - in loose populations a foreign system can pass the guard: 3 of 10 at 40 records, costing +.015;
  - a changed variable often makes the whole system fail the guard, giving up the gain on the others.
- **Not tuned:** a guard level of .05 was tried once, and .01 was kept. It helped loose foreign systems a little and cost
  tight related ones.
- **Gate check on the seen populations:** 42 of 49. The 7 misses are intervals that 10 populations cannot narrow; every
  mean is on the passing side. This set the held-out size below.

## Held-out populations (generated only after this commit)
- **Bases:** 1000-1299 for each spread (300 tight, 300 loose).
- **Seeds:**
  - earlier systems: base*1000 + i;
  - new systems: `system(base, 800)`; the changed system is `changed(base, 900)`; the foreign system uses
    `foreign_base(base)`.
- **Run:** `python benchmarks/meta_learning.py <out> --populations=a:b --spread=tight|loose`, in shards, at the default
  guard level .01. Nothing is dropped or re-run with other settings.
- **Analysis:** `python benchmarks/meta_learning_analyze.py <files> --gate --json=<out>`.

## Gate G60 (all 49 must hold)
Differences are meta − arm in mae_single, paired over populations, with 95% bootstrap intervals (10,000 resamples,
seed 0). Small budgets are 40, 80 and 160 design records; the large one is 400.

**A. Learns faster** (6): in related systems, at each small budget and spread, the interval of meta − own lies below 0.

**B. Beats the alternatives** (15), in related systems at the small budgets:
- B1 (6): meta − single, interval below 0, at each budget and spread;
- B2 (6): meta − pooled, mean ≤ .005, at each budget and spread;
- B3 (3): in loose populations, meta − pooled, interval below 0.

**C. No harm with ample data** (2): in related systems at the large budget, meta − own mean ≤ .002, per spread.

**D. Protection** (26):
- D1 (8): foreign systems, meta − own mean ≤ .02 at every budget and spread;
- D2 (8): foreign systems, meta − meta_unguarded interval below 0 at every budget and spread (the guard helps);
- D3 (8): changed systems, meta − own mean ≤ .01 at every budget and spread;
- D4 (2): changed systems at the large budget, meta − meta_unguarded interval below 0, per spread.

## Reported whatever the outcome
Every arm, kind, budget and spread:
- mae_single, mech_error, F1 and false claims;
- how often meta borrowed;
- the worst populations.

## Limitations, stated in advance
- **A lab battery.** The populations, the method and the gate come from the same author.
- **Related systems share their graph.** Populations whose structure varies are not tested.
- **The population's knowledge is in memory,** not in the engine's snapshot. The earlier systems' layers are kept
  whole, so memory grows with the number of systems.
- **Learned spread, not learned structure:** what transfers is the consensus graph and the cell means and variances.
  Analogical mapping between systems with different variables is not part of this step.
- **mech_error is not gated.** In development, meta's mechanism error was higher than own's in loose populations at
  the large budget (.042 vs .037), while its intervention queries were better.

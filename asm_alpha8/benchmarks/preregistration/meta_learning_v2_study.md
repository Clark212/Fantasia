# 0.6.0 Meta-Learning Foundation, second attempt (G60b) pre-registration: the learned passive bias

Written and committed to git before any of the held-out populations below was generated or run.
- **The owner's decision (2026-11-30)** after G60 failed 47 of 49 (`STAGE6_META_LEARNING_0_6_0.md`): "Option 2: second
  0.6.0 attempt".
- **If G60b passes:** roadmap milestone 0.6.0 is marked reached (`promoted_in_progress`). `asm.__version__` stays
  0.4.0-alpha.7.9.
- **If it fails:** nothing is promoted, and the result is reported for the owner.
- Anything not listed here is exploratory.

## The defect G60 found
- Loose populations at 40 design records: meta was level with learning alone (−.0007) and with single transfer.
- **The diagnosis (exploratory, 60 seen loose populations):**
  - borrowing the consensus graph alone helped (.0668 vs own .0713);
  - adding the population's mechanisms undid it (.0706).
- **The cause:** with few design records, the new system cannot estimate how biased its passive frequencies are. The
  fused mechanism (0.5.4) then falls back to a fixed squared bias of .25 and distrusts its passive data. The population's
  mechanisms, blurry when systems differ widely, take over.

## The fix (`PopulationPrior(bias_prior=True)`; `ASMConfig.causal_meta_passive_bias`; opt-in, default off)
- **What the population learns:** per variable and parent set, the squared bias of each earlier system's passive
  frequencies against its designs. It pools their per-configuration gaps, the same quantity 0.5.4 estimates within one
  system.
- **How a new system uses it:**
  - the learned value counts as one gap per parent configuration, next to the system's own gaps;
  - a variable never yet a design target gets a fused estimate from its passive data with that bias, instead of its
    plain marginal.
- **When it applies:** only where the system belongs to the population and the variable is not rejected (G60's
  guards, unchanged).
- **Tests:** `tests/test_alpha8_meta_learning.py::test_the_learned_passive_bias_lets_a_new_system_trust_its_passive_data`.
- **Default off:** G60's prior and every Stage 5 path are unchanged. The ASM arms of committed 0.5.9 held-out worlds
  re-run identically.
- **A pre-existing quirk, unrelated to the fix:** the PC baseline (`passive_model`) depends on Python's hash seed.

## The battery (`benchmarks/meta_learning.py`, as for G60, plus one arm)
- **Changed arms:**
  - `meta` now carries the learned passive bias;
  - `meta_unguarded` is the same, without guards;
  - `meta_g60` (new) is G60's prior.
- Everything else as in G60: populations, spreads, kinds, budgets, arms own, single and pooled, and the scores.

## Development (seen populations: G60's 600, bases 1000-1299; `benchmarks/results/meta_learning/development_v2/`)
mae_single:

| spread, kind | budget | own | single | pooled | meta | meta_g60 |
|---|---|---|---|---|---|---|
| tight related | 40 | .0718 | .0559 | .0496 | .0480 | .0504 |
| tight related | 160 | .0499 | .0373 | .0342 | .0321 | .0322 |
| tight related | 400 | .0274 | .0261 | .0269 | .0236 | .0236 |
| loose related | 40 | .0656 | .0663 | .0802 | .0524 | .0649 |
| loose related | 80 | .0556 | .0532 | .0696 | .0423 | .0494 |
| loose related | 400 | .0246 | .0253 | .0465 | .0235 | .0232 |
| loose foreign | 40 | .0641 | .0803 | .1245 | .0671 | .0695 |
| loose changed | 40 | .0651 | .0678 | .0844 | .0547 | .0646 |

The gate below, evaluated on these seen populations: 51 of 51.

## Held-out populations (generated only after this commit)
- **Bases:** 2000-2299 for each spread (300 tight, 300 loose).
- **Seeds:** as in G60.
- **Run:** `python benchmarks/meta_learning.py <out> --populations=a:b --spread=tight|loose`, in shards. Nothing is
  dropped or re-run.
- **Analysis:** `python benchmarks/meta_learning_analyze.py <files> --gate-v2 --json=<out>` (`gate_g60b`, committed
  with this file).

## Gate G60b (all 51 must hold)
- **G60's 49 criteria, unchanged** (`meta_learning_study.md`), with `meta` now carrying the learned passive bias:
  - A: beats own;
  - B1: beats single;
  - B2: within .005 of pooled;
  - B3: beats pooled in loose populations;
  - C: no harm at the large budget;
  - D1-D4: protection for foreign and changed systems.
- **E, the learned passive bias contributes (new):**
  - loose populations, related, 40 records: the interval of meta − meta_g60 lies below 0;
  - tight populations, related, 40 records: the mean of meta − meta_g60 is ≤ .002.

## Reported whatever the outcome
- every arm, kind, budget and spread;
- mech_error, F1 and false claims;
- how often meta borrowed;
- the G60 comparison.

## Limitations, stated in advance
- **A lab battery from one author.** The fix was developed on G60's held-out populations, now seen.
- **The learned bias is per variable name.** It assumes related systems share their confounding structure, as these
  populations do: same hidden causes, varying weights.
- **The other limitations of G60 still apply:** a shared graph, memory-only layers, no analogical mapping.

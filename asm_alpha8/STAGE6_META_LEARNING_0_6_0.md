# 0.6.0 Meta-Learning Foundation: a prior learned from related systems (2026-11-30)

**Gate G60 not passed (47 of 49 criteria). Milestone 0.6.0 is not marked reached, and the run stops for the owner's
decision.**
- ASM learns a population prior from earlier related systems, and it works in most conditions:
  - tight populations: a new system's intervention-query error falls by 30-35% at small budgets. It beats 0.5.6's
    single-source transfer and matches complete pooling;
  - loose populations: from 80 design records up it beats learning alone, single transfer and pooling.
- Foreign and changed systems are protected: the guards hold the cost within the margins and clearly below the
  unguarded prior's.
- **The two failed criteria are the same cell:** loose populations at the smallest budget (40 design records). There,
  meta is level with learning alone (−.0007, interval −.0026 to .0013) and with single transfer (−.0014, −.0035 to
  .0006).

## Objective
- **The owner's decisions (2026-11-30):** after G49c failed, "Leave open, go to 0.6.0"; for 0.6.0's first ability,
  "Learned priors".
- **The aim:** learn a new task of the same kind from fewer examples, without harm when the new task is different.

## Investigation and design (development only, seen data; all records kept)
1. **A prior over mechanism cell probabilities across unrelated worlds** (rejected;
   `benchmarks/results/meta_learning/development_mechanism_prior/`). Even the true prior lowers mechanism error by at
   most .008.
2. **A learned effect-size prior for direct-cause decisions** (rejected; `development_effect_prior/`).
   - The learned prior, a wrong family's and the true prior give nearly the same results.
   - The only gain came from testing with fewer records, at a cost in precision.
3. **A population prior over related systems** (this step; pre-registration
   `benchmarks/preregistration/meta_learning_study.md`, commit b0c9a46).

## Implementation
- **`asm/meta_learning.py` `PopulationPrior`**, learned from earlier systems' own records:
  - the consensus graph: edges found in at least half of them;
  - per mechanism cell: the population mean and the between-system variance, by random-effects meta-analysis
    (DerSimonian-Laird).
- **The guards,** at level .01:
  - variable: the variable's design cells against the population, Bonferroni over the variables;
  - system: the cells of the variables not rejected, plus passive frequencies.
- **`asm/causal_layer.py`:**
  - `CausalLayer(population=...)` adds consensus edges that the system's own designs do not reject. A variable the
    guard rejects borrows no edges.
  - Each mechanism estimate is combined with the population's by precision.
  - Fitted mechanisms now expose their variance (`predict.var`). Their values are unchanged.
- **Engine and config:** `ASMConfig.causal_meta_learning` (default off); `ASMEngine.new_causal_system(variables)`.
- **Battery:** `benchmarks/meta_learning.py`; analysis `benchmarks/meta_learning_analyze.py --gate`.

## Files modified
- **Library:** `asm/meta_learning.py` (new), `asm/causal_layer.py`, `asm/config.py`, `asm/engine.py`.
- **Tests:** `tests/test_alpha8_meta_learning.py` (new).
- **Benchmarks:** `benchmarks/meta_learning.py`, `benchmarks/meta_learning_analyze.py`, the pre-registration, and
  `benchmarks/results/meta_learning/` (development_*, development, heldout).
- **Records:** this report, `progress/`, `README.md`, `ROADMAP.md`, `CLAUDE.md`.

## Verification
- **Tests:**
  - `tests/test_alpha8_meta_learning.py`: 5 passed;
  - `tests/test_alpha8_causal*.py`: 19 passed;
  - the full regression is listed below.
- **Default off is unchanged:** three committed 0.5.9 held-out worlds (`causal_closure` seeds 92000-92002) were re-run
  and are identical.
- **Held-out run:**
  - 300 populations per spread (bases 1000-1299), 4 shards, at commit b0c9a46 (`heldout/environment.txt`);
  - nothing dropped or re-run;
  - `python3 benchmarks/meta_learning_analyze.py heldout/*.jsonl --gate --json=heldout/summary.json` (`gate.txt`).

## Results (held-out; mae_single, intervention-query error; budget = design records)
| spread, kind | budget | own | single | pooled | meta | unguarded | meta borrowed |
|---|---|---|---|---|---|---|---|
| tight related | 40 | .0718 | .0559 | .0496 | .0503 | .0491 | 284/300 |
| tight related | 80 | .0613 | .0458 | .0406 | .0404 | .0389 | 278 |
| tight related | 160 | .0499 | .0373 | .0341 | .0322 | .0313 | 283 |
| tight related | 400 | .0274 | .0261 | .0269 | .0236 | .0233 | 269 |
| loose related | 40 | .0656 | .0663 | .0802 | .0649 | .0654 | 279 |
| loose related | 80 | .0556 | .0532 | .0696 | .0494 | .0493 | 276 |
| loose related | 160 | .0439 | .0397 | .0578 | .0345 | .0338 | 274 |
| loose related | 400 | .0246 | .0253 | .0465 | .0232 | .0232 | 277 |
| tight foreign | 40 / 400 | .0709 / .0272 | .0817 / .0375 | .1071 / .0818 | .0709 / .0273 | .1025 / .0647 | 0 / 7 |
| loose foreign | 40 / 400 | .0641 / .0230 | .0803 / .0346 | .1245 / .0920 | .0695 / .0246 | .1013 / .0427 | 65 / 80 |
| tight changed | 40 / 400 | .0699 / .0277 | .0585 / .0269 | .0575 / .0350 | .0611 / .0259 | .0556 / .0290 | 135 / 155 |
| loose changed | 40 / 400 | .0651 / .0255 | .0678 / .0259 | .0844 / .0522 | .0646 / .0241 | .0677 / .0250 | 237 / 248 |

- **Gate G60:** 47 of 49.
  - A, beats own at small budgets: 5 of 6. Loose at 40 fails: −.0007 [−.0026, .0013].
  - B1, beats single transfer: 5 of 6. Loose at 40 fails: −.0014 [−.0035, .0006].
  - B2, B3, C, D1, D2, D3 and D4: all pass.
    - The largest foreign cost is loose at 40: +.0054, against a margin of .02. The unguarded prior costs .032 more.
    - Changed systems are never worse than own by more than .001.
- **Not gated:**
  - Edge F1 at small budgets: own finds almost nothing (0-.25); meta reaches .74-.80 with false claims at most .06 per
    system in related populations.
  - Mechanism error is lower in tight populations (.066 vs .173 at 40). In loose ones at 160-400 it is slightly higher
    than own's (.059 vs .058 and .041 vs .038).

## Why loose populations at 40 records fail (exploratory, not verified)
- With a spread of 1.0, as large as the causal weights themselves, the population's mechanisms vary nearly as much as
  the generator does.
- At 40 records, what transfers is mostly the consensus graph (F1 0 → .74), filled with population-mean mechanisms.
  That model predicts about as well as own's passive no-edge model; the unguarded prior is level too (.0654).
- From 80 records, own data sharpen the borrowed mechanisms, and meta's gain appears (−.006 to −.009).

## Regressions
- None. The new option is off by default, and the 0.5.9 worlds re-run identically.
- The full alpha-8 suite, `python3 -m pytest -q tests/test_alpha8_*.py`, run after the held-out run: 666 passed,
  3 skipped (before 0.6.0: 661 passed, 3 skipped; +5 new tests).

## Limitations
- A lab battery, with the method and the gate from the same author.
- Related systems share their graph; varying structure is not tested.
- The population's layers are kept in memory, not in the snapshot.
- Learned spread, not analogical mapping.

## Decision needed from the owner
1. **Keep 0.6.0 open and continue:** to 0.6.1 Learning Strategy Selection, or a second 0.6.0 attempt.
2. **A second attempt on fresh populations:**
   - for example, borrowing the graph only where the population agrees strongly;
   - or skipping the consensus mechanisms when tau^2 is as large as the effects.
   - It would be developed on these seen populations.
3. **Revisit the smallest budget in loose populations** as a criterion. That is the owner's call, and it would not turn
   G60 into a pass.

# 0.6.0 Meta-Learning Foundation, second attempt (G60b): reached (2026-11-30)

**Gate G60b passed on 600 fresh populations (51 of 51 criteria), so roadmap milestone 0.6.0 is reached.**
- ASM learns from earlier related systems how a new system's causes, mechanisms and passive-data bias are likely to
  look. It uses that to learn a new system from much less data, and borrows nothing from a system that is not
  related.
- `asm.__version__` stays 0.4.0-alpha.7.9.

## Objective
- **The owner's decisions (2026-11-30):**
  - after G49c: "Leave open, go to 0.6.0";
  - for 0.6.0: "Learned priors";
  - after G60 failed 47 of 49 (`STAGE6_META_LEARNING_0_6_0.md`): "Option 2: second 0.6.0 attempt".

## Investigation
- **G60's failure:** loose populations at 40 design records, where meta was level with learning alone.
- **The cause (diagnosed on seen populations):**
  - borrowing the consensus graph alone helped;
  - adding the population's mechanisms undid it.
- **Why:** with few designs, a new system cannot estimate how biased its passive data are. The fused mechanism then
  assumes a large fixed bias (.25), so the population's blurry mechanisms take over.

## Implementation (pre-registration `benchmarks/preregistration/meta_learning_v2_study.md`, commit 79c5258)
- **What the population learns:** `PopulationPrior(bias_prior=True)` (`ASMConfig.causal_meta_passive_bias`, opt-in) also
  learns, per variable and parent set, the squared bias of the earlier systems' passive frequencies against their
  designs.
  - `CausalLayer._fused(..., bias_prior)` counts it as one gap per parent configuration, next to the system's own.
  - A variable never yet a design target gets a fused estimate from its passive data, instead of its plain marginal.
- **When it applies:** only where G60's guards admit the system and the variable.
- **Battery:**
  - `meta` carries the fix;
  - `meta_g60` is G60's prior;
  - gate `gate_g60b` = G60's 49 criteria + 2 (E: the fix contributes).
- **Files:**
  - `asm/meta_learning.py`, `asm/causal_layer.py`, `asm/config.py`, `asm/engine.py`;
  - `tests/test_alpha8_meta_learning.py` (+1 test, 6 in all);
  - `benchmarks/meta_learning.py`, `benchmarks/meta_learning_analyze.py`;
  - records `benchmarks/results/meta_learning/development_v2/` and `heldout_v2/`.

## Verification
- **Tests:**
  - `tests/test_alpha8_meta_learning.py` and `tests/test_alpha8_causal*.py`: 25 passed;
  - the full alpha-8 suite: see Regressions.
- **Default off is unchanged:** the ASM arms of committed 0.5.9 held-out worlds re-run identically.
- **A pre-existing quirk, unrelated to 0.6.0:** the 0.5.9 PC baseline (`passive_model`) depends on Python's hash
  seed. World 93000 matches its record under hash seeds 1 and 3, but not 2.
- **Held-out run:**
  - 300 populations per spread (bases 2000-2299), 4 shards, commit 79c5258 (`heldout_v2/environment.txt`);
  - nothing dropped or re-run;
  - `python3 benchmarks/meta_learning_analyze.py heldout_v2/*.jsonl --gate-v2 --json=heldout_v2/summary.json`
    (`gate.txt`).

## Results (held-out; mae_single, intervention-query error; budget = design records)
| spread, kind | budget | own | single | pooled | meta | meta_g60 |
|---|---|---|---|---|---|---|
| tight related | 40 | .0710 | .0559 | .0500 | **.0488** | .0507 |
| tight related | 80 | .0598 | .0453 | .0404 | **.0383** | .0399 |
| tight related | 160 | .0478 | .0365 | .0334 | **.0311** | .0314 |
| tight related | 400 | .0269 | .0260 | .0274 | **.0240** | .0241 |
| loose related | 40 | .0654 | .0666 | .0821 | **.0523** | .0659 |
| loose related | 80 | .0560 | .0538 | .0710 | **.0418** | .0493 |
| loose related | 160 | .0444 | .0414 | .0599 | **.0346** | .0349 |
| loose related | 400 | .0250 | .0254 | .0489 | .0240 | .0236 |
| tight foreign | 40 / 400 | .0700 / .0268 | .0800 / .0370 | .1052 / .0793 | .0700 / .0269 | .0700 / .0269 |
| loose foreign | 40 / 400 | .0643 / .0244 | .0769 / .0352 | .1227 / .0919 | .0661 / .0261 | .0683 / .0257 |
| tight changed | 40 / 400 | .0683 / .0273 | .0561 / .0263 | .0558 / .0339 | .0594 / .0258 | .0603 / .0260 |
| loose changed | 40 / 400 | .0641 / .0245 | .0660 / .0254 | .0830 / .0514 | .0544 / .0241 | .0654 / .0240 |

**Gate G60b: 51 of 51.** Margins and intervals for the criteria:
- **A, faster than learning alone** (all 6): interval upper ends tight −.020 to −.015, loose −.012 to −.008.
- **B, the alternatives:**
  - B1, beats single transfer (6);
  - B2, within .005 of pooled; meta is in fact better in every cell (6);
  - B3, beats pooled in loose populations (3).
- **C, no harm at 400 records** (2): −.0029 tight, −.0010 loose.
- **D, protection** (26):
  - foreign systems at most +.0022 worse than own (margin .02); the unguarded prior is .02-.04 worse;
  - changed systems never worse than own;
  - at 400 records the guard beats the unguarded prior.
- **E, the learned bias contributes** (2):
  - loose related at 40: −.0135 [−.0151, −.0120] against G60's prior;
  - tight: −.0019.

**Not gated:**
- **Causal links found** at 40-80 records: own 0, meta .72-.77 F1, no false claims in related systems.
- **Mechanism error** at 40: .170 → .063 tight, .169 → .095 loose. At 160-400 in loose populations meta's is slightly
  higher (meta .057 vs own .057; .041 vs .037), while its query error is lower.

## Regressions
- None in ASM's behaviour: the new options are off by default, and the earlier runs' ASM arms reproduce.
- The full alpha-8 suite after the run (`python3 -m pytest -q tests/test_alpha8_*.py`): 667 passed, 3 skipped (+1 new test).

## Limitations
- A lab battery, with the populations, method and gate from one author. The fix was developed on G60's held-out
  populations, which were seen by then; G60b's populations are fresh.
- **The learned bias assumes shared confounding.** It is learned per variable name, so it assumes related systems share
  their confounding structure.
- **Structure and memory:** related systems share their graph; the population's layers live in memory, not in the
  snapshot.
- **Where meta still pays:** foreign systems in loose populations cost up to .0022. Learning alone still wins where a
  population is not truly related.
- **Nothing beyond this step:** analogical mapping across different variables and learning-strategy selection are later
  steps (0.6.1+).

## Next step
- 0.6.1 Learning Strategy Selection, which is the owner's call; the owner's planned run ended at 0.6.0.
- Open decisions:
  - whether `causal_meta_learning` / `causal_meta_passive_bias` should become defaults;
  - 0.4.9, which stays open.

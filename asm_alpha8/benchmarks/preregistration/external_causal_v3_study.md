# EXT3 pre-registration: a learned claim prior (per-claim false-claim control), tested on a third expert network (munin)

Written and committed to git before any world of munin was cut or run, and before the fresh lab worlds below exist.
- **The owner (2026-12-01):** "1 to 4 in one go", with "Record and continue" and "One focused step each". This is item 1:
  the real-network gaps.
- **The held-out network:** munin, committed before development (35cc8f6, `EXT3_HELDOUT_NETWORK.md`).

## The defect (EXT2)
- **0.5.0's Bonferroni test controls false claims per world, not per claim.** On link, where true effects are rare, 19-27%
  of claims were false.

## The method (`asm/meta_learning.py` `ClaimPrior`; `CausalLayer(claim_prior=...)`; opt-in)
- **What is learned:** from the intervention contrasts of earlier systems of the same domain (their `do` records; never
  the truth), by empirical Bayes:
  - how often a tested pair has an effect;
  - how large effects are.

  The prior is a grid over effect magnitudes, fitted by EM.
- **The claim rule:** a new system calls x -> y causal when the posterior probability of a nonzero effect is at least
  1 - q, with q = .2. "No effect" and "undetermined" are unchanged.
- **The guard:** the learned rule applies only while the system's own contrasts favour the learned prior over a vague
  one; otherwise the Bonferroni test is kept.
- **Default unchanged:** the option is off.
- **Test:** `tests/test_alpha8_meta_learning.py::test_claim_prior_learns_that_effects_are_rare_and_demands_more_evidence`.
- **The battery:** `causal_foundation.py --claim-prior=20 --claim-q=0.2 --allocation=precision`.
  - The prior comes from 20 earlier worlds of the same domain (seeds 900000-900019). Every arm's layer uses it.
  - EXT2's precision allocation is included.

## Development (seen; `benchmarks/results/external_causal/development_ext3/`), G50 unchanged
| worlds | q | claims | false | rate | recall | G50 |
|---|---|---|---|---|---|---|
| link 0-199 | .05 | 37 | 0 | .000 | .356 | recall < .40 |
| link 0-199 | .1 | 39 | 0 | .000 | .375 | recall < .40 |
| **link 0-199** | **.2** | 43 | 1 | .023 | .404 | passed |
| andes 0-199 | .05 / .1 / **.2** | 273 / 290 / 311 | 4 / 7 / 8 | .015 / .024 / .026 | .384 / .404 / .433 | .2 passed |
| lab 0-199 | .05 / .1 / **.2** | 538 / 586 / 645 | 5 / 9 / 15 | .009 / .015 / .023 | .484 / .524 / .572 | all passed |
| win95pts 0-99 | .05 | 345 | 0 | .000 | .708 | passed |

- **Comparison:** without the prior (EXT2, precision allocation) link's rate was .19.
- **q = .2** was chosen here, on seen data, and is fixed now.
- **Why it is safe:** a posterior probability of no effect at most .2 bounds the expected false share of the claims
  below .2. The observed shares were at most .026.

## Held-out runs (generated only after this commit)
1. **munin, 0.5.0:** `causal_foundation.py <dir>/causal_foundation.jsonl --worlds=0:200 --allocation=precision
   --claim-prior=20 --claim-q=0.2`.
2. **Fresh lab worlds:** the same flags, `--worlds=10700:10900`. 0.5.0's earlier seeds were 0-199, 10000-10199 and
   10500-10699.
3. **munin, all 11 gates at default settings** (`run_external_causal.sh <munin.bif> <dir> 200 300`). This is the third
   external replication.
4. **Rules:** each gate unchanged. Nothing dropped or re-run. Distinct worlds reported (munin is small).

## The decision rule (fixed now)
- **0.5.0:** reached if G50 passes on munin with the claim prior **and** on the fresh lab worlds with it.
- **0.5.2 and 0.5.8:** stay reached only if they pass on munin too, the third external network. A failure returns
  them to lab-reached.
- **The rest:** stay lab-reached whatever munin shows. Their results are reported.
- **No criterion changes.** The options stay opt-in.

## Limitations, stated in advance
- **The domain:** the prior needs earlier systems of the same domain, here 20 other worlds of the same network.
- **Munin is small:** worlds repeat, so intervals overstate independence.
- **q = .2 was chosen on seen networks.**

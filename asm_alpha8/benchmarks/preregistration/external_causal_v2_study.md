# EXT2 pre-registration: a fix from EXT1's diagnosis, and a replication on a second expert network (link)

Written and committed to git before any world of link was cut or run, and before the fresh lab worlds below exist.
- **The owner's decision (2026-12-01)** after EXT1: "Continue". I took the first option offered: fix what real networks
  exposed, then re-test on a fresh network.
- **The held-out network:** link (bnlearn; a genetic-linkage network), committed as such before any development (commit
  07e97ab, `benchmarks/results/external_causal/EXT2_HELDOUT_NETWORK.md`).

## What EXT1's failures were traced to (exploratory, on seen worlds: andes, win95pts, lab)
1. **0.5.0's false-claim rate on andes (5.2%): optional stopping.**
   - `next_experiment` treated a pair as resolved once it tested "causal", so a chance early significance stopped
     further experiments and was frozen.
   - All 22 false claims on seen andes worlds have a true effect of exactly 0, mostly with 20-40 records per arm.
2. **The passive (PC) baseline beating the world model, planning and closure counterfactuals (0.5.5, 0.5.7, 0.5.9).**
   - On andes, ASM's design-only discovery finds 69% of the skeleton (precision .98); PC's passive search finds 91%
     (precision .86).
   - Adding passive-supported edges was tried twice. On andes it added about as many true edges as false ones; in lab
     worlds with hidden confounders it cut precision from .94 to about .68. Rejected: no fix in this step.
3. **The PC baseline depended on Python's hash seed** (Meek-rule edge order). It is fixed now (commit bfb3b65); ASM's arms are unchanged.

## The fix (`CausalLayer(allocation="precision")`, `ASMConfig.causal_allocation`; opt-in, default "decision")
- **The rule:** a pair that tests "causal" while its interval is still wider than `negligible` stays open for
  experiments. Only a precise "causal", a "no_effect" or a non-association closes it.
- **What it changes:** the allocation only. The test and the claim rule are unchanged.
- **Default unchanged:** committed 0.5.0 held-out worlds 10000-10001 re-run identically.
- **Test:** `tests/test_alpha8_causal_layer.py::test_precision_allocation_keeps_testing_a_significant_but_imprecise_pair`.
- **The 0.5.0 battery:** `benchmarks/causal_foundation.py --allocation=precision` applies it to the asm arm.
- **Development (seen; `benchmarks/results/external_causal/development_ext2/`):**

| worlds | allocation | claims | false | rate | recall |
|---|---|---|---|---|---|
| andes 0-199 | decision | 344 | 22 | .064 | .454 |
| andes 0-199 | precision | 307 | 11 | .036 | .417 |
| win95pts 0-99 | decision | 378 | 0 | .000 | .776 |
| win95pts 0-99 | precision | 347 | 0 | .000 | .713 |
| lab 0-199 | decision | 598 | 15 | .025 | .530 |
| lab 0-199 | precision | 608 | 13 | .021 | .541 |

## Held-out runs (generated only after this commit)
1. **Replication on link:**
   - `benchmarks/run_external_causal.sh <link.bif> <dir> 200 300`: all 11 batteries, each milestone's original size,
     default settings;
   - plus `causal_foundation.py <dir>_precision/causal_foundation.jsonl --worlds=0:200 --allocation=precision`.
2. **Lab non-regression of the fix:** `causal_foundation.py --worlds=10500:10700 --allocation=precision` on 0.5.0's
   generator. These seeds are fresh: G50 used 10000-10199, development 0-199.
3. **Rules:** each gate unchanged (`external_causal_analyze.py`; `causal_foundation_analyze.py --gate`). Nothing is
   dropped or re-run.

## The decision rule (fixed now)
- **Externally validated now (0.5.2, 0.5.8):** a milestone counts as reached only while it passes on every external
  network tested. If either fails its gate on link, it returns to lab-reached.
- **0.5.0, with the fix:** reached if G50 passes on link with `allocation="precision"` **and** on the fresh lab worlds
  with it. Andes cannot count: the fix was developed on it.
- **Every other milestone** (failed on andes): stays lab-reached whatever link shows. Its link result is reported.
- **No criterion, margin or threshold changes.** The fix stays opt-in; making it the default is the owner's call.

## Reported whatever the outcome
- every gate on link (default settings), with failed criteria;
- 0.5.0 with and without the fix on link;
- the lab non-regression;
- distinct worlds.

## Limitations, stated in advance
- **The method is ours:** the tasks and perturbations are ASM's own; only the networks are external.
- **Fix found on seen data:** the fix was found on andes, now seen. Link and the fresh lab worlds are its test.
- **Discovery's gap stays open:** the weaker skeleton recall against PC on low-confounding networks is not fixed. A
  passive-edge rule was rejected on lab precision.

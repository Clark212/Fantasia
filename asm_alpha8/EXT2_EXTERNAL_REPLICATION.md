# EXT2: a fix from EXT1's diagnosis, and a replication on a second expert network (link) (2026-12-01)

**0.5.2 Counterfactual Reasoning and 0.5.8 Causal Knowledge Revision replicate on link and stay reached, now on two
independent networks.**
- **The optional-stopping fix for 0.5.0:** it halves false claims on andes and passes on fresh lab worlds. On link 0.5.0
  still fails, so it stays lab-reached.
- **Link is harder than andes:** 3 more milestones fail more criteria there.

## Objective
- **The owner:** "Continue". I took the first offered option: fix what real networks exposed, then re-test on a fresh
  network.
- **Pre-registration:** `benchmarks/preregistration/external_causal_v2_study.md`, commit 36108db.
- **The held-out network:** link, committed before any development (07e97ab).

## Investigation (exploratory, seen worlds; `benchmarks/results/external_causal/development_ext2/`)
1. **0.5.0's false claims on andes: optional stopping.**
   - Experiments stopped on a pair once it tested "causal", so a chance early significance was frozen.
   - All 22 false claims on seen andes worlds had a true effect of exactly 0.
2. **Discovery's recall against PC on real networks.** ASM's skeleton finds 69% of the edges on andes (precision .98);
   PC finds 91% (precision .86).
   - **Two passive-edge rules were tried.** They add as many false edges as true ones on andes, and in lab worlds with
     hidden confounders they cut precision from .94 to about .68.
   - **Rejected:** this gap stays open.
3. **The PC baseline depended on Python's hash seed.** Fixed by iterating edges in sorted order (bfb3b65). ASM's arms
   are unchanged.

## Implementation
- **The fix:** `CausalLayer(allocation="precision")` / `ASMConfig.causal_allocation` (opt-in; default "decision", which
  behaves as before). A pair that tests "causal" while its interval is wider than `negligible` stays open for
  experiments.
- **Test:** `tests/test_alpha8_causal_layer.py::test_precision_allocation_keeps_testing_a_significant_but_imprecise_pair`.
- **The battery:** `causal_foundation.py --allocation=precision`.
- **Default unchanged:** committed 0.5.0 held-out worlds re-run identically.

## Results
**Replication: every gate on link, default settings** (`heldout_link/gates.txt`; 200-400 worlds per battery, all distinct):

| milestone | andes (EXT1) | **link (EXT2)** | failed on link |
|---|---|---|---|
| 0.5.0 | 4/5 | 4/5 | false-claim rate (.27) |
| 0.5.1 | 4/5 | 1/5 | skeleton vs PC and correlation; precision < .95; recall < .50 |
| **0.5.2** | **passed** | **passed 4/4** | |
| 0.5.3 | 1/4 | 0/4 | gains; precision |
| 0.5.4 | not computable | not computable | no confounded mechanisms |
| 0.5.5 | 12/14 | 6/14 | vs 0.5.0's layer and the passive model |
| 0.5.6 | 18/20 | 16/20 | vs target-only on queries |
| 0.5.7 | 16/20 | 16/20 | vs the passive model |
| **0.5.8** | **passed** | **passed 22/22** | |
| 0.5.9 | 68/71 | 61/71 | vs the passive model, revision, interactions |
| 0.6.0 | 50/51 | 49/51 | tight related at 40-80 records vs single transfer |

**The fix for 0.5.0** (G50 unchanged):

| run | claims | false | false-claim rate | recall | G50 |
|---|---|---|---|---|---|
| link, default | 66 | 18 | .273 | .462 | 4/5 |
| link, precision | 58 | 11 | .190 | .452 | 4/5 (rate) |
| fresh lab worlds 10500-10699, precision | 614 | 5 | .008 | .529 | **passed 5/5** |
| (andes development, seen) default → precision | 344 → 307 | 22 → 11 | .064 → .036 | .454 → .417 | |

**Why the rate stays high on link (exploratory):**
- Link's variables are genetic (fair coin flips), and few of them have detectable effects: 58-66 claims in 200 worlds.
- The false claims are pairs with zero effect just over the Bonferroni threshold. That is about the 5% chance of one
  false claim per world the test is designed to allow (11-12 seen, about 10 expected).
- ASM controls the chance of any false claim in a world, not the share of claims that are false. When true effects are
  rare, that share grows.

## Release decision (pre-registered rule)
- **0.5.2 and 0.5.8** pass on link as well. They stay reached, now validated on andes and link.
- **0.5.0, with the fix,** fails on link (false-claim rate .19), though it passes on the lab worlds. It stays lab-reached.
  The fix stays opt-in.
- **Every other milestone** stays lab-reached.
- Nothing else changes. `asm.__version__` stays 0.4.0-alpha.7.9.

## Regressions
- None in ASM's defaults.
- The full alpha-8 suite after the run (`python3 -m pytest -q tests/test_alpha8_*.py`): 668 passed, 3 skipped (+1 new test).

## Limitations
- **Two networks.** Only the systems are external; the tasks and perturbations are ASM's own.
- **The fix was found on andes,** then tested on link and fresh lab worlds.
- **The PC fix changes the passive baseline from now on.** EXT1's andes PC numbers were produced before it, under an
  arbitrary hash seed.

## What this says for the next step
- **The real-network gaps are consistent across andes and link:**
  - passive (PC) evidence is underused when hidden confounding is weak;
  - the error control is per world, not per claim;
  - controlled designs give no gain.
- **A next step would need:**
  - a claim rule that controls the false-claim *share*, such as a false-discovery rate across worlds or a prior learned
    on related systems (0.6.0);
  - a discovery rule that uses passive structure only where the system's own experiments show it unconfounded.
- **Both need their own development and a third fresh network.** That is the owner's call.

# EXT4: ASM's causal claims on real interventional data (Sachs et al. 2005) (2026-12-01)

**Gate not passed (1 of 3).**
- ASM's "do versus see" claims on real single-cell intervention data find almost every consensus relation (recall .93),
  but are right only 39% of the time against the consensus network.
- That is below the pre-registered .60, and below correlation's .44.
- No milestone changes (pre-registered: EXT4 is evidence for 0.5.0, not its gate).

## Objective
- **The owner's "1 to 4 in one go", item 2:** real-world data with real interventions, which ASM's developers did not
  design.

## What ran (pre-registration `benchmarks/preregistration/sachs_external_study.md`, commit ff522c2)
- **Data and truth:**
  - Sachs et al.'s flow-cytometry data in bnlearn's discretized version: 5400 cells, 11 proteins, 3 levels;
  - interventions on Mek, PIP2, Akt, PKA and PKC;
  - truth: the consensus network (bnlearn `sachs.bif`), x -> y right when x is an ancestor of y.
  - SHA-256 in `benchmarks/results/sachs_external/sha256.txt`.
- **The arms:**
  - **ASM:** 0.5.0's layer, unchanged. Each intervention is compared with the observational cells as control.
  - **Baselines:** correlation, and PC on the observational cells.
- **Battery:** `benchmarks/sachs_external.py`.
  - Development: only on data simulated from the consensus network, where ASM was 1.0 precise
    (`results/sachs_external/development/`).
  - The real data were run once, after the commit (`results/sachs_external/heldout.json`).

## Results (50 candidate pairs; 15 true)
| arm | claims | correct | precision | recall |
|---|---|---|---|---|
| **asm** | 36 | 14 | **.389** (bootstrap over cells .34-.40) | **.933** |
| correlation | 9 | 4 | .444 | .267 |
| pc | 0 | 0 | — | .000 |

| criterion | value | pass |
|---|---|---|
| S1 precision ≥ .60 | .389 | no |
| S2 above correlation and PC | below correlation; PC made no claims | no |
| S3 recall ≥ .30 | .933 | yes |

## What it says (exploratory)
- **In the real data each intervention shifts most other proteins:** 36 of 50 pairs. On simulated data with perfect
  interventions the same procedure was exact.
- **Possible reasons:** the real inhibitors and activators are not clean do() operations (they have known off-target
  effects), the pathway has feedback, and the consensus network is incomplete.
- **ASM cannot tell these apart.** It has no notion of a non-ideal intervention, and it compares an intervention only
  with the unperturbed condition.
- **Lesson:** real-world causal claims need a model of the intervention itself (which variables it touches directly),
  not only of the system.

## Limitations
- One dataset, and a debated consensus network.
- The discretization is bnlearn's.
- The precision of the intervals is limited by having a single real dataset.

## Release decision
No milestone changes; the version stays 0.4.0-alpha.7.9.

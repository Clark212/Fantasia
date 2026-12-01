# EXT4 pre-registration: ASM's causal claims on real interventional data (Sachs et al. 2005)

Written and committed to git before ASM, or any baseline, was run on the real data file.
- **Item 2 of the owner's "1 to 4 in one go" (2026-12-01).**
- **The data so far:** only their coding was inspected (EXT1: columns, levels, INT counts).

## The data (external: neither the data nor the consensus network were made by this project)
- **The measurements:** Sachs et al. 2005, single-cell flow cytometry of 11 signalling proteins, in the discretized
  version distributed with bnlearn (`book-crc/code/sachs.interventional.txt.gz`; 3 levels; 5400 cells).
- **The conditions (INT):**
  - INT = 0: observational, 1800 cells;
  - 2: Mek, 4: PIP2, 7: Akt, 8: PKA: 600 cells each;
  - 9: PKC: 1200 cells.
  - INT is 1-based in the column order.
- **The truth:** the consensus network (bnlearn `sachs.bif`, 17 edges). x -> y is right when x is an ancestor of y.
- **The interventions are real** (inhibitors and activators), not perfect do().

## The task and arms (`benchmarks/sachs_external.py`)
- **Candidate pairs:** x one of the 5 intervened proteins, y any other (50 pairs; 15 true in the consensus network).
- **asm:** 0.5.0's layer, unchanged.
  - Observational cells are seen passively.
  - Each intervention on x is compared with the observational cells as the control arm.
  - x -> y is claimed when `effect(x, y)` is "causal": Agresti-Caffo, Bonferroni, family-wise .05.
- **Baselines:**
  - correlation: every association in the observational cells;
  - PC on the observational cells: x is an ancestor of y in its directed edges.
- **Development:** on data simulated from the consensus network itself, with perfect interventions (not the real data).
  This was only a code check:
  - 600 cells per condition: asm precision 1.0;
  - 1800 cells: asm precision 1.0, recall 1.0, correlation .50, PC .48.

## The gate (EXT4; all three)
- **S1:** asm's precision ≥ .60.
- **S2:** asm's precision is higher than correlation's and higher than PC's.
- **S3:** asm's recall ≥ .30.

The bootstrap interval over cells (200 resamples) is reported, not gated.

## What a pass or a failure means (fixed now)
- **This is external evidence on real interventional data for 0.5.0's "do versus see".** It is not 0.5.0's own gate:
  G50 needs worlds with a known exact truth.
- **No milestone changes from EXT4 alone.** The result is recorded beside 0.5.0's EXT3 outcome.

## Limitations, stated in advance
- **One dataset; the consensus network is itself debated.**
- **The interventions have known off-target effects.**
- **Discretization:** the levels are bnlearn's, not ASM's.
- **The comparison:** the control arm is the observational condition, so effects are relative to unperturbed cells.

# EXT1: an external evaluation of Stage 5 and 0.6.0 on a published expert network (2026-12-01)

**On andes, a published expert network nobody on this project built, 2 of 11 milestone gates pass: 0.5.2 Counterfactual
Reasoning and 0.5.8 Causal Knowledge Revision. They move from lab-reached to reached. The other nine stay lab-reached.**
- What ASM learned in its own generator's worlds transfers only in part to real causal systems.
- The gates were applied unchanged, and no ASM code was changed for this step.

## Objective
- **The owner's priorities (2026-12-01):**
  - generalization to unfamiliar real-world tasks;
  - independent evaluations on tasks ASM's developers did not design;
  - never promote a milestone because its components work.
- **The owner's choices:** "External causal evaluation", "Expert networks first", and "Lab-reached, separate label".

## Investigation and implementation (pre-registration `benchmarks/preregistration/external_causal_study.md`, commit 9e57e54)
- **The external systems:** bnlearn's expert Bayesian networks, read as data.
  - Development: win95pts (seen). Held-out: andes (Conati et al. 1997; 223 binary variables).
  - SHA-256 in `benchmarks/results/external_causal/networks_sha256.txt`.
- **`benchmarks/expert_worlds.py`** cuts worlds: 5-7 observed binary variables with all their non-root ancestors.
  - The hidden variables are root ancestors; one with a single observed child is folded exactly into that child.
  - The truth is the network's own tables.
  - Perturbations for 0.5.6, 0.5.8 and 0.6.0 act on the tables' logit scale. The foreign system is a related one with
    its names scrambled.
- **The batteries:** `causal_foundation.world`/`p_one`, `causal_generalization.shifted` and `meta_learning`'s systems use
  expert worlds when `ASM_EXPERT_NETWORK` is set. Lab worlds are unchanged: committed 0.5.9 and 0.6.0 held-out records
  re-run identically.
- **The analysis:** `benchmarks/external_causal_analyze.py` applies each milestone's own gate. Two-family gates are
  evaluated with the expert run standing for both families.
- **The run script:** `benchmarks/run_external_causal.sh <bif> <dir> <worlds> <populations>`.
- **No ASM library change.**

## Results: each milestone's own gate, unchanged
| milestone | gate | win95pts (development) | **andes (held-out)** | failed on andes |
|---|---|---|---|---|
| 0.5.0 Causal foundation | G50 | passed 5/5 | 4/5 | false-claim rate ≤ .05 |
| 0.5.1 Discovery | G51 | 4/5 | 4/5 | skeleton F1 beats PC |
| 0.5.2 Counterfactuals | G52 | 3/4 | **passed 4/4** | |
| 0.5.3 Controlled experiments | G53 | 1/4 | 1/4 | F1 gain; counterfactual gains |
| 0.5.4 Intervention learning | G54 | 4/5 | not computable | no andes world has a mechanism the gate counts as confounded, so criterion A2 has no cases; a failure by the pre-registered rule |
| 0.5.5 World models | G55 | 8/14 | 12/14 | single queries vs the passive (PC) model |
| 0.5.6 Generalization | G56 | 18/20 | 18/20 | changed mechanisms vs target-only (margin .02) |
| 0.5.7 Planning | G57b | passed 20/20 | 16/20 | regret vs the passive model (single, joint) |
| 0.5.8 Revision | G58 | passed 22/22 | **passed 22/22** | |
| 0.5.9 Stage closure | G59 | 69/71 | 68/71 | changing counterfactuals vs the passive model; joint queries vs no interaction tests |
| 0.6.0 Meta-learning | G60b | 36/51 | 50/51 | tight related at 160 records vs single transfer |

**Data:** 3000 held-out records; nothing dropped or re-run. Distinct observed sets: 150 of 200 worlds, 223 of 300,
299 of 400.

## What the failures say
- **The passive (PC) model is a stronger baseline on real networks** (0.5.5, 0.5.7, 0.5.9). In near-deterministic
  tables, passive data already pin down most queries.
- **0.5.3's controlled designs give no measurable gain,** in development or held-out, on either network.
- **Discovery's skeleton does not beat PC** (0.5.1).
- **0.5.0's false-claim rate exceeds .05 on andes.**
- **Changed mechanisms are re-learned less well than learning alone** (0.5.6). This was the same criterion on both
  networks.
- **0.6.0 misses one of 51** (single transfer is better at one budget).
- **The milestones that pass:** counterfactual reasoning (0.5.2) and change detection with revision (0.5.8).

## Regressions
None. No ASM code changed. The lab batteries reproduce their committed records with the switch off.

## Limitations
- **One held-out network, binary variables.** Worlds from one network share its tables, and some repeat (150 distinct of
  200). Bootstrap intervals over worlds overstate independence.
- **Only the causal systems are external.** The tasks, questions and perturbations are ASM's own batteries. The
  interventions are simulated, perfect do() on the network.
- **The PC baseline depends on Python's hash seed** (known since 0.6.0 b). The "beats the passive model" criteria could
  come out differently under another seed. Per the pre-registration nothing was re-run.
- **Two-family gates were evaluated on one set of records** standing for both families.

## Release decision (pre-registered rule)
- 0.5.2 and 0.5.8 are externally validated and reached.
- 0.5.0, 0.5.1, 0.5.3-0.5.7, 0.5.9 and 0.6.0 stay lab-reached.
- Nothing is promoted beyond that; `asm.__version__` stays 0.4.0-alpha.7.9.

## Next step (the owner's call)
- **Fix what real networks expose, then re-test on a fresh network** (for example win95pts → andes → another binary
  network such as hepar2 or a new andes cut). Candidates:
  - the false-claim rate and the passive baseline on near-deterministic tables;
  - changed-mechanism re-learning.
- **Or turn to the other priorities:** code repair (DEV35), the unified architecture, or Sachs et al.'s real
  interventional data.

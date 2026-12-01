# EXT1 pre-registration: an external evaluation of Stage 5 and 0.6.0 on a published expert network

Written and committed to git before any world of the held-out network (andes) was generated or run.

## Why
- **The owner's priorities (2026-12-01):** generalization to unfamiliar real-world tasks; independent evaluations on
  tasks ASM's developers did not design; never promote a milestone because its components work.
- **The owner's choices:** "External causal evaluation", then "Expert networks first"; milestones that passed only lab
  gates are "lab-reached".
- **The status today:** 0.5.0-0.6.0 passed pre-registered gates only in worlds from ASM's own generator.

## What is external, and what is not
- **External: the causal systems.** Published expert Bayesian networks from the bnlearn repository (bnlearn.com/bnrepository),
  with their structure and conditional probability tables as their authors built them. Nobody on this project built or
  tuned them.
  - **Held-out:** andes (Conati et al. 1997, a student-modelling network; 223 binary variables). It was never opened by
    the batteries before this commit.
  - **Development:** win95pts (76 binary variables), seen.
  - **Network files:** taken from bnlearn.com, SHA-256 in `benchmarks/results/external_causal/networks_sha256.txt`.
- **Not external: the tasks.** The questions and procedures are each milestone's own battery and gate, unchanged; the
  perturbations below are ours. So this measures transfer from ASM's generator to real causal systems, under ASM's own
  tests.
- **No ASM library change in this step.** Nothing is tuned on these results.

## How a world is cut (`benchmarks/expert_worlds.py`; `ASM_EXPERT_NETWORK=<bif>` selects it)
- **Observed:** 5-7 binary variables, including every non-root ancestor of each. The hidden variables are the remaining
  root ancestors, as in the lab worlds, so every truth function stays exact.
- **Folding:** a hidden root with one observed child is summed into that child's table (exact), so the hidden variables
  are common causes.
- **Values:** a variable's first listed state is 1.
- **Truth:** the network's own tables.
- **Perturbations,** on the tables' logit scale:
  - 0.5.6 and 0.5.8 (`shifted`): 1-2 observed variables' tables redrawn, and the hidden roots moved;
  - 0.6.0: systems get normal noise on every entry; a changed system has one variable's table redrawn; the foreign
    system is a related system with its variables' names scrambled.
- **Lab worlds are unchanged:** committed 0.5.9 and 0.6.0 held-out records re-run identically.
- **Families:** where a gate has per-family criteria, the network's own tables stand for both families. One run is
  analysed under both labels (`benchmarks/external_causal_analyze.py`), so each family's criteria are tested on the
  expert worlds.

## Development (win95pts, seen; `benchmarks/results/external_causal/development_win95pts/`)
Each milestone's own gate on 100 worlds (0.5.3: 200; 0.5.8 and 0.5.9: 150; 0.6.0: 50 populations per spread):

| milestone | gate | win95pts |
|---|---|---|
| 0.5.0 | G50 | passed 5/5 |
| 0.5.1 | G51 | 4/5 (skeleton F1 vs PC) |
| 0.5.2 | G52 | 3/4 (vs no abduction) |
| 0.5.3 | G53 | 1/4 (F1 and counterfactual gains) |
| 0.5.4 | G54 | 4/5 (confounded mechanisms) |
| 0.5.5 | G55 | 8/14 (loses to 0.5.0's layer) |
| 0.5.6 | G56 | 18/20 (changed mechanisms vs target-only) |
| 0.5.7 | G57b | passed 20/20 |
| 0.5.8 | G58 | passed 22/22 |
| 0.5.9 | G59 | 69/71 (single-plan regret vs no revision) |
| 0.6.0 | G60b | 36/51 (single transfer and pooling beat it) |

- **Distinct observed sets:** 88 of 100 worlds; 127 of 150; 171 of 200.
- **Nothing was changed after seeing these results.** They were not used to choose anything below except the run sizes.

## Held-out (andes; generated only after this commit)
- **Run:** `benchmarks/run_external_causal.sh <andes.bif> <out dir> 200 300`, at each milestone's original held-out size:
  - 200 worlds each for 0.5.0-0.5.2 and 0.5.4-0.5.7;
  - 400 for 0.5.3;
  - 300 for 0.5.8 and 0.5.9;
  - 300 populations per spread for 0.6.0.
- **Seeds:** from 0.
- **Rules:**
  - Nothing is dropped or re-run with other settings.
  - If world cutting fails on andes, it is a battery defect: fixed in the plumbing only, then everything re-run.
  - Distinct observed sets are reported.
- **Analysis:** `python benchmarks/external_causal_analyze.py <out dir> --json=<out>/gates.json`.

## The decision rule (all of it fixed now)
- **A milestone whose own gate passes on andes is externally validated.** It moves from lab-reached to reached
  (`progress.json` `externally_validated`).
- **One whose gate fails stays lab-reached,** with the failed criteria reported. It is not removed: its lab gate still
  stands.
- **No new criterion, margin or threshold.**

## Reported whatever the outcome
- every gate and every failed criterion;
- win95pts beside andes;
- distinct worlds;
- the runtime.

## Limitations, stated in advance
- **One held-out network, binary variables only.** Worlds cut from one network share its tables, and bootstrap
  intervals over worlds overstate independence.
- **The tasks and perturbations are ours.** Only the causal systems are external.
- **Interventions are simulated from the network:** perfect, as an expert network defines do(), not measured in a
  lab. Sachs et al.'s real interventions are the next external test.
- **Real networks are near-deterministic** (probabilities close to 0 or 1), unlike ASM's generator. That is part of
  what is being tested.

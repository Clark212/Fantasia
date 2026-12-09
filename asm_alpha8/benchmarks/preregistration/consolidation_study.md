# Pre-registration: 0.6.6 Knowledge Consolidation, the final gate G66 (0.6.6.7)

Written 2026-12-09, before any held-out population or world below exists.

## Scope and rules
- **The owner's spec (2026-12-09):** five areas, seven mandatory criteria G1-G7, two tracks evaluated separately and
  then combined, and the six generalization axes. There is **one final gate** (phases 0.6.6.1-0.6.6.6 are
  development), with **both survey and asia** as external networks.
- **Scope (assumption, recorded in CLAUDE.md):** causal knowledge only (records, mechanisms, graphs, the prior from
  past systems).
- **Everything is opt-in:**
  - `CausalLayer.consolidate`;
  - `ConsolidatedPrior`;
  - `ASMConfig.causal_consolidation` (off);
  - the engine's `consolidate_causal_memory`.
- **No default changes either way.** A pass reaches milestone 0.6.6; promotion is the owner's call.
- **Separate from GT1:** this study is independent of the transition comparison (GT1, `transition_fresh_study.md`).
  It shares no worlds, files or results with it.

## The method (as committed with this file)
### Track 1, within one system: `CausalLayer.consolidate(variables, keep_passive, keep_design, alpha=.001)`
- **Epochs:** the records older than the newest `keep_passive` passive and `keep_design` design records become an
  epoch. It holds the same records, with duplicates merged into counts (lossless redundancy reduction), plus its time
  span and record counts (provenance).
- **Use:** at every call, each epoch is G-tested against the recent records, per variable (design and passive cells
  of the current graph; Bonferroni over the two).
  - The epoch's design records serve a variable only while they agree.
  - Its passive records serve only while they agree for every variable.
- **Stale epochs** are kept, not used. Agreeing consecutive epochs merge.
- **Storage:** the layer holds the epochs in use, expanded; `state()` stores only epochs and recent records.

### Track 2, across systems: `meta_learning.ConsolidatedPrior`
- **Groups:** earlier systems are clustered by the mean total-variation distance of their mechanism cells
  (average linkage). The cut, from 1 to 5 groups, is the one that predicts the systems best (least leave-one-out
  surprise).
- **The new system's group:** the one under which its records (design and passive) are least surprising.
- **Borrowing (the default `guard='predictive'`):** a variable borrows only if the group predicts its design records
  better than the system's own leave-one-out estimate does. The system borrows at all only if the group wins summed
  over all variables but the one it predicts worst (with three or more variables).
- **Provenance:** `ids` and `groups()`. **Correction:** `forget(id)`.

### The development record (`results/consolidation/development/README.md`)
- **Data:** lab bases 12000-12019 and alarm 0-19 (alarm was already used by 0.6.4).
- **Variants:** every variant tried is kept there.
  - Track 2: 9 versions (group choice, cut rule, structure pooling, 5 guards).
  - Track 1: 2 thresholds.
- **Margins:** C6's margin (.015) was set after development showed a lower bound of −.012 (lab, corrupted). Every
  other margin is the one earlier gates used (.005 per condition, .01 for changed systems, .02 for foreign systems,
  0.6.3 and 0.6.5).

## Held-out data (none exists yet)
| set | bases | notes |
|---|---|---|
| lab | **13000-13039** (40) | no study has used 13000+ |
| survey | **0-39** (40) | never used by any study. 4 observed variables (2, 2, 2, 3 values). Every base cuts the same world; populations differ by their systems and seeds |
| asia | **0-39** (40) | never used by any study. 4 distinct cuts of 4-5 binary variables |

Only the structure of survey and asia was read before this file, to check that worlds can be cut and to count them.
Both are tiny networks, which limits what they show.

## Runs (`benchmarks/consolidation_battery.py` as committed; PYTHONHASHSEED=0)
For each set D, with `<net>` = `lab` or the network's .bif file, into `results/consolidation/heldout/`:
- **Track 2:** `t2_D.jsonl`: `<net> --bases=... --corrupt`.
  - 5 + 5 earlier systems from two contradicting families, plus one corrupted system.
  - New systems: related_a, related_b, changed, foreign.
  - 4 conditions × 40/80 design records.
- **Combined:** `t2c_D.jsonl`: `--corrupt --combined`. Each earlier system is learned in 4 sessions with bounded
  memory (Track 1 inside Track 2).
- **Track 1:** `t1_D.jsonl`: `--track=1`. 8 sessions, memory for 200 passive and 80 design records; stable, or one
  variable changed halfway.
- **`regression.json`:**
  - `suite`: `python3 -m pytest -q tests/test_alpha8_*.py` passes. The load-sensitive DEV10 timing test is re-run
    alone if it fails.
  - `reproduced`: `few_examples.py` and `integrated_battery.py` on `alarm.bif --bases=100:102 --spread=tight` give
    records identical (`cmp`) to their committed development records.

## Gate G66 (`benchmarks/consolidation_analyze.py`, committed with this file): all 71 checks must pass
- **The units:** populations (Track 2) or worlds (Track 1), each averaged over its conditions and budgets.
- **The interval:** 95% bootstrap, 10,000 resamples, seed 0.
- **"A > B" means** the lower bound of the error difference B − A is > 0 (with a margin m: > −m).
- **Scores:** tv (do-query error) unless regret is named.
- **Arms:**
  - consolidated: the method;
  - own: no prior;
  - single: 0.6.3's one prior over every earlier system;
  - all: unbounded memory;
  - fifo: older records dropped.

Per set D (23 checks each):

| # | criterion | requirement |
|---|---|---|
| C1 | related systems (A and B): consolidated vs own | > 0 |
| C2 | related: consolidated vs single | > 0 |
| C3 | related, regret: consolidated vs own | > 0 |
| C4 | related, each of the 4 conditions (same/shifted passive × perfect/off-target tools): vs own | > −.005 |
| C5 | foreign: vs own | > −.02 |
| C6 | foreign: vs single | > −.015 |
| C7 | changed: vs own | > −.01 |
| C8 | the two families never share a group | ≥ 90% of populations |
| C9 | the corrupted system is never grouped with family A (whose label it carries) | ≥ 90% |
| C10 | the groups partition the recorded systems exactly (Track 2 and combined) | 100% |
| C11 | Track 1 stable: consolidated vs all | > −.005 |
| C12 | Track 1 stable: consolidated stores fewer entries than all | 100% of worlds |
| C13 | Track 1 stable: vs fifo | > 0 |
| C14 | Track 1 changed: vs all (all equals the unguarded arm) | > 0 |
| C15 | Track 1 changed: vs fifo | > 0 |
| C16 | every record accounted for (epochs + recent = 800 passive, 320 design) | 100% |
| C17 | the changed variable flagged stale | ≥ 60% of worlds |
| C18 | stable worlds: false stale flags | ≤ 5% of variables |
| C19 | combined: related vs own | > 0 |
| C20 | combined: foreign vs own | > −.02 |

Plus **C21**, the test suites pass, and **C22**, the 0.6.3 and 0.6.5 records reproduce exactly.

### The owner's criteria and axes
| owner's criterion or axis | checks |
|---|---|
| G1 no silent loss | C2, C11, C13, C16 (and stale epochs are kept) |
| G2 no false certainty from contradictions | C8, C9, C14 |
| G3 provenance and confidence | C10, C16 (plus the unit tests) |
| G4 held-out gain | C1, C3, C14, C15 |
| G5 across task families | every check on lab, survey and asia |
| G6 correctable | C9, C14, C17 (plus `forget`, unit-tested) |
| G7 no regressions | C5, C6, C11, C18, C21, C22 |
| structural | three structures (lab, survey, asia) |
| environmental | C4, shifted passive |
| intervention | C4, off-target tools |
| compositional | C19, C20, and changed systems |
| negative transfer | C5, C6, C20 |
| external replication | survey and asia |

## What we expect (stated before the run)
- **Development passed every check on lab.**
- **The named risk:** in development on alarm, Track 1 changed worlds beat unbounded memory by only +.0075
  [−.013, +.028] (C14), over 20 worlds. Held-out runs use 40 per set.
- **Other risks:**
  - foreign systems against single (C6, the margin set from development);
  - the tiny external networks (4-5 variables), where the trimmed guard has few variables.
- **A failed check** stops the milestone for the owner's decision. It is reported in full, and nothing is re-run on
  this held-out data.

## Reporting
- **The report:** `asm_alpha8/STAGE6_KNOWLEDGE_CONSOLIDATION_0_6_6.md`, with every check.
- **Records:** `results/consolidation/heldout/` are never edited. The gate summary is `gate.json`.

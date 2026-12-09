# 0.6.6 Knowledge Consolidation: gate G66 passed (71 of 71), 2026-12-09

**The owner's Decision B (2026-12-09).** ASM turns the knowledge it has acquired into reliable, reusable knowledge. It
must not lose important information or reinforce incorrect conclusions. The owner asked for this to be treated as a
reliability milestone, not a memory optimization.
- **The spec:** five areas, seven mandatory criteria (G1-G7), two tracks, the six generalization axes.
- **One final gate (0.6.6.7),** with **survey and asia** as external networks, never used before.

**Result: G66 passed all 71 pre-registered checks on held-out lab worlds (bases 13000-13039), survey and asia.**
- **Recording:** 0.6.6 is reached and externally validated.
- **Defaults:** nothing changes. Everything stays opt-in, and promotion is the owner's call.
- **Read the limitations too:** one result the gate does not check is unfavourable. In changed worlds, Track 1 planning
  regret is worse than with unbounded memory on asia and lab.

## Assumptions (listed before the work)
- **Scope:** causal knowledge only (records, mechanisms, graphs, the prior from past systems).
- **Everything opt-in:**
  - `CausalLayer.consolidate`;
  - `meta_learning.ConsolidatedPrior`;
  - `ASMConfig.causal_consolidation=False`;
  - the engine's `consolidate_causal_memory`.
- **Separation from GT1:** the native-vs-neural transition comparison (GT1) ran in parallel with its own worlds, files
  and results. No data was shared.

## The method
### Track 1, within one system: `CausalLayer.consolidate(variables, keep_passive, keep_design, alpha=.001)`
- **Epochs (redundancy reduction):** the records older than the newest `keep_passive` passive and `keep_design`
  design records become an epoch. An epoch is lossless: the same records, with duplicates as counts. It keeps its
  time span and record counts as provenance.
- **Staleness (conflict resolution):** `epoch_fit` G-tests each epoch against the recent records, per variable, on the
  design and passive cells of the current graph (Bonferroni ×2, α .001).
  - An epoch's design records serve a variable only while they agree.
  - Its passive records serve only if they agree for every variable.
- **Retention and correction:**
  - Stale epochs are kept, not used, and serve again if the world returns.
  - Agreeing consecutive epochs merge.
- **Storage:** `state()` stores epochs and recent records only. `_hydrate` rebuilds rows on load, epochs first.

### Track 2, across systems: `ConsolidatedPrior` (in `asm/meta_learning.py`)
- **Groups (integration without false merging):** the earlier systems are clustered by average linkage on the mean
  total-variation distance of their mechanism cells. The cut (1-5 groups) is the one with the least leave-one-out
  surprise.
- **The new system's group:** the group under which its design and passive records are least surprising.
- **The guard (`guard='predictive'`):**
  - A variable borrows only if the group predicts its design records better than the system's own leave-one-out
    estimate.
  - The system borrows at all only if the group wins summed over all variables but the worst-predicted one (with ≥ 3
    variables).
- **Provenance:** `ids`, `groups()`. **Correction:** `forget(id)` drops a system and regroups.
- **Pooling inside a group:** the same as 0.6.3 (`MultiPopulationPrior`: consensus graph, random-effects cells).

### The engine
- `ASMConfig.causal_consolidation=True` (with `causal_multi_prior`) uses `ConsolidatedPrior` for the prior saved in
  causal memory.
- `ASMEngine.consolidate_causal_memory(...)` consolidates the current system's records.

### Unit tests
`tests/test_alpha8_consolidation_066.py`, 4 tests:
- stable consolidation is lossless;
- stale epochs keep their provenance;
- groups and `forget` work;
- consolidated state survives the engine's memory.

## Development (lab bases 12000-12019, alarm 0-19; `results/consolidation/development/README.md`)
Every variant is kept there.
- **Track 2:** nine versions.
  - Group choice: highest guard p-value (close to random), then least surprise.
  - Cut rule: a distance-gap rule, then the leave-one-out cut.
  - Pooled structure: no help.
  - Guards: group guards on design only (foreign −.020); per-variable and majority predictive guards (foreign −.018
    to −.022); the summed predictive guard (changed systems weaker); the trimmed sum (the default).
- **Track 1:** a stale test at .01 lost .0028 in stable worlds (false flags), so .001 was used.
- **A first Track 1 design** hooked into the mechanism estimates and had no effect: early graphs were empty. It was
  reverted and replaced by lossless epochs with rehydration.
- **The dry run before the gate:** 70 of 71. The miss was alarm Track 1 changed worlds against unbounded memory,
  the risk named in the pre-registration.
- **A margin set after development (disclosed):** C6's margin (.015) was chosen after development showed a lower
  bound of −.012. Every other margin comes from earlier gates.

## Held-out runs (pre-registration `benchmarks/preregistration/consolidation_study.md`, 57a060f)
- **Records:** `benchmarks/results/consolidation/heldout/`. For each of lab, survey and asia: `t2_` (Track 2,
  `--corrupt`), `t2c_` (combined) and `t1_` (Track 1). 40 populations or worlds each.
- **Analysis:** `gate.json` and `regression.json`, from `benchmarks/consolidation_analyze.py`.
- **Intervals:** 95% bootstrap over populations or worlds, 10,000 resamples, seed 0.
- **Differences are B − A,** where A is consolidated (positive = consolidated better).

### Track 2 and combined (tv unless regret is named)
| check | lab | survey | asia | need |
|---|---|---|---|---|
| C1 related vs own | +.0244 [.020, .029] | +.0129 [.010, .016] | +.0232 [.019, .028] | > 0 |
| C2 related vs single | +.0136 [.009, .018] | +.0106 [.007, .015] | +.0117 [.007, .016] | > 0 |
| C3 related regret vs own | +.0495 [.033, .068] | +.0187 [.009, .030] | +.0611 [.040, .086] | > 0 |
| C4 same, perfect | +.0267 [.022, .032] | +.0124 [.010, .015] | +.0395 [.033, .047] | > −.005 |
| C4 same, off-target | +.0199 [.016, .024] | +.0085 [.006, .011] | +.0243 [.018, .031] | > −.005 |
| C4 shifted, perfect | +.0302 [.024, .037] | +.0185 [.013, .024] | +.0178 [.013, .023] | > −.005 |
| C4 shifted, off-target | +.0209 [.015, .027] | +.0120 [.007, .017] | +.0111 [.007, .015] | > −.005 |
| C5 foreign vs own | −.0103 [−.016, −.006] | −.0048 [−.008, −.002] | −.0033 [−.006, −.001] | > −.02 |
| C6 foreign vs single | −.0026 [−.009, .003] | −.0019 [−.008, .005] | −.0007 [−.006, .005] | > −.015 |
| C7 changed vs own | +.0039 [−.001, .009] | −.0051 [−.008, −.002] | +.0097 [.005, .015] | > −.01 |
| C8 families never share a group | 100% | 100% | 100% | ≥ 90% |
| C9 corrupted system kept apart from A | 97.5% | 95% | 97.5% | ≥ 90% |
| C10 groups partition the systems | 100% | 100% | 100% | 100% |
| C19 combined: related vs own | +.0232 [.019, .027] | +.0133 [.011, .016] | +.0235 [.019, .028] | > 0 |
| C20 combined: foreign vs own | −.0126 [−.019, −.008] | −.0047 [−.008, −.002] | −.0032 [−.006, −.001] | > −.02 |

### Track 1 (8 sessions; memory for 200 passive and 80 design records; 800 passive and 320 design in all)
| check | lab | survey | asia | need |
|---|---|---|---|---|
| C11 stable vs all (unbounded) | .0000 [0, 0] | .0000 [0, 0] | .0000 [0, 0] | > −.005 |
| C12 stable: stores fewer than all | 100% | 100% | 100% | 100% |
| C13 stable vs fifo | +.0444 [.036, .054] | +.0080 [.006, .010] | +.1226 [.108, .138] | > 0 |
| C14 changed vs all | +.0196 [.007, .032] | +.0325 [.023, .042] | +.0197 [.006, .034] | > 0 |
| C15 changed vs fifo | +.0193 [.013, .026] | +.0095 [.005, .014] | +.0695 [.057, .083] | > 0 |
| C16 every record accounted for | 100% | 100% | 100% | 100% |
| C17 changed variable flagged stale | 82.5% | 82.5% | 82.5% | ≥ 60% |
| C18 stable: false stale flags | 0% | 0% | 0% | ≤ 5% |

Means (tv; regret; stored entries) per arm:

| set, worlds | all | fifo | consolidated | records since the change |
|---|---|---|---|---|
| lab stable | .0467; .035; 1138 | .0911; .134; 282 | .0467; .035; 483 | = all |
| lab changed | .0871; .038; 1138 | .0869; .120; 282 | **.0676**; .064; 571 | .0804; .120; 563 |
| survey stable | .0236; .036; 1120 | .0317; .040; 280 | .0236; .036; 375 | = all |
| survey changed | .0658; .057; 1120 | .0428; .066; 280 | **.0333**; .047; 451 | .0347; .056; 560 |
| asia stable | .0129; .005; 1120 | .1355; .203; 280 | .0129; .005; 357 | = all |
| asia changed | .0644; .005; 1120 | .1142; .241; 280 | **.0447**; .036; 412 | .1050; .207; 560 |

### C21 and C22
- **C21 (suite):** `python3 -m pytest -q tests/test_alpha8_*.py` gave 693 passed, 3 skipped (4050 s). That is 689
  before, plus the 4 new tests.
- **C22 (reproduction):** `few_examples.py` and `integrated_battery.py` on `alarm.bif --bases=100:102 --spread=tight`
  are byte-identical (`cmp`) to their committed development records. 0.6.3's and 0.6.5's paths are unchanged.

## The owner's criteria and axes
| criterion or axis | evidence |
|---|---|
| G1 no silent loss | C11 exactly 0 in stable worlds at 32-43% of the storage; C16 every record accounted for; stale epochs kept; C2, C13 |
| G2 no false certainty from contradictions | C8 the contradicting families never pooled; C9 the corrupted system isolated in 95-97.5%; C14 stale knowledge stops serving |
| G3 provenance and confidence | C10, C16; epochs carry span and counts; `groups()`, `ids`; pooled cells keep their variances |
| G4 held-out gain | C1, C3 on all three sets; C14, C15 |
| G5 across task families | every check on lab, survey and asia |
| G6 correctable | C17 82.5%; C9; `forget` (unit test); stale epochs return if they agree again |
| G7 no regressions | C5, C6, C11, C18 (0 false flags), C21, C22 |
| structural / environmental / intervention | three structures; C4 shifted passive; C4 off-target tools |
| compositional / negative transfer / external | C19, C20, changed systems; C5, C6, C20; survey and asia |

## Limitations and unfavourable results (all reported)
- **Track 1 regret in changed worlds is not gated, and it is worse than unbounded memory on two sets.**
  - Differences in regret, unbounded memory minus consolidated:
    - lab −.026 [−.066, +.007];
    - asia −.031 [−.063, −.004] (a reliable loss);
    - survey +.010 [−.001, +.031].
  - Against fifo, consolidated regret is better on all three sets.
  - **The likely cause (not tested):** when the changed variable's old epoch is set aside, its mechanism is learned
    from fewer records. The query error falls, but the plan's best action is sometimes chosen worse. Unbounded memory
    mixes old and new records, which happened to keep the best action in these worlds.
  - The pre-registration gated tv only (C14). This is a real cost on G4/G7's planning side and needs the owner's
    attention.
- **Changed systems on survey (C7):** −.005 [−.008, −.002] against own. That is inside the .01 margin, but a loss.
- **Foreign systems still cost .003-.013 against own (C5),** inside the .02 margin. Against single they are level.
- **The networks are tiny** (4-5 variables). Survey has one base world, so its 40 populations differ only by their
  systems and seeds. The trimmed guard has few variables to work with there.
- **About one changed variable in six goes unflagged** (C17 82.5%).
- **Lab, survey and asia are binary or nearly so** (survey has one 3-valued variable).
- **Scope:** causal knowledge only, not procedural or textual memory.

## Deviations (disclosed)
- **The interpreter flags:** held-out runs used `python3 -P -s` instead of `-I`. `-I` ignores PYTHONHASHSEED, which
  the batteries need (=0). `-P -s` likewise keeps the script's directory and user site-packages off the path.
- **The survey hash:** `survey.bif`'s sha256 (3698ccc0f1f74b9f935617d91989e4cdb39edb5360b558216af64047fc88b3b0) was
  not in `networks_sha256.txt`; it is recorded here.

## Files
- **Code:** `asm/meta_learning.py` (`ConsolidatedPrior`), `asm/causal_layer.py` (`consolidate`, `epoch_fit`,
  `_hydrate`, epochs in state), `asm/config.py`, `asm/engine.py`.
- **Tests:** `tests/test_alpha8_consolidation_066.py`.
- **Benchmarks:** `benchmarks/consolidation_battery.py`, `consolidation_analyze.py`; pre-registration
  `benchmarks/preregistration/consolidation_study.md`.
- **Records:** `benchmarks/results/consolidation/{development,heldout}/`.

## Next (the owner's call)
- Whether to make any of this a default.
- Whether to look at Track 1 changed-world planning first (for example, keeping a stale epoch as a weak prior for
  the action choice).
- 0.6.7.

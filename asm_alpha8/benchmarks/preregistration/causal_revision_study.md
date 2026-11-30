# 0.5.8 Causal Knowledge Revision pre-registration: noticing that the world changed (gate G58)

Written and committed to git before any held-out world below was generated or run, and before the revision battery
ran on any interaction world. Stage 5, after 0.5.0-0.5.7 (0.5.7 by G57b). This is part of the owner's run
(2026-11-30): 0.5.8 → 0.5.9 → the third 0.4.9 attempt → 0.6.0; a failed gate stops the run. If G58 passes,
milestone 0.5.8 is marked reached (`promoted_in_progress`); `asm.__version__` is unchanged. Anything not listed here is
exploratory.

## Question
ASM learns from one continuing stream. Partway through, the world may change: 0.5.6's shift, with 1-2 mechanisms
redrawn and the hidden causes' base rates moved. ASM is not told whether or when. Does it notice that its causal
knowledge is out of date, revise what changed, and keep what did not? And when nothing changed, does it leave its
knowledge alone?

## The mechanism (`asm/causal_layer.py`: timestamps, `revise`)
- **Timestamps:** every record is timestamped.
- **Per-variable detection:** for each variable, `revise` looks for a split time on a 10-point grid, summing over its
  current parent configurations and over the design and passive streams. The statistic is the Bernoulli
  log-likelihood gain of two segments over one (each at least 30 records). A change is accepted when the gain exceeds
  a BIC penalty: half a log record count per extra parameter, plus the log of the number of candidate splits.
- **If any variable changed:**
  - the world's change time is the median of the flagged times;
  - the records before it become a transferred prior (0.5.6), so each variable's own estimate uses the records after
    it, with the old knowledge counting where the two periods agree and discounted where they do not;
  - the world model's passive roots use the records after the change;
  - the graph keeps all the evidence.
- **Otherwise** nothing changes.
- **Tests:** `tests/test_alpha8_causal_layer.py` (19):
  - a flipped mechanism is flagged and revised (toward .2), while an unchanged one is kept (within .06);
  - with no change, no alarm is raised.
- **Reproducibility:** the layer is unchanged until `revise` runs. 0.5.6's and 0.5.7 v2's committed development
  worlds 0-9 reproduce exactly.

## The battery (`benchmarks/causal_revision.py`; analysis and gate `benchmarks/causal_revision_analyze.py --gate`)
- **The stream:** 20 rounds of 50 passive and 20 design records (0.5.3's controlled designs, fused mechanisms,
  interaction tests). In 2 of 3 worlds (decided per seed) the world then changes, and 5 more rounds of 60 passive and
  20 design records follow.
- **Arms,** all answering in the final world:

  | arm | what it does |
  |---|---|
  | `revision` | `revise` before answering |
  | `no_revision` | keeps every record |
  | `recent_only` | every variable keeps the last 25% of the stream |
  | `oracle_time` | every variable keeps the records after the true change time; it knows when, not what |
- **Queries:** 0.5.5's, with exact truth.
- **Scores:** error on single and joint queries; mechanism error on changed and unchanged variables. Paired per-world
  differences (arm − revision), 95% bootstrap.

## Development (additive worlds 0-199, seen; `benchmarks/results/causal_revision/development*/`)
- **v1, per-variable hard revision** (`development/`):
  - no false alarms (0 of 66 unchanged worlds);
  - a change flagged in 95 of 134 changed worlds, but only 83 of 193 changed variables;
  - beats no_revision; loses to recent_only in changed worlds (.049 vs .041), because the background shift moves many
    mechanisms a little, unflagged.
- **v2, one world-level change point** (`development2/`): detection fell to 40 of 134, since the penalties of
  unchanged variables dilute the evidence. Rejected.
- **v3, as pre-registered: per-variable detection, the median time, soft transfer for all variables**
  (`development3/`):

  | condition | revision | no_revision | recent_only | oracle_time |
  |---|---|---|---|---|
  | changed worlds (134), single | .0439 | .0663 | .0400 | .0394 |
  | changed worlds, joint | .0495 | .0719 | .0474 | .0470 |
  | changed worlds, mechanisms changed | .116 | .260 | .114 | .091 |
  | changed worlds, mechanisms unchanged | .056 | .056 | .065 | .070 |
  | unchanged worlds (66), single | .0232 | .0232 | .0355 | .0232 |

  - Detection: 95 of 134 changed worlds; 0 of 66 unchanged.
  - All worlds, arm − revision:
    - no_revision: +.015 [.012, .018] single, +.015 [.011, .019] joint;
    - recent_only: +.0015 [−.0005, .0035] single, +.0028 [.0006, .0051] joint;
    - oracle_time: −.003 single.
  - The 25% window happens to match where the change sits (80% into the stream). It is a favourable window for that
    baseline; a real system does not know it.

The interaction family is not run in development; it is the generalization test.

## Held-out worlds (generated only after this commit)
- additive: seeds 90000-90299 (300 worlds);
- interaction: seeds 91000-91299 (300 worlds).

Analysed with `causal_revision_analyze.py --gate` (`gate_g58`, committed with this file). Nothing is dropped or re-run.

## Gate G58 (all must hold, in each family; differences are arm − revision, 95% intervals)
- **Changed worlds:**
  - better than no_revision on single and joint queries and on changed mechanisms (intervals above 0);
  - single queries not worse than oracle_time by more than .01.
- **Unchanged worlds:**
  - better than recent_only on single and joint queries (intervals above 0);
  - a change flagged in at most 10% of them.
- **All worlds:**
  - better than no_revision on single and joint queries;
  - not worse than recent_only by more than .005.

That is 11 criteria per family, 22 in all.

## Limitations, stated in advance
- **One change per stream,** at one point, and a shift of the 0.5.6 kind.
- **Changes in the graph's edges are not targeted.**
- **The recent-only window size is fixed in advance.**
- **Lab worlds,** binary variables.

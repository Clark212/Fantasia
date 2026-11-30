# 0.5.8 Causal Knowledge Revision: noticing that the world changed (gate G58 passed, 2026-11-30)

**G58 passed on 600 held-out streams in two families; milestone 0.5.8 is reached.** It is recorded as
`promoted_in_progress`; `asm.__version__` is unchanged. This is part of the owner's run: 0.5.8 → 0.5.9 → the third
0.4.9 attempt → 0.6.0.

## Objective
ASM learns from one continuing stream. Partway through, the world may change: 1-2 mechanisms are redrawn and the hidden
background shifts. ASM is not told whether or when. It should notice that its causal knowledge is out of date, revise
what changed, keep what did not, and leave its knowledge alone when nothing changed.

## Implementation (`asm/causal_layer.py`: timestamps, `revise`)
- **Timestamps:** every record is timestamped.
- **Per-variable detection:** for each variable, `revise` looks for a split time on a 10-point grid. The statistic is
  the Bernoulli log-likelihood gain of two segments over one, summed over its current parent configurations and over
  the design and passive streams. A change is accepted above a BIC penalty.
- **If any variable changed:**
  - the world's change time is the median of the flagged times;
  - the records before it become a transferred prior (0.5.6), so every variable's own estimate uses the records after
    it, with the old knowledge counting where the two periods agree and discounted where they do not;
  - the world model's passive roots use the records after the change.
- **Reproducibility:** nothing changes until `revise` runs; committed batteries reproduce exactly.
- **Tests:** `tests/test_alpha8_causal_layer.py` (19). A flipped mechanism is flagged and revised while an unchanged
  one is kept, and no alarm is raised without a change.
- **Battery:** `benchmarks/causal_revision.py`; analysis and gate: `benchmarks/causal_revision_analyze.py --gate`.
- **Pre-registration:** `benchmarks/preregistration/causal_revision_study.md`, commit dca2416.
- **Development** (additive worlds 0-199). Two designs were tried and rejected:
  - per-variable hard revision lost to the recent-window baseline in changed worlds, because the background shift
    moves many mechanisms a little, unflagged;
  - one world-level change point detected too few changes (40 of 134).

## Results: held-out streams (`benchmarks/results/causal_revision/heldout/`)
- **The streams:** 300 per family (additive 90000-90299, interaction 91000-91299), about two thirds of which change.
- **The comparisons:** no revision keeps every record; recent-only keeps the last 25% of the stream; the oracle keeps
  only the records after the true change time.

| family | condition | revision | no revision | recent only | oracle time |
|---|---|---|---|---|---|
| additive | changed (194), single error | .0446 | .0685 | .0415 | .0403 |
| additive | unchanged (106), single error | .0220 | .0220 | .0361 | .0220 |
| additive | all (300), single error | **.0366** | .0520 | .0396 | .0338 |
| additive | changed, mechanisms changed | .135 | .321 | .142 | .113 |
| interaction | changed (196), single error | .0420 | .0683 | .0384 | .0377 |
| interaction | unchanged (104), single error | .0207 | .0203 | .0338 | .0203 |
| interaction | all (300), single error | **.0346** | .0517 | .0368 | .0317 |
| interaction | changed, mechanisms changed | .128 | .324 | .124 | .103 |

**Detection:**
- a change found in 148 of 194 (additive) and 154 of 196 (interaction) changed streams;
- false alarms in 0 of 106 and 1 of 104 unchanged streams.

### Gate G58 (`heldout/gate.txt`): all 22 criteria hold
Error of the arm minus revision's, 95% bootstrap:

| criterion | additive | interaction |
|---|---|---|
| changed worlds: beats no revision, single | +.024 [.021, .027] | +.026 [.023, .030] |
| changed worlds: beats no revision, joint | +.025 [.021, .029] | +.029 [.025, .034] |
| changed worlds: beats no revision, changed mechanisms | +.186 [.156, .217] | +.196 [.166, .226] |
| changed worlds: within .01 of the oracle, single | −.004 [−.006, −.002] | −.004 [−.006, −.003] |
| unchanged worlds: beats recent only, single | +.014 [.012, .016] | +.013 [.011, .015] |
| unchanged worlds: beats recent only, joint | +.016 [.013, .020] | +.015 [.013, .018] |
| unchanged worlds: false alarms ≤ 10% | 0% | 1% |
| all worlds: beats no revision, single | +.015 [.013, .018] | +.017 [.014, .020] |
| all worlds: beats no revision, joint | +.016 [.013, .019] | +.019 [.015, .022] |
| all worlds: not worse than recent only by .005, single | +.003 [.001, .005]: better | +.002 [.001, .004]: better |
| all worlds: not worse than recent only by .005, joint | +.005 [.003, .007]: better | +.004 [.002, .005]: better |

## What it shows, and what it does not
- **ASM notices changes in its world and revises its causal knowledge.** Changed mechanisms' error falls from .32 to
  .13.
- **It leaves knowledge alone when nothing changed** (1 false alarm in 210 unchanged streams).
- **Over all streams it beats both keeping everything and a fixed forgetting window.** It does not need to know
  whether or when a change happened.
- **In changed streams a fixed window cut near the true change point is slightly better** (by .003-.004). So is the
  oracle that knows the change time.
- **About a fifth of the changes go undetected.**

## Limitations
- **One change per stream,** at one point, and a shift of the 0.5.6 kind. Changes in the graph's edges are not
  targeted.
- **Lab worlds,** binary variables.
- **The causal layer is in-memory,** not in the snapshot.

## Regression
- `test_alpha8_*`: 659 passed, 3 skipped.
- Historical `tests/`: 470 passed, 1 skipped.

## Next
- **0.5.9 Causal Stage Closure:** a pre-registered check that the Stage 5 components work together.
- **Then** the third 0.4.9 attempt, then 0.6.0.

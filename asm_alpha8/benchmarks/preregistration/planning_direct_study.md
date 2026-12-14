# Pre-registration: 0.6.7 gate G67d, changed-world planning with direct plan evaluation (2026-12-14)

Written and committed before any held-out world below is run. Nothing of lithium has been learned or scored; only its
structure was read (`results/planning_reliability/bnrep_scan.json`: 45 usable binary variables, 30 distinct worlds of
40). Lab bases 15200-15279 have never been used.

**The owner's decisions:**
- 2026-12-14: keep 0.6.7 open, and choose a different research approach before touching the held-out sets. The
  approach chosen is direct plan evaluation.
- 2026-12-14: "A", which means:
  - an opt-in library method with tests;
  - this pre-registration, with G67's C4 and C5 rules plus stable and revert checks;
  - one run on lithium and lab 15200+.

**Background:** G67 passed 28 of 32 checks. C4 and C5, planning in changed worlds against unbounded memory, failed.
The development record for this attempt is `benchmarks/results/planning_reliability/development_d/README.md` (G67b and
G67c are in `development_b/` and `development_c/`).

## The candidate (all opt-in; nothing becomes a default)
- **Memory:** `CausalLayer.consolidate(split=True)` (G67b) on 0.6.6 Track 1's changed stream.
- **Planning:** `CausalLayer.plan_report(..., fallback="direct")`.
  - An identified plan (established ancestors and a predicted gain > .05) is kept.
  - Otherwise the plan is `CausalLayer.direct_plan`: the single setting with the highest add-half-smoothed
    P(y = goal | do(x = a)), read from the goal's own active design records.
- **Designs:**
  - goal known: `next_design(goal=y)`, battery arm `split_goal_mixed`;
  - goal revealed: today's coverage designs plus G67's top-up round, battery arm `split_topup_goal_mixed`.
- **The battery uses the library methods.** The development records reproduce exactly with them: lab 15100-15105
  changed streams and 15100-15103 top-up, compared record for record.

## The control
Unbounded memory with today's coverage designs and the model's plan: arm `all`, as in G67's C4 and C5.

## Data (held-out)
| set | bases | notes |
|---|---|---|
| lab | 15200-15279 (80) | CAP2's lab family, never used (G67 also used 80 lab bases) |
| lithium | 0-39 (40) | bnRep, binary; held out in `bnrep_selection_b.json` since 2026-12-10, never used |

lithium.bif is the file converted by `tools/bnrep_to_bif.py`. Its SHA-256 is `680c4e78...` (in
`results/planning_reliability/bnrep_sha256.txt`), and it is checked before the run.

## The runs (`results/planning_reliability/heldout_d/`; `PYTHONHASHSEED=0 python3 -P -s`)
Per set D: `bash benchmarks/results/planning_reliability/heldout_d/run.sh <D> <lab | lithium.bif> <bases>`. It
writes:
- `stream_D.jsonl`: `--stream --arms=all,consolidated_goal,split_goal,split_goal_mixed`;
- `topup_D.jsonl`: `--stream --arms=all,split_topup_goal,split_topup_goal_mixed`;
- `revert_D.jsonl`: `--stream --revert --arms=all,split_goal,split_goal_mixed` (the change is undone at 3/4 of the
  stream);
- `stable_D.jsonl`: `--stream --stable --arms=all,split_goal,split_goal_mixed` (no change).

There are 3 goals per world.

The gate: `python3 benchmarks/planning_gate_d.py <heldout_d dir> lab lithium --json=<dir>/gate.json`.

## Gate G67d (all 12 checks must pass)
Delta is the control's regret less the candidate's, per world (the mean over its goals), with a 95% bootstrap interval
(10,000 resamples, seed 0). "Pooled" means the 120 worlds of both sets together. These rules are G67's, unchanged:
- "better": the pooled lower bound is > 0;
- "no loss": the pooled lower bound is > −.02 and the mean is ≥ 0;
- every per-set check: the lower bound is > −.02.

| check | rule |
|---|---|
| D1 changed world, goal known: all − split_goal_mixed (G67's C4) | pooled better; each set lower > −.02 |
| D2 changed world, goal revealed: all − split_topup_goal_mixed (G67's C5) | pooled no loss; each set lower > −.02 |
| D3 changed then reverted: all − split_goal_mixed | pooled no loss; each set lower > −.02 |
| D4 stable world: all − split_goal_mixed | pooled no loss; each set lower > −.02 |

Each check is pooled plus 2 sets, so 4 checks × 3 = 12.

**The axes covered:**
- structural: two structures;
- compositional: changed, reverted and stable streams;
- external replication: every per-set check on lithium.

The environmental, intervention, negative-transfer and calibration axes were gated by G67 (C6-C10, passed). G67d
does not re-test them.

**Reported, not gated:**
- the candidate against G67b's split alone, paired (split_goal and split_topup_goal), and against G67's consolidation
  (consolidated_goal);
- the share of unidentified plans, where the fallback can act.

## Rehearsal on development data (before this file was committed)
`planning_gate_d.py` on `development_d/` (lab 15100-15139, onlinerisk, inverters, asia 0-39; 160 worlds) gives 20 of
20 (4 sets). Pooled:

| check | mean | interval |
|---|---|---|
| D1 | +.012 | [.005, .022] |
| D2 | +.005 | [.001, .011] |
| D3 | +.009 | [.004, .016] |
| D4 | +.005 | [.001, .011] |

The lowest per-set bound is D2 on lab, at −.005. Against split alone: changed +.0025 [−.0002, .006], top-up +.0028
[−.0004, .0067], revert −.0008 [−.002, −.0001], stable −.0009 [−.002, −.0001]. No threshold was set after these
numbers: every rule is G67's.

## Risks named before the run
- **The gain over unbounded memory is small** (about .01). D1's pooled "better" may miss on fresh worlds even if the
  method helps; G67's lab C4 rehearsal also passed on development data and failed held-out.
- **lithium's headroom is unknown.** If no action moves its goals, its deltas are 0, its per-set checks pass
  trivially, and D1's pooled check rests on lab. This is reported as such.
- **The edge over split alone is not significant on development data.** A pass is evidence for the combination
  against unbounded memory, not for direct planning over split.

## Recording
- **A pass:** G67d passed. The changed-world checks G67 failed pass on fresh data with this candidate. Whether 0.6.7
  is then recorded as reached is the owner's decision, because G67's other 28 checks were passed by a candidate
  without split or the fallback. Nothing becomes a default.
- **A failure:** the work stops for the owner's decision; 0.6.7 stays open.
- **Records:** the report goes in `asm_alpha8/STAGE6_PLANNING_RELIABILITY_0_6_7_D.md`, and the progress entry in
  `progress.json`.

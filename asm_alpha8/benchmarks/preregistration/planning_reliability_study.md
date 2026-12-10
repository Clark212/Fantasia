# Pre-registration: 0.6.7 Planning Reliability & Generalization, gate G67 (2026-12-10)

Written and committed before any held-out world below is run. Nothing of bankruptcy or onlinerisk has been learned
or scored; only their structure was read (`results/planning_reliability/bnrep_scan.json`: 9 and 84 usable variables,
36 distinct worlds of 40 each). Lab bases 15100-15179 have never been used.

**The owner's decisions (2026-12-10):**
- 0.6.7 is Planning Reliability & Generalization;
- the 0.6.6 planning loss is folded into it;
- the external data come from bnRep;
- both settings are gated: the goal known before the experiments, and the goal revealed at the end.

The proposal: `asm_alpha8/STAGE6_PLANNING_RELIABILITY_0_6_7_PROPOSAL.md`. Development:
`benchmarks/results/planning_reliability/development/README.md`.

## The candidate (all opt-in; nothing becomes a default)
- **Goal known:** `CausalLayer.next_design(variables, goal=y)`. Each round targets the least-covered of the goal and
  its established ancestors, and randomizes the rest. Plans come from `CausalLayer.plan_report` (`plan_dist`, joint
  with `max_vars=2`).
  - "identified" means the plan's variables are established ancestors of y and the predicted gain over doing nothing
    exceeds .05.
- **Goal revealed at the end:** today's coverage designs. Then, if the plan is not identified, one round of 20
  goal-directed design records (and 100 passive) is spent; otherwise nothing more.
  - The control spends that round on today's coverage choice for every goal, so it never has less data.
  - Battery arms `topup_goal` and `topup_coverage` (`planning_battery.topup`).
- **Changed worlds:** 0.6.6 Track 1's stream with `CausalLayer.consolidate` and the candidate's designs.
- **Not in the candidate:** `level_correction` (a development trade-off: fewer false identifications, slightly more
  regret). No arm, no criterion.

## Data (held-out)
| set | bases | notes |
|---|---|---|
| lab | 15100-15179 (80) | CAP2's lab family, never used |
| bankruptcy | 0-39 (40) | bnRep, never used; MAX_STATES 4 |
| onlinerisk | 0-39 (40) | bnRep, never used; MAX_STATES 4 |

The bnRep BIF files are those converted by `tools/bnrep_to_bif.py` (hashes in
`results/planning_reliability/bnrep_sha256.txt`; checked before the run).

## The runs (`results/planning_reliability/heldout/`; `PYTHONHASHSEED=0 python3 -P -s`)
Per set D: `bash benchmarks/results/planning_reliability/heldout/run.sh <D> <lab | network.bif> <bases>`. This is the
rehearsal's `run.sh`, with the output directory changed. It writes:
- `single_D.jsonl`: `--arms=coverage,goal,random,topup_coverage,topup_goal`;
- `joint_D.jsonl`: `--joint --arms=coverage,goal`;
- `stream_D.jsonl`: `--stream --arms=all,consolidated,consolidated_goal,consolidated_topup_goal`.

The single and joint conditions are 0.6.1's four (passive data from the same or a shifted environment × perfect or
off-target tools at .5), at 4, 8 and 16 rounds of 20 design records (100 passive per round). There are 3 goals per
world.

The gate: `python3 benchmarks/planning_gate.py <heldout dir> lab bankruptcy onlinerisk --json=<dir>/gate.json`.

## Gate G67 (all checks must pass)
Delta is the control's regret less the candidate's, per world: the mean over its goals and the conditions in scope,
with a 95% bootstrap interval (10,000 resamples, seed 0). "Pooled" means the 160 worlds of the three sets together.
"Better" means the pooled lower bound is > 0. "No loss" means the lower bound is > −.02 and the mean is ≥ 0. Every
per-set check means the lower bound is > −.02.

| check | rule |
|---|---|
| C1 goal known, single plans: coverage − goal | pooled better; each set no loss |
| C2 goal known, joint plans: coverage − goal | pooled better; each set no loss |
| C3 goal revealed: topup_coverage − topup_goal | pooled better; each set no loss |
| C4 changed world, goal known: all (unbounded memory, today's designs) − consolidated_goal | pooled better; each set no loss |
| C5 changed world, goal revealed: all − consolidated_topup_goal | pooled no loss; each set no loss |
| C6 environmental: C1 on shifted passive data only | pooled no loss |
| C7 intervention: C1 with off-target tools only | pooled no loss |
| C8 negative transfer, per set, two parts: easy goals (the random-experiment arm's regret < .01) and goals with no headroom (not plannable) | the candidate's mean regret there is at most .01 more than coverage's |
| C9 calibration, per set: Brier score of "identified" as a forecast of "best" | goal ≤ coverage + .02 |
| C10 pooled, plannable goals (some action beats doing nothing by > .05) | P(best \| identified) > P(best \| not identified) |

There are 32 checks: C1-C5 have 4 each (pooled plus three sets); C6, C7 and C10 have 1 each; C8 has 6; C9 has 3.

**The six axes:**
- structural: three structures (lab, bankruptcy, onlinerisk);
- environmental: C6;
- intervention: C7;
- compositional: C2 (joint plans) and C4, C5 (changed worlds);
- negative transfer: C8;
- external replication: every per-set check on bankruptcy and onlinerisk.

**Reported, not gated:**
- random experiments − goal (a control);
- consolidated − all (the 0.6.6 loss, for reference);
- regret, best rate, identification and abstention per condition (`planning_analyze.py`);
- level_correction (development only).

## Decided on the development rehearsal (before this file was committed)
The rehearsal ran the held-out commands on development sets (lab 15000-15019, nanomaterials1 and nanomaterials2, 0-19;
`results/planning_reliability/development/rehearsal/`, `gate.json`). Two changes followed:
- **C8:** the draft selected goals where coverage's own regret was < .01. That favours coverage by regression to the
  mean: the mirror selection, by the candidate's own regret, gives −.124 on lab. Goals are now selected by the
  independent random-experiment arm, plus goals with no headroom.
- **Lab bases, 40 → 80:** C4 and C5 on lab over 20 worlds have lower bounds of −.024 and −.023. On G66's 40 lab bases
  the same comparisons are +.023 [.005, .045] and +.004 [−.018, .028]. The external networks have only 36 distinct
  worlds each, so they stay at 40.

With these, the rehearsal gives 30 of 32; the misses are C4 and C5 on lab, as above. No threshold was changed.

## Risks named before the run
- **External headroom is unknown.** If no action moves the goals (as in adhd), every delta is 0, C1-C4's pooled
  "better" rests on lab, and per-set checks pass trivially. This is reported as such.
- **C3 depends on how often plans are unidentified**; on nanomaterials1 the gain was small (+.005).
- **C4 and C5 on lab are close to their margin** (above).
- **C9:** "best" includes goals where every action ties, so the Brier score is high for both arms.

## Recording
A pass makes 0.6.7 **reached** (lab and external), recorded in `progress.json` (`promoted_in_progress`,
`externally_validated`). Nothing becomes a default (the owner's 0.6.6 restriction), and the version is unchanged. A
failed check stops the work for the owner's decision. The report goes in
`asm_alpha8/STAGE6_PLANNING_RELIABILITY_0_6_7.md`.

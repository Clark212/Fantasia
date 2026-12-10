# 0.6.7 Planning Reliability & Generalization: gate G67 not passed (28 of 32), 2026-12-10

**The result:** 0.6.7 is **not reached**. The work stops here for the owner's decision.
- **Both settings work for planning in a fixed world:**
  - goal known in advance: lab −.075 regret, onlinerisk −.016;
  - goal revealed at the end: lab −.017, onlinerisk −.003.
- **In changed worlds** (the 0.6.6 planning loss), the candidate removes most of the consolidation loss. It does not
  beat unbounded memory, though, and on onlinerisk its lower bounds pass the pre-registered margin.
- **bankruptcy has no headroom:** every delta on it is exactly 0, the risk named before the run.

The pre-registration: `benchmarks/preregistration/planning_reliability_study.md` (commit c168639, before any held-out
world). Records: `benchmarks/results/planning_reliability/heldout/` (`gate.json`; `run.sh`, `run.log`). Development:
`benchmarks/results/planning_reliability/development/README.md`. The proposal:
`STAGE6_PLANNING_RELIABILITY_0_6_7_PROPOSAL.md`.

## What was built (all opt-in; nothing is a default, the owner's 0.6.6 restriction)
- `CausalLayer.next_design(variables, goal=y)`: a goal-directed design. It targets the least-covered of the goal and
  its established ancestors, and randomizes the rest.
- `CausalLayer.plan_report(y, variables, desired, margin=.05, max_vars=1)`: the plan, its predicted gain over doing
  nothing, and whether it is identified. Identified means its variables are established ancestors of y and the gain
  is above the margin.
- `plan_dist(..., max_vars=2)`: joint plans. The default of 1 is unchanged.
- `CausalLayer(level_correction=True)`: Bonferroni over a multi-level pair's level pairs and values. Development only;
  it is not in the candidate (a trade-off, below).
- Benchmarks:
  - `planning_battery.py` (single and joint plans, the 0.6.6 changed stream, the goal-revealed top-up);
  - `planning_analyze.py`;
  - `planning_gate.py`;
  - in `multilevel_causal.learn`: `goal=` and `design='random'`.
- Tests: `tests/test_alpha8_planning_067.py` (4 tests).
- External data: bnRep (CRAN, MIT; `results/planning_reliability/README.md`). bankruptcy and onlinerisk were drawn as
  held-out before any development.

## Held-out result (lab 15100-15179, bankruptcy 0-39, onlinerisk 0-39; 160 worlds)
Delta is the control's regret less the candidate's (positive = the candidate is better), with a 95% bootstrap interval.

| check | pooled | lab | bankruptcy | onlinerisk | pass |
|---|---|---|---|---|---|
| C1 goal known, single | +.042 [.031, .053] | +.075 [.058, .094] | 0 | +.016 [.004, .033] | 4/4 |
| C2 goal known, joint | +.054 [.040, .069] | +.096 [.074, .121] | 0 | +.023 [.007, .041] | 4/4 |
| C3 goal revealed (top-up) | +.009 [.006, .013] | +.017 [.010, .023] | 0 | +.003 [.000, .006] | 4/4 |
| C4 changed, goal known, vs unbounded memory | +.003 [−.006, .012] **(needs > 0)** | +.008 [−.007, .024] | 0 | −.005 **[−.023, .013]** | 2/4 |
| C5 changed, goal revealed, vs unbounded memory | −.002 [−.011, .007] **(needs mean ≥ 0)** | +.000 [−.014, .016] | 0 | −.009 **[−.031, .012]** | 2/4 |
| C6 shifted passive data (C1) | +.042 [.030, .054] | | | | 1/1 |
| C7 off-target tools (C1) | +.034 [.023, .046] | | | | 1/1 |
| C8 negative transfer, easy goals and no-headroom goals | | −.001, −.005 | 0, 0 | −.001, −.000 | 6/6 |
| C9 Brier of "identified" (coverage → goal) | | .522 → .487 | .939 → .693 | .758 → .688 | 3/3 |
| C10 P(best \| identified) vs P(best \| not), plannable | .706 vs .430 | | | | 1/1 |

**Reported, not gated:**
- **The 0.6.6 loss on fresh worlds** (consolidated − unbounded memory, today's designs): lab −.021 [−.038, −.002],
  onlinerisk −.011 [−.034, .011]. The candidate's designs on consolidated memory recover lab +.029 [.014, .044] and
  onlinerisk +.006 [.001, .013] (goal known), or lab +.021 [.010, .033] and onlinerisk +.002 [.000, .006] (revealed).
  That recovery is about the size of the loss, not more.
- **Random experiments − goal:** lab +.083, onlinerisk +.015, bankruptcy 0.
- **Identification:**
  - with the goal known, plannable goals are identified .89 (lab) and .88 (onlinerisk) of the time, against .27 and
    .32 for today's planner;
  - abstention on goals no action can help is .69 and .85, against .92 and .97. Goal-directed testing finds more
    edges, some false.

## Why C4 and C5 fail
- In a changed world, goal-directed designs on consolidated memory bring regret back to about unbounded memory's
  level: lab +.008 and +.000; onlinerisk −.005 and −.009.
- The pooled rule needed a gain (C4) or a mean of at least 0 (C5), and onlinerisk's intervals (40 worlds) reach past
  −.02.
- **The cause:** unbounded memory keeps every record after the change too. Consolidation discards stale epochs for
  the changed variable, and goal-directed designs only re-learn what the goal needs. They spend no more than that.
- In development the comparison was +.023 (lab 13000-13039) and +.065 (alarm); on fresh lab worlds it is +.008.
- **Known before the run:** the rehearsal named C4 and C5 on lab as close to the margin. Lab passed with 80 worlds;
  onlinerisk did not.

## Limits
- **bankruptcy:** no action moves any goal by more than .05, so every check on it passes trivially (all deltas 0).
  External replication rests on onlinerisk alone.
- **False identification:**
  - on adhd (development), identified plans for goals nothing can move rested on false edges;
  - `level_correction` halves those with perfect tools but costs regret (lab −.009, joint −.016), so it was left out;
  - off-target tools that push the goal itself stay undetected (CAP3's limit).
- **Abstention:** declining to act on an unidentified plan is usually worse than acting. The candidate reports
  identification and asks for data when the goal comes late; it never declines.
- **Not built:** a probability that the plan is the best action (proposal mechanism 2), and the graph-knowing oracle
  control.

## Next (the owner's call)
- **(a)** Accept and record 0.6.7 as not reached (open), keeping the single, joint and goal-revealed results as
  evidence.
- **(b)** A second attempt at the changed-world condition. For example:
  - after a detected change, spend designs on re-learning stale variables in proportion to their value for the goal;
  - or keep a stale epoch's records for the variables the change did not touch.

  Then run G67's C4 and C5 again on fresh worlds and a fresh external network.
- **(c)** Narrow the gate's changed-world requirement to "no loss against unbounded memory" (non-inferiority). That
  is a change of the acceptance rule, so only the owner can make it, and only for a new run on fresh data.

Runs used `PYTHONHASHSEED=0 python3 -P -s` (as G66). Tests: `tests/test_alpha8_planning_067.py`,
`test_alpha8_causal_layer.py`, `test_alpha8_consolidation_066.py` and `test_alpha8_neural_policy.py` pass (38 of
38). The full `test_alpha8_*` suite was stopped at 30 minutes on the loaded machine; it is to be re-run.

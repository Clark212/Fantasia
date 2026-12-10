# 0.6.7 development records (2026-12-10; development only, no held-out data)

Battery: `benchmarks/planning_battery.py`; summary: `benchmarks/planning_analyze.py <records> <arm a> <arm b>` (paired
difference a − b in regret, so positive means b is better; 95% bootstrap interval over worlds). All runs use
`PYTHONHASHSEED=0 python3 -P -s`. Data: lab bases 15000-15019 (fresh for development) and 13000-13039 (G66's, now
used); bnRep development networks adhd, nanomaterials1 (bases 0-19); asia 0-39 and alarm 0-19 (used).

## Records
| file | what |
|---|---|
| v1_*, v2_* | first battery versions (coverage vs goal-directed designs; v2 adds `plannable`, `cautious`) |
| v3_* | `plan_report` also needs a predicted gain over doing nothing (> .05) |
| v4_* | arms coverage, goal, random, coverage_lc, goal_lc (`level_correction`) |
| diag_ident.py, diag_ident_adhd*.txt | where a plan is "identified" but nothing helps: is the cause real? |
| stream_* | 0.6.6 Track 1's changed stream: unbounded vs consolidated memory, with goal-directed designs |
| joint_* | `--joint`: plans of up to two variables |
| topup_* | the goal revealed at the end, then one more round of 20 design records |
| rehearsal/ | G67's held-out commands (`run.sh`) and gate (`benchmarks/planning_gate.py`) on development sets |

## Findings
1. **Goal-directed designs** (`next_design(goal=y)`: the least-covered of the goal and its established ancestors)
   lower regret against today's coverage designs, with the same budget:
   - lab +.081 [.037, .130] (v4), nanomaterials1 +.027 [.014, .041];
   - joint plans, lab +.089 [.042, .141];
   - adhd has no headroom (every true effect among its observed variables is 0, so all arms have regret 0).
2. **The 0.6.6 planning loss** (stream_*; the loss reproduces exactly: asia −.0312 [−.0634, −.004], lab −.0261):
   consolidated memory with goal-directed designs, against unbounded memory with today's designs:
   lab +.023 [.005, .045], asia +.001 [−.010, .011], alarm +.065 [.022, .113]. Joint, lab: +.006 [−.033, .037].
3. **The goal revealed at the end** (topup_*): one extra round of 20 records, goal-directed and spent only when the
   plan is not identified, against the control (the round always spent on coverage):
   - in the changed stream, consolidated + goal top-up against unbounded memory: lab +.004 [−.018, .028], asia +.003
     [−.000, .010], alarm +.042 [−.003, .091]; consolidated + coverage top-up stays worse (lab −.016, asia −.015,
     alarm −.059);
   - single worlds: lab +.038 [.016, .064], nanomaterials1 +.005 [.002, .009] (15 worlds when written).
   - joint plans, nanomaterials1: goal-directed +.026 [.014, .040]; with level_correction −.001.
4. **False "identified" plans** (diag_ident): on adhd, every identified plan whose goal no action can move rests on
   a false edge (57 of 57).
   - The multi-level contrast takes the largest of all level pairs and values but corrects only over variable pairs.
     `CausalLayer(level_correction=True)` (opt-in) adds the Bonferroni factor; with perfect tools the false cases fall
     from 21 to 2.
   - The other 28 come from off-target tools that push the goal itself (CAP3's known limit; these variables are
     associated passively, so `corroborate` cannot catch them).
   - **Cost:** regret goal vs goal_lc −.009 [−.019, .000] (lab), −.002 (nanomaterials1), joint −.016 [−.032, −.003].
     Abstention on unplannable goals rises (lab .56 → .69, adhd .60 → .79). Not in the candidate; reported as a
     trade-off.
5. **Abstaining is not free:** `cautious` (not acting on unidentified plans) is usually worse than acting anyway,
   because an arbitrary action often still helps. So the candidate reports identification and, when the goal is
   revealed late, asks for one round of goal-directed data; it does not decline to act.
6. **Random experiments** (a control) are slightly better than today's coverage choice on lab (+.016 [.002, .036]),
   level on nanomaterials1.

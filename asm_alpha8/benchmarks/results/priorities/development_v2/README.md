# 0.6.2 second attempt, development: budget and headroom (2026-12-18)

The owner (2026-12-18): a second 0.6.2 attempt with G62's criteria; the new arm `quality` (experiment value weighted by
evidence quality, `CausalLayer(design_priority='quality')`, implemented in parallel, uncommitted when these runs were
made: `quality_code_at_run.diff`); a 5-round budget for every arm; held-out network earthquake (bnRep), untouched here.
All worlds below are used data (G62's development and held-out andes worlds).

## Battery changes (default output unchanged)
- `benchmarks/priority_battery.py`: `--rounds=N` (default 10), `--per-round=N` (default 20), `--arms=...` (default
  coverage,value,random; `quality` only when asked).
- `benchmarks/multilevel_causal.py` `learn(..., per_round=20)`: the design records per round (was the literal 20).
- `benchmarks/priority_analyze.py --arm=quality`: scores that arm in place of value (default unchanged; G62's
  `heldout_andes/gate.json` re-scores byte-identically, 19 of 22).
- Verified identical to committed records: G62 lab 100 and child 200 (`results/priorities/development/`), and G61d
  lab 0 (`results/strategy_hardening/development_v4/`, practice mode, `--fresh=100`).

## Runs (PYTHONHASHSEED=0 python3 -P -s, 3 processes)
- `run.sh`: 5 rounds x 20 on lab, alarm, water, pigs, hailfinder 100-139 (`--max-states=4`); child, munin, hepar2
  200-239 and andes 0-39 (6). `parts/`, `log.txt`. Scored by `score.py` -> `analysis_5x20.txt` (40 worlds; headroom
  against G62's 10x20 records of the same worlds).
- `run_budget.sh`: the same 100 design records as 10x10 and 20x5, on lab, alarm 100-129, munin, hepar2 200-229,
  andes 0-29. `budget/`, `log_budget.txt`. Scored by `score_budget.py` -> `analysis_budget.txt` (30 worlds; 5x20 and
  G62's 10x20 on the same worlds for reference).
- About 5-10 s per world for three arms.

## Findings
- **At 5x20 no target rule changes anything.** Every variable gets its own round, so value and quality equal coverage:
  P1 and P2 differences are 0 on all nine networks (8 of 11 each; P1-P3 fail for lack of any difference).
- **At equal budget split into more, smaller rounds (10x10, 20x5), the rules do act** (allocations differ from
  coverage in 83-100% of world-conditions) **but do not help:** value is level (P1 −.011 to +.000), quality gains a
  little regret on lab (+.009 [.0025] at 10x10, +.012 [.0015] at 20x5) but costs tv, and fails P4 (off-target tools,
  same environment) on andes, hepar2, lab and munin. Best counts: value 8/11, quality 8/11; nothing reaches 11/11.
- **G62's own 10x20 still gives the only clear gains** (alarm 11/11, lab and munin 9/11); andes and hepar2 lose regret
  there (4/11, 2/11).
- **Headroom:** halving the budget raises coverage's regret (lab .135 -> .145, andes .014 -> .029, hepar2 .023 ->
  .036) but not its tv, which is about the same or lower at 100 records (lab .155 -> .146, hepar2 .108 -> .101).

## The owner's decision (2026-12-19): "1"
The second attempt is recorded as not reached, with no gate run. 0.6.2 stays open (`progress.json` `open`).
`design_priority='quality'` and the battery options stay opt-in. earthquake (bnRep) and lab 18000-18149 stay fresh
for a later study.

# 0.6.2 b development: a competing design rule, 'voi' (expected drop in do-query variance), at 5 rounds (2026-12-18)

Development only, used worlds (lab 100-129; andes, munin, hepar2, alarm 100-129), arms coverage, value, voi, 5 rounds
(100 design records, 1000 passive), `--max-states=6`, PYTHONHASHSEED=0. `run.sh` made the records; `analysis.txt` is
`python3 -P -s benchmarks/priority_dev_compare.py <this dir>`.

**The rule (`CausalLayer(design_priority='voi')`, `design_voi`, opt-in):** for each variable v, the expected drop in
the sampling variance of its mechanism cells from one more round (20 records spread over its parent configurations),
times 1 + the variables it reaches, plus 'value''s discovery term. Records count by quality: design records where a
tool known to push v was set count half; a root's passive records add their count only while they agree with its
design records (chi-square p >= .01) and never under passive_fusion='none'. The choice uses half of min_support, as
'value'.

**Result: no rule moves anything at this budget.** Every difference is within ±.002 tv and regret is identical in all
arms on all five sets; voi, like value, fails G62's P1 and P2 everywhere (8/10 without P3).
- `gated/`: voi switched on only once every variable has min_support/2 design records ('value''s gate). At 5 rounds
  that happens at most for the last round in 4-variable worlds and never in 5-variable ones.
- This directory: voi ranks from the first round. Still no change: with 4-5 variables and 5 single-target rounds,
  each variable needs its own round, so there is no slack to reallocate (design counts are 20/20/20/20 + one 40).
- **Implication for the pre-registration:** at 5 rounds the target-choice rule has almost nothing to decide. Headroom
  is large (coverage tv .09-.28), but it is not reachable by choosing targets.

## Provenance (added when merged into `asm`)
Made by a parallel agent in its own git worktree (branch `worktree-agent-a6afdde759ae2eeee`, commit a2edb17, not
pushed). The `voi` rule was not adopted, so its code is not in `asm`; it is kept here as `voi_code.diff` (the
causal_layer and battery changes of that commit). Records reproduce with that code applied.

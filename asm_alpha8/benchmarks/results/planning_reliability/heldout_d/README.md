# G67d held-out records (pre-registration: benchmarks/preregistration/planning_direct_study.md)

- `commands.txt`: the eight runs (`run.sh`'s four kinds × lab 15200-15279, lithium 0-39), run 4 at a time; `log.txt`.
- `stream_*`, `topup_*`, `revert_*`, `stable_*`: the records as written. Goal-directed arms in them carry the
  battery defect described in `asm_alpha8/STAGE6_PLANNING_RELIABILITY_0_6_7_D.md` (scores duplicated and, in some
  worlds, out of goal order). Not edited.
- `rescored/`: the same records through `benchmarks/planning_rescore.py` (one score per goal, in goal order). They equal
  a rerun with the fixed battery on 14 checked worlds. **`rescored/gate.json` is the result: 11 of 12, D1 fails.**
- `gate_defective.txt`, `gate_defective.json`: the first, invalid reading (12 of 12).

Reproduce: `for f in *.jsonl; do python3 -I benchmarks/planning_rescore.py $f rescored/$f; done`, then
`PYTHONHASHSEED=0 python3 -P -s benchmarks/planning_gate_d.py <this dir>/rescored lab lithium`.

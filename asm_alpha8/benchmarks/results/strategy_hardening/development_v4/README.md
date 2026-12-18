# G61d development (0.6.1, fourth attempt): fresh passive records as a third reference (2026-12-18)

The owner (2026-12-18): 0.6.1 again, with "fresh passive records", "mildew for held-out network evaluation" and "equal
passive-data access across all arms".

**What is new (opt-in):**
- `asm/strategy.py` `fresh_test(layer, variables, fresh)`: a chi-square test per variable (Bonferroni) of whether the
  last `fresh` passive records, just taken from the current environment, and the earlier passive records have the
  same distribution. No intervention is involved, so a tool's off-target push cannot look like a shift (G61c's miss).
- `benchmarks/strategy_hardening.py --fresh=N`: after learning, N fresh passive records from the current (unshifted)
  world go into the layer that every arm and every fixed strategy uses (equal passive data for all arms).
  - `select_fresh`: the learned choice, restricted to the no-passive strategies when `fresh_test` rejects at .01.
  - `select_fresh_pass`: the same, and restricted to the passive-using strategies when it does not reject.
- Without `--fresh` the battery is unchanged: G61c's hepar2 and development records reproduce exactly.

**Records:** `<network>.jsonl`, practice mode (features, every strategy's tv, `shift_p`, `fresh_p`), `--fresh=100`,
`--max-states=6`: lab, alarm, water 0-39 and 100-139; pigs, hailfinder 100-139; child, munin, hepar2 0-149 (770 worlds;
hepar2 is G61c's held-out set, now used). `run.sh` made them (merged from shards); `analysis.txt` is
`python3 -P -s benchmarks/strategy_hardening_dev.py <this dir>` (each network scored by a selector built from the
other seven, G61's 11 criteria per network).

**Result (`analysis.txt`):**
| network | select (learned) | select_test (G61c) | select_fresh | **select_fresh_pass** | H3 for select_fresh_pass |
|---|---|---|---|---|---|
| alarm | 10/11 | 10/11 | 10/11 | **11/11** | +.111 [.091] |
| child | 9/11 | 9/11 | 9/11 | **11/11** | +.054 [.046] |
| hailfinder | 11/11 | 11/11 | 11/11 | **11/11** | +.090 [.065] |
| hepar2 | 9/11 | 9/11 | 9/11 | **11/11** | +.063 [.053] (G61c: −.012) |
| lab | 11/11 | 11/11 | 11/11 | **11/11** | +.105 [.089] |
| munin | 10/11 | 11/11 | 11/11 | **11/11** | +.097 [.082] |
| pigs | 8/11 | 8/11 | 10/11 | **11/11** | +.100 [.079] |
| water | 11/11 | 11/11 | 11/11 | **11/11** | +.121 [.103] |

- **The fresh test** (100 records, .01): it rejects in 754 of 770 shifted worlds without tools and 757 of 770 with
  them, and in 8 of 770 unshifted worlds without tools and 9 of 770 with them. G61c's shift test fired in 124
  unshifted off-target worlds (63 on hepar2).
- **Why `_pass` matters:** with clean passive data, the learned choice still sometimes picks 'none' (feature 6 reads a
  push as a root shift). Restricting to passive-using strategies when the fresh test finds no shift fixes H3 on
  hepar2 and child and H1 against pool on child and pigs.
- **The tightest criterion:** H2 (clean, margin .01): child +.0013 [−.0000], hepar2 −.0000 [−.0009].
- **Limits:** the shift in this battery mixes every table half-way with a random one, which 100 fresh records detect
  almost always. A milder shift would be missed more often, and the strategy would then pool. That is not tested.

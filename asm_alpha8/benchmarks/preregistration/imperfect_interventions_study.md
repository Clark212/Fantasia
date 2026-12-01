# CAP3 pre-registration: imperfect (off-target) interventions, held-out on insurance

Written and committed to git before any world of insurance or of the held-out lab seeds was cut or run.
- **The owner (2026-12-01):** "make more capabilities". This is the third: imperfect interventions.
- **Held-out network:** insurance (bnlearn; SHA-256 already in `results/external_causal/networks_sha256.txt`). No
  step has used it; only its variable count was checked (13 usable).

## The gap
- **EXT4 (Sachs):** each real intervention shifted most proteins, and ASM, which assumes perfect do(), claimed 36 pairs
  at precision .39.
- **The model:** an imperfect tool sets its target but also pushes another variable. ASM's design test then claims a
  false direct edge, and the pushed variable's design records no longer show its mechanism.

## The capability (`asm/causal_layer.py`; opt-in, default off)
- **`CausalLayer(corroborate=True)`:** a direct cause found by designs must also be associated with its effect in the
  passive records. The test is the plain contrast at 5% unadjusted; under faithfulness a real direct cause is
  associated.
- **When it is not,** the pair is undetermined and the variable is recorded in `pushed`. Its mechanism (`mechanism_dist`)
  then comes from its passive records, because its design records were pushed by a tool.
- **Test:** `test_corroboration_rejects_off_target_tool_effects`.

## The battery (`benchmarks/multilevel_causal.py --cap3=RATE`)
- **Tools** (`tools`, per world): with probability RATE, the tool for x also pushes one other observed variable z to a
  value fixed for each of x's values, with probability .7 when z is not itself set.
- **Arms on the same tool data:**
  - `asm_safe`: CAP2's mechanisms, assuming perfect interventions;
  - `asm_corrob`: the same with `corroborate=True`;
  - `asm_clean` (reference): `asm_safe` with perfect tools.
- **Scores:**
  - directed edges among the observed variables against the world's direct edges: claims, correct, false, recall;
  - tv over the clean do-queries.
- **Analysis:** `benchmarks/multilevel_causal_analyze.py --cap3`.

## Development (`results/cap3/development/`; seen: lab seeds 0-39, alarm, water, pigs, hailfinder; 40 worlds each)
| | precision safe → corrob (clean) | recall safe / corrob | tv safe → corrob (clean) |
|---|---|---|---|
| rate .5, alarm | .54 → .64 (.97) | .77 / .77 | .200 → .166 (.047) |
| rate .5, water | .42 → .61 (.86) | .67 / .67 | .167 → .088 (.029) |
| rate .5, pigs | .44 → .61 (.84) | .66 / .66 | .147 → .095 (.030) |
| rate .5, hailfinder | .47 → .57 (.76) | .70 / .70 | .156 → .127 (.037) |
| rate .5, lab | .61 → .70 (.94) | .67 / .67 | .193 → .158 (.045) |
| rate 0 (perfect tools) | equal or higher | equal | equal or lower |

- **Dry runs of the gate below** (pigs, water and hailfinder as the network, with lab seeds 0-39) each pass 7 of 7.
- **A known limit:** about half of the off-target pairs are passively associated anyway (pigs 41 of 86, water 33 of
  89, lab 53 of 78). Corroboration cannot catch those, so a large gap to perfect tools remains.
- **Tried and rejected in development:** leaving known pushers out of later designs, with the pushed records filtered.
  It was no better (pigs tv .104).
- **Seen check on Sachs's real data (EXT4's, `development/sachs_seen_check.txt`, `benchmarks/cap3_sachs_check.py`):**
  corroboration makes it worse. Precision falls from .39 (36 claims) to .23 (13), and recall from .93 to .20. On Sachs,
  passive associations do not track the consensus network. Off-target pushes, if that is what Sachs shows, are not
  caught this way there.

## Held-out (generated only after this commit)
- **insurance:** worlds 0-199 at rate .5, and the same worlds at rate 0.
- **The lab family:** seeds 2000-2199 at rate .5.
- **Run:** `python benchmarks/multilevel_causal.py <insurance.bif | lab> <out> --worlds=a:b --cap3=RATE`, in shards.
  Nothing is dropped or re-run. If insurance cannot supply worlds, the gate fails.

## Gate CAP3 (all seven)
Paired over worlds, with 95% bootstrap intervals (10,000 resamples, seed 0). Recall uses only the worlds with true
edges.
- **insurance at rate .5:**
  - T1: false claims, safe − corrob, above 0;
  - T2: recall, corrob − safe, above −.05;
  - T3: tv, safe − corrob, above 0.
- **lab at rate .5:**
  - T4: false claims, above 0;
  - T5: tv, above 0.
- **insurance at rate 0 (the cost when tools are perfect):**
  - T6: tv, safe − corrob, above −.005;
  - T7: recall, corrob − safe, above −.05.

## Limitations, stated in advance
- **The tool model is ASM's own:** one push per tool, random values.
- **On real data it hurt (Sachs).** A pass here would say nothing about real off-target effects.
- **Pushes into passively associated variables remain undetected.**

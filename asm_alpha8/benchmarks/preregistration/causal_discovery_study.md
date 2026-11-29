# 0.5.1 Causal Relationship Discovery pre-registration: does ASM find the direct causal edges? (gate G51)

Written and committed to git before any held-out world below was generated or run. Stage 5, after 0.5.0 (G50 passed).
The project owner approved continuing (2026-11-29: "yes u shall i believe in u"). If G51 passes, roadmap milestone 0.5.1
is marked reached (`promoted_in_progress`; 0.4.9 is open), and `asm.__version__` stays unchanged, as for 0.5.0.
Anything not listed here is exploratory.

## Question
0.5.0 learned total effects: "does setting X change Y?". The answer includes indirect paths. 0.5.1 asks for the
relationships themselves: which observed variables are direct causes of which, with their direction. It asks this in
worlds with hidden common causes, where passive-data methods find wrong edges and wrong directions.

## The mechanism (`asm/causal_layer.py`; engine `observe_design`, `next_causal_design`, `causal_graph`)
- **A randomized design:** ASM sets every observed variable except the targets to independent random values (fair
  coins), then observes the targets.
- **A randomized x that still shifts a target y is a direct cause of y among the observed variables.** Randomization
  cuts every path into x, the hidden common causes' paths included. It also cuts every path through another randomized
  variable.
- **The test:** 0.5.0's Agresti-Caffo interval over the design records, with family-wise α = .05 and Bonferroni over
  the pairs tested. `direct` / `not_direct` (interval below 0.1) / `undetermined` / `untested`.
- **`next_design`:** the least-covered variable is the first target. Further variables join as targets when passive
  data show them confidently unassociated with every target chosen so far, in both directions. Everything else is
  randomized.
- **Tests:** `tests/test_alpha8_causal_layer.py`, 7 tests. One is a chain with a hidden confounder: x→m and m→y are
  found, while x→y, indirect and confounded, is not.

## The battery (`benchmarks/causal_discovery.py`; analysis and gate `benchmarks/causal_discovery_analyze.py --gate`)
- **Worlds:** 0.5.0's generator (`causal_foundation.world`): 5-7 observed binary variables and 1-2 hidden common causes.
  The truth is the generator's direct edges between observed variables.
- **The data:** every arm gets the same 1000 passive records and 400 further samples.
- **Arms:**

  | arm | what it does with the 400 samples | what it claims |
  |---|---|---|
  | `asm` | designs, rounds of 20 | direct edges, directed |
  | `asm_single_target` | the same, one target per design | ablation |
  | `layer_0_5_0` | 0.5.0's single interventions | its causal claims (total effects) as edges |
  | `pc` | 1400 passive records | the PC algorithm: G-tests at α .01, conditioning sets up to 2, v-structures and Meek's first rule; p-values by Wilson-Hilferty |
  | `correlation` | 1400 passive records | every association (0.5.0's test) as an undirected edge |
- **Scores:**
  - directed edges: an unoriented edge is no directed claim;
  - the skeleton: unordered pairs;
  - pooled precision and recall, mean F1 per world;
  - paired per-world F1 differences, with a 95% bootstrap interval (10,000 resamples, seed 0).

## Development (worlds 0-99, seen; `benchmarks/results/causal_discovery/development*/`)
- **`development/`, as pre-registered:**

  | arm | directed precision | directed recall | directed F1 | skeleton F1 |
  |---|---|---|---|---|
  | asm | .986 | .634 | .776 | .776 |
  | asm_single_target | .986 | .628 | .764 | .764 |
  | layer_0_5_0 | .903 | .628 | .729 | .729 |
  | pc | .422 | .442 | .386 | .684 |
  | correlation | — | 0 | .020 | .567 |

  - asm − pc: directed F1 +.390 [.316, .466]; skeleton F1 +.092 [.038, .148].
  - asm − correlation: skeleton F1 +.209 [.155, .264].
  - asm − layer_0_5_0: directed F1 +.047 [.001, .094]. 0.5.0's claims include indirect paths.
  - Multi-target designs rarely form: pairs are seldom confidently unassociated in these dense worlds.
- **`development2/`:** targets chosen by the most unresolved candidate causes. Slightly worse (F1 .763), so it was
  reverted.
- **`development3/`:** the reverted code reproduces `development/` exactly.

## Held-out worlds
- Seeds 20000-20199 (200 worlds), generated only after this commit, in shards.
- Analysed with `causal_discovery_analyze.py --gate` (`gate_g51`, committed with this file).
- Nothing is dropped or re-run.

## Gate G51 (all must hold, over the 200 held-out worlds)
- **A1:** directed-edge F1, asm − pc: the 95% interval lies above 0.
- **A2:** skeleton F1, asm − pc: the 95% interval lies above 0.
- **A3:** skeleton F1, asm − correlation: the 95% interval lies above 0.
- **B:** asm's pooled directed precision ≥ .95.
- **C:** asm's pooled directed recall ≥ .50.

## Reported, not gated
asm against layer_0_5_0 and against asm_single_target, and every arm's numbers.

## Limitations, stated in advance
- **Lab worlds:** binary variables, 5-7 of them, a known variable set; ASM may randomize every variable.
- **Direct means direct among the observed variables;** hidden mediators are invisible.
- **Recall is limited by statistical power at this budget,** about 60 design records per target.
- **The thresholds come from development,** and the generator was written with the mechanism.

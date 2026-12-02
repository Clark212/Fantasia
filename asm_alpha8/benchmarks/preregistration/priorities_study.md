# 0.6.2 pre-registration: Adaptive Priorities (where ASM's next experiments go)

Written and committed to git before any multi-level world of andes or any lab seed 6000-6149 was cut or run.
- **The owner (2026-12-02):**
  - "B": 0.6.1 is not reached and left open; go on to 0.6.2.
  - For 0.6.2 Adaptive Learning Rates and Priorities, "Adaptive priorities".
  - The six mandatory generalization gates apply.

## The capability (`asm/causal_layer.py`)
- **`CausalLayer(design_priority='coverage' | 'value')`:** 'coverage' is today's rule and stays the default. It is
  kept in `state()`.
- **'value':** the whole design choice uses half of `min_support`, because where to look next is a heuristic, not a
  claim. The lenient graphs it builds are set aside, so the model's own answers keep full support.
  - Once every variable has that many design records, the first target is the variable with the highest
    `design_values`.
  - The value is the uncertainty left in its mechanism (mean sampling variance over its parent configurations; an
    unseen configuration counts 1), times 1 + the variables it reaches in the discovered graph, plus the share of its
    candidate causes still undetermined.
- **Test:** `test_value_priority_targets_the_uncertain_variable_and_keeps_the_model_strict`.

## The battery (`benchmarks/priority_battery.py`; PYTHONHASHSEED=0)
- **Worlds:** CAP1's multi-level worlds, each under 0.6.1's four conditions: passive data same or shifted × tools
  perfect or off-target.
- **Budget:** 1000 passive and 200 design records (10 rounds), with 'safe' passive fusion.
- **Arms:** coverage, value, random (a random first target each round).
- **Scores:** tv over the clean do-queries; regret of single-variable plans for 3 goals.
- **Analysis:** `benchmarks/priority_analyze.py`.

## Development (`results/priorities/development/`; all seen networks)
| set | tv coverage − value | regret coverage − value | tv random − value |
|---|---|---|---|
| lab | +.0066 | +.0147 | +.0058 |
| alarm | +.0248 | +.1286 | +.0106 |
| water | +.0059 | +.0346 | +.0122 |
| pigs | +.0005 | +.0151 | +.0025 |
| hailfinder | +.0167 | +.0502 | +.0109 |
| child (≤ 6 states) | +.0135 | +.0110 | +.0107 |
| munin (≤ 6 states) | +.0137 | +.1115 | +.0100 |
| hepar2 (≤ 6 states) | +.0008 | −.0053 | +.0058 |

- **Lab, alarm and water:** 40 worlds each. The others: 40 worlds.
- **Tried in development (`first_version/`, `variants/`, `benchmarks/priority_variants_check.py`):**
  - switching to 'value' only at full support: smaller gains;
  - without the reach weight: about the same;
  - without the discovery term: worse;
  - the lenient choice ('early'): best, and adopted.
- **The known risk: off-target tools in the same environment.** There 'value' can raise tv (munin −.032, pigs −.008,
  water −.006 as coverage − value) while lowering regret. The per-condition criteria allow .02.

## Held-out (generated only after this commit)
- **External: andes** (bnlearn; `--max-states=6`), worlds 0-149. andes's binary part was used by EXT1 and in 0.6.1's
  first-design development; no multi-level work has used it.
- **Lab family:** seeds 6000-6149.

## Gate G62 (all 22, for andes and lab)
Differences are coverage (or random) − value, paired over worlds, with 95% bootstrap intervals (10,000 resamples,
seed 0).
- **P1:** tv over all conditions, above 0.
- **P2:** regret over all conditions, above 0.
- **P3:** tv over all conditions against random, above 0.
- **P4 (4 per set):** tv per condition, above −.02 (never clearly worse).
- **P5 (4 per set):** regret per condition, above −.02.
- **The six axes:**
  - structural: lab and expert graphs;
  - environmental and negative transfer: shifted passive data must not mislead the priorities;
  - intervention: off-target tools;
  - compositional: both together;
  - external replication: andes.
- **What a pass means:** 0.6.2 is reached.

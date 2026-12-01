# CAP1 pre-registration: causal learning with multi-level variables, held-out on pigs

Written and committed to git before any world of pigs was cut or run. The held-out network was chosen before development
(commit fa204f1, `results/external_causal/CAP_HELDOUT_NETWORKS.md`).
- **The owner (2026-12-01):** "make more capabilities", choosing all four offered. This is the first: multi-level
  variables.

## The capability (`asm/causal_layer.py`; new methods, binary paths untouched)
- **`domain`, `mechanism_dist`, `simulate_do_dist`, `plan_dist`:** mechanisms, the causal world model and planning for
  variables with any number of values.
- **Discovery needs no change:** the plain design contrasts (`controlled`/`interactions` off) already compare any
  values.
- **Not yet multi-level:** fused mechanisms, stratified and interaction tests, and counterfactuals.
- **Test:** `tests/test_alpha8_causal_layer.py::test_multilevel_mechanisms_world_model_and_plan`.

## The battery (`benchmarks/multilevel_causal.py`)
- **Worlds:** cut from an expert network's variables with 2-4 states. Each world has:
  - 4-5 observed variables with all their non-root ancestors;
  - hidden roots (at most 2 after folding single-child roots);
  - exact truth from the network's own tables.
- **Data:**
  - 1000 passive records;
  - 400 design records in rounds of 20: targets from `next_design`, every other variable set uniformly over its
    values.
- **Arms:**
  - asm: the new methods;
  - binarized: each variable collapsed to "first state or not", with the binary Stage 5 stack; what ASM could do before;
  - correlation: P(y | x = a), passive;
  - marginal: P(y), passive.
- **Scores:**
  - tv: mean total-variation distance to the true P(y | do(x = a)) over every ordered pair and value;
  - regret: single-variable plans for 3 goals.

## Development (seen networks alarm and water, 100 worlds each)
| | tv asm / binarized / correlation / marginal | regret asm / binarized / correlation / marginal |
|---|---|---|
| alarm | .066 / .145 / .136 / .147 | .025 / .265 / .031 / .251 |
| water | .044 / .045 / .062 / .047 | .020 / .092 / .031 / .109 |

- **A defect found in development:** the baselines' passive sample reused one seed per record, so all records were
  identical. Fixed before this commit.

## Held-out (generated only after this commit)
- **Worlds:** pigs, worlds 0-199.
- **Run:** `python benchmarks/multilevel_causal.py <pigs.bif> <out> --worlds=a:b`, in shards. Nothing is dropped or
  re-run.

## Gate CAP1 (all five)
Differences are arm − asm, paired over worlds, with 95% bootstrap intervals (10,000 resamples, seed 0).
- **C1-C3:** tv against binarized, marginal and correlation; each interval lies above 0.
- **C4-C5:** regret against binarized and marginal; each interval lies above 0.

## Limitations, stated in advance
- **Partial coverage:** only part of the Stage 5 stack is multi-level, as listed above.
- **The questions and designs are ASM's own;** the network is external.
- **Pigs' variables all have 3 states,** and many worlds may repeat. Distinct worlds will be reported.

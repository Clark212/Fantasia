# EXT5 pre-registration: the generalization fixes as engine defaults, tested on an unused expert network (hepar2)

Written and committed to git before any world of hepar2 was cut or run.
- **The owner (2026-12-01):** "make the generalization stronger hard coded", then "Build fixes in as defaults".
- **Not done:** hard-coding answers or network-specific rules. That option was offered and declined.

## The change (`asm/config.py`, `asm/engine.py`)
- **`ASMConfig` defaults turned on:**
  - `causal_meta_learning` and `causal_meta_passive_bias` (0.6.0 b);
  - `causal_allocation='precision'` (EXT2);
  - `causal_memory` (INT1);
  - the new `causal_claim_prior` (EXT3's ClaimPrior, q = `causal_claim_q` = .2). The engine updates it in
    `new_causal_system` and keeps it in its memory.
- **The `CausalLayer` class keeps its own defaults,** so every battery that builds layers directly reproduces its
  committed records.
- **Tests that pinned the old engine defaults** now pin the new ones: `test_alpha8_causal_memory.py` and
  `test_alpha8_meta_learning.py`.

## The test (`benchmarks/ext5_defaults.py`)
- **The loop:** INT1's agent loop through `ASMEngine`, on populations cut from an expert network.
  - Each population is a base world, with systems that perturb its tables.
  - 10 earlier systems, each followed by a restart.
  - Then a new system: 100 passive and 40 design records, and a goal of one intervention.
- **Arms:** `defaults` (`ASMConfig()` now) against `old_defaults` (the five options as they were). Both use the
  Stage 5 stack and the same data.
- **Development (seen network andes, 20 populations per spread):**
  - regret: .053 against .177 (loose) and .052 against .236 (tight);
  - mae: .041 against .047, and .042 against .055;
  - restoration exact.
- **The held-out network: hepar2** (bnlearn; SHA-256 in `results/external_causal/networks_sha256.txt`). No step has
  used it.
  - Bases 0-149 for each spread.
  - Its usable binary part is small (20 variables), so distinct worlds will be reported.

## Gate EXT5 (all five)
Differences are old_defaults − defaults, paired over populations, with 95% bootstrap intervals (10,000 resamples,
seed 0).
- **E1, E2:** the regret interval lies above 0, per spread.
- **E3, E4:** the mae_single interval lies above 0, per spread.
- **E5:** the defaults arm restores exactly after every restart, in every population.

## What it means
- **A pass:** the new defaults generalize better than the old ones on an external network nobody tuned them on.
- **No milestone changes:** this is not a milestone gate.

## Limitations, stated in advance
- **Untested here:** this loop exercises memory, meta-learning and the passive bias. The precision allocation and the
  claim prior act on 0.5.0's claims, which EXT3 already tested.
- **The populations and goals are ASM's own construction.** Only the network is external.
- **hepar2 is small.**

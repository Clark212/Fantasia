# 0.6.1 pre-registration: Learning Strategy Selection + Generalization Hardening

Written and committed to git before any world of child or of the held-out lab seeds was cut or run.

## The owner's decisions (2026-12-02)
- **Scope:** "continue to 0.6.1 now". The Stage 6 plan names 0.6.1 "Learning Strategy Selection + Generalization
  Hardening".
- **Plan:** "Wider strategies", chosen after the first design failed in development (below).
- **The six mandatory generalization gates apply from 0.6.1 on:** structural, environmental, intervention,
  compositional, negative-transfer protection, external replication.
- **Earlier design choice:** "Learned + self-check", from 2026-11-30.

## The first design, rejected in development (`results/strategy_selection/development/`, commit 904e597)
- **The strategies:** own, single transfer, pooled and the 0.6.0 population prior, chosen per task.
- **Why it failed:** always using the population prior is close to the ceiling (best-in-hindsight ~8% better), and
  per-task evidence was too noisy. The selector lost to the prior on lab and andes (.044-.049 against .034-.044), and
  even blends did not beat it.

## The capability
- **`asm/strategy.py`:**
  - `passive_features`: the passive-vs-design bias, the share of variables a tool pushes, and the root shift (each
    discovered root's passive distribution against its own design records as a target);
  - `StrategySelector`: experience as k = 15 nearest earlier tasks, with an optional self-check override;
  - `holdout_losses(dist=True)`.
- **New `CausalLayer(passive_fusion='none')`:** no passive data at all, so roots are taken from their own design
  records as targets. The other values are unchanged; CAP records reproduce.
- **The six strategies:** passive data none / safe (CAP2) / pool × corroborate off / on (CAP3).
- **Tests:** `tests/test_alpha8_strategy.py`.

## The battery (`benchmarks/strategy_hardening.py`; PYTHONHASHSEED=0 for every run)
- **Worlds:** CAP1's multi-level worlds, each run under four conditions:
  - environment: same, or shifted (passive records from a world whose tables are mixed half-way with random ones,
    i.e. harmful earlier knowledge);
  - interventions: perfect, or off-target (CAP3's tools at rate .5).
- **Score:** tv over the clean do-queries.
- **ASM's experience:** stored before this commit in `results/strategy_hardening/development/selector.json` (SHA-256 in
  `selector.sha256`): features and the true tv of each strategy on practice worlds (lab 0-39, alarm 0-39, water
  0-39). No held-out choice uses truth.
- **The arms:**
  - `select` (gated): the learned choice;
  - `select_check`: the learned choice plus the self-check, used only when no push is detected;
  - `check_only`, the six fixed strategies, and `oracle`.

## A change from the owner's "Learned + self-check", from development evidence
- **The self-check misled:** held-back design records test the mechanisms, not how far passive data (the roots'
  distributions) can be trusted. Under off-target tools, the records themselves are pushed.
- **Its cost in development:** lab tv .110 learned against .134 with the check; water .092 against .100.
- **So the gated arm is the learned choice.** The self-check is reported as `select_check`.

## Development (worlds 100-139; summary in `development/summary.txt`)
| set | best fixed strategy | select (learned) | select_check | oracle |
|---|---|---|---|---|
| lab | .1135 (none) | **.1098** | .1337 | .0934 |
| alarm | .1821 (none) | **.1786** | .1860 | .1575 |
| water | .0962 (none) | **.0917** | .0997 | .0771 |
| pigs | .0911 (pool+corrob) | **.0885** | .0911 | .0705 |
| hailfinder | .1186 (none) | **.1103** | .1139 | .0911 |

- **Against ASM's current default ('safe', no corroboration), per condition:**
  - better in shifted and off-target conditions by .03-.15;
  - within .005 in the clean condition.
- **The known weak spot:** with the same environment and off-target tools, the learned choice often misses
  pool+corrob (lab .109 against .078).

## Held-out (generated only after this commit)
- **External: child** (bnlearn; not used by any step; up to 6 states, `--max-states=6`), worlds 0-149.
- **Lab family:** seeds 3000-3149.
- **Run:** `PYTHONHASHSEED=0 python benchmarks/strategy_hardening.py <child.bif | lab> <out> --worlds=a:b
  --selector=development/selector.json [--max-states=6]`. Nothing is dropped or re-run.

## Gate G61 (all 22 criteria; for child and for lab, so each counts twice)
Paired over worlds, with 95% bootstrap intervals (10,000 resamples, seed 0).
- **H1 (6 per set):** tv over all four conditions; each fixed strategy − select, above 0.
- **H2 (clean):** same environment, perfect tools; safe − select, above −.01 (non-inferior).
- **H3 (intervention):** same environment, off-target tools; safe − select, above 0.
- **H4 (negative transfer, environmental):** shifted, perfect tools; safe − select and pool − select, each above 0.
- **H5 (compositional):** shifted, off-target tools; safe − select, above 0.
- **Structural generalization:** lab random graphs, and child's expert structure (unlike the development networks).
- **External replication:** child.

## What a pass means
- **0.6.1 is reached:** the external network is part of the gate.
- **Not shown:**
  - real (not simulated) shifts or interventions;
  - strategy choice for binary-path learning (0.6.0's prior).

## Limitations, stated in advance
- **The conditions are ASM's own simulations on external structures.**
- **The selector's experience comes from three development sources.**

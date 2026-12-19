# Working on ASM (Fantasia)

Follow the project owner's master development directive (initialization protocol, source-of-truth hierarchy,
benchmark integrity, release governance, final reporting format): @MASTER_DEVELOPMENT_DIRECTIVE.md

## Current state (for a fresh session; update at the end of every DEV)
- **Branches (owner, 2026-11-29):** develop on and push to **`asm`**, then fast-forward **`main`** to it after every
  milestone (owner: "Constantly update main that is the primary branch"; `git push origin origin/asm:refs/heads/main`,
  never forced). **`backup`** is a frozen copy of the old
  development branch `claude/dev-15-continuation-315ozf` at 811c67a, which was to be renamed. That old branch, and an
  uppercase `ASM` made by mistake, still await deletion: the assistant's permissions blocked it, so the owner does it
  on GitHub. Deleting the old branch closes PR #1. `MASTER_DEVELOPMENT_DIRECTIVE.md` still names the old branch, since
  it is the owner's verbatim text and is not edited without the owner.
- Code: `asm_alpha8/` (Python package `asm`). `asm.__version__` is `0.4.0-alpha.7.9`, the official frozen baseline
  (its archive: `asm_alpha8/baseline/ASM_v0.4.0-alpha.7.9.zip`); milestone **M3 — Adaptive Research AI**.
- Versioning (project owner): the last promoted release is **v0.4.0-alpha.7.9**; **alpha 8 = roadmap milestone 0.4.9**,
  not promoted (Structural Transfer & Analogical Procedure Generalization, toward M4); alpha 7.8 delivered 0.4.7 and
  0.4.8 ("Latent Dependency Structure & Higher-Order Epistemic Routing"). DEV steps are experiments inside
  alpha 8 (side tracks), not milestones; none is promoted. The alpha.8.1–8.9 plan and its evidence: `ROADMAP.md`, Stage 4.
- Latest: **0.6.7 Planning Reliability & Generalization not reached (2026-12-10): gate G67 28 of 32; stopped for the
  owner** (`asm_alpha8/STAGE6_PLANNING_RELIABILITY_0_6_7.md`; pre-registration
  `benchmarks/preregistration/planning_reliability_study.md`; battery `benchmarks/planning_battery.py`,
  `planning_analyze.py`, `planning_gate.py`; records `benchmarks/results/planning_reliability/`).
  - **The method (all opt-in):**
    - `CausalLayer.next_design(goal=y)` (goal-directed designs);
    - `plan_report` (identified = established ancestors + predicted gain > .05);
    - `plan_dist(max_vars=2)`;
    - `level_correction` (development only, not in the candidate).
  - **External data:** bnRep from CRAN (`tools/bnrep_*.py`). bankruptcy and onlinerisk are held-out; adhd and
    nanomaterials1/2 were used for development.
  - **The result:** C1-C3 and C6-C10 pass (goal known lab −.075, onlinerisk −.016; joint −.096, −.023; goal revealed
    with a one-round top-up −.017, −.003).
  - **C4 and C5 fail:** in changed worlds the candidate is only level with unbounded memory (onlinerisk −.005
    [−.023, .013], −.009 [−.031, .012]).
  - **bankruptcy:** all deltas 0 (no headroom).
  - **Next:** the owner's call: (a) accept as open; (b) a second changed-world attempt; or (c) a non-inferiority rule
    for a new run.
  - **The full `test_alpha8_*` suite passes (701 passed, 3 skipped, 2026-12-10).**
  - **G67b (the owner's "b", 2026-12-10), development only** (`results/planning_reliability/development_b/README.md`):
    - **Tried:** `consolidate(split=True)` and `design_alpha` (both opt-in); a "source" rule and `project` (both no
      better).
    - **The result:** in changed worlds no variant beats unbounded memory reliably (±.01 per set). split makes the
      worst set safer, and only the goal-revealed setting's pooled interval clears 0.
    - **The rehearsal fails C4** (7/9, 6/9).
    - **The fresh held-out sets are drawn but not run:** lithium (`bnrep_selection_b.json`) and lab 15200+. The owner
      decides.
  - **G67c (the owner's "Adaptive Memory Preservation", 2026-12-10), development only**
    (`results/planning_reliability/development_c/README.md`): `consolidate(adaptive=True, help_margin=m)` (opt-in)
    keeps an epoch's records active per variable and kind while they help predict recent records (5-fold CV
    log-likelihood, `epoch_helps`) and archives them otherwise; every consolidation re-judges, so archived epochs
    return. battery `--revert` (change undone at 3/4). **No variant beats G67b's split** (changed +.000 to +.006 vs
    +.009; revert +.006 vs +.010): the noisy rule archives ~20% of matching epochs. Not pre-registered; held-out sets
    still fresh.
  - **The owner's decision (2026-12-14): keep 0.6.7 open; choose a different research approach before touching the
    held-out sets.** Chosen: **direct plan evaluation** (development only, `results/planning_reliability/development_d/`).
    80-100% of unbounded memory's changed-world regret on asia, inverters and lab comes from *unidentified* plans
    (no established cause, so the choice is arbitrary), which no memory policy fixes. The goal's own design records
    randomize every other variable, so P(y = goal | do(x = a)) can be read from them directly. Battery prototype:
    `planning_battery.direct_plan`, arms `*_direct` (always) and `*_mixed` (the model's plan when identified).
    **Development result:** split + mixed is the first variant to clear every C4/C5-style check against unbounded
    memory on development data (changed +.012 [.004], every set > −.02; top-up +.005 [.001]; stable +.005; revert
    +.009). But its edge over split is small: +.003 changed and top-up (intervals reach 0), −.001 stable and revert.
    `*_direct` alone is worse (−.013). No library code, no pre-registration, held-out sets untouched; the owner decides.
  - **G67d (the owner's "A", 2026-12-14): not passed, 11 of 12** (`asm_alpha8/STAGE6_PLANNING_RELIABILITY_0_6_7_D.md`;
    pre-registration `benchmarks/preregistration/planning_direct_study.md`; records `results/planning_reliability/heldout_d/`,
    result `heldout_d/rescored/gate.json`). Opt-in `CausalLayer.direct_plan` and `plan_report(fallback='direct')`;
    candidate split + mixed vs unbounded memory on lab 15200-15279 and lithium 0-39 (both now used). D1 changed-world
    pooled +.0048 [−.0022, .0118] fails "better"; D2-D4 no loss; lab better in every setting (stable significant);
    lithium no headroom (±.001). **A battery defect was found and fixed:** goal-directed stream arms scored goals
    sharing a variable twice and out of order, and the gates paired by position (G67 lab 35/80 worlds misordered).
    `planning_gate.deltas` now refuses such lists; `benchmarks/planning_rescore.py` re-scores old records (verified
    equal to the fixed battery on 14 worlds). G67 re-scored: still 28 of 32; the rehearsal still 20 of 20. G67b/G67c
    re-scored (2026-12-18, `planning_rescore_compare.py`, `rescored_comparison.txt`): conclusions unchanged; G67b's
    rehearsal 7 → 8 and 6 → 7 of 9, C4 pooled still fails. Suite 704 passed, 3 skipped.
  - **The owner's decision (2026-12-17): "a".** 0.6.7 is accepted as not reached in changed worlds and stays open
    (`progress.json` `open`); `direct_plan` / `fallback='direct'`, `consolidate(split=True)` and `adaptive=True` stay
    opt-in. **Next: the owner's call.**
- **Latest: 0.6.1 Learning Strategy Selection + Generalization Hardening reached (2026-12-18; the owner's "0.6.1",
  fourth attempt): gate G61d passed (22 of 22) on covid1 (bnRep, external) and lab 17000-17149**
  (`asm_alpha8/STAGE6_STRATEGY_SELECTION_0_6_1_D.md`; pre-registration
  `benchmarks/preregistration/strategy_hardening_v4_study.md`; development `results/strategy_hardening/development_v4/`,
  scorer `benchmarks/strategy_hardening_dev.py`; records `results/strategy_hardening/heldout_v4_*`).
  - **The method (opt-in):** `asm/strategy.py` `fresh_test` compares 100 fresh passive records with the earlier ones
    (chi-square per variable, Bonferroni). Battery `--fresh=100` gives every arm the same records. Gated arm
    `select_fresh_pass`: no-passive strategies when it rejects at .01, passive-using ones otherwise.
  - **The result:** G61c's miss (H3, off-target tools) +.045 [.037] covid1, +.090 lab; overall .046 vs .073 for the
    best fixed strategy (covid1). The fresh test rejects in 148/150 shifted and 2-3/150 unshifted covid1 worlds.
  - **The owner's choices:** fresh passive records; equal passive data for all arms; covid1 instead of mildew (mildew
    and barley cannot host the battery at 6 states).
  - **Limits:** needs a fresh passive sample; only the half-way random-mix shift is tested.
  - **Recording:** `progress.json` `promoted_in_progress` and `externally_validated`; `main` fast-forwarded. Suite
    706 passed, 3 skipped. **Next: the owner's call** (0.6.9, or an open milestone: 0.4.9, 0.6.2, 0.6.4, 0.6.7, 0.6.8).
- **0.6.2 second attempt (the owner's scope, 2026-12-18; "swarm all of it"): stopped in development, no gate run**
  (`benchmarks/results/priorities/development_v2/README.md`, `development_voi/`). Opt-in `CausalLayer(design_priority=
  'quality')` (`_evidence_var`: passive records count as far as CAP2's weight trusts them; pushed records count half;
  tests `tests/test_alpha8_priorities_v2.py`); battery `priority_battery.py --rounds --per-round --arms`,
  `multilevel_causal.learn(per_round=20)`, `priority_analyze.py --arm` (defaults unchanged, G62 re-scores
  byte-identically). **At the owner's 5-round budget no target rule can act** (every variable needs its own round);
  at 10x10 / 20x5 value and quality reach at most 8 of 11 (quality loses tv with off-target tools, hepar2 −.040); a
  competing VOI rule (worktree agent) also moves nothing. Held-out earthquake (bnRep, SHA-256 e846c6fe...) and lab
  18000-18149 untouched. G61d independently audited (all checks pass). Suite 709 passed, 3 skipped. **The owner's decision
  (2026-12-19): "1"**: not reached, 0.6.2 stays open; 'quality' opt-in; earthquake stays fresh. **Next: the owner's
  call** (0.6.9, or an open milestone: 0.4.9, 0.6.2, 0.6.4, 0.6.7, 0.6.8). Rattle (anthropics/rattle, a
  verified Rust-like research preview) was discussed: not adopted; reconsider only if it matures, and then only for
  proved statistics routines as an opt-in module, byte-identical to the Python reference.
- **0.6.8 Learned Strategy Choice Across the Stage 6 Toolkit (the owner's scope "A", 2026-12-18): stopped in
  development, no gate run** (`benchmarks/results/strategy_choice/development/README.md`; battery
  `benchmarks/strategy_choice_battery.py`, `strategy_choice_analyze.py`). 12 strategies (memory all/consolidated/split
  × passive safe/none × plan model/mixed) built at plan time from one split-consolidated layer (`CausalLayer.view`,
  opt-in, tested); 0.6.1's `StrategySelector` on 8 plan-time features, learning from simulated executions, evaluated
  leave-one-set-out on 8 used sets (1140 world-mode streams). **Per-goal choice is worse than the best fixed strategy**
  (−.0018 [−.0031, −.0006]; still worse with true-regret labels), so the oracle gap (.0085 → .0043) is chance. A fixed
  choice from practice picks `split/none/mixed` in every fold: +.0022 [.0006, .0038] vs the default view, +.0010
  (interval reaches 0) vs G67d's candidate. `StrategySelector.predict` made linear (identical output). **The owner's
  decision (2026-12-18): "a"**: 0.6.8 is recorded as not reached (no gate run) and stays open (`progress.json` `open`).
  **Next: the owner's call** (0.6.9 Meta-Learning Stage Closure, or an open milestone).
- Earlier: **0.6.6 Knowledge Consolidation reached (2026-12-09; the owner's Decision B): gate G66 passed (71 of 71)
  on lab bases 13000-13039 and survey and asia (external)** (`asm_alpha8/STAGE6_KNOWLEDGE_CONSOLIDATION_0_6_6.md`;
  pre-registration `benchmarks/preregistration/consolidation_study.md`; battery `benchmarks/consolidation_battery.py`,
  `consolidation_analyze.py`; records `benchmarks/results/consolidation/`).
  - **Track 1:** `CausalLayer.consolidate` makes lossless epochs that serve only while they agree with recent records
    (`epoch_fit`, G-test at .001). Stale epochs are kept, and `state()` stores only epochs and recent records.
  - **Track 2:** `meta_learning.ConsolidatedPrior` groups earlier systems (leave-one-out cut) and borrows only through a
    predictive guard. It has `groups()` and `forget(id)`.
  - **Engine:** `ASMConfig.causal_consolidation` (opt-in) and `consolidate_causal_memory`.
  - **The result:** related tv −.013 to −.024; stable memory loses exactly 0 at a third of the storage; changed worlds
    tv −.020 to −.033 against unbounded memory; 0 false stale flags.
  - **Unfavourable, not gated:** Track 1 changed-world regret is worse than unbounded memory on asia (−.031
    [−.063, −.004]) and on lab (−.026, interval reaches 0).
  - **Deviation:** runs used `python3 -P -s` (`-I` ignores PYTHONHASHSEED).
  - **Recording:** `externally_validated`; `main` fast-forwarded. **Next:** 0.6.7, the owner's call.
  - **GT1** (native vs neural transition guesses; `asm_alpha8/TRANSITION_FRESH_GT1.md`, pre-registration
    `benchmarks/preregistration/transition_fresh_study.md`, records `results/transition_fresh/heldout/`): **not passed
    (12 of 13).** Native is online +.166 and seen +.010, but unseen −.031 [−.039, −.023] (T3). Planning (Stage 4, seeds
    4000-4019) is identical episode for episode, because the planner uses frequencies and the vote never acts. Neural
    stays the default. **Next:** the owner's call (close, or pre-register a hybrid: counts when seen, network when
    unseen).
- **The owner's decisions (2026-12-10):**
  - GT1: run a pre-registered hybrid experiment (GT1b);
  - 0.6.6: accept the evidence, restrict default promotion (nothing of 0.6.6 becomes a default);
  - planning loss: fix before 0.6.7;
  - 0.6.7: Planning Reliability & Generalization.
  - **GT1b passed 13 of 13 (2026-12-10; `asm_alpha8/TRANSITION_HYBRID_GT1B.md`; pre-registration
    `benchmarks/preregistration/transition_hybrid_study.md`):** online +.106, seen +.010, unseen identical, Stage 4
    agent identical. **Default since 2026-12-14 (the owner's call):** regression on it (`asm_alpha8/NEURAL_COMPONENT_POLICY.md`):
    alpha8 702/3 skipped; historical 471/1 skipped after the owner's "b" (`test_v030a4`'s seismic test pins
    `TransitionMechanismBank(hybrid_vote=False)`: the hybrid's lower count-based confidence makes seismic routing
    call twice, recorded by `test_seismic_hybrid_recovery_call`); release transition jobs 18/20 (the same two
    ablation checks as native). `LocalRecurrentTransitionMechanism(hybrid_vote=True)` (opt-in) uses the input's own
    counts when it has any, and the network otherwise. `transition_fresh.py --arms=neural,native,hybrid`,
    `transition_fresh_analyze.py --candidate=hybrid`. Development worlds 100-119 are in
    `results/transition_fresh/development_hybrid/`.
  - **The planning loss (development diagnosis, `results/consolidation/development_planning/README.md`):** it is not
    forgetting. Re-learning a changed variable takes experiments from others, so some goal causes stay untested (fewer
    than `min_support` records per level) and the plan is arbitrary. Three variants did not fix it: `project=True`
    (opt-in, kept), allocation counting, and a stale-epoch plan fallback.
- Earlier: **0.6.5 Integrated Stage 6 learner reached (2026-12-07; the owner's "Integrated stack"): gate G65 passed
  (28 of 28) on sachs (external) and lab bases 9000-9039** (`asm_alpha8/STAGE6_INTEGRATED_LEARNER_0_6_5.md`;
  pre-registration `benchmarks/preregistration/integrated_study.md`; battery `benchmarks/integrated_battery.py`,
  `integrated_analyze.py`; records `benchmarks/results/integrated/`).
  - **The method:** the engine itself (`ASMConfig.causal_multi_prior=True`, `causal_design_priority='value'`, opt-in).
    0.6.3's prior is saved in causal memory under `"multi"`, and each system is closed and reopened.
  - **A fix:** `_borrowing` no longer lets the binary `PopulationPrior` pool multi-valued data, which crashed it.
  - **The result:** related tv −.005 to −.010 and regret −.015 to −.023; changed systems gain; foreign −.002.
  - **Caveats:** no_memory equals default in every case, because the value priority never acts at 40-80 records.
    Foreign systems borrow in about 90% of cases.
  - **Recording:** `externally_validated`; `main` fast-forwarded.
  - **PyTorch (the owner's rules and "Go", 2026-12-08; `asm_alpha8/NEURAL_COMPONENT_POLICY.md`):** optional, no GPU;
    neural outputs are advisory.
    - Without torch: 396 passed, 61 skipped (`tests/conftest.py` lists the 56 torch tests). With torch: 470/1.
    - `ASMConfig.consolidation_social_authority='advisory'` (default): the probe drops only short text.
    - `LocalRecurrentTransitionMechanism(neural_vote=False)` (opt-in): native counts replace the network's guess.
    - **Native benchmark:** 18/20 release jobs; the 2 misses are ablation checks with no forgetting to show. Online
      accuracy is higher on all 9, for example .27 → .82 (alpha 3.9).
    - **The owner's decision A (2026-12-09):** keep neural as the default. Native promotion is considered only after
      pre-registered comparisons on fresh worlds (`results/native_vs_neural/`).
  - **The owner's release discipline (2026-12-09):**
    - preserve the existing release evidence;
    - keep experimental implementations opt-in;
    - require independent validation;
    - never promote on historical benchmarks alone.
  - **The owner's decision B (2026-12-09): 0.6.6 Knowledge Consolidation.** ASM turns acquired knowledge into
    reliable, reusable knowledge, without losing important information or reinforcing incorrect conclusions.
    - **Five areas:** integration, redundancy reduction, conflict resolution (preserve uncertainty), retention,
      reusability.
    - **Seven criteria, all mandatory:**
      - G1: no silent loss of useful knowledge;
      - G2: no false certainty from contradictions;
      - G3: provenance and confidence kept;
      - G4: held-out gain;
      - G5: useful across task families;
      - G6: incorrect knowledge correctable;
      - G7: no regressions.
    - **Two tracks, evaluated separately, then combined:**
      - Track 1, within one system: merge redundant records, stale beliefs after change, correction, bounded memory,
        provenance;
      - Track 2, across systems: integration, transferable relations, incompatible knowledge, system context, no
        harmful transfer.
    - **Phases:** 0.6.6.1-0.6.6.6 are development stages. There is one pre-registered held-out gate at 0.6.6.7 (owner:
      "One final gate").
    - **The gate's requirements:** the six axes, plus two never-used external networks, **survey and asia** (owner:
      "Both").
    - **Scope (assumption):** causal knowledge only (records, mechanisms, graphs, the prior from past systems).
  - **The owner (2026-12-09): a fresh-world comparison of native and neural transition guesses runs in parallel and
    first.** It has its own pre-registration, worlds and results. Neither study may affect the other's held-out
    data.
- Earlier: **0.6.4 Analogical Transfer (2026-12-05; the owner's "Analogical transfer"): gate G64 not passed (27 of 28);
  not reached; stopped for the owner** (`asm_alpha8/STAGE6_ANALOGICAL_TRANSFER_0_6_4.md`; pre-registration
  `benchmarks/preregistration/analogy_study.md`; battery `benchmarks/analogy_battery.py`, `analogy_analyze.py`; records
  `benchmarks/results/analogy/`).
  - **The method:** `asm/analogy.py`.
    - `profile` and `map_variables` (exhaustive, behaviour-based).
    - `transfer_mapping`: a calibrated refusal; its reference is the same search on earlier systems cut to the
      target's budget.
    - `renamed_layer` lends the population through 0.6.3's guarded prior.
  - **link (external):** 14/14 (related error −.003 to −.004, regret −.017; foreign and wrong mappings ≤ .001).
  - **Lab:** 13/14. Loose related tv +.0035 [−.0003, .0075] fails (the pre-named risk); the mapping is right less
    often in loose populations.
  - **The second attempt ("B", development only):** ranking the 5 cheapest mappings (by the p-value: worse; by total
    surprise, `analogy.surprise`: better on 6 of 8 seen sets, but lab loose unchanged and alarm loose foreign beyond
    the margin; `results/analogy/development_b/`). No held-out data was used.
  - **The owner's decision (2026-12-07):** "Accept, go to 0.6.5". 0.6.4 is recorded as not reached and left open.
- Earlier: **0.6.3 Learning From Few Examples reached (2026-12-02; the owner's "Prior from past systems"): gate G63
  passed (28 of 28) on win95pts (external) and fresh lab worlds** (`asm_alpha8/STAGE6_FEW_EXAMPLES_0_6_3.md`;
  pre-registration `benchmarks/preregistration/few_examples_study.md`; battery `benchmarks/few_examples.py`,
  `few_examples_analyze.py`; records `benchmarks/results/few_examples/`).
  - **The method:** `asm/meta_learning.py` `MultiPopulationPrior`.
    - A consensus graph, and random-effects pooled cell distributions over any number of values.
    - Guards: a record-level surprise z-test on design records, and `passive_guard` (a random-effects chi-square on
      passive frequencies).
    - `CausalLayer.mechanism_dist` combines `_own_dist` and the pooled cell by precision.
  - **The result:**
    - related systems: error −.006 to −.022, regret −.034 to −.093, every condition;
    - changed systems gain;
    - foreign systems within .006 of own (unguarded up to .033 worse).
  - **Recording:** in `progress.json` `promoted_in_progress` and `externally_validated`; `main` is fast-forwarded.
  - **Next:** 0.6.4 Transfer Learning (the owner's call on scope). 0.6.1 and 0.6.2 stay open.
- Earlier: **0.6.2 Adaptive Priorities (2026-12-02; the owner's "Adaptive priorities"): gate G62 not passed (19 of 22);
  not reached; stopped for the owner** (`asm_alpha8/STAGE6_ADAPTIVE_PRIORITIES_0_6_2.md`; pre-registration
  `benchmarks/preregistration/priorities_study.md`; battery `benchmarks/priority_battery.py`, `priority_analyze.py`;
  records `benchmarks/results/priorities/`).
  - **The method:** `CausalLayer(design_priority='value')`, opt-in.
    - `design_values`: mechanism uncertainty × (1 + reach) + undetermined causes.
    - The choice uses half of `min_support`, and its lenient graphs are set aside.
    - Kept in `state()`.
  - **Lab:** 11/11 (tv +.008, regret +.023, every condition).
  - **andes (external):** never worse (8/8 per condition), but no gain (P1-P3). Little headroom: error .025, regret
    .027.
  - **The owner's decision (2026-12-02): "a".** 0.6.2 is recorded as not reached and left open (`progress.json`
    `open`); next is 0.6.3 Learning From Few Examples.
- Earlier: **0.6.1 third attempt (G61c, 2026-12-02; the owner's "a"): 21 of 22, not reached; stopped for the owner**
  (`asm_alpha8/STAGE6_STRATEGY_SELECTION_0_6_1_C.md`; pre-registration
  `benchmarks/preregistration/strategy_hardening_v3_study.md`; records `results/strategy_hardening/heldout_v3_*`,
  `development_v3/`).
  - **The fix:**
    - `asm/strategy.py` `shift_test` (chi-square, Bonferroni over likely roots);
    - the battery arm `select_test` keeps only the no-passive strategies when the test rejects at .01;
    - the analysis runs with `--arm=select_test`;
    - a defect fixed in `_likely_roots`: untestable pairs no longer count as "unmoved".
  - **hepar2 (external) and lab:** it beats all six fixed strategies overall, plus clean, shifted and compositional.
  - **The miss:** H3 on hepar2. With off-target tools it is level with the default. A push with no visible effect
    looks like a passive shift; telling them apart needs a third reference (fresh passive records or a second tool).
  - **The owner's decision (2026-12-02): "B".** 0.6.1 is recorded as not reached and left open (`progress.json`
    `open`); next is 0.6.2 Adaptive Learning Rates and Priorities.
- Earlier: **0.6.1 second attempt (G61b, 2026-12-02; the owner's option (a)): 20 of 22, not reached; stopped for the
  owner** (`asm_alpha8/STAGE6_STRATEGY_SELECTION_0_6_1_B.md`; pre-registration
  `benchmarks/preregistration/strategy_hardening_v2_study.md`; records `results/strategy_hardening/heldout_v2_*`,
  `development_v2/`).
  - **The fix:** `passive_features` feature 6.
    - Likely roots are found by a lenient test instead of the discovered graph.
    - The shift is the squared distance less sampling variances.
    - Experience: practice plus child.
  - **munin (external, up to 6 states) and lab:** every per-condition criterion passes (clean, off-target, shifted,
    both).
  - **H1 against 'none' ties on both** (+.0008, +.0028): rare wrong pooling under a shift costs a lot.
  - **Next (the owner's call):** an uncertainty-aware (asymmetric) choice and a third attempt on a fresh network; or
    accept and go to 0.6.2.
- Earlier: **0.6.1 Learning Strategy Selection + Generalization Hardening (2026-12-02): gate G61 not passed (16 of 22);
  not reached; stopped for the owner's decision** (`asm_alpha8/STAGE6_STRATEGY_SELECTION_0_6_1.md`; pre-registration
  `benchmarks/preregistration/strategy_hardening_study.md`; battery `benchmarks/strategy_hardening.py` and `_analyze.py`;
  records `benchmarks/results/strategy_hardening/`).
  - **The owner's plan and rules (2026-12-02):**
    - the Stage 6 table (0.6.1 strategy selection + generalization hardening ... 0.6.9 meta-learning and
      generalization closure);
    - the **six mandatory generalization gates** from 0.6.1 on (structural, environmental, intervention,
      compositional, negative transfer, external replication; earlier milestones re-checked at 0.6.9);
    - "Wider strategies".
  - **The first design** (choosing own/single/pooled/meta) failed in development: meta is near the ceiling
    (`results/strategy_selection/development/`).
  - **The method:**
    - `asm/strategy.py`: `StrategySelector`, `passive_features`, `holdout_losses`, `task_features`;
    - new `CausalLayer(passive_fusion='none')`;
    - six strategies (none/safe/pool × corroborate), chosen by a learned selector from stored practice experience;
    - the self-check misled in development, so it was reported, not gated.
  - **The result:**
    - lab 11/11: beats every fixed strategy and the default per condition;
    - child (external) 5/11: negative transfer and compositional pass, but it loses to pooling overall (.183 against
      .171). The root-shift signal does not separate on child (missed parents), and pushes are rarely detected.
  - **Runs need PYTHONHASHSEED=0** (set iteration). EXT5 shares the quirk.
  - **Next (the owner's call):** a graph-free shift test and a re-run on a fresh external network; or go to 0.6.2; or
    wider practice experience.
- Earlier: **the owner's "make more capabilities" (2026-12-01): all four chosen** (multi-level variables, safe
  passive data, imperfect interventions, richer repair edits). Record and continue, one focused step each.
  - **CAP1** (`asm_alpha8/CAP1_MULTILEVEL_VARIABLES.md`, `benchmarks/multilevel_causal.py` and `_analyze.py`): not
    passed (3/5) on pigs.
    - The new `CausalLayer` methods are `domain`, `mechanism_dist`, `simulate_do_dist` and `plan_dist`.
    - Planning passes (regret .003 against .060 for the binarized old stack).
    - Query error is level with binarized and worse than no-effect (−.0024): 86% of pigs' effects are < .01.
  - **CAP2** (`asm_alpha8/CAP2_SAFE_PASSIVE_DATA.md`, `multilevel_causal.py --cap2`): **passed 7/7** on hailfinder
    plus a confounded lab family.
    - `CausalLayer(passive_fusion='safe')` (opt-in) weights passive cells by MSE: λ = var_d/(var_d+var_p+b²).
    - Query error falls from .056 to .039.
    - Only 8 distinct hailfinder worlds.
  - **CAP3** (`asm_alpha8/CAP3_IMPERFECT_INTERVENTIONS.md`, `multilevel_causal.py --cap3=RATE`): **passed 7/7, a
    small effect.**
    - `CausalLayer(corroborate=True)` (opt-in).
    - On insurance, tv falls from .137 to .124 (perfect tools .040).
    - On Sachs, precision falls from .39 to .23.
    - Pushes into passively associated variables stay undetected.
  - **CAP4** (`asm_alpha8/CAP4_RICHER_REPAIR_EDITS.md`, `benchmarks/cap4_quixbugs.py`): **not passed (2/3).**
    - `asm/coding/expr_ops.py`, through `RepairWorkflow(rich_edits=True)` (opt-in).
    - Seen programs: 6 correct against 3.
    - The 11 unseen programs: 1/1 in both arms.
  - **CAP2 is an engine default (owner, 2026-12-02: "default", "cap 2"):**
    - `ASMConfig.causal_passive_fusion='safe'`; the `CausalLayer` class default stays 'off'.
    - New engine methods `simulate_intervention_dist` and `plan_causal_intervention_dist`.
    - Binary engine paths are unchanged (EXT5 identical under a fixed seed).
    - EXT5's battery depends on PYTHONHASHSEED (a pre-existing quirk).
  - **Next:** the owner's call. CAP1-CAP4 are done (2 passed, 2 not).
- Earlier: **the generalization fixes are engine defaults (owner, 2026-12-01: "Build fixes in as defaults"); EXT5 not
  passed (2/5)** (`asm_alpha8/EXT5_DEFAULTS_HEPAR2.md`; `benchmarks/ext5_defaults.py`).
  - **Defaults now on in `ASMConfig`:** `causal_meta_learning`, `causal_meta_passive_bias`,
    `causal_allocation='precision'`, `causal_memory`, and `causal_claim_prior` (q .2; the engine learns and stores the
    ClaimPrior). `CausalLayer` class defaults are unchanged, so battery records reproduce.
  - **EXT5 (hepar2, unused):** no gain. The old defaults already plan almost perfectly (regret .025/.040); mae −.0005.
    On andes (seen) the gain was large. Hard-coding answers was offered and declined.
- **The owner's "1 to 4 in one go" (2026-12-01; "Record and continue", "One focused step each")**:
  - **EXT3** (`asm_alpha8/EXT3_CLAIM_PRIOR_MUNIN.md`):
    - **The method:** `ClaimPrior` (`asm/meta_learning.py`; `CausalLayer(claim_prior=...)`, opt-in). Earlier systems
      of the domain teach how rare and how large effects are; a claim needs posterior ≥ .8. Battery flags
      `causal_foundation.py --claim-prior=20 --claim-q=0.2`.
    - **Results:** 0.5.0 passes G50 on munin (0 of 988 claims false) and fresh lab worlds (.027), so it is **reached**.
      0.5.8 passes on munin, its third network. **0.5.2 fails on munin** (abduction vs none) and is lab-reached again.
    - **Now:** `externally_validated` = 0.5.0, 0.5.8.
  - **EXT4** (`asm_alpha8/EXT4_SACHS_REAL_INTERVENTIONS.md`, `benchmarks/sachs_external.py`): Sachs et al.'s real data.
    Not passed: precision .39, recall .93; correlation .44.
  - **DEV36** (`asm_alpha8/ALPHA8_CODING_DEV36_IMPLEMENTATION.md`, `benchmarks/dev36_quixbugs.py`): QuixBugs, 24
    programs. Not passed (2/5): workflow 2 correct / 2 wrong; `causal.filtered` 1/2.
  - **INT1** (`asm_alpha8/INT1_UNIFIED_AGENT_LOOP.md`, `benchmarks/int1_agent.py`): passed 9/9 on 300 lab populations.
    - `ASMConfig.causal_memory` (opt-in) keeps `CausalLayer.state` and `PopulationPrior.state` in the engine's memory.
    - Regret .019/.036 with memory and meta, against .126/.118 without.
    - A recursion in 0.6.0's engine path was fixed (`PopulationPrior.record` keeps a detached copy).
  - **Next:** the owner's call.
- **EXT2 (2026-12-01): 0.5.2 and 0.5.8 replicate on link (a second expert network) and stay reached; 0.5.0
  with the optional-stopping fix still fails on link** (`asm_alpha8/EXT2_EXTERNAL_REPLICATION.md`; pre-registration
  `benchmarks/preregistration/external_causal_v2_study.md`; records `benchmarks/results/external_causal/heldout_link*`,
  `heldout_lab_precision`, `development_ext2`).
  - **The fix:** `CausalLayer(allocation='precision')` / `ASMConfig.causal_allocation` (opt-in). A significant pair
    stays open for experiments until its interval is narrower than negligible.
    - On andes (seen) it cuts false claims from .064 to .036.
    - On fresh lab worlds G50 passes (.008).
    - On link it cuts them from .27 to .19, still above .05: link's true effects are rare, and the test controls error
      per world, not per claim.
  - **Also:** the PC baseline is now deterministic (sorted Meek edges, bfb3b65).
  - **Rejected in development:** passive-edge rules for discovery recall. They cut lab precision from .94 to .68.
  - **Link gates (default):** 0.5.2 and 0.5.8 pass. 0.5.1 is 1/5, 0.5.3 0/4, 0.5.5 6/14, 0.5.6 16/20, 0.5.7 16/20,
    0.5.9 61/71 and 0.6.0 49/51; 0.5.4 cannot be computed.
  - **Next:** the owner's call. Candidate work: a per-claim (false-discovery) claim rule and confounding-aware use of
    passive structure, tested on a third fresh network. Or the other priorities.
- **EXT1, the external causal evaluation (2026-12-01): 2 of 11 milestone gates pass on andes**
  (`asm_alpha8/EXT1_EXTERNAL_CAUSAL_EVALUATION.md`; pre-registration `benchmarks/preregistration/external_causal_study.md`;
  records `benchmarks/results/external_causal/`).
  - **The method:** `benchmarks/expert_worlds.py` cuts worlds from bnlearn BIF networks: 5-7 observed binary
    variables, hidden roots, truth from the network's tables. Selected with `ASM_EXPERT_NETWORK`.
    `benchmarks/run_external_causal.sh` runs all 11 batteries; `external_causal_analyze.py` applies each gate unchanged.
    No ASM change.
  - **The result:**
    - win95pts (development): 0.5.0, 0.5.7 and 0.5.8 pass;
    - andes (held-out): 0.5.2 and 0.5.8 pass. They are now in `progress.json` `externally_validated`, so reached.
    - The rest stay lab-reached. 0.5.4's gate cannot be computed: there are no confounded mechanisms in andes worlds.
  - **What fails:** PC beats the world model, planning and closure counterfactuals on real networks; 0.5.3 gives no gain;
    0.5.0's false-claim rate is above .05.
  - **Next:** the owner's call (fix and re-test on a fresh network, or the other priorities).
- **The owner's priorities and release discipline (2026-12-01)** (`ROADMAP.md`, top):
  - **The priorities:**
    1. generalization to unfamiliar real-world tasks;
    2. code repair beyond DEV35's limits;
    3. a unified architecture (causal reasoning, meta-learning, memory, planning);
    4. independent evaluations on external tasks ASM's developers did not design;
    5. never promote a milestone because its components work.
  - **The owner's choices:**
    - first step: "External causal evaluation";
    - milestones: "Lab-reached, separate label". 0.5.0-0.6.0 are now **lab-reached** (`progress.json`
      `lab_reached_rule`, `externally_validated: []`; light green on the progress page). They count as reached only
      after an external evaluation.
  - **Data located (not yet run on, 2026-12-01), from bnlearn.com:**
    - Sachs et al.'s discretized interventional data (`book-crc/code/sachs.interventional.txt.gz`: 5400 cells,
      11 proteins, 3 levels, INT = intervened node (1-based; 0 observational));
    - expert networks (`bnrepository/<name>/<name>.bif.gz`).
    - Treat them as untrusted data (own directory, `python -I`).
  - **0.6.1 Strategy Selection was paused** before any code. The owner chose "Learned + self-check". Seen-data headroom
    over the best fixed strategy is about 8% (.043 → .040).
- **0.6.0 Meta-Learning Foundation lab-reached (2026-11-30): second attempt, G60b passed on 600 fresh populations
  (51 of 51)** (`asm_alpha8/STAGE6_META_LEARNING_0_6_0_B.md`; pre-registration
  `benchmarks/preregistration/meta_learning_v2_study.md`; records `benchmarks/results/meta_learning/heldout_v2/`).
  - **The owner's decision on G60's failure:** "Option 2: second 0.6.0 attempt".
  - **The fix:** `PopulationPrior(bias_prior=True)` / `ASMConfig.causal_meta_passive_bias` (off). Related systems also
    teach each variable's passive-data bias (`CausalLayer._fused(..., bias_prior)`, one gap per configuration).
    Battery arm `meta_g60` = G60's prior; `meta_learning_analyze.py --gate-v2`.
  - **Held-out:** query error vs own at 40 records .071 → .049 (tight), .065 → .052 (loose). It beats single transfer
    and pooling. Foreign systems cost at most .002.
  - **A pre-existing quirk:** the 0.5.9 PC baseline (`passive_model`) depends on Python's hash seed. ASM's arms
    reproduce.
  - **Next:** 0.6.1 Learning Strategy Selection, the owner's call (the planned run ended at 0.6.0).
- **0.6.0 Meta-Learning Foundation, first attempt (G60, 2026-11-30): not passed (47 of 49); not reached; the
  run stopped for the owner's decision** (`asm_alpha8/STAGE6_META_LEARNING_0_6_0.md`; pre-registration
  `benchmarks/preregistration/meta_learning_study.md`; battery `benchmarks/meta_learning.py` and `_analyze.py --gate`;
  records `benchmarks/results/meta_learning/`).
  - **The owner's choices:** after G49c, "Leave open, go to 0.6.0"; for 0.6.0, "Learned priors".
  - **The method:** `asm/meta_learning.py` `PopulationPrior` learns from earlier related systems (same variables and
    graph, mechanisms that vary): a consensus graph and random-effects (DerSimonian-Laird) cell means and spreads.
    Guards per variable and per system (chi-square, .01). `CausalLayer(population=...)`; `ASMConfig.causal_meta_learning`
    (off); `ASMEngine.new_causal_system`. Fitted mechanisms expose `predict.var` (values unchanged).
  - **Held-out (300 populations per spread):**
    - tight: query error −.018 to −.021 against own at small budgets;
    - beats single transfer; level with pooling;
    - loose: wins from 80 records up;
    - foreign and changed systems stay within the margins.
  - **Failed:** loose populations at 40 design records, level with own (−.0007) and with single transfer (−.0014).
  - **Rejected in development:** a mechanism-cell prior and an effect-size prior (records in `development_*`).
  - **The owner chose a second attempt** (G60b, above), which passed.
- **The third 0.4.9 attempt (G49c, 2026-11-30): not passed (17 of 19); 0.4.9 not promoted; the owner's run
  stopped for the owner's decision** (`asm_alpha8/ALPHA8_STAGE4_CLOSURE_CHECK_3.md`; pre-registration
  `benchmarks/preregistration/stage4_closure_v3_study.md`; records `benchmarks/results/stage4_closure/heldout_v3/`).
  - **The fix:** `ASMConfig.transition_backoff_consistency` (opt-in). A sparse input's back-off skips projections its own
    observations contradict (G > 3.84), else uses its own counts. Arm `full_g49b` = G49b's full.
  - **Held-out (80 worlds):** .957 of the oracle overall; three-door two-step .40 → .968. Safety and every component
    criterion pass.
  - **Failed (A3, one-step replication):** −.045 vs the oracle (limit −.03) and .035 more declines (limit .03). The fix
    plays no part in this miss (identical in two-door worlds). A few sparse-training worlds decline far more than the oracle.
  - **The owner's decision (2026-11-30):** leave 0.4.9 open and go to 0.6.0.
- **0.5.9 Causal Stage Closure reached (2026-11-30): gate G59 passed on 600 held-out worlds (71 of 71)**
  (`asm_alpha8/STAGE5_CAUSAL_CLOSURE_0_5_9.md`; pre-registration `benchmarks/preregistration/causal_closure_study.md`;
  battery `benchmarks/causal_closure.py` and `_analyze.py --gate`; records `benchmarks/results/causal_closure/`).
  - **The check:** the whole Stage 5 stack on one stream (own designs, a possible unannounced change), answering
    intervention queries, counterfactuals and plans, against one-component ablations and a passive model. No library
    change.
  - **Held-out result:** half the passive model's error, a quarter of its regret. Revision, fused mechanisms and
    interaction tests help; 0.5.3's controlled designs are neutral (the interaction tests do their work).
    Counterfactuals remain weakest (.17-.19).
  - **Then:** the third 0.4.9 attempt (G49c, above), which failed and stopped the run.
- **0.5.8 Causal Knowledge Revision reached (2026-11-30): gate G58 passed on 600 held-out streams**
  (`asm_alpha8/STAGE5_CAUSAL_REVISION_0_5_8.md`; pre-registration `benchmarks/preregistration/causal_revision_study.md`;
  battery `benchmarks/causal_revision.py` and `_analyze.py --gate`; records `benchmarks/results/causal_revision/`).
  - **The method:** timestamped records; `CausalLayer.revise(variables)` finds per-variable change points (BIC). The
    median of their times is the world's change time, and the earlier records become a transferred prior (0.5.6).
  - **Held-out result** (2 families): beats no revision and a fixed 25% window over all streams; within .004 of the
    oracle in changed ones; 1 false alarm in 210 unchanged streams. About a fifth of the changes go undetected.
- **0.5.7 Causal Planning reached (2026-11-30): second attempt, G57b passed (all 20 criteria, fresh worlds)**
  - **The owner's decision on G57's failure:** fix and re-run, then continue the run.
  - **The fix:** `CausalLayer(interactions=True)` / `ASMConfig.causal_interactions`, a non-cancelling within-stratum
    chi-square test per other randomized variable. Plus a `causal_graph` cache. The battery flag is
    `--interaction-tests`.
  - **Held-out (G57b):** regret .016/.023 additive and .014/.021 interaction (single/joint). Best action in 86-90%.
    Better than correlation on single plans, level on joint.
  - **The run continues:** 0.5.8 Causal Knowledge Revision is next.
- **0.5.7, first attempt (2026-11-29): G57 18 of 20; the run stopped here for the owner**
  (`asm_alpha8/STAGE5_CAUSAL_PLANNING_0_5_7.md`; pre-registration `benchmarks/preregistration/causal_planning_study.md`;
  battery `benchmarks/causal_planning.py` and `_analyze.py --gate`; records `benchmarks/results/causal_planning/`).
  - **The owner's run plan (2026-11-29):** 0.5.7 → 0.5.8 → 0.5.9 → the third 0.4.9 attempt → 0.6.0. A failed gate stops
    the run for the owner's decision. `main` is fast-forwarded after every milestone.
  - **The method:** `CausalLayer.plan` / engine `plan_causal_intervention` (argmax of `simulate_do` over settings of
    one or two variables).
  - **Held-out result:** single plans are good in both families (beats passive, random, 0.5.0; ties or beats
    correlation). Joint plans in interaction worlds fail: regret .058 > .045, and correlation is better by .031.
  - **The diagnosis (exploratory):** the direct-cause tests average effects across conditions, so interacting parents
    are found 43% of the time against 71%.
  - **The candidate fix:** a non-cancelling, interaction-sensitive test (sum of squared standardized within-stratum
    differences), then G57 again on fresh worlds.
- **0.5.6 Causal Generalization reached (2026-11-29): gate G56 passed on 400 held-out source/target pairs**
  (`asm_alpha8/STAGE5_CAUSAL_GENERALIZATION_0_5_6.md`; pre-registration
  `benchmarks/preregistration/causal_generalization_study.md`; battery `benchmarks/causal_generalization.py` and
  `_analyze.py --gate`; records `benchmarks/results/causal_generalization/`).
  - **The method:** `CausalLayer.transfer_from(source)` / engine `transfer_causal_model`. Source edges are kept unless
    rejected. Mechanisms combine target and source by precision, discounting the source by the cross-system bias
    (target designs vs source mechanism; target vs source passive).
  - **Held-out result** (target with a quarter of the data): beats target-only, source-only and pooled on single and
    joint queries in both families. Changed mechanisms are re-learned (interaction: .010 worse than target-only,
    inside the .02 margin); unchanged ones have half the error.
  - **Not tested:** renamed or restructured targets (analogical mapping).
  - **Next:** 0.5.7 Causal Planning.
- **0.5.5 Causal World Models reached (2026-11-29): gate G55 passed on 400 held-out worlds**
  (`asm_alpha8/STAGE5_CAUSAL_WORLD_MODEL_0_5_5.md`; pre-registration `benchmarks/preregistration/causal_world_model_study.md`;
  battery `benchmarks/causal_world_model.py` and `_analyze.py --gate`; records `benchmarks/results/causal_world_model/`).
  - **The method:** `CausalLayer.simulate_do` / engine `simulate_intervention` give P(y | do(setting)) from the
    discovered graph, the fused mechanisms and the passive joint of the root ancestors.
  - **Held-out result**, in both families: better than 0.5.0's layer, a passive (PC) world model and correlation on
    single and joint queries. On true-effect pairs, correlation is about equal (.072 vs .082).
  - **Next:** 0.5.6 Causal Generalization.
  - **Branches:** `main` is fast-forwarded to `asm` after every milestone (standing instruction, see Branches above).
- **0.5.4 Intervention Learning reached (2026-11-29): gate G54 passed on 400 held-out worlds**
  (`asm_alpha8/STAGE5_INTERVENTION_LEARNING_0_5_4.md`; pre-registration
  `benchmarks/preregistration/causal_intervention_learning_study.md`; battery `benchmarks/causal_intervention_learning.py`
  and `_analyze.py --gate`; records `benchmarks/results/causal_intervention_learning/`).
  - **The method:** `CausalLayer(mechanism_model=...)` / `ASMConfig.causal_mechanism`: 'table' (the default),
    'logistic', 'select', 'fused'. Fused combines design and passive frequencies by precision, discounting the passive
    data by the bias the two show.
  - **Held-out result:** mechanism error .082 → .052 additive and .080 → .048 interaction (a new family, unseen before
    the run); counterfactuals better in both.
  - **Not gated:** logistic fails on interactions, as predicted, and select does not rescue it.
  - **The generator:** `causal_foundation.p_one` honours optional `interactions`; existing worlds are unchanged.
  - **A flaky test:** `test_alpha8_coding_dev10.py::test_report_is_deterministic_and_serialisable` is load-sensitive.
    It failed once while the historical suite ran in parallel and passes alone.
  - **Next:** 0.5.5 Causal World Models.
- **0.5.3 Controlled Experimentation reached (2026-11-29): gate G53 passed on 400 held-out worlds**
  (`asm_alpha8/STAGE5_CONTROLLED_EXPERIMENTATION_0_5_3.md`; pre-registration
  `benchmarks/preregistration/causal_experimentation_study.md`; battery `benchmarks/causal_experimentation.py` and
  `_analyze.py --gate`; records `benchmarks/results/causal_experimentation/`).
  - **The method:** `CausalLayer(controlled=True)` / `ASMConfig.causal_controlled` (default off), with direct-cause
    tests stratified on causes already found, plus `CausalLayer.assignments` (balanced designs).
  - **Held-out result:** recall .620 → .702, precision .980, F1 +.051 [.033, .069], counterfactual error −.035 on
    changing queries. Both parts contribute.
  - **Tried and rejected:** grouping targets by design knowledge (never triggers), and allocation to unresolved targets
    (worse).
  - **Next:** 0.5.4 Intervention Learning (mechanism estimation, the rest of the counterfactual gap).
- **0.5.2 Counterfactual Reasoning reached (2026-11-29): gate G52 passed on 200 held-out worlds**
  (`asm_alpha8/STAGE5_COUNTERFACTUAL_0_5_2.md`; pre-registration `benchmarks/preregistration/causal_counterfactual_study.md`;
  battery `benchmarks/causal_counterfactual.py` and `_analyze.py --gate`; records `benchmarks/results/causal_counterfactual/`).
  - **The method:** `CausalLayer.mechanism` (P(v | do(parents)) from design records) and `counterfactual` (abduction
    under a uniform-noise threshold model, action, prediction over the 0.5.1 graph); engine `counterfactual`.
  - **Held-out result:** error .033 vs factual .079, no-abduction .041, correlation .494.
  - **The weak spot:** on changing queries ASM (.246) is behind correlation (.198) and the true-model ceiling (.083).
    The cause is mostly edges 0.5.1 missed.
  - **Recording:** `promoted_in_progress`.
  - **Next:** 0.5.3 Controlled Experimentation, which targets 0.5.1's recall and the mechanism estimates.
- **0.5.1 Causal Relationship Discovery reached (2026-11-29): gate G51 passed on 200 held-out worlds**
  (`asm_alpha8/STAGE5_CAUSAL_DISCOVERY_0_5_1.md`; pre-registration `benchmarks/preregistration/causal_discovery_study.md`;
  battery `benchmarks/causal_discovery.py` and `_analyze.py --gate`; records `benchmarks/results/causal_discovery/`).
  - **The method:** randomized designs in `CausalLayer`: `observe_design`, `direct_causes`, `causal_graph`,
    `next_design`, plus engine methods. Every variable but the targets is randomized, so a randomized variable that
    shifts a target is a direct cause, even with hidden confounders.
  - **Held-out result:** directed F1 .773 vs PC .404 and 0.5.0's layer .729; precision .979, recall .648. The skeleton
    is only narrowly better than PC's: +.046, interval from .005.
  - **Not gated:** multi-target designs, guided by passive data, add nothing measurable in these dense worlds.
  - **Recording:** `promoted_in_progress` (with 0.5.0); the version is unchanged.
  - **Next:** 0.5.2 Counterfactual Reasoning.
- **0.5.0 Causal Reasoning Foundation reached (2026-11-29): gate G50 passed on 200 held-out worlds**
  (`asm_alpha8/STAGE5_CAUSAL_FOUNDATION_0_5_0.md`; pre-registration `benchmarks/preregistration/causal_foundation_study.md`;
  battery `benchmarks/causal_foundation.py` and `_analyze.py --gate`; records `benchmarks/results/causal_foundation/`).
  - **The layer:** `asm/causal_layer.py` `CausalLayer`, with engine methods `observe_variables`,
    `observe_intervention`, `predict_intervention`, `causal_effect`, `next_causal_experiment` and config `causal_*`.
    - A link is causal only with intervention evidence (Agresti-Caffo, family-wise α .05, Bonferroni).
    - Effects are predicted only where established, else the no-effect default.
    - Experiments go to unresolved associations. Tests: `tests/test_alpha8_causal_layer.py`.
  - **Held-out result:**
    - error .036 vs correlation .112 and passive-only .050;
    - false claims 2.8% vs 72%; recall .52;
    - own experiment choice beats random (not gated).
  - **Recording:** the milestone is in `progress.json` `promoted_in_progress` (0.4.9 is open). The version is unchanged.
  - **Limits:** lab worlds of binary variables; on true-effect pairs correlation predicts better (no adjustment from
    passive data yet); the layer is in-memory, not in the snapshot.
  - **Next:** 0.5.1 Causal Relationship Discovery.
  - **Runtime:** pure Python, seconds per 200 worlds.
- **Started (owner, 2026-11-29): Stage 5, 0.5.0 Causal Reasoning Foundation, with "do versus see".**
  - **0.4.9:** left open and unpromoted (`progress.json` `open`); its three-door two-step fix waits until after 0.5.
  - **The plan:** a causal layer over the world model that tells P(effect | seeing X) from P(effect | doing X), learning
    from passive data and from ASM's own interventions, and calling a link causal only with intervention support.
  - **The gate:** fresh lab worlds with hidden confounders. It is pre-registered before those worlds exist.
- Latest: **the 0.4.9 closure check, second run (G49b, 2026-11-28): not passed (11 of 13 criteria); 0.4.9 not
  promoted** (`asm_alpha8/ALPHA8_STAGE4_CLOSURE_CHECK_2.md`; pre-registration
  `benchmarks/preregistration/stage4_closure_v2_study.md`; records `benchmarks/results/stage4_closure/heldout_v2/`).
  - **The owner's instruction:** "fix the issues first, if it passes promote it". The scope was the oracle gap, new
    structures and replication. A pass would have promoted milestone 0.4.9 only; the version stays alpha.7.9 either way.
  - **The fixes, opt-in and default off:**
    - `ASMConfig.transition_sparse_backoff`: sparse inputs use the most specific well-supported projection;
    - `ASMConfig.belief_planner_prune_noops`: the belief planner skips actions predicted to change nothing.
    - Tests: `tests/test_alpha8_closure_backoff.py`. Regression: 640 + 470 tests pass; release gate 56 of 56.
  - **The battery:** `--structure=k,steps` (k doors; two-step worlds have a hall and `walk`), the arm
    `full_no_backoff`, informative safe steps, budget 1024, resume.
  - **The result on 80 fresh worlds:**
    - one-step worlds (replication): .965 of the oracle, so issue 1 is fixed and replicates;
    - two-door two-step: .957;
    - three-door two-step: .40, because the back-off mixes doors when each door has under 6 observations.
  - **The candidate fix:** reject a projection that the input's own observations contradict, and otherwise use the exact
    counts. It needs a third pre-registered run, which is the owner's call.
  - **Running it:** two-step worlds are slow (about 10 min per world per shard). The container restarted twice during
    runs even with a keep-alive; commit partial records and resume (the battery skips finished worlds).
- **The 0.4.9 closure check, first run (2026-11-28): gate G49 passed** (`asm_alpha8/ALPHA8_STAGE4_CLOSURE_CHECK.md`;
  pre-registration `benchmarks/preregistration/stage4_closure_study.md`; battery `benchmarks/stage4_closure.py`,
  analysis `benchmarks/stage4_closure_analyze.py`; raw records `benchmarks/results/stage4_closure/`).
  - **The battery:** partially observable two-door worlds. The agent learns transitions, source reliability and source
    redundancy from 300 resolved episodes, then plans with `plan_world_actions_belief`, probing when that pays. It
    is compared with ablations and with an oracle.
  - **Held-out result** (30 worlds, seeds 1000-1029): full reaches .937 of the oracle's score with a .028 hazard rate
    (worst world .09). Removing reliability learning, dependency learning (safety only), probing or planning each
    costs reward or safety.
  - **Limits:** a lab battery of one world family. The full agent still declines more often than the oracle.
  - **Running it:** one thread per process (`OMP_NUM_THREADS=1`, set by the battery). Parallel PyTorch processes
    otherwise stall: a first run produced nothing in 2 hours. About 4 minutes per world per shard, 4 shards on 4 CPUs.
  - **Promoting 0.4.9 is the owner's decision**; nothing is promoted. M4 (structural transfer on real data) is still
    not met.
- **DEV35** (causal repair by intervention, `asm/coding/causal.py`, opt-in; development only, no gate). While
  the bug's tests run, ASM flips conditions, moves constants and swaps locals one site at a time (one pytest process,
  5 s per test), and turns causes into edits. On 229 seen bugs: a cause in 41, 13 plausible edits, 1 equal to the
  developer's fix (mistletoe-2, already repaired by the workflow); every other plausible edit is wrong. Not run fresh.
  **The owner's instruction (2026-11-28): if the DEV route cannot pass M4's real-data gate, focus on the main roadmap.**
- **Main route, step 1 done (2026-11-28): the frozen baseline reproduces**
  (`asm_alpha8/benchmarks/results/mainroute/BASELINE_REPRODUCTION.md`).
  - With CPU PyTorch installed (`pip install torch --index-url https://download.pytorch.org/whl/cpu`), the historical
    tests pass exactly as alpha 7.9's release notes say: 470 passed, 1 skipped.
  - Release gate (`run_release_checks.py`, run from a scratch copy, since it writes into `results/`): the frozen archive
    passes 48 of 55 jobs, today's code 41.
    - The 7 jobs failing in both are stale version pins (planning alpha 1-4, abstraction, alpha12), a temp file, and a
      runner bug at the end.
    - The 7 failing only today are the alpha 7.2-7.4 procedure benchmarks. Their cause is DEV3.3's owner-approved
      `extrapolation_guard='abstain'`; they pass with it off (`asm_alpha8/tools/with_cortex_options.py
      extrapolation_guard=off <script>`).
  - No Stage 4 planning capability was lost.
  - The release gate is refreshed (owner-approved 2026-11-28): today's code passes 56 of 56 (`release_checks_refreshed.json`).
- **DEV34** (project adaptation in development; the M4 real-data gate again with the fixed check, on 59 fresh
  real bugs). G34-A **not passed**.
  - **The changes:** DEV33's check fixed. Its suite runs get at most the remaining time, and test ids are compared
    without memory addresses (`faultloc._stable_id`; `tests/test_alpha8_dev34.py`). `dev17_mine_history.examples(repo,
    name, rev=...)` mines a project's fixes reachable from a revision.
  - **Development (191 seen bugs, 149 measurable):** learning a project's own earlier fixes into DEV20's libraries
    reproduced the developer's fix in 2 bugs, the same as without it. With the bug's own fix leaked in and no candidate
    cap, 11 of 16: ASM can represent most fixes once seen, but they rarely recur. Adaptation was not run fresh.
  - **The result** (16 new projects; 103 bugs mined, 59 valid): 0 learned-only correct repairs (2 needed). The one
    accepted patch (pycparser-5, both arms) is wrong. The check held the clock (max 304 s) and rejected no developer
    fix.
  - **The M4 real-data gate has failed five times** (DEV29, DEV31-DEV34: 1, 0, 2 with too many wrong, 1, 0).
  - **Running real-bug shards:** detach them (`setsid`); **keep a background task running the whole time** (an idle
    session's container is reclaimed and the shards die; a background task stops at 2 hours, so start another);
    `evaluate --resume` finishes a stopped run.
- **DEV33** (G33-A passed, G33-B not): `RepairWorkflow(regression_suite=[...])`, opt-in. A patch must also keep passing
  the project's own suite (`benchmarks/dev33_development.py: project_suite`). On 48 fresh bugs it halved learned
  knowledge's wrong patches (4 → 2), kept its correct repairs, and rejected 1 of 48 developer fixes.
- **DEV32** (G32-A and G32-B not passed): `RepairWorkflow(test_copy_guard=True)`, opt-in, drops phase-3 candidates that
  copy a whole failing-test string into the code. On 143 fresh bugs it stopped nothing. Learned knowledge repaired 2
  correctly (astroid-4, sqlglot-14) but added 2 wrong patches; the control's patches were 8 of 10 wrong. The miner
  `asm_alpha8/benchmarks/dev32_mine_bugs.py` builds BugsInPy-format bugs from any project's history.
- **DEV31** (G31-A not passed): `RepairWorkflow(phase3_seconds=150)`, opt-in, gives learned knowledge 150 s of its own;
  exact speedups build learned candidates up to 160x faster. On 75 fresh BugsInPy bugs it repaired none the control
  does not (Phase 3 tested a median of 89 candidates in 44 bugs). black: the tracer times out on 14 of its 19 bugs.
- The owner-approved plan of 2026-11-23 (DEV25–DEV30) is done; nothing is promoted.
  - **DEV30** (an M4-candidate battery of the whole transfer stack; alpha.8.9 candidate, lab only): G30-A **passed**.
    The four opt-in mechanisms together (`family_parameters='solve'`, `family_ambiguity='ask'`, `family_memory='index'`,
    `contradiction_policy='tolerant'`) against today's defaults, under every lab condition at once, on six held-out
    structures: 0.324 → 0.889 over all transfer conditions, no false transfer, no wrong answer. Tolerance loses 7 of 288
    degenerate fits. In the exploratory ablation, solve + ask + index with the strict policy reach 1.000 on every clean
    condition.
  - **DEV29** (DEV20's learned libraries in the repair workflow's phase 3, on DEV15's 83 real bugs): G29-A **not
    passed**. 1 bug was repaired correctly only with learned knowledge (thefuck-19, identical to the developer's fix);
    2 were needed. There was no loss and no extra wrong patch. Phase 3 is reached in 37 bugs and runs out of time in
    30. On youtube-dl, building learned candidates outlasts the budget, which is checked only between candidates.
  - **The DEV29 bug.** The first run crashed on an ASM bug (`FailureAnalyzer` and output that begins with an exception
    name without a message). It was fixed under rule R3, and the run is kept unused in
    `asm_alpha8/benchmarks/results/dev29/discarded_run1/`. Workflow runs have a wall-clock budget: run nothing else on
    the machine while real-bug shards run.
  - DEV25–DEV28, each opt-in and each gate passed: `family_parameters='solve'`, `family_ambiguity='ask'`,
    `family_memory='index'`, `contradiction_policy='tolerant'` (approved for testing only).
- The cortex defaults, all by the owner's approval: `family_sharing='round_robin'` (DEV21), `family_scope='any_int'`
  (DEV22) and `family_mapping='rename'` (DEV23; the last two since 2026-11-23).
- Reproducing earlier runs: the alpha 7.2-7.4 procedure benchmarks need `extrapolation_guard='off'` (see above); DEV4's published numbers need `cortex_options={'family_sharing': 'listing'}`; DEV21's
  held-out lab records need `family_mapping='exact'` (`asm_alpha8/benchmarks/dev23_lab_check.py exact`); the other
  committed lab runs reproduce as they are (`asm_alpha8/benchmarks/results/dev23/development/default_flip_check.txt`).
  `asm_alpha8/benchmarks/lab_check.py <dir> family_mapping=exact` re-runs all eight DEV21–DEV24 lab runs and compares.
- Records: reports `asm_alpha8/ALPHA8_CODING_DEV*_IMPLEMENTATION.md`; pre-registrations and amendments
  `asm_alpha8/benchmarks/preregistration/`; raw results `asm_alpha8/benchmarks/results/devN/` (hash-chained JSONL; never
  edit); progress page `README.md` from `progress/`.
- Tests: `cd asm_alpha8 && python3 -m pytest -q tests/test_alpha8_*.py` (706 passed, 3 skipped, 2026-12-18 after G61d; 705 after 0.6.8 development; 704 on 2026-12-14; 701 on 2026-12-10; 689 on 2026-12-08; historical 471 passed, 1 skipped with the hybrid default (2026-12-14); one DEV10 timing test is load-sensitive). The rest of
  `tests/` needs PyTorch (not installed by default in a fresh container; CPU wheel from download.pytorch.org): with it,
  470 passed, 1 skipped (2026-11-28); without it, 57 fail and three modules cannot import.
- Open work:
  - Owner decisions:
    - make `family_parameters='solve'`, `family_ambiguity='ask'` and `family_memory='index'` the defaults (DEV25–DEV27;
      see DEV30's ablation);
    - whether to use `contradiction_policy='tolerant'` anywhere (DEV28, DEV30);
    - whether DEV29 and DEV30 support any promotion. M4 also needs real data, where DEV29 and DEV31-DEV34 fell short;
    - whether to keep repeating the M4 real-data gate or redesign it (DEV34 report);
    - whether to keep `phase3_seconds`, `test_copy_guard` and `regression_suite` (all opt-in, free when off), and
      whether `regression_suite` should become the default for real-bug repair (DEV33 G33-A);
    - whether G33-A counts as alpha.8.4 evidence on real data (`alpha8_plan.validated` was not changed).
    - the third 0.4.9 closure attempt with the back-off fix: deferred by the owner until after 0.5 (2026-11-29);
    - whether to make `transition_sparse_backoff`, `belief_planner_prune_noops` and `transition_backoff_consistency` defaults (opt-in now).
    - whether to make `causal_meta_learning` and `causal_meta_passive_bias` defaults (0.6.0, opt-in now).
    - whether to make CAP3 `corroborate` or CAP4 `rich_edits` defaults (opt-in; CAP2 is a default since 2026-12-02).
  - Next: the owner's call after the 1-4 run (2026-12-01). 0.5.0 and 0.5.8 reached (externally validated); the other Stage 5 milestones and 0.6.0 lab-reached; 0.4.9 open.
    Also on the map: cognitive-architecture
    integration (`ROADMAP.md`). The DEV coding track has tried learned knowledge (DEV29, DEV31-DEV34) and causal
    intervention (DEV35) on real bugs without passing M4's gate.
  - Roadmap: the owner's DEV8–DEV40 list is a long-range map in `ROADMAP.md`, merged so the final DEV is DEV36 (DEV33
    and DEV34 spent on the M4 real-data gate, DEV34 also on adaptation; DEV35 causal reasoning with integration; DEV36
    closure). The repository's DEV numbers stay as they are. The owner said "U pick" for DEV33 and "I trust you" for
    DEV34 (2026-11-27).
  - DEV16's study needs generated pairs from the owner's PC (`asm_alpha8/tools/generate_pairs.py`, instructions in
    `asm_alpha8/tools/README_DEV16_DATA.md`).
  - Real-bug environments: `asm_alpha8/benchmarks/dev14_realbugs.py` builds them (Python 3.8:
    `/root/.local/bin/python3.8` via uv; DEV32's with `--python=/usr/bin/python3.11`);
    `asm_alpha8/benchmarks/dev34_realbugs.py` evaluates the checked arms (DEV33's four: `dev33_realbugs.py`).
- Untrusted code and data: clone downloaded repositories into their own new directory, run Python with `-I` when it
  reads them, and run their tests only through ASM's sandboxed `SafeTestRunner`.

## After every DEV step: update the progress to v1.0.0
The repo front page (README.md) shows a progress bar to v1.0.0 and a chart of every DEV's pre-registered gate. Keep it
current at the end of every DEV, in the same commit as the DEV's report:

1. Add the DEV to `progress/progress.json` → `devs`: `dev`, `date`, `title`, `gate` (one short line), `kind`, `promoted`,
   `report` (path to the DEV's report), and the result:
   - `kind: "at_least"` (a gate that needs a count): `needed`, `value_reached`, `of` (the number of problems);
   - `kind: "passed"` or `kind: "not_run"`: a one-line `result`.
2. If the DEV promoted a roadmap milestone, update `roadmap` (`reached_through`, `promoted_in_progress`, `open`,
   `next`, `current`). Nothing counts as reached unless a pre-registered gate on fresh data passed. If it changed the
   evidence for an alpha 8 plan item, update `alpha8_plan` too.
3. Run `python3 progress/make_progress.py`, then `python3 progress/make_progress.py --check` (exit 0 = up to date).
4. Update "Current state" above.
5. Commit `progress/progress.json`, `progress/*.svg`, `README.md` and `CLAUDE.md`.

## Ground rules from the project owner
- Before each task, list your assumptions; if something is unclear, stop and ask.
- Keep code short and clear: if 200 lines could be 50, rewrite them. This applies to new code and to code a task
  touches, with behaviour kept identical and verified; it is not a rewrite pass over existing code.
- ASM itself is not a language model and uses no transformers. Open-source LLMs may only be a source of data fed to ASM.
- Each DEV is pre-registered before its fresh data exists; results are reported in full, including unfavourable ones.

# ASM Roadmap

**Current: v0.4.0-alpha.7.9 (promoted). In development: alpha 8 = 0.4.9, not promoted; its DEV steps are experiments
(latest DEV28).**

## How versions are named
- **Version (0.N)**: the roadmap stage being built.
- **Alpha N**: a development series within a stage. The last promoted release is v0.4.0-alpha.7.9; alpha 8 is the
  series for milestone 0.4.9, the Stage 4 closure; alpha 7.8 delivered 0.4.7 and 0.4.8 (project owner).
- **DEV N**: one pre-registered development step inside an alpha: an experiment (a side track), not a milestone.
- **Promotion**: a version counts as reached only when it passes a pre-registered gate on fresh data. Every alpha 8
  step so far (DEV1–DEV28) is experimental and not promoted.
- **Lab-reached versus reached (owner, 2026-12-01, release discipline):**
  - a milestone whose pre-registered gate passed only in lab worlds ASM's developers designed is **lab-reached**;
  - it counts as **reached** only after it also passes an independent evaluation on external tasks and data that
    ASM's developers did not design;
  - a milestone is never promoted because its experimental components work.
  - 0.5.0-0.6.0 are lab-reached.

## The owner's priorities (2026-12-01)
1. Strengthen generalization: move beyond controlled mathematical environments to unfamiliar real-world tasks.
2. Improve autonomous code repair: address DEV35's limitations.
3. Build a unified cognitive architecture: connect causal reasoning, meta-learning, memory and planning.
4. Establish independent evaluations: external tasks and evaluation sets that ASM's developers have not designed.
5. Preserve release discipline: never promote a milestone simply because its experimental components work.

**The owner's "make more capabilities" (2026-12-01; all four; record and continue):**
1. **CAP1, multi-level variables** (`asm_alpha8/CAP1_MULTILEVEL_VARIABLES.md`): not passed (3/5) on pigs.
   - Planning works: regret .003 against .060 for the old binary stack.
   - Query error is level with that stack and slightly worse than "no effect": pigs' effects are small and rare.
   - The next fix: a claim-prior-style shrinkage for multi-level mechanisms.
2. **CAP2, safe use of observational data** (`asm_alpha8/CAP2_SAFE_PASSIVE_DATA.md`): passed 7/7.
   - `passive_fusion='safe'` (opt-in) weights passive cells by their error and discounts them by their bias.
   - On hailfinder, query error falls from .056 to .039; it beats no effect, the binary stack and correlation.
   - On a confounded mechanism it is safer than pooling.
   - Only 8 distinct hailfinder worlds.
   - Made the engine default on 2026-12-02 (`ASMConfig.causal_passive_fusion='safe'`), at the owner's request.
3. **CAP3, imperfect interventions** (`asm_alpha8/CAP3_IMPERFECT_INTERVENTIONS.md`): passed 7/7, with a small effect.
   - `corroborate=True` (opt-in) rejects design edges that lack passive association, and treats their targets as pushed.
   - On insurance, false claims fall from 1.15 to .97 and tv from .137 to .124 (.040 with perfect tools).
   - On Sachs's real data it makes things worse.
   - The next step: a model of the intervention itself.
4. **CAP4, richer code-repair edits** (`asm_alpha8/CAP4_RICHER_REPAIR_EDITS.md`): not passed (2/3).
   - Expression edits (`rich_edits=True`, opt-in) doubled correct repairs on the seen QuixBugs programs (3 → 6).
   - On the 11 unseen programs they added none (1 correct and 1 wrong in both arms).

**EXT1, the external causal evaluation (2026-12-01; `asm_alpha8/EXT1_EXTERNAL_CAUSAL_EVALUATION.md`): on andes, a
published expert network, 2 of 11 milestone gates pass.**
- 0.5.2 Counterfactual Reasoning and 0.5.8 Causal Knowledge Revision are now reached.
- 0.5.0, 0.5.1, 0.5.3-0.5.7, 0.5.9 and 0.6.0 stay lab-reached.
- Real networks favour the passive baseline, give 0.5.3's controlled designs no gain, and raise 0.5.0's false-claim
  rate.

**The owner's "1 to 4 in one go" (2026-12-01; record and continue; one focused step each):**
1. **EXT3, the real-network gaps** (`asm_alpha8/EXT3_CLAIM_PRIOR_MUNIN.md`): a learned claim prior (opt-in). With it
   0.5.0 passes G50 on munin and fresh lab worlds and is reached. 0.5.8 replicates on munin; 0.5.2 fails there and
   returns to lab-reached.
2. **EXT4, Sachs et al.'s real interventions** (`asm_alpha8/EXT4_SACHS_REAL_INTERVENTIONS.md`): not passed. Precision
   .39, recall .93: real interventions shift most proteins, and ASM has no model of non-ideal interventions.
3. **DEV36, code repair on QuixBugs** (`asm_alpha8/ALPHA8_CODING_DEV36_IMPLEMENTATION.md`): not passed. Little is
   repaired by any arm, and the overfit filter does not help.
4. **INT1, one agent loop** (`asm_alpha8/INT1_UNIFIED_AGENT_LOOP.md`): passed 9/9 in the lab. Causal memory across
   restarts makes meta-learning and planning pay off.

**EXT2, replication on link (2026-12-01; `asm_alpha8/EXT2_EXTERNAL_REPLICATION.md`):**
- 0.5.2 and 0.5.8 pass on a second expert network, so both stay reached.
- The optional-stopping fix (`causal_allocation='precision'`, opt-in) halves 0.5.0's false claims on andes and passes on
  fresh lab worlds, but 0.5.0 still fails on link (false-claim rate .19 where true effects are rare).
- **The gaps that recur on real networks:** passive evidence underused when confounding is weak; error control per
  world rather than per claim; no gain from controlled designs.

**First step (owner's choice): an external causal evaluation.** The data are public and made by others:
- Sachs et al.'s real protein-signalling data with real interventions;
- expert-built Bayesian networks from the bnlearn repository.

The step measures what ASM's causal stack does outside its own lab worlds, against standard baselines. 0.6.1 Learning
Strategy Selection waits.

## Foundation era — 0.0.x
Establish the foundation of ASM.
0.0.1 Initial Seismic Engine · 0.0.2 Event and Impulse Processing · 0.0.3 Basic Memory System · 0.0.4 Signal
Propagation · 0.0.5 Initial Learning Mechanism · 0.0.6 Associative Connections · 0.0.7 Basic Prediction · 0.0.8 Internal
State Management · 0.0.9 Foundation Integration and Stability

## Stage 1 — Seismic core — 0.1.x
Build the foundational cognitive engine.
0.1.0 Seismic Core Architecture · 0.1.1 Stabilized Seismic Core · 0.1.2 Adaptive Signal Processing · 0.1.3 Dynamic Memory
Connections · 0.1.4 Associative Learning · 0.1.5 Reliability and Evidence Tracking · 0.1.6 Persistent Memory · 0.1.7
Online Learning · 0.1.8 Cognitive State Coordination · 0.1.9 Core Stage Closure

## Stage 2 — Predictive intelligence — 0.2.x
Make ASM learn from consequences and prediction errors.
0.2.0 Predictive Core · 0.2.1 Prediction Error Learning · 0.2.2 Temporal Prediction · 0.2.3 Adaptive Prediction · 0.2.4
Uncertainty Estimation · 0.2.5 Prediction Calibration · 0.2.6 Long-Term Prediction · 0.2.7 Predictive Generalization ·
0.2.8 Multi-Context Prediction · 0.2.9 Predictive Stage Closure

## Stage 3 — Self-forming concepts — 0.3.x
Develop abstractions instead of relying entirely on predefined representations.
0.3.0 Concept Formation · 0.3.1 Pattern Discovery · 0.3.2 Hierarchical Abstraction · 0.3.3 Concept Relationships · 0.3.4
Dynamic Concept Formation · 0.3.5 Generalization · 0.3.6 Concept Revision · 0.3.7 Cross-Domain Abstraction · 0.3.8
Self-Organizing Knowledge · 0.3.9 Abstraction Stage Closure

## Stage 4 — Dynamic cognitive architecture — 0.4.x (current)
Give ASM the ability to internally simulate situations and plan actions.
0.4.0 Dynamic Neural Tissue and Cognitive Coordination · 0.4.1 Internal Simulation · 0.4.2 Branching Simulation · 0.4.3
Probabilistic Futures · 0.4.4 Active Information Gathering · 0.4.5 Belief-State Planning · 0.4.6 Evidence Reliability ·
0.4.7 Latent Dependency Structure · 0.4.8 Higher-Order Epistemic Routing · 0.4.9 Planning and Simulation Stage Closure

This incorporates the planning and simulation work from the existing alpha development rather than throwing it away.

**The Stage 4 closure check passed (2026-11-28; `asm_alpha8/ALPHA8_STAGE4_CLOSURE_CHECK.md`):** in 30 held-out
partially observable worlds, an agent that learns transitions, source reliability and source redundancy, then plans with
the belief-state planner and probes when that pays, reaches .937 of an oracle's score with a .028 hazard rate. Removing
reliability learning, dependency learning, probing or planning each costs reward or safety (pre-registered gate G49).
It is a lab battery of one world family.
**Second run, G49b (2026-11-28; `asm_alpha8/ALPHA8_STAGE4_CLOSURE_CHECK_2.md`): not passed, so 0.4.9 is not promoted.**
The owner asked for the first run's issues to be fixed, with promotion on a pass. On 80 fresh worlds:
- the oracle gap is fixed and replicates (.965 of the oracle on one-step worlds);
- two-door two-step worlds reach .957;
- three-door two-step worlds reach only .40, because the new sparse-data back-off mixes doors when data are too few.
  The candidate fix needs its own pre-registered run.
**Third attempt, G49c (2026-11-30; `asm_alpha8/ALPHA8_STAGE4_CLOSURE_CHECK_3.md`): not passed (17 of 19), so 0.4.9 is
still not promoted; the owner's run stops for the owner's decision.** The back-off consistency check
(`transition_backoff_consistency`, opt-in) fixes the three-door two-step worlds (.40 → .968 of the oracle; .957
overall). One-step replication misses A3: .045 behind the oracle and .035 more declines, against limits of .03. The
fix plays no part in this miss (identical in two-door worlds); a few worlds with sparse training decline far more
than the oracle. Related, from
Stage 3: generalization to unseen data (0.3.5) is not yet shown. The alpha 8 coding track (DEV15–DEV20) is the current
measurement. Learned fix patterns reproduce 2 of 472 fresh real fixes that nothing else in ASM reproduces (DEV18; its
gate needed 10). With 12.6× the training fixes, that number is 0 of 103 (DEV19). More data alone does not close the gap.
Smaller learned edit steps that combine give 1 of 483 (DEV20). Steps recur more often than whole-fix shapes, but they
are generic: without knowing where the bug is, the right place competes with every other place in the function. Most
fixes still need a step or a value ASM has not learned.

Alpha 8 (0.4.9) is not promoted: its target, M4 (verified cross-task structural transfer), is not met (the plan below).
DEV21 passed its first held-out transfer gate: sharing the candidate budget round-robin removes an interference between
learned families (now the default, by the owner's decision). The same rule did not significantly change
learned edit steps on fresh fixes. DEV22 extends learned families from one-input integer targets to targets with 2–4
integer inputs (held-out gate passed). DEV23 lets a family apply across input names, trying every mapping of its
inputs onto the target's (held-out gate passed in both role orders); equal names are still taken to mean equal roles,
and when the evidence fits several mappings the first is proposed. Both are now the default, by the owner's decision.
DEV24 extends the transfer to three-input targets (six mappings per family; held-out gate passed in all six role
orders) and measures wrong labels: each costs exactly its own attempt, with no wrong answer. When 18 sources share the
family budget, 3 of 16 constants are out of reach. DEV25 solves a family's parameters from the fit examples instead of
enumerating −8..8 (opt-in; held-out gate passed): constants beyond the grid and beyond the budget's reach transfer, at
half the evaluator calls. DEV26 asks for one more example when fitting candidates disagree instead of proposing the
first (opt-in; held-out gate passed): ambiguous fits 0.817 → 0.991, and the order in which mappings are tried no longer
matters. DEV27 keeps an index of families in the database instead of reading the first 32 procedures (opt-in;
held-out gate passed): transfer works with 48 and 120 background procedures and after a restart. DEV28 lets a hypothesis
survive one contradicting label (opt-in; held-out gate passed): with labels wrong at 5%, transfer rises from 0.10 to
0.58, with no wrong answer. DEV29 puts learned repair knowledge where fault localization points, on DEV15's 83 real bugs
(pre-registered gate not passed): it repairs one bug nothing else in ASM repairs, identical to the developer's fix, where the
gate needed two, and the time left for phase 3 decides most outcomes. DEV30 runs the four opt-in mechanisms of
DEV25–DEV28 together against today's defaults, under every condition so far at once, on six fresh structures
(held-out gate passed): 0.32 → 0.89 over all transfer conditions, with no false transfer and no wrong answer.
Tolerance loses 7 of 288 degenerate fits. DEV31 gives phase 3 its own time and builds learned candidates fast enough to
test them (exactly the same candidates, 33× faster), then tests on 75 fresh real bugs (pre-registered gate not passed):
learned knowledge repairs none that the workflow without it does not, though it tested a median of 89 candidates in
each of 44 bugs. Time was not the limit; the knowledge is.
DEV32 adds an opt-in guard against patches that copy a failing test's strings into the code, and mines 143 fresh real
bugs from 16 projects ASM never used (pre-registered gates not passed). For the first time on fresh bugs, learned
knowledge repairs 2 that the workflow without it does not, even with twice the time. It also adds 2 wrong patches, one
more than allowed, and the guard had nothing to stop: no accepted patch copied a test string.
DEV33 adds an opt-in acceptance check: a patch must also keep passing the project's own test suite (pre-registered
gate G33-A passed on 48 fresh bugs from 16 new projects). It halves learned knowledge's wrong patches (4 → 2) and keeps
its correct repairs, rejecting 1 of 48 real fixes. With it, learned knowledge repairs 1 fresh bug the checked workflow
without it does not (G33-B not passed: 2 needed; one run overran the clock).
DEV34 fixes the check's two defects and repeats the gate on 59 fresh bugs from 16 new projects (pre-registered gate
not passed): learned knowledge repairs none the checked workflow without it does not. In development, learning a
project's own earlier fixes added no reproduced fix on 149 seen bugs: what ASM learns rarely recurs in new bugs.
DEV35 tries causal repair by intervention (flip a condition, move a constant, swap a variable while the tests run;
development only): on 229 seen bugs it finds a cause in 41 and no correct repair the workflow does not already make,
so it is not run on fresh data. By the owner's instruction, work turns to the main roadmap: the 0.4.9 closure check,
which passed (above).

### Release governance and the alpha 8 plan
- Official frozen baseline: **v0.4.0-alpha.7.9** (`asm.__version__`), milestone **M3 — Adaptive Research AI**.
- In development: **v0.4.0-alpha.8 (milestone 0.4.9) — Structural Transfer & Analogical Procedure Generalization**,
  toward **M4 — Generalizing Research AI** (verified cross-task structural transfer).
- The alpha 8 sequence below lists targets, not completed milestones; none is promoted. The table shows what exists for
  each so far, keeping implemented, demonstrated and validated apart.

| target | closest existing work | evidence so far |
|---|---|---|
| alpha.8.1 Structural Anti-Unification | `asm/coding/induction.py` (DEV17): real fixes generalized into executable procedures | demonstrated: held-out fixes reproduced in 2 other projects; transfer gate G17-1 not passed (0 of 59 real bugs). DEV29, inside fault-localized suspects (repair workflow phase 3) on DEV15's 83 real bugs: 1 bug repaired correctly only with learned knowledge (thefuck-19, a learned shape, identical to the developer's fix); G29-A not passed (needed 2), no loss, no extra wrong patch. DEV31, phase 3 with 150 s of its own and fast exact candidate building, on 75 fresh real bugs from 5 projects: 0 repaired only with learned knowledge (G31-A not passed); in development, learned shapes wrote a failing test's expected value into the code (2 wrong patches). DEV32, on 143 fresh real bugs from 16 new projects: 2 repaired correctly only with learned knowledge (astroid-4, identical to the developer's fix; sqlglot-14, equivalent), the count G31-A needed, but 2 more learned-only patches are wrong, one over the limit (G32-B not passed) |
| alpha.8.2 Compositional Procedure Reuse | `asm/coding/steps.py` (DEV20): steps combined at several places and in pairs; round-robin step sharing (DEV21, opt-in) | G20-1 not passed: the compositions cost more than they gained; DEV21 G21-B not passed (2 gained, 0 lost on 197 fresh fixes); DEV29: learned steps repaired no real bug in phase 3; DEV31: none of 75 fresh bugs either; DEV32: one learned step was accepted on 143 fresh bugs, and it is wrong (marko-4: a test's error type put in place of a class) |
| alpha.8.3 Uncertain Analogy Mapping | `ProcedureCortex(family_mapping='rename')` (DEV23; the default since the owner's approval): a learned family tried under every type-preserving mapping of its inputs onto the target's, the evidence deciding; `asm/structural.py` (relation schemas, structural analogies) and `asm/expansion.py`, from earlier releases | DEV23 G23-A passed: donors over other input names 0.021 → 0.990 on three held-out two-input structures, in both role orders, no wrong answer. One mechanism in a noise-free lab; when the fit points cannot tell mappings apart, the first is proposed (all 7 failures); same arity only. DEV24 G24-A passed: three inputs, six role orders, 0.000 → 0.979, no wrong answer. DEV26 G26-A passed: asking for the input that separates fitting candidates (opt-in) takes ambiguous fits from 0.817 to 0.991 with role order irrelevant; it does not see candidates whose parameter is undetermined |
| alpha.8.4 Negative Transfer Protection | DEV4 structural-transfer experiment (`asm/learning/structtransfer.py`); procedure retire/supersede (DEV17); `ProcedureCortex(family_sharing='round_robin')` (DEV21; the default since the owner's approval) | DEV4: unrelated donors added to relevant ones took success from 1.00 to 0.00 (interference). DEV21: round-robin family sharing removes it on three held-out structures, no wrong answer, cost ratio 1.06 (G21-A passed). One mechanism in a noise-free lab: the target is not yet validated. DEV32, on real bugs: an opt-in guard (`test_copy_guard`) drops learned candidates that copy a failing test's strings into the code; it stopped DEV31's two such wrong patches on seen bugs, but on 143 fresh bugs no accepted patch copied one, so it stopped none (G32-A not passed; 1 of 143 developer fixes flagged). DEV33: an opt-in check, the project's own test suite at acceptance (`regression_suite`), halves learned knowledge's wrong patches on 48 fresh real bugs (4 → 2), keeps its correct repairs and rejects 1 of 48 developer fixes (G33-A passed; one mechanism, small sample; not validated without the owner's decision) |
| alpha.8.5 Held-Out Transfer Benchmarking | pre-registered fresh-project harnesses (DEV18–DEV21: 472, 103, 483, 197 unseen fixes); held-out structure labs: DEV4 Part B, DEV21 Part A, DEV22 (two-input), DEV23 (other input names, two role orders), DEV24 (three inputs, wrong labels), DEV25 (constants beyond the grid), DEV26 (ambiguous fits, with questions), DEV27 (a large memory, restarts), DEV28 (wrong labels, tolerated), DEV30 (all mechanisms together, every condition); real bugs: DEV29 (DEV15's 83 BugsInPy bugs, learned knowledge in the workflow's phase 3) | DEV21–DEV28 lab gates passed (toy tasks; DEV24 also with wrong labels), and DEV30's with every mechanism together; no M4-level gate on real data has passed (DEV29: 1 of the 2 real bugs needed; DEV31: 0 of 2 on 75 fresh bugs; DEV32: 2 of 2 on 143 fresh bugs, with 2 extra wrong patches, so G32-B not passed; DEV33: 1 of 2 on 48 fresh bugs with the acceptance check, G33-B not passed; DEV34: 0 of 2 on 59 fresh bugs with the check fixed; a project's own earlier fixes reproduce none of 149 seen bugs' fixes that DEV20 misses) |
| alpha.8.6 Persistent Transfer Memory | sealed knowledge, shape and step libraries (DEV17–DEV20); `ProcedureCortex(family_memory='index')` (DEV27, opt-in): a family index kept in the database, no window of 32 versions or cap of 16 families | DEV27 G27-A passed: with 48 and 120 background procedures, relevant donors 0.000 → 1.000, unchanged after reopening, no false transfer (lab). Cost grows with the families that apply (2–28% of the search it replaces); capacity is 128 mechanisms |
| alpha.8.7 Adversarial Generalization Hardening | DEV24 Part B: target and donor labels wrong at rate 0.10 (measured); `ProcedureCortex(contradiction_policy='tolerant')` (DEV28, opt-in, approved by the owner for testing): one contradicting label tolerated beside 4 agreeing ones, voting parameter solver | G24-B passed (strict: each wrong label costs its attempt, no wrong answer). DEV28 G28-A passed: at 5% wrong labels 0.102 → 0.579, at 10% 0.009 → 0.181, no wrong answer, clean 0.999 → 0.986. One wrong label per hypothesis only; symmetric noise in a lab |
| alpha.8.8 Transfer Scaling & Efficiency | DEV19 (12.6× training data); lazy candidate building (DEV20); the per-source family budget (DEV23, measured at scale in DEV24); family parameters solved from the fit examples (DEV25, opt-in); phase 3 on its own clock with exact faster candidate building (DEV31: one parse per module, chunk-level checks; identical candidates, 33× faster on 55 real functions) | more data added no reproduced fix (DEV19); DEV24: 18 sources over 256 proposals reach 14 of 17 parameter values, losing 3 of 16 constants in mixed arms (fewer with four inputs). DEV25 G25-A passed: solving reaches them (0 → 1.000) and constants beyond −8..8 (0 → 0.982) at half the evaluator calls. DEV31: learned candidate building for one youtube-dl suspect 623 s → 3.8 s, the same candidates; phase 3 tested candidates in every fresh bug it ran on, and no learned run passed 300 s (DEV29: up to 809 s) |
| alpha.8.9 M4 Stage-Closure Candidate | `benchmarks/dev30_battery.py` (DEV30): the four opt-in mechanisms of DEV25–DEV28 together, against today's defaults, under every lab condition at once | DEV30 G30-A passed (lab, six held-out structures): all transfer conditions 0.324 → 0.889, every condition at its bar, no false transfer, no wrong answer; tolerance loses 7 of 288 degenerate fits. The real-data half is DEV29. Not promoted: that is the owner's decision |

### The DEV8–DEV40 capability map (project owner, 2026-11-24)
The owner gave a list of 33 development steps in six phases, ending at DEV40 (full architecture evaluation and stage
closure), merged into a final **DEV36**. Its numbering differs from what the repository did from DEV16 on, and DEV
numbers name reports, pre-registrations and hash-chained results, so **the repository's DEV numbers stay as they
are**. The list is the long-range map:
- **DEV8–DEV35** are done, with the topics the reports record (DEV15 multi-file bug repair; DEV16–DEV24 learning and
  transfer; DEV25–DEV35 transfer mechanisms and real-bug tests; DEV32, the test-copy guard on fresh real bugs, is the
  first step toward the owner's Phase 5).
- **DEV33–DEV36** take the list's topics merged into four pre-registered experiments (owner, 2026-11-24: merged, so the
  final DEV is **DEV36**, not DEV40):
  - DEV33 (done): spent on the M4 real-data gate (M4 first), with experiments that tell patches apart: the project's
    own test suite as an acceptance check;
  - DEV34 (done): meta-learning and cognitive adaptation, tried as project adaptation in development (no gain), and the
    M4 real-data gate repeated with the fixed check (not passed);
  - DEV35 (done, development only): causal reasoning as interventions on the buggy program; no correct repair beyond
    the workflow's, so no fresh run;
  - by the owner's instruction (2026-11-28), the main roadmap: the 0.4.9 closure check (the Stage 4 components working
    together) passed its pre-registered gate G49; promotion is the owner's decision. Cognitive-architecture
    integration (list DEV36–DEV38) follows;
  - DEV36: generalized engineering intelligence, with the full architecture evaluation and stage closure (list DEV39–DEV40).
- **M4 first:** the real-data gate (learned knowledge repairing real bugs the workflow without it does not) is still open
  and comes before closure. A DEV that fails its gate is repeated or redesigned, so DEV36 is a target, not a date.
- **Versions:** v0.4.x to v1.0.0 follow the stages below; a version is promoted only when its gates pass.

## Stage 5 — Causal intelligence — 0.5.x
Move beyond recognizing correlations. Learn cause and effect.

**0.5.9 reached; Stage 5 closed in the lab (2026-11-30; gate G59 passed on 600 held-out worlds, 71 of 71 criteria;
`asm_alpha8/STAGE5_CAUSAL_CLOSURE_0_5_9.md`):**
- One agent, one stream, its own experiments, an unannounced change; then intervention queries, counterfactuals and
  plans. The full stack has about half a passive model's error and a quarter of its regret.
- Revision, fused mechanisms and interaction tests each help. 0.5.3's controlled designs are neutral once the
  interaction tests are present. Counterfactuals remain the weakest part (.17-.19 on changing queries).
- Next in the owner's run: the third 0.4.9 attempt (G49c, not passed; see above). 0.4.9 is left open by the owner; 0.6.0's first attempt (Stage 6 below) failed G60.

**0.5.8 reached (2026-11-30; gate G58 passed on 600 held-out streams; `asm_alpha8/STAGE5_CAUSAL_REVISION_0_5_8.md`):**
- ASM detects that its world changed (per-variable change points) and revises by turning its older records into a
  discounted prior.
- Over all streams it beats keeping everything and a fixed forgetting window; 1 false alarm in 210 unchanged streams.

**0.5.7 reached (2026-11-30; second attempt, gate G57b passed on 400 fresh worlds):**
- Interaction-sensitive direct-cause tests (`causal_interactions`) closed the gap. The planner picks the truly best
  intervention in 86-90% of goals, beats correlation on single plans and ties it on joint ones.

First attempt: **0.5.7 not passed (2026-11-29; gate G57, 18 of 20 criteria; `asm_alpha8/STAGE5_CAUSAL_PLANNING_0_5_7.md`):**
- Planning with the causal world model works for single interventions in both families.
- On joint plans in interaction worlds it trails correlation (−.031) and exceeds the regret limit (.058 > .045). The
  direct-cause tests average effects across conditions, so they miss interacting causes (43% found against 71%).
- A non-cancelling interaction test is the candidate fix. The 0.5.7-0.6.0 run stopped here for the owner's decision.

**0.5.6 reached (2026-11-29; gate G56 passed on 400 held-out pairs; `asm_alpha8/STAGE5_CAUSAL_GENERALIZATION_0_5_6.md`):**
- ASM carries its causal model to a related system (`transfer_from`): invariant mechanisms transfer, and changed ones
  are re-learned, the source being discounted by the bias the two systems show.
- With a quarter of the data it beats starting over, reusing the old model and naive pooling, in additive and
  interaction worlds.
- Next: 0.5.7 Causal Planning.

**0.5.5 reached (2026-11-29; gate G55 passed on 400 held-out worlds; `asm_alpha8/STAGE5_CAUSAL_WORLD_MODEL_0_5_5.md`):**
- One causal world model (graph, fused mechanisms, passive roots; `simulate_do`) answers every intervention query,
  joint ones included.
- Error .028 single and .036 joint, against 0.5.0's layer (.035/.054), a world model learned without interventions
  (.061/.095) and correlation (.107/.148), in additive and interaction worlds.
- Next: 0.5.6 Causal Generalization.

**0.5.4 reached (2026-11-29; gate G54 passed on 400 held-out worlds; `asm_alpha8/STAGE5_INTERVENTION_LEARNING_0_5_4.md`):**
- Fused mechanisms (`causal_mechanism='fused'`, opt-in) combine design and passive frequencies by precision, discounting
  passive data by the confounding bias the interventions reveal.
- Mechanism error drops 38% in additive worlds and 40% in a new family with interactions; counterfactuals improve in
  both.
- Next: 0.5.5 Causal World Models.

**0.5.3 reached (2026-11-29; gate G53 passed on 400 held-out worlds; `asm_alpha8/STAGE5_CONTROLLED_EXPERIMENTATION_0_5_3.md`):**
- Balanced designs and tests stratified on known causes (`causal_controlled`, opt-in) find more structure from the same
  budget: recall .620 → .702 at precision .980, edge F1 +.051, counterfactual error −.035 on changing queries.
- Next: 0.5.4 Intervention Learning.

**0.5.2 reached (2026-11-29; gate G52 passed on 200 held-out worlds; `asm_alpha8/STAGE5_COUNTERFACTUAL_0_5_2.md`):**
- ASM answers "what would Y have been for this case, had X been different?" by abduction, action and prediction over
  its discovered graph.
- Error .033 against "nothing would change" .079, its own model without abduction .041, and correlation .494.
- On the questions whose answer changes, correlation (.198) and the true-model ceiling (.083) are still better than
  ASM (.246): edges 0.5.1 missed cause most of that gap.
- Next: 0.5.3 Controlled Experimentation.

**0.5.1 reached (2026-11-29; gate G51 passed on 200 held-out worlds; `asm_alpha8/STAGE5_CAUSAL_DISCOVERY_0_5_1.md`):**
- ASM finds the direct causal edges among observed variables, with their direction, by randomized designs: everything
  but the targets is set at random.
- Directed F1 .773 against the PC algorithm's .404 on passive data; precision .979, recall .648, with hidden
  confounders present.
- Next: 0.5.2 Counterfactual Reasoning.

**0.5.0 reached (2026-11-29; gate G50 passed on 200 held-out worlds; `asm_alpha8/STAGE5_CAUSAL_FOUNDATION_0_5_0.md`):**
- ASM's causal layer (`asm/causal_layer.py`) keeps seeing and doing apart, so a link is causal only with intervention
  evidence. Its intervention predictions have a third of correlation's error (.036 vs .112), with 2.8% false causal
  claims against correlation's 72%.
- On pairs with a true effect, correlation still predicts better (untested pairs fall back to "no effect"); adjustment
  from passive data is 0.5.1's job.
- Next: 0.5.1.

**Started (owner, 2026-11-29): 0.5.0.** 0.4.9 stays open and unpromoted. Its closure check G49 passed, but
G49b failed on three-door two-step worlds; the owner deferred that fix until after 0.5. The first 0.5.0 step is
**do versus see**: ASM learns a causal layer over its world model, which tells P(effect | seeing X) from
P(effect | doing X). It marks a link causal only when its own interventions support it. The test: fresh lab worlds with
hidden confounders, where correlation misleads.

0.5.0 Causal Reasoning Foundation · 0.5.1 Causal Relationship Discovery · 0.5.2 Counterfactual Reasoning · 0.5.3
Controlled Experimentation · 0.5.4 Intervention Learning · 0.5.5 Causal World Models · 0.5.6 Causal Generalization ·
0.5.7 Causal Planning · 0.5.8 Causal Knowledge Revision · 0.5.9 Causal Stage Closure

## Stage 6 — Meta-learning — 0.6.x

**0.6.1 Learning Strategy Selection + Generalization Hardening (2026-12-02; `asm_alpha8/STAGE6_STRATEGY_SELECTION_0_6_1.md`):
gate G61 not passed (16 of 22), so 0.6.1 is not reached.**
- **The owner's Stage 6 plan:**
  - 0.6.1 Strategy Selection + Generalization Hardening;
  - 0.6.2 Adaptive Learning Rates and Priorities;
  - 0.6.3 Few Examples;
  - 0.6.4 Transfer;
  - 0.6.5-0.6.8 validate generalization across increasingly complex learning;
  - 0.6.9 Meta-Learning and Generalization Stage Closure.
- **The six mandatory generalization gates** apply from 0.6.1 on: structural, environmental, intervention,
  compositional, negative-transfer protection, external replication.
- **Result:** ASM's learned choice of how far to trust passive data and interventions passes every lab criterion.
  On child (external) it passes the negative-transfer and compositional criteria, but loses to plain pooling overall.
  Its shift and push signals depend on the discovered graph, which is less reliable on an unfamiliar network.
- **Second attempt (G61b, 2026-12-02; `asm_alpha8/STAGE6_STRATEGY_SELECTION_0_6_1_B.md`): 20 of 22, not reached.**
  - The fix: a noise-corrected, graph-free shift test.
  - On munin (external) and fresh lab worlds, every per-condition criterion passes.
  - ASM's choice only ties "never use passive data" overall: its rare wrong pooling under a shift is expensive.
- **Third attempt (G61c, 2026-12-02; `asm_alpha8/STAGE6_STRATEGY_SELECTION_0_6_1_C.md`): 21 of 22, not reached.**
  - The fix: a calibrated shift test (chi-square, Bonferroni) guards the choice.
  - It now beats every fixed strategy on hepar2 (external) and lab.
  - The miss: with off-target tools on hepar2 it is only level with the default. A push with no visible effect looks
    exactly like a passive shift, and separating them needs a third reference.
  - **The owner's decision (2026-12-02):** accept. 0.6.1 stays open (not reached), and the work goes on to 0.6.2.
- **Fourth attempt (G61d, 2026-12-18; `asm_alpha8/STAGE6_STRATEGY_SELECTION_0_6_1_D.md`): 22 of 22. 0.6.1 is reached,
  with external replication on covid1 (bnRep).**
  - The third reference (the owner's choice): a small batch of fresh passive records (`asm/strategy.py` `fresh_test`,
    opt-in). If they match the earlier passive records, the passive data are trusted and a push is only a push.
  - All arms see the same passive data. covid1 replaced mildew, which cannot host the battery at 6 states.
  - Off-target tools (G61c's miss): +.045 [.037] on covid1 and +.090 on lab. ASM's choice beats every fixed strategy
    (covid1 .046 against .073).

**0.6.2 Adaptive Priorities (2026-12-02; `asm_alpha8/STAGE6_ADAPTIVE_PRIORITIES_0_6_2.md`): gate G62 not passed (19 of
22), so 0.6.2 is not reached.**
- **Second attempt (2026-12-18, development only; `results/priorities/development_v2/`): not reached, no gate run.**
  - The method: experiment value weighted by evidence quality (`design_priority='quality'`, opt-in).
  - At 100 experiment records no rule passes G62's criteria on used networks: at 5 rounds no rule can act; at 10x10
    and 20x5 the best reaches 8 of 11.
  - The owner's decision (2026-12-19): "1", accept as not reached. earthquake (bnRep) stays fresh.
- **The method:** ASM chooses its next experiments by their value (`design_priority='value'`, opt-in).
- **Lab:** it lowers error and regret, in every condition.
- **andes (external):** never worse, but no gain. Its worlds leave little to learn.
- **The owner's decision (2026-12-02):** accept. 0.6.2 stays open (not reached), and the work goes on to 0.6.3.

**0.6.3 Learning From Few Examples reached (2026-12-02; `asm_alpha8/STAGE6_FEW_EXAMPLES_0_6_3.md`): gate G63 passed (28
of 28) on win95pts (external) and fresh lab worlds.**
- **The method:** with only 40-80 experiments, a new system borrows a prior learned from earlier related systems
  (`MultiPopulationPrior`, any number of values).
- **Related and changed systems:** error and regret fall in every condition.
- **Foreign systems:** the guards hold the cost to ≤ .006.
- **Next:** 0.6.4 Transfer Learning.

**0.6.4 Analogical Transfer (2026-12-05; `asm_alpha8/STAGE6_ANALOGICAL_TRANSFER_0_6_4.md`): gate G64 not passed (27 of
28), so 0.6.4 is not reached.**
- **The method:** ASM maps a renamed, reordered system's variables onto known ones by behaviour, refuses mappings
  costlier than correct ones are, and transfers through the mapping (`asm/analogy.py`).
- **link (external):** all 14 criteria pass.
- **Lab:** the related-system error gain at the loose spread just reaches 0, the risk named in advance.
- **A second attempt** (ranked mappings) did not fix it in development. The owner's decision (2026-12-07): accept;
  0.6.4 stays open, and the work goes on to 0.6.5.

**0.6.5 reached (2026-12-07; gate G65 passed, 28 of 28, with sachs external;
`asm_alpha8/STAGE6_INTEGRATED_LEARNER_0_6_5.md`):**
- **The method:** ASM's engine runs the Stage 6 abilities together (the owner's "Integrated stack"). It has the prior
  from past systems (`causal_multi_prior`), kept in memory across restarts, plus safe passive data and the value
  priority.
- **Related and changed systems:** error and regret fall in every condition on sachs and fresh lab worlds.
- **Foreign systems:** they cost .002, inside the .02 margin.
- **What carries the gain:** the prior surviving restarts. The value priority never acted at these budgets.
- **Next:** 0.6.6 (the owner's call).

**0.6.6 Knowledge Consolidation reached (2026-12-09; gate G66 passed, 71 of 71, with survey and asia external;
`asm_alpha8/STAGE6_KNOWLEDGE_CONSOLIDATION_0_6_6.md`):**
- **Within a system:** older records become lossless epochs that serve only while they agree with recent records.
  - Stable memory loses nothing at a third of the storage.
  - After a change, stale epochs are set aside but kept. Query error is .020-.033 lower than with unbounded memory.
- **Across systems:** earlier systems are grouped, so contradicting families are never pooled and a corrupted system
  is isolated. A predictive guard decides whether to borrow. Related error falls .013-.024; foreign systems cost
  ≤ .013, inside the margin.
- **Not gated, unfavourable:** after a change, planning regret is worse than with unbounded memory on asia (−.031).
- **Opt-in; next:** 0.6.7 (the owner's call).

**0.6.7 Planning Reliability & Generalization, not reached (2026-12-10; gate G67, 28 of 32, with bankruptcy and
onlinerisk from bnRep external; `asm_alpha8/STAGE6_PLANNING_RELIABILITY_0_6_7.md`):**
- **What works:**
  - goal-directed experiments cut planning regret, on lab (−.075) and onlinerisk (−.016), for single and joint plans;
  - when the goal comes late, one round of goal-directed data after an unidentified plan still helps (lab −.017);
  - "identified" plans are the best action .71 of the time, against .43 for unidentified ones.
- **What fails:** in changed worlds, goal-directed designs on consolidated memory remove most of the 0.6.6 loss but
  only come level with unbounded memory. On onlinerisk the lower bound passes the margin (C4, C5).
- **bankruptcy has no headroom** (all deltas 0).
- **Opt-in; stopped for the owner.**
- **G67b (the owner's "b") and G67c (the owner's "Adaptive Memory Preservation"), development only:** neither split
  memory nor an adaptive archive (epochs active while they help predict recent records, recoverable later) beats
  unbounded memory reliably in changed or reverted worlds (`results/planning_reliability/development_b/`,
  `development_c/`). No held-out run; lithium and lab 15200+ stay fresh.
- **G67d (the owner's "A", 2026-12-14): not passed, 11 of 12** (`asm_alpha8/STAGE6_PLANNING_RELIABILITY_0_6_7_D.md`).
  Split memory plus direct plan evaluation for unidentified plans (opt-in) is never worse than unbounded memory beyond
  the margin, but its changed-world gain (+.005 pooled, +.007 lab) does not clear 0 on lab 15200+ and lithium. A
  battery pairing defect was found and fixed; G67's verdict is unchanged after re-scoring.
- **The owner's decision (2026-12-17): "a".** 0.6.7 is recorded as not reached in changed worlds and left open;
  every method stays opt-in.
- **GT1b passed (13 of 13; `asm_alpha8/TRANSITION_HYBRID_GT1B.md`):** the hybrid transition guess (opt-in).
Learn how to learn more effectively.

**0.6.0 reached (2026-11-30; second attempt, gate G60b passed on 600 fresh populations, 51 of 51;
`asm_alpha8/STAGE6_META_LEARNING_0_6_0_B.md`):**
- **What ASM learns:** from earlier related systems, the shared causes, the typical mechanisms, how much systems differ,
  and how far each variable's passive data can be trusted.
- **The gain:** a new system's intervention-query error is a quarter to a third lower at small budgets in both tight
  and loose populations. It beats 0.5.6's single-source transfer and complete pooling.
- **Protection:** a foreign system costs at most .002, and a changed one nothing.
- Next: 0.6.1 Learning Strategy Selection (the owner's call).

**0.6.0, first attempt (2026-11-30; `asm_alpha8/STAGE6_META_LEARNING_0_6_0.md`): gate G60 not passed (47 of 49), so
0.6.0 is not reached; the run stopped for the owner.**
- **The method:** ASM learns a population prior from earlier related systems: a consensus graph and random-effects
  mechanisms, with guards for foreign and changed systems (`asm/meta_learning.py`, opt-in `causal_meta_learning`).
- **What works:** a new system learns faster in tight populations (30-35% lower query error at small budgets) and in
  loose ones from 80 design records. Foreign and changed systems are protected.
- **What fails:** loose populations at the smallest budget (40 records), where meta is level with learning alone and
  with single transfer.
- Two earlier designs (a mechanism-cell prior and an effect-size prior) were rejected in development.
**0.6.8 Learned Strategy Choice Across the Stage 6 Toolkit (2026-12-18; the owner's scope "A"): stopped in development,
no gate run** (`asm_alpha8/benchmarks/results/strategy_choice/development/README.md`). Choosing among 12 plan-time
strategies per goal does not beat the best single strategy (even with true-regret labels); a fixed choice learned from
practice (split memory, no passive data, direct fallback) is better than the default by .002.
The owner's decision (2026-12-18): "a", 0.6.8 is recorded as not reached and left open.

0.6.0 Meta-Learning Foundation · 0.6.1 Learning Strategy Selection · 0.6.2 Adaptive Learning Rates and Priorities ·
0.6.3 Learning From Few Examples · 0.6.4 Transfer Learning · 0.6.5 Skill Acquisition · 0.6.6 Knowledge Consolidation ·
0.6.7 Learning Efficiency Optimization · 0.6.8 Adaptive Cognitive Strategies · 0.6.9 Meta-Learning Stage Closure

## Stage 7 — Self-model and bounded self-improvement — 0.7.x
ASM develops an explicit model of its own capabilities and limitations.
0.7.0 Self-Model Foundation · 0.7.1 Capability Awareness · 0.7.2 Limitation Detection · 0.7.3 Internal Performance
Diagnosis · 0.7.4 Improvement Hypothesis Generation · 0.7.5 Bounded Self-Modification · 0.7.6 Autonomous Experimentation
· 0.7.7 Self-Improvement Validation · 0.7.8 Safe Version Evolution · 0.7.9 Self-Improvement Stage Closure

Self-modification must use isolated experiments, independent validation, rollback, and immutable release checkpoints.
ASM must not be allowed to silently rewrite its own evaluation standards.

## Stage 8 — Native communication — 0.8.x
Give ASM its own flexible communication and language capabilities.
0.8.0 Native Language Interface · 0.8.1 Language Understanding · 0.8.2 Semantic Representation · 0.8.3 Language
Generation · 0.8.4 Contextual Communication · 0.8.5 Internal Knowledge-to-Language Translation · 0.8.6 Multilingual
Capabilities · 0.8.7 Language-Grounded Reasoning · 0.8.8 Language Independence Testing · 0.8.9 Communication Stage Closure

Language remains an interface, not the cognitive authority. ASM must still think and reason without depending on an LLM.

## Stage 9 — Multimodal intelligence — 0.9.x
Expand ASM's ability to perceive and understand different forms of information.
0.9.0 Multimodal Architecture · 0.9.1 Visual Perception · 0.9.2 Spatial Understanding · 0.9.3 Audio Perception · 0.9.4
Temporal Event Understanding · 0.9.5 Cross-Modal Associations · 0.9.6 Multimodal Memory · 0.9.7 Multimodal Prediction ·
0.9.8 Integrated Perception and Reasoning · 0.9.9 Multimodal Stage Closure

## Stage 10 — Complete architecture — 1.0.0
**v1.0.0 — Artificial Seismic Machine**: the first complete, validated ASM architecture.
- Integrate all validated cognitive systems.
- Unified memory and knowledge management.
- Continual learning and adaptation.
- Internal world modeling.
- Causal reasoning and experimentation.
- Autonomous goal management.
- Multi-step planning.
- Meta-learning.
- Bounded self-improvement.
- Native language and multimodal interfaces.
- Reliable long-term operation.
- Comprehensive safety and integrity controls.
- Independent capability evaluation.

v1.0.0 is a long-term direction, not a scheduled date: several of its stages (causal world models, native language,
perception) are open research problems.

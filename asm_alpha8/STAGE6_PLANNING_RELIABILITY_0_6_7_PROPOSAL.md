# 0.6.7 Planning Reliability & Generalization: scope proposal (2026-12-10; for the owner, before any code)

**The owner's decisions (2026-12-10):**
- 0.6.7 is Planning Reliability & Generalization.
- The 0.6.6 planning loss is folded into it as its first target (owner: "Fold into 0.6.7").
- Nothing of 0.6.6 becomes a default.

## The problem (evidence)
- **0.6.6:** in changed worlds, plans are worse than with unbounded memory (asia −.031 [−.063, −.004]).
  - The development diagnosis (`benchmarks/results/consolidation/development_planning/README.md`): the goal's causes
    are often *untested*, with too few design records per level. When no cause of the goal is established, every
    action predicts the same and the choice is arbitrary.
  - Re-learning a change takes experiments from the others.
- **Planning across Stage 5 and 6** has been gated mostly as a by-product, through regret at fixed budgets:
  - 0.5.7 needed a second attempt;
  - 0.6.2 gave no gain on andes;
  - EXT1: PC beats the world model's planning on real networks.
- **Today the planner cannot say "I don't know".** `plan_dist` returns an action even when no cause is established.

## The proposed capability
ASM plans reliably. It knows when a plan rests on untested causes. It spends experiments where they could change the
best action, and declines or asks for more data when the best action is not identifiable.

## Candidate mechanisms (development will choose; each opt-in)
1. **Decision-aware experiments:** for a known goal, choose the next design by its value for the plan (expected
   regret reduction), not by coverage. Untested or undetermined causes of the goal come first.
2. **Planning that knows what it doesn't know:**
   - the plan carries the probability that its action is the best, from the uncertainty of the mechanisms it uses;
   - with no established cause, the plan says so (abstain, or request experiments).
3. **Budget sharing after a change (from 0.6.6):** re-learning a stale variable competes with goal-relevant tests by
   the same value measure.

## Gate G67 (to be pre-registered before any held-out world exists)
- **Measures:**
  - regret;
  - best-action rate;
  - calibration of "this is the best action" (Brier score);
  - abstention: when ASM declines, the true best action really was not identifiable, and declines are rare when it was.
- **Conditions:**
  - stable;
  - changed, with 0.6.6 consolidation: a mandatory condition, to beat unbounded memory on regret;
  - shifted passive data;
  - off-target tools;
  - joint (two-variable) plans.
- **Controls:**
  - today's planner;
  - coverage allocation;
  - unbounded memory;
  - random experiments;
  - an oracle that knows the graph.
- **The six axes:**
  - structural: lab, plus external networks;
  - environmental: shifted passive data;
  - intervention: off-target tools;
  - compositional: joint plans and changed worlds;
  - negative transfer: no loss where the old planner was already good;
  - external replication.

## Open questions for the owner
1. **External data.** Every bnlearn discrete network that yields worlds for these batteries has been used:
   - cancer and earthquake are too small (3 non-root variables);
   - pathfinder, barley, mildew and diabetes yield no world, even with up to 8 states.

   The options:
   - (a) a new public source of expert networks, for example bnRep (a curated collection of published discrete networks, about 200 by
     its authors' account; not yet checked here; a download, treated as untrusted data);
   - (b) fresh bases of networks used before, which would no longer be "never used";
   - (c) real interventional data beyond Sachs, if a source is found.
2. **When the goal is known.** Mechanism 1 needs the goal before the experiments are spent. The options:
   - gate both settings, goal known in advance and goal revealed at the end;
   - gate only the goal-known setting.

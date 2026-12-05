# 0.6.4 pre-registration: Analogical Transfer (knowledge to a system whose variables have other names)

Written and committed to git before any multi-level world of link or any lab base 8000-8039 was cut or run.
- **The owner (2026-12-02 / 12-05):** "continue" to 0.6.4 Transfer Learning; for its scope, "Analogical transfer".
- **The six mandatory generalization gates** apply.

## The capability (`asm/analogy.py`)
- **`profile`:** each variable's value distribution (from its design records as a target when present, which no
  passive shift reaches; else passive), and each pair's passive mutual information.
- **`map_variables`:** an exhaustive search over one-to-one mappings between the target's and the source's variables
  (a target variable may not have more values than its match). The cost is distribution distance plus
  mutual-information mismatch.
- **`transfer_mapping`:** the cheapest mapping is used only if its cost is within what a correct mapping costs in this
  population at the target's budget.
  - The reference: each earlier system is cut to the target's record counts and mapped against the others by the same
    search, so the search's own selection is in the reference too.
  - Otherwise nothing is transferred.
- **`renamed_layer`:** the population, renamed through the mapping, is lent by 0.6.3's guarded MultiPopulationPrior
  (record-level and passive guards).
- **Test:** `test_analogy_maps_renamed_variables_and_refuses_an_unrelated_system`.

## The battery (`benchmarks/analogy_battery.py`; PYTHONHASHSEED=0)
- **Populations:** 0.6.3's, with 10 earlier systems under their own names.
- **The new system:** variables renamed (Q0, ...) in a random order, with 100 passive and 40 or 80 design records,
  under 0.6.1's four conditions.
- **Kinds:** related, changed, foreign.
- **Arms:**
  - own;
  - analogy;
  - true_map (a reference);
  - random_map (the guards must refuse).
- **Scores:** tv and regret; transfer rate; mapping correctness.
- **Analysis:** `benchmarks/analogy_analyze.py`.

## Development (`results/analogy/development/`; lab and 9 seen networks, 20 bases per spread)
- **Without the calibrated refusal,** the search chose for a foreign system the mapping under which it fitted best,
  and the guards let it borrow (lab: .071 → .093-.115). The refusal was added for this
  (`benchmarks/analogy_costs_check.py`: costs overlap between related and foreign, and their scale differs by network).
- **Related systems:**
  - tv gains up to .029, with regret gains everywhere;
  - about half of the true-mapping gain;
  - mapping correctness .31-.94, lower in loose populations.
- **Foreign systems:** cost ≤ .010. **A random mapping:** costs ≤ .007. **Changed systems:** −.004 to +.013.
- **Gate dry runs** (alarm, munin, win95pts or water as "external", plus lab): 26-27 of 28.
  - The only failures are A1 at the loose spread: lab +.0039 [−.0007, .0088]; water and win95pts similar.
  - **This is the known risk.**

## Held-out (generated only after this commit)
- **External: link** (bnlearn; `--max-states=6`), bases 0-39 per spread. link's binary part was used by EXT2; no
  multi-level, meta-learning or transfer work has used it. Its effects are rare, so headroom may be small.
- **Lab family:** bases 8000-8039 per spread.

## Gate G64 (all 28; for link and for lab)
Differences are own − arm, paired over populations, with 95% bootstrap intervals (10,000 resamples, seed 0).
- **Per spread (tight, loose):**
  - A1: related tv, above 0;
  - A2: related regret, above 0;
  - A3: foreign tv, above −.02 (negative transfer);
  - A4: random mapping, above −.02 (the guards protect);
  - A5: changed tv, above −.01.
- **A6 (4 conditions, both spreads together):** related tv per condition, above −.005.
- **The six axes:**
  - structural: renamed and reordered variables, lab and expert graphs;
  - environmental: shifted passive data and two spreads;
  - intervention: off-target tools;
  - compositional: both together;
  - negative transfer: changed, foreign and wrongly mapped systems;
  - external replication: link.
- **What a pass means:** 0.6.4 is reached.

# 0.6.4 Analogical Transfer: knowledge to a system whose variables have other names (2026-12-05)

**Gate G64 not passed (27 of 28), so 0.6.4 is not reached; stopped for the owner's decision.**
- **On link (the external network), all 14 criteria pass.** ASM recognizes a renamed, reordered system by how its
  variables behave, and borrows what earlier systems taught.
  - Related systems: error falls by .003-.004 and regret by .017.
  - Changed systems gain slightly.
  - Foreign systems and wrong mappings cost nothing measurable.
  - Every condition passes.
- **On fresh lab worlds, 13 of 14 pass.** The one miss was named as the known risk before the run: at the loose
  spread the related-system error gain is +.0035 [−.0003, .0075]. Its regret gain is clear (+.038).
- **Why (exploratory):** in loose populations systems differ more. The mapping is right less often (lab loose .64 of
  variables against .83 tight), so the gain is about a quarter of what the true mapping gives (.0035 against .014).

## Objective
- **The owner:** "continue" to 0.6.4, then "Analogical transfer". This is 0.5.6's untested case: renamed or
  restructured targets.
- **The six mandatory generalization gates** apply.

## Implementation (pre-registration `benchmarks/preregistration/analogy_study.md`, commit ccb9519)
- **`asm/analogy.py`:**
  - `profile`: value distributions, from design records where present, and passive mutual information;
  - `map_variables`: an exhaustive mapping search;
  - `transfer_mapping`: refuses a mapping that costs more than correct mappings do in this population at this budget.
    The reference uses the same search on earlier systems cut to the target's budget, so the search's own selection
    is in the reference;
  - `renamed_layer`: lets 0.6.3's guarded MultiPopulationPrior lend the renamed population.
- **Found in development:** without the calibrated refusal, the search picked for a foreign system its best-fitting
  mapping, and the guards let it borrow (lab .071 → .093-.115).
- **Battery:** `benchmarks/analogy_battery.py`. Analysis: `analogy_analyze.py`. Development cost check:
  `analogy_costs_check.py`. Test in `tests/test_alpha8_meta_learning.py`.

## Results (`benchmarks/results/analogy/heldout_*`, `heldout_link/gate.json`; 40 populations per spread per set)
| set, spread | related: own / analogy / true mapping | changed: own / analogy | foreign: own / analogy | random mapping |
|---|---|---|---|---|
| link tight | .110 / **.105** / .103 | .108 / .107 | .115 / .115 | .108 |
| link loose | .102 / **.099** / .098 | .103 / .102 | .115 / .116 | .102 |
| lab tight | .145 / **.128** / .121 | .136 / .132 | .128 / .130 | .147 |
| lab loose | .121 / .117 / .106 | .117 / .119 | .128 / .132 | .126 |

| criterion (own − arm) | link tight / loose | lab tight / loose |
|---|---|---|
| A1 related tv > 0 | +.004 / +.003 | +.016 / **+.0035 [−.0003, .0075] fail** |
| A2 related regret > 0 | +.017 / +.017 | +.059 / +.038 |
| A3 foreign tv > −.02 | .000 / −.001 | −.003 / −.005 |
| A4 random mapping > −.02 | +.001 / .000 | −.002 / −.006 |
| A5 changed tv > −.01 | +.002 / +.002 | +.004 / −.001 |
| A6 related tv per condition > −.005 (4) | 4 of 4 | 4 of 4 |

- **Transfer rate:**
  - related systems .78-.93;
  - foreign .20-.65, where the guards keep the cost ≤ .005.
- **Variables mapped correctly when transferring:**
  - related .56 (link), .64-.83 (lab);
  - foreign .37-.44.

## The six generalization axes
| axis | result |
|---|---|
| structural | renamed, reordered variables, on lab and link graphs: gains, except lab loose (tv) |
| environmental | shifted passive data, two spreads: per-condition criteria pass |
| intervention | off-target tools: passes |
| compositional | shifted + off-target: passes |
| negative transfer | foreign systems, wrong mappings and changed systems: protected (≤ .006) |
| external replication | link: 14 of 14 |

## Regressions
- **New module and opt-in use only.**
- **Full suites after the run:** alpha-8 684 passed, 3 skipped; historical 470 passed, 1 skipped.

## Limitations
- **Gains are about half to a quarter of what the true mapping gives.** The behaviour-based mapping is often partly
  wrong, especially with few records and loose populations.
- **link's effects are rare,** so its gains are small in absolute terms.
- **Mapping is exhaustive over a handful of variables;** larger systems need a smarter search.

## Next step (the owner's call)
- **(a) Accept 0.6.4 as not reached** (27/28, the miss pre-named) and go to 0.6.5.
- **(b) A second attempt** with a better mapping for loose populations. For example, rank the few best mappings by
  how well the system fits the renamed population (likelihood), not by profile distance alone. Then a fresh run.

## The second attempt and the owner's decision (2026-12-07)
- **The owner chose "B" (a second attempt):** rank the 5 cheapest mappings by how well the new system fits the
  population (`transfer_mapping(prior=...)`, arm `analogy_b`; development only,
  `benchmarks/results/analogy/development_b/`).
  - **By the guard's p-value:** worse. Mappings were right less often.
  - **By total surprise:** better on 6 of 8 seen sets. But the criterion G64 missed (lab loose) was unchanged
    (+.0028, lower bound −.0007), and the foreign cost on alarm loose went beyond the −.02 margin.
- **No held-out data was used.** The owner's decision: "Accept, go to 0.6.5".
- **0.6.4 stays open and not reached.** The limit is a weak mapping signal when systems differ a lot and many
  variables look alike (four 3-value variables in lab worlds).

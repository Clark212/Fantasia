# 0.5.0 Causal Reasoning Foundation pre-registration: does ASM tell seeing from doing? (gate G50)

Written and committed to git before any held-out world below was generated or run. Stage 5, by the project owner's
decision (2026-11-29): "Let's move, let's fix the other issues after we're at 0.5". 0.4.9 stays open and unpromoted.
The design chosen: "Do vs see". If G50 passes, roadmap milestone 0.5.0 is marked reached
(`progress.json` `promoted_in_progress`, since 0.4.9 is open). `asm.__version__` stays 0.4.0-alpha.7.9, as for 0.4.9.
Anything not listed here is exploratory.

## Question
Can ASM keep association and causation apart?
- It learns P(Y | X = x) from passive records, and P(Y | do(X = x)) from its own interventions.
- It calls a link causal only with intervention evidence.
- It predicts intervention outcomes better than correlation does, and better than assuming nothing.
- It does this in fresh worlds where hidden common causes make correlation mislead.

## The mechanism (`asm/causal_layer.py`, `CausalLayer`; engine methods)
- **Engine methods:** `observe_variables`, `observe_intervention`, `predict_intervention`, `causal_effect`,
  `next_causal_experiment`.
- **Settings:** `ASMConfig.causal_*`.
- **Two separate count tables:** passive (seeing) and interventional (doing).
- **Calling a link causal:** X → Y is `causal` when interventions on X shift Y's distribution beyond an Agresti-Caffo
  interval. Family-wise α = 0.05, Bonferroni over the pairs tested; at least 20 records per value.
- **Calling no effect:** `no_effect` when the interval lies below 0.1.
- **Passive data only:** `associated_untested` or `not_associated`. Passive data never yield a causal claim.
- **Predicting P(Y | do(X = x)):** for an established effect, the interventions' frequencies shrunk toward P(Y) (20
  pseudo-observations). Otherwise the no-effect default P(Y), never the association.
- **Choosing experiments:** `next_experiment` picks the variable with the most unresolved associations, at its
  least-tested value.
- **Tests:** `tests/test_alpha8_causal_layer.py` (5).

## The battery (`benchmarks/causal_foundation.py`; analysis `benchmarks/causal_foundation_analyze.py`)
- **A world:**
  - a random causal network of 5-7 observed binary variables and 1-2 hidden common causes;
  - each variable is a logistic function of its parents, with weights ±U(1, 2.5) and bias U(−0.5, 0.5);
  - each observed variable has each earlier observed variable as a parent with probability 0.3, and each hidden cause
    with probability 0.5.
- **Per world:**
  - 1000 passive records;
  - then 400 interventions, in rounds of 20 samples of do(X = x);
  - then predictions of P(Y = 1 | do(X = x)) for every ordered pair and both values of x.
- **The truth:** exact, by enumeration with X's mechanism replaced.
  - A true effect: |P(y | do 1) − P(y | do 0)| ≥ 0.1.
  - A false causal claim: a claim where the true effect is below 0.05.
- **Arms:**
  - `asm`: ASM's layer, choosing its own experiments;
  - `random_experiments`: the same layer with random experiments;
  - `passive_only`: no interventions;
  - `see`: the correlation baseline, which predicts P(Y | X = x) and calls every association causal.
- **Measures:** prediction error (mean absolute, over all pairs; also over true-effect pairs); claims, false-claim rate
  and recall, pooled. Paired error differences per world, with a 95% bootstrap interval (10,000 resamples, seed 0).

## Development (seen; `benchmarks/results/causal_foundation/development*/`, worlds 0-99)
- **First version** (`development/`):
  - 16.5% false claims: all at true-zero effects, mostly at 20 samples per arm. The normal interval collapses at 0/20
    and 20/20, and the ~30 pairs per world were tested after every round with no correction.
  - Its predictions used raw intervention frequencies, and their error (.059) was worse than passive-only (.048).
- **Second version** (`development2/`), with the Agresti-Caffo interval, Bonferroni and shrinkage:
  - 2.3% false claims;
  - error .052, still above passive-only's .048, because the null pairs, about 80%, got noisy estimates.
- **Third version** (`development3/`, as pre-registered): predict an effect only where one is established.

| arm | error, all pairs | error, true-effect pairs | claims | false-claim rate | recall |
|---|---|---|---|---|---|
| asm | .0333 | .130 | 307 | .023 | .545 |
| random_experiments | .0346 | .139 | 237 | .038 | .415 |
| passive_only | .0478 | .212 | 0 | — | 0 |
| see | .1103 | .067 | 2018 | .744 | .914 |

- Error − asm: see +.077 [.069, .086], better in 100 of 100 worlds; passive_only +.014 [.013, .016], 96 of 100;
  random_experiments +.001 [−.000, .003].
- **On true-effect pairs, correlation predicts better** (.067 vs .130). Many effects are not confounded, and the budget
  tests only about half of the variables. Correlation pays for this with 1502 false claims.

## Held-out worlds
- Seeds 10000-10199 (200 worlds), generated only after this commit by the unchanged generator, in shards.
- Analysed with `causal_foundation_analyze.py --gate` (`gate_g50`, committed with this file).
- Nothing is dropped or re-run with other settings.

## Gate G50 (all must hold, over the 200 held-out worlds)
- **A1, doing beats seeing:** the 95% interval of (see's error − asm's error), all pairs, lies above 0.
- **A2, interventions help:** the 95% interval of (passive_only's error − asm's error) lies above 0.
- **B1, no causal claim from passive data:** the passive_only arm makes 0 causal claims.
- **B2, reliable claims:** asm's pooled false-claim rate ≤ 0.05.
- **C, effects are found:** asm's recall of true effects ≥ 0.40.

## Reported whatever the outcome, not gated
- Experiment choice against random experiments: error and recall.
- The error on true-effect pairs, where correlation is better.
- Every arm's numbers.

## Limitations, stated in advance
- **A foundation step in lab worlds:**
  - binary variables, a known variable set, and a stationary world;
  - interventions are clean and ASM may perform them;
  - the effects are total effects, not graph structure (0.5.1).
- **No adjustment from passive data:** ASM does not yet use backdoor adjustment. Untested pairs fall back to "no
  effect".
- **The thresholds come from development.** The world generator was written with the mechanism.

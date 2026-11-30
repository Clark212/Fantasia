# 0.6.0 development, second design (rejected): a learned prior over effects for direct-cause decisions

Code: commit with this directory (`asm/meta_learning.py` EffectPrior; `CausalLayer(effect_prior=...)`, a local false
discovery rate of .05 instead of the Bonferroni test, used while the task's contrasts favour the learned prior;
`benchmarks/meta_learning.py`). Seen tasks 0-19 per family; past tasks 50000-50019 (mismatch prior 60000-60019).
- `min_support_20/`: the battery as committed. At 40-80 design records no target reaches 20 records per arm, so nothing
  is tested in any arm. At 160-400 records the learned rule is slightly stricter than Bonferroni (F1 −.02 to −.06).
- `min_support_5/` (`battery_min_support_variant.py`, prior arms test from 5 records per arm): recall rises in
  sharp worlds (F1 .237 → .563 at 160 records; queries .062 → .051), but the learned, the wrong family's and the
  true prior give nearly the same result, so the gain is the smaller support, not learning across tasks. Precision
  falls (rare .83-.88; sharp .79 at 40 records).
Rejected: the cross-task prior does not carry the gain. 0.6.0 moved to populations of related systems.

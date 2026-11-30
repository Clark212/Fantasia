# 0.6.0 development, first design (rejected): a learned prior over mechanism cell probabilities

Code: commit with this directory (`asm/meta_learning.py` MechanismPrior, `CausalLayer(meta_prior=...)`,
`benchmarks/meta_learning.py`). Seen tasks 0-19 per family, past tasks 50000-50019 (mismatch prior: 60000-60019).
Command: `python3 benchmarks/meta_learning.py <f>.jsonl --tasks=0:20 --family=<f> --past=50000:50020 --budgets="100,40;200,80;400,160;1000,400"`.

Why rejected (`summary.txt`, differences to `flat`):
- The lever is small: even the true prior (oracle_prior) lowers mechanism error by at most .008, and intervention
  queries do not move at small budgets (the learned graph is nearly empty, so mechanisms are hardly used).
- The learned prior gains up to .005 and loses up to .010 (soft, 400/160).
- The guard fails at small budgets: a wrong family's prior gets weight .8-.9 and costs up to +.04.
The bottleneck at small budgets is finding edges, so 0.6.0 moved to a learned prior over effects.

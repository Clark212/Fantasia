# EXT2 development (exploratory; seen worlds: andes 0-199, win95pts 0-99, lab 0-199)
- `stopping_probe.py` → `stop_*.txt`: 0.5.0's false claims and recall with the current experiment allocation (A) and
  with the precision allocation (B).
- `passive_edges_probe.py` → `probe_*.txt` (passive dependence given known causes) and `probe2_*.txt` (a later variant:
  PC adjacency plus design direction): how many true and false edges a passive-support rule would add. Rejected: it
  cuts precision in lab worlds with hidden confounders (probe2_lab: 61 true vs 156 false added).
The `*_probe.py` scripts were run from the scratchpad with `ASM_EXPERT_NETWORK` set to the network, or unset for lab worlds.

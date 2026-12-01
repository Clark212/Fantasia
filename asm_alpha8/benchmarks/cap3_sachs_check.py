"""CAP3, seen check on Sachs et al.'s data (used by EXT4): ASM's claims, and those also associated in the observational
cells at 5% unadjusted (the corroboration rule). Usage: python -I benchmarks/cap3_sachs_check.py <data.txt> <sachs.bif> <asm_alpha8 dir>"""
import sys
sys.path.insert(0, sys.argv[3]); sys.path.insert(0, sys.argv[3] + "/benchmarks")
from sachs_external import load, claims_asm, COLUMNS, score
from expert_worlds import parse_bif, ancestors
from asm.causal_layer import CausalLayer
data = load(sys.argv[1]); _, parents, _ = parse_bif(sys.argv[2])
targets = sorted({t for t, _ in data if t}); truth = {(x, y) for y in COLUMNS for x in ancestors(parents, y)}
cand = {(x, y) for x in targets for y in COLUMNS if y != x}
lay = CausalLayer()
for t, r in data:
    if t is None: lay.observe(r)
asm = claims_asm(data)
corr = {(x, y) for x, y in asm if (c := lay._contrast(lay.see, y, x, z=1.96)) is not None and c[0] - c[1] > 0}
print("asm", score(asm, truth, cand)); print("asm corroborated", score(corr, truth, cand))

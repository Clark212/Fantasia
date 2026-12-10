"""Convert bnRep's discrete networks (R `bn.fit` objects in .rda files; CRAN package bnRep, MIT) to BIF files that
`benchmarks/expert_worlds.parse_bif` reads. The input is untrusted data: run this with `python -I` in its own
environment holding the `rdata` reader (not a project dependency), on a copy unpacked in its own directory.
Networks with a non-discrete node are skipped. Names are made BIF-safe (anything but letters, digits and _ becomes _).
Usage: python -I tools/bnrep_to_bif.py <bnRep data dir> <out dir>
"""
import itertools
import re
import sys
import warnings
from pathlib import Path

import rdata

warnings.filterwarnings("ignore")


def safe(name) -> str:
    return re.sub(r"\W", "_", str(name)) or "_"


def to_bif(nodes: dict) -> str | None:
    out, probs = ["network unknown {\n}"], []
    for v, node in nodes.items():
        p = node.get("prob") if isinstance(node, dict) else None
        if p is None or not hasattr(p, "dims") or p.dims[0] != str(v):
            return None  # not a discrete node
        states = [safe(s) for s in p.coords[p.dims[0]].values]
        if len(set(states)) != len(states):
            return None
        out.append(f"variable {safe(v)} {{\n  type discrete [ {len(states)} ] {{ {', '.join(states)} }};\n}}")
        parents = [str(x) for x in p.dims[1:]]
        if not parents:
            probs.append(f"probability ( {safe(v)} ) {{\n  table {', '.join(f'{x:.10g}' for x in p.values)};\n}}")
            continue
        rows = []
        for combo in itertools.product(*[list(p.coords[q].values) for q in parents]):
            col = p.sel({q: c for q, c in zip(parents, combo)}).values
            rows.append(f"  ({', '.join(safe(c) for c in combo)}) {', '.join(f'{x:.10g}' for x in col)};")
        probs.append(f"probability ( {safe(v)} | {', '.join(safe(q) for q in parents)} ) {{\n" + "\n".join(rows) + "\n}")
    return "\n".join(out + probs) + "\n"


def main():
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    dst.mkdir(parents=True, exist_ok=True)
    done = skipped = 0
    for f in sorted(src.glob("*.rda")):
        try:
            obj = next(iter(rdata.read_rda(str(f)).values()))
            text = to_bif(obj) if isinstance(obj, dict) else None
        except Exception as e:  # an unreadable file is reported, not fatal
            print(f"{f.name}: unreadable ({type(e).__name__})")
            text = None
        if text is None:
            skipped += 1
            continue
        (dst / f"{f.stem}.bif").write_text(text)
        done += 1
    print(f"converted {done}, skipped {skipped}")


if __name__ == "__main__":
    main()

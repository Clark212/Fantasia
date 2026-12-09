import json, random, sys
rows = [json.loads(l) for f in sys.argv[1:] for l in open(f) if l.strip()]
def ci(d):
    r = random.Random(0); m = len(d); bs = sorted(sum(r.choice(d) for _ in d) / m for _ in range(2000))
    return f"{sum(d)/m:+.4f} [{bs[50]:+.4f},{bs[1949]:+.4f}]"
lab = lambda r: sorted("".join(sorted({x[0] for x in g})) for g in r["groups"])
import collections; print("groups:", collections.Counter("/".join(lab(r)) for r in rows))
for kind in rows[0]["kinds"]:
    for score in ("tv", "regret"):
        line = []
        for arm in ("single", "consolidated", "family"):
            d = [c["own"][score] - c[arm][score] for r in rows for c in r["kinds"][kind].values()]
            line.append(f"{arm} {ci(d)}")
        print(f"{kind:9s} {score:6s} gain vs own:", " | ".join(line))
    d = [c["single"]["tv"] - c["consolidated"]["tv"] for r in rows for c in r["kinds"][kind].values()]
    print(f"{kind:9s} consolidated better than single (tv): {ci(d)}")

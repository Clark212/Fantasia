import json,sys,glob
M=("f1","precision","recall","false_claims","mech_error","mae_single")
for f in sorted(glob.glob(sys.argv[1]+"/*.jsonl")):
    recs=[json.loads(l) for l in open(f)]
    print(f.split("/")[-1], len(recs))
    for b in recs[0]["budgets"]:
        arms=list(recs[0]["budgets"][b])
        def mean(a,m):
            xs=[r["budgets"][b][a][m] for r in recs if r["budgets"][b][a][m] is not None]; return sum(xs)/len(xs) if xs else float('nan')
        print(" ",b,"used:",{a:sum(r["budgets"][b][a]["used_prior"] for r in recs) for a in ("meta","mismatch")})
        for a in arms: print("    %-19s"%a," ".join(f"{m} {mean(a,m):.3f}" for m in M))

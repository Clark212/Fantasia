import json,sys,glob
for f in sorted(glob.glob(sys.argv[1]+"/*.jsonl")):
    recs=[json.loads(l) for l in open(f)]
    print(f.split("/")[-1], len(recs))
    for b in recs[0]["budgets"]:
        arms=recs[0]["budgets"][b]
        line=[]
        for m in ("mech_error","mae_single"):
            fl=sum(r["budgets"][b]["flat"][m] for r in recs)/len(recs)
            line.append(f"{m} flat {fl:.4f} "+" ".join(f"{a}:{sum(r['budgets'][b][a][m] for r in recs)/len(recs)-fl:+.4f}" for a in arms if a!="flat"))
        wm=[r["budgets"][b]["meta"]["meta_weight"] for r in recs]; wx=[r["budgets"][b]["mismatch"]["meta_weight"] for r in recs]
        print(" ",b,"| w same %.2f other %.2f"%(sum(wm)/len(wm),sum(wx)/len(wx)));print("   ",line[0]);print("   ",line[1])

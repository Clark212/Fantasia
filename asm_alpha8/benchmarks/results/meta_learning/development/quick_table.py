import json,glob,sys
S=sys.argv[1]
for sp in ("tight","loose"):
    recs=[json.loads(l) for f in glob.glob(S+f"/{sp}_*.jsonl") for l in open(f)]
    print(sp,len(recs))
    for kind in ("related","changed","foreign"):
        for b in recs[0]["kinds"][kind]:
            def m(a,k):
                xs=[r["kinds"][kind][b][a][k] for r in recs if r["kinds"][kind][b][a][k] is not None]; return sum(xs)/len(xs)
            bor=sum(r["kinds"][kind][b]["meta"]["borrowed"] for r in recs)
            print(f"  {kind:8s} {b:9s} borrowed {bor:2d}  mae own {m('own','mae_single'):.4f} single {m('single','mae_single'):.4f} pooled {m('pooled','mae_single'):.4f} meta {m('meta','mae_single'):.4f} ung {m('meta_unguarded','mae_single'):.4f} | mech own {m('own','mech_error'):.4f} meta {m('meta','mech_error'):.4f} ung {m('meta_unguarded','mech_error'):.4f} | f1 own {m('own','f1'):.3f} meta {m('meta','f1'):.3f} fc {m('meta','false_claims'):.2f}")

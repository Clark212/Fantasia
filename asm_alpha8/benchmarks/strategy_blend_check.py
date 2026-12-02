"""0.6.1 development, exploratory: even blends of the strategies against each one (usage: python benchmarks/strategy_blend_check.py a b tight|loose)."""
import sys, random, itertools
sys.path.insert(0,'benchmarks'); sys.path.insert(0,'.')
from strategy_selection import *
from meta_learning import BUDGETS, KINDS, SPREAD, Pooled, changed, foreign_base, learn, system
from causal_world_model import truth_do
from asm.meta_learning import PopulationPrior
combos={"meta+own":("meta","own"),"meta+single":("meta","single"),"meta+own+single":("meta","own","single"),"all4":tuple(NAMES)}
tot={k:0 for k in list(combos)+NAMES+["oracle"]}; n=0
for base in range(int(sys.argv[1]),int(sys.argv[2])):
  spread=SPREAD[sys.argv[3]]; meta,pooled,last=PopulationPrior(bias_prior=True),Pooled(),None
  for i in range(20):
    w=system(base,i,spread); full=learn(w,base*1000+i,1000,400); meta.record(full,w["observed"]); pooled.record(full,w["observed"]); last=full
  cw,_=changed(base,900,spread); fb=foreign_base(base)
  new={"related":system(base,800,spread),"changed":cw,"foreign":system(fb,800,spread)}
  if "cpt" in new["related"]:
    from expert_worlds import scrambled
    new["foreign"]=scrambled(system(base,801,spread),random.Random(f"foreign:{base}"))
  for kind,w in new.items():
    obs=w["observed"]; qs=[({x:xv},y) for x in obs for y in obs if x!=y for xv in (0,1)]; tq=[truth_do(w,s,y) for s,y in qs]
    for n_p,n_d in BUDGETS:
      lay=learn(w,base*1000+800+KINDS.index(kind),n_p,n_d); st=strategies(last,pooled,meta); P={}
      for nm,cf in st.items(): cf(lay); P[nm]=[lay.simulate_do(s,y,obs) for s,y in qs]
      m={nm:sum(abs(p-t) for p,t in zip(P[nm],tq))/len(tq) for nm in NAMES}
      for nm in NAMES: tot[nm]+=m[nm]
      tot["oracle"]+=min(m.values())
      for k,c in combos.items():
        avg=[sum(P[x][j] for x in c)/len(c) for j in range(len(qs))]; tot[k]+=sum(abs(a-t) for a,t in zip(avg,tq))/len(tq)
      n+=1
print(sys.argv[3], {k:round(v/n,4) for k,v in tot.items()})

import json,random,sys,glob
recs=[json.loads(l) for f in sorted(glob.glob(sys.argv[1]+'/*.jsonl')) for l in open(f)]
print(len(recs),'worlds; distinct',len({tuple(r['observed']) for r in recs}))
def ci(d):
    rnd=random.Random(0);n=len(d);m=sorted(sum(rnd.choice(d) for _ in range(n))/n for _ in range(10000))
    return sum(d)/n,m[249],m[9749]
out={}
for s in ('tv','regret'):
    print(s,{a:round(sum(r['arms'][a][s] for r in recs)/len(recs),4) for a in recs[0]['arms']})
for c,(s,a) in enumerate([('tv','binarized'),('tv','marginal'),('tv','correlation'),('regret','binarized'),('regret','marginal')],1):
    m,lo,hi=ci([r['arms'][a][s]-r['arms']['asm'][s] for r in recs]); out[f'C{c}']=dict(score=s,arm=a,diff=round(m,4),lo=round(lo,4),hi=round(hi,4),passed=lo>0)
    print(f'C{c}',out[f'C{c}'])
print('regret vs corr',[round(x,4) for x in ci([r['arms']['correlation']['regret']-r['arms']['asm']['regret'] for r in recs])])
out['passed']=all(v['passed'] for k,v in out.items() if k[0]=='C')
json.dump(out,open(sys.argv[1]+'/summary.json','w'),indent=1);print('PASSED',out['passed'])

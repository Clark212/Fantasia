import json,random,sys
def boot(d):
    rng=random.Random(0);n=len(d);m=sorted(sum(rng.choice(d) for _ in range(n))/n for _ in range(10000))
    return f"{sum(d)/n:+.4f} [{m[250]:+.4f}, {m[9749]:+.4f}]"
new,old=sys.argv[1],sys.argv[2] if len(sys.argv)>2 else None
rs=[json.loads(l) for l in open(new)]
if old:
    os_=[json.loads(l) for l in open(old)]
    same=all(r['kinds'][k][a]==o['kinds'][k][a] for r,o in zip(rs,os_) for k in r['kinds'] for a in o['kinds'][k])
    print('other arms reproduce committed records:',same, len(os_))
for k in ('stable','changed'):
    for m in ('tv','regret'):
        print(k,m,' '.join(f"{a} {sum(r['kinds'][k][a][m] for r in rs)/len(rs):.4f}" for a in ('all','fifo','consolidated','projected','since_change')))
    for b in ('all','consolidated'):
        for m in ('tv','regret'):
            print(f'  {k} {m}: {b} - projected', boot([r['kinds'][k][b][m]-r['kinds'][k]['projected'][m] for r in rs]))
print('stored', {k:round(sum(r['kinds'][k]['projected']['stored'] for r in rs)/len(rs)) for k in ('stable','changed')}, {k:round(sum(r['kinds'][k]['consolidated']['stored'] for r in rs)/len(rs)) for k in ('stable','changed')})

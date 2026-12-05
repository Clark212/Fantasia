"""0.6.4 development, exploratory: best and runner-up mapping costs for related vs foreign systems (usage: python benchmarks/analogy_costs_check.py <network.bif | lab> a b)."""
import sys, json, random
sys.path.insert(0,'.'); sys.path.insert(0,'benchmarks')
import multilevel_causal as M
from asm.analogy import map_variables
from few_examples import system, mixed
from analogy_battery import renamed_world
path, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
for base in range(a, b):
    bw = M.lab_world(base) if path == 'lab' else M.world(path, base)
    obs = bw['observed']
    past = [M.learn(system(bw, base, i, .15), base*1000+i, passive_fusion='safe') for i in range(10)]
    rnd = random.Random(base); nn=[f'Q{i}' for i in range(len(obs))]; rnd.shuffle(nn); names=dict(zip(obs,nn)); tm={n:o for o,n in names.items()}
    for kind, w0 in (('related', system(bw, base, 800, .15)), ('foreign', mixed(bw, random.Random(base+7), 1.0))):
        w = renamed_world(w0, names)
        lay = M.learn(w, base*1000+900, rounds=2, passive_total=100, passive_fusion='safe')
        m, c, c2 = map_variables(lay, w['observed'], past, obs, with_runner_up=True)
        # cost of the true mapping too
        print(json.dumps({'base':base,'kind':kind,'best':round(c,3),'second':round(c2,3),'correct':sum(m[t]==tm[t] for t in m)/len(m)}))

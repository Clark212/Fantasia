#!/bin/bash
# 0.6.2 b development (competing "voi" rule, ungated: ranks from the first round; gated/ holds the first, gated run): 5 rounds, arms coverage,value,voi, 30 used worlds per set (100-129).
# Networks from https://www.bnlearn.com/bnrepository/<name>/<name>.bif.gz in their own directory ($NETS), file names
# kept as <name>.bif (the world seed uses the file name).
NETS=${NETS:-/tmp/claude-0/-home-user-Fantasia/93dc14ec-23ca-5520-8824-81059c2147d8/scratchpad/voi/nets}
D=benchmarks/results/priorities/development_voi
printf '%s\n' lab andes munin hepar2 alarm | NETS=$NETS D=$D xargs -P2 -I{} bash -c 'p={}; [ $p = lab ] || p=$NETS/{}.bif; t0=$(date +%s); PYTHONHASHSEED=0 python3 -P -s benchmarks/priority_battery.py $p $D/{}.jsonl --worlds=100:130 --max-states=6 --rounds=5 --arms=coverage,value,voi; echo "{} $(( $(date +%s) - t0 )) s"'

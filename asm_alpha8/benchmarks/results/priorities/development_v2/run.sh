#!/bin/bash
# 0.6.2 second attempt, development: 5 design rounds (the owner's budget) on used networks, the same worlds as G62
# (lab, alarm, water, pigs, hailfinder 100-139 at --max-states=4; child, munin, hepar2 200-239 and andes 0-39 at 6).
# ARMS=coverage,value,random (step 1) or ARMS=quality (step 2, needs design_priority='quality' in asm/causal_layer.py).
# Networks from https://www.bnlearn.com/bnrepository/<name>/<name>.bif.gz, unpacked in their own directory ($NETS).
NETS=${NETS:-/tmp/claude-0/-home-user-Fantasia/93dc14ec-23ca-5520-8824-81059c2147d8/scratchpad/bnets}; ARMS=${ARMS:-coverage,value,random}; TAG=${ARMS//,/-}
jobs=()
for n in lab alarm water pigs hailfinder; do for a in 100 120; do jobs+=("$n $a $((a+20)) 4"); done; done
for n in child munin hepar2; do for a in 200 220; do jobs+=("$n $a $((a+20)) 6"); done; done
for a in 0 20; do jobs+=("andes $a $((a+20)) 6"); done
printf '%s\n' "${jobs[@]}" | NETS=$NETS ARMS=$ARMS TAG=$TAG xargs -P3 -L1 bash -c 'p=$0; [ $p = lab ] || p=$NETS/$0.bif; PYTHONHASHSEED=0 python3 -P -s benchmarks/priority_battery.py $p benchmarks/results/priorities/development_v2/parts/${TAG}_$0_$1.jsonl --worlds=$1:$2 --max-states=$3 --rounds=5 --arms=$ARMS'

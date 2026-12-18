#!/bin/bash
# Equal total design budget (100 records): ROUNDSxPER in {20x5, 10x10} (5x20 is run.sh), 30 worlds per network:
# lab, alarm 100-129 (--max-states=4); munin, hepar2 200-229 and andes 0-29 (6). ARMS as in run.sh.
NETS=${NETS:-/tmp/claude-0/-home-user-Fantasia/93dc14ec-23ca-5520-8824-81059c2147d8/scratchpad/bnets}; ARMS=${ARMS:-coverage,value,random}; TAG=${ARMS//,/-}
jobs=()
for rp in "20 5" "10 10"; do
  for n in lab alarm; do jobs+=("$n 100 130 4 $rp"); done
  for n in munin hepar2; do jobs+=("$n 200 230 6 $rp"); done
  jobs+=("andes 0 30 6 $rp")
done
printf '%s\n' "${jobs[@]}" | NETS=$NETS ARMS=$ARMS TAG=$TAG xargs -P3 -L1 bash -c 'p=$0; [ $p = lab ] || p=$NETS/$0.bif; PYTHONHASHSEED=0 python3 -P -s benchmarks/priority_battery.py $p benchmarks/results/priorities/development_v2/budget/${TAG}_$0_$4x$5.jsonl --worlds=$1:$2 --max-states=$3 --rounds=$4 --per-round=$5 --arms=$ARMS'

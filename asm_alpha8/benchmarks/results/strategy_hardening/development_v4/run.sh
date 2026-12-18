#!/bin/bash
# G61d development: every G61c development set (practice and dev worlds) plus hepar2 0-149 (G61c's held-out, now used),
# in practice mode (features, every strategy's tv, shift_p, fresh_p) with 100 fresh passive records per condition.
# Networks from https://www.bnlearn.com/bnrepository/<name>/<name>.bif.gz, unpacked into their own directory ($NETS).
NETS=${NETS:-/tmp/claude-0/-home-user-Fantasia/93dc14ec-23ca-5520-8824-81059c2147d8/scratchpad/bnets}
jobs=()
for n in lab alarm water; do for a in 0 20 100 120; do jobs+=("$n $a $((a+20))"); done; done
for n in pigs hailfinder; do for a in 100 120; do jobs+=("$n $a $((a+20))"); done; done
for n in child munin hepar2; do for a in 0 25 50 75 100 125; do jobs+=("$n $a $((a+25))"); done; done
printf '%s\n' "${jobs[@]}" | NETS=$NETS xargs -P4 -L1 bash -c 'p=$0; [ $p = lab ] || p=$NETS/$0.bif; PYTHONHASHSEED=0 python3 -P -s benchmarks/strategy_hardening.py $p benchmarks/results/strategy_hardening/development_v4/parts/$0_$1.jsonl --worlds=$1:$2 --max-states=6 --practice=x --fresh=100'
# then: for each network, cat its shards in numeric order of the first world into <network>.jsonl

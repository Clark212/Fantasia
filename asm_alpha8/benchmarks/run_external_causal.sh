#!/bin/bash
# usage: run_external.sh <network.bif> <out dir> <n worlds> <n populations per spread> [first seed]
cd "$(dirname "$0")/.."
export ASM_EXPERT_NETWORK=$1 OMP_NUM_THREADS=1
O=$2; N=$3; P=$4; F=${5:-0}; mkdir -p $O
jobs_run(){ while [ $(jobs -rp | wc -l) -ge 4 ]; do sleep 2; done; "$@" & }
for b in causal_foundation causal_discovery causal_counterfactual causal_experimentation; do
  n=$N; [ $b = causal_experimentation ] && n=$((2*N))
  jobs_run python3 benchmarks/$b.py $O/$b.jsonl --worlds=$F:$((F+n)); done
for b in causal_intervention_learning causal_world_model causal_generalization; do
  jobs_run python3 benchmarks/$b.py $O/$b.jsonl --worlds=$F:$((F+N)) --family=additive; done
jobs_run python3 benchmarks/causal_planning.py $O/causal_planning.jsonl --worlds=$F:$((F+N)) --family=additive --interaction-tests
for b in causal_revision causal_closure; do
  jobs_run python3 benchmarks/$b.py $O/$b.jsonl --worlds=$F:$((F+3*N/2)) --family=additive; done
for sp in tight loose; do jobs_run python3 benchmarks/meta_learning.py $O/meta_learning_$sp.jsonl --populations=$F:$((F+P)) --spread=$sp; done
wait

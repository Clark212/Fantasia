# G67 held-out runs (benchmarks/preregistration/planning_reliability_study.md). Usage: bash run.sh <set> <network|lab> <bases>
set -e
s=$1; net=$2; b=$3
PYTHONHASHSEED=0 python3 -P -s benchmarks/planning_battery.py $net benchmarks/results/planning_reliability/heldout/single_$s.jsonl --bases=$b --arms=coverage,goal,random,topup_coverage,topup_goal
PYTHONHASHSEED=0 python3 -P -s benchmarks/planning_battery.py $net benchmarks/results/planning_reliability/heldout/joint_$s.jsonl --bases=$b --joint --arms=coverage,goal
PYTHONHASHSEED=0 python3 -P -s benchmarks/planning_battery.py $net benchmarks/results/planning_reliability/heldout/stream_$s.jsonl --bases=$b --stream --arms=all,consolidated,consolidated_goal,consolidated_topup_goal

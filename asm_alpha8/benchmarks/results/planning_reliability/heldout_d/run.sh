# G67d held-out runs (benchmarks/preregistration/planning_direct_study.md). Usage: bash run.sh <set> <network|lab> <bases>
set -e
s=$1; net=$2; b=$3; D=benchmarks/results/planning_reliability/heldout_d
P="env PYTHONHASHSEED=0 python3 -P -s benchmarks/planning_battery.py $net"
$P $D/stream_$s.jsonl --bases=$b --stream --arms=all,consolidated_goal,split_goal,split_goal_mixed
$P $D/topup_$s.jsonl --bases=$b --stream --arms=all,split_topup_goal,split_topup_goal_mixed
$P $D/revert_$s.jsonl --bases=$b --stream --revert --arms=all,split_goal,split_goal_mixed
$P $D/stable_$s.jsonl --bases=$b --stream --stable --arms=all,split_goal,split_goal_mixed

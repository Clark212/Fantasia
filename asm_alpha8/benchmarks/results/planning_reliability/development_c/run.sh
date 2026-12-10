# G67c development (used sets only). Usage: bash run.sh <set> <network|lab> <bases>
s=$1; net=$2; b=$3; D=benchmarks/results/planning_reliability/development_c
A=all,consolidated_goal,split_goal,split_topup_goal,adaptive_goal,adaptive_topup_goal
PYTHONHASHSEED=0 python3 -P -s benchmarks/planning_battery.py $net $D/stream_$s.jsonl --bases=$b --stream --arms=$A
PYTHONHASHSEED=0 python3 -P -s benchmarks/planning_battery.py $net $D/revert_$s.jsonl --bases=$b --stream --revert --arms=$A
PYTHONHASHSEED=0 python3 -P -s benchmarks/planning_battery.py $net $D/stable_$s.jsonl --bases=$b --stream --stable --arms=all,adaptive_goal,adaptive_topup_goal

# After G67c, development only (used sets): planning from the goal's own experiments. Usage: bash run.sh <set> <net|lab> <bases>
s=$1; net=$2; b=$3; D=benchmarks/results/planning_reliability/development_d
A=all,all_direct,all_mixed,all_goal,all_goal_direct,all_goal_mixed,split_goal,split_goal_direct,split_goal_mixed
PYTHONHASHSEED=0 python3 -P -s benchmarks/planning_battery.py $net $D/stream_$s.jsonl --bases=$b --stream --arms=$A
PYTHONHASHSEED=0 python3 -P -s benchmarks/planning_battery.py $net $D/revert_$s.jsonl --bases=$b --stream --revert --arms=$A

"""Re-scores stream records written before the G67d fix of `planning_battery.run_stream`. A goal-design arm trained
one layer per goal and scored, with each, every goal sharing its variable, so goals sharing a variable were duplicated
and, unless adjacent, misordered against the control. Each goal's own score is in the list (the layer of its
variable's first pass); this keeps exactly that one, in goal order, and leaves correct lists unchanged. The input file
is not changed. Usage: python planning_rescore.py <in.jsonl> <out.jsonl>"""
import json
import sys


def rescore(r: dict) -> dict:
    goals = r["goals"]
    order = [i for y, _ in goals for i, (yy, _) in enumerate(goals) if yy == y]  # the old loop's output order
    for res in r["conditions"].values():
        for arm, v in res.items():
            if len(v) != len(goals):
                assert len(v) == len(order), (r["base"], arm)
                first = {}
                for i, x in zip(order, v):
                    first.setdefault(i, x)
                res[arm] = [first[i] for i in range(len(goals))]
    return r


if __name__ == "__main__":
    with open(sys.argv[2], "w") as out:
        for line in open(sys.argv[1]):
            out.write(json.dumps(rescore(json.loads(line))) + "\n")

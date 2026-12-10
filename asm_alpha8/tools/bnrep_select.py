"""0.6.7: fix which bnRep networks are development and which are held-out, before any development, by structure only
(owner, 2026-12-10: "New source: bnRep"). Eligible: multi-level worlds at MAX_STATES 4, at least 30 distinct worlds of
40 (`bnrep_scan.json`, from tools/bnrep_scan.py), no name shared with a bnlearn network. Networks of one family
(a common name stem) form one group, so a family is never split. Two groups, drawn with a fixed seed, are held-out
(one network each, drawn too); the other groups are development.
Usage: python tools/bnrep_select.py <bnrep_scan.json>"""
import json
import random
import re
import sys

BNLEARN = {"alarm", "andes", "asia", "barley", "cancer", "child", "diabetes", "earthquake", "hailfinder", "hepar2",
           "insurance", "link", "mildew", "munin", "pathfinder", "pigs", "sachs", "survey", "water", "win95pts"}
scan = json.load(open(sys.argv[1]))
eligible = sorted(n for n, r in scan.items() if isinstance(r.get("4"), dict) and r["4"]["multilevel"]
                  and r["4"]["distinct"] >= 30 and n.lower() not in BNLEARN)
groups: dict = {}
for n in eligible:
    groups.setdefault(re.sub(r"\d+$", "", n), []).append(n)
rnd = random.Random("0.6.7:bnrep-selection")
held_groups = sorted(rnd.sample(sorted(groups), 2))
held = [rnd.choice(groups[g]) for g in held_groups]
dev = [n for g in sorted(groups) if g not in held_groups for n in groups[g]]
print(json.dumps({"eligible": eligible, "groups": groups, "heldout": held, "development": dev}, indent=1))

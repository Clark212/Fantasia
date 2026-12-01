"""External causal evaluation (EXT1): each Stage 5 / 0.6.0 milestone's own gate, applied unchanged to runs on worlds cut
from an expert network (expert_worlds.py). Batteries whose gate has per-family criteria are run once, on the
network's own CPTs, and that one set of records stands for both families (each family's criteria are then evaluated on
the expert worlds).
Usage: python benchmarks/external_causal_analyze.py <run dir> [--json=<out.json>]
The run dir holds <battery>*.jsonl files as written by the batteries (meta_learning*.jsonl for 0.6.0).
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
# milestone: (battery, gate flag, gate key, two families)
GATES = {"0.5.0": ("causal_foundation", "--gate", "gate_g50", False),
         "0.5.1": ("causal_discovery", "--gate", "gate_g51", False),
         "0.5.2": ("causal_counterfactual", "--gate", "gate_g52", False),
         "0.5.3": ("causal_experimentation", "--gate", "gate_g53", False),
         "0.5.4": ("causal_intervention_learning", "--gate", "gate_g54", True),
         "0.5.5": ("causal_world_model", "--gate", "gate_g55", True),
         "0.5.6": ("causal_generalization", "--gate", "gate_g56", True),
         "0.5.7": ("causal_planning", "--gate", "gate_g57", True),  # G57b: the run uses --interaction-tests
         "0.5.8": ("causal_revision", "--gate", "gate_g58", True),
         "0.5.9": ("causal_closure", "--gate", "gate_g59", True),
         "0.6.0": ("meta_learning", "--gate-v2", "gate_g60b", False)}


def evaluate(run_dir: Path, battery: str, flag: str, key: str, two: bool) -> dict:
    files = sorted(run_dir.glob(f"{battery}*.jsonl"))
    if not files:
        return {"run": False}
    recs = [json.loads(line) for f in files for line in f.open() if line.strip()]
    with tempfile.TemporaryDirectory() as tmp:
        data, out = Path(tmp) / "records.jsonl", Path(tmp) / "out.json"
        with data.open("w") as fh:
            for r in recs:
                for fam in (("additive", "interaction") if two else (None,)):
                    fh.write(json.dumps({**r, "family": fam} if fam else r) + "\n")
        done = subprocess.run([sys.executable, str(HERE / f"{battery}_analyze.py"), str(data), flag, f"--json={out}"],
                              capture_output=True, text=True)
        if done.returncode:  # the milestone's analysis could not be computed on these records: a failure, reported
            return {"run": True, "records": len(recs), "passed": False, "error": done.stderr.strip().splitlines()[-1]}
        gate = json.loads(out.read_text())[key]
    crit = gate["criteria"]
    return {"run": True, "records": len(recs), "passed": bool(gate["passed"]), "met": sum(map(bool, crit.values())),
            "of": len(crit), "failed": sorted(k for k, v in crit.items() if not v)}


def main():
    run_dir = Path(sys.argv[1])
    res = {m: evaluate(run_dir, *spec) for m, spec in GATES.items()}
    for m, r in res.items():
        if not r["run"] or "error" in r:
            print(m, "not run" if not r["run"] else f"analysis error ({r['records']} records): {r['error']}")
        else:
            print(m, f"{'PASSED' if r['passed'] else 'not passed'} {r['met']}/{r['of']} ({r['records']} records)"
                     f"{'; failed: ' + ', '.join(r['failed']) if r['failed'] else ''}")
    target = next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--json=")), None)
    if target:
        Path(target).write_text(json.dumps(res, indent=1) + "\n")


if __name__ == "__main__":
    main()

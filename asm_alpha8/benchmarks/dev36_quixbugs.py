"""DEV36: causal repair with an overfit filter, on QuixBugs (Lin et al. 2017): 40 small programs, each with a one-line
bug, written by others; never used by this project before DEV36.

Programs: the 28 whose QuixBugs test is `assert NAME(*input_data) == expected` over json test cases. Test cases are
split by index: even = visible (the only tests any repairer sees), odd = hidden (correctness). A program is included
when the buggy version fails at least one visible case and the correct version passes every case.
Arms, each on the same visible tests (one SafeTestRunner, 3 s per case):
  control      ASM's repair workflow (`RepairWorkflow`, 120 s budget);
  causal       DEV35's causal repair (`causal.investigate` on the program's function): the first edit, in DEV35's
               order, that passes every visible case;
  filtered     the same with DEV36's filter (`causal.filtered`: no synthesised guards; constants, flips, swaps);
  combined     control's patch when it has one, else filtered's.
A patch is CORRECT when it also passes every hidden case, WRONG when it passes the visible cases but not the hidden.
Usage: python benchmarks/dev36_quixbugs.py <quixbugs dir> <out.jsonl> [--programs=a,b] [--shard=i/N]
The QuixBugs files are read as data; their programs and tests run only through SafeTestRunner.
"""
import ast
import json
import re
import shutil
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from asm.coding import SafeTestRunner  # noqa: E402
from asm.coding.causal import filtered, investigate  # noqa: E402
from asm.coding.faultloc import RepairWorkflow  # noqa: E402
from asm.coding.patches import apply_proposal  # noqa: E402

TEST = '''import signal
import pytest
from {name} import {name}

CASES = {cases!r}


def _alarm(signum, frame):
    raise TimeoutError("case took over 3 s")


@pytest.mark.parametrize("i", range(len(CASES)))
def test_case(i):
    signal.signal(signal.SIGALRM, _alarm)
    signal.alarm(3)
    try:
        assert {name}(*CASES[i][0]) == CASES[i][1]
    finally:
        signal.alarm(0)
'''


def programs(qb: Path) -> list[str]:
    out = []
    for f in sorted((qb / "python_testcases").glob("test_*.py")):
        name = f.stem[5:]
        text = f.read_text()
        if "load_json_testcases" in text and re.search(rf"^\s*assert {name}\(\*input_data\) == expected\s*$", text, re.M):
            out.append(name)
    return out


def cases(qb: Path, name: str) -> list:
    return [json.loads(line) for line in (qb / "json_testcases" / f"{name}.json").read_text().splitlines() if line.strip()]


def make_repo(where: Path, name: str, source: str, test_cases: list, file: str = "test_visible.py") -> Path:
    where.mkdir(parents=True, exist_ok=True)
    (where / f"{name}.py").write_text(source)
    (where / file).write_text(TEST.format(name=name, cases=test_cases))
    return where


def outcome(runner, name: str, source: str, test_cases: list) -> tuple[int, int]:
    """(passed, total) of `source` on the cases."""
    with tempfile.TemporaryDirectory(prefix="asm_dev36_") as td:
        r = runner.run_pytest(make_repo(Path(td) / "repo", name, source, test_cases), ["test_visible.py"])
        return sum(1 for s in r.outcome.values() if s == "passed"), len(test_cases)


def judge(runner, name, source, visible, hidden) -> str | None:
    if source is None:
        return None
    if outcome(runner, name, source, visible)[0] < len(visible):
        return None  # not plausible
    return "correct" if outcome(runner, name, source, hidden)[0] == len(hidden) else "wrong"


def run_program(qb: Path, name: str, runner) -> dict:
    buggy, fixed = (qb / "python_programs" / f"{name}.py").read_text(), (qb / "correct_python_programs" / f"{name}.py").read_text()
    cs = cases(qb, name)
    visible, hidden = cs[0::2], cs[1::2]
    rec = {"program": name, "visible": len(visible), "hidden": len(hidden)}
    bv, fa = outcome(runner, name, buggy, visible), outcome(runner, name, fixed, cs)
    rec.update(buggy_visible_passed=bv[0], correct_all_passed=fa[0], total=len(cs))
    if bv[0] == len(visible) or fa[0] < len(cs) or not hidden:
        return dict(rec, status="excluded")
    with tempfile.TemporaryDirectory(prefix="asm_dev36_work_") as td:
        repo = make_repo(Path(td) / "repo", name, buggy, visible)
        t0 = time.monotonic()
        d = RepairWorkflow(runner, time_budget_seconds=120, extended_ops=True).run(repo, ["test_visible.py"])
        control = None
        if d.status == "resolved" and d.steps:
            copy = Path(td) / "patched"
            shutil.copytree(repo, copy)
            for prop in d._proposals:
                apply_proposal(copy, prop, backup=False)
            control = (copy / f"{name}.py").read_text()
        rec["control_seconds"] = round(time.monotonic() - t0, 1)
        r = runner.run_pytest(repo, ["test_visible.py"])
        failing = sorted(t for t, s in r.outcome.items() if s != "passed")
        passing = sorted(t for t, s in r.outcome.items() if s == "passed")
        fn = next(n for n in ast.walk(ast.parse(buggy)) if isinstance(n, ast.FunctionDef) and n.name == name)
        t1 = time.monotonic()
        inv = investigate(runner, repo, f"{name}.py", (fn.lineno, fn.end_lineno), failing, passing, files=["test_visible.py"])
        rec.update(causal_seconds=round(time.monotonic() - t1, 1), causal_note=inv["note"], causal_edits=len(inv["edits"]),
                   causal_causes=len(inv["causes"]))

    def first(edits):
        for src, why in edits:
            if outcome(runner, name, src, visible)[0] == len(visible):
                return src, why
        return None, None
    causal, why_c = first(inv["edits"])
    filt, why_f = first(filtered(inv["edits"]))
    combined = control if control is not None else filt
    rec.update(status="ok", why_causal=why_c, why_filtered=why_f,
               arms={a: judge(runner, name, s, visible, hidden) for a, s in
                     (("control", control), ("causal", causal), ("filtered", filt), ("combined", combined))})
    return rec


def main():
    qb, out = Path(sys.argv[1]), Path(sys.argv[2])
    only = next((a.split("=", 1)[1].split(",") for a in sys.argv if a.startswith("--programs=")), None)
    i, n = (int(x) for x in next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--shard=")), "0/1").split("/"))
    names = [p for p in programs(qb) if only is None or p in only][i::n]
    done = {json.loads(line)["program"] for line in out.open()} if out.exists() else set()
    runner = SafeTestRunner(timeout_seconds=120)
    with out.open("a") as fh:
        for name in names:
            if name not in done:
                fh.write(json.dumps(run_program(qb, name, runner)) + "\n")
                fh.flush()


if __name__ == "__main__":
    main()

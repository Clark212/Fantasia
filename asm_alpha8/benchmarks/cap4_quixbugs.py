"""CAP4: richer repair edits (asm/coding/expr_ops.py, `RepairWorkflow(rich_edits=True)`) on QuixBugs, with each program's
own QuixBugs test file.

Test files are rewritten as data: the `pytest.use_correct` import becomes `from NAME import NAME`; json-driven tests take
their cases inline (even-index cases visible, odd hidden); function-driven tests (graph programs) keep their even-index
test functions (visible) or odd ones (hidden). A conftest gives every test a 3 s alarm. A program is included when the
buggy version fails at least one visible test and the correct version passes every test, visible and hidden.
Arms, on the same visible tests, each the repair workflow with a 120 s budget (one SafeTestRunner):
  control  `RepairWorkflow()` as it is (DEV36's control arm);
  rich     `RepairWorkflow(rich_edits=True)`.
A patch is CORRECT when it also passes every hidden test, WRONG when it passes the visible tests but not the hidden.
Usage: python benchmarks/cap4_quixbugs.py <quixbugs dir> <out.jsonl> --programs=a,b,... [--shard=i/N]
The QuixBugs files are read as data; their programs and tests run only through SafeTestRunner.
"""
import ast
import json
import re
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from asm.coding import SafeTestRunner  # noqa: E402
from asm.coding.faultloc import RepairWorkflow  # noqa: E402
from asm.coding.patches import apply_proposal  # noqa: E402

CONFTEST = '''import signal
import pytest

pytest.use_correct, pytest.run_slow = False, False


def _alarm(signum, frame):
    raise TimeoutError("test took over 3 s")


@pytest.fixture(autouse=True)
def _three_seconds():
    signal.signal(signal.SIGALRM, _alarm)
    signal.alarm(3)
    yield
    signal.alarm(0)
'''


def split_tests(qb: Path, name: str) -> tuple[str, str, int, int]:
    """(visible test source, hidden test source, visible count, hidden count) from QuixBugs's test file."""
    text = (qb / "python_testcases" / f"test_{name}.py").read_text()
    text = re.sub(r"if pytest\.use_correct:\n.*?\nelse:\n\s*from python_programs\.(\w+) import (\w+)\n",
                  r"from \1 import \2\n", text, flags=re.S)
    if "load_json_testcases" in text:
        cases = [json.loads(line) for line in (qb / "json_testcases" / f"{name}.json").read_text().splitlines() if line.strip()]
        text = text.replace("from load_testdata import load_json_testcases\n", "")
        call = re.search(r"load_json_testcases\([^)]*\)", text).group(0)
        return (text.replace(call, repr(cases[0::2])), text.replace(call, repr(cases[1::2])),
                len(cases[0::2]), len(cases[1::2]))
    tree = ast.parse(text)
    tests = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name.startswith("test")]
    out = []
    for keep in (tests[0::2], tests[1::2]):
        t = ast.parse(text)
        t.body = [n for n in t.body if not (isinstance(n, ast.FunctionDef) and n.name.startswith("test"))
                  or n.name in {k.name for k in keep}]
        out.append(ast.unparse(t) + "\n")
    return out[0], out[1], len(tests[0::2]), len(tests[1::2])


def make_repo(where: Path, qb: Path, name: str, source: str, tests: str) -> Path:
    where.mkdir(parents=True, exist_ok=True)
    (where / f"{name}.py").write_text(source)
    (where / "test_visible.py").write_text(tests)
    (where / "conftest.py").write_text(CONFTEST)
    shutil.copy(qb / "python_programs" / "node.py", where / "node.py")
    return where


def passed(runner, qb, name, source, tests) -> tuple[int, int]:
    with tempfile.TemporaryDirectory(prefix="asm_cap4_") as td:
        r = runner.run_pytest(make_repo(Path(td) / "repo", qb, name, source, tests), ["test_visible.py"])
        return sum(1 for s in r.outcome.values() if s == "passed"), len(r.outcome)


def run_program(qb: Path, name: str, runner) -> dict:
    buggy, fixed = (qb / "python_programs" / f"{name}.py").read_text(), (qb / "correct_python_programs" / f"{name}.py").read_text()
    vis, hid, nv, nh = split_tests(qb, name)
    rec = {"program": name, "visible": nv, "hidden": nh}
    bv, fv, fh = passed(runner, qb, name, buggy, vis), passed(runner, qb, name, fixed, vis), passed(runner, qb, name, fixed, hid)
    rec.update(buggy_visible=bv, correct_visible=fv, correct_hidden=fh)
    if not nh or bv[0] == nv or fv != (nv, nv) or fh != (nh, nh):
        return dict(rec, status="excluded")
    rec.update(status="ok", arms={}, reasons={})
    for arm, kw in (("control", {}), ("rich", {"rich_edits": True})):
        with tempfile.TemporaryDirectory(prefix="asm_cap4_work_") as td:
            repo = make_repo(Path(td) / "repo", qb, name, buggy, vis)
            d = RepairWorkflow(runner, time_budget_seconds=120, extended_ops=True, **kw).run(repo, ["test_visible.py"])
            verdict = None
            if d.status == "resolved" and d.steps:
                copy = Path(td) / "patched"
                shutil.copytree(repo, copy)
                for prop in d._proposals:
                    apply_proposal(copy, prop, backup=False)
                src = (copy / f"{name}.py").read_text()
                if passed(runner, qb, name, src, vis)[0] == nv:
                    verdict = "correct" if passed(runner, qb, name, src, hid)[0] == nh else "wrong"
                rec["reasons"][arm] = [s["description"] if isinstance(s, dict) else s.description for s in d.steps]
            rec["arms"][arm] = verdict
    return rec


def main():
    qb, out = Path(sys.argv[1]), Path(sys.argv[2])
    names = next(a.split("=", 1)[1].split(",") for a in sys.argv if a.startswith("--programs="))
    i, n = (int(x) for x in next((a.split("=", 1)[1] for a in sys.argv if a.startswith("--shard=")), "0/1").split("/"))
    done = {json.loads(line)["program"] for line in out.open()} if out.exists() else set()
    runner = SafeTestRunner(timeout_seconds=120)
    with out.open("a") as fh:
        for name in names[i::n]:
            if name not in done:
                fh.write(json.dumps(run_program(qb, name, runner)) + "\n")
                fh.flush()


if __name__ == "__main__":
    main()

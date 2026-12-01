"""CAP4: repair edits inside expressions (asm/coding/expr_ops.py) and their place in generate_candidates."""
from asm.coding.expr_ops import expr_edits
from asm.coding.faultloc import Suspect, _offsets, apply_site, generate_candidates

SRC = '''def f(arr, k):
    total = 0
    for i in range(len(arr)):
        total = total + arr[i] * k
    return max(total, k)
'''


def _options(src=SRC):
    sites = expr_edits(src, "m.py", [("f", 1, 5)], "f", _offsets(src.encode()))
    return {(s.kind, apply_site(src, s, o).splitlines()[s.line - 1].strip()) for s in sites for o in s.options}


def test_families_cover_missing_terms_operators_arguments_and_returns():
    opts = _options()
    assert ("term", "for i in range(len(arr) - 1):") in opts
    assert ("term", "total = total + arr[i + 1] * k") in opts
    assert ("drop_term", "total = total") in opts and ("drop_term", "total = (arr[i] * k)") in opts
    assert ("op", "total = total - (arr[i] * k)") in opts and ("op", "total = total + arr[i] ** k") in opts
    assert ("op", "total = total % arr[i] * k") not in opts  # operands keep their grouping
    assert ("args", "return max(k, total)") in opts
    assert ("ret", "return total") in opts
    assert not any(kind == "term" and "0 + 1" in line for kind, line in opts)  # constants are DEV14's


def test_rich_edits_are_opt_in_and_come_after_earlier_families_on_a_line():
    sus = Suspect("f", "m.py", 1, 5, 1.0, {}, [])
    scores = {"m.py": {4: 1.0}}
    plain = generate_candidates(SRC, "m.py", sus, [("f", 1, 5)], scores, extended=True, pairs=False)
    rich = generate_candidates(SRC, "m.py", sus, [("f", 1, 5)], scores, extended=True, pairs=False, rich=True)
    assert [c.reason for c in rich[:len(plain)]][:5] == [c.reason for c in plain][:5]
    heads = {c.reason.split(":")[0] for c in rich} - {c.reason.split(":")[0] for c in plain}
    assert heads == {"term", "drop_term", "op", "args", "ret"}

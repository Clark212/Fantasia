"""CAP4: repair edits inside expressions, beyond DEV14/DEV15's single tokens and names.

Why: on QuixBugs (DEV36) 20 of 24 programs got no plausible patch; their one-line bugs need an edit inside an
expression: a missing or extra term, a different operator, swapped arguments, a wrong value returned. Families (each
a faultloc.Site, so they combine with the line ordering, dedup and pairs already there):
  term       an index, comparison operand, assigned or returned value, or call argument `e` -> `e + 1`, `e - 1`
  drop_term  an arithmetic expression `a op b` -> `a`, `b`
  op         `a op b` with every other arithmetic operator (DEV14's `arith` offers one or two)
  args       a call's adjacent positional arguments swapped
  ret        a returned expression -> a local name bound before it
No new calls or names outside the function are introduced.
"""
from __future__ import annotations

import ast

from .repair_ops import _ALWAYS_SKIP_NAMES, _bound_names, _innermost, _own_nodes

EXPR_FAMILIES = ("term", "drop_term", "op", "args", "ret")
FAMILY_PRIORITY = {"term": 0, "op": 1, "drop_term": 2, "args": 3, "ret": 4}
_OPS = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*", ast.Div: "/", ast.FloorDiv: "//", ast.Mod: "%", ast.Pow: "**"}
_ATOMS = (ast.Name, ast.Attribute, ast.Subscript, ast.Call, ast.Constant)
MAX_RET_OPTIONS = 4


def expr_edits(source: str, path: str, ranges: list, qname: str, starts: list) -> list:
    """The CAP4 edits in one function, as faultloc.Site objects."""
    from .faultloc import Site
    try:
        tree = ast.parse(source)
    except (SyntaxError, ValueError):
        return []
    fn = _innermost(tree, ranges, qname)
    if fn is None:
        return []
    src = source.encode("utf-8")

    def off(line, col):
        return starts[line - 1] + col

    def seg(n) -> str:
        return src[off(n.lineno, n.col_offset):off(n.end_lineno, n.end_col_offset)].decode("utf-8")

    def wrap(n) -> str:
        return seg(n) if isinstance(n, _ATOMS) else f"({seg(n)})"

    sites = []

    def add(n, kind, options):
        options = [o for o in dict.fromkeys(options) if o != seg(n)]
        if options and n.lineno == n.end_lineno:
            lo = off(n.lineno, n.col_offset)
            sites.append(Site(path, n.lineno, lo, lo + len(seg(n).encode()), kind, seg(n), options, qname, n.col_offset))

    own, bound = _own_nodes(fn), _bound_names(fn)
    operands = []  # expressions whose value may be off by one
    for n in own:
        if isinstance(n, ast.Subscript) and not isinstance(n.slice, (ast.Slice, ast.Tuple)):
            operands.append(n.slice)
        elif isinstance(n, ast.Compare):
            operands += [n.left, *n.comparators]
        elif isinstance(n, (ast.Assign, ast.AugAssign, ast.Return)) and n.value is not None:
            operands.append(n.value)
        elif isinstance(n, ast.Call):
            operands += [a for a in n.args if not isinstance(a, ast.Starred)]
        if isinstance(n, ast.BinOp) and type(n.op) in _OPS:
            add(n, "drop_term", [wrap(n.left), wrap(n.right)])
            add(n, "op", [f"{wrap(n.left)} {o} {wrap(n.right)}" for t, o in _OPS.items() if t is not type(n.op)])
        if isinstance(n, ast.Call) and len(n.args) >= 2 and not any(isinstance(a, ast.Starred) for a in n.args) \
                and not n.keywords:
            args = [seg(a) for a in n.args]
            add(n, "args", [f"{seg(n.func)}({', '.join(args[:i] + [args[i + 1], args[i]] + args[i + 2:])})"
                            for i in range(len(args) - 1)])
        if isinstance(n, ast.Return) and n.value is not None:
            names = sorted(nm for nm, ln in bound.items() if ln < n.lineno and nm not in _ALWAYS_SKIP_NAMES)
            add(n.value, "ret", names[:MAX_RET_OPTIONS])
    for e in operands:
        if not (isinstance(e, ast.Constant) or (isinstance(e, ast.Name) and e.id in _ALWAYS_SKIP_NAMES)):
            add(e, "term", [f"{wrap(e)} + 1", f"{wrap(e)} - 1"])
    return sites

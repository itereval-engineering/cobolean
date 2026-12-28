"""The text of a script -> the Lean term `JobScript.Script`, through CPython's own `ast`. TRUSTED: it says which script the
theorem talks about. Anything unexpected is an error, never skipped."""

from __future__ import annotations

import ast

from cobolean.jcl.script_writer import PARAMETERS
from cobolean.python_reader import b, const, integer, ls, lst
from cobolean.python_syntax import Bad, alone, need, parsed

OPS = {ast.Gt: "gt", ast.GtE: "ge", ast.Eq: "eq", ast.Lt: "lt", ast.LtE: "le", ast.NotEq: "ne"}
AFTER = {"keep": ".keep", "keep if there": ".keepIfThere", "delete": ".delete", "catalog": ".catalog", "pass": ".pass"}
__all__ = ["Bad", "b", "script"]


def _job(e: ast.expr, method: str, most: int = 1) -> list[ast.expr] | None:
    """The arguments of `job.method(...)`, or None if `e` is something else."""
    if not (isinstance(e, ast.Call) and isinstance(e.func, ast.Attribute) and e.func.attr == method):
        return None
    need(isinstance(e.func.value, ast.Name) and e.func.value.id == "job" and len(e.args) <= most and not e.keywords, e)
    return e.args


def _step_name(args: list[ast.expr]) -> str:
    if not args:
        return '""'
    name = const(args[0], str)
    need(name != "", args[0], "empty name of a step")
    return ls(name)


def _codes(e: ast.Call) -> str:
    """all(rc OP n for rc in job.codes(...)), and the same with any."""
    need(isinstance(e.func, ast.Name) and e.func.id in ("all", "any") and len(e.args) == 1 and not e.keywords, e)
    g = e.args[0]
    need(isinstance(g, ast.GeneratorExp) and len(g.generators) == 1, e)
    loop, test = g.generators[0], g.elt  # ty: ignore[missing-attribute]
    need(isinstance(loop.target, ast.Name) and loop.target.id == "rc" and not loop.ifs and not loop.is_async, e)
    need(isinstance(test, ast.Compare) and len(test.ops) == 1 and type(test.ops[0]) in OPS, e)
    need(isinstance(test.left, ast.Name) and test.left.id == "rc", e)
    op, n = OPS[type(test.ops[0])], integer(test.comparators[0])
    need(n >= 0, e)
    every = e.func.id == "all"  # ty: ignore[missing-attribute]
    if _job(loop.iter, "highest_code", 0) is not None:
        need(not every, e)
        return f"(.highest .{op} {n})"
    args = _job(loop.iter, "codes")
    need(args is not None, e)
    return f"(.{'all_' if every else 'any_'} .{op} {n} {_step_name(args or [])})"


def expression(e: ast.expr) -> str:
    """A condition of the script."""
    if isinstance(e, ast.BoolOp):
        op = "and" if isinstance(e.op, ast.And) else "or"
        found = expression(e.values[0])
        for x in e.values[1:]:
            found = f"(.{op} {found} {expression(x)})"
        return found
    if isinstance(e, ast.UnaryOp):
        need(isinstance(e.op, ast.Not), e)
        return f"(.not {expression(e.operand)})"
    need(isinstance(e, ast.Call), e)
    for method in ("abended", "started"):
        args = _job(e, method)
        if args is not None:
            need(args != [] or method == "abended", e)
            return f"(.{method} {_step_name(args)})"
    return _codes(e)  # ty: ignore[invalid-argument-type]


def _value(e: ast.expr) -> str:
    if isinstance(e, ast.List):
        return f"(.list {lst(map(_value, e.elts))})"
    if isinstance(e, ast.Constant) and isinstance(e.value, str):
        return f"(.str {ls(e.value)})"
    return f"(.int ({integer(e)}))"


def _program(e: ast.expr) -> str:
    need(isinstance(e, ast.Call) and isinstance(e.func, ast.Name), e)
    name, words = e.func.id, {k.arg: k.value for k in e.keywords}  # ty: ignore[missing-attribute]
    if name == "cobol":
        need(len(e.args) == 1 and set(words) <= {"parm"}, e)  # ty: ignore[missing-attribute]
        parm = f"(some {ls(const(words['parm'], str))})" if "parm" in words else "none"
        return f"(.cobol {ls(const(e.args[0], str))} {parm})"  # ty: ignore[missing-attribute]
    if name in PARAMETERS:
        need(not e.args and set(words) <= set(PARAMETERS[name]), e)  # ty: ignore[missing-attribute]
        empty = {"member": '(.str "")'}
        return f"(.utility {ls(name)} {lst(_value(words[k]) if k in words else empty.get(k, '(.list [])') for k in PARAMETERS[name])})"
    need(name in ("idcams", "iebcopy", "iebupdte") and not words, e, "unknown program")
    return f"(.utility {ls(name)} {lst(map(_value, e.args))})"  # ty: ignore[missing-attribute]


def _place(e: ast.expr) -> str:
    need(isinstance(e, ast.Call) and isinstance(e.func, ast.Name), e)
    mode, args = e.func.id, e.args  # ty: ignore[missing-attribute]
    words = {k.arg: k.value for k in e.keywords}  # ty: ignore[missing-attribute]
    need(mode in ("new", "old", "mod", "dummy", "sysout", "data") and set(words) <= {"recfm", "lrecl", "library"}, e)
    library = words.pop("library", None)
    need(library is None or isinstance(library, ast.Constant) and library.value is True and mode in ("new", "old", "mod"), e)
    if mode == "data":
        need(not words, e)
        return f"{{ mode := .data, lines := {lst(ls(const(x, str)) for x in args)} }}"
    form = f"recfm := {ls(const(words['recfm'], str)) if 'recfm' in words else ls('')}, lrecl := {const(words['lrecl'], int) if 'lrecl' in words else 0}"
    if mode in ("dummy", "sysout"):
        need(not args, e)
        return f"{{ mode := .{mode}, {form} }}"
    need(1 <= len(args) <= 3 and (mode == "old" or len(args) > 1), e)
    after = const(args[1], str) if len(args) > 1 else "keep"
    abnormal = const(args[2], str) if len(args) > 2 else after
    need(after in AFTER and abnormal in AFTER, e)
    form += ", library := true" if library else ""
    return f"{{ mode := .{mode}, name := {ls(const(args[0], str))}, after := {AFTER[after]}, afterAbend := {AFTER[abnormal]}, {form} }}"


def _step(s: ast.stmt) -> str:
    args = _job(s.value, "step", 3) if isinstance(s, ast.Expr) else None
    need(args is not None and len(args) == 3 and isinstance(args[2], ast.Dict), s, "a step expected")
    name, program, files = args  # ty: ignore[not-iterable]
    keys, values = files.keys, files.values  # ty: ignore[missing-union-attribute]
    dds = []
    for k, v in zip(keys, values, strict=True):
        parts = v.elts if isinstance(v, ast.List) else [v]
        dds.append(f"({ls(const(k, str))}, {lst(map(_place, parts))})")
    names = [const(k, str) for k in keys]
    need(len(set(names)) == len(names), s, "the same DD twice")
    return f".step {ls(const(name, str))} {_program(program)} {lst(dds)}"


def _block(body: list[ast.stmt]) -> str:
    out = []
    for s in body:
        if isinstance(s, ast.Pass):
            continue
        if isinstance(s, ast.If):
            out.append(f".ite {expression(s.test)} {_block(s.body)} {_block(s.orelse)}")
        else:
            out.append(_step(s))
    return "[" + ",\n  ".join(out) + "]"


def script(text: str, job: str, ibm: bool) -> str:
    """The definition `Prog.script`. The name of the job and the files of IBM are not in it: they must be those that were asked."""
    body = parsed(text).body
    need(len(body) == 4, body[0], "a script has a title, an import, main and run")
    title, library, main, last = body
    need(isinstance(title, ast.Expr) and isinstance(title.value, ast.Constant), title)
    need(isinstance(library, ast.ImportFrom) and alone(library, "jobrt"), library)
    need(isinstance(main, ast.FunctionDef) and main.name == "main", main)
    need([a.arg for a in main.args.args] == ["job"], main)  # ty: ignore[missing-attribute]
    need(isinstance(last, ast.If) and ast.unparse(last.test) == "__name__ == '__main__'" and len(last.body) == 1 and not last.orelse, last)
    call = last.body[0].value  # ty: ignore[missing-attribute]
    need(isinstance(call, ast.Call) and ast.unparse(call.func) == "run" and len(call.args) == 2 and ast.unparse(call.args[1]) == "main", last)
    need(const(call.args[0], str) == job and [ast.unparse(k) for k in call.keywords] == ["ibm=True"] * ibm, last, "another job")
    return f"def Prog.script : JobScript.Script where\n  main := {_block(main.body)}"  # ty: ignore[missing-attribute]

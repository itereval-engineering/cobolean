"""Plants errors in the calculations of runtimes/python/cobolrt.py and counts those that the proof of lean/Library refuses.

uv run python checks/library_mutants.py [--jobs N] [--only FUNCTION]

One error at a time, everywhere in the functions of checks/python_library.py: a comparison, an operation, a sign, a number, a
text, `and` for `or`, two swapped branches, a byte that is not written. An error that the proof accepts is printed: either it changes nothing, or the proof has
a hole. Lean has to be built once before: cd lean && lake build Library."""

import argparse
import ast
import concurrent.futures
import copy
import os
import shutil
import subprocess
import sys
import tempfile
from collections.abc import Iterator
from pathlib import Path

import python_library
from python_closures import FACTORIES
from python_expressions import FUNCTIONS
from python_statements import LEFT_OUT

LEAN = python_library.TARGET.parents[1]
#: the files of the proof, each after those that it needs
PROOF = [n.removeprefix("import Library.") for n in (LEAN / "Library.lean").read_text("utf-8").split("\n") if n and not n.endswith(".Check")]
COMPARISONS = {ast.Lt: ast.LtE, ast.LtE: ast.Lt, ast.Gt: ast.GtE, ast.GtE: ast.Gt, ast.Eq: ast.NotEq, ast.NotEq: ast.Eq, ast.In: ast.NotIn, ast.NotIn: ast.In}
OPERATIONS = {ast.Add: ast.Sub, ast.Sub: ast.Add, ast.Mult: ast.Add, ast.FloorDiv: ast.Mult, ast.Mod: ast.FloorDiv, ast.Pow: ast.Mult}


def changes(node: ast.AST) -> Iterator[ast.AST]:
    """The errors at this place."""
    match node:
        case ast.Compare(ops=[op]) if type(op) in COMPARISONS:
            new = copy.deepcopy(node)
            new.ops = [COMPARISONS[type(op)]()]
            yield new
        case ast.BinOp(op=op) if type(op) in OPERATIONS:
            new = copy.deepcopy(node)
            new.op = OPERATIONS[type(op)]()
            yield new
        case ast.BoolOp(op=op):
            new = copy.deepcopy(node)
            new.op = ast.And() if isinstance(op, ast.Or) else ast.Or()
            yield new
        case ast.UnaryOp(op=ast.USub() | ast.Not(), operand=x):
            yield copy.deepcopy(x)
        case ast.IfExp(test=c, body=x, orelse=y):
            yield ast.IfExp(c, copy.deepcopy(y), copy.deepcopy(x))
        case ast.Call(func=ast.Name(id="abs"), args=[x]):
            yield copy.deepcopy(x)
        case ast.Call(func=ast.Name(id="max"), args=[_, x]):
            yield copy.deepcopy(x)
        case ast.Constant(value=bool(v)):
            yield ast.Constant(not v)
        case ast.Constant(value=int(v)):
            yield ast.Constant(v + 1)
        case ast.Constant(value=str(v)):
            yield ast.Constant(v[1:])
        case ast.Constant(value=bytes(v)) if v:
            yield ast.Constant(v[:-1] + bytes([v[-1] ^ 1]))
        case ast.Assign(targets=[ast.Subscript(), *_]) | ast.AugAssign() | ast.Expr(value=ast.Call()):
            yield ast.copy_location(ast.Assign([ast.Name("_")], ast.Constant(0)), node)


def read_here(tree: ast.Module) -> Iterator[tuple[str, ast.AST]]:
    """What is rewritten in Lean: the functions, and the size that the class `Num` calculates."""
    for f in tree.body:
        if isinstance(f, ast.FunctionDef) and f.name in {*FUNCTIONS, *FACTORIES}:
            yield f.name, f
        if isinstance(f, ast.ClassDef) and f.name == "Num":
            yield "Num", next(n for n in ast.walk(f) if isinstance(n, ast.Assign) and ast.unparse(n.targets[0]) == "self.size")


def mutants(tree: ast.Module, only: str) -> Iterator[tuple[str, str]]:
    for name, f in read_here(tree):
        if only not in name:
            continue
        skipped = {
            id(x)
            for n in ast.walk(f)
            if isinstance(n, ast.Raise) or isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant) or ast.unparse(n) == LEFT_OUT.get(name)
            for x in ast.walk(n)
        }
        for parent in list(ast.walk(f)):
            for field, value in list(ast.iter_fields(parent)):
                for i, node in enumerate(value if isinstance(value, list) else [value]):
                    if not isinstance(node, ast.AST) or id(node) in skipped:
                        continue
                    for new in changes(node):
                        if isinstance(value, list):
                            value[i] = new
                        else:
                            setattr(parent, field, new)
                        yield f"{name}, line {getattr(node, 'lineno', '?')}: {ast.unparse(node)}  ->  {ast.unparse(new)}", ast.unparse(tree)
                        if isinstance(value, list):
                            value[i] = node
                        else:
                            setattr(parent, field, node)


def refused(source: str) -> str:
    """Who refuses the library with this error: the reader, Lean, or nobody."""
    try:
        text = python_library.written(source)
    except python_library.Unknown:
        return "reader"
    with tempfile.TemporaryDirectory() as folder:
        own = Path(folder, "Library")
        own.mkdir()
        (own / "Python.lean").write_text(text, "utf-8")
        shutil.copy(LEAN / "lean-toolchain", folder)  # elan reads there which Lean to start
        for name in PROOF:
            (own / f"{name}.lean").write_bytes((LEAN / "Library" / f"{name}.lean").read_bytes())
        built = LEAN / ".lake/build/lib/lean"
        (own / "Semantics.olean").symlink_to(built / "Library/Semantics.olean")
        for other in built.iterdir():
            if not other.name.startswith("Library"):
                Path(folder, other.name).symlink_to(other)
        for name in ("Python", *PROOF):
            command = ["lean", "-o", f"Library/{name}.olean", f"Library/{name}.lean"]
            if subprocess.run(command, cwd=folder, env=os.environ | {"LEAN_PATH": folder}, capture_output=True, text=True).returncode:
                return "Lean"
    return ""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--only", default="")
    options = parser.parse_args()
    source = python_library.SOURCE.read_text("utf-8")
    if refused(source):
        print("The library is refused without any error: build and prove it first.")
        return 1
    planted = list(mutants(ast.parse(source), options.only))
    with concurrent.futures.ThreadPoolExecutor(options.jobs) as pool:
        found = []
        for (what, _), who in zip(planted, pool.map(lambda m: refused(m[1]), planted), strict=True):
            found.append(who)
            if not who:
                print("ACCEPTED", what, flush=True)
    print(f"{len(planted)} errors, {found.count('Lean')} refused by Lean, {found.count('reader')} by the reader, {found.count('')} accepted")
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""Writes in Lean the calculations of runtimes/python/cobolrt.py, read from its source: lean/Library/Python.lean.

uv run python checks/python_library.py [--check]

--check: only says whether the file is up to date. lean/Library/Correct.lean proves that these functions are those of the
model. TRUSTED: this reader, and lean/Library/Semantics.lean, which says what the few Python operations used here do. What
the reader does not know stops it: nothing is guessed."""

import argparse
import ast
import sys
from pathlib import Path

from python_bytes import TABLES, tables
from python_closures import FACTORIES, Closures
from python_expressions import CONSTANTS, FUNCTIONS, INT, STR, Unknown
from python_statements import Reader

SOURCE = Path(__file__).parents[1] / "runtimes" / "python" / "cobolrt.py"
TARGET = Path(__file__).parents[1] / "lean" / "Library" / "Python.lean"

#: the constants of the one of `div`
SHORTCUT = ["_CUT = decimal.Context(prec=200, rounding=decimal.ROUND_DOWN)", "_UNIT = Decimal(1).scaleb(-QUOTIENT_DECIMALS)"]


#: the general ways in and out of a numeric field, which the theorems on the faster ones speak of
GENERAL = {
    "_put": "self._mem[off:off + k.size] = _put_num(k, _kept(k, n, s, mode))",
    "_load": """v = _get_num(k, self._mem[off:off + k.size])
if mode == 'value':
    return Decimal(v).scaleb(-k.scale) if k.scale else v""",
}


class Size(Reader):
    """The bytes of a PICTURE, which `Num` calculates."""

    def signature(self, name: str) -> tuple[list[str], str]:
        return [INT, STR], INT


def size_of(tree: ast.Module) -> str:
    """`self.size` of the class `Num`, as a function of the digits and of the usage."""
    (number,) = (n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "Num")
    match number.body:
        case [ast.Expr(), ast.FunctionDef(name="__init__", body=[others, ast.Assign(targets=[target], value=value)]) as f] if (
            ast.unparse(f.args) == "self, digits, scale=0, signed=False, usage='disp'"
            and ast.unparse(others) == "self.digits, self.scale, self.signed, self.usage = (digits, scale, signed, usage)"
            and ast.unparse(target) == "self.size"
        ):
            made = ast.parse("def _size(digits, usage): pass").body[0]
            made.body = [ast.copy_location(ast.Return(value), value)]
            return Size("_size", made).lean()
    raise Unknown("the class Num")


def assigned(plain: list[ast.Assign], name: str) -> list[ast.expr]:
    """What the file gives to this name."""
    found = []
    for n in plain:
        for t in n.targets:
            if isinstance(t, ast.Tuple) and isinstance(n.value, ast.Tuple) and len(t.elts) == len(n.value.elts):
                pairs = list(zip(t.elts, n.value.elts, strict=True))
            else:
                pairs = [(t, n.value)]
            found += [v for x, v in pairs if any(isinstance(y, ast.Name) and y.id == name for y in ast.walk(x))]
    return found


def check_the_general_ways(tree: ast.Module) -> None:
    (storage,) = (n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "Storage")
    for name, text in GENERAL.items():
        found = [n for n in storage.body if isinstance(n, ast.FunctionDef) and n.name == name]
        if len(found) != 1 or text not in ast.unparse(ast.Module(found[0].body, [])):
            raise Unknown(f"Storage.{name} does not read or write a number as the proof says")


def check_the_names(tree: ast.Module, plain: list[ast.Assign]) -> None:
    """A name given twice would not be the one read here."""
    functions = [n.name for n in tree.body if isinstance(n, ast.FunctionDef)]
    if len(set(functions)) != len(functions):
        raise Unknown("two functions of the same name")
    kept = {*FUNCTIONS, *FACTORIES, "_num", "_dec"}
    for n in ast.walk(tree):
        if isinstance(n, ast.Global) and (kept | {*CONSTANTS, *TABLES}) & set(n.names):
            raise Unknown(f"line {n.lineno}: a name of the library changes")
    for n in plain:
        if any(isinstance(x, ast.Name) and x.id in kept for t in n.targets for x in ast.walk(t)):
            raise Unknown(f"line {n.lineno}: a function of the library is replaced")
    texts = [ast.unparse(n) for n in plain]
    for line in SHORTCUT:
        if texts.count(line) != 1:
            raise Unknown(f"the constant of the shortcut has changed: {line}")


def constants(plain: list[ast.Assign]) -> list[str]:
    """The numbers and the tables that the functions use."""
    parts = []
    for name in CONSTANTS:
        values = assigned(plain, name)
        if len(values) != 1 or not isinstance(values[0], ast.Constant) or type(values[0].value) is not int:
            raise Unknown(f"the constant {name}")
        parts.append(f"def {name} : Int := {values[0].value}\n")
    known = tables()
    for name, (text, kind) in TABLES.items():
        if [ast.unparse(v) for v in assigned(plain, name)] != [text]:
            raise Unknown(f"the constant {name}")
        value = known[name]
        parts.append(f"def {name.lstrip('_')} : {kind} := {list(value.items()) if isinstance(value, dict) else list(value)}\n")
    return parts


def written(source: str) -> str:
    """The Lean text of the functions of the library."""
    tree = ast.parse(source)
    plain = [n for n in tree.body if isinstance(n, ast.Assign)]
    check_the_names(tree, plain)
    check_the_general_ways(tree)
    parts = [
        "import Library.Semantics\n",
        "/-! The calculations of runtimes/python/cobolrt.py. Written by checks/python_library.py: do not change it by hand. -/\n",
        "set_option linter.unusedVariables false\n",
        "namespace Library\n",
        *constants(plain),
        size_of(tree),
    ]
    functions = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}
    for name in [*FUNCTIONS, *FACTORIES]:
        if name not in functions or functions[name].decorator_list:
            raise Unknown(f"the function {name}")
        parts.append((Closures if name in FACTORIES else Reader)(name, functions[name]).lean())
    parts.append("end Library\n")
    return "\n".join(parts)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true")
    options = parser.parse_args()
    try:
        text = written(SOURCE.read_text("utf-8"))
    except Unknown as why:
        print(f"Not read. {why}")
        return 1
    if options.check:
        same = TARGET.exists() and TARGET.read_text("utf-8") == text
        print("lean/Library/Python.lean is up to date." if same else "lean/Library/Python.lean is not that of cobolrt.py: run checks/python_library.py")
        return not same
    TARGET.write_bytes(text.encode())
    print(f"{len(FUNCTIONS) + len(FACTORIES)} functions written in {TARGET}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

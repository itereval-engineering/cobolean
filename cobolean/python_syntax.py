"""The syntax tree of a Python text, limited to the forms that the readers of the proofs know. TRUSTED.

A reader looks for what it expects in the tree. What it does not look at, such as the default value of a parameter, would run
without being in the Lean term. Here each part of the tree that no reader expects is an error, wherever it is."""

from __future__ import annotations

import ast
import re
from typing import Any

#: the parts of each node that a reader looks at. A node that is not here is refused, and a part that is not here must be empty
READ = {
    kind: set(parts.split())
    for kind, parts in {
        ast.Module: "body",
        ast.FunctionDef: "name args body",
        ast.arguments: "args",
        ast.arg: "arg",
        ast.ImportFrom: "module names",
        ast.alias: "name",
        ast.Assign: "targets value",
        ast.Expr: "value",
        ast.If: "test body orelse",
        ast.While: "test body",
        ast.For: "target iter body",
        ast.Try: "body handlers orelse",
        ast.ExceptHandler: "type body",
        ast.Raise: "exc",
        ast.Return: "",
        ast.Break: "",
        ast.Continue: "",
        ast.Pass: "",
        ast.Attribute: "value attr ctx",
        ast.Subscript: "value slice ctx",
        ast.Name: "id ctx",
        ast.List: "elts ctx",
        ast.Tuple: "elts ctx",
        ast.Dict: "keys values",
        ast.Constant: "value",
        ast.Call: "func args keywords",
        ast.keyword: "arg value",
        ast.UnaryOp: "op operand",
        ast.BinOp: "op left right",
        ast.BoolOp: "op values",
        ast.Compare: "left ops comparators",
        ast.GeneratorExp: "elt generators",
        ast.comprehension: "target iter",
    }.items()
}
SIGNS = (ast.expr_context, ast.boolop, ast.operator, ast.unaryop, ast.cmpop)  # they have no part
#: the names that Cobolean writes for the fields and the paragraphs: none hides a class, a constant or an exception that a reader names
NAME = re.compile(r"[a-z][a-z0-9_]*")
#: Python would decode the file otherwise than the reader (PEP 263)
ENCODING = re.compile(r"[ \t\f]*#.*?coding[:=]")


class Bad(Exception):
    """The text is not one that Cobolean writes."""


def need(ok: object, node: ast.AST, msg: str = "unexpected Python") -> None:
    if not ok:
        raise Bad(f"line {getattr(node, 'lineno', '?')}: {msg}: {ast.dump(node)[:120]}")


def parsed(text: str) -> ast.Module:
    """The tree of a text, or an error if a part of it is not read."""
    if any(ENCODING.match(line) for line in text.split("\n", 2)[:2]):
        raise Bad("line 1: the text names its encoding")
    tree = ast.parse(text)
    for node in ast.walk(tree):
        if isinstance(node, SIGNS):
            continue
        read = READ.get(type(node))
        if read is None:
            raise Bad(f"line {getattr(node, 'lineno', '?')}: unexpected Python: {ast.dump(node)[:120]}")
        for part, value in ast.iter_fields(node):
            need(part in read or not value, node, f"unexpected Python ({part})")
    return tree


def alone(e: ast.Assign | ast.ImportFrom, module: str = "") -> bool:
    """One target, or `from module import *`."""
    return len(e.targets) == 1 if isinstance(e, ast.Assign) else e.module == module and [a.name for a in e.names] == ["*"]


def several(e: ast.expr) -> list[Any]:
    """The elements of a list: those of a set have no order."""
    need(isinstance(e, ast.List), e, "list expected")
    return e.elts  # ty: ignore[missing-attribute]

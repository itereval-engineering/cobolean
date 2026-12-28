"""`A = (B OR C)`: a relational operator before a parenthesis holds for each object inside. TRUSTED, like the parser."""

from __future__ import annotations

from typing import TYPE_CHECKING

from cobolean.source import Unsupported

if TYPE_CHECKING:
    from cobolean.parser.conditions import ConditionParser


def several_objects(p: ConditionParser) -> bool:
    """Whether AND or OR stands inside the parenthesis that opens here."""
    depth, k = 0, 0
    while p.peek(k) is not None:
        depth += {"(": 1, ")": -1}.get(p.up(k), 0)
        if not depth:
            return False
        if p.up(k) in ("AND", "OR"):
            return True
        k += 1
    return False


def related(p: ConditionParser, subject: tuple, op: str, line: int) -> tuple:
    """The relation of a subject with what follows the operator. IBM allows neither another relation nor NOT inside: refused."""
    if not p.at("(") or not several_objects(p):
        return p.compare(subject, op, p.cvalue(), line)

    def one() -> tuple:
        if p.at("NOT", "(") or p.relop_ahead():
            raise Unsupported("condition", p.line, "more than objects between the parentheses")
        return p.compare(subject, op, p.cvalue(), line)

    def together() -> tuple:
        c = one()
        while p.opt("AND"):
            c = ("and", c, one())
        return c

    p.need("(")
    c = together()
    while p.opt("OR"):
        c = ("or", c, together())
    p.need(")")
    return c

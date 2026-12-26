"""What a CALL can reach: the names that a field may hold, and the arguments that CICS adds."""

from __future__ import annotations

import re
from collections.abc import Callable

from cobolean.parser.model import Item
from cobolean.parser.trees import flat, refers, walk_stmts
from cobolean.parser.whole_parser import Parser
from cobolean.source import Tok, Unsupported


def same_translator(q: Parser, called: Parser | None, arguments: list[tuple], line: int) -> None:
    """The translator of CICS puts DFHEIBLK and DFHCOMMAREA before the arguments of a program: the CALL must give them."""
    if called is None:
        return
    area = q.area(arguments[0]) if arguments else None
    given = area is not None and area[0].cob == "DFHEIBLK"
    if called.in_cics and not (given and len(arguments) > 1):
        raise Unsupported("CALL of a CICS program without DFHEIBLK and DFHCOMMAREA", line, called.unit)
    if given and not called.in_cics and called.p.using[:1] != ["DFHEIBLK"]:  # was it translated for CICS or not?
        raise Unsupported("CALL with DFHEIBLK of a program without EXEC CICS", line, called.unit)


def around(q: Parser, name: str) -> tuple[Item, set[str]]:
    """The field, with its own name and those of the groups that hold it."""
    it = next(x for x in q.p.all if x.name == name)
    return it, {name, *(x.name for x in it.chain())}


def given_to_a_program(q: Parser, it: Item) -> bool:
    """A CALL receives a field of the same record: the program called may write there."""
    record = [it, *it.chain()][-1]
    return any(a and a[0] is record for _, _, b in q.p.paras for s in walk_stmts(b) if s[0] == "callref" for a in map(q.area, s[2]))


def stored(q: Parser, name: str) -> list[tuple] | None:
    """What the program moves to this field; None if something else may change it, under this name or another one."""
    it, names = around(q, name)
    if any(x.redefines in names or x.redefines and x.name in names for x in q.p.all) or given_to_a_program(q, it):
        return None
    moved = []
    for s in [s for _, _, b in q.p.paras for s in walk_stmts(b)]:
        if s[0] == "assign" and s[2] == name:
            moved.append(s[4])
        elif s[0] in ("assign", "try") and s[2] in names or any(refers(x, n) for x in s for n in names):
            return None
    return moved


def may_change(q: Parser, name: str) -> bool:
    """Whether this field may hold something else than its VALUE when a CALL reads it."""
    return stored(q, name) != []


def programs_named(text: list[Tok], siblings: list[tuple], chain: list[str], find: Callable | None) -> list[str]:
    """The literals of this source that are the name of a program."""
    names = []
    for t in text:
        n = t.text.rstrip()
        if (
            t.kind == "str"
            and re.fullmatch(r"[\w$-]{1,30}", n)
            and n not in names
            and n.upper() not in chain
            and (any(u[0] == n.upper() for u in siblings) or find and find(n.upper()))
        ):
            names.append(n)
    return names


def computed_calls(q: Parser, seg: list[Tok], siblings: list[tuple], chain: list[str], find: Callable | None) -> None:
    """CALL of a name held in a field: a choice between the programs whose name is a literal of the source.
    A field that is never modified keeps its VALUE."""
    held = {name: values_held(q, name) for name in {s[4][2] for _, _, b in q.p.paras for s in walk_stmts(b) if s[0] == "callref" and s[4]}}
    names = programs_named(seg, siblings, chain, find)
    elsewhere = [n for n in programs_named([t for u in siblings for t in u[1]], siblings, chain, find) if n not in names]

    def go(s):
        if s[0] == "cancelheld":
            return cancel(q, s, names)
        if s[0] != "callref" or not s[4] or s[1] and not may_change(q, s[4][2]):
            return None
        values = held[s[4][2]]
        others = elsewhere if values is None and given_to_a_program(q, around(q, s[4][2])[0]) else []
        possible = [n for n in names + others if values is None or n in values]  # none: no program of the repository can be the one, the run stops there
        inner = [flat(x, go) for x in s[6:8]]
        r = [("eff", "call_unknown", ())]
        for n in reversed(possible):
            r = [("if", ("cmp", "eq", ("prim", "compare", (s[4], ("str", n))), ("num", 0, 0)), [("callref", n, *s[2:4], None, s[5], *inner, *s[8:])], r)]
        return r

    q.p.paras = [(n, c, flat(b, go)) for n, c, b in q.p.paras]


def cancel(q: Parser, s: tuple, names: list[str]) -> list[tuple]:
    """CANCEL of a name held in a field: only when all the names that it may hold are known. CANCEL of spaces or LOW-VALUE does nothing."""
    _, field, line = s
    values = values_held(q, field[2])
    if values is None or any(n.upper() not in {x.upper() for x in names} for n in values if n.strip("\0")):
        q.p.issue(Unsupported("CANCEL variable", line))
        return []
    return [("if", ("cmp", "eq", ("prim", "compare", (field, ("str", n))), ("num", 0, 0)), [("cancelref", n, line)], []) for n in names if n in values]


def values_held(q: Parser, name: str) -> set[str] | None:
    """The texts that this field may hold at any time, when only MOVE of a constant modifies it; None if we cannot say."""
    it, _ = around(q, name)
    record, moved = [it, *it.chain()][-1], stored(q, name)
    if moved is None or it.section != "WORKING-STORAGE" or it.dims() or getattr(record, "external", False) or any(x.value for x in it.chain()):
        return None
    texts = [*([it.value] if it.value else []), *moved]
    if any(e[0] not in ("str", "fill") for e in texts):
        return None
    return {(e[1] * it.size if e[0] == "fill" else e[1])[: it.size].rstrip() for e in texts}

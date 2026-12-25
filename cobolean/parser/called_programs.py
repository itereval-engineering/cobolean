"""What a program knows of the programs that it calls or cancels."""

from __future__ import annotations

from collections.abc import Callable

from cobolean.parser.model import Program
from cobolean.parser.trees import flat, walk_stmts
from cobolean.parser.whole_parser import Parser
from cobolean.source import Tok, Unsupported


def visible(called: tuple[str, list[Tok], str], caller: str, siblings: list[tuple[str, list[Tok], str]]) -> bool:
    """A contained program is known to the program that contains it and, if it is COMMON, to the others that this one contains."""
    _, source, outer = called
    if outer in ("", caller):
        return True
    start = next(i for i, t in enumerate(source) if t.text == "PROGRAM-ID")
    around = {name: container for name, _, container in siblings}
    while caller and caller != outer:
        caller = around.get(caller, "")
    return bool(caller) and "COMMON" in [t.text for t in source[start + 2 : start + 6]]


def misses(q: Parser) -> bool:
    """`q`, or a program that it calls, goes on after the CALL of a program that is not there."""
    absent = {name for name, c in q.calls.items() if c is None}
    if any(s[0] == "callref" and s[8] and s[1].strip().upper() in absent for _, _, b in q.p.paras for s in walk_stmts(b)):
        return True
    return any(c is not None and misses(c) for c in q.calls.values())


def containers(q: Parser, order: list[Parser]) -> list[str]:
    outer, r = {d.unit: d.outer for d in order}, []
    name = q.outer
    while name:
        r.append(name)
        name = outer.get(name, "")
    return r


def resets_others(q: Parser, order: list[Parser]) -> bool:
    """GnuCOBOL 3.1.2 also resets the programs that come after `q` in the source and that more programs contain."""
    depth = len(containers(q, order))
    return any(d.t[0].line > q.t[0].line and len(around) > depth and q.unit not in around for d in order for around in [containers(d, order)])


def sleep_code(q: Parser) -> None:
    """C$SLEEP and the like are programs: they leave 0 in RETURN-CODE."""
    zero = ("assign", "move", q.rc().name, (), ("num", 0, 0))
    q.p.paras = [(n, c, flat(b, lambda s: [s, zero] if s[:2] == ("eff", "sleep") else None)) for n, c, b in q.p.paras]


def recursive(q: Parser) -> bool:
    start = next((i for i, t in enumerate(q.t) if t.text == "PROGRAM-ID"), 0)
    return "RECURSIVE" in [t.text for t in q.t[start + 2 : start + 6]]


def cancel(written: str, q: Parser, order: list[Parser], p: Program, line: int) -> list[tuple]:
    """CANCEL in `q`: the program and those that it contains get their initial values back."""
    main, r, names = order[0], [], {written.strip().upper()}
    for c in order:  # the contained programs come after their container
        if not (c.unit in names or c.outer in names):
            continue
        names.add(c.unit)
        if c.unit == written.strip().upper() and c.outer not in ("", q.unit):  # GnuCOBOL may not find it
            p.issue(Unsupported("CANCEL of a contained program from outside", line))
        elif resets_others(c, order):
            p.issue(Unsupported("CANCEL of a contained program", line))
        elif c is main or reaches(c, q):
            p.issue(Unsupported("CANCEL of a program that may be running", line))
        elif recursive(c) and recursive(q):  # after some calls, GnuCOBOL does not reset it any more
            p.issue(Unsupported("CANCEL between two RECURSIVE programs", line))
        elif any(x.get("used") for x in c.p.files.values()):
            p.issue(Unsupported("CANCEL of a program with files", line))
        else:
            r += reset(c, lambda x: True)
    return r


def reaches(q: Parser, wanted: Parser) -> bool:
    """`q` is the program wanted, or calls it, even through others."""
    return q is wanted or any(c is not None and reaches(c, wanted) for c in q.calls.values())


def reset(q: Parser, want: Callable) -> list:
    """Back to the initial values, for the items of `q` that `want` selects."""
    records = {id(f["rec"]) for f in q.p.files.values()}
    tops = [
        x
        for x in q.p.items
        if x.parent is None and not x.redefines and x.section != "LINKAGE" and not getattr(x, "external", False) and id(x) not in records and want(x)
    ]
    return [("eff", "reset", tuple(("str", x.name) for x in tops))] if tops else []

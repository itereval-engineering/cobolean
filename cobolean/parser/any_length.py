"""PIC X ANY LENGTH, a parameter that has the size of its argument; and the arguments that are a part of a field.

The program called works on a copy of the argument, in a field as large as the largest argument of all the calls, and a
second field holds the size of the present one. The argument gets the bytes back after the call: nothing else can see it
in the meantime, for the arguments of such a call must not share bytes."""

from __future__ import annotations

from typing import TYPE_CHECKING

from cobolean.parser.model import Item
from cobolean.parser.state import ParserState
from cobolean.parser.trees import all_loads, walk_stmts
from cobolean.source import Tok, Unsupported

if TYPE_CHECKING:
    from cobolean.parser.whole_parser import Parser

#: the size of the copy until all the calls are known
UNKNOWN = 1 << 30


class AnyLengthParser(ParserState):
    """The fields ANY LENGTH of the program being read."""

    def present_length(self, it: Item) -> Item:
        """The field that holds the size of the argument."""
        return self.hidden(it.cob + "-length", ("num", 9, 0, True, "comp5"), ("num", 0, 0))

    def any_length(self, it: Item) -> bool:
        """Reads LENGTH after ANY, for a parameter. False when the clause is not one that the program can have."""
        if self.ibm or it.section != "LINKAGE" or not self.opt("LENGTH"):
            return False
        it.length_field = self.present_length(it)
        return True

    def linkage_record(self, it: Item, pic: Tok | None) -> None:
        """Checks a record of the LINKAGE SECTION, once its clauses are read."""
        if it.section == "LINKAGE" and it.redefines and it.parent is None:
            raise Unsupported("LINKAGE REDEFINES", it.line)
        if it.length_field:
            if pic is None or pic.text not in ("X", "X(1)") or it.just or it.value or it.occurs or it.redefines:
                raise Unsupported("ANY LENGTH form", it.line)
            it.kind, it.size = ("text", UNKNOWN), UNKNOWN

    def part_received(self, it: Item, part: tuple | None) -> tuple:
        """What a reference means: the part that the argument fills, or a part of it."""
        size = ("load", "value", it.length_field.name, ())  # ty: ignore[missing-union-attribute]
        if part is None:
            return ("num", 1, 0), size
        start, length = part
        if length is None:
            length = self.rest(size, start)
        received = ("prim", "part", (("load", "text", it.name, ()), ("num", 1, 0), size))
        return start, ("prim", "length", (("prim", "part", (received, start, length)),))  # stops when the part leaves the argument


def parameter(c: Parser, name: str, line: int) -> Item:
    """The record that receives an argument."""
    found = [x for x in c.p.by.get(name, []) if x.section == "LINKAGE" and x.parent is None]
    if len(found) != 1:
        raise Unsupported("USING of a non-LINKAGE item", line)
    return found[0]


def bindings(q: Parser, c: Parser, given: list[tuple], line: int) -> tuple[list[tuple], list[tuple], list[tuple]]:
    """The statements that give the program `c` its arguments: before its initial values are set, after, and after the call."""
    items = [parameter(c, n, line) for n in c.p.using]
    pairs = list(zip(items, [*given, *[None] * (len(items) - len(given))], strict=False))
    if any(x.length_field or loc and loc[0] != "load" for x, loc in pairs):
        separate(q, given, line)
    first, before, after = [], [], []
    for it, loc in pairs:
        if it.length_field:
            if loc is None:
                raise Unsupported("CALL with fewer arguments", line)
            copies = copied(q, c, it, loc, line)
            before += copies[0]
            after += copies[1]
        elif loc is None:  # no address: the program stops if it uses the item
            first.append(("eff", "unbind", (("str", it.name),)))
        elif loc[0] != "load" and q.ibm:
            raise Unsupported("CALL argument", line)
        elif loc[0] != "load":
            first.append(piece(q, it, loc, after))
            first.append(("eff", "bind", (("str", it.name), ("load", "ref", first[-1][2], ()))))
        else:
            first.append(("eff", "bind", (("str", it.name), loc)))
    return first, before, after


def separate(q: Parser, given: list[tuple], line: int) -> None:
    """Refuses arguments that share bytes, or whose place depends on a field that the program called may change."""
    areas = [a for a in map(q.area, given) if a]
    if any(q.overlap(a, b) for k, a in enumerate(areas) for b in areas[:k]):
        raise Unsupported("CALL with arguments that overlap", line)
    roots = {id(a[0]) for a in areas}
    for x in given:
        inner = x[3] if x[0] == "load" else (x[2][0][3], *x[2][1:]) if x[:2] == ("prim", "part") else ()
        if any(a and id(a[0]) in roots for a in map(q.area, all_loads(inner))):
            raise Unsupported("CALL with an argument placed by another", line)


def piece(q: Parser, it: Item, loc: tuple, after: list[tuple]) -> tuple:
    """The copy of a part of a field, or of the value of a function, for the record `it`: as many bytes as it reads."""
    one, size = ("num", 1, 0), ("num", it.size, 0)
    copy = q.hidden("argument", ("text", it.size))
    if loc[0] == "content":
        return ("assign", "raw", copy.name, (), ("prim", "part", (loc[1], one, size)))
    held, start, _ = loc[2]
    after.append(("assign", "raw", held[2], held[3], ("prim", "overlay", (held, start, size, ("load", "text", copy.name, ())))))
    return ("assign", "raw", copy.name, (), ("prim", "part", (held, start, size)))


def copied(q: Parser, c: Parser, it: Item, loc: tuple, line: int) -> tuple[list[tuple], list[tuple]]:
    """The copy of an argument to a field ANY LENGTH, and back."""
    whole, one = ("load", "text", it.name, ()), ("num", 1, 0)
    if loc[0] == "content":
        text, size, largest = loc[1], ("prim", "length", (loc[1],)), largest_text(q, loc[1])
    elif loc[0] == "load":
        source = q.by_name()[loc[2]]
        text, size, largest = ("load", "text", *loc[2:]), q.present_size(source, line), source
    else:
        text, size, largest = loc, loc[2][2], q.by_name()[loc[2][0][2]]
    if largest is None:
        raise Unsupported("CALL argument", line)
    q.app.received.append((it, largest))
    length = it.length_field.name  # ty: ignore[missing-union-attribute]
    before = [("assign", "move", length, (), size), ("assign", "raw", it.name, (), text)]
    if loc[0] == "content" or not changed(c, it.name):
        return before, []
    back = ("prim", "part", (whole, one, size))
    if loc[0] == "load":
        return before, [("assign", "raw", loc[2], loc[3], back)]
    held, start, _ = loc[2]
    return before, [("assign", "raw", held[2], held[3], ("prim", "overlay", (held, start, size, back)))]


def largest_text(q: Parser, e: tuple) -> Item | None:
    """The field whose size a text never passes, if it is a part of one."""
    while e[:2] in (("prim", "part"), ("prim", "trim"), ("prim", "trim_left"), ("prim", "trim_right"), ("prim", "upper"), ("prim", "lower")):
        e = e[2][0]
    return q.by_name().get(e[2]) if e[0] == "load" else None


def changed(c: Parser, name: str) -> bool:
    """Whether the program called may write in this field, itself or through a call."""

    def written(x: object) -> bool:
        if not isinstance(x, (tuple, list)):
            return False
        return tuple(x[:3]) == ("load", "ref", name) or any(map(written, x))

    return any(
        s[0] in ("assign", "try") and s[2] == name or s[0] == "callref" and refers_to(s[2], name) or written(s) for _, _, b in c.p.paras for s in walk_stmts(b)
    )


def refers_to(x: object, name: str) -> bool:
    return x == name or isinstance(x, (tuple, list)) and any(refers_to(y, name) for y in x)


def give_storage(main: Parser, order: list[Parser]) -> None:
    """The size of each copy, once all the calls are read. In the main program, nothing gives the field an address."""
    called = {id(x): x for q in order if q is not main for x in q.p.items if x.length_field}
    alone = [x for x in main.p.items if x.length_field and id(x) not in called]
    for it in (*called.values(), *alone):
        it.size = 1
    for _ in called:  # an argument may itself be a field ANY LENGTH
        for it, source in main.app.received:
            it.size = max(it.size, source.size)
    for it in (*called.values(), *alone):
        it.kind = ("text", it.size)
    for it in called.values():
        it.section = "ARGUMENT"
    for it in alone:
        it.length_field.section = "LINKAGE"  # ty: ignore[invalid-assignment]

"""What can only be refused once the whole program is known."""

from __future__ import annotations

import re
from collections.abc import Iterator

from cobolean.parser.floats import check_floats, with_exponent
from cobolean.parser.held_decimals import check_held_decimals
from cobolean.parser.model import NATIVE, Program, descendants
from cobolean.parser.raw_numbers import write_raw
from cobolean.source import Tok, Unsupported

CALCULATIONS = {"add", "sub", "mul", "div", "pow", "cmp"}


def operands(e) -> Iterator[tuple]:
    """The fields and numbers of a calculation, without what is inside their subscripts."""
    if isinstance(e, tuple | list):
        if e and e[0] in ("num", "load"):
            yield tuple(e)
        else:
            for x in e:
                yield from operands(x)


def calculations(tree) -> Iterator[list[tuple]]:
    """The operands of each calculation, comparison and assignment under `tree`."""
    if not isinstance(tree, tuple | list) or not tree:
        return
    if tree[0] in ("assign", "try"):
        plain = tree[4][0] == "num" or tree[1] != "raw" and any(x[0] == "load" and x[1] == "text" for x in operands(tree[4]))
        target = [("load", "value", tree[2], ())] if plain else []
        yield [*target, *operands(tree[4])]
    elif tree[:2] == ("prim", "is_numeric_field"):
        yield [("num", 1, 1), *operands(tree[2])]  # always false for an index
    elif isinstance(tree[0], str) and tree[0] in CALCULATIONS:
        yield list(operands(tree))
    for x in tree:
        yield from calculations(x)


def drops_the_point(tree, indexes: set[str], decimals: set[str]) -> bool:
    """MOVE A TO RETURN-CODE gives 95 when A is 9.5 in binary; ADD, SET... are wrong too. The comparison of a
    calculation on the index with the field is right."""
    if not isinstance(tree, tuple | list) or not tree:
        return False
    if tree[0] in ("assign", "try") and tree[2] in indexes:
        if any(x[0] == "load" and x[2] in decimals for x in operands(tree[4])):
            return True
    if tree[0] == "cmp":
        for a, b in (tree[2:4], tree[3:1:-1]):
            if a[0] == "load" and a[2] in indexes and any(x[0] == "load" and x[2] in decimals for x in operands(b)):
                return True
    return any(drops_the_point(x, indexes, decimals) for x in tree)


def wrong_in_binary(tree, indexes: set[str], unsigned: set[str]) -> bool:
    """SUBTRACT index FROM an unsigned COMP-5 field may give a number below zero, that GnuCOBOL wraps; DIVIDE RETURN-CODE INTO
    RETURN-CODE gives 1 for zero."""
    if not isinstance(tree, tuple | list) or not tree:
        return False
    if tree[0] == "assign" and tree[4][0] in ("add", "sub", "div") or tree[0] == "try" and tree[4][0] == "div":
        op, *found = tree[4]
        if op == "div" and tree[2] in indexes and found[0] == found[1]:
            return True
        if op != "div" and tree[2] in unsigned and any(x[0] == "load" and x[2] in indexes for x in found):
            return True
    return any(wrong_in_binary(x, indexes, unsigned) for x in tree)


def mentions(tree, names: set[str]) -> bool:
    """One of these fields is read, written or passed under `tree`."""
    return tree in names if isinstance(tree, str) else isinstance(tree, tuple | list) and any(mentions(x, names) for x in tree)


def changes(tree, name: str, own: list[tuple]) -> bool:
    """The program stores in this field something else than the values `own`, or lends it to a statement that may."""
    if not isinstance(tree, tuple | list) or not tree:
        return False
    if tree[0] in ("assign", "try") and tree[2] == name and tree[4] not in own or tree[:3] == ("load", "ref", name):
        return True
    return any(changes(x, name, own) for x in tree)


def sets_a_page_counter(p: Program) -> bool:
    """GnuCOBOL stops at the next WRITE after some values of LINAGE-COUNTER, and counts from the others."""
    counted = [f for f in p.files.values() if "page" in f]
    return any(changes(body, f["counter"].name, [("num", 1, 0), ("load", "value", f["next"].name, ())]) for f in counted for _, _, body in p.paras)


def idle_record(p: Program) -> str:
    """The first record that the program uses though no statement names its file: GnuCOBOL leaves binary zeros in it."""
    for f in p.files.values():
        for record in () if f.get("used") else f.get("recs") or ():
            if any(mentions(body, {x.name for x in [record, *descendants(record)]}) for _, _, body in p.paras):
                return record.cob
    return ""


def checked(p: Program) -> Program:
    """GnuCOBOL 3.1.2 drops the point of the literal or of the text: MOVE 1.9 TO RETURN-CODE gives 19."""
    if p.ibm:
        return p
    if record := idle_record(p):
        p.issue(Unsupported("record of a file that is never opened", 0, record))
        return p
    if sets_a_page_counter(p):
        p.issue(Unsupported("LINAGE-COUNTER changed by the program"))
        return p
    indexes = {x.name for x in [*p.items, *p.all] if x.kind[0] == "num" and x.kind[4] == "index"}
    unsigned = {x.name for x in p.all if x.kind[0] == "num" and x.kind[4] in NATIVE and not x.kind[3]}
    decimal_fields = {x.name for x in [*p.items, *p.all] if x.kind[0] == "num" and x.kind[2]}
    for _, _, body in p.paras:
        if drops_the_point(body, indexes, decimal_fields):
            p.issue(Unsupported("field with decimals and an index or RETURN-CODE"))
            return p
        if wrong_in_binary(body, indexes, unsigned):
            p.issue(Unsupported("calculation between an index and an unsigned COMP-5 field, or an index and itself"))
            return p
        for found in calculations(body):
            decimals = any(x[0] == "num" and x[2] or x[0] == "load" and x[1] == "text" for x in found)
            if decimals and any(x[0] == "load" and x[2] in indexes for x in found):
                p.issue(Unsupported("decimal literal or text with an index or RETURN-CODE"))
                return p
    return p


#: commands that take an area at its address, for the length that they give
GIVE_LENGTH = "LINK|XCTL|RETURN|START|READQ|RECEIVE|RETRIEVE|SEND|WRITEQ"


def whole(s, names) -> bool:
    """The statement uses the whole of a group whose size depends on an item, otherwise than by `extent`."""
    if s[0] == "try" and s[2] in names:
        return True
    if s[:2] == ("effif", "exchange") and re.match(rf"CICS (TASK|({GIVE_LENGTH}) .*\bF?LENGTH=|.*\bAREA=>)", s[2][0][1]):
        return False  # CICS receives the address, and the length goes with it
    if s[:2] == ("eff", "bind"):
        return False  # the program called receives the address, and the place of every occurrence is reserved
    if s[0] == "eff" and s[1] in ("inspect_replace_part", "inspect_convert_part"):
        s = (*s[:2], s[2][1:])  # the size follows the group

    def go(x):
        if isinstance(x, tuple) and x[:1] == ("prim",) and x[1] in ("part", "overlay") and x[2][0][0] == "load":
            return any(go(y) for y in x[2][1:])
        return isinstance(x, tuple) and (len(x) > 2 and x[0] == "load" and x[2] in names or any(go(y) for y in x))

    return any(go(x) for x in s)


def check_numbers(p: Program, words: list[Tok], ibm: bool) -> None:
    """The numbers that GnuCOBOL calculates in its own way."""
    if ibm:
        for t in words:
            if with_exponent(t):
                p.issue(Unsupported("COMP-1/COMP-2 in IBM mode", t.line, "floating-point literal"))
        return
    write_raw(p)
    check_floats(p)
    check_held_decimals(p)

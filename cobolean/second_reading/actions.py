"""What one statement does in the tree of the first reading: the fields it sets, the library it calls, where it goes."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass, field

from cobolean.parser.trees import mark_of
from cobolean.second_reading.agreement import same
from cobolean.second_reading.operands import ANY, Names
from cobolean.second_reading.tree import Tree

#: a number out of its picture, that the first reading stores to stop the program
IMPOSSIBLE = ("prim", "within", (("num", 10, 0), ("num", 1, 0)))


@dataclass(frozen=True)
class Store:
    """`where`: the field, with its subscripts and its part."""

    where: tuple
    value: tuple
    rounded: bool | None = False  # None: rounded with or without ROUNDED, as IBM does in floating point


@dataclass
class Actions:
    """`runs`: (function of the library, its arguments); `jumps`: (first paragraph, last one, "" for GO TO);
    `known`: the values of the fields that the first reading adds."""

    stores: list[Store] = field(default_factory=list)
    runs: list[tuple[str, tuple]] = field(default_factory=list)
    jumps: list[tuple[str, str]] = field(default_factory=list)
    calls: list[tuple] = field(default_factory=list)
    times: list[tuple] = field(default_factory=list)
    tests: list[tuple] = field(default_factory=list)
    others: list[str] = field(default_factory=list)
    codes: list[tuple] = field(default_factory=list)  # that STOP RUN gives to the system
    known: dict = field(default_factory=dict)


def replaced(e: tuple | None, known: dict) -> tuple | None:
    """The expression with the values that hidden fields keep."""
    if not isinstance(e, tuple):
        return e
    if e[:1] == ("field",) and e[1] in known and e[3] is None:
        return known[e[1]]
    return tuple(replaced(x, known) for x in e)


def own(made: list[tuple]) -> Iterator[tuple]:
    """The statements that the source statement gave, at any depth, without those of the source that are inside."""
    for s in made:
        yield s
        for x in s:
            if isinstance(x, list):
                yield from own([y for y in x if mark_of(y) is None and isinstance(y[0], str)])


def actions(tree: Tree, made: list[tuple], names: Names) -> Actions:
    """The values of the fields that the first reading adds, which have no name in the source, are put in their place."""
    found = Actions()
    known = found.known
    rounded = set()

    def read(e: tuple) -> tuple:
        return replaced(tree.operand(e), known) or ANY

    for s in own(made):
        kind = s[0]
        if kind in ("assign", "try"):
            where = ("field", tree.keys.get(s[2], s[2]), tuple(map(read, s[3])), None)
            store = stored(where, read(s[4]), True if s[4][0] == "load" and s[4][2] in rounded else is_rounded(s))
            if s[4] == IMPOSSIBLE:
                continue
            if names.is_added(store.where[1]):
                known.setdefault(store.where[1], store.value)
                rounded |= {s[2]} if store.rounded else set()
            elif store not in found.stores:  # a statement that both ways out share, as MOVE of READ INTO
                found.stores.append(store)
        elif kind in ("eff", "effif"):
            found.runs.append((s[1], tuple(map(read, s[2]))))
        elif kind == "perform":
            found.jumps.append((s[1], s[2]))
        elif kind == "goto":
            found.jumps.append((s[1], ""))
        elif kind == "callref":
            found.calls.append(s)
        elif kind == "times":
            found.times.append(read(s[1]))
        elif kind == "if":
            found.tests.append(tree.condition(s[1]))
        elif kind not in ("load", "prim", "num", "str"):
            found.others.append(kind)
            if kind == "stoprun" and s[1]:
                found.codes.append(read(s[1]))
    return found


def is_rounded(s: tuple) -> bool | None:
    if s[4][:2] == ("prim", "settled"):
        return None
    return "round" in s[1] or any(f"'{name}'" in str(s[4]) for name in ("round_to", "as_picture_rounded"))


def stored(where: tuple, value: tuple, rounded: bool | None) -> Store:
    """A field whose new value is the old one with some characters replaced: only this part is set."""
    if value[:2] == ("call", "overlay") and same(value[2], where):
        return Store((*where[:3], value[3:5]), value[5], rounded)
    return Store(where, value, rounded)

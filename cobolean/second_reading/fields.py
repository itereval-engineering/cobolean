"""The fields of both readings: their order, their place in memory and their type."""

from __future__ import annotations

from cobolean.parser.model import Item, Program
from cobolean.second_reading.comparison import Difference
from cobolean.second_reading.data_division import first_of
from cobolean.second_reading.procedure import GIVEN
from cobolean.second_reading.records import Data, Field
from cobolean.second_reading.values import edition_differs, value_differs

STORAGES = {
    "disp": "display", "zdisp": "display", "lead": "display", "zlead": "display", "sepT": "display", "sepL": "display",
    "comp": "binary", "zcomp": "binary", "comp3": "packed", "zcomp3": "packed", "comp5": "native", "zcomp5": "native", "index": "index",
    "compx": "exact", "float": "float", "double": "double",
}  # fmt: skip


def compare_fields(data: Data, p: Program, places: dict[int, int]) -> None:
    theirs = {places[id(x.at)]: x for x in p.all if x.at is not None and id(x.at) in places and x.level != 66}
    mine = {f.place: f for f in data.fields if not f.renames}
    if missing := mine.keys() ^ theirs.keys():
        k = min(missing)
        raise Difference(mine[k].line if k in mine else theirs[k].line, "a field is in one reading only")
    renamed = {places[id(x.at)]: [places.get(id(e.at)) for e in ends] for x, _, ends in p.renames}
    if renamed != {f.place: [e.place for e in dict.fromkeys(f.renames)] for f in data.fields if f.renames}:
        raise Difference(0, "RENAMES is not the same")
    offsets = where(p)
    named = {x.name: x for x in p.all}
    for k, f in mine.items():
        if f.redefines and origin(theirs[k], named) is not origin(theirs[f.redefines.place], named):
            raise Difference(f.line, f"{f.name} redefines another field")
        compare_field(f, theirs[k], offsets)
        if f.parent and theirs[k].parent is not theirs[f.parent.place]:
            raise Difference(f.line, f"{f.name} is not in the same group")


def compare_field(f: Field, it: Item, offsets: dict[int, int]) -> None:
    if f.name != it.cob or f.level != it.level:
        raise Difference(f.line, f"{f.name} has another name or level")
    if f.any_length:
        return
    if (f.occurs or 0) != (it.occurs or 0):
        raise Difference(f.line, f"{f.name} has another number of occurrences")
    if f.depending[:1] != ((it.odo,) if it.odo else ()):
        raise Difference(f.line, f"{f.name} depends on another field")
    if f.keys != [tuple(x) for x in getattr(it, "keys", [])]:
        raise Difference(f.line, f"{f.name} has other keys")
    if f.size != it.size:
        raise Difference(f.line, f"{f.name} has {f.size} bytes in one reading and {it.size} in the other")
    if f.offset != offsets[id(it)] and not first_of(record(f)).redefines:
        raise Difference(f.line, f"{f.name} starts at byte {f.offset} in one reading and {offsets[id(it)]} in the other")
    if not same_type(f, it):
        raise Difference(f.line, f"{f.name} has another type")
    if f.section != it.section and record(f).name not in GIVEN:
        raise Difference(f.line, f"{f.name} is in another section")
    if edition_differs(f, it):
        raise Difference(f.line, f"{f.name} has another PICTURE")
    if value_differs(f, it):
        raise Difference(f.line, f"{f.name} has another VALUE")


def origin(it: Item, named: dict[str, Item]) -> Item:
    """The item that a chain of REDEFINES starts from."""
    while it.redefines:
        it = named[it.redefines]
    return it


def record(f: Field) -> Field:
    return (f, *f.above())[-1]


def where(p: Program) -> dict[int, int]:
    """The place of each item in its record, as the model lays them out: one after the other, or where the redefined one is."""
    found: dict[int, int] = {}

    def go(x: Item, at: int) -> None:
        found[id(x)] = at
        named: dict[str, int] = {}
        for c in x.children:
            start = named.get(c.redefines, at) if c.redefines else at
            named[c.name] = start
            go(c, start)
            if not c.redefines:
                at += c.size * max(1, c.occurs)

    for x in [*p.items]:
        go(x, 0)
    return found


def same_type(f: Field, it: Item) -> bool:
    s, k = f.shape, it.kind
    if s.category == "group" or k == ("group",):
        return s.category == "group" and k == ("group",)
    if s.category == "text":
        return k[0] == ("textj" if f.justified else "text") and not it.mask
    if s.category == "edited text":
        return k[0] == "text" and bool(it.mask)
    if s.category == "edited number":
        return k[0] == "edited"
    if s.category == "pointer":
        return bool(getattr(it, "pointer", False))
    if k[0] != "num" or STORAGES[k[4]] != s.storage or bool(k[3]) != bool(s.sign) or (k[1], k[2]) != (s.digits, max(0, s.decimals)):
        return False
    place = {"sepT": ("separate", False), "sepL": ("separate", True), "lead": ("inside", True), "zlead": ("inside", True)}.get(k[4], ("inside", False))
    return s.storage != "display" or not s.sign or (s.sign, s.leading) == place

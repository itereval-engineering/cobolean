"""Initial state of the tables declared at level 01 or 77, which GnuCOBOL does not fill like the others."""

from __future__ import annotations

from collections.abc import Iterator

from cobolean.parser.data_layout import DataLayoutParser
from cobolean.parser.model import Item, descendants
from cobolean.parser.shared_records import share_records
from cobolean.source import Unsupported

BINARY = ("comp", "comp5", "index")


def leaves(it: Item) -> Iterator[Item]:
    """The elementary fields of `it`, itself included."""
    if not it.children:
        yield it
    for c in it.children:
        yield from leaves(c)


def default_byte(it: Item) -> str | None:
    """The byte that fills a field without VALUE; None when its initial state is not one byte repeated."""
    if it.mask or it.kind[0] not in ("text", "textj", "num"):
        return None
    if it.kind[0] != "num":
        return " "
    return "0" if it.kind[4] in ("disp", "lead") else "\0" if it.kind[4] in BINARY else None


def common(found: set) -> str | None:
    """The only element of `found`, else None."""
    return found.pop() if len(found) == 1 else None


def constant_byte(it: Item) -> str | None:
    """The byte that fills the whole field once its VALUE is stored, or None."""
    byte = default_byte(it)
    if it.value is None:
        return byte
    if it.kind[0] == "num":
        return byte if it.value[1] == 0 else None
    return it.value[1] if it.value[0] == "fill" and len(it.value[1]) == 1 else None


class TableStartParser(DataLayoutParser):
    """GnuCOBOL sets every occurrence only when the entry has fields of several kinds or a numeric VALUE. Otherwise it writes
    as many bytes as the table has occurrences, or the first occurrence alone, and leaves the rest at zero."""

    def lay_out(self):
        """Sizes first: the initial state depends on them."""
        self.finish_data()
        share_records(self)
        if self.ibm:
            return  # IBM has no OCCURS at these levels
        for it in self.p.all:
            if it.section == "LOCAL-STORAGE" and it.kind[0] == "edited" and "$" in it.kind[1]:
                self.p.issue(Unsupported("currency sign in LOCAL-STORAGE", it.line))  # GnuCOBOL starts with another character
        for it in list(self.p.items):
            if it.occurs and it.parent is None and not it.redefines and it.section in ("WORKING-STORAGE", "LOCAL-STORAGE"):
                self.start_table(it)

    def start_table(self, it: Item):
        written = self.written_bytes(it)
        if written is not None:
            self.start_with(it, written)
        elif it.children or self.every_occurrence(it):
            byte = common({constant_byte(x) for x in leaves(it)})
            if byte is not None and not any(x.value for x in descendants(it) if x.children):
                self.start_with(it, byte)
            else:
                self.start_all(it)

    def every_occurrence(self, it: Item) -> bool:
        """An elementary field has all its occurrences set by a numeric VALUE, and by VALUE ZERO if it is a number whose sign
        is not apart."""
        if it.declared is None:
            return False
        return it.declared[0] == "num" or it.kind[0] == "num" and it.kind[4] not in ("sepT", "sepL")

    def written_bytes(self, it: Item) -> str | None:
        """What GnuCOBOL repeats over the first bytes of the table, one byte for each occurrence; None when it does otherwise."""
        v = it.declared
        if v is not None and v[0] != "num":
            blank = it.kind[0] == "edited" and it.value[0] == "num"  # VALUE ZERO of a field BLANK WHEN ZERO  # ty: ignore[not-subscriptable]
            return v[1][: it.size] if not blank and (it.kind[0] != "num" or default_byte(it) == "0") else None
        if v is not None or any(x.value or x.redefines for x in descendants(it)):
            return None
        byte = common({default_byte(x) for x in leaves(it)})
        return None if byte == "\0" else byte

    def start_with(self, it: Item, text: str):
        """The table redefines hidden bytes that hold its initial state."""
        total = it.size * it.occurs
        n = min(it.occurs, total) if self.written_bytes(it) is not None else total
        value = ("fill", text) if len(text) == 1 else ("str", (text * n)[:n])
        parts = [self.unnamed(n, value)]
        if n < total:
            parts.append(self.unnamed(total - n, ("fill", "\0")))
        name = it.name
        it.redefines = self.above(it, parts, total).name
        for x in self.p.items:
            if x.redefines == name:
                x.redefines = it.redefines

    def start_all(self, it: Item):
        """A table inside a group has all its occurrences set: the entry goes into a hidden one, with what redefines it."""
        family = [it]
        for x in self.p.items:
            if x.redefines in {f.name for f in family}:
                family.append(x)
        self.above(it, family, it.size * it.occurs)
        self.p.items = [x for x in self.p.items if x not in family]

    def unnamed(self, size: int, value: tuple | None) -> Item:
        self.app.filler += 1
        it = Item(5, "FILLER", f"filler_{self.app.filler}", ("text", size), value=value, section="WORKING-STORAGE", size=size)
        self.names.add(it.name)
        self.p.all.append(it)
        return it

    def above(self, it: Item, children: list[Item], size: int) -> Item:
        """A hidden group that holds `children`, declared before `it`."""
        group = self.unnamed(size, None)
        group.level, group.kind, group.children = 1, ("group",), children
        for part in children:
            part.parent, part.section = group, it.section
        group.section, group.line = it.section, it.line
        self.p.items.insert(next(i for i, x in enumerate(self.p.items) if x is it), group)
        return group

"""The entries of a SCREEN SECTION, and the position of each one."""

from __future__ import annotations

from collections.abc import Callable, Iterator
from dataclasses import dataclass, field

from cobolean.parser.model import Item, ksize
from cobolean.parser.terminal import Clauses
from cobolean.source import Unsupported

#: how many lines and columns further a statement shows a screen
Shift = tuple[int, int]


@dataclass
class Place:
    """A line or a column: a number, and the field or the entry before that it is added to."""

    number: int
    relative: bool = False
    token: int | None = None  # where the source names a field

    def after(self, n: int) -> Place:
        return Place(self.number + n, token=self.token)


@dataclass
class ScreenField:
    """An entry of the SCREEN SECTION."""

    level: int
    name: str
    line_number: int  # in the source
    parent: ScreenField | None
    children: list[ScreenField] = field(default_factory=list)
    clauses: Clauses = field(default_factory=Clauses)
    line: Place | None = None
    column: Place | None = None
    text: str | None = None  # VALUE
    repeated: bool = False  # ALL, or a figurative constant
    item: Item | None = None  # what a field with a PICTURE holds
    source: int | None = None  # the token where FROM or USING names its operand
    target: int | None = None
    where: tuple[Place, Place] | None = None

    def fields(self) -> Iterator[ScreenField]:
        """The entries that show something, in the order of the source."""
        yield self
        for x in self.children:
            yield from x.fields()

    def size(self) -> int:
        return ksize(self.item.kind) if self.item else len(self.text or "")

    def look(self) -> dict[str, str]:
        group = self.parent.look() if self.parent else {}
        if {"HIGHLIGHT", "LOWLIGHT"} & {*self.clauses.look}:  # one in place of the other
            group = {k: v for k, v in group.items() if k not in ("HIGHLIGHT", "LOWLIGHT")}
        return {**group, **self.clauses.look}


def place_fields(screen: ScreenField, issue: Callable[[Unsupported], object]) -> None:
    """The position of each field: absolute, or after the field before."""
    line, end = Place(1), Place(0)  # of the last character shown
    last: Place | None = Place(0)  # the lowest line that holds a field; None: not known
    first = next(x for x in screen.fields() if not x.children)
    for x in screen.fields():
        if x.children:
            inner = next(y for y in x.fields() if not y.children)  # GnuCOBOL shows it one column further in an inner group
            if x.item or x.text is not None or x.clauses.keyboard or x.clauses.clear or (x.line or x.column) and not placed_group(x, inner):
                issue(Unsupported("SCREEN SECTION group", x.line_number))
            if x.line:
                line, end = x.line, Place(0)
            if x.column:
                end = x.column.after(-1)
            continue
        if x.item is None and x.text is None and x.line and (x.column or x.clauses.clear) and x.clauses.clear != "BLANK-SCREEN":
            x.text = ""  # it gives a position to the entries after it, and may erase something
        if x.item is None and x.text is None:
            idle = not (x.line or x.column or x.clauses.clear or x.clauses.keyboard) and placed_alone(screen, x)
            if not idle and (x.line or x.column or x.clauses.clear != "BLANK-SCREEN" or last != Place(0)):
                issue(Unsupported("SCREEN SECTION entry", x.line_number))
            continue
        if x.line:
            line = line.after(x.line.number) if x.line.relative else x.line
        if x.column:
            if x.column.relative and x is first:
                end = Place(1)  # GnuCOBOL: the first entry of a screen counts from column 1, but not after a BLANK SCREEN alone
            end = end.after(x.column.number - 1) if x.column.relative else x.column.after(-1)
        elif x.line:
            end = Place(0)
        if x.clauses.clear and (last is None or line.token is not None or line.number <= last.number or x.clauses.clear == "BLANK-SCREEN" and last.number):
            issue(Unsupported("screen clause " + x.clauses.clear.split("-")[0], x.line_number))  # GnuCOBOL keeps some of the fields before
        last = None if last is None or line.token is not None else Place(max(last.number, line.number))
        x.where, end = (line, end.after(1)), end.after(x.size())


def placed_group(x: ScreenField, inner: ScreenField) -> bool:
    """A position that the entries of the group follow as if an empty entry had it."""
    moved = any(p and p.relative for p in (x.line, x.column)) or inner.parent is not x
    return not moved and (inner.column is not None and not inner.column.relative or x.level == 1 and x.column is not None and not (inner.line or inner.column))


def placed_alone(screen: ScreenField, x: ScreenField) -> bool:
    """The entry after this one has its own line: then colours alone change nothing."""
    entries = [y for y in screen.fields() if not y.children]
    following = entries[entries.index(x) + 1 :][:1]
    return all(y.line and not y.line.relative and not (y.column and y.column.relative) for y in following)

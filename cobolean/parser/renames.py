"""Level 66, RENAMES: another name for a field, or for several that follow each other in a record."""

from __future__ import annotations

from cobolean.parser.model import Item
from cobolean.parser.state import ParserState
from cobolean.source import Tok, Unsupported


def loses_a_clause(kind: tuple) -> bool:
    """The new name of one field keeps only its PICTURE in GnuCOBOL: not USAGE, SIGN, JUSTIFIED nor BLANK WHEN ZERO."""
    return kind[0] == "textj" or kind[0] == "num" and kind[4] != "disp" or kind[0] == "edited" and kind[5]


class RenamesParser(ParserState):
    """Each name becomes a field of a hidden record that redefines the one before it."""

    def renames(self, cob: str, record: Item | None, at: Tok) -> None:
        """Reads the entry. The place of the fields is known later, with the sizes."""
        if record is None or record.section not in ("WORKING-STORAGE", "LOCAL-STORAGE") or cob == "FILLER":
            raise self.bad("RENAMES")
        line = at.line
        self.need("RENAMES")
        ends = [self.renamed(record, line)]
        if self.opt("THRU", "THROUGH"):
            ends.append(self.renamed(record, line))
        it = Item(66, cob, self.pyname(cob, self.names), section=record.section, line=line, at=at)
        self.p.by.setdefault(cob, []).append(it)
        self.p.all.append(it)
        self.p.renames.append((it, record, ends))
        self.need(".")
        if self.at("88"):
            raise Unsupported("88 of a RENAMES", line)

    def renamed(self, record: Item, line: int) -> Item:
        it, subs, part = self.ref_nosub()
        if subs or part or it is record or record not in it.chain() or it.dims() or it.level == 66:
            raise Unsupported("RENAMES of this field", line)
        return it

    def place_renames(self) -> None:
        """Puts the names in the records, once these have their sizes."""
        for it, record, ends in self.p.renames:
            start, last = self.offset(ends[0]), self.offset(ends[-1]) + ends[-1].size
            if any(x.odo for x in self.p.all if record in x.chain()) or last <= start or last > record.size:
                self.p.issue(Unsupported("RENAMES of this field", it.line))
                continue
            it.size, whole = last - start, ends[0]
            if len(ends) == 1 and not self.ibm and loses_a_clause(whole.kind):
                self.p.issue(Unsupported("RENAMES of this field", it.line))
                continue
            if len(ends) == 1 and whole.kind != ("group",):
                it.kind, it.just, it.mask, it.tens = whole.kind, whole.just, whole.mask, whole.tens
                it.alphabetic = getattr(whole, "alphabetic", False)  # ty: ignore[missing-attribute]
            elif len(ends) > 1 and not self.ibm:
                it.kind = ("text", it.size)  # GnuCOBOL: a text field; IBM: a group
            else:
                self.inner(it, "text", it.size)
            holder = Item(1, "FILLER", self.pyname("renames", self.names), redefines=record.redefines or record.name, section=it.section, line=it.line)
            if start:
                self.inner(holder, "before", start)
            holder.children.append(it)
            it.parent, holder.size = holder, last
            self.p.all.append(holder)
            self.p.items.insert(self.p.items.index(record) + 1, holder)

    def inner(self, group: Item, name: str, size: int) -> None:
        it = Item(5, "FILLER", self.pyname(f"{group.name}-{name}", self.names), ("text", size), parent=group, section=group.section, size=size)
        group.children.append(it)
        self.p.all.append(it)

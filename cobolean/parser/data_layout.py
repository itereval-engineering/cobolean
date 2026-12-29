"""Sizes of the data items, and the bytes that no name describes."""

from __future__ import annotations

from typing import Any

from cobolean.parser.model import FLOATS, VERBS, Item, descendants, ksize
from cobolean.parser.sign_over import start_with_zero
from cobolean.parser.state import ParserState
from cobolean.source import Unsupported

BINARY = ("comp", "comp5", "compx", "index", "zcomp", "zcomp5")


class DataLayoutParser(ParserState):
    """Sizes of the data items."""

    def finish_data(self) -> None:
        self.size_records()
        for it in self.zeros:
            try:
                start_with_zero(self.p, it, lambda cob: self.pyname(cob, self.names))
            except Unsupported as e:
                self.p.issue(e)
        self.place_renames()
        for f in self.p.files.values():
            try:
                self.variable_records(f)
                self.file_sizes(f)
            except Unsupported as e:
                f["issue"] = e
            if f.get("recs"):
                self.largest_first(f)

    def size_records(self) -> None:
        """The size of each item. A record of WORKING-STORAGE takes that of its longest redefinition."""
        sizes, longer = {}, {}
        for it in self.p.items:
            try:
                sizes[it.name] = self.size(it) * max(1, it.occurs)
                if it.redefines and it.section != "FILE" and sizes[it.name] > sizes.get(it.redefines, 0):
                    if it.section not in ("WORKING-STORAGE", "LOCAL-STORAGE" if self.ibm else "") or not self.ibm and self.initial:
                        raise Unsupported("REDEFINES larger than its target", it.line)
                    first = redefined(it, self.p.items)
                    longer[first.name] = first, max(sizes[it.name], longer.get(first.name, (0, 0))[1])
            except Unsupported as e:
                self.p.issue(e)
        for first, n in longer.values():
            self.enlarge(None, first, n)

    def slack(self, it: Item, at: int, inside: bool) -> int:
        """The bytes that SYNCHRONIZED puts before a binary field."""
        if it.sync and it.kind[-1] in FLOATS:
            raise Unsupported("COMP-1/COMP-2", it.line, "SYNCHRONIZED")
        n = boundary(it)
        pad = -at % n
        if pad and self.ibm:  # how many bytes IBM adds, and where, is not established
            raise Unsupported("SYNCHRONIZED with slack bytes (IBM)", it.line)
        if inside and pad:
            raise Unsupported("SYNCHRONIZED in a table", it.line)
        return pad

    def size(self, it: Item, at: int = 0, inside: bool = False) -> int:
        """`at`: where the item is in its record; `inside`: in a table."""
        if it.kind == ("group",) and (n := self.size_of_value(it)):
            it.kind = ("text", n)
        it.size = self.group_size(it, at, inside or it.occurs > 1) if it.kind == ("group",) else ksize(it.kind)
        return it.size

    def size_of_value(self, it: Item) -> int:
        """GnuCOBOL: a field without PICTURE has the size of the text of its VALUE."""
        clauses = it.children or it.just or getattr(it, "gsign", "") or getattr(it, "gusage", "") not in ("", "display")
        if self.ibm or clauses or it.level in (1, 77) or it.declared is None or it.declared[0] != "str":
            return 0
        return len(it.declared[1])

    def group_size(self, it: Item, at: int, inside: bool) -> int:
        if not it.children:
            raise Unsupported("item without PIC", it.line, it.cob)
        if self.ibm and it.sync and it.level == 1:  # the clause holds for each field
            for x in descendants(it):
                x.sync = True
        elif it.sync and any(getattr(x, "gusage", "") not in ("", "display", "comp3") for x in (it, *descendants(it))):  # aligned, it or its fields
            raise Unsupported("SYNCHRONIZED on a group", it.line)
        total, starts, sizes, longer = 0, {}, {}, []
        for c in list(it.children):
            if not c.redefines and (n := self.slack(c, at + total, inside or c.occurs > 1)):
                self.filler_before(it, c, n)
                total += n
            starts[c.name] = starts.get(c.redefines, 0) if c.redefines else total
            if c.redefines and self.ibm:  # refused when its place, that of the field it redefines, is not on its boundary
                self.slack(c, at + starts[c.name], inside)
            sizes[c.name] = self.size(c, at + starts[c.name], inside) * max(1, c.occurs)
            if not c.redefines:
                total += sizes[c.name]
            elif sizes[c.name] > sizes.get(c.redefines, 0):
                if not self.ibm or it.section == "FILE":
                    raise Unsupported("REDEFINES larger than its target", c.line)
                longer.append((redefined(c, it.children), sizes[c.name]))
        widest = max(map(boundary, descendants(it)))
        if it.occurs > 1 and total % widest:  # GnuCOBOL makes each occurrence longer, to align the next one
            raise Unsupported("SYNCHRONIZED in a table", it.line)
        for first in {id(f): f for f, _ in longer}.values():
            total += self.enlarge(it, first, max(s for f, s in longer if f is first))
        return total

    def largest_first(self, f: dict[str, Any]) -> None:
        """The storage of a file belongs to its largest record."""
        big = max(f["recs"], key=lambda r: r.size)
        if big is f["rec"]:
            return
        i, j = self.p.items.index(f["rec"]), self.p.items.index(big)
        self.p.items[i], self.p.items[j] = big, f["rec"]
        big.redefines = ""
        for r in f["recs"]:
            if r is not big:
                r.redefines = big.name
        f["rec"] = big

    def enlarge(self, group: Item | None, first: Item, size: int) -> int:
        """The storage of `first` has the size of its longest redefinition. The rest of it becomes a FILLER that
        follows; returns its size. GnuCOBOL only allows it at level 01, and leaves binary zeros there."""
        n = size - first.size * max(1, first.occurs)
        rest = Item(first.level, "FILLER", self.filler_name(), ("text", n), parent=group, line=first.line, section=first.section, size=n)
        if not self.ibm:
            rest.value = ("fill", "\0")
        among = group.children if group else self.p.items
        among.insert(among.index(first) + 1, rest)
        self.p.all.append(rest)
        return n

    def filler_before(self, group: Item, c: Item, n: int) -> None:
        """The slack bytes before `c`. GnuCOBOL sets them with the field before them, when it gives this field its default
        value, in the initial state and in INITIALIZE; its VALUE leaves them alone."""
        before = [x for x in group.children[: group.children.index(c)] if not x.redefines]
        if not before or c.section != "WORKING-STORAGE" or any(x.value for x in [group, *group.chain()]):
            raise Unsupported("SYNCHRONIZED at the start of a group", c.line)
        last, ch = before[-1], default_character(before[-1], c.line)
        name = self.filler_name("filler" if last.cob == "FILLER" else "slack")
        pad = Item(c.level, "FILLER", name, ("text", n), parent=group, line=c.line, section=c.section, size=n, slack=True)
        if ch == "0":
            pad.kind = ("num", n, 0, False, "disp")
        elif ch == "\0":
            pad.kind, pad.size, pad.occurs = ("num", 2, 0, False, "comp5"), 1, n
        if has_value(last) and ch != "\0":
            if ch == "0":
                raise Unsupported("SYNCHRONIZED after such a field", c.line)
            pad.value = ("fill", "\0")
        group.children.insert(group.children.index(c), pad)
        self.p.all.append(pad)

    def file_sizes(self, f: dict[str, Any]) -> None:
        """`varying`: smallest record size when records of a (not line) sequential file differ."""
        f["varying"] = 0
        if not f.get("recs") or f["org"] == "line" or f.get("sd"):
            return
        sizes = [r.size for r in f["recs"]]
        lo = min([f.get("cmin") or sizes[0], f.get("least") or sizes[0]] + sizes)
        hi = max([f.get("cmax") or 0] + sizes)
        if hi > max(sizes) and not self.ibm and (f["org"] != "sequential") and min(sizes) == max(sizes):
            return  # the end of the record, that no field describes, has no effect
        if hi > max(sizes) and not self.ibm and f["org"] == "sequential" and not f["depending"]:
            f["recs"].append(self.whole_area(f, hi))  # GnuCOBOL: records of several sizes
        elif hi > max(sizes) and self.ibm and self.only_read(f) and f.get("recording", "F")[:1] == "F" and min(sizes) == max(sizes) and not f.get("cmin"):
            f["whole"] = self.whole_area(f, hi)  # the end of each record is read, and nothing can see it
            return
        elif hi > max(sizes):
            raise Unsupported("RECORD larger than its description", f["line"])
        mode = f.get("recording", "")[:1] if self.ibm else ""  # F, V, U or S; without it IBM looks at the sizes
        if mode in ("U", "S") or mode == "F" and lo != hi:
            raise Unsupported("RECORDING MODE (IBM)", f["line"])
        if f["depending"] and lo == hi and not self.ibm:  # GnuCOBOL still checks the size
            raise Unsupported("RECORD DEPENDING ON for records of one size", f["line"])
        f["varying"] = lo if lo != hi or mode == "V" else 0
        if f["varying"] and f["org"] != "sequential":
            if self.ibm or f["org"] != "indexed" or f["depending"] or not self.only_whole_records(f, hi):
                raise Unsupported("INDEXED with records of several sizes", f["line"])
            f["varying"], f["shorter"] = 0, True

    def whole_area(self, f: dict[str, Any], size: int) -> Item:
        """The record area of the size that RECORD CONTAINS gives. Its end has no name."""
        area = Item(1, "FILLER", self.filler_name(), ("text", size), line=f["line"], section="FILE", size=size)
        area.redefines = f["rec"].name
        self.p.items.insert(self.p.items.index(f["recs"][-1]) + 1, area)
        self.p.all.append(area)
        return area

    def only_whole_records(self, f: dict[str, Any], size: int) -> bool:
        """Every WRITE and REWRITE of this file names a record of the largest size: then the shorter ones only redefine it."""
        shorter = {r.cob for r in f["recs"] if r.size < size}
        named = zip(self.t, self.t[1:], strict=False)
        return not any(t.kind == "word" and t.text in ("WRITE", "REWRITE") and after.text in shorter for t, after in named)

    def only_read(self, f: dict[str, Any]) -> bool:
        """Every OPEN of this file is for INPUT, and it is not a file that SORT reads or writes by itself."""
        mode = ""
        for t in self.t:
            if t.text in VERBS and t.kind == "word":
                mode = {"OPEN": "OPEN", "SORT": "SORT", "MERGE": "SORT"}.get(t.text, "")
            elif mode and t.text in ("INPUT", "OUTPUT", "I-O", "EXTEND"):
                mode = t.text
            elif t.text == f["cob"] and mode not in ("", "INPUT"):
                return False
        return f["org"] == "sequential"


def boundary(it: Item) -> int:
    """The place of a SYNCHRONIZED binary field is a multiple of its size."""
    if not it.sync or it.children:
        return 1
    return 4 if getattr(it, "pointer", False) else ksize(it.kind) if it.kind[0] == "num" and it.kind[4] in BINARY else 1


def redefined(it: Item, among: list[Item]) -> Item:
    """The item that a chain of REDEFINES starts from."""
    while it.redefines:
        it = next(x for x in among if x.name == it.redefines)
    return it


def has_value(it: Item) -> bool:
    return it.value is not None or any(map(has_value, it.children))


def default_character(it: Item, line: int) -> str:
    """The byte that fills `it` without VALUE. `line`: that of the SYNCHRONIZED field that follows."""
    if it.children:
        found = {default_character(x, line) for x in it.children}
        if len(found) > 1 or it.occurs or any(x.cob == "FILLER" or x.redefines for x in it.children):
            raise Unsupported("SYNCHRONIZED after a group", line)
        return found.pop()
    usage = it.kind[4] if it.kind[0] == "num" else it.kind[0]
    if usage not in ("text", "disp", "comp", "comp5", "index") or it.mask:
        raise Unsupported("SYNCHRONIZED after such a field", line)
    return {"text": " ", "disp": "0"}.get(usage, "\0")

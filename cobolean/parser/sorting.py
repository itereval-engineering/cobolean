"""SORT, MERGE, RELEASE and RETURN."""

from __future__ import annotations

from typing import Any

from cobolean.parser.model import Item
from cobolean.parser.state import ParserState
from cobolean.source import Unsupported


class SortParser(ParserState):
    """SORT, MERGE, RELEASE and RETURN."""

    # sort --------------------------------------------------------------------------------------------------
    def sd(self) -> dict[str, Any] | None:
        t = self.next()
        f = self.p.files.get(t.text)
        if f is None:
            raise Unsupported("SORT of a table", t.line)
        if not f.get("sd") or f["rec"] is None:
            raise Unsupported("file without record", t.line)
        self.used(f)
        return f

    def table_sorted(self, ln: int) -> tuple[Item, tuple]:
        """The table to sort, and the subscripts of the tables around it."""
        t, quals = self.next(), []
        while self.at("OF", "IN"):
            self.next()
            quals.append(self.next().text)
        it, subs = self.resolve(t.text, quals, t.line), []
        depth = len(it.dims())
        if depth > 1 and not self.ibm and self.opt("("):
            while not self.opt(")"):
                subs.append(self.subscript())
        if not it.occurs or len(subs) != depth - 1 or it.odo and (subs or self.ibm):
            raise Unsupported("SORT of a table", ln)
        return it, tuple(subs)

    def sort_table(self, out: list[tuple], ln: int) -> None:
        it, around = self.table_sorted(ln)
        one = (*around, ("num", 1, 0))
        keys, way = [], None
        while self.at("ON", "ASCENDING", "DESCENDING"):
            self.opt("ON")
            way = ("str", "asc" if self.need("ASCENDING", "DESCENDING").text == "ASCENDING" else "desc")
            self.opt("KEY")
            self.opt("IS")
            while self.is_data():
                k = self.ref_nosub()[0]
                if it not in (k, *k.chain()) or len(k.dims()) != len(one):
                    raise Unsupported("SORT KEY", ln)
                keys += [way, ("load", "ref", k.name, one)]
            if not keys:  # the element itself
                keys = [way, ("load", "ref", it.name, one)]
        if way is None and not self.ibm:
            keys = self.own_key(it, one, ln)
        if not keys or self.at("WITH", "DUPLICATES", "COLLATING", "SEQUENCE"):
            raise Unsupported("SORT of a table", ln)
        if not it.odo:
            out.append(("eff", "sort_table", (("load", "ref", it.name, one), ("num", it.occurs, 0), *keys)))
            return
        o = self.resolve(it.odo, it.odo_in, ln)
        if o.kind[0] != "num" or o.kind[2] or o.dims():
            raise Unsupported("SORT of a table", ln)
        n = ("load", "value", o.name, ())
        # GnuCOBOL sorts past the end of the table: rewriting the last element in place stops the program there
        check = ("assign", "raw", it.name, (n,), ("load", "text", it.name, (n,)))
        sort = ("eff", "sort_table", (("load", "ref", it.name, one), n, *keys))
        out.append(("if", ("cmp", "gt", n, ("num", 0, 0)), [check, sort], []))

    def own_key(self, it: Item, one: tuple, ln: int) -> list[tuple]:
        """The key of OCCURS, for a SORT without KEY. GnuCOBOL only uses the first one."""
        for order, name in getattr(it, "keys", [])[:1]:
            k = self.resolve(name, [], ln)
            if it not in (k, *k.chain()) or len(k.dims()) != len(one):
                raise Unsupported("SORT KEY", ln)
            return [("str", "asc" if order == "ASCENDING" else "desc"), ("load", "ref", k.name, one)]
        return []

    def s_merge(self, out: list, ln: int) -> None:
        """GnuCOBOL sorts the files together. IBM requires files in order: each one is first read to check it."""
        begin = len(out)
        self.s_sort(out, ln)
        if not self.ibm:
            return
        sort = next(s for s in out[begin:] if s[:2] == ("eff", "sort_file"))
        using = next((s for s in out[begin:] if s[:2] == ("eff", "sort_using")), None)
        if using is None:
            raise Unsupported("syntax", ln)
        (F, *files), checks = using[2], []
        for g in files:
            checks += [("eff", "sort_begin", (F,)), ("eff", "sort_using", (F, g)), ("eff", "sort_ordered", sort[2])]
        out[begin:begin] = checks

    def s_sort(self, out: list[tuple], ln: int) -> None:
        if self.is_data() and self.token().text not in self.p.files:
            self.sort_table(out, ln)
            return
        f = self.sd()
        F = ("str", f["name"])  # ty: ignore[not-subscriptable]
        recs = self.file_items(f["cob"])  # ty: ignore[not-subscriptable]
        keys = []
        while self.at("ON", "ASCENDING", "DESCENDING"):
            self.opt("ON")
            way = ("str", "asc" if self.need("ASCENDING", "DESCENDING").text == "ASCENDING" else "desc")
            self.opt("KEY")
            self.opt("IS")
            while self.is_data():
                r = self.ref()
                if r[1] or r[2]:
                    raise Unsupported("SORT KEY", ln)
                if r[0] not in recs:
                    r = self.same_place(r[0], f, ln), [], None  # ty: ignore[invalid-argument-type]
                keys += [way, self.loc(r)]
        if self.opt("WITH") or self.at("DUPLICATES"):
            self.next()
            self.opt("IN")
            self.opt("ORDER")
        self.usual_collation(ln)
        if any(t.text == "SORT-RETURN" and t.kind == "word" for t in self.t):
            self.sort_return()
            for x in self.p.by.get("SORT-RETURN", []):
                out.append(("assign", "move", x.name, (), ("num", 0, 0)))
        out.append(("eff", "sort_begin", (F,)))
        for proc, files, verb in (("INPUT", "USING", "sort_using"), ("OUTPUT", "GIVING", "sort_giving")):
            if self.opt(proc):
                self.need("PROCEDURE")
                self.opt("IS")
                a = b = self.para_ref()
                if self.opt("THRU", "THROUGH"):
                    b = self.para_ref()
                out.append(("performref", a, b))
                if verb == "sort_giving":
                    out.append(("eff", "sort_end", (F,)))
            else:
                self.need(files)
                self.whole_record(f if verb == "sort_giving" else None, ln)
                gs = []
                while self.peek() is not None and self.token().text in self.p.files:
                    g = self.file()
                    if g["org"] == "indexed" and self.ibm or g["varying"] or g["depending"] or g.get("shorter"):
                        raise Unsupported("SORT with such files", ln)
                    gs.append(("str", g["name"]))
                if not gs:
                    raise Unsupported("syntax", ln)
                out.append(("eff", verb, (F, *gs)))
            if verb == "sort_using":
                out.append(("eff", "sort_file", (F, *keys)))

    def whole_record(self, f: dict | None, ln: int) -> None:
        """RETURN INTO and GIVING also copy the end of the record that RECORD CONTAINS announces and that no field describes."""
        if f and (f.get("cmax") or 0) > max(x.size for x in f["recs"]):
            raise Unsupported("RECORD larger than its description", ln)

    def same_place(self, k: Item, f: dict, ln: int) -> Item:
        """GnuCOBOL takes the key of another record at the same place in the record sorted."""
        off = self.offset(k)
        if self.ibm or k.section != "FILE" or k.dims() or k.kind == ("group",) or off + k.size > f["rec"].size:
            raise Unsupported("SORT KEY", ln)
        area = Item(1, "FILLER", self.filler_name(), redefines=f["rec"].name, line=ln, section="FILE", size=off + k.size)
        if off:
            area.children.append(Item(2, "FILLER", self.filler_name("filler_a"), ("text", off), parent=area, line=ln, section="FILE", size=off))
        key = Item(2, "FILLER", self.filler_name("filler_b"), k.kind, parent=area, line=ln, section="FILE", size=k.size)
        area.children.append(key)
        self.p.items.insert(self.p.items.index(f["recs"][-1]) + 1, area)
        self.p.all += [area, *area.children]
        return key

    def s_release(self, out: list[tuple], ln: int) -> None:
        r, f = self.record_of(ln)
        if not f.get("sd"):
            raise Unsupported("syntax", ln)
        self.used(f)
        if self.opt("FROM"):
            out.append(self.move(self.value(), r, ln))
        if r[0].size < max(x.size for x in f["recs"]):
            raise Unsupported("RELEASE of a record shorter than another one of the same file", ln)
        out.append(("eff", "release", (("str", f["name"]), ("load", "text", r[0].name, tuple(r[1])))))

    def s_return(self, out: list, ln: int) -> None:
        f = self.sd()
        self.opt("RECORD")
        self.whole_record(f if self.at("INTO") else None, ln)
        first = [self.into(f, self.ref(), ln)] if self.opt("INTO") else []
        self.handled("END-RETURN", out, f, "return_", [("str", f["name"])], "END", first, code=False)  # ty: ignore[not-subscriptable]

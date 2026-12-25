"""DATA DIVISION entries."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING, Any

from cobolean.parser.model import Item, expand_pic, pic_kind, text_mask
from cobolean.parser.state import ParserState
from cobolean.parser.trees import it_parent
from cobolean.source import Unsupported

if TYPE_CHECKING:
    from cobolean.source import Tok


class DataEntryParser(ParserState):
    """DATA DIVISION entries."""

    # -- data division -----------------------------------------------------------------------
    def data(self) -> None:
        section, cur_file, given = "", None, False
        stack: list[Item] = []
        while self.i < len(self.t):
            u = self.up()
            if u == "PROCEDURE" and self.up(1) == "DIVISION":
                break
            if self.up(1) == "SECTION":
                section = u
                if u == "SCREEN" and not self.ibm:
                    self.i += 2
                    self.need(".")
                    self.screen_section()
                    continue
                if u not in ("WORKING-STORAGE", "LINKAGE", "FILE", "LOCAL-STORAGE"):
                    self.p.issue(self.bad(u + " SECTION"))
                self.i += 2
                self.opt(".")
                stack = []
                continue
            start = self.i
            try:
                if u == "EXEC":
                    self.exec_data()
                    continue
                if u in ("FD", "SD"):
                    n = self.p.files.get(self.t[self.i + 1].text)
                    if n is None:
                        raise self.bad("FD without SELECT")
                    cur_file = n
                    n["sd"] = u == "SD"
                    self.fd_clauses(n)
                    stack = []
                    continue
                t = self.peek()
                if t.kind != "num":  # ty: ignore[missing-union-attribute]
                    raise self.bad("data entry" if section in ("WORKING-STORAGE", "LINKAGE", "FILE", "LOCAL-STORAGE", "") else section + " SECTION")
                if t.text in ("1", "01", "77"):  # CICS gives these areas to the program  # ty: ignore[missing-union-attribute]
                    given = self.in_cics and self.up(1) in ("DFHCOMMAREA", "DFHEIBLK")
                it = self.entry(stack, "WORKING-STORAGE" if given else section)
                if it is not None and it.level in (1, 77) and section == "FILE":
                    if cur_file is None:
                        raise self.bad("record without FD")
                    if cur_file["rec"] is None:
                        cur_file["rec"] = it
                        cur_file["recs"] = [it]
                    else:
                        cur_file["recs"].append(it)
                        if not it.redefines:
                            it.redefines = cur_file["rec"].name
            except Unsupported as e:
                self.p.issue(e)
                self.i = max(self.i, start)
                self.skip_to_dot()
        self.lay_out()

    def fd_clauses(self, f: dict[str, Any]) -> None:
        self.i += 2
        while not self.at("."):
            u = self.up()
            if u in ("LABEL", "DATA"):
                self.i += 2  # `RECORD IS name` is not the size of the record
                continue
            if u == "RECORD" and self.up(1) != "KEY":
                self.i += 1
                self.opt("IS")
                self.opt("CONTAINS")
                var = self.opt("VARYING")
                self.opt("IN")
                self.opt("SIZE")
                self.opt("FROM")
                a = b = None
                if self.token().kind == "num":
                    a = int(self.next().text)
                if self.opt("TO"):
                    b = int(self.next().text)
                self.opt("CHARACTERS")
                if self.opt("DEPENDING"):
                    self.opt("ON")
                    f["depending"] = self.next().text
                f["cmin"], f["cmax"] = (a, b) if var or b is not None else (0, a)
                continue
            if u == "VALUE" and self.up(1) in ("OF", "FILE-ID"):
                self.i += 1
                self.opt("OF")
                named = self.next().text == "FILE-ID"
                self.opt("IS")
                t = self.next()
                if named and f.get("device"):  # else the name comes from SELECT
                    f["assign"], f["device"] = ("lit", t.text if self.ibm else t.text.rstrip()) if t.kind == "str" else ("word", self.spelled(t)), False
                continue
            if u == "RECORDING":
                self.i += 1
                self.opt("MODE")
                self.opt("IS")
                f["recording"] = self.next().text
                continue
            if not self.usual_code_set() and u in ("LINAGE", "REPORT", "REPORTS", "CODE-SET", "EXTERNAL", "GLOBAL"):
                raise self.bad("FD " + u)
            self.i += 1
        self.next()

    def spelled(self, t: Tok) -> str:
        """The file name that an ASSIGN word gives: as written in the first ASSIGN that has it."""
        raw = t.raw or t.text
        return next((f["assign"][1] for f in self.p.files.values() if f["assign"] and f["assign"][0] == "word" and f["assign"][1].upper() == raw.upper()), raw)

    def entry(self, stack: list[Item], section: str) -> Item | None:
        lv = self.next()
        if not lv.text.isdigit():
            raise Unsupported("syntax", lv.line, f"level number expected, found {lv.text!r}")
        level = int(lv.text)
        t = self.peek()
        cob = "FILLER"
        if t.kind == "word" and t.text not in ("PIC", "PICTURE", "VALUE", "OCCURS", "REDEFINES", "USAGE", "COMP", "COMP-3", "BINARY", "COMP-5"):  # ty: ignore[missing-union-attribute]
            cob = self.next().text
        if level == 66:
            raise self.bad("RENAMES")
        if level == 78 or self.at("CONSTANT"):
            self.constant(cob)
            return None
        if level == 88:
            if not stack:
                raise self.bad("88 without field")
            self.need("VALUE", "VALUES")
            self.opt("IS", "ARE")
            owner, vals = stack[-1], []
            while not self.at("."):
                if self.at("WHEN", "FALSE"):
                    self.opt("WHEN")
                    self.opt("SET")
                    self.opt("TO")
                    self.need("FALSE")
                    self.opt("IS")
                    self.falses[cob] = self.lit_value()
                    continue
                bounds, first = [], self.i
                bounds.append(self.lit_value())
                bounds.append(self.lit_value() if self.opt("THRU", "THROUGH") else None)
                vals.append(tuple(bounds))
                if any(x and x[0] == "num" for x in bounds) and any(
                    t.text[:1] in "+-" or t.kind == "num" and not re.fullmatch("0|[1-9][0-9]*", t.text) for t in self.t[first : self.i]
                ):
                    self.unusual.add(cob)
            self.next()
            self.check_condition(owner, vals, lv.line)
            self.p.conds.setdefault(cob, []).append((owner, vals))
            return None
        it = Item(level, cob, line=lv.line, section=section)
        pic = None
        usage = sign = ""
        bwz = False
        indexes = []
        while not self.at("."):
            c = self.next()
            u = c.text
            if u in ("PIC", "PICTURE"):
                self.opt("IS")
                pic = self.next()
            elif u in ("VALUE", "VALUES"):
                self.opt("IS", "ARE")
                it.value = self.first_value(it)
            elif u in ("USAGE", "IS"):
                pass
            elif u in ("COMP", "COMPUTATIONAL", "BINARY", "COMP-4", "COMPUTATIONAL-4"):
                usage = "comp"
            elif u in ("COMP-3", "COMPUTATIONAL-3", "PACKED-DECIMAL"):
                usage = "comp3"
            elif u in ("COMP-5", "COMPUTATIONAL-5"):
                usage = "comp5"
            elif u in (
                "BINARY-LONG",
                "BINARY-SHORT",
                "BINARY-CHAR",
                "BINARY-DOUBLE",
                "SIGNED-INT",
                "SIGNED-LONG",
                "UNSIGNED-INT",
                "SIGNED-SHORT",
                "UNSIGNED-LONG",
                "UNSIGNED-SHORT",
            ):
                usage = "comp5"
                sg = u.startswith("SIGNED") or u.startswith("BINARY") and not self.opt("UNSIGNED")
                self.opt("SIGNED")
                size = {"LONG": 9, "INT": 9, "SHORT": 4, "CHAR": 2, "DOUBLE": 18}[u.split("-")[1]]
                if u.endswith("SIGNED-LONG"):
                    size = 18
                it.kind = ("num", size, 0, sg, "comp5")
                if self.ibm:
                    raise self.bad("USAGE " + u + " (IBM)")
            elif u == "INDEX":
                usage = "index"
            elif u == "DISPLAY":
                usage = "display"
            elif u in ("COMP-1", "COMP-2", "COMPUTATIONAL-1", "COMPUTATIONAL-2", "FLOAT-LONG", "FLOAT-SHORT"):
                raise Unsupported("COMP-1/COMP-2", c.line)
            elif u == "POINTER" and self.ibm:  # LP(32): an address of 4 bytes, never looked into
                it.kind, it.pointer = ("text", 4), True  # ty: ignore[missing-attribute]
            elif u in ("POINTER", "COMP-X", "COMP-6", "COMP-N", "OBJECT", "FUNCTION-POINTER", "PROCEDURE-POINTER", "PROGRAM-POINTER"):
                raise Unsupported("USAGE " + u, c.line)
            elif u == "REDEFINES":
                r = self.next()
                sib = [x for x in (it_parent(stack, level).children if it_parent(stack, level) else self.p.items) if x.cob == r.text]  # ty: ignore[missing-union-attribute]
                if not sib:
                    raise Unsupported("REDEFINES target", c.line)
                it.redefines = sib[-1].name
            elif u == "OCCURS":
                it.occurs = self.occurrences(c.line)
                self.opt("TIMES")
                while True:
                    if self.at("DEPENDING"):
                        self.i += 1
                        self.opt("ON")
                        it.odo = self.next().text
                        while self.at("OF", "IN"):
                            self.next()
                            it.odo_in = [*it.odo_in, self.next().text]
                    elif self.at("ASCENDING", "DESCENDING"):
                        way = self.next().text
                        self.opt("KEY")
                        self.opt("IS")
                        it.keys = getattr(it, "keys", [])  # ty: ignore[missing-attribute]
                        while self.token().kind == "word" and not self.at(
                            "INDEXED", "PIC", "VALUE", "ASCENDING", "DESCENDING", "DEPENDING", "USAGE", "COMP", "COMP-3"
                        ):
                            it.keys.append((way, self.next().text))  # ty: ignore[missing-attribute]
                    elif self.at("INDEXED"):
                        self.i += 1
                        self.opt("BY")
                        while self.token().kind == "word" and not self.at(
                            "PIC", "PICTURE", "VALUE", "USAGE", "ASCENDING", "DESCENDING", "COMP", "COMP-3", "BINARY", "DISPLAY"
                        ):
                            indexes.append(self.next().text)
                    else:
                        break
            elif u == "SIGN":
                self.opt("IS")
                w = self.need("LEADING", "TRAILING").text
                sep = self.opt("SEPARATE")
                self.opt("CHARACTER")
                sign = ("sepL" if w == "LEADING" else "sepT") if sep else ("lead" if w == "LEADING" else "disp")
            elif u in ("LEADING", "TRAILING"):
                sep = self.opt("SEPARATE")
                self.opt("CHARACTER")
                sign = ("sepL" if u == "LEADING" else "sepT") if sep else ("lead" if u == "LEADING" else "disp")
            elif u in ("JUSTIFIED", "JUST"):
                self.opt("RIGHT")
                it.just = True
            elif u == "BLANK":
                self.opt("WHEN")
                self.need("ZERO", "ZEROS", "ZEROES")
                bwz = True
            elif u in ("SYNCHRONIZED", "SYNC"):
                self.opt("LEFT", "RIGHT")
                it.sync = True
            elif u in ("EXTERNAL", "GLOBAL"):
                if u == "EXTERNAL":
                    it.external = True  # ty: ignore[missing-attribute]
                elif section != "FILE":
                    raise Unsupported("GLOBAL", c.line)
            else:
                raise Unsupported("data clause " + u, c.line)
        # tree
        while stack and (stack[-1].level >= level or level in (1, 77)):
            stack.pop()
        parent = stack[-1] if stack else None
        if level not in (1, 77) and parent is None:
            raise Unsupported("data level", lv.line)
        for q in [parent] + list(parent.chain()) if parent else []:
            usage, sign = usage or getattr(q, "gusage", ""), sign or getattr(q, "gsign", "")
        it.gusage, it.gsign = usage, sign  # ty: ignore[missing-attribute]
        if usage == "index":
            it.kind = ("num", 9, 0, True, "index")
        elif it.kind != ("group",):
            pass
        elif pic is not None:
            it.alphabetic = set(expand_pic(pic.text, lv.line)) == {"A"}  # ty: ignore[missing-attribute]
            it.mask = "" if self.ibm or usage or it.just or bwz else text_mask(pic.text, lv.line)
            it.kind = ("text", len(it.mask)) if it.mask else pic_kind(pic.text, usage or "display", sign, it.just, bwz, lv.line, self.p.dpc)
            if self.ibm:
                it.kind = self.ibm.kind(it.kind, lv.line)
        it.parent = parent
        if parent is not None and parent.kind != ("group",):
            raise Unsupported("data level", lv.line)
        (parent.children if parent else self.p.items).append(it)
        if cob == "FILLER":
            self.app.filler += 1
            it.name = f"filler_{self.app.filler}"
            self.names.add(it.name)
        else:
            it.name = self.pyname(cob, self.names)
            self.p.by.setdefault(cob, []).append(it)
        self.p.all.append(it)
        it.declared, it.value = it.value, self.init_value(it, lv.line)
        if getattr(it, "external", False):  # EXTERNAL storage starts with zero bytes
            binary = not self.ibm and it.kind[0] == "num" and it.kind[4] in ("comp", "comp5", "index", "zcomp", "zcomp5")
            if it.kind[0] not in ("group", "text", "textj") and not binary:
                raise Unsupported("EXTERNAL number", lv.line)
            it.value = ("num", 0, 0) if binary else ("fill", "\0")
        if section == "LINKAGE" and it.redefines and parent is None:
            raise Unsupported("LINKAGE REDEFINES", lv.line)
        for x in indexes:
            ix = Item(77, x, self.pyname(x, self.names), ("num", 9, 0, True, "index"), section="INDEX", line=lv.line)
            ix.value = ("num", 1, 0)
            self.p.items.append(ix)
            self.p.by.setdefault(x, []).append(ix)
            it.index = ix if not hasattr(it, "index") else it.index  # ty: ignore[missing-attribute]
            it.indexes = getattr(it, "indexes", []) + [ix]  # ty: ignore[missing-attribute]
        self.next()
        stack.append(it)
        return it

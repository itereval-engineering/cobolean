"""STRING and UNSTRING."""

from __future__ import annotations

from cobolean.parser.model import ZONED, Item
from cobolean.parser.state import ParserState
from cobolean.parser.trees import loads, locating
from cobolean.source import Unsupported


class StringParser(ParserState):
    """STRING and UNSTRING."""

    # strings --------------------------------------------------------------------------------------------
    def overflow(self, end: str, words: tuple = ("OVERFLOW",)) -> tuple:
        """The statements of ON word and of NOT ON word. A phrase that this statement cannot have belongs to the one around it."""
        w = ""
        on = no = None
        while True:
            save = self.i
            neg = self.opt("NOT")
            self.opt("ON", "AT")
            if (
                self.at(*(("EXCEPTION",) if neg and end == "END-CALL" else words)) and (no if neg else on) is None
            ):  # a second one belongs to the statement around
                w = self.next().text
                if end == "END-READ":
                    words = (w,)  # AT END and INVALID KEY do not mix
                if w == "INVALID":
                    self.opt("KEY")
                b = self.stmts(set())
                if neg:
                    no = b
                else:
                    on = b
                continue
            self.i = save
            break
        self.opt(end)
        self.word = w  # after the statements inside, which set it too
        return on, no

    def branch(self, out: list[tuple], f: str, args: tuple, ok: list[tuple] | None, ko: list[tuple] | None) -> None:
        """`f` returns True when it succeeds."""
        if ok is None and ko is None:
            out.append(("eff", f, args))
        else:
            out.append(("effif", f, args, ok or [], ko or []))

    def takes_text(self, it: Item) -> bool:
        """STRING may write in this field. IBM excludes the edited ones."""
        if it.kind[0] == "num":
            return it.kind[4] in ZONED
        return not self.ibm or it.kind[0] in ("text", "group") and not it.mask

    def string_part(self, out: list[tuple], ln: int) -> tuple:
        if number := self.trimmed_with_sign(out)[0]:
            return ("prim", "trim", (self.as_bytes(number, ln, raw=True),))
        v = self.value()
        return ("str", v[1]) if v[0] == "fill" else self.as_bytes(self.constant_length(v), ln, raw=True)

    def s_string(self, out: list[tuple], ln: int) -> None:
        parts, group = [], []
        while not self.at("INTO"):
            group.append(self.string_part(out, ln))
            if self.at("DELIMITED") or self.at("INTO"):
                d = ("none",)
                if self.opt("DELIMITED"):
                    self.opt("BY")
                    if not self.opt("SIZE"):
                        d = self.value()
                        d = ("str", d[1]) if d[0] == "fill" else self.as_bytes(d, ln)
                for g in group:
                    parts += [g, d]
                group = []
        self.next()
        r = self.ref()
        if not self.takes_text(r[0]):
            raise Unsupported("STRING into non-text", ln)
        # the first source copied onto itself does not change; later ones would read the new bytes
        self_first = parts and parts[0][:1] == ("load",) and parts[0][2:] == (r[0].name, tuple(r[1])) and not self.at("WITH", "POINTER")
        into = [self.loc((r[0], r[1], None), True) if r[2] is None else self.load(r, "text")]
        ptr = ("none",)
        if self.at("WITH", "POINTER"):
            self.opt("WITH")
            self.need("POINTER")
            pr = self.ref()
            if not self.is_num(pr) or pr[0].kind[2]:
                raise Unsupported("STRING POINTER", ln)
            ptr = self.loc(pr)
            into.append(ptr)
        self.apart(into, parts[1 if self_first else 0 :], ln)
        later = [x for part in parts[1:] if part[:1] == ("prim",) and part[1] != "part" for x in loads(part)]
        self.apart(into, later, ln)  # GnuCOBOL calls a function once the parts before it are written
        on, no = self.overflow("END-STRING")
        if r[2] is not None:
            self.branch(out, "string_into_part", (self.loc((r[0], r[1], None), True), *self.load(r, "text")[2][1:], ptr, *parts), no, on)
            return
        self.branch(out, "string_into", (self.loc(r, True), ptr, *parts), no, on)

    def s_unstring(self, out: list[tuple], ln: int) -> None:
        v = self.value()
        if v[0] != "ref" and (self.ibm or v[0] != "text"):
            raise Unsupported("UNSTRING source", ln)
        src = self.as_bytes(v, ln)
        dl = []
        if self.opt("DELIMITED"):
            self.opt("BY")
            while True:
                al = self.opt("ALL")
                d = self.value()
                d = ("str", d[1]) if d[0] == "fill" else self.as_bytes(d, ln)
                dl += [("num", int(al), 0), d]
                if not self.opt("OR"):
                    break
        self.need("INTO")
        into = []
        while self.is_data():
            r = self.ref()
            if r[0].kind[0] == "edited":
                raise Unsupported("UNSTRING into edited", ln)
            into.append(self.loc(r))
            for word in ("DELIMITER", "COUNT"):
                found = self.opt(word)
                if found:
                    self.opt("IN")
                into.append(self.counted(ln) if found and word == "COUNT" else self.loc(self.ref()) if found else ("none",))
        ptr = tal = ("none",)
        while self.at("WITH", "POINTER", "TALLYING"):
            if self.opt("TALLYING"):
                self.opt("IN")
                tal = self.counted(ln)
            else:
                self.opt("WITH")
                self.need("POINTER")
                ptr = self.counted(ln)
        self.apart([x for x in [*into, ptr, tal] if x != ("none",)], [src, *dl[1::2]], ln)
        self.settled([*into, ptr, tal], ln)
        on, no = self.overflow("END-UNSTRING")
        self.branch(out, "unstring", (src, ptr, tal, ("num", len(dl) // 2, 0), *dl, *into), no, on)

    def counted(self, ln: int) -> tuple:
        """A field that receives a number of characters or of fields."""
        r = self.ref()
        if not self.is_num(r) or r[0].kind[2]:
            raise Unsupported("UNSTRING counter that is not a whole number", ln)
        return self.loc(r)

    def settled(self, targets: list, ln: int) -> None:
        """GnuCOBOL finds every receiving field before it writes the first one."""
        for k in range(1, len(targets)):
            self.apart([x for x in targets[:k] if x != ("none",)], locating(targets[k]), ln)

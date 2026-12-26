"""INSPECT."""

from __future__ import annotations

from cobolean.parser.state import ParserState
from cobolean.parser.trees import all_loads, locating
from cobolean.source import Unsupported


class InspectParser(ParserState):
    """INSPECT TALLYING, REPLACING and CONVERTING."""

    def bounds(self, ln: int) -> tuple[tuple, tuple]:
        bf = af = ("none",)
        while self.at("BEFORE", "AFTER"):
            w = self.next().text
            self.opt("INITIAL")
            x = self.insp_val(ln)
            if w == "BEFORE":
                if af != ("none",):  # GnuCOBOL then looks for the end after the start only
                    raise Unsupported("INSPECT with AFTER, then BEFORE", ln)
                bf = x
            else:
                af = x
        return bf, af

    def insp_val(self, ln: int) -> tuple:
        v = self.value()
        if v[0] == "fill":
            return ("str", v[1])
        return self.as_bytes(v, ln)

    def s_inspect(self, out: list[tuple], ln: int) -> None:
        ln0 = self.line
        fn = self.function() if self.up() == "FUNCTION" else None
        r = self.ref() if fn is None else None
        if fn is not None and fn[1] != "text" or r is not None and r[2] is not None and self.is_num((r[0], r[1], None)):
            raise Unsupported("INSPECT refmod", ln0)
        if r is None or r[2] is not None:
            e = fn[0] if r is None else self.load(r, "text")  # ty: ignore[not-subscriptable]
            if self.at("TALLYING"):
                self.inspect(out, ln, (e,))
            elif r is None:
                raise Unsupported("INSPECT refmod", ln0)
            else:
                self.inspect(out, ln, (self.loc((r[0], r[1], None), True), *e[2][1:]), "_part")
            return
        if r[0].kind[0] == "num" and r[0].kind[4] != "disp":
            raise self.bad("INSPECT of COMP")
        if r[0].kind[0] == "num" and r[0].kind[3]:
            raise self.bad("INSPECT of signed")
        present = self.extent(r[0]) if r[0].kind[0] == "group" else None  # the size of a group that ends with OCCURS DEPENDING ON
        if present is None:
            self.inspect(out, ln, (self.loc(r, True),))
        elif self.at("TALLYING"):
            self.inspect(out, ln, (self.load(r, "text"),))
        elif self.ibm:
            raise Unsupported("INSPECT that changes a group OCCURS DEPENDING ON (IBM)", ln)
        else:
            self.inspect(out, ln, (self.loc(r, True), ("num", 1, 0), present), "_part")

    def inspect(self, out: list[tuple], ln: int, tgt: tuple, part: str = "") -> None:
        """`tgt`: the field, or a text to count in, or with part="_part": field, start, length."""
        if self.opt("TALLYING"):
            self.inspect_tallying(out, ln, tgt)
        elif self.opt("REPLACING"):
            args = self.replacing_phrases(ln)
            self.apart(tgt[:1], args, ln)
            out.append(("eff", "inspect_replace" + part, (*tgt, *args)))
        elif self.opt("CONVERTING"):
            a = self.insp_val(ln)
            self.need("TO")
            y = self.replacement(ln)
            bf, af = self.bounds(ln)
            self.apart(tgt[:1], (a, y, bf, af), ln)
            out.append(("eff", "inspect_convert" + part, (*tgt, a, y, bf, af)))
        else:
            raise self.bad("INSPECT form")

    def inspect_tallying(self, out: list[tuple], ln: int, tgt: tuple) -> None:
        args = []
        while self.is_data():
            c = self.ref()
            if not self.is_num(c) or c[0].kind[2]:
                raise Unsupported("INSPECT counter", ln)
            self.need("FOR")
            args += self.tallying_phrases(c, ln)
        self.apart(args[::5], [*tgt[:1], *(x for k in (2, 3, 4) for x in args[k::5])], ln)
        for k in range(5, len(args), 5):  # GnuCOBOL finds a text once the counts before it are written
            self.apart(args[:k:5], [*locating(args[k]), *all_loads(tuple(args[k + 2 : k + 5]))], ln)
        out.append(("eff", "inspect_tally", (*tgt, *args)))
        if self.at("REPLACING"):  # two INSPECT statements, one after the other
            if tgt[0][:2] != ("load", "ref"):
                raise self.bad("INSPECT TALLYING REPLACING")
            self.inspect(out, ln, tgt)

    def tallying_phrases(self, counter: tuple, ln: int) -> list[tuple]:
        """Five values for each thing to count: the counter, how, the text, BEFORE, AFTER."""
        args, mode = [], None
        while True:
            if self.at("CHARACTERS") or self.at("ALL") and self.up(1) == "CHARACTERS" and not self.ibm:
                self.i += 1 if self.at("CHARACTERS") else 2
                args += [self.loc(counter), ("str", "characters"), ("none",), *self.bounds(ln)]
                continue
            if self.at("ALL", "LEADING", "TRAILING"):
                mode = self.next().text.lower()
            elif not mode or not self.pattern_follows() or self.token().kind != "str" and self.up(1) == "FOR":
                return args
            x = self.insp_val(ln)
            bf, af = self.bounds(ln)
            self.trailing(mode, x, af, ln)
            args += [self.loc(counter), ("str", mode), x, bf, af]

    def replacing_phrases(self, ln: int) -> list[tuple]:
        """Five values for each replacement: how, the text, the new text, BEFORE, AFTER."""
        args, mode = [], None
        while True:
            if self.opt("CHARACTERS"):
                self.need("BY")
                args += [("str", "characters"), ("none",), self.insp_val(ln), *self.bounds(ln)]
                continue
            if self.at("ALL", "LEADING", "FIRST", "TRAILING"):
                mode = self.next().text.lower()
            elif not mode or not self.pattern_follows():
                return args
            x = self.insp_val(ln)
            self.need("BY")
            y = self.replacement(ln)
            bf, af = self.bounds(ln)
            self.trailing(mode, x, af, ln)
            args += [("str", mode), x, y, bf, af]

    def pattern_follows(self) -> bool:
        """Another text after the first one shares its ALL, LEADING..."""
        return self.peek() is not None and (self.token().kind == "str" or self.is_data())

    def replacement(self, ln: int) -> tuple:
        """The new text; a figurative constant takes the length of the text that it replaces."""
        y = self.value()
        return ("fill", y[1]) if y[0] == "fill" else self.as_bytes(y, ln)

    def trailing(self, mode: str, pattern: tuple, after: tuple, ln: int) -> None:
        """GnuCOBOL may count one more pattern, that starts before the text AFTER INITIAL."""
        if mode == "trailing" and self.ibm:
            raise Unsupported("INSPECT TRAILING (IBM)", ln)
        if mode == "trailing" and after != ("none",) and not (pattern[0] == "str" and len(pattern[1]) == 1):
            raise Unsupported("INSPECT TRAILING with AFTER", ln)

"""MOVE statement."""

from __future__ import annotations

import re

from cobolean.ibm_floating import Floating, is_floating
from cobolean.parser.floats import check_binary_move, text_moved
from cobolean.parser.model import FLOATS, ZONED, Item
from cobolean.parser.raw_numbers import digits_only
from cobolean.parser.scaled import digits_or_stop, same_digits
from cobolean.parser.state import ParserState
from cobolean.parser.trees import all_loads, locating, made_of
from cobolean.source import Unsupported


def copies_sign(item: Item) -> bool:
    """MOVE between two such numbers can give a zero with a minus sign, in GnuCOBOL."""
    return item.kind[3] and item.kind[4] in ("disp", "lead", "sepT", "sepL", "comp3")


class MoveParser(ParserState):
    """The assignment that a MOVE makes, chosen from the classes of its two fields."""

    def s_move(self, out: list, ln: int) -> None:
        """MOVE to one or several fields, or CORRESPONDING."""
        if self.at("CORRESPONDING", "CORR"):
            self.next()
            a = self.ref()
            self.need("TO")
            b = self.ref()
            if a[0] is b[0] and not self.ibm:  # two occurrences of one group
                raise Unsupported("MOVE CORRESPONDING of a group to itself", ln)  # GnuCOBOL copies FILLER too
            self.corr(out, a, b, ln)
            return
        self.draws = []
        number, trimmed = self.trimmed_with_sign(out)
        v = ("text", ("prim", "trim", (self.as_text(number, ln),))) if number else self.value()
        drawn, self.draws = self.draws, None
        out += drawn
        targets = self.receiving_fields()
        if trimmed and any(t[0].kind[0] in ("num", "edited") for t in targets):
            self.digits_only(out, trimmed)
        for target in targets:
            move = self.move(v, target, ln)
            if len(targets) > 1 and v[0] == "ref" and v[1][1] and self.is_num(v[1]) and move[1] == "raw" and move[4][0] == "load" and self.is_num(target):
                self.digits_only(out, v)  # GnuCOBOL finds the occurrence once, and then reads a number
            out.append(move)
        if drawn and len(targets) > 1:
            raise Unsupported("FUNCTION RANDOM", ln)
        if v[0] in ("ref", "expr", "text") and len(targets) > 1:  # a target may change the source before the next one reads it
            before = [(it, s, rm) for it, s, rm in targets[:-1] if v[0] != "ref" or rm is not None or v[1][2] is not None or it is not v[1][0]]
            source = [self.load(v[1], "text")] if v[0] == "ref" else all_loads(v[1])
            self.apart([self.load(r, "text") for r in before], source, ln)
            if v[0] == "ref":  # GnuCOBOL finds the source once
                self.apart([self.load(r, "text") for r in targets[:-1]], locating(source[0]), ln)
            if v[0] == "text" or v[0] == "ref" and (v[1][1] or v[1][2] is not None):  # GnuCOBOL: then the present size counts
                for it, _, rm in targets:
                    if rm is None and not self.ibm:
                        self.present_size(it, ln, receiving=True)

    def receiving_fields(self) -> list[tuple]:
        """The fields after TO, one at least."""
        self.need("TO")
        fields = [self.ref()]
        while self.is_data():
            fields.append(self.ref())
        return fields

    def trimmed_number(self, out: list[tuple] | None = None) -> tuple | None:
        """FUNCTION TRIM of a number: GnuCOBOL still shows it as the number. In a binary or packed one it takes away the bytes
        that are spaces, and shows another number: with `out` the program stops there, without it this is refused."""
        save = self.i
        named = self.up(1) == "TRIM" if self.at("FUNCTION") else self.at("TRIM") and self.bare_function()
        if named and self.up(1 + self.at("FUNCTION")) == "(" and not self.ibm:
            self.i += 2 + self.at("FUNCTION")
            if self.is_data():
                v = self.value()
                self.opt("LEADING", "TRAILING")
                number = v[0] == "ref" and self.is_num(v[1])
                zoned = number and v[1][0].kind[4] in ZONED
                if number and (zoned or out is not None) and self.opt(")") and not self.at("("):
                    if out is not None and not zoned:
                        last = ("prim", "part", (("prim", "trim", (self.load(v[1], "text"),)), ("num", v[1][0].size, 0), ("num", 1, 0)))
                        out.append(("if", ("cmp", "eq", ("prim", "length", (last,)), ("num", 0, 0)), [], []))
                    return v
        self.i = save
        return None

    def trimmed_with_sign(self, out: list[tuple]) -> tuple[tuple | None, tuple | None]:
        """The number in FUNCTION TRIM, if it has a sign or decimals: the result still has them. Second, another number there: the text
        is read next."""
        save = self.i
        v = self.trimmed_number()
        if v is None or not any(v[1][0].kind[2:4]):
            self.i = save
            return None, v
        return self.digits_only(out, v), None

    def digits_only(self, out: list[tuple], number: tuple | None) -> tuple | None:
        """The program stops if this number has bytes that are not digits: GnuCOBOL does not copy them as they are."""
        if number:
            out.append(("if", ("cmp", "eq", digits_only(self.load(number[1]), self.by_name()), ("num", 0, 0)), [], []))
        return number

    def corr(self, out: list, a: tuple, b: tuple, ln: int) -> None:
        """MOVE of each field of `a` that has the name of a field of `b`."""

        def kids(x):
            return [c for c in x.children if c.cob != "FILLER" and not c.redefines and not c.occurs]

        def go(x, y):
            for c in kids(x):
                for d in kids(y):
                    if c.cob == d.cob and not (c.kind == ("group",) and d.kind == ("group",)):
                        out.append(self.move(("ref", (c, a[1], None)), (d, b[1], None), ln))
                    elif c.cob == d.cob:
                        go(c, d)

        go(a[0], b[0])

    def move(self, v: tuple, dst: tuple, ln: int) -> tuple:
        """`v`: a value; `dst`: a reference (item, subscripts, reference modification)."""
        it, subs, rm = dst
        subs = tuple(subs)
        k = it.kind[0]
        same = v[0] == "ref" and v[1][0] is it and v[1][2] is None
        from_group = v[0] == "ref" and v[1][0].kind[0] == "group" and v[1][2] is None
        if v[0] == "ref" and self.is_num(v[1]) and v[1][0].kind[3] and (rm is not None or k in ("text", "textj")):
            self.apart([self.load((it, subs, rm), "text")], [self.load(v[1], "text")], ln)  # the sign of the number is taken away first
        if rm is not None:
            return self.move_to_part(v, it, subs, rm, ln)
        if k == "textj" and v[0] == "ref" and not (same and tuple(v[1][1]) == subs):
            self.apart([self.load((it, subs, None), "text")], [self.load(v[1], "text")], ln)
        if (k == "edited" or it.mask) and subs and same and not self.ibm and (it.mask or tuple(v[1][1]) == subs):
            raise Unsupported("MOVE of an edited field of a table to itself", ln)  # GnuCOBOL edits it again
        if (k in ("edited", "num") or it.mask) and same and tuple(v[1][1]) == subs and not self.ibm:
            return ("assign", "raw", it.name, subs, ("load", "text", it.name, subs))  # GnuCOBOL leaves it alone
        if k in ("group", "text", "textj") and not self.ibm:
            v = self.constant_length(v)
        if v[0] == "text" and not self.ibm and (k in ("num", "edited") or it.mask):
            # the result of the function keeps the class of its argument
            kinds = [self.by_name()[x[2]].kind for x in all_loads(v[1]) if x[1] == "digits"]
            if (
                made_of(v[1], "digits")
                and (v[1][1] not in ("reverse", "trim") or any(x[2] or x[3] for x in kinds))
                or made_of(v[1], "text", lambda n: self.by_name()[n].kind[0] in ("group", "edited"))
            ):
                raise Unsupported("MOVE of a FUNCTION of a number, a group or an edited field to a number or an edited field", ln)
        if from_group and k == "textj":
            if self.ibm and (v[1][0].size != it.size or self.present_size(v[1][0], ln)[0] != "num"):
                raise Unsupported("MOVE of a group to a JUSTIFIED field (IBM)", ln)
            return ("assign", "move", it.name, subs, self.as_text(v, ln))
        if k == "group" or from_group:
            return self.move_group(v, it, subs, ln)
        return self.move_to_text(v, it, subs, ln) if k in ("text", "textj") else self.move_to_number(v, it, subs, ln)

    def move_to_part(self, v: tuple, it: Item, subs: tuple, rm: tuple, ln: int) -> tuple:
        """MOVE to a reference-modified field."""
        if v[0] == "expr":
            raise Unsupported("numeric expression as text", ln)
        if it.kind[0] == "textj" and v[0] != "fill":
            raise Unsupported("MOVE to a part of a JUSTIFIED field", ln)
        a, b = rm
        if b is None:
            b = self.rest(self.present_size(it, ln, receiving=True), a)
        return ("assign", "raw", it.name, subs, ("prim", "overlay", (("load", "text", it.name, subs), a, b, self.as_text(v, ln))))

    def move_group(self, v: tuple, it: Item, subs: tuple, ln: int) -> tuple:
        """MOVE from or to a group: the bytes are copied as they are."""
        if v[0] == "expr":
            raise Unsupported("numeric expression as text", ln)
        number = v[0] == "ref" and self.is_num(v[1])
        n = self.extent(it, True) if it.kind[0] == "group" else None
        x = ("load", "text", v[1][0].name, tuple(v[1][1])) if number else self.as_text(v, ln)
        if n is not None:
            x = ("prim", "overlay", (("load", "text", it.name, subs), ("num", 1, 0), n, x))
        return ("assign", "raw", it.name, subs, x)

    def move_to_text(self, v: tuple, it: Item, subs: tuple, ln: int) -> tuple:
        """MOVE to an alphanumeric field, edited or not."""
        if v[0] == "expr":
            raise Unsupported("numeric expression as text", ln)
        if it.kind[0] == "textj":
            if self.ibm and not self.ibm.guess and v[0] == "fill" and it.size % len(v[1]):
                raise Unsupported("MOVE ALL to a JUSTIFIED field (IBM)", ln)
            if not self.ibm and v[0] == "ref" and self.is_num(v[1]) and v[1][0].kind[4] in ZONED and v[1][0].kind[1] > it.size:
                raise Unsupported("MOVE of a number to a shorter JUSTIFIED field", ln)
        if it.mask and v[0] == "ref":  # the characters are edited one by one, from bytes that may already be written
            self.apart([self.loc((it, subs, None), True)], [self.load(v[1], "text")], ln)
        x = self.as_text(v, ln)
        if it.mask and self.ibm and v[0] == "fill" and v[1] not in (" ", "0"):
            raise Unsupported("MOVE of a figurative constant to an alphanumeric-edited field (IBM)", ln)
        if it.mask and v is self.all_literal:  # GnuCOBOL: ALL "literal" is not edited
            return ("assign", "raw", it.name, subs, x)
        return ("assign", "move", it.name, subs, ("prim", "edit_text", (x, ("str", it.mask))) if it.mask else x)

    def unedited(self, r: tuple) -> tuple:
        """The number that an edited field shows."""
        text, (_, pic, _, _, _, bwz, _) = self.load(r, "text"), r[0].kind
        if self.ibm or "V" in pic:
            return ("prim", "unedit_as", (text, ("str", pic), ("num", int(bwz), 0)))
        return ("prim", "unedit", (text,))

    def move_a_number(self, v: tuple, it: Item, subs: tuple, ln: int) -> tuple:
        """MOVE of a numeric field to a number or to an edited number."""
        if it.kind[-1] in FLOATS and v[1][0].kind == it.kind:  # the bytes, as they are
            return ("assign", "raw", it.name, subs, ("load", "text", v[1][0].name, tuple(v[1][1])))
        k = it.kind[0]
        kind = v[1][0].kind
        if same_digits(v[1][0], it, ln) and not self.ibm and k == "num" and kind[4] in ("disp", "lead", "sepT", "sepL") and (it.parent or v[1][0].parent):
            # GnuCOBOL copies the bytes; in a group they may not be digits
            return ("assign", "raw", it.name, subs, ("load", "text", v[1][0].name, tuple(v[1][1])))
        number = self.load(v[1])
        if number[:2] == ("load", "value") and k == "num" and not it.tens and copies_sign(it) and copies_sign(v[1][0]) and not self.ibm:
            return ("assign", "raw", it.name, subs, ("prim", "moved", (("load", "ref", *number[2:]), ("load", "ref", it.name, subs))))
        return ("assign", "move", it.name, subs, number)

    def check_literal(self, text: str, it: Item, ln: int) -> None:
        """The texts that were compared with GnuCOBOL: it does nothing at all for one that begins with $."""
        shown = (it.kind[4] in ("disp", "sepT", "sepL") or it.kind[4] == "lead" and it.kind[2] > 0) and not it.tens and it.kind[2] >= 0
        spaces = not text.strip(" ") and (it.kind[2] > 0 or it.kind[4] != "disp" or len(text) < it.kind[1])  # GnuCOBOL fills the field with them
        if (
            self.ibm
            or spaces
            or not shown
            or not 1 <= len(text) <= 18
            or text[0] == "$"
            or not (text.isascii() and text.isprintable())
            or self.p.dpc
            and "," in text
        ):
            raise Unsupported("MOVE text literal to numeric", ln)

    def move_to_number(self, v: tuple, it: Item, subs: tuple, ln: int) -> tuple:
        """MOVE to a number or to an edited number."""
        k = it.kind[0]
        if v[0] == "ref" and (v[1][0] is not it or v[1][2] is not None):
            self.apart([self.loc((it, subs, None))], [self.load((v[1][0], v[1][1], v[1][2]), "text")], ln)
        if v[0] == "fill":
            if v[1] == "0":
                return ("assign", "move", it.name, subs, ("num", 0, 0))
            if k == "edited" and v[1] == " ":
                return ("assign", "raw", it.name, subs, ("fill", " "))
            if v[1] in ("\0", "\xff") and k == "num" and it.kind[4] in ZONED and not self.ibm:
                return ("assign", "raw", it.name, subs, v)
            raise Unsupported("MOVE figurative to numeric", ln)
        if v[0] == "str":
            if re.fullmatch(r"\d+" if k == "num" else r"\d{1,18}", v[1]):
                return ("assign", "move", it.name, subs, ("num", int(v[1]), 0))
            if k == "num":
                self.check_literal(v[1], it, ln)
                if it.kind[2] == 0 and it.kind[4] == "disp":  # GnuCOBOL copies the characters, even those that are not digits
                    size = it.kind[1]
                    return ("assign", "raw", it.name, subs, ("str", v[1].rjust(size, "0")[-size:]))
            elif self.ibm or it.kind[6] or not re.fullmatch(r" *\d{1,18}\.\d{1,9}", v[1]):
                raise Unsupported("MOVE text literal to numeric", ln)
        if v[0] == "num":
            check_binary_move(v, it, ln)
            return ("assign", "move", it.name, subs, ("num", v[1], v[2]))
        if v[0] == "expr":
            if self.ibm and is_floating(v[1], self.by_name()):
                return ("assign", "move", it.name, subs, Floating(self.ibm.arith, self.by_name(), ln).stored(v[1], it.kind[4 if k == "edited" else 2]))
            return ("assign", "move", it.name, subs, v[1])
        if v[0] == "ref" and self.is_num(v[1]):
            return self.move_a_number(v, it, subs, ln)
        if v[0] == "ref" and v[1][2] is None and v[1][0].kind[0] == "edited":
            return ("assign", "move", it.name, subs, self.unedited(v[1]))
        decimals = it.kind[4] if k == "edited" else it.kind[2]
        whole = max(it.kind[1] - it.kind[2] + it.tens, 0) if k == "num" and it.kind[4] in ZONED else 38 - decimals  # none in P(2)9(3)
        whole, decimals = text_moved(v, ln) if it.kind[-1] in FLOATS else (whole, decimals)
        read = ("prim", "text_to_num", (self.as_text(v, ln), ("num", whole, 0), ("num", decimals, 0)))
        return digits_or_stop(it, ("assign", "move", it.name, subs, read))

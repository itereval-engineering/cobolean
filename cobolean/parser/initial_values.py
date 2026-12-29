"""78, CONSTANT and VALUE: the literals of the DATA DIVISION."""

from __future__ import annotations

import re

from cobolean.lexer import only_moved
from cobolean.parser.floats import with_exponent
from cobolean.parser.model import FIG, FLOATS, ZONED, Item, has_marks, ksize
from cobolean.parser.sign_over import refusal
from cobolean.parser.state import ParserState
from cobolean.parser.trees import numlit, shifted
from cobolean.source import Tok, Unsupported


class ValueParser(ParserState):
    """The literals of the DATA DIVISION."""

    def constant(self, name: str) -> None:
        """78 or CONSTANT: replaces the word everywhere after its definition."""
        if self.opt("CONSTANT"):
            self.opt("IS")
            self.opt("GLOBAL")
            self.opt("AS")
        else:
            self.need("VALUE", "VALUES")
            self.opt("IS")
        line, toks = self.line, []
        while not self.at("."):
            toks.append(self.next())
        literal = len(toks) == 1 and (toks[0].kind in ("str", "num") or toks[0].text in FIG)
        signed = len(toks) == 2 and toks[0].text in "+-" and toks[1].kind == "num"
        new = toks if literal or signed else [Tok(str(calculated(toks, line)), line, "num")]
        self.next()
        if any(map(with_exponent, toks)):  # GnuCOBOL takes 1.0E3 for 10 outside MOVE and VALUE
            for k, x in enumerate(self.t[self.i :], self.i):
                if new is not toks or x.kind == "pic" and f"({name})" in x.text or x.text == name and x.kind == "word" and not only_moved(self.t[:k]):
                    raise Unsupported("COMP-1/COMP-2", x.line, "constant like 1.0E3 outside MOVE and VALUE")
        self.t[self.i :] = [y for x in self.t[self.i :] for y in put_constant(x, name, new)]

    def init_value(self, it: Item, ln: int) -> tuple | None:
        """The initial content that a VALUE clause gives; None without one."""
        above = {getattr(x, "gsign", "") for x in it.chain()} & {"sepL", "sepT"}
        if not self.ibm and it.redefines and (above or it.kind[0] == "num" and it.kind[4] in ("sepT", "sepL")):  # GnuCOBOL sets it too
            if above or it.parent or it.value:
                raise refusal(ln)
            self.zeros.append(it)
        v, k = it.value, it.kind[0]
        if v is None:
            return ("str", it.mask.translate({66: " ", 65: " ", 88: " ", 57: " "})) if has_marks(it) and not self.ibm else None
        if k == "num":
            return self.initial_number(it, v, ln)
        if k == "edited" and v == ("fill", "0"):
            # the initial value is not edited, but GnuCOBOL applies BLANK WHEN ZERO
            return ("num", 0, 0) if it.kind[5] and not self.ibm else ("str", "0" * ksize(it.kind))
        if k == "edited":
            return v
        if v[0] == "num":
            digits = getattr(it, "digits", "")
            if self.ibm or not digits or k != "text" or it.mask:
                raise Unsupported("VALUE number on text", ln)
            return ("str", digits)
        if k == "textj" and v[0] == "str":  # VALUE ignores JUSTIFIED
            if len(v[1]) > it.kind[1]:
                raise Unsupported("VALUE longer than its field", it.line)
            return ("str", v[1].ljust(it.kind[1]))
        return v

    def occurrences(self, line: int) -> tuple[int, int]:
        """The smallest and the largest number of occurrences that OCCURS gives."""
        n = least = self.next()
        if n.kind != "num":
            raise Unsupported("OCCURS with constant", line)
        if self.opt("TO"):
            if self.token().kind != "num":
                raise Unsupported("OCCURS UNBOUNDED", line)
            n = self.next()
        if not int(n.text):  # GnuCOBOL gives no byte to the table
            raise Unsupported("OCCURS 0", line)
        return int(least.text), int(n.text)

    def check_condition(self, owner: Item, values: list[tuple], line: int) -> None:
        """GnuCOBOL takes digits BLANK WHEN ZERO for a plain number, when it sets their first value, if they have a level 88."""
        k = owner.kind
        if k[0] == "edited" and k[5] and not self.ibm and set(k[1]) == {"9"} and any(x not in (None, ("fill", " ")) for v in values for x in v):
            raise Unsupported("88 on digits BLANK WHEN ZERO", line)

    def initial_number(self, it: Item, v: tuple, ln: int) -> tuple:
        _, digits, scale, signed, usage = it.kind
        if v == ("fill", "0"):
            return ("num", 0, 0)
        if v[0] == "str" and not self.ibm and usage == "disp" and not scale and len(v[1]) == digits and re.fullmatch("[0-9]+", v[1]):
            return ("num", int(v[1]), 0)
        if v[0] != "num":
            raise Unsupported("VALUE text on numeric", ln)
        if not self.ibm and v[1] < 0 and not signed:
            raise Unsupported("VALUE does not fit", ln)
        if not self.ibm and usage in ("comp5", "compx", "index"):
            bits = 8 * ksize(it.kind) - signed
            if v[2] == scale and -(2**bits) <= v[1] < 2**bits:
                return v  # a binary field without truncation
        elif not self.ibm and usage in (*ZONED, "comp", "comp3"):  # the digits outside the picture are lost
            whole = shifted(v[1], v[2], scale)
            n = (abs(whole) % 10**digits) * (-1 if whole < 0 else 1)
            return ("num", n, scale) if n != whole or v[2] > scale else v
        if usage in FLOATS and len(str(abs(v[1]))) <= 18:
            return v
        if v[2] > scale or (v[1] < 0 and not signed) or abs(v[1]) >= 10 ** (digits - scale + v[2]):
            raise Unsupported("VALUE does not fit", ln)
        return v

    def lit_value(self) -> tuple:
        t = self.next()
        if t.kind == "str":
            return self.concat(t.text)
        if t.kind == "num":
            return numlit(t.text)
        if t.text in ("+", "-"):
            _, v, sc = numlit(self.next().text)
            return ("num", self.signed(t.text, v), sc)
        if t.text == "ALL":
            n = self.next()
            if n.kind != "str" and n.text not in FIG:
                raise Unsupported("syntax", n.line, f"text expected after ALL, found {n.text!r}")
            return ("fill", n.text if n.kind == "str" else FIG[n.text])
        if t.text in FIG:
            return ("fill", FIG[t.text])
        raise Unsupported("VALUE constant", t.line, t.text)

    def concat(self, s: str) -> tuple:
        while self.at("&"):
            self.next()
            n = self.next()
            if n.kind != "str":
                raise Unsupported("& concatenation", n.line)
            s += n.text
        return ("str", s)


def put_constant(x: Tok, name: str, value: list[Tok]) -> list[Tok]:
    """The token `x`, where the word `name` stands for `value`; a picture may have it between parentheses."""
    if x.kind == "word" and x.text == name:
        return [Tok(n.text, x.line, n.kind, x.area_a and k == 0, n.raw) for k, n in enumerate(value)]
    if x.kind == "pic" and f"({name})" in x.text:
        return [Tok(x.text.replace(f"({name})", f"({value[0].text})"), x.line, "pic", x.area_a)]
    return [x]


def calculated(toks: list[Tok], line: int) -> int:
    """The value of a constant expression: whole numbers, + - * and parentheses."""
    rest = [t.text if t.kind in ("num", "op") else "?" for t in toks] + ["end"]

    def factor() -> int:
        t = rest.pop(0)
        if t in ("+", "-"):
            return factor() if t == "+" else -factor()
        if t == "(":
            n = total()
            if rest.pop(0) == ")":
                return n
        elif t.isdigit():
            return int(t)
        raise Unsupported("CONSTANT form", line)

    def product() -> int:
        n = factor()
        while rest[0] == "*":
            rest.pop(0)
            n *= factor()
        return n

    def total() -> int:
        n = product()
        while rest[0] in ("+", "-"):
            n += product() if rest.pop(0) == "+" else -product()
        return n

    n = total()
    if rest != ["end"]:
        raise Unsupported("CONSTANT form", line)
    return n

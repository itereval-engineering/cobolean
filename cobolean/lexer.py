"""Logical lines -> tokens. TRUSTED."""

from __future__ import annotations

import re
from collections.abc import Iterator
from dataclasses import replace

from cobolean.lines import Line, logical_lines
from cobolean.source import Tok, Unsupported
from cobolean.sql_text import sql_text

WORD = re.compile(r"[A-Za-z0-9_\x80-\xff][A-Za-z0-9_\x80-\xff-]*")
NUM = re.compile(r"\d*\.\d+(?![A-Za-z0-9_]|-\S)|\d+(?![A-Za-z0-9_-])")
NUMC = re.compile(r"\d*,\d+(?![A-Za-z0-9_]|-\S)|\d+(?![A-Za-z0-9_-])")
FLOATING = re.compile(r"(\d*)[.,](\d*)E([+-]?\d+)", re.I)
LONGEST = 38  # digits of a number
END_OF_WORD = re.compile(r"[A-Za-z0-9_\x80-\xff-]+")
PICTURE = re.compile(r"(?:(?!==)\S)*")
#: what the end of a line and the next one, that continues it, would make together
HALVES = re.compile(r".(?:\*[*>]|[<>=][<>=])|[^\w-][XZNHB][\"']", re.I)
OPERATOR = re.compile(r"\*\*|>=(?!=)|<=|<>|[()=<>+\-*/:&]")  # not `>=` in ==<<TAG>>==
END_EXEC = re.compile(r"\bEND-EXEC\b", re.I)
WIDTH = 65  # columns 8 to 72


def only_moved(before: list[Tok]) -> bool:
    """The word after these ones is the literal of a MOVE or of a VALUE, maybe with a sign."""
    words = [t.text for t in before[-3:] if t.text not in ("+", "-")]
    return words[-1:] in (["MOVE"], ["VALUE"]) or words[-2:] == ["VALUE", "IS"]


def glue(text: str, i: int) -> str:
    """For COPY and REPLACE, GnuCOBOL reads -1 or the end of A,1 as one word, and a comma without a space after it as a word."""
    return text[i - 1] if i and (text[i - 1] in ",;" or text[i].isdigit() and text[i - 1] in "+-.") else ""


class Lexer:
    """Reads the lines from left to right. A literal, a PICTURE or an SQL statement changes how the rest is read."""

    def __init__(self, lines: list[Line], free: bool, comma: bool) -> None:
        self.lines, self.free = lines, free
        self.number = NUMC if comma else NUM
        self.toks: list[Tok] = []
        self.open: tuple[str, str, str] | None = None  # (quote, text, prefix) of a literal continued on the next line
        self.open_line = 0
        self.expect_pic = False
        self.sql: str | None = None  # the text of an EXEC SQL statement, kept as it is
        self.sql_line = 0
        self.after_comma = False
        self.n, self.text, self.i = 0, "", 0  # the line being read, and the place in it
        self.in_area_a = False
        self.goes_on = False  # the next line continues this one

    def add(self, text: str, kind: str, raw: str = "", hexadecimal: bool = False, quote: str = "") -> None:
        """One more token, at the current line."""
        self.toks.append(Tok(text, self.n, kind, self.in_area_a, raw, hexadecimal, quote, "," if self.after_comma else ""))
        self.in_area_a = self.after_comma = False

    def read(self) -> list[Tok]:
        """All the tokens."""
        for k, (n, text, continues) in enumerate(self.lines):
            self.n, self.text, self.i = n, text, 0
            self.in_area_a = not self.free and len(text) - len(text.lstrip()) < 4
            self.goes_on = k + 1 < len(self.lines) and self.lines[k + 1][2]
            if continues and self.sql is None:
                self.join(next((x for x in reversed(self.lines[:k]) if x[1].strip()), self.lines[k - 1]))
            elif self.open is not None:
                raise Unsupported("unterminated literal", n)
            end = -1
            while self.i < len(self.text):
                start, known = self.i, len(self.toks)
                self.step()
                if len(self.toks) > known:
                    self.toks[known].touches = start == end
                    self.toks[known].glue = glue(self.text, start)
                    end = self.i
        if self.open is not None:
            raise Unsupported("unterminated literal", self.open_line)
        return self.toks

    def join(self, before: Line) -> None:
        """The start of a continuation line."""
        self.i = len(self.text) - len(self.text.lstrip())
        self.in_area_a = False
        if self.open is not None:
            quote, so_far, prefix = self.open
            if self.text[self.i : self.i + 1] != quote:
                raise Unsupported("continued literal", self.n)
            self.i += 1
            self.literal(quote, prefix, so_far)
        elif len(before[1]) >= WIDTH and before[1][-1] in "\"'" and self.text[self.i : self.i + 1] == before[1][-1]:
            raise Unsupported("continued literal", self.n)  # GnuCOBOL reads the two quotes as one inside the literal
        elif self.halves(before[1].rstrip()):
            raise Unsupported("continued word", self.n)
        elif self.toks and self.toks[-1].kind in ("word", "num") and (m := END_OF_WORD.match(self.text, self.i)):
            self.join_word(m[0], before)

    def halves(self, before: str) -> bool:
        """The two lines cut a number or a sign: GnuCOBOL reads `1.` and `5` as 1.5."""
        point = "," if self.number is NUMC else "."
        after = self.text[self.i : self.i + 2]
        number = before.endswith(point) and after[:1].isdigit() or before[-1:].isdigit() and after[:1] == point and after[1:].isdigit()
        return number or HALVES.match(before[-2:].rjust(2) + after) is not None

    def join_word(self, rest: str, before: Line) -> None:
        """The two parts are one word."""
        last = self.toks[-1]
        alone = before[0] == last.line and before[1].rstrip().endswith(last.raw)
        if not alone or last.kind != "word" or self.expect_pic or not WORD.fullmatch(last.raw + rest):
            raise Unsupported("continued word", self.n)
        last.raw += rest
        last.text = last.raw.upper()
        if last.text in ("PIC", "PICTURE", "SQL"):
            raise Unsupported("continued word", self.n)
        self.i += len(rest)

    def step(self) -> None:
        """Read one token, or skip what separates two."""
        text, c = self.text, self.text[self.i]
        if self.sql is not None:
            self.sql_part()
        elif c.isspace():
            self.i += 1
        elif text.startswith("*>", self.i):
            self.i = len(text)
        elif self.expect_pic:
            self.picture()
        elif text.startswith("==", self.i):
            self.add("==", "op")
            self.i += 2
        elif c in "\"'":
            self.i += 1
            self.literal(c, "")
        elif c.upper() in "XZNHB" and text[self.i + 1 : self.i + 2] in ("'", '"'):
            quote = text[self.i + 1]
            self.i += 2
            self.literal(quote, c.upper())
        elif c in ",;" and (self.i + 1 >= len(text) or text[self.i + 1].isspace()):
            self.i += 1
            self.after_comma = True
        else:
            self.number_word_or_sign(c)

    def floating(self, m: re.Match) -> None:
        """1.5E3 is 1500, and 1.5E-3 is 0.0015: GnuCOBOL takes such a literal as the decimal number that it is."""
        whole, decimals, exponent = m[1], m[2], int(m[3])
        mark = m[0][len(whole)]
        rest = self.text[m.end() : m.end() + 1]
        if not decimals or not whole or (mark == ",") != (self.number is NUMC) or abs(exponent) > LONGEST or WORD.match(rest) or rest == "-":
            raise Unsupported("COMP-1/COMP-2", self.n, "this form of floating-point literal")
        digits, scale = whole + decimals, len(decimals) - exponent
        if scale < 0 and not only_moved(self.toks):  # GnuCOBOL compares a number with 1.0E3 as if this were 10
            raise Unsupported("COMP-1/COMP-2", self.n, "literal like 1.0E3 outside MOVE and VALUE; 1.000E3 is accepted")
        digits = digits + "0" * -scale if scale < 0 else digits.rjust(scale + 1, "0")
        if len(digits) > LONGEST:
            raise Unsupported("COMP-1/COMP-2", self.n, "floating-point literal of more than 38 digits")
        self.add(f"{digits[:-scale]}.{digits[-scale:]}" if scale > 0 else digits, "num", m[0])
        self.i = m.end()

    def number_word_or_sign(self, c: str) -> None:
        """What is neither quoted nor a separator."""
        if m := FLOATING.match(self.text, self.i):
            self.floating(m)
        elif m := self.number.match(self.text, self.i):
            self.add(m[0].replace(",", "."), "num", m[0])
            self.i = m.end()
        elif m := WORD.match(self.text, self.i):
            self.i = m.end()
            self.word(m[0])
        elif c == ".":
            self.add(".", "dot")
            self.i += 1
        elif m := OPERATOR.match(self.text, self.i):
            self.operator(m[0])
        elif c == ",":
            self.i += 1
            self.after_comma = True
        else:
            raise Unsupported("character " + repr(c), self.n)

    def word(self, raw: str) -> None:
        """A word, which may announce an SQL statement or a PICTURE."""
        word = raw.upper()
        self.add(word, "word", raw)
        if word == "SQL" and len(self.toks) > 1 and self.toks[-2].text in ("EXEC", "EXECUTE"):
            self.sql, self.sql_line = "", self.n
        self.expect_pic = word in ("PIC", "PICTURE")

    def operator(self, op: str) -> None:
        """An operator; a sign remembers the space before it and the number after it."""
        if op == "-" and self.toks and self.toks[-1].quote in ("'", '"') and self.text[self.i - 1 : self.i] in ("'", '"'):
            op = "&"  # GnuCOBOL joins two literals with a `-` against the first one
        self.add(op, "op")
        around = self.text[self.i - 1 : self.i].isspace() and self.text[self.i + 1 : self.i + 2].isdigit()
        if op in "+-" and not self.toks[-1].before and around:
            self.toks[-1].before = " "
        self.i += len(op)

    def picture(self) -> None:
        """The characters of a PICTURE, up to a space."""
        m = PICTURE.match(self.text, self.i)
        assert m is not None  # the pattern accepts the empty text
        w, self.i = m[0], m.end()
        if w.upper() == "IS":
            return
        dot = w.endswith(".")
        self.add((w[:-1] if dot or w[-1:] in (",", ";") else w).upper(), "pic")  # one separator; `9,.` ends with a comma
        if dot:
            self.add(".", "dot")
        self.expect_pic = False

    def sql_part(self) -> None:
        """The part of an SQL statement that is on this line."""
        m = END_EXEC.search(self.text[self.i :])
        end = self.i + m.start() if m else len(self.text)
        self.sql = f"{self.sql}\n{self.text[self.i : end]}"
        self.i = end
        if m:
            self.toks.append(Tok(sql_text(self.sql, self.sql_line), self.sql_line, "sql"))
            self.add("END-EXEC", "word", "END-EXEC")
            self.i, self.sql = end + len(m[0]), None

    def literal(self, quote: str, prefix: str, so_far: str = "") -> None:
        """Read up to the closing quote; two quotes stand for one."""
        self.open = None
        while self.i < len(self.text):
            c = self.text[self.i]
            self.i += 1
            if c == quote:
                if self.text[self.i : self.i + 1] != quote:
                    self.close(quote, prefix, so_far)
                    return
                self.i += 1
            so_far += c
        if not self.goes_on:
            raise Unsupported("unterminated literal", self.n)
        padding = "" if self.free else " " * max(0, 65 - len(self.text))
        self.open, self.open_line = (quote, so_far + padding, prefix), self.n

    def close(self, quote: str, prefix: str, text: str) -> None:
        """The token of a literal that is complete."""
        if prefix == "H":  # a number written in hexadecimal
            if not re.fullmatch(r"[0-9A-Fa-f]{1,16}", text):
                raise Unsupported("hex literal", self.n)
            self.add(str(int(text, 16)), "num")
            return
        if prefix == "X":
            try:
                text = bytes.fromhex(text).decode("latin-1")
            except ValueError as error:
                raise Unsupported("hex literal", self.n) from error
        elif prefix == "Z":  # a text that ends with a byte 0
            text += "\0"
        elif prefix:
            raise Unsupported(f'{prefix}"..." literal', self.n)
        self.add(text or " ", "str", "" if text else '""', prefix == "X", prefix + quote)  # GnuCOBOL: "" is one space


def with_constants(toks: list[Tok], constants: list[tuple[int, str, str]]) -> Iterator[Tok]:
    """The tokens, where the name of a constant gives way to its value after the line that defines it."""
    names = [name for _, name, _ in constants]
    for at, name, _ in constants:
        if names.count(name) > 1:
            raise Unsupported("directive >>", at)
    values = {name: (at, value) for at, name, value in constants}
    for t in toks:
        at, value = values.get(t.text, (0, "")) if t.kind == "word" else (0, "")
        if not value or t.line <= at:
            yield t
        elif value.isdigit():
            yield Tok(value, t.line, "num", t.area_a, value)
        else:
            yield Tok(value[1:-1] or " ", t.line, "str", t.area_a)


def joined(toks: list[Tok]) -> list[Tok]:
    """The tokens, where literals with `&` between them are one literal."""
    out: list[Tok] = []
    for t in toks:
        if t.kind == "str" and len(out) > 1 and out[-1].text == "&" and out[-1].kind == "op" and out[-2].kind == "str" and out[-2].hex == t.hex:
            out.pop()
            out[-1] = replace(out[-1], text=out[-1].text + t.text, raw="")
        else:
            out.append(t)
    return out


def tokenize(src: str, free: bool, comma: bool = False) -> list[Tok]:
    """`comma`: DECIMAL-POINT IS COMMA; numbers are returned with a point."""
    lines, constants = logical_lines(src, free)
    return list(with_constants(Lexer(lines, free, comma).read(), constants))

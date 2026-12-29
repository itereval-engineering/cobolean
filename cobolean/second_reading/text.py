"""The words of a source, read again from its characters: columns, comments, continuation, literals, pictures.

The first reading cuts the source into lines, then matches patterns. This one goes through the characters once. The directives are followed
in `directives`; a source with one that is not known there is not read twice."""

from __future__ import annotations

import re
from collections.abc import Callable, Iterator
from functools import lru_cache
from itertools import pairwise

from cobolean.second_reading.directives import Directives, Unknown
from cobolean.source import Tok, Unsupported

QUOTES = "\"'"
SIGNS = ("**", ">=", "<=", "<>", "==", "(", ")", "=", "<", ">", "+", "-", "*", "/", ":", "&")
#: of a literal in floating point
EXPONENT = re.compile(r"[Ee]([+-]?\d+)")
#: paragraphs of the IDENTIFICATION DIVISION that hold comments
ENTRIES = {"AUTHOR", "INSTALLATION", "DATE-WRITTEN", "DATE-COMPILED", "DATE-MODIFIED", "SECURITY", "REMARKS"}
AFTER_ENTRIES = {"ENVIRONMENT", "DATA", "PROCEDURE", "CONFIGURATION", "INPUT-OUTPUT", "PROGRAM-ID"}

Read = tuple[str, str, int, bool]  # (text, kind, line, a comma or a semicolon before it)


#: the characters that a word may have
LETTERS = {chr(n) for n in range(256) if n >= 128 or chr(n).isalnum()} | {"_", "-"}
SPACES = re.compile(r"\s*")


def first_word(s: str) -> str:
    found = re.match(r"\s*([A-Za-z-]+)", s)
    return found[1].upper() if found else ""


def useful_lines(text: str, free: bool, debugging: Callable[[], bool]) -> Iterator[tuple[int, str, bool]]:
    """(number, its columns that count, whether it continues the line before). `debugging`: whether a line with a D in column 7 is compiled,
    asked when the words of the lines before are known."""
    entry, directives = False, Directives(free)
    for n, raw in enumerate(text.split("\n"), 1):
        line = raw.rstrip("\r").expandtabs(8)
        if re.match(r"\s*>>\s*D(?!EFINE\b|ISPLAY\b)[A-Z]*(?![\w-])", line if directives.free else line[6:], re.I) and directives.counts():
            if debugging():
                raise Unknown
            continue
        if directives.leaves_out(line):
            continue
        free = directives.free
        mark = " " if free else line[6:7]
        if mark == "$":
            raise Unknown
        if (line if free else line[6:]).lstrip().startswith("*>") or mark in ("*", "/", "") or mark in "dD" and not debugging():
            continue
        body = line if free else line[7:72].ljust(65)
        word = first_word(body)
        if word in ENTRIES and body.lstrip()[len(word) :].lstrip().startswith("."):
            entry = True
        elif entry:
            entry = word not in AFTER_ENTRIES if free else not body[:4].strip()
        if not entry:
            yield n, body, mark == "-"
    directives.ends()


class Characters:
    """Cuts the characters into words."""

    def __init__(self, text: str, free: bool, comma: bool) -> None:
        self.lines: list[tuple[int, str, bool]] = []  # those reached so far
        self.source = useful_lines(text, free, self.compiles)
        self.left_out = False  # a debugging line is taken for a comment
        self.point = "," if comma else "."
        self.k, self.i, self.line = 0, 0, ""
        self.found: list[Read] = []
        self.spaced = False
        self.sql: list[str] = []  # the texts of EXEC SQL

    def debugging(self) -> bool:
        """The clause DEBUGGING MODE is among the words read so far. DEBUGGING is a reserved word: nothing else has these two."""
        return any(a[:2] == ("DEBUGGING", "word") and b[:2] == ("MODE", "word") for a, b in pairwise(self.found))

    def compiles(self) -> bool:
        self.left_out |= not (asked := self.debugging())
        return asked

    def reaches(self, k: int) -> bool:
        """Whether there is a line `k`. A line is looked at only when those before are read, because their words may change what it is."""
        while len(self.lines) <= k and (line := next(self.source, None)):
            self.lines.append(line)
        return k < len(self.lines)

    def rest(self) -> str:
        return self.line[self.i :]

    def give(self, text: str, kind: str, line: int = 0) -> None:
        self.found.append((text, kind, line or self.lines[self.k][0], self.spaced))
        self.spaced = False

    def next_line(self) -> None:
        if not self.reaches(self.k + 1):
            raise Unknown
        self.k, self.i = self.k + 1, 0
        self.line = self.lines[self.k][1]

    def last(self) -> str:
        return self.found[-1][0] if self.found and self.found[-1][1] == "word" else ""

    def read(self) -> list[Read]:
        while self.reaches(self.k):
            if self.i == 0:
                self.line = self.lines[self.k][1]
            if self.i == 0 and self.lines[self.k][2] and self.found:
                self.i = len(self.line) - len(self.line.lstrip())
                self.word_goes_on()
            while (start := SPACES.match(self.line, self.i).end()) < len(self.line):  # ty: ignore[missing-union-attribute]
                self.i = start
                self.one()
            self.k, self.i = self.k + 1, 0
        return self.found

    def word_goes_on(self) -> None:
        """A continuation line that no literal needs: its first word is the end of the last one."""
        text, kind, line, spaced = self.found[-1]
        before = next((x[1].rstrip() for x in reversed(self.lines[: self.k]) if x[1].strip()), "")
        pair = before[-1:] + self.rest()[:1]
        if pair[1:].isdigit() and pair[0] in ".," or pair[:1].isdigit() and pair[1:] and pair[1] in ".," and self.rest()[1:2].isdigit():
            raise Unsupported("second reading", self.lines[self.k][0], "a number cut between two lines")
        if pair in ("**", "*>", ">=", "<=", "<>", "=="):
            raise Unsupported("second reading", self.lines[self.k][0], "a sign cut between two lines")
        if pair in ("''", '""') and len(before) == 65:
            raise Unsupported("second reading", self.lines[self.k][0], "a quote in column 72 and one on the next line")
        if kind == "word" and self.rest()[:1] in LETTERS:
            self.found[-1] = text + self.run().upper(), kind, line, spaced

    def run(self) -> str:
        """The characters of a word that follow."""
        line, start = self.line, self.i
        while self.i < len(line) and line[self.i] in LETTERS:
            self.i += 1
        return line[start : self.i]

    def digits(self) -> str:
        line, start = self.line, self.i
        while line[self.i : self.i + 1].isdigit():
            self.i += 1
        return line[start : self.i]

    def one(self) -> None:
        """A word, a sign, or a separator."""
        c, after = self.line[self.i], self.line[self.i + 1 : self.i + 2]
        if c == "*" and after == ">":
            self.i = len(self.line)
        elif self.last() in ("PIC", "PICTURE"):
            self.picture()
        elif c in QUOTES:
            self.literal("", c)
        elif c.upper() in "XZNHB" and after and after in QUOTES:
            self.i += 1
            self.literal(c.upper(), after)
        elif c == self.point and after.isdigit():
            self.i += 1
            self.give("." + self.digits(), "num")
        elif c in ",;":
            self.i += 1
            self.spaced = True
        elif c == ".":
            self.i += 1
            self.give(".", "dot")
        elif c in LETTERS and c != "-":
            self.word()
        else:
            self.sign()

    def word(self) -> None:
        text = self.run()
        after = self.rest()[1:2]
        if text.isdigit() and self.rest()[:1] == self.point and after.isdigit():
            self.i += 1
            text = f"{text}.{self.digits()}"
            text = self.with_exponent(text)
        self.give(text.upper(), "num" if text.replace(".", "").isdigit() else "word")
        if self.last() == "SQL" and len(self.found) > 1 and self.found[-2][0] in ("EXEC", "EXECUTE"):
            self.statement_of_sql()

    def with_exponent(self, text: str) -> str:
        """1.5E-3: the point moves by as many digits as the exponent says."""
        if not (m := EXPONENT.match(self.line, self.i)):
            return text
        self.i = m.end()
        whole, _, decimals = text.partition(".")
        n = int(m[1])
        if n < 0:
            whole = whole.zfill(1 - n)
            whole, decimals = whole[:n], whole[n:] + decimals
        else:
            decimals = decimals.ljust(n, "0")
            whole, decimals = whole + decimals[:n], decimals[n:]
        return f"{whole}.{decimals}" if decimals else whole

    def statement_of_sql(self) -> None:
        """Up to END-EXEC, that the first reading keeps as one word."""
        line = self.lines[self.k][0]
        asked = ""
        while not (m := re.search(r"\bEND-EXEC\b", self.rest(), re.I)):
            asked += self.rest() + "\n"
            self.next_line()
        self.sql.append(asked + self.rest()[: m.start()])
        self.i += m.start()
        self.give("", "sql", line)

    def sign(self) -> None:
        s = next((x for x in SIGNS if self.rest().startswith(x)), "")
        if s == ">=" and self.rest().startswith(">=="):
            s = ">"
        if not s:
            raise Unknown
        if s == "-" and self.found and self.found[-1][1] == "str" and not self.line[: self.i].endswith(" ") and self.i:
            s = "&"  # GnuCOBOL joins two literals with a hyphen that touches the first one
        self.i += 1 if s == "&" else len(s)
        self.give(s, "op")

    def picture(self) -> None:
        """Up to a space; the period, the comma or the semicolon at the end is a separator."""
        text = re.split(r"\s|==", self.rest(), maxsplit=1)[0]
        self.i += len(text)
        if text.upper() == "IS":
            return
        body = text[:-1] if text[-1:] in (".", ",", ";") else text
        self.give(body.upper(), "pic")
        if text.endswith("."):
            self.give(".", "dot")

    def literal(self, prefix: str, quote: str) -> None:
        """Up to the closing quote, on the next lines too; a doubled quote is one character."""
        self.i += 1
        text = ""
        while True:
            end = self.line.find(quote, self.i)
            if end >= 0:
                text += self.line[self.i : end]
                self.i = end + 1
                if self.rest()[:1] != quote:
                    break
                text += quote
                self.i += 1
                continue
            text += self.rest()
            self.next_line()
            if not self.lines[self.k][2] or not self.line.lstrip().startswith(quote):
                raise Unknown
            self.i = self.line.index(quote) + 1
        self.give(*valued(prefix, text))


@lru_cache(maxsize=256)
def reading(text: str, free: bool, comma: bool) -> Characters:
    """The words of a text, read once for all those who ask for them."""
    found = Characters(text, free, comma)
    found.read()
    return found


def valued(prefix: str, text: str) -> tuple[str, str]:
    if prefix == "H":
        return str(int(text, 16)), "num"
    if prefix == "X":
        text = bytes.fromhex(text).decode("latin-1")
    return (text + "\0" * (prefix == "Z") or " "), "str"


def confirmed(toks: list[Tok], text: str, free: bool, comma: bool) -> list[Tok]:
    """The words of the first reading, or a refusal if the second one does not find the same."""
    try:
        words = reading(text, free, comma).found
    except (Unknown, ValueError):
        return toks
    found = [("" if t.kind == "sql" else t.text, t.kind, t.line, t.before == ",") for t in toks]
    for mine, theirs in zip([*words, ("the end", "", 0, False)], [*found, ("the end", "", 0, False)], strict=False):
        if mine != theirs:
            raise Unsupported("two readings differ", theirs[2] or mine[2], f"{mine[0]} in one reading, {theirs[0]} in the other")
    if comma != with_comma([x[0] for x in words]) and "DIVISION" in [x[0] for x in words]:
        raise Unsupported("two readings differ", 0, "DECIMAL-POINT IS COMMA")
    return toks


def with_comma(words: list[str]) -> bool:
    k = words.index("DECIMAL-POINT") if "DECIMAL-POINT" in words else len(words)
    return "COMMA" in words[k + 1 : k + 3]

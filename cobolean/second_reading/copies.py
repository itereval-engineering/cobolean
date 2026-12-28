"""COPY, REPLACING and REPLACE, done again from the text of the program and of its copybooks.

The first reading replaces the marks in the lines of a copybook, then the other words in the list of its words. This one cuts every text
into small pieces, remembers which ones touch, replaces the pieces, puts them side by side, and reads the result again."""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import replace

from cobolean.second_reading.pieces import Joined, Piece, Pieces, checked
from cobolean.second_reading.text import Read, Unknown, reading
from cobolean.source import Tok, Unsupported

INCLUDE = re.compile(r"\s*INCLUDE\s+['\"]?([^\s'\"]+)['\"]?\s*", re.I)


Pair = tuple[str, list[Piece], list[Piece]]  # ("", LEADING or TRAILING; what is replaced; what replaces it)
Library = Callable[[str, bool], tuple[str, bool]]  # (name, asked by EXEC SQL) -> (text of the copybook, whether it is in free format)


def pairs(ps: list[Piece]) -> list[Pair]:
    """What REPLACING or REPLACE asks for."""
    found, i = [], 0

    def operand(i: int) -> tuple[list[Piece], int]:
        if not marked(ps, i):
            end = i + 1
            while end < len(ps) and ps[end].touches:  # 1.5, or -1
                end += 1
            return ps[i:end], end
        end = i = i + 2
        while not marked(ps, end):
            end += 1
        return ps[i:end], end + 2

    while i < len(ps):
        way = ps[i].text.upper() if ps[i].says("LEADING", "TRAILING") else ""
        start = i + bool(way)
        old, i = operand(start)
        if not old or old[0].against in (",", ";") and not old[0].text[:1].isdigit() or marked(ps, start) and ps[i - 2].against in (",", ";"):
            raise Unsupported("COPY REPLACING of a comma")
        if not ps[i].says("BY"):
            raise Unknown
        start = i + 1
        new, i = operand(start)
        if old[0].says(":", "(") and marked(ps, start) and not (ps[start + 2].touches and ps[i - 2].touches):
            raise Unsupported("COPY REPLACING of a mark by a text with a space at its end")
        found.append((way, old, new))
    return found


def marked(ps: list[Piece], i: int) -> bool:
    """The two signs == stand there."""
    if i >= len(ps):
        raise Unknown
    return i + 1 < len(ps) and ps[i].says("=") and ps[i + 1].says("=") and ps[i + 1].touches


def replaced(ps: list[Piece], asked: list[Pair]) -> list[Piece]:
    """At each place, the first pair that fits; what it puts there is not looked at again."""
    out: list[Piece] = []
    i, joined, last = 0, True, 0  # `last`: the end of the last text replaced; `joined`: false when a text that disappeared had a space before it
    check_literals(ps, asked)
    while i < len(ps) and asked:
        fits = next(filter(None, (fitting(ps, i, x) for x in asked)), None)
        if fits and any(begun(ps, last, i, old) for way, old, _ in asked if not way):
            raise Unsupported("REPLACING with texts that begin alike")
        new, taken = fits or ([ps[i]], 1)
        last = i + taken if fits else last
        if fits:
            new = [replace(p, made=True) for p in new]
        if new:
            out += [replace(new[0], touches=ps[i].touches and joined, spaced=ps[i].spaced or new[0].spaced), *new[1:]]
        joined = bool(new) or joined and ps[i].touches
        i += taken
    return out if asked else ps


def check_literals(ps: list[Piece], asked: list[Pair]) -> None:
    """For GnuCOBOL, "A""B" is two literals."""
    wanted = [p.whole[0].upper() for _, old, _ in asked for p in old if p.whole]
    for text in (p.whole[0].upper() for p in ps if p.whole and p.whole[1] == "str"):
        if any(f"{x}{q}" in text and text.startswith(f"{x}{q}") or f"{q}{x}{q}" in text or text.endswith(f"{q}{x}") for x in wanted for q in "\"'"):
            raise Unsupported("REPLACING a part of a literal")


def begun(ps: list[Piece], last: int, i: int, old: list[Piece]) -> bool:
    """A text to replace begins before `i` and goes on until it: GnuCOBOL may then miss what fits at `i`."""
    keys = [p.key for p in old]
    return any([p.key for p in ps[k:i]] == keys[: i - k] for k in range(max(last, i - len(old) + 1), i))


def check_ends(ps: list[Piece], i: int, old: list[Piece]) -> None:
    """GnuCOBOL does not cut a number from its sign, nor at its point or its comma, and does not replace twice."""
    found, (after, last) = ps[i : i + len(old)], [*ps[i + len(old) :], Piece(""), Piece("")][:2]
    number = found[-1].text.isdigit()
    cuts = after.text[:1].isdigit() and (after.against in ("+", "-", ".") or after.against == "," and number)
    cuts |= number and after.text == "." and after.touches and last.against == "."
    if cuts or found[0].text[:1].isdigit() and found[0].against != old[0].against or [p.against for p in found[1:]] != [p.against for p in old[1:]]:
        raise Unsupported("REPLACING a part of a number")
    if any(p.made for p in found):
        raise Unsupported("REPLACING what another COPY REPLACING wrote")


def fitting(ps: list[Piece], i: int, pair: Pair) -> tuple[list[Piece], int] | None:
    """(what comes there, the number of pieces that it replaces)"""
    way, old, new = pair
    if not way:
        same = [p.key for p in ps[i : i + len(old)]] == [p.key for p in old]
        if same and old:
            check_ends(ps, i, old)
        return (new, len(old)) if same and old else None
    part, put, text = "".join(p.text for p in old).upper(), "".join(p.text for p in new), ps[i].text
    if ps[i].whole or way == "LEADING" and not text.upper().startswith(part) or way == "TRAILING" and not text.upper().endswith(part):
        return None
    if ps[i].made:
        raise Unsupported("REPLACING what another COPY REPLACING wrote")
    text = put + text[len(part) :] if way == "LEADING" else text[: len(text) - len(part)] + put
    return ([Piece(text)] if text else []), 1


class Copies:
    """A program with its copybooks."""

    def __init__(self, library: Library, comma: bool) -> None:
        self.library, self.comma, self.found = library, comma, False

    def pieces(self, text: str, free: bool, depth: int = 0) -> list[Piece]:
        """The text with its COPY statements done."""
        reader = Pieces(text, free, self.comma)
        reader.read()
        ps, out, i = reader.pieces, [], 0
        if depth > 9:
            raise Unknown
        while i < len(ps):
            asked = INCLUDE.fullmatch(ps[i + 2].sql) if ps[i].says("EXEC") and i + 2 < len(ps) else None
            if asked:
                out += self.pieces(*self.library(asked[1], True), depth + 1)
                i += 4
                i += i < len(ps) and ps[i].says(".")
            elif ps[i].says("COPY"):
                copied, i = self.copy(ps, i + 1, depth)
                out += copied
            else:
                out.append(ps[i])
                i += 1
                continue
            self.found = True
        return out

    def copy(self, ps: list[Piece], i: int, depth: int) -> tuple[list[Piece], int]:
        """What takes the place of a COPY, whose name is at `i`, and the place after its period."""
        end, inside = i, False
        while end < len(ps) and (inside or not ps[end].says(".")):
            both = marked(ps, end)
            inside ^= both
            end += 1 + both
        literal = ps[i].whole
        name = literal[0] if literal else ps[i].text
        clauses = ps[i + 1 : end]
        if clauses and clauses[0].says("OF", "IN"):
            clauses = clauses[2:]
        if clauses and clauses[0].says("SUPPRESS"):
            clauses = clauses[1:]
        if clauses and not clauses[0].says("REPLACING"):
            raise Unknown
        ps, asked = self.pieces(*self.library(name, False), depth + 1), pairs(clauses[1:])
        if asked and any(p.says("REPLACE") for p in ps):
            raise Unsupported("COPY REPLACING of a copybook with REPLACE")
        return replaced(ps, asked), end + 1

    def replacements(self, ps: list[Piece]) -> list[Piece]:
        """The REPLACE statements, each one up to the next."""
        out: list[Piece] = []
        asked: list[Pair] = []
        start = i = 0
        while i < len(ps):
            begins = ps[i].says("REPLACE") and (i == 0 or ps[i - 1].says(".")) and i + 1 < len(ps)
            if not begins or not (ps[i + 1].says("OFF", "LEADING", "TRAILING") or marked(ps, i + 1)):
                i += 1
                continue
            out += replaced(ps[start:i], asked)
            end, inside = i, False
            while end < len(ps) and (inside or not ps[end].says(".")):
                both = marked(ps, end)
                inside ^= both
                end += 1 + both
            asked = [] if ps[i + 1].says("OFF") else pairs(ps[i + 1 : end])
            start = i = end + 1
            self.found = True
        return out + replaced(ps[start:], asked)


class Replacing(Exception):
    """A replacement is asked for: the words are not enough, and the pieces of the text are needed."""


class Splices:
    """A program with its copybooks, when nothing is replaced: their words take the place of the statement."""

    def __init__(self, library: Library, comma: bool) -> None:
        self.library, self.comma, self.found = library, comma, False

    def words(self, text: str, free: bool, depth: int = 0) -> list[Read]:
        if depth > 9:
            raise Unknown
        source = reading(text, free, self.comma)
        ws, sql, out, i = source.found, iter(source.sql), [], 0
        while i < len(ws):
            word, kind = ws[i][:2]
            asked = INCLUDE.fullmatch(next(sql)) if kind == "sql" else None
            if asked:  # EXEC SQL is already in `out`
                del out[-2:]
                out += self.words(*self.library(asked[1], True), depth + 1)
                i += 2
                i += i < len(ws) and ws[i][1] == "dot"
                self.found = True
            elif kind == "word" and word == "COPY":
                end = next((k for k in range(i, len(ws)) if ws[k][1] == "dot"), len(ws))
                clauses = [w[0] for w in ws[i + 2 : end]]
                clauses = clauses[2:] if clauses[:1] in (["OF"], ["IN"]) else clauses
                if clauses not in ([], ["SUPPRESS"]):
                    raise Replacing
                out += self.words(*self.library(ws[i + 1][0], False), depth + 1)
                i = end + 1
                self.found = True
            elif kind == "word" and word == "REPLACE" and (not out or out[-1][1] == "dot"):
                raise Replacing
            else:
                out.append(ws[i])
                i += 1
        return out


def with_copybooks(text: str, library: Library, free: bool, comma: bool) -> list[Read] | None:
    """The words of the program; None if it has neither COPY nor REPLACE."""
    try:
        splices = Splices(library, comma)
        found = splices.words(text, free)
        return found if splices.found else None
    except Replacing:
        copies = Copies(library, comma)
        ps = copies.replacements([replace(p, made=False) for p in checked(copies.pieces(text, free))])
        return Joined(checked(ps), comma).read() if copies.found else None


def without_debugging(library: Library, text: str, free: bool, comma: bool) -> Library:
    """GnuCOBOL follows DEBUGGING MODE into the copybooks and out of them. Here each file is read alone, so that this is refused."""
    asked = reading(text, free, comma).debugging()

    def found(name: str, sql: bool) -> tuple[str, bool]:
        copybook, its_format = library(name, sql)
        try:
            source = reading(copybook, its_format, comma)
        except (Unknown, ValueError):  # only a part of a sentence, or a directive
            return copybook, its_format
        if any(w[:2] == ("DEBUGGING", "word") for w in source.found) or asked and source.left_out:
            raise Unsupported("second reading", 0, f"debugging lines and the copybook {name}")
        return copybook, its_format

    return found


def confirmed_copies(toks: list[Tok], text: str, library: Library, free: bool, comma: bool) -> list[Tok]:
    """The words of the program with its copybooks, or a refusal if the second reading does not find the same."""
    if not re.search(r"\b(COPY|INCLUDE|REPLACE)\b", text, re.I):
        return toks
    try:
        words = with_copybooks(text, without_debugging(library, text, free, comma), free, comma)
    except (Unknown, ValueError, IndexError):
        return toks
    if words is None:
        return toks
    end = ("the end", "", False)
    theirs = [("" if t.kind == "sql" else t.text, t.kind, t.before == ",") for t in toks]
    for k, (x, y) in enumerate(zip([*((w[0], w[1], w[3]) for w in words), end], [*theirs, end], strict=False)):
        if x != y:
            line = toks[min(k, len(toks) - 1)].line if toks else 0
            raise Unsupported("two readings differ", line, f"after COPY or REPLACE, {x[0]} in one reading, {y[0]} in the other")
    return toks

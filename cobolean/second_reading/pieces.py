"""A text cut into small pieces that remember which ones touch, and the text that pieces make side by side."""

from __future__ import annotations

from dataclasses import dataclass, replace
from itertools import pairwise

from cobolean.second_reading.text import LETTERS, Characters, Read, Unknown
from cobolean.source import Unsupported

#: characters that no source holds: each one stands for a literal, or for the text of EXEC SQL
FIRST_MARK, LAST_MARK = 0x100000, 0x10FFFD


@dataclass(frozen=True)
class Piece:
    """`touches`: nothing stands before it; `whole`: a literal, or the text of EXEC SQL, that nothing can cut; `sql`: that text."""

    text: str
    touches: bool = False
    spaced: bool = False
    whole: Read | None = None
    sql: str = ""
    against: str = ""  # the sign, the point or the comma that touches it: GnuCOBOL does not cut -1 or 1,2
    made: bool = False  # COPY REPLACING wrote it

    @property
    def key(self) -> tuple[str, str]:
        return (self.whole[1], self.whole[0]) if self.whole else ("", self.text.upper())

    def says(self, *texts: str) -> bool:
        return self.whole is None and self.text.upper() in texts


def against(line: str, i: int) -> str:
    before = line[max(i - 1, 0) : i]
    return before if before in (",", ";") or before in ("+", "-", ".") and line[i : i + 1].isdigit() else ""


def cut(text: str) -> list[str]:
    """The words of a text, and its signs one by one."""
    found: list[str] = []
    word = False
    for c in text:
        if c in LETTERS and word:
            found[-1] += c
        elif not c.isspace():
            found.append(c)
        word = c in LETTERS
    return found


class Pieces(Characters):
    """The pieces of a text."""

    def __init__(self, text: str, free: bool, comma: bool) -> None:
        super().__init__(text, free, comma)
        self.pieces: list[Piece] = []
        self.end = (-1, 0)

    def one(self) -> None:
        start, known = (self.k, self.i), len(self.found)
        line = self.line
        super().one()
        new = self.found[known:]
        for x in new:
            touches, spaced = start == self.end and x is new[0], x[3]
            if x[1] in ("str", "sql"):
                self.pieces.append(Piece("", touches, spaced, x, self.sql[-1] if x[1] == "sql" else "", against(line, start[1]) if x is new[0] else ""))
            elif x is new[0]:
                end = len(line) if self.k != start[0] else self.i
                texts = [x[0]] if len(new) > 1 and new[1][1] == "sql" else cut(line[start[1] : end])
                before = [against(line, start[1]), *(against(x + y, len(x)) for x, y in pairwise(texts))]
                self.put([Piece(t, touches if k == 0 else True, spaced and k == 0, against=c) for k, (t, c) in enumerate(zip(texts, before, strict=False))])
        if new:
            self.end = (self.k, self.i)

    def put(self, new: list[Piece]) -> None:
        """In `:T:-X`, -X is one word for COPY."""
        last = self.pieces[-1] if self.pieces else None
        if last and not last.whole and new[0].touches and last.text[-1] in LETTERS and new[0].text[0] in LETTERS:
            self.pieces[-1] = replace(last, text=last.text + new[0].text)
            new = new[1:]
        self.pieces += new

    def word_goes_on(self) -> None:
        before = self.found[-1][0]
        super().word_goes_on()
        if more := self.found[-1][0][len(before) :]:
            self.pieces[-1] = replace(self.pieces[-1], text=self.pieces[-1].text + more)
            self.end = (self.k, self.i)


def checked(pieces: list[Piece]) -> list[Piece]:
    """Two literals that a replacement puts against each other would be one: "A""B" is A"B."""
    if any(a.whole and b.whole and b.touches and (a.made or b.made) for a, b in pairwise(pieces)):
        raise Unsupported("REPLACING that puts two literals side by side")
    return pieces


class Joined(Characters):
    """Reads pieces put side by side."""

    def __init__(self, pieces: list[Piece], comma: bool) -> None:
        super().__init__("", True, comma)
        self.kept: list[Read] = []
        self.source = iter([(0, "".join(map(self.written, pieces)), False)])

    def written(self, p: Piece) -> str:
        text = p.text
        if p.whole:
            if FIRST_MARK + len(self.kept) > LAST_MARK:
                raise Unknown
            text = chr(FIRST_MARK + len(self.kept))
            self.kept.append(p.whole)
        return ("" if p.touches else ", " if p.spaced else " ") + text

    def one(self) -> None:
        k = ord(self.line[self.i]) - FIRST_MARK
        if k < 0:
            super().one()
            return
        self.i += 1
        self.give(*self.kept[k][:2])

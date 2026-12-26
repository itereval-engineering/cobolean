"""The words of a program, and the refusal of the second reading."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass

from cobolean.source import Tok


class CannotRead(Exception):
    """The second reading does not know this form: the program is refused, for nothing would confirm the first reading."""

    def __init__(self, line: int, reason: str) -> None:
        super().__init__(reason)
        self.line, self.reason = line, reason


@dataclass(frozen=True)
class Word:
    """`place`: its rank in the source; `spaced`: a comma or a semicolon stands before it."""

    text: str
    line: int
    kind: str
    place: int
    spaced: bool = False
    raw: str = ""

    def __str__(self) -> str:
        return "" if self.kind in ("str", "sql", "pic") else self.text


def words_of(tokens: Iterable[Tok], ibm: bool = False) -> list[Word]:
    """For IBM, a literal X"..." holds EBCDIC bytes: the word has the characters that they stand for."""
    return [Word(ebcdic(t.text) if ibm and t.hex else t.text, t.line, t.kind, k, t.before == ",", t.raw) for k, t in enumerate(tokens)]


def ebcdic(s: str) -> str:
    return s.encode("latin-1").decode("cp037")


class Cursor:
    """A place in a list of words."""

    def __init__(self, words: list[Word]) -> None:
        self.words, self.i = words, 0

    @property
    def done(self) -> bool:
        return self.i >= len(self.words)

    @property
    def line(self) -> int:
        return self.words[min(self.i, len(self.words) - 1)].line if self.words else 0

    def see(self, k: int = 0) -> str:
        """The word there, "" for the end, a literal or a picture."""
        return str(self.words[self.i + k]) if 0 <= self.i + k < len(self.words) else ""

    def kind(self, k: int = 0) -> str:
        return self.words[self.i + k].kind if 0 <= self.i + k < len(self.words) else ""

    def take(self) -> Word:
        if self.done:
            raise CannotRead(self.line, "the statement ends too early")
        self.i += 1
        return self.words[self.i - 1]

    def skip(self, *texts: str) -> bool:
        """Pass one of these words, if it is there."""
        if self.see() and self.see() in texts:
            self.i += 1
            return True
        return False

    def expect(self, *texts: str) -> str:
        found = self.see()
        if found not in texts:
            raise CannotRead(self.line, f"{' or '.join(texts)} expected, not {found or 'the end'}")
        self.i += 1
        return found

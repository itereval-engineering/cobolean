"""Write COBOL as tokens."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import replace

from cobolean.lexer import tokenize
from cobolean.source import Tok


def cobol(line: int, *parts: str | Sequence[Tok]) -> list[Tok]:
    """The tokens of a text, with those of the source between them. All get the number of a line of the source."""
    found: list[Tok] = []
    for part in parts:
        found += tokenize(part.replace(" ", "\n"), True) if isinstance(part, str) else part  # a long line would be refused
    return [replace(t, line=line, area_a=False, touches=False) for t in found]


class Names:
    """Names that the program does not have."""

    def __init__(self, toks: list[Tok]) -> None:
        self.taken = {t.text for t in toks if t.kind == "word"}

    def new(self, wanted: str) -> str:
        """The name wanted, with a number if the program has it."""
        name, n = wanted, 1
        while name in self.taken:
            n += 1
            name = f"{wanted}-{n}"
        self.taken.add(name)
        return name

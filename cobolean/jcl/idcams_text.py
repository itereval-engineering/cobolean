"""The words of an IDCAMS command."""

from __future__ import annotations

import re
from collections.abc import Sequence

from cobolean.jcl.model import Refused

NAME = re.compile(r"[A-Z@#$][A-Z0-9@#$-]{0,7}(\.[A-Z@#$][A-Z0-9@#$-]{0,7})*")
ENDS = (";", ";;")


def tokens(records: Sequence[str], line: int) -> list[str]:
    """The words, with ";" where a command ends, and ";;" for a line that says nothing: a blank one, or a comment.

    A hyphen, or a plus sign, says that the command goes on. A line that says nothing ends it, unless it has a hyphen too."""
    out: list[str] = []
    open_ = False
    for record in records:
        if record[:1].strip() and not record.startswith("/*"):
            raise Refused(f"IDCAMS {record[:30].strip()}: column 1 is outside the margins, z/OS does not read it", line)
        text = re.sub(r"/\*.*?(\*/|$)", " ", record[:72].replace("\xac", "¬")).rstrip()
        if re.search(r"/\*(?!.*\*/)", record[:72]) and record[:72].rstrip().endswith("-"):
            raise Refused("IDCAMS: a comment on several lines", line)
        goes_on = text.endswith(("-", "+"))
        if goes_on and not record[:72].rstrip().endswith(("-", "+")):
            raise Refused("IDCAMS: a comment after the hyphen that continues a command", line)
        text = text[:-1] if goes_on else text
        for m in re.finditer(r"\s+|,|('(?:[^']|'')*'|¬=|>=|<=|[()=<>;]|[^\s,()'=<>;]+)", text):
            if m.group(1):
                out.append(m.group(1))
        if not text.strip() and not goes_on:
            out += [";"] * open_ + [";;"]
        elif not goes_on:
            out.append(";")
        open_ = goes_on
    return out


class Words:
    """Reads the words one after the other."""

    def __init__(self, tokens: list[str], line: int) -> None:
        self.t, self.i, self.line = tokens, 0, line

    def up(self) -> str:
        """The next word."""
        return self.t[self.i].upper() if self.i < len(self.t) else ""

    def take(self) -> str:
        """The next word, which is then read."""
        self.i += 1
        return self.t[self.i - 1].upper() if self.i <= len(self.t) else ""

    def bad(self, what: str) -> Refused:
        """The refusal."""
        return Refused(f"IDCAMS {what}", self.line)

    def words(self) -> list[tuple[str, list[str] | None]]:
        """The parameters of a command: NAME, or NAME(value...)."""
        out: list[tuple[str, list[str] | None]] = []
        while self.i < len(self.t) and self.up() not in ENDS:
            word = self.take()
            if word in ("(", ")", "="):
                raise self.bad(word)
            out.append((word, self.bracket() if self.up() == "(" else None))
        self.i += 1
        return out

    def bracket(self) -> list[str]:
        """The words between two brackets, the inner brackets kept."""
        self.i += 1
        out, depth = [], 1
        while depth:
            if self.i >= len(self.t) or self.up() in ENDS:
                raise self.bad("brackets that do not match")
            word = self.take()
            depth += (word == "(") - (word == ")")
            out.append(word)
        return out[:-1]

    def name(self, text: str) -> str:
        """The name of a data set."""
        text = text.strip("'")
        if not NAME.fullmatch(text) or len(text) > 44:
            raise self.bad(f"name {text}")
        return text

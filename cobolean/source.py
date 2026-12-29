"""The text of a COBOL source, and what its tokens and refusals look like. TRUSTED."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path


class Unsupported(Exception):
    """`tag` names the blocking construct (used to rank them over the corpus)."""

    def __init__(self, tag: str, line: int = 0, msg: str = "") -> None:
        super().__init__(f"line {line}: {tag}{': ' + msg if msg else ''}")
        self.tag, self.line, self.msg = tag, line, msg


@dataclass
class Tok:
    text: str  # words and operators in upper case; strings keep their bytes (latin-1)
    line: int
    kind: str  # word, num, str, op, dot, pic, pseudo
    area_a: bool = False
    raw: str = ""
    hex: bool = False  # X"..." literal: the text holds the bytes themselves
    quote: str = ""  # how a literal is written: its prefix and its quote
    before: str = ""  # "," after a comma or a semicolon; " " for a sign after a space and against its number
    touches: bool = False  # nothing stands between it and the token before
    glue: str = ""  # what touches its start and counts for COPY and REPLACE, see `lexer.glue`
    made: bool = False  # COPY REPLACING put it there

    def __repr__(self) -> str:
        return f"{self.text}@{self.line}"


def read(path: Path, ibm: bool = False) -> str:
    """The text of a source, one character per byte. For IBM, a UTF-8 source is first converted to a code page of
    one byte per character, as its transfer to the mainframe does."""
    b = path.read_bytes()
    if ibm:
        try:
            b = b.decode("utf-8").encode("latin-1")
        except UnicodeError:
            pass
    s = b.decode("latin-1").replace("\r", "").replace("\x1a", "")
    return LISTING.sub("", OPTIONS.sub(options_in_area, s)) if ibm else s


#: statements that only lay out the listing of the compiler
LISTING = re.compile(r"^.{0,6}[ ]+(?:EJECT|SKIP[123]|TITLE[ ]+(?:'[^'\n]*'|\"[^\"\n]*\"))[ ]*\.?[ ]*(?:.{8})?$", re.I | re.M)


#: a line of compiler options that starts before column 8
OPTIONS = re.compile(r"^ {0,6}(?:CBL|PROCESS)[ ]+(.*)$", re.I | re.M)


def options_in_area(m: re.Match) -> str:
    """The same options from column 8 on, one per line, each after the word PROCESS. A number follows column 72."""
    found = re.findall(r"[\w-]+(?:\((?:[^()]|\([^()]*\))*\))?", m[1][: 72 - m.start(1) + m.start()])
    return "\n".join("       PROCESS " + x for x in found)


def says_decimal_comma(toks: list[Tok]) -> bool:
    """Do these tokens hold the clause DECIMAL-POINT IS COMMA?"""
    after = (toks[i + 1 : i + 3] for i, t in enumerate(toks) if t.kind == "word" and t.text == "DECIMAL-POINT")
    return any("COMMA" in [t.text for t in two if t.text != "IS"][:1] for two in after)

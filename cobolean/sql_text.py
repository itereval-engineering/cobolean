"""The text of an SQL statement, without its comments. TRUSTED (part of the COBOL -> Lean translator)."""

from __future__ import annotations

import re

_WORDS = re.compile(r"(?P<literal>'(?:[^']|'')*'|\"(?:[^\"]|\"\")*\")|(?P<comment>--[^\n]*|/\*.*?\*/)|(?P<open>['\"]|/\*)|\s+|[^\s'\"/-]+|.", re.S)


def sql_text(lines: str, line: int) -> str:
    """The statement without its comments, with one space between its words except inside quotes. It is read as a whole:
    the quote of `/* it's */` does not begin a literal, and that of a literal does not begin a comment."""
    out = []
    for m in _WORDS.finditer(lines):
        word = m[0]
        if m["open"] or word[:2] == "/*" and "/*" in word[2:] or m["literal"] and "\n" in word:
            from cobolean.source import Unsupported

            raise Unsupported("EXEC SQL with an open literal or comment", line)
        blank = m["comment"] or word.isspace()
        if not (blank and out[-1:] == [" "]):
            out.append(" " if blank else word)
    return "".join(out).strip(" ;")

"""Fixed or free: the format of a source that nothing else tells."""

from __future__ import annotations

import re

from cobolean.lexer import tokenize
from cobolean.source import Unsupported

#: a directive with nothing before it but blank lines and comments; in fixed format, its first six columns do not count
FIRST = r"(?:[ \t]*(?:\*>.*)?\r?\n)*%s[ \t]*(?:>>|\$SET)\s*SOURCE\s*(?:FORMAT)?\s*(?:IS)?\s*[\"'(]?\s*(FREE|FIXED)"


def first_format(src: str, free: bool) -> bool:
    """The format asked for, unless the source begins with a directive that sets another one: its copybooks have that one too."""
    m = re.match(FIRST % ("" if free else "(?:.{6})?"), src, re.I)
    return m[1].upper() == "FREE" if m else free


def free_format(src: str) -> bool:
    """Guesses the format of a source: free if its first divisions start before column 8."""
    if m := re.search(r"^.{0,7}(?:>>|\$SET)\s*SOURCE\s*(?:FORMAT)?\s*(?:IS)?\s*[\"'(]?\s*(FREE|FIXED)", src, re.I | re.M):
        before = src[: m.start()]
        if not re.search(r"\bDIVISION\b", before, re.I):
            return m[1].upper() == "FREE"
        src = before  # the directive comes too late to say how the source begins
    headers = [
        len(m[1].expandtabs(8))
        for m in re.finditer(r"^(.*?)\b(?:IDENTIFICATION|ID|ENVIRONMENT|DATA|PROCEDURE)\s+DIVISION\b", src, re.I | re.M)
        if "*" not in m[1]
    ]
    return bool(headers) and min(headers) < 6 or cut_literal(src)


def cut_literal(src: str) -> bool:
    """A literal runs past column 72 and would never end in fixed format: the source is no program, unless its format is free."""
    lines = [x.expandtabs(8) for x in src.split("\n")]
    if any(x[6:7] in ("*", "/", "-") and not x[:6].strip("0123456789 ") for x in lines) or not any(len(x.rstrip()) > 72 for x in lines):
        return False
    try:
        tokenize(src, False)
    except Unsupported as e:
        if e.tag != "unterminated literal":
            return False
        try:
            return bool(tokenize(src, True))
        except Unsupported:
            return False
    return False

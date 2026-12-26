"""BUILD, OVERLAY and IFTHEN of SORT: the form that the records take -> lists for the script."""

from __future__ import annotations

import re
from collections.abc import Callable

from cobolean.jcl.model import Refused, Value
from cobolean.jcl.statements import inside, pieces

#: formats that a conversion reads, and those that it writes
READ = ("ZD", "PD", "BI", "FI", "UFF", "SFF")
WRITTEN = ("ZD", "PD", "BI", "FI")
Selection = Callable[[str, str], list[Value]]


class Forms:
    """Reads the operands of BUILD= and OVERLAY=. `selection` reads the condition of IFTHEN=(WHEN=(...))."""

    def __init__(self, line: int, selection: Selection) -> None:
        self.line, self.selection = line, selection

    def bad(self, text: str) -> Refused:
        """The refusal."""
        return Refused(f"sort: {text[:70]}", self.line)

    def number(self, text: str, least: int = 1) -> int:
        """A place or a length."""
        if not text.isdigit() or int(text) < least:
            raise self.bad(text)
        return int(text)

    def constant(self, text: str) -> list[Value]:
        """C'...' or X'...', with a number of repetitions."""
        if m := re.fullmatch(r"(\d*)C'((?:[^']|'')*)'", text):
            return ["text", m.group(2).replace("''", "'") * int(m.group(1) or 1)]
        if (m := re.fullmatch(r"(\d*)X'((?:[0-9A-F]{2})+)'", text)) and m.group(2):
            return ["hex", m.group(2) * int(m.group(1) or 1)]
        raise self.bad(text)

    def form(self, words: list[tuple[str, str]]) -> list[Value]:
        """BUILD=, OVERLAY= or some IFTHEN=."""
        keys = {k for k, _ in words}
        if "IFTHEN" in keys and keys <= {"IFTHEN", "IFOUTLEN"}:
            length = [v for k, v in words if k == "IFOUTLEN"]
            return ["ifthen", self.number(length[0]) if length else 0, [self.clause(v) for k, v in words if k == "IFTHEN"]]
        if len(words) != 1:
            raise self.bad("form of the records given twice")
        key, text = words[0]
        parts, cells = pieces(inside(text), self.line), []
        while parts:
            cells += self.cell(parts)
        if not cells:
            raise self.bad(f"{key}={text}")
        return ["overlay" if key == "OVERLAY" else "build", cells]

    def clause(self, text: str) -> list[Value]:
        """IFTHEN=(WHEN=...,BUILD=...): INIT first, then conditions, then NONE."""
        words = [(k, v) for k, _, v in (p.partition("=") for p in pieces(inside(text), self.line))]
        if len(words) != 2 or words[0][0] != "WHEN" or words[1][0] not in ("BUILD", "OVERLAY"):
            raise self.bad(f"IFTHEN={text}")
        when = words[0][1]
        return [[when.lower()] if when in ("INIT", "NONE") else self.selection("INCLUDE", f"COND={when}"), self.form(words[1:])]

    def cell(self, parts: list[str]) -> list[Value]:
        """The next item, with the column that comes before it."""
        p, out = parts.pop(0), []
        if m := re.fullmatch(r"(\d+):(.*)", p):
            out.append(["at", self.number(m.group(1))])
            p = m.group(2)
        if m := re.fullmatch(r"(\d*)([XZ])", p):
            return [*out, ["spaces" if m.group(2) == "X" else "zeros", int(m.group(1) or 1)]]
        if p == "SEQNUM":
            return [*out, self.counter(parts)]
        if not p.isdigit():
            return [*out, self.constant(p)]
        if not parts or not parts[0].isdigit():
            raise self.bad(f"field {p}")
        start, size = self.number(p), self.number(parts.pop(0))
        if parts and parts[0] in READ:
            return [*out, self.converted(start, size, parts.pop(0), parts)]
        if parts and re.fullmatch(r"[A-Z]\w\w?(=.*)?", parts[0]) and not re.fullmatch(r"\d*[XZ]", parts[0]):
            raise self.bad(f"field {start},{size},{parts[0]}")
        return [*out, ["field", start, size]]

    def options(self, parts: list[str], *allowed: str) -> dict[str, str]:
        """LENGTH=n and the like, after a field."""
        found = {}
        while parts and parts[0].partition("=")[0] in allowed:
            key, _, value = parts.pop(0).partition("=")
            found[key] = value
        return found

    def counter(self, parts: list[str]) -> list[Value]:
        """SEQNUM,8,ZD,START=1,INCR=1."""
        size, kind = [*parts, "", ""][:2]
        if kind not in WRITTEN or not size.isdigit():
            raise self.bad(f"SEQNUM,{size},{kind}")
        del parts[:2]
        words = self.options(parts, "START", "INCR")
        return ["count", int(size), kind, self.number(words.get("START", "1"), 0), self.number(words.get("INCR", "1"))]

    def converted(self, start: int, size: int, kind: str, parts: list[str]) -> list[Value]:
        """A number written in another format, or through a pattern."""
        words = self.options(parts, "TO", "EDIT", "LENGTH", "M10", "M11")
        length = self.number(words.pop("LENGTH")) if "LENGTH" in words else 0
        digits = size if kind in ("ZD", "UFF", "SFF") else 2 * size - 1 if kind == "PD" else {1: 3, 2: 5, 3: 8, 4: 10}.get(size, 20)
        if size > 31 or len(words) != 1:
            raise self.bad(f"field {start},{size},{kind}")
        way, text = words.popitem()
        if way == "TO":
            if text not in WRITTEN or not length and text in ("BI", "FI"):
                raise self.bad(f"TO={text}")
            return ["to", start, size, kind, text, length or (digits if text == "ZD" else digits // 2 + 1)]
        pattern = {"M10": "I" * (digits - 1) + "T", "M11": "T" * digits}.get(way, inside(text))
        if not re.fullmatch(r"[IT]([IT]|[^\w\s'S])*", pattern) or re.search(r"T.*I", pattern):
            raise self.bad(f"EDIT={text}")
        return ["edit", start, size, kind, pattern, length or len(pattern)]

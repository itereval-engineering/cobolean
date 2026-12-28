"""The compiler directives of a source, read again: which lines they leave out, and the format that they set."""

from __future__ import annotations

import re

from cobolean.source import Unsupported

START = re.compile(r"\s*(>>|\$)\s*([\w-]+)(.*)")
PARTS = re.compile(r"\"[^\"]*\"|'[^']*'|<>|[<>]=?|=|[^\s<>=\"']+")
BRANCHES = {"IF": "IF", "ELIF": "ELIF", "ELSE-IF": "ELIF", "ELSE": "ELSE", "END-IF": "END"}
#: names that the compiler defines, with values that depend on its options
PREDEFINED = {"PERFORM-TYPE", "SIGN", "ENDIAN", "CHARSET"}
SIGNS = {"=": "=", "EQUAL": "=", ">": ">", "GREATER": ">", "<": "<", "LESS": "<", ">=": ">=", "<=": "<="}


class Unknown(Exception):
    """What a source says depends on something that is not read here."""


def value(text: str) -> int | str:
    if re.fullmatch(r"[+-]?\d+", text):
        return int(text)
    if text[:1] not in "\"'":
        raise Unknown
    return text[1:-1]


class Directives:
    """Follows the directives, line after line."""

    def __init__(self, free: bool) -> None:
        self.free = free
        self.defined: dict[str, int | str] = {}
        self.open: list[str] = []  # for each >>IF: `on`, its lines count; `before`, no branch yet; `after`, a branch is past; `out`, nothing counts

    def counts(self) -> bool:
        return all(x == "on" for x in self.open)

    def leaves_out(self, line: str) -> bool:
        """The line is a directive, or a directive leaves it out."""
        found = START.match(line, 0 if self.free else 6)
        if not self.free and (early := START.match(line)) and early.start(1) < 6:
            if early[1] == ">>" and early[2].upper() != "SOURCE" or early[2].upper() in BRANCHES:
                raise Unknown
            found = early
        if found is None:
            return not self.counts()
        mark, word, rest = found[1], found[2].upper(), found[3].split("*>")[0].strip().rstrip(".").strip()
        branch = "END" if mark == "$" and word == "END" else BRANCHES.get(word)
        if branch:
            self.branch(branch, PARTS.findall(rest))
        elif not self.counts():
            return True
        elif mark == "$" and word != "SET" and not self.free and line[6:7] != "$" or mark == "$" and word[0].isdigit():
            return False
        else:
            self.other(mark, word, rest)
        return True

    def branch(self, word: str, asked: list[str]) -> None:
        if word == "IF" and self.open[-1:] == ["out, other branch"]:  # GnuCOBOL loses count there
            raise Unsupported("second reading", 0, "a directive IF after ELSE, inside lines that are left out")
        if word == "IF":
            self.open.append(("on" if self.holds(asked) else "before") if self.counts() else "out")
            return
        if not self.open:
            raise Unknown
        now = self.open.pop()
        if word == "END":
            return
        if now == "before" and (word == "ELSE" or self.holds(asked)):
            now = "on"
        elif now == "on":
            now = "after"
        elif now == "out":
            now = "out, other branch"
        self.open.append(now)

    def holds(self, asked: list[str]) -> bool:
        """NAME DEFINED, or NAME compared with a literal; a name that is not defined differs from everything."""
        words = [asked[0].upper(), *(x if x[0] in "\"'" else x.upper() for x in asked[1:])] if asked else [""]
        words = words[:1] + [x for x in words[1:] if x not in ("IS", "THAN", "TO")]
        if not re.fullmatch(r"[A-Z][\w-]*", words[0]):
            raise Unknown
        no = words[1:2] == ["NOT"]
        rest = words[2:] if no else words[1:]
        known = self.defined.get(words[0])
        if known is None and words[0] in PREDEFINED:
            raise Unknown
        if rest == ["DEFINED"]:
            return (known is not None) != no
        if len(rest) != 2 or rest[0] not in SIGNS or known is None:
            raise Unknown
        other, sign = value(rest[1]), SIGNS[rest[0]]
        if isinstance(known, int) != isinstance(other, int):
            raise Unknown
        order = (known > other) - (known < other)  # ty: ignore[unsupported-operator]
        return (order == 0 and "=" in sign or order > 0 and ">" in sign or order < 0 and "<" in sign) != no

    def other(self, mark: str, word: str, rest: str) -> None:
        """A directive that is neither >>IF nor one of its parts, in lines that count."""
        if word in ("SOURCE", "SET") and (form := re.search(r"\b(FREE|FIXED)\b", rest, re.I)):
            self.free = form[1].upper() == "FREE"
        elif mark == ">>" and word == "DEFINE":
            words = PARTS.findall(rest)
            words = [words[0].upper(), *(x for x in words[1:] if x.upper() != "AS")] if words else []
            if len(words) != 2 or words[0] == "CONSTANT" or words[1].upper() == "OFF":
                raise Unknown
            self.defined[words[0]] = value(words[1])
        elif word != "SET" or re.search(r"SOURCE|CONSTANT", rest, re.I):
            raise Unknown

    def ends(self) -> None:
        if self.open:
            raise Unsupported("second reading", 0, "a directive IF without END-IF")

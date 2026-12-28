"""Conditional compilation of GnuCOBOL sources. TRUSTED."""

from __future__ import annotations

import re

from cobolean.source import Unsupported

#: what GnuCOBOL defines for >>IF (its options at their default values)
PREDEFINED = {"PERFORM-TYPE": "MF", "SIGN": "ASCII", "ENDIAN": "LITTLE", "CHARSET": "ASCII"}
COMPILER_FLAGS = {"DEBUG": False, "P64": True}
WORDS_OF = {"=": ("=", "EQUAL", "EQUALS"), ">": (">", "GREATER"), "<": ("<", "LESS"), ">=": (">=",), "<=": ("<=",)}


class Conditional:
    """Conditional compilation: >>DEFINE, >>IF, >>ELIF, >>ELSE, >>END-IF."""

    def __init__(self) -> None:
        self.vars: dict[str, str | int] = dict(PREDEFINED)
        self.stack: list[list[bool]] = []  # [the lines are kept, a branch was taken, the enclosing lines are kept, after ELIF or ELSE]

    def kept(self) -> bool:
        return all(s[0] for s in self.stack)

    @staticmethod
    def literal(t: str, n: int) -> str | int:
        if re.fullmatch(r"[+-]?\d+", t):
            return int(t)
        if len(t) > 1 and t[0] == t[-1] and t[0] in "\"'":
            return t[1:-1]
        raise Unsupported("directive >>", n)

    def test(self, words: list[str], n: int) -> bool:
        w = [x.upper() if x[0] not in "\"'" else x for x in words]
        if not w:
            raise Unsupported("directive >>", n)
        name, w = w[0], [x for x in w[1:] if x not in ("IS", "TO", "THAN")]
        no = w[:1] == ["NOT"]
        w = w[no:]
        if w == ["DEFINED"]:
            return (name in self.vars) != no
        if w == ["SET"] and name in COMPILER_FLAGS:
            return COMPILER_FLAGS[name] != no
        op = next((k for k, x in WORDS_OF.items() if w and w[0] in x), None)
        if op is None or len(w) != 2:
            raise Unsupported("directive >>", n)
        if not re.fullmatch(r"[A-Z][A-Z0-9_-]*", name):
            raise Unsupported("directive >>", n, "a literal on the left")
        a, b = self.vars.get(name), self.literal(w[1], n)
        if a is None:
            return no  # GnuCOBOL: a comparison with an unknown name is false
        if type(a) is not type(b):
            raise Unsupported("directive >>", n)
        return {"=": a == b, ">": a > b, "<": a < b, ">=": a >= b, "<=": a <= b}[op] != no  # ty: ignore[unsupported-operator]

    def directive(self, word: str, rest: str, n: int) -> None:
        word = {"ELSE-IF": "ELIF", "END": "END-IF"}.get(word.upper(), word.upper())
        words = re.findall(r"\"[^\"]*\"|'[^']*'|[<>=]+|[^\s<>=\"']+", re.sub(r"\*>.*", "", rest).rstrip(" ."))
        if word == "IF":
            up = self.kept()
            if self.stack and self.stack[-1][3] and not self.stack[-1][2]:  # GnuCOBOL may compile lines that it should leave out
                raise Unsupported("directive >>", n, "IF after an ELSE or an ELIF, inside lines that are left out")
            ok = up and self.test(words, n)
            self.stack.append([ok, ok, up, False])
        elif word in ("ELIF", "ELSE", "END-IF") and self.stack:
            s = self.stack[-1]
            if word == "END-IF":
                self.stack.pop()
                return
            s[3] = True
            s[0] = s[2] and not s[1] and (word == "ELSE" or self.test(words, n))
            s[1] = s[1] or s[0]
        elif not self.kept():
            return
        elif word == "DEFINE" and len(words) > 1 and words[0].upper() != "CONSTANT":
            v = [x for x in words[1:] if x.upper() != "AS"]
            if len(v) == 1 and v[0].upper() == "OFF":
                self.vars.pop(words[0].upper(), None)
            elif len(v) == 1 or len(v) == 2 and v[1].upper() == "OVERRIDE":
                self.vars[words[0].upper()] = self.literal(v[0], n)
            else:
                raise Unsupported("directive >>", n)
        else:
            raise Unsupported("directive >>", n)

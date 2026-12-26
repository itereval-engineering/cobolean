"""The programs of one application, linked as CALL needs them."""

from __future__ import annotations

from collections.abc import Callable

from cobolean.dialect import Ibm
from cobolean.source import Tok


class App:
    """The programs of one application, linked as CALL needs them."""

    def __init__(self, find: Callable | None, ibm: Ibm | None = None, terminal: bool = False) -> None:
        self.ibm: Ibm | None = ibm  # None: GnuCOBOL
        self.find = find  # program name -> tokens of the source that defines it, or None
        self.names: set[str] = set()
        self.pool: set[str] = set()
        self.filler = 0
        self.rules: set = set()  # rules of the IBM mode in use (compiler_profile.py)
        self.external: set = set()  # programs called and not found
        self.entries: set[str] = set()  # names that ENTRY gives in the sources read, even in a program that no CALL reaches
        self.received: list = []  # (field ANY LENGTH, field that a CALL gives it)
        self.done: dict = {}  # (id of the unit) -> Parser
        self.stack: list = []
        self.terminal = terminal  # some DISPLAY or ACCEPT needs a terminal
        self.asks_terminal = False

    def split(self, toks: list[Tok]) -> list[tuple[str, list[Tok], str]]:
        """-> [(name, tokens, name of the program that contains it)]"""
        self.entries |= {b.text.strip().upper() for a, b in zip(toks, toks[1:], strict=False) if a.kind == "word" and a.text == "ENTRY" and b.kind == "str"}
        cuts = [i for i, t in enumerate(toks) if t.kind == "word" and t.text == "PROGRAM-ID" and (i == 0 or toks[i - 1].kind == "dot")]
        out, open_ = [], []
        for c in cuts:
            a = c
            while a > 0 and toks[a - 1].text not in ("IDENTIFICATION", "ID") and toks[a].line - toks[a - 1].line <= 3 and c - a < 4:
                a -= 1
            a = a - 1 if a > 0 and toks[a - 1].text in ("IDENTIFICATION", "ID") else c
            out.append([a, c])
        r = []
        for k, (a, c) in enumerate(out):
            e = out[k + 1][0] if k + 1 < len(out) else len(toks)
            seg = toks[a:e]
            j = c + 1
            while j < len(toks) and toks[j].kind == "dot":
                j += 1
            name = toks[j].text.upper()
            r.append((name, seg, open_[-1] if open_ else ""))
            open_.append(name)
            for i, t in enumerate(seg):
                if t.kind == "word" and t.text == "END" and i + 2 < len(seg) and seg[i + 1].text == "PROGRAM" and open_:
                    n = seg[i + 2].text.upper()
                    while open_ and open_.pop() != n:
                        pass
        return r

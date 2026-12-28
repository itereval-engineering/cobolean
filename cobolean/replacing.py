"""COPY REPLACING of parts of words (==:TAG:==), done on the text of the copybook. TRUSTED (part of the COBOL -> Lean translator).

In fixed format the replacement must not move the columns: what follows column 72 is not COBOL, and a line that becomes longer
goes on with the next one, as the compiler lays it out again."""

from __future__ import annotations

import re

from cobolean.replacement import text_words
from cobolean.source import Tok, Unsupported

_LITERALS = re.compile(r"(\"[^\"]*\"|'[^']*')")
_FORMAT = re.compile(r">>\s*SOURCE\b|\$\s*SET\b", re.I)
#: of a word: (1 is neither in (12) nor in (1,2)
_END = r"(?![\w-]|[.,]\d)"
#: stands for what LEADING or TRAILING replaces, among the words
_SOME = "\0"
#: columns 8 to 72, and the blanks that start area B
_WIDTH, _AREA_B = 65, " " * 11


def _written(tokens: list[Tok]) -> str:
    """The text of some tokens: two words do not become one."""
    out = ""
    for k, x in enumerate(tokens):
        out += (" " if k and {x.kind, tokens[k - 1].kind} <= {"word", "num"} else "") + (x.raw or x.text)
    return out


class _Parts:
    """The replacements of one COPY. The text is read once: what was put in it is not replaced again."""

    def __init__(self, parts: list[tuple[list[str], list]], words: list[str], line: int) -> None:
        """`words`: those that the statement also replaces as whole words, which `replace_tokens` does later."""
        self.new = {"".join(old).lower(): _written(tokens) for old, tokens in reversed(parts)}
        self.old = re.compile("|".join(re.escape("".join(old)) + _END * (old[-1][-1].isalnum()) for old, _ in parts), re.I)
        self.words, self.line = {w.upper() for w in words}, line
        if any(a != b and a in b for a in self.new for b in self.new):
            self.refuse("with marks that contain each other")

    def refuse(self, reason: str) -> None:
        raise Unsupported(f"COPY REPLACING {reason}", self.line)

    def replaced(self, text: str) -> str:
        """One line with its new words; its literals are kept."""
        out = []
        for piece in _LITERALS.split(text):
            if piece[:1] in ('"', "'") and len(piece) > 1 and piece[-1] == piece[0]:
                out.append(piece)
                continue
            if re.search(r"[\"'].*(?:" + self.old.pattern + ")", piece, re.I):
                self.refuse("in a literal of several lines")
            out.append(self.once(piece))
        return "".join(out)

    def once(self, piece: str) -> str:
        """The piece with its new words; refused if one of them is a word to replace: it would be replaced a second time."""
        around = [(piece[m.start() - 1 : m.start()], piece[m.end() : m.end() + 1]) for m in self.old.finditer(piece)]
        if any(":" in sides for sides in around):
            self.refuse("of marks that touch each other")  # the compilers do not cut `:A::B:` alike
        marked = self.old.sub(lambda m: f"\x01{self.new[m[0].lower()]}\x02", piece)
        made = {w.upper() for x in re.findall(r"[\w-]*(?:\x01[^\x02]*\x02[\w-]*)+", marked) for w in re.findall(r"[\w-]+", re.sub("[\x01\x02]", "", x))}
        made |= {w.strip("-") for w in made}  # after a mark that stays, `:A:-WK` is cut before WK
        text = re.sub("[\x01\x02]", "", marked)
        if text != piece and (made & self.words or self.old.search(text)):
            self.refuse("whose new text would be replaced again")
        return text


def _fixed_line(text: str, parts: _Parts) -> str:
    """A line of fixed format; it is cut between two words if it no longer ends before column 73."""
    start, body = text[:7], text[7:72]
    pieces = _LITERALS.split(body)
    if any("*>" in x for x in pieces[::2]):  # an inline comment would be cut too
        k = next(k for k in range(0, len(pieces), 2) if "*>" in pieces[k])
        body = "".join(pieces[:k]) + pieces[k].split("*>")[0]
    changed = parts.replaced(body)
    if changed == body:
        return text
    if any(q in x for x in _LITERALS.split(changed)[::2] for q in "\"'"):  # an open literal runs to column 72
        parts.refuse("in a literal of several lines")
    lines, now = [], ""
    for word in re.findall(r"\s*(?:\"[^\"]*\"|'[^']*'|[^\s\"'])+", changed.rstrip()):
        if len(now + word) > _WIDTH and now.strip():
            lines.append(now)
            now = _AREA_B[7:] + word.lstrip()
        else:
            now += word
        if len(now) > _WIDTH:
            parts.refuse("of a line that becomes too long")
    more = "      " + (start[6] if start[6] in "dD" else " ")  # a debugging line stays one
    return "\n".join((start if k == 0 else more) + x for k, x in enumerate([*lines, now]))


def replace_parts(source: str, parts: list[tuple[list[str], list]], words: list[str], free: bool, line: int) -> str:
    """Replaces ==:TAG:== and the like everywhere in a copybook, except in its literals. `parts`: (old words, new tokens);
    `words`: the other words that the statement replaces."""
    if not parts:
        return source
    if not free and _FORMAT.search(source):
        raise Unsupported("COPY REPLACING of a copybook that changes its format", line)
    every, out = _Parts(parts, words, line), []
    for raw in source.split("\n"):
        text = raw.expandtabs(8)
        if not free and text[6:7] in ("*", "/") or (text if free else text[6:]).lstrip().startswith("*>") or not every.old.search(text):
            out.append(raw)
        else:
            out.append(every.replaced(text) if free else _fixed_line(text, every))
    return "\n".join(out)


def marks(reps: list[tuple], enclosing: tuple[list, list]) -> tuple[list, list[str]]:
    """The replacements of ==:TAG:== and the like, done on the text, and the words that the others replace;
    `enclosing`: the same for the COPY statements around this one."""
    parts = [(a, b) for a, b in reps if isinstance(a, list) and len(a) > 1 and a[0].kind == "op" and a[0].text in (":", "(")]
    others: list[list[Tok]] = [a for a, b in reps if isinstance(a, list) and (a, b) not in parts]
    if parts and any(len(a) > 1 and any(x.text in (":", "(") for x in a) for a in others):
        raise Unsupported("COPY REPLACING of marks and of words that hold one", others[0][0].line)
    texts = [*(([x.raw or x.text for x in a], b) for a, b in parts), *enclosing[0]]
    words = [*(w for a in others for x in a for _, w in text_words(x)), *(_SOME for a, _ in reps if isinstance(a, tuple)), *enclosing[1]]
    if texts and _SOME in words:  # the marks are replaced first here, and not always by GnuCOBOL
        raise Unsupported("COPY REPLACING of marks, and LEADING or TRAILING in another COPY", parts[0][0][0].line if parts else 0)
    return texts, words

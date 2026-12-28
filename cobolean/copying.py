"""COPY and EXEC SQL INCLUDE: puts the copybooks in the tokens of a program. TRUSTED."""

from __future__ import annotations

import re
from dataclasses import dataclass, replace
from pathlib import Path

from cobolean.lexer import tokenize
from cobolean.library import SUPPLIED, find_copy
from cobolean.replacement import apply_replace, parse_replacing, replace_tokens, replaces
from cobolean.replacing import marks, replace_parts
from cobolean.screens import is_bms, symbolic
from cobolean.second_reading.text import confirmed
from cobolean.source import Tok, Unsupported, read

DEBUGGING_LINE = re.compile(r"^.{6}[dD]", re.M)
MARK = r"^(?:.{6})?\s*(?:>>|\$)\s*"  # a directive starts there, in one format or the other
DEFINES = re.compile(MARK + r"DEFINE\b", re.I | re.M)
TESTS = re.compile(MARK + r"(?:EL|ELSE-)?IF\b", re.I | re.M)
FORMATS = re.compile(MARK + r"(?:SET\s+)?SOURCE.*?\b(FREE|FIXED)\b", re.I | re.M)
COPIES = re.compile(r"\b(?:COPY|INCLUDE)\b", re.I)
INCLUDE = re.compile(r"INCLUDE\s+['\"]?([^\s'\"]+)['\"]?", re.I)


def copybook(name: str, dirs: list[Path], ibm: bool, line: int) -> tuple[Path, str]:
    """The file of a copybook and its text; a map is assembled first."""
    p = find_copy(name, dirs)
    if p is None:
        raise Unsupported("COPY not found", line, name)
    text = read(p, ibm)
    if ibm or p.suffix.lower() == ".bms":
        text = symbolic(text) if p.suffix.lower() == ".bms" or is_bms(text) else text
    return p, text


def copied(p: Path, text: str, free: bool, comma: bool, line: int) -> list[Tok]:
    """The tokens of a copybook, at the line of the statement that copies it."""
    try:
        return [replace(x, line=line) for x in confirmed(tokenize(text, free, comma), text, free, comma)]
    except Unsupported as e:
        raise Unsupported(e.tag, line, f"{e.msg} in the copybook {p.name}".strip()) from e


@dataclass
class Directives:
    """GnuCOBOL follows the directives from a file into the next one. Here each file is read alone, so that this is refused."""

    free: bool
    files: int = 0  # read so far
    defines: int = 0  # those with a >>DEFINE
    tests: int = 0  # those with an >>IF
    both: int = 0
    changes: bool = False  # one with a COPY changes its format

    def add(self, text: str) -> None:
        """One more file."""
        if self.free:
            text = re.sub(r"^\s*\*>.*", "", text, flags=re.M)
        defines, tests = DEFINES.search(text) is not None, TESTS.search(text) is not None
        self.files += 1
        self.defines += defines
        self.tests += tests
        self.both += defines and tests
        self.changes |= any((m[1].upper() == "FREE") != self.free for m in FORMATS.finditer(text)) and COPIES.search(text) is not None

    def check(self, text: str, line: int) -> None:
        """One more file, that a COPY names."""
        self.add(text)
        if self.defines and self.tests and not self.defines == self.tests == self.both == 1:
            raise Unsupported("directive >>", line, "DEFINE and IF in two files")
        if self.changes:
            raise Unsupported("directive SOURCE FORMAT", line, "COPY in a source that changes its format")


@dataclass
class Copier:
    """Where copybooks are looked for, and how they are read."""

    dirs: list[Path]
    free: bool
    comma: bool = False
    ibm: bool = False
    debugging: bool = False  # the program has WITH DEBUGGING MODE
    text: str = ""  # of the program

    def __post_init__(self) -> None:
        self.directives = Directives(self.free)
        self.directives.add(self.text)

    def expand(self, toks: list[Tok], depth: int = 0, up: tuple = ((), ())) -> list[Tok]:
        """`up`: what the COPY statements around this one replace, see `replacing.marks`."""
        if depth > 8:
            raise Unsupported("COPY recursion")
        out: list[Tok] = []
        i = 0
        while i < len(toks):
            t = toks[i]
            if name := included(toks, i):
                out += self.include(name, t.line, depth, up)
                i += 5 if i + 4 < len(toks) and toks[i + 4].kind == "dot" else 4
            elif t.kind == "word" and t.text == "COPY":
                end = end_of_copy(toks, i + 1)
                out += self.copy(toks[i + 1 : end], t.line, out, depth, up)
                i = end + 1
            else:
                out.append(t)
                i += 1
        return out

    def include(self, name: str, line: int, depth: int, up: tuple) -> list[Tok]:
        """EXEC SQL INCLUDE is a COPY, except for the SQLCA."""
        if self.ibm and name.upper() == "SQLCA":  # the precompiler writes it itself
            supplied = SUPPLIED / "SQLCA.cpy"
            return copied(supplied, supplied.read_text(encoding="utf-8"), True, self.comma, line)
        statement = [Tok("COPY", line, "word"), Tok(name.upper(), line, "word", raw=name), Tok(".", line, "dot")]
        return self.expand(statement, depth + 1, up)

    def copy(self, statement: list[Tok], line: int, before: list[Tok], depth: int, up: tuple) -> list[Tok]:
        """The tokens that take the place of a COPY; `statement` is what follows the word."""
        reps = replacements(statement[1:], line)
        if reps and replace_is_active(before):
            raise Unsupported("COPY REPLACING while REPLACE is active", line)  # GnuCOBOL applies REPLACE first
        file, text = copybook(statement[0].raw or statement[0].text, self.dirs, self.ibm, line)
        self.directives.check(text, line)
        asked = marks(reps, up)
        sub = copied(file, replace_parts(text, *asked, self.free, line), self.free, self.comma, line)
        self.debugging = self.debugging or any(t.kind == "word" and t.text == "DEBUGGING" for t in before)
        lines = not self.free and DEBUGGING_LINE.search(text) or re.search(r"^.*>>\s*D\b", text, re.I | re.M)
        if self.debugging and lines or any(t.kind == "word" and t.text == "DEBUGGING" for t in sub):  # each file is read apart
            raise Unsupported("debugging lines", line, f"in the copybook {file.name}")
        nested = self.expand(sub, depth + 1, asked)
        if self.ibm and reps and len(nested) != len(sub):
            raise Unsupported("COPY REPLACING of a copybook with COPY (IBM)", line)
        if reps and any(replaces(nested, k) for k in range(len(nested))):
            raise Unsupported("COPY REPLACING of a copybook with REPLACE", line)  # GnuCOBOL does not replace in that statement
        return replace_tokens(nested, reps)  # GnuCOBOL: also in the copybooks that this one copies


def included(toks: list[Tok], i: int) -> str:
    """The name in EXEC SQL INCLUDE, if this statement begins at `i`."""
    if toks[i].kind != "word" or toks[i].text != "EXEC" or i + 3 >= len(toks) or toks[i + 2].kind != "sql":
        return ""
    m = INCLUDE.fullmatch(toks[i + 2].text)
    return m[1] if m else ""


def end_of_copy(toks: list[Tok], start: int) -> int:
    """The place of the period that ends a COPY; a period between == == does not end it."""
    end, quoted = start, False
    while end < len(toks) and (toks[end].kind != "dot" or quoted):
        quoted ^= toks[end].text == "==" and toks[end].kind == "op"
        end += 1
    return end


def replacements(clauses: list[Tok], line: int) -> list[tuple]:
    """What REPLACING asks for, after the library and SUPPRESS, which change nothing."""
    if len(clauses) >= 2 and clauses[0].text in ("OF", "IN"):
        clauses = clauses[2:]
    if clauses and clauses[0].text == "SUPPRESS":
        clauses = clauses[1:]
    if clauses and clauses[0].text != "REPLACING":
        raise Unsupported("COPY clause", line)
    return parse_replacing(clauses[1:], line) if clauses else []


def replace_is_active(toks: list[Tok]) -> bool:
    """The last REPLACE statement is not REPLACE OFF."""
    last = max((k for k in range(len(toks)) if replaces(toks, k)), default=None)
    return last is not None and toks[last + 1].text != "OFF"


def expand_copy(toks: list[Tok], dirs: list[Path], free: bool, comma: bool = False, ibm: bool = False, text: str = "") -> list[Tok]:
    """The program with its copybooks, after its REPLACE statements."""
    copied = Copier(dirs, free, comma, ibm, text=text).expand(toks)
    return apply_replace([replace(t, made=False) if t.made else t for t in copied])

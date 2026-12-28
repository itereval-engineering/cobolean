"""COBOL source -> logical lines: columns, comments, debugging lines and compiler directives. TRUSTED."""

from __future__ import annotations

import re

from cobolean.conditional import Conditional
from cobolean.source import Unsupported

COMMENT_ENTRY = re.compile(r"\s*(AUTHOR|INSTALLATION|DATE-WRITTEN|DATE-COMPILED|DATE-MODIFIED|SECURITY|REMARKS)\s*\.", re.I)
AFTER_COMMENT_ENTRY = re.compile(r"\s*(ENVIRONMENT|DATA|PROCEDURE|CONFIGURATION|INPUT-OUTPUT|PROGRAM-ID)\b", re.I)
LITERAL_OR_NOTE = re.compile(r"\"[^\"]*\"?|'[^']*'?|\*>.*")
COMPUTER = re.compile(r"(?<![\w-])SOURCE-COMPUTER[\s.]", re.I)
#: SOURCE-COMPUTER with its clause: from there, the lines with a D in column 7 are compiled
DEBUG = re.compile(r"SOURCE-COMPUTER[\s.]+[\w-]+[\s,;]+(WITH[\s,;]+)?DEBUGGING[\s,;]+MODE(?![\w-])", re.I)
#: options of $SET that change the words or the files of the program
SET_OPTIONS = re.compile(r"\s*\$\s*SET\b.*\b(ASSIGN|CONSTANT|ADDRSV|ADDSYN|MAKESYN|OVERRIDE|REMOVE)\b", re.I)
#: a debugging line: compiled only on request (GnuCOBOL also ignores >>Dword)
DEBUG_DIRECTIVE = re.compile(r"D|D(?!EFINE$|ISPLAY$)[A-Z]+")
CONSTANT = re.compile(r"\s+CONSTANT\s+([\w-]+)\s+(?:AS\s+)?(\"[^\"]*\"|'[^']*'|\d+)\s*\.?\s*$", re.I)
CONDITIONS = ("IF", "ELIF", "ELSE-IF", "ELSE", "END-IF", "END", "DEFINE")
DIRECTIVE = re.compile(r"\s*(>>|\$)\s*([\w-]+)(.*)")

Line = tuple[int, str, bool]  # number, text, continues the literal or the word of the line before


class LineReader:
    """Reads the lines in order, because a directive or a comment entry changes how the next ones are read."""

    def __init__(self, free: bool) -> None:
        self.free = free
        self.debug = False  # compile the lines with a D in column 7
        self.computer = ""  # the text from SOURCE-COMPUTER, while its clause can still come
        self.in_comment_entry = False
        self.conditional = Conditional()
        self.constants: list[tuple[int, str, str]] = []  # (line, name, literal) of each >>DEFINE CONSTANT

    def find_directive(self, raw: str) -> re.Match[str] | None:
        """The directive of a line, unless it is inside a comment."""
        d = DIRECTIVE.match(raw) if self.free else DIRECTIVE.match(raw, 6) or DIRECTIVE.match(raw)
        if d is None:
            return None
        if d[1] == ">>" and DEBUG_DIRECTIVE.fullmatch(d[2].upper()):
            return d
        return None if not self.free and raw[6:7] in ("*", "/") else d  # in fixed format, *> in the columns 1 to 6 is no comment

    def follow(self, d: re.Match[str], raw: str, n: int) -> bool:
        """Obey a directive. False if the line is an ordinary one after all."""
        word, marked = d[2].upper(), d[1] == ">>"
        if marked and word == "END" or not marked and word == "DEFINE":
            raise Unsupported("directive >>", n)
        if not self.free and d.start(1) < 6 and (marked and word not in ("SET", "SOURCE") or word in CONDITIONS):
            raise Unsupported("directive >>", n, "before column 7")  # GnuCOBOL does not see it there
        if marked and DEBUG_DIRECTIVE.fullmatch(word):
            if self.debug:
                raise Unsupported("debugging lines", n)
            return True
        if marked and word == "DEFINE" and self.conditional.kept() and (m := CONSTANT.match(d[3])):
            self.constants.append((n, m[1].upper(), m[2]))
            return True
        if not (marked or word in CONDITIONS or raw.strip().upper().startswith(("$SET", "$ SET")) or raw[6:7] == "$"):
            return False
        if self.conditional.kept() and SET_OPTIONS.match(raw):
            raise Unsupported("directive $SET", n)
        if word in CONDITIONS or not self.conditional.kept():
            self.conditional.directive(d[2], d[3], n)
        elif "SOURCE" in raw.upper():
            if not re.search(r"\b(FREE|FIXED)\b", raw.upper()):
                raise Unsupported("directive SOURCE FORMAT", n)  # VARIABLE: the text goes on after column 72
            self.free = "FREE" in raw.upper()
        elif "$SET" not in raw.upper().replace(" ", ""):
            raise Unsupported("directive >>", n)
        return True

    def read_free(self, text: str, n: int) -> Line | None:
        """A line of free format, or None if it says nothing to the parser."""
        if text.lstrip().startswith("*>"):  # for GnuCOBOL, a lone * in column 1 is a multiplication
            return None
        if COMMENT_ENTRY.match(text):
            self.in_comment_entry = True
            return None
        if self.in_comment_entry and not AFTER_COMMENT_ENTRY.match(text):
            return None
        self.in_comment_entry = False
        if len(text.encode("utf-8", "replace")) >= 512:  # GnuCOBOL cuts it there
            raise Unsupported("line over 511 bytes", n)
        return n, text, False

    def read_fixed(self, text: str, n: int) -> Line | None:
        """A line of fixed format: column 7 is the indicator, and the text ends at column 72."""
        if len(text) < 7 or text[6] in "*/" or text[6] in "dD" and not self.debug:
            return None
        body = text[7:72]
        if COMMENT_ENTRY.match(body):
            self.in_comment_entry = True
            return None
        if self.in_comment_entry and not body[:4].strip():
            return None  # the entry goes on until the next word in area A
        self.in_comment_entry = False
        return n, body, text[6] == "-"

    def look_for_debugging(self, line: Line) -> None:
        """WITH DEBUGGING MODE counts in SOURCE-COMPUTER only, on one line or several, and for all that follows it."""
        text = LITERAL_OR_NOTE.sub(" ", line[1])
        if self.computer:
            self.computer = self.computer.rstrip() + text.lstrip() if line[2] else f"{self.computer} {text}"
        elif m := COMPUTER.search(text + " "):
            self.computer = text[m.start() :]
        if DEBUG.match(self.computer):
            self.debug = True
        if self.debug or re.match(r"SOURCE-COMPUTER[\s.]+[\w-]+[^.]*\.", self.computer, re.I):
            self.computer = ""

    def read(self, raw: str, n: int) -> Line | None:
        """One line of the file."""
        text = raw.expandtabs(8)
        d = self.find_directive(text)
        if d and self.follow(d, raw, n) or not self.conditional.kept():
            return None
        line = self.read_free(text, n) if self.free else self.read_fixed(text, n)
        if line and not self.debug:
            self.look_for_debugging(line)
        return line


def logical_lines(src: str, free: bool) -> tuple[list[Line], list[tuple[int, str, str]]]:
    """The lines without comments, and the constants defined by directives."""
    reader = LineReader(free)
    lines = [reader.read(raw.rstrip("\r"), n) for n, raw in enumerate(src.split("\n"), 1)]
    if reader.conditional.stack:  # what follows was left out, maybe to the end
        raise Unsupported("directive >>", len(lines), "IF without END-IF")
    return [x for x in lines if x is not None], reader.constants

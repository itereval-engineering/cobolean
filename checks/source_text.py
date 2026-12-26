"""A small reader of COBOL sources, for the inputs of the tests only. It uses nothing of Cobolean on purpose: a mistake of its parser
must not hide itself by making inputs that agree with it. What this reader does not understand gets no file."""

import re
from pathlib import Path
from typing import NamedTuple

PICTURE = re.compile(r"\bPIC(?:TURE)?\s+(?:IS\s+)?(\S+)")
MAX_FIELDS = 5000
CLAUSES = ("ORGANIZATION", "ORGANISATION", "ACCESS", "FILE", "LINE", "SEQUENTIAL", "INDEXED", "RELATIVE", "RECORD", "STATUS")  # ASSIGN without a name
Level = tuple[int, str]  # the level number, and the rest of the entry


class Field(NamedTuple):
    """An elementary field, with its PICTURE written in full."""

    picture: str
    usage: str  # "", "packed" or "binary"
    separate: bool
    leading: bool

    @property
    def size(self) -> int:
        """How many bytes it takes."""
        digits = self.picture.count("9")
        if self.usage == "packed":
            return digits // 2 + 1
        if self.usage == "binary":
            return 2 if digits <= 4 else 4 if digits <= 9 else 8 if digits <= 18 else 16
        return len(self.picture.replace("V", "").removeprefix("S")) + self.separate


class Span(NamedTuple):
    """Where a key is in its record."""

    start: int
    size: int
    duplicates: bool


class InputFile(NamedTuple):
    """A file that the program reads."""

    name: str
    by_line: bool
    varying: bool
    fields: tuple[Field, ...]
    keys: tuple[Span, ...] = ()  # of an indexed file, the record key first


def lines_of(text: str, free: bool) -> str:
    """Drop the comments and, in fixed format, the columns that are not code."""
    kept = []
    for line in text.replace("\r", "").replace("\x1a", "").split("\n"):
        if not free:
            if line[6:7] in ("*", "/", "D", "d"):
                continue
            line = line[7:72]
        kept.append(line.split("*>")[0])
    return "\n".join(kept)


def with_copybooks(text: str, folders: list[Path], free: bool, depth: int = 0) -> str:
    """Insert the plain COPY. One with REPLACING, or not found, stays in the text."""

    def content(m: re.Match[str]) -> str:
        names = [name + end for name in (m[1], m[1].lower(), m[1].upper()) for end in ("", ".cpy", ".CPY", ".cbl", ".CBL", ".cob", ".copy")]
        found = next((path for folder in folders for name in names if (path := folder / name).is_file()), None)
        if not found or depth > 4:
            return m[0]
        return with_copybooks(lines_of(found.read_bytes().decode("latin-1"), free), folders, free, depth + 1)

    return re.sub(r"\bCOPY\s+[\"']?([\w./-]+?)[\"']?\s*\.(?=\s|$)", content, text, flags=re.I)


def sentences(text: str) -> list[str]:
    """Cut after each period that a space follows, outside of the literals."""
    found, start, quote = [], 0, ""
    for at, c in enumerate(text):
        if quote:
            quote = "" if c == quote else quote
        elif c in "\"'":
            quote = c
        elif c == "." and (at + 1 == len(text) or text[at + 1].isspace()):
            found.append(" ".join(text[start:at].split()))
            start = at + 1
    return found


def _usage(entry: str) -> str | None:
    """Give the usage of an entry; None if its bytes are not known here."""
    if re.search(r"\b(COMP-3|COMPUTATIONAL-3|PACKED-DECIMAL)\b", entry):
        return "packed"
    if re.search(r"\b(COMP|COMPUTATIONAL|BINARY|COMP-4|COMPUTATIONAL-4)\b(?!-)", entry):
        return "binary"
    return None if re.search(r"\b(COMP-\w|COMPUTATIONAL-\w|INDEX|POINTER|BINARY-\w+|FLOAT-\w+)\b", entry) else ""


def _field(entry: str, picture: str, usage: str) -> Field:
    full = re.sub(r"(.)\((\d+)\)", lambda m: m[1] * min(int(m[2]), MAX_FIELDS), picture.upper())
    return Field(full, usage, "SEPARATE" in entry, "LEADING" in entry)


class Layout:
    """The fields of a record, tables repeated and REDEFINES left out, and where each name starts and ends."""

    def __init__(self, levels: list[Level]) -> None:
        self.fields: list[Field] = []
        self.spans: dict[str, tuple[int, int]] = {}
        self.size = 0
        self.understood = bool(levels) and self._add(levels, "") and 0 < len(self.fields) <= MAX_FIELDS

    def _add(self, levels: list[Level], usage: str) -> bool:
        """Add an entry and those below it; False if one is not understood."""
        number, entry = levels[0]
        own, start, count = _usage(entry), self.size, len(self.fields)
        occurs = re.search(r"\bOCCURS\s+(\d+)(\s+TO\s+\d+|.*DEPENDING)?", entry)
        if own is None or number == 66 or (occurs and occurs[2]):
            return False
        if picture := PICTURE.search(entry):
            self.fields.append(_field(entry, picture[1], own or usage))
            self.size += self.fields[-1].size
        elif not self._add_group([level for level in levels[1:] if level[0] != 88], own or usage):
            return False
        self.spans.setdefault(entry.split()[0], (start, self.size - start))
        if occurs and (times := int(occurs[1])) * (len(self.fields) - count) <= MAX_FIELDS:
            self.size = start + times * (self.size - start)
            self.fields += self.fields[count:] * (times - 1)
        return len(self.fields) <= MAX_FIELDS

    def _add_group(self, below: list[Level], usage: str) -> bool:
        while below:
            end = next((n for n, level in enumerate(below) if n and level[0] <= below[0][0]), len(below))
            if not re.search(r"\bREDEFINES\b", below[0][1]) and not self._add(below[:end], usage):
                return False
            below = below[end:]
        return True


def _opened_for_reading(text: str) -> set[str]:
    names: set[str] = set()
    for sentence in re.findall(r"\bOPEN\s+((?:(?:INPUT|OUTPUT|I-O|EXTEND)\b|[\w-]+|[\s,])+)", text):
        mode = ""
        for word in re.split(r"[\s,]+", sentence):
            if word in ("INPUT", "OUTPUT", "I-O", "EXTEND"):
                mode = word
            elif mode in ("INPUT", "I-O"):
                names.add(word)
    return names


def _records(all_sentences: list[str]) -> dict[str, list[Level]]:
    """Give the entries of the records of each FD; -1 marks a COPY that was not inserted."""
    found: dict[str, list[Level]] = {}
    current: list[Level] | None = None
    for sentence in map(str.upper, all_sentences):
        if m := re.match(r"(?:.*SECTION )?(FD|SD) +([\w-]+)", sentence):
            current = found.setdefault(m[2], [])
        elif re.match(r"(WORKING-STORAGE|LINKAGE|LOCAL-STORAGE|SCREEN|REPORT) SECTION|PROCEDURE DIVISION", sentence):
            current = None
        elif current is not None and (m := re.match(r"(\d\d?) +(.*)", sentence)):
            current.append((int(m[1]), m[2]))
        elif current is not None and sentence.startswith("COPY "):
            current.append((-1, sentence))
    return found


def first_record(levels: list[Level]) -> list[Level]:
    """Keep the first description of the record of a file."""
    return levels[: next((n for n, level in enumerate(levels) if n and level[0] == 1), len(levels))]


def _disk_name(literal: str | None, word: str | None, values: dict[str, str]) -> str:
    name = (literal or values.get((word or "").upper()) or word or "").strip()
    unusable = name.startswith("/") or any(x in name for x in ("..", "\\", ":")) or name.upper() in ("DISK", "KEYBOARD", "DISPLAY", "PRINTER")
    return "" if unusable else name


def _keys(clauses: str, layout: Layout) -> tuple[Span, ...]:
    """Find the keys of an indexed file; nothing if one of them is not a field of the record, or if two overlap."""
    named = re.findall(r"\b(ALTERNATE\s+)?(?:RECORD\s+)?KEY\s+(?:IS\s+)?([\w-]+)((?:\s+WITH)?\s+DUPLICATES)?", re.sub(r"\bSTATUS\s+KEY\b", "", clauses.upper()))
    ordered = sorted(named, key=lambda key: bool(key[0]))
    if any(name not in layout.spans for _, name, _ in ordered) or sum(not alternate for alternate, _, _ in ordered) != 1:
        return ()
    keys = tuple(Span(*layout.spans[name], bool(duplicates)) for _, name, duplicates in ordered)
    placed = sorted(keys)
    return () if any(a.start + a.size > b.start for a, b in zip(placed, placed[1:], strict=False)) else keys


def _input_file(name: str, clauses: str, levels: list[Level], description: str) -> InputFile | None:
    """Describe a file; None if this reader is not sure of its records."""
    layout = Layout(first_record(levels))
    by_line, indexed = bool(re.search(r"LINE\s+SEQUENTIAL", clauses, re.I)), bool(re.search(r"\bINDEXED\b", clauses, re.I))
    if not layout.understood or re.search(r"\bRELATIVE\b", clauses, re.I) or (by_line and any(f.usage for f in layout.fields)):
        return None
    keys = _keys(clauses, layout) if indexed else ()
    if indexed and (not keys or len(first_record(levels)) < len(levels)):
        return None
    return InputFile(name, by_line, "VARYING" in description, tuple(layout.fields), keys)


class _Select(NamedTuple):
    file: str
    clauses: str
    name: str  # on the disk; empty if it is not known, or not to be written


def _selects(text: str, parts: list[str]) -> list[_Select]:
    """List the files that the program opens for reading."""
    opened, values = _opened_for_reading(text.upper()), {}
    for part in parts:
        if m := re.match(r"\d\d? +([\w-]+) .*\bVALUE(?: IS)? +[\"']([^\"']+)[\"']", part, re.I):
            values.setdefault(m[1].upper(), m[2])
    found = []
    for part in parts:
        for m in re.finditer(r"\bSELECT\s+(?:OPTIONAL\s+)?([\w-]+)\s+(.*?)(?=\bSELECT\b|$)", part, re.I):
            to = re.search(r"\bASSIGN\s+(?:TO\s+)?(?:(?:DISK|DYNAMIC|EXTERNAL)\s+)?(?:[\"']([^\"']+)[\"']|([\w-]+))", m[2], re.I)
            if to and (to[2] or "").upper() not in CLAUSES and m[1].upper() in opened and (name := _disk_name(to[1], to[2], values)):
                found.append(_Select(m[1].upper(), m[2], name))
    return found


def names_read(text: str) -> list[str]:
    """Name the files, other than indexed and relative ones, that the program opens for reading."""
    return [s.name for s in _selects(text, sentences(text)) if not re.search(r"\b(INDEXED|RELATIVE)\b", s.clauses, re.I)]


def input_files(text: str) -> list[InputFile]:
    """Describe the files that the program opens for reading; `text` comes from `with_copybooks`."""
    parts = sentences(text)
    records = _records(parts)
    descriptions = {m[1]: part.upper() for part in parts if (m := re.match(r"(?:.*SECTION )?FD +([\w-]+)", part.upper()))}
    found = []
    for file, clauses, name in _selects(text, parts):
        levels = records.get(file) or [(-1, "")]
        if min(levels)[0] > 0 and (described := _input_file(name, clauses, levels, descriptions.get(file, ""))):
            found.append(described)
    return found


def constants(text: str) -> list[str]:
    """List the values that the program compares with something, and the numbers just around them."""
    found: dict[str, None] = {}
    for part in re.findall(r"\b(?:IF|WHEN|UNTIL|88)\b([^.]{0,300})", text, re.I):
        for quoted, number in re.findall(r"[\"']([^\"'\n]{1,30})[\"']|(?<![\w.-])(\d{1,9}(?:\.\d+)?)(?![\w-])", part):
            found[quoted or number] = None
            if number.isdigit():
                found.update(dict.fromkeys((str(int(number) + 1), str(max(0, int(number) - 1)))))
    return list(found)[:200]

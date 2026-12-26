"""Inputs made from the text of a program, without the parser of Cobolean, and small changes to them, to look for branches not yet taken."""

import random
import re
from pathlib import Path
from typing import NamedTuple

from source_text import Field, InputFile

WORDS = ["1", "2", "3", "0", "5", "10", "42", "100", "ALICE", "Bob Martin", "Y", "N", "y", "n", "X", "12345", "1500.50", "20240115", "abc", "", "-7", "99"]
TEXTS = ["ANNA", "MARTIN", "SMITH", "PARIS", "ROSE", "A", "B", "Y", "N", "JOHN DOE", "OAK STREET", ""]
FEW = 12  # small numbers and the first keys come often, so that the records of two files meet
Row = tuple[bytes, ...]
Pair = tuple[str, str]


class Inputs(NamedTuple):
    """What a program receives: the lines typed, and the rows of each file."""

    lines: tuple[str, ...]
    rows: dict[str, tuple[Row, ...]]
    samples: dict[str, bytes]  # files that the repository of the program has, changed or not


def _encoded(value: int, size: int, field: Field, signed: bool, negative: bool) -> bytes:
    """Write a number as GnuCOBOL does; a sign that is not separate changes the last digit, or the first."""
    digits = str(value).zfill(size)
    if field.usage == "packed":
        return bytes.fromhex("0" * (size % 2 == 0) + digits + ("D" if negative else "C" if signed else "F"))
    if field.usage == "binary":
        return (-value if negative else value).to_bytes(field.size, "big", signed=signed)
    if field.separate:
        sign = "-" if negative else "+"
        return (sign + digits if field.leading else digits + sign).encode()
    result = bytearray(digits.encode())
    result[0 if field.leading else -1] += 0x40 * negative
    return bytes(result)


class Maker:
    """Makes inputs for one program: `files` and `constants` come from source_text, `types` says that it reads the keyboard."""

    def __init__(self, files: list[InputFile], constants: list[str], samples: dict[str, bytes], types: bool, seed: str) -> None:
        first = {f.name: f for f in reversed(files)}  # two descriptions of one file would write it twice
        self.files = [f for f in first.values() if all(self._known(field) for field in f.fields)]
        self.constants, self.samples = constants, samples
        self.random = random.Random(seed)
        self.useful = types or bool(self.files or samples)  # a program that reads nothing always does the same

    @staticmethod
    def _known(field: Field) -> bool:
        number = re.fullmatch(r"S?[9V]+", field.picture)
        return bool(number) or not field.usage and bool(re.fullmatch(r"[XAB90/Z*,.$+\-CRDV]+", field.picture))

    def _number(self, field: Field, rank: int | None) -> bytes:
        size = field.picture.count("9")
        limit, chosen = 10**size, self.random.choice(self.constants) if self.constants else ""
        if rank is not None:
            value = rank
        elif chosen.replace(".", "").isdigit() and self.random.random() < 0.5:
            whole, _, part = chosen.partition(".")
            decimals = len(field.picture.partition("V")[2])
            value = int(whole + part[:decimals].ljust(decimals, "0"))
        elif self.random.random() < 0.4:
            value = self.random.randint(1, FEW)
        else:
            value = self.random.randrange(10 ** self.random.randint(1, size))
        signed = field.picture.startswith("S")
        return _encoded(value % limit, size, field, signed, signed and rank is None and self.random.random() < 0.2)

    def _holding(self, field: Field, value: str) -> bytes | None:
        """Fill a field with this value; None if it does not fit."""
        size = field.picture.count("9")
        if re.fullmatch(r"S?[9V]+", field.picture):
            digits = plain(value)
            return _encoded(int(digits), size, field, field.picture.startswith("S"), False) if digits.isdigit() and len(digits) <= size else None
        return value.ljust(field.size).encode("latin-1") if len(value) <= field.size and field.picture[0] in "XA" else None

    def follow(self, inputs: Inputs, pairs: list[Pair]) -> Inputs:
        """Take two values that the program compared, look for one in the inputs, and put the other there, or a number beside it."""
        rare = self.random.choice(sorted({b for _, b in pairs}))  # a loop compares the same limit again and again
        old, new = self.random.choice([pair for pair in pairs if pair[1] == rare])[:: self.random.choice((1, 1, 1, -1))]
        if new.isdigit() and self.random.random() < 0.3:
            new = str(max(0, int(new) + self.random.choice((-1, 1))))
        places = [("", n, 0) for n, line in enumerate(inputs.lines) if plain(line) == plain(old)]
        fields = {file.name: file.fields for file in self.files}
        for name, rows in inputs.rows.items():
            places += [(name, r, f) for r, row in enumerate(rows) for f, content in enumerate(row) if plain(read_field(fields[name][f], content)) == plain(old)]
        if not places:
            at = min(int(self.random.expovariate(0.25)), len(inputs.lines))
            return inputs._replace(lines=(*inputs.lines[:at], new, *inputs.lines[at + self.random.randint(0, 1) :]))
        name, r, f = self.random.choice(places)
        if not name:
            return inputs._replace(lines=(*inputs.lines[:r], new, *inputs.lines[r + 1 :]))
        rows = inputs.rows[name]
        if (content := self._holding(fields[name][f], new)) is None:
            return inputs
        return inputs._replace(rows={**inputs.rows, name: (*rows[:r], (*rows[r][:f], content, *rows[r][f + 1 :]), *rows[r + 1 :])})

    def field(self, field: Field, rank: int | None = None) -> bytes:
        """Fill a field with a value that its PICTURE allows, often a constant of the program; `rank` makes the key of a sorted file."""
        if re.fullmatch(r"S?[9V]+", field.picture):
            return self._number(field, rank)
        size = len(field.picture.replace("V", ""))
        if not re.search("[XA]", field.picture):
            return str(self.random.randrange(10 ** min(size, 3))).rjust(size)[-size:].encode()
        if rank is not None:
            return (str(rank).zfill(size)[-size:] if size < 6 else f"K{rank:04d}".ljust(size)).encode()
        if size > 4 and self.random.random() < 0.2:
            return self.field(field, self.random.randint(1, FEW))
        pool = self.constants if self.constants and self.random.random() < 0.6 else TEXTS
        fitting = [text for text in pool if len(text) <= size] or ["A"]
        return self.random.choice(fitting).ljust(size).encode("latin-1")

    def _rows(self, file: InputFile) -> tuple[Row, ...]:
        rank, rows = 0, []
        for _ in range(self.random.randrange(1, 9)):
            rank += self.random.randrange(1, 4)
            rows.append(tuple(self.field(f, None if n else rank) for n, f in enumerate(file.fields)))
        return tuple(rows)

    def _line(self) -> str:
        return self.random.choice(self.constants if self.constants and self.random.random() < 0.6 else WORDS)

    def first(self) -> list[Inputs]:
        """The inputs to start with: no file and a fixed keyboard, then two random ones if the program reads something."""
        fresh = [Inputs(tuple(self._line() for _ in range(60)), {f.name: self._rows(f) for f in self.files}, self.samples) for _ in range(2)]
        return [Inputs(("1", "2", "3", "4", "5"), {}, {}), *(fresh if self.useful else [])]

    def change(self, inputs: Inputs) -> Inputs:
        """Change one to three things: a line typed, a field of a file, a whole file."""
        lines, rows, samples = list(inputs.lines), dict(inputs.rows), dict(inputs.samples)
        for _ in range(self.random.randint(1, 3)):
            if samples and self.random.random() < 0.4:
                name = self.random.choice(list(samples))
                samples[name] = self._change_sample(samples[name])
            elif self.files and self.random.random() < 0.6:
                self._change_file(rows, self.random.choice(self.files))
            else:
                at = min(int(self.random.expovariate(0.25)), len(lines))  # the first lines matter most
                lines[at : at + self.random.randint(0, 1)] = [self._line()] * self.random.randint(0, 1)
        return Inputs(tuple(lines), rows, samples)

    def _change_sample(self, content: bytes) -> bytes:
        """Drop, repeat or change a line of a text; another file stays as it is."""
        lines = content.split(b"\n")
        if b"\0" in content or len(lines) < 2:
            return content
        at, how = self.random.randrange(len(lines)), self.random.random()
        if how < 0.6:
            lines[at] = re.sub(rb"\w+", lambda m: self._like(m[0]) if self.random.random() < 0.3 else m[0], lines[at])
        else:
            lines[at : at + 1] = [lines[at]] * (2 * (how < 0.8))
        return b"\n".join(lines)

    def _like(self, word: bytes) -> bytes:
        """Give another word of the same length, so that the columns stay in place."""
        if word.isdigit():
            return str(self.random.randrange(10 ** min(len(word), 9))).zfill(len(word))[-len(word) :].encode()
        same = [c.encode("latin-1") for c in self.constants if len(c) == len(word)]
        return self.random.choice(same or [word])

    def _change_file(self, rows: dict[str, tuple[Row, ...]], file: InputFile) -> None:
        old = rows.get(file.name)
        if not old or self.random.random() < 0.2:
            rows[file.name] = self._rows(file)
        elif self.random.random() < 0.1:
            rows[file.name] = old + old[:1]
        else:
            r, f = self.random.randrange(len(old)), self.random.randrange(len(file.fields))
            changed = (*old[r][:f], self.field(file.fields[f]), *old[r][f + 1 :])
            rows[file.name] = (*old[:r], changed, *old[r + 1 :])

    def write(self, inputs: Inputs, folder: Path) -> None:
        """Write the files of these inputs; an indexed one as our runtimes read it, its records in the order of the key."""
        for file in self.files:
            if (rows := inputs.rows.get(file.name)) is not None and file.name not in inputs.samples:
                put(folder / file.name, content_of(file, [b"".join(row) for row in rows]))
        for name, content in inputs.samples.items():
            put(folder / name, content)


def put(path: Path, content: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content)


def content_of(file: InputFile, records: list[bytes]) -> bytes:
    """Put the records together as the organization of the file asks."""
    if file.keys:
        return b"".join(in_key_order(file, records))
    if file.by_line:
        return b"".join(r.rstrip(b" ") + b"\n" for r in records)
    if file.varying:
        return b"".join(len(r).to_bytes(2, "big") + b"\0\0" + r for r in records)
    return b"".join(records)


def in_key_order(file: InputFile, records: list[bytes]) -> list[bytes]:
    """Sort the records of an indexed file, and drop those that repeat a key which allows no duplicates."""
    kept: list[bytes] = []
    for key in (key for key in file.keys if not key.duplicates):
        kept = list({record[key.start : key.start + key.size]: record for record in reversed(records)}.values())
        records = kept
    first = file.keys[0]
    return sorted(records, key=lambda record: record[first.start : first.start + first.size])


def plain(value: str) -> str:
    """Write a value so that two forms of the same number are equal: 007.50 and 750 may be the same field."""
    text = value.strip()
    digits = text.lstrip("+-").replace(".", "")
    return digits.lstrip("0") or "0" if digits.isdigit() else text


def read_field(field: Field, content: bytes) -> str:
    """Read the value of a field, without its sign."""
    if field.usage == "packed":
        return content.hex()[:-1]
    if field.usage == "binary":
        return str(int.from_bytes(content, "big"))
    return content.decode("latin-1")


def typed(inputs: Inputs) -> bytes:
    """Give what the keyboard sends."""
    return "".join(line + "\n" for line in inputs.lines).encode("latin-1")

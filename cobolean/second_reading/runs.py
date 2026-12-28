"""The statements that the runtime library executes: what each one gives to the library, as the source says it."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from fractions import Fraction

from cobolean.second_reading.actions import Store
from cobolean.second_reading.operands import ANY, variable
from cobolean.second_reading.records import Data
from cobolean.second_reading.selects import Select
from cobolean.second_reading.stores import Stores
from cobolean.second_reading.words import CannotRead

NONE = ("none",)
ONE = ("number", Fraction(1))


@dataclass
class Run:
    """`names`: the functions of the library that may do it; `given`: its first arguments;
    `key`: the field that KEY names."""

    names: tuple[str, ...]
    given: tuple = ()
    whole: bool = False
    key: tuple | None = None


@dataclass
class Said:
    """What the source says that a statement does."""

    runs: list[Run] = field(default_factory=list)
    stores: list[Store] = field(default_factory=list)


def file_name(name: str) -> tuple:
    return ("file", name)


class Runs(Stores):
    """Reads one statement."""

    files: dict[str, Select]
    advancing: tuple[str, tuple] = ("before", ONE)  # of the last WRITE read: BEFORE or AFTER, and the lines

    def file(self) -> tuple:
        word = self.c.take()
        if word.text not in self.files:
            raise CannotRead(word.line, f"{word.text} is not a file")
        return file_name(word.text)

    def record(self) -> tuple[tuple, tuple]:
        """The record of WRITE, REWRITE or RELEASE, and its file."""
        f, subscripts, part = self.reference()
        if isinstance(f, str) or not f.file or subscripts or part:
            raise CannotRead(self.c.line, "the record of a file")
        return ("field", f.place, (), None), file_name(f.file)

    # -- files -----------------------------------------------------------------------------------
    def open(self) -> Said:
        found, mode = Said(), ""
        modes = {"INPUT": "open_input", "OUTPUT": "open_output", "I-O": "open_io", "EXTEND": "open_extend"}
        while not self.c.done:
            if self.c.see() in modes:
                mode = modes[self.c.take().text]
            elif self.c.see() in self.files:
                found.runs.append(Run((mode,), (self.file(),)))
            else:
                self.c.i += 1  # NO REWIND, REVERSED
        return found

    def close(self) -> Said:
        found = Said()
        while not self.c.done:
            given, how = (self.file(),), "close"
            while not self.c.done and self.c.see() not in self.files:
                word = self.c.take().text
                how = {"REEL": "close_unit", "UNIT": "close_unit", "LOCK": "close_lock", "REWIND": "close_no_rewind"}.get(word, how)
            found.runs.append(Run((how,), given))
        return found

    def read(self) -> Said:
        f = self.file()
        names: tuple[str, ...] = ("read", "read_at_end", "read_key", "read_relative")
        found, key = Said(), None
        while not self.c.done:
            word = self.c.take().text
            if word == "PREVIOUS":
                names = ("read_previous",)
            elif word == "NEXT":
                names = ("read", "read_at_end")
            elif word == "INTO":
                found.stores.append(Store(self.field(), ("record", f[1])))
            elif word == "KEY":
                self.c.skip("IS")
                key = self.field()
        found.runs.append(Run(names, (f,), key=key))
        return found

    def give_back(self) -> Said:
        """RETURN."""
        found = self.read()
        found.runs[0].names = ("return_",)
        return found

    def write(self) -> Said:
        record, f = self.record()
        found = Said()
        if self.c.skip("FROM"):
            found.stores.append(Store(record, self.operand()))
        way = self.c.take().text.lower() if self.c.see() in ("BEFORE", "AFTER") else ""
        if not way:
            relative = self.files[f[1]].organization == "relative"  # its record goes to another area first
            found.runs.append(Run(("write", "write_or"), (f,) if relative else (f, record), not relative))
            return found
        self.c.skip("ADVANCING")
        lines = ANY if self.c.see() not in self.names.declared and self.c.kind() == "word" and self.c.see() not in ("ZERO", "ZEROS") else None
        if lines is None:
            lines = self.operand()
        else:
            lines = ("text", "PAGE")
            self.c.i += 1
        self.c.skip("LINE", "LINES")
        self.advancing = way, lines
        found.runs.append(Run((f"write_{way}",), (f, record, lines)))
        return found

    def rewrite(self) -> Said:
        found = self.write()
        found.runs[0].names = ("rewrite",)
        return found

    def release(self) -> Said:
        found = self.write()
        found.runs[0].names = ("release",)
        return found

    def delete(self) -> Said | None:
        if self.c.see() == "FILE":
            return None
        found = Said([Run(("delete",), (self.file(),))])
        self.c.skip("RECORD")
        return found

    def start(self) -> Said:
        f, op, key = self.file(), "eq", None
        if self.c.skip("KEY"):
            op = self.comparison() or "eq"
            key = self.field()
        return Said([Run(("start",), (f, ("text", op)), key=key)])

    # -- texts -----------------------------------------------------------------------------------
    def string(self) -> Said:
        parts: list[tuple] = []
        group: list[tuple] = []
        while self.c.see() != "INTO":
            if self.c.skip("DELIMITED"):
                self.c.skip("BY")
                limit = NONE if self.c.skip("SIZE") else self.operand()
                parts += [y for x in group for y in (x, limit)]
                group = []
            else:
                group.append(self.operand())
        parts += [y for x in group for y in (x, NONE)]
        self.c.i += 1
        into, pointer = self.field(), NONE
        self.c.skip("WITH")
        if self.c.skip("POINTER"):
            pointer = self.field()
        whole = next((x for x in self.names.data.fields if x.place == into[1]), None)
        if whole and not into[3] and (whole.any_length or variable(whole)):
            into = (*into[:3], (ONE, ANY))
        if into[3]:
            return Said([Run(("string_into_part",), ((*into[:3], None), *into[3], pointer, *parts), True)])
        return Said([Run(("string_into",), (into, pointer, *parts), True)])

    def unstring(self) -> Said:
        source, limits, into = self.operand(), [], []
        if self.c.skip("DELIMITED"):
            self.c.skip("BY")
            more = True
            while more:
                every = ("number", Fraction(self.c.skip("ALL")))
                limits += [every, self.operand()]
                more = self.c.skip("OR")
        self.c.expect("INTO")
        pointer = counter = NONE
        while not self.c.done:
            if self.c.skip("TALLYING"):
                self.c.skip("IN")
                counter = self.field()
            elif self.c.skip("WITH", "POINTER"):
                self.c.skip("POINTER")
                pointer = self.field()
            else:
                into.append(self.field())
                for word in ("DELIMITER", "COUNT"):
                    there = self.c.skip(word)
                    self.c.skip("IN")
                    into.append(self.field() if there else NONE)
        return Said([Run(("unstring",), (source, pointer, counter, ("number", Fraction(len(limits) // 2)), *limits, *into), True)])

    def inspect(self) -> Said:
        a = self.operand()
        found = Said()
        target, suffix = (a,), ""
        if a[0] == "field" and not a[3] and self.ends_in_variable_table(a[1]):  # GnuCOBOL changes the present part
            target, suffix = (a, ONE, ANY), "_part"
        elif a[0] == "field" and a[3]:
            target, suffix = ((*a[:3], None), *a[3]), "_part"
        while not self.c.done:
            how = self.c.expect("TALLYING", "REPLACING", "CONVERTING")
            if how == "TALLYING":
                found.runs.append(Run(("inspect_tally",), (a, *self.counted()), True))
            elif how == "REPLACING":
                found.runs.append(Run((f"inspect_replace{suffix}",), (*target, *self.replaced()), True))
            else:
                x = self.operand()
                self.c.expect("TO")
                found.runs.append(Run((f"inspect_convert{suffix}",), (*target, x, self.operand(), *self.between()), True))
        return found

    def ends_in_variable_table(self, place: int) -> bool:
        return any(variable(f) for f in self.names.data.fields if f.place == place)

    def between(self) -> tuple[tuple, tuple]:
        """BEFORE and AFTER INITIAL."""
        limits = {"BEFORE": NONE, "AFTER": NONE}
        while self.c.see() in limits:
            side = self.c.take().text
            self.c.skip("INITIAL")
            limits[side] = self.operand()
        return limits["BEFORE"], limits["AFTER"]

    def counted(self) -> list[tuple]:
        found: list[tuple] = []
        counter, how = NONE, ""
        while not self.c.done and self.c.see() != "REPLACING":
            if self.is_counter():
                counter, how = self.field(), ""
                self.c.expect("FOR")
            if self.c.see() in ("ALL", "LEADING", "TRAILING"):
                how = self.c.take().text.lower()
            if self.c.skip("CHARACTERS"):
                found += [counter, ("text", "characters"), NONE, *self.between()]
            else:
                found += [counter, ("text", how), self.operand(), *self.between()]
        return found

    def is_counter(self) -> bool:
        """A field with FOR after it, and before anything else that INSPECT may have."""
        k = self.c.i
        words = [str(w) for w in self.c.words[k:]]
        stop = next((n for n, u in enumerate(words) if u in ("FOR", "ALL", "LEADING", "TRAILING", "CHARACTERS", "BEFORE", "AFTER", "REPLACING")), len(words))
        return self.c.kind() == "word" and words[stop : stop + 1] == ["FOR"]

    def replaced(self) -> list[tuple]:
        found: list[tuple] = []
        how = ""
        while not self.c.done:
            if self.c.see() in ("ALL", "LEADING", "FIRST", "TRAILING"):
                how = self.c.take().text.lower()
            if self.c.skip("CHARACTERS"):
                self.c.expect("BY")
                found += [("text", "characters"), NONE, self.operand(), *self.between()]
            else:
                x = self.operand()
                self.c.expect("BY")
                found += [("text", how), x, self.operand(), *self.between()]
        return found


READERS: dict[str, Callable[[Runs], Said | None]] = {
    "OPEN": Runs.open,
    "CLOSE": Runs.close,
    "READ": Runs.read,
    "RETURN": Runs.give_back,
    "WRITE": Runs.write,
    "REWRITE": Runs.rewrite,
    "RELEASE": Runs.release,
    "DELETE": Runs.delete,
    "START": Runs.start,
    "STRING": Runs.string,
    "UNSTRING": Runs.unstring,
    "INSPECT": Runs.inspect,
}


def files_of(data: Data, name: str) -> set[int]:
    """The places of the records of a file."""
    return {f.place for f in data.files.get(name, [])}

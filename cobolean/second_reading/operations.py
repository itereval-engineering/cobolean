"""The operands of the statements that hold no other: what each one sets, gives to the library, and where it goes, in both readings."""

from __future__ import annotations

from collections.abc import Callable
from fractions import Fraction

from cobolean.parser.model import Program
from cobolean.second_reading import runs, stores
from cobolean.second_reading.actions import Actions, Store, actions
from cobolean.second_reading.conditions import Conditions
from cobolean.second_reading.initializing import Initializing
from cobolean.second_reading.leaving import Leaving
from cobolean.second_reading.meaning import equal
from cobolean.second_reading.operands import Names, combine
from cobolean.second_reading.pages import Paging
from cobolean.second_reading.procedure import Procedure
from cobolean.second_reading.records import Field
from cobolean.second_reading.runs import Run, Runs, files_of
from cobolean.second_reading.selects import Select
from cobolean.second_reading.statements import Branch, Statement
from cobolean.second_reading.tree import Node, Tree
from cobolean.second_reading.words import CannotRead, Cursor, Word

#: functions of the library that a statement may call besides its own: they look for the DECLARATIVES
SERVICES = {"file_error", "several_files"}
#: functions that receive the rank of a key: where it is among their arguments
KEYED = {"read_key": 1, "start": 2}
#: what follows FROM in ACCEPT -> the name of this clock in the library
CLOCKS = {
    "DATE": "DATE6", "DATE YYYYMMDD": "DATE8", "DAY": "DAY5", "DAY YYYYDDD": "DAY7", "TIME": "TIME", "DAY-OF-WEEK": "DAY-OF-WEEK",
}  # fmt: skip
FILE_VERBS = {"OPEN", "CLOSE", "READ", "RETURN", "WRITE", "REWRITE", "RELEASE", "DELETE", "START"}


class Operations(Leaving, Initializing, Paging):
    """Says what differs in one statement, or "" . `places`: paragraph of the tree -> its rank in the second reading."""

    def __init__(self, tree: Tree, names: Names, procedure: Procedure, files: dict[str, Select], program: Program, altered: dict, ibm: bool) -> None:
        self.tree, self.names, self.procedure, self.files = tree, names, procedure, files
        self.cobol_files = {f["name"]: name for name, f in program.files.items() if f["name"]}
        self.first_files = program.files
        self.altered, self.ibm = altered, ibm
        self.modules: dict[str, str] = {}  # REPOSITORY PROGRAM: name -> module
        self.places: dict[str, int] = {}
        self.section = ""

    def difference(self, s: Statement, n: Node) -> str:
        theirs = actions(self.tree, n.made, self.names)
        self.keeps_counter(s, theirs)
        if s.verb in stores.READERS:
            mine = stores.said(s.verb, s.head, self.names)
            return "" if mine is None or any(name == "exchange" for name, _ in theirs.runs) else self.stores_differ(mine, theirs)
        if s.verb in runs.READERS:
            reader = Runs(s.head, self.names, set())
            reader.files = self.files
            said = runs.READERS[s.verb](reader)
            if said is None:
                return ""
            if not reader.c.done and s.verb not in FILE_VERBS:
                raise CannotRead(s.word.line, f"{reader.c.take().text} in {s.verb}")
            if s.verb in ("READ", "RETURN"):  # the record itself, that a RELATIVE file leaves in another area
                records = files_of(self.names.data, str(s.head[0]))
                theirs.stores = [x for x in theirs.stores if x.where[1] not in records or x.value[0] != "field" or not self.names.is_added(x.value[1])]
            if s.verb in ("READ", "WRITE"):
                theirs.stores = [x for x in theirs.stores if not self.is_next_number(x)]
            if pages := self.pages_of(said):
                return self.page_differs(s, n, said, theirs, pages)
            return self.stores_differ(said.stores, theirs) or self.runs_differ(said.runs, theirs)
        other: Callable[[Statement, Actions], str] | None = getattr(self, f"{s.verb.lower()}_differs", None)
        return other(s, theirs) if other else ""

    def system_routine(self, s: Statement) -> bool:
        return not self.ibm and s.head[0].kind == "str" and s.head[0].text.startswith(("C$", "CBL_", "SYSTEM", "system"))

    def never_runs(self, s: Statement, branch: Branch) -> bool:
        """ON EXCEPTION of a routine that the runtime library holds, AT END of a random READ, INVALID KEY of a sequential one."""
        if branch.role != "ON":
            return False
        words = {str(w) for w in s.head}
        if s.verb == "CALL":
            return self.system_routine(s)
        f = self.files.get(str(s.head[0])) if s.head else None
        if s.verb != "READ" or not f:
            return False
        in_order = f.organization in ("line", "sequential") or f.access == "sequential" or bool(words & {"NEXT", "PREVIOUS"})
        return branch.condition == ("INVALID KEY" if in_order else "AT END" if f.access == "random" else "")

    # -- fields and library ----------------------------------------------------------------------
    def stores_differ(self, mine: list[Store], theirs: Actions) -> str:
        mine = list(dict.fromkeys(mine))  # as in the tree, where both ways out of a statement may set the same field
        if len(mine) != len(theirs.stores):
            return "the number of fields that it sets"
        for a, b in zip(mine, theirs.stores, strict=True):
            if not equal(a.where, b.where):
                return "a field that it sets"
            if not (self.is_record(a.value[1], b.value) if a.value[0] == "record" else equal(a.value, b.value)):
                return "a value that it stores"
            if b.rounded is not None and a.rounded != b.rounded:
                return "ROUNDED"
        return ""

    def is_next_number(self, x: Store) -> bool:
        """A RELATIVE file read or written in order gives the number of the record to the field of RELATIVE KEY."""
        keys = {k for f in self.files.values() if f.organization == "relative" for k in f.keys}
        number = x.value[1] if x.value[0] == "add" else x.value
        added = number[0] == "field" and self.names.is_added(number[1])
        return added and any(f.place == x.where[1] and f.name in keys for f in self.names.data.fields)

    def is_record(self, file: str, a: tuple) -> bool:
        """The record of a file, or the area that all its records share."""
        return a[0] == "field" and (a[1] in files_of(self.names.data, file) or self.names.is_added(a[1]))

    def runs_differ(self, mine: list[Run], theirs: Actions) -> str:
        found = [(name, given) for name, given in theirs.runs if name not in SERVICES]
        if len(mine) != len(found):
            return "the number of operations"
        for a, (name, given) in zip(mine, found, strict=True):
            if name not in a.names:
                return "the operation"
            if len(given) < len(a.given) or a.whole and len(given) > len(a.given) + (a.given[0][0] == "file"):
                return "the number of operands"
            for k, (x, y) in enumerate(zip(a.given, given, strict=False)):
                if not (y == ("text", next((p for p, c in self.cobol_files.items() if c == x[1]), None)) if x[0] == "file" else equal(x, y)):
                    return f"operand {k + 1}"
            if name in KEYED and self.files[a.given[0][1]].organization == "indexed" and given[KEYED[name]] != ("number", self.rank(a)):
                return "the key"
        return ""

    def rank(self, a: Run) -> int:
        """The rank of the key of an INDEXED file: that which starts where the field of KEY starts, and the first one without KEY."""
        if a.key is None:
            return 0
        file = a.given[0][1]
        wanted = next((f for f in self.names.data.fields if f.place == a.key[1]), None)
        for k, name in enumerate(self.files[file].keys):
            key = next((f for f in self.names.data.named(name, []) if self.file_of(f) == file), None)
            if key and wanted and self.file_of(wanted) == file and wanted.offset == key.offset and wanted.size <= key.size:
                return k
        return -1 if self.ibm else len(self.files[file].keys)  # GnuCOBOL accepts another field, and then finds no record

    @staticmethod
    def file_of(f: Field) -> str:
        """The file whose record holds this field, or "" ."""
        return (f, *f.above())[-1].file

    # -- PERFORM and GO TO -----------------------------------------------------------------------
    def reached(self, c: Cursor) -> tuple[int, int]:
        """The paragraphs that a name written there stands for."""
        word, section = c.take(), ""
        if c.skip("OF", "IN"):
            section = c.take().text
        return self.procedure.reach(word.text.upper(), section, word.line, self.section)

    def ranged(self, c: Cursor) -> tuple[int, int]:
        """The first and the last paragraph of PERFORM a THRU b."""
        first, last = self.reached(c)
        return (first, self.reached(c)[1]) if c.skip("THRU", "THROUGH") else (first, last)

    def perform_differs(self, s: Statement, theirs: Actions) -> str:
        c = Cursor(s.head)
        jumps = [] if s.inline else [self.ranged(c)]
        if [(self.places.get(a), self.places.get(b)) for a, b in theirs.jumps] != jumps:
            return "the paragraph that it runs"
        rest = c.words[c.i :]
        if rest and str(rest[-1]) == "TIMES":
            count = Conditions(rest[:-1], self.names, set()).operand()
            return "" if len(theirs.times) == 1 and equal(count, theirs.times[0]) else "TIMES"
        mine = varied(rest, self.names)
        there = [[equal(a.where, b.where) and equal(a.value, b.value) for b in theirs.stores] for a in mine]
        return "" if all(map(any, there)) and all(map(any, zip(*there, strict=True))) and bool(mine) == bool(theirs.stores) else "VARYING"

    def go_differs(self, s: Statement, theirs: Actions) -> str:
        c = Cursor(s.head)
        c.skip("TO")
        jumps = []
        while not c.done and c.see() not in ("DEPENDING", "ON"):
            jumps.append(self.reached(c)[0])
        c.skip("DEPENDING")
        c.skip("ON")
        if not c.done:
            choice = Conditions(c.words[c.i :], self.names, set()).operand()
            if not theirs.tests or not all(t[0] == "relation" and equal(choice, t[2]) for t in theirs.tests):
                return "DEPENDING ON"
        return "" if [self.places.get(a) for a, _ in theirs.jumps] == jumps else "the paragraph where it goes"

    def alter_differs(self, s: Statement, theirs: Actions) -> str:
        """In the tree, ALTER gives a number to a field: the rank of the new target among those of the paragraph."""
        c, mine = Cursor(s.head), []
        while not c.done:
            source = self.reached(c)
            c.expect("TO")
            if c.skip("PROCEED"):
                c.expect("TO")
            mine.append((source, self.reached(c)))
        switches = {item.name: (source, targets) for source, item, targets in self.altered.values()}
        found = []
        for name, k in theirs.known.items():
            source, targets = switches[name]
            found.append(tuple(self.procedure.reach(x[1], x[2] or "", s.word.line, self.section) for x in (source, targets[int(k[1]) - 1])))
        return "" if found == mine else "the paragraph where it goes"

    # -- other statements ------------------------------------------------------------------------
    def call_differs(self, s: Statement, theirs: Actions) -> str:
        if not theirs.calls or theirs.calls[0][9] is not None:  # a routine of the system, or a call that stops the program
            return ""
        c = Conditions(s.head, self.names, set())
        c.c.skip("STATIC", "DYNAMIC")
        call = theirs.calls[0]
        if c.c.kind() == "str" and c.c.words[c.c.i].text != call[1]:
            return "the program"
        if c.c.see() in self.modules and not self.names.is_field(c.c.see()):
            if self.modules[c.c.take().text] != call[1]:
                return "the program"
        else:
            c.operand()
        given: list[tuple] = []
        if c.c.skip("USING"):
            while not c.c.done and c.c.see() not in ("RETURNING", "GIVING"):
                if not c.c.skip("BY", "REFERENCE", "CONTENT"):
                    given.append(c.operand())
        if len(given) != len(call[2]):
            return "the number of arguments"
        known = theirs.known
        for a, b in zip(given, call[2], strict=True):
            if b[0] == "content":
                b = b[1]
            x = self.tree.operand(b)
            if not equal(a, known.get(x[1], x) if x[0] == "field" else x):
                return "an argument"
        return ""

    def display_differs(self, s: Statement, theirs: Actions) -> str:
        names = {"display", "display_no_advancing", "display_error"}
        if len(theirs.runs) != 1 or theirs.runs[0][0] not in names:
            return ""
        c = Conditions(s.head, self.names, set())
        shown = []
        while not c.c.done and not (c.c.see() in ("UPON", "WITH", "NO") and c.c.see() not in self.names.declared):
            shown.append(c.operand())
        kept = "NO" in map(str, c.c.words[c.c.i :])
        name, given = theirs.runs[0]
        error = bool({"SYSERR", "STDERR", "STANDARD-ERROR"} & {str(w) for w in c.c.words[c.c.i :]})
        if error != (name == "display_error"):
            return "UPON"
        if kept != (name == "display_no_advancing"):
            return "NO ADVANCING"
        return "" if len(shown) == len(given) and all(map(shows, shown, given)) else "what it shows"

    def accept_differs(self, s: Statement, theirs: Actions) -> str:
        c = Conditions(s.head, self.names, set())
        a = c.field() if self.names.is_field(str(s.head[0])) else None
        fields = [x for name, given in theirs.runs if name in ("accept", "accept_argument", "exchange") for x in given] + [x.where for x in theirs.stores]
        screen = any(name in ("exchange", "accept_omitted") for name, _ in theirs.runs)
        if a is None and not screen or a is not None and not any(equal(a, b) for b in fields):
            return "the field"
        asked = [str(w) for w in c.c.words[c.c.i :]]
        clocks = {CLOCKS[" ".join(asked[1:])]} if asked[:1] == ["FROM"] and " ".join(asked[1:]) in CLOCKS else set()
        key = [x[-1] for name, x in theirs.runs if name == "exchange" and str(x[0][1]).startswith("SCREEN KEY ")]
        if asked[:2] == ["FROM", "ESCAPE"] or key:
            return "" if asked[:2] == ["FROM", "ESCAPE"] and [(x.where, x.value) for x in theirs.stores] == [(a, k) for k in key] else "what it reads"
        read = {x.value[2][1] for x in theirs.stores if x.value[:2] == ("call", "clock")}
        named = [x.value[2] for x in theirs.stores if x.value[:2] == ("call", "environment")]
        if asked[:2] == ["FROM", "ENVIRONMENT"]:
            c.c.i += 2
            return "" if named and equal(c.operand(), named[0]) else "the variable that it reads"
        return "" if read == clocks else "what it reads"


def is_trim(a: tuple) -> bool:
    return a[0] == "call" and str(a[1]).startswith("TRIM")


def shows(mine: tuple, theirs: tuple) -> bool:
    """A number is shown without its spaces: the first reading leaves out the TRIM of a number, and adds one to a result."""
    if is_trim(mine) == is_trim(theirs):
        return equal(mine, theirs)
    return equal(untrimmed(mine), theirs) if is_trim(mine) else mine[0] != "field" and equal(mine, untrimmed(theirs))


def untrimmed(a: tuple) -> tuple:
    return untrimmed(a[2]) if is_trim(a) else a


def varied(words: list[Word], names: Names) -> list[Store]:
    """The fields that VARYING and AFTER set: first the start, then the step."""
    c = Conditions(words, names, set())
    found = []
    while not c.c.done:
        if c.c.take().text == "VARYING" or c.c.words[c.c.i - 1].text == "AFTER" and c.c.see() not in ("", "UNTIL", "VARYING"):
            a = c.field()
            c.c.expect("FROM")
            start = c.expression()
            step = c.expression() if c.c.skip("BY") else ("number", Fraction(1))
            found += [Store(a, start), Store(a, combine("add", a, step))]
    return found

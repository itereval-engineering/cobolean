"""CALL, DISPLAY, ACCEPT and the variables of the system, in both readings."""

from __future__ import annotations

from cobolean.second_reading.actions import Actions, Store
from cobolean.second_reading.conditions import Conditions
from cobolean.second_reading.meaning import equal
from cobolean.second_reading.operands import Names
from cobolean.second_reading.procedure import Procedure
from cobolean.second_reading.statements import Statement
from cobolean.second_reading.tree import Tree
from cobolean.second_reading.words import CannotRead, Word

#: what follows FROM in ACCEPT -> the name of this clock in the library
CLOCKS = {
    "DATE": "DATE6", "DATE YYYYMMDD": "DATE8", "DAY": "DAY5", "DAY YYYYDDD": "DAY7", "TIME": "TIME", "DAY-OF-WEEK": "DAY-OF-WEEK",
}  # fmt: skip
#: functions of the library that receive the name of a variable
VARIABLES = {"environment", "has_environment", "set_environment"}
FILE_DETAILS = "CBL_CHECK_FILE_EXIST"


def named_variables(procedure: Procedure) -> dict[int, list[Word]]:
    """Place of a statement -> the words that DISPLAY ... UPON ENVIRONMENT-NAME gives, just before it."""
    found, before = {}, None
    for p in procedure.paragraphs:
        for s in (x for y in p.body for x in y.inner()):
            if before and [str(w) for w in before.head[-2:]] == ["UPON", "ENVIRONMENT-NAME"]:
                found[s.word.place] = before.head[:-2]
            before = s
    return found


class Outside:
    """What a program asks of other programs and of the system."""

    tree: Tree
    names: Names
    ibm: bool
    modules: dict[str, str]
    named_variables: dict[int, list[Word]]

    def stores_differ(self, mine: list[Store], theirs: Actions) -> str:
        raise NotImplementedError

    # -- variables of the system -----------------------------------------------------------------
    def is_variable(self, s: Statement) -> bool:
        """Whether the statement gives a value to a variable of the system."""
        texts = [str(w) for w in s.head]
        by_set = s.verb == "SET" and texts[0] == "ENVIRONMENT" and "ENVIRONMENT" not in self.names.declared
        return by_set or s.verb == "DISPLAY" and texts[-2:] == ["UPON", "ENVIRONMENT-VALUE"]

    def variable_differs(self, s: Statement, theirs: Actions) -> str:
        """A figurative constant is one character."""
        if s.verb == "SET":
            c = Conditions(s.head[1:], self.names, set())
            name = c.operand()
            c.c.expect("TO")
        else:
            c, name = Conditions(s.head[:-2], self.names, set()), self.variable(s)
        value = c.operand()
        if not c.c.done:
            raise CannotRead(s.word.line, f"{c.c.take().text} in {s.verb}")
        if [x for x, _ in theirs.runs] != ["set_environment"] or theirs.stores:
            return "the variable or its value"
        mine = [("text", x[1]) if x[0] == "fill" else x for x in (name, value)]
        return "" if all(map(equal, mine, theirs.runs[0][1])) else "the variable or its value"

    def variable(self, s: Statement) -> tuple:
        """The name given just before to ENVIRONMENT-NAME."""
        if s.word.place not in self.named_variables:
            raise CannotRead(s.word.line, "ENVIRONMENT-VALUE without the name of the variable just before")
        return Conditions(self.named_variables[s.word.place], self.names, set()).operand()

    # -- other statements ------------------------------------------------------------------------
    def system_routine(self, s: Statement) -> bool:
        return not self.ibm and s.head[0].kind == "str" and s.head[0].text.startswith(("C$", "CBL_", "SYSTEM", "system"))

    def call_differs(self, s: Statement, theirs: Actions) -> str:
        if self.system_routine(s) and s.head[0].text == FILE_DETAILS:
            return self.file_details_differ(s, theirs)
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

    def file_details_differ(self, s: Statement, theirs: Actions) -> str:
        """The name of the file and the area that receives its size and its date, then the field that receives the answer."""
        c = Conditions(s.head[1:], self.names, set())
        c.c.expect("USING")
        given = []
        while not c.c.done and c.c.see() not in ("RETURNING", "GIVING"):
            if not c.c.skip("BY", "REFERENCE"):
                given.append(c.operand())
        answer = c.field() if c.c.skip("RETURNING", "GIVING") and (c.c.skip("INTO") or True) else ("field", "RETURN-CODE", (), None)
        if len(theirs.runs) != 1 or theirs.runs[0][0] != "exchange" or len(given) != 2 or not c.c.done:
            return "the call"
        what, one, name, hidden, area = theirs.runs[0][1]
        if (what, one) != (("text", "FILE DETAILS"), ("number", 1)) or not equal(given[0], name) or not equal(given[1], area):
            return "an argument"
        kept = [(x.where, x.value) for x in theirs.stores]
        return "" if self.names.is_added(hidden[1]) and len(kept) == 1 and equal(answer, kept[0][0]) and kept[0][1] == hidden else "the answer"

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
        if asked[:2] in (["FROM", "ENVIRONMENT"], ["FROM", "ENVIRONMENT-VALUE"]):
            c.c.i += 2
            wanted = c.operand() if asked[1] == "ENVIRONMENT" else self.variable(s)
            return "" if named and all(equal(wanted, x) for x in named) else "the variable that it reads"
        return "" if read == clocks else "what it reads"


def takes_digits(e: object) -> bool:
    """Whether the first reading gives the value of a number to a variable of the system, or to its name. GnuCOBOL gives the bytes of
    the field: -5 in PIC S9(3) is 00u."""
    if not isinstance(e, tuple):
        return False
    given = e[2] if e[:1] in (("prim",), ("eff",), ("effif",)) and e[1] in VARIABLES else ()
    return any(x[0] == "load" and x[1] != "text" for x in given) or any(map(takes_digits, e))


def is_trim(a: tuple) -> bool:
    return a[0] == "call" and str(a[1]).startswith("TRIM")


def shows(mine: tuple, theirs: tuple) -> bool:
    """A number is shown without its spaces: the first reading leaves out the TRIM of a number, and adds one to a result."""
    if is_trim(mine) == is_trim(theirs):
        return equal(mine, theirs)
    return equal(untrimmed(mine), theirs) if is_trim(mine) else mine[0] != "field" and equal(mine, untrimmed(theirs))


def untrimmed(a: tuple) -> tuple:
    return untrimmed(a[2]) if is_trim(a) else a

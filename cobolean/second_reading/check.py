"""Entry point: compares the second reading of one program with the first one."""

from __future__ import annotations

from typing import Any

from cobolean.second_reading.comparison import Comparison, Difference
from cobolean.second_reading.conditions import CannotRead
from cobolean.second_reading.data_division import DataReader, lay_out
from cobolean.second_reading.fields import compare_fields
from cobolean.second_reading.operands import Names
from cobolean.second_reading.operations import Operations
from cobolean.second_reading.paragraphs import compare_procedure
from cobolean.second_reading.procedure import GIVEN, read_procedure
from cobolean.second_reading.records import put_constants
from cobolean.second_reading.selects import file_differs, selects
from cobolean.second_reading.tree import Tree
from cobolean.second_reading.words import Cursor, Word, words_of
from cobolean.source import Tok, Unsupported

#: words of PROCEDURE DIVISION USING that are no parameters
PASSED = {"USING", "BY", "REFERENCE", "CHAINING", "OPTIONAL"}
#: what the second reading may raise on a form that it does not expect
UNEXPECTED = (LookupError, StopIteration, ValueError, TypeError, AttributeError)


def confirm(tokens: list[Tok], parser: Any) -> Unsupported | None:
    """Why the program must be refused, or None when both readings agree. `parser`: the first reading, after `program()`."""
    try:
        compare(tokens, parser)
    except Difference as e:
        return Unsupported("two readings differ", e.line, e.what)
    except CannotRead as e:
        return Unsupported("second reading", e.line, e.reason)
    except UNEXPECTED as e:  # a refusal, and not a crash: nothing confirms the first reading
        return Unsupported("second reading", 0, f"{type(e).__name__}: {e}")
    return None


def compare(tokens: list[Tok], parser: Any) -> None:
    ibm = parser.ibm is not None
    words = words_of(tokens, ibm)
    head, data_words, code = divisions(words)
    data = DataReader(data_words, ibm).read()
    lay_out(data, ibm)
    places = {id(t): k for k, t in enumerate(tokens)}
    compare_fields(data, parser.p, places)
    texts = [str(w) for w in head]
    if parser.p.dpc != ("DECIMAL-POINT" in texts):
        raise Difference(0, "DECIMAL-POINT IS COMMA is not the same")
    names = Names(data, "INTRINSIC" in texts, lambda name: parser.in_cics and name.startswith(("EIB", "DFH")))
    names.program, names.ibm = program_name(head), ibm
    classes = {texts[k + 1] for k, x in enumerate(texts[:-1]) if x == "CLASS"}
    procedure = read_procedure(put_constants(code, data.constants))
    using = [x for x in procedure.using if x not in PASSED]
    if [x for x in parser.p.using if x not in GIVEN or not parser.in_cics] != [x for x in using if x not in GIVEN or not parser.in_cics]:
        raise Difference(code[0].line if code else 0, "PROCEDURE DIVISION USING is not the same")
    tens = {f.place: -f.shape.decimals for f in data.fields if f.shape.decimals < 0}
    tree = Tree(places, [*parser.p.items, *parser.p.all], names, tens)
    files = selects(head)
    for name, f in parser.p.files.items():
        if what := file_differs(files[name], data.described.get(name, []), f) if name in files else "SELECT":
            raise Difference(f["line"], f"{what} of the file {name} is not the same")
    operations = Operations(tree, names, procedure, files, parser.p, parser.altered, ibm)
    operations.modules = {} if ibm else modules(head)
    compare_procedure(procedure, parser.p, tree, Comparison(tree, names, classes, operations))


def program_name(head: list[Word]) -> str:
    c = Cursor(head)
    while not c.done and c.take().text != "PROGRAM-ID":
        pass
    if c.kind() == "dot":
        c.i += 1
    return "" if c.done else c.take().raw or head[c.i - 1].text


def modules(head: list[Word]) -> dict[str, str]:
    """PROGRAM name [AS "module"] of the REPOSITORY paragraph."""
    c, found = Cursor(head), {}
    while not c.done and c.take().text != "REPOSITORY":
        pass
    while not c.done:
        if c.take().text == "PROGRAM" and c.kind() == "word":
            name = c.take()
            found[name.text] = c.take().text if c.skip("AS") else name.raw or name.text
    return found


def divisions(words: list[Word]) -> tuple[list[Word], list[Word], list[Word]]:
    """The words before the DATA DIVISION, those of its entries, and those that follow PROCEDURE DIVISION."""

    def start(name: str) -> int | None:
        return next((k for k, w in enumerate(words[:-1]) if str(w) == name and str(words[k + 1]) == "DIVISION"), None)

    data, code = start("DATA"), start("PROCEDURE")
    if code is None:
        raise CannotRead(words[0].line, "no PROCEDURE DIVISION")
    end = next((k for k, w in enumerate(words[code:-1], code) if str(w) == "END" and str(words[k + 1]) == "PROGRAM" and words[k - 1].kind == "dot"), len(words))
    end = min(end, next((k for k, w in enumerate(words[code:-1], code) if str(w) in ("IDENTIFICATION", "ID") and str(words[k + 1]) == "DIVISION"), end))
    return words[: data or code], words[data + 3 : code] if data is not None else [], words[code + 2 : end]

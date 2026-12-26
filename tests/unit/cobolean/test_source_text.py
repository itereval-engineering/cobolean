"""The reader of the differential tests, which must stay independent of the parser that it helps to test."""

import ast
import importlib.util
import sys
from pathlib import Path
from types import ModuleType

import pytest

PROGRAM = """\
       SELECT CUSTOMERS ASSIGN TO "CUST.DAT" ORGANIZATION IS INDEXED
           ACCESS IS DYNAMIC RECORD KEY IS CUST-ID
           ALTERNATE RECORD KEY IS CUST-NAME WITH DUPLICATES
           FILE STATUS IS ST.
       SELECT RATES ASSIGN TO RATE-FILE ORGANIZATION LINE SEQUENTIAL.
       SELECT REPORT-FILE ASSIGN TO "OUT.TXT".
       DATA DIVISION.
       FILE SECTION.
       FD CUSTOMERS.
       01 CUST-REC.
          05 CUST-TYPE PIC X.
          05 CUST-ID PIC 9(4).
          05 CUST-NAME PIC X(10).
          05 CUST-OLD REDEFINES CUST-NAME PIC 9(10).
          05 CUST-DUE PIC S9(5)V99 COMP-3 OCCURS 2 TIMES.
       FD RATES.
       01 RATE-REC PIC X(20).
       FD REPORT-FILE.
       01 REPORT-REC PIC X(80).
       WORKING-STORAGE SECTION.
      * IF OLD-COMMENT = 777
       01 RATE-FILE PIC X(9) VALUE "RATES.TXT".
       PROCEDURE DIVISION.
           OPEN INPUT CUSTOMERS RATES OUTPUT REPORT-FILE.
           IF CUST-TYPE = "Q" OR CUST-ID > 250 DISPLAY "HELLO".
"""


@pytest.fixture
def source_text(root: Path, monkeypatch: pytest.MonkeyPatch) -> ModuleType:
    """Load the script, which is not part of the package."""
    spec = importlib.util.spec_from_file_location("source_text", root / "checks" / "source_text.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, "source_text", module)
    spec.loader.exec_module(module)
    return module


def test_files_and_keys_are_found(source_text: ModuleType) -> None:
    """Their places decide what the program under test reads."""
    # GIVEN a program that reads an indexed file and a text
    text = source_text.lines_of(PROGRAM, free=False)
    # WHEN its files are described
    customers, rates = source_text.input_files(text)
    # THEN the keys, the packed table and the name kept in a field are right, and the output file is left out
    assert [tuple(key) for key in customers.keys] == [(1, 4, False), (5, 10, True)]
    assert [field.size for field in customers.fields] == [1, 4, 10, 4, 4]
    assert (rates.name, rates.by_line) == ("RATES.TXT", True)


def test_constants_are_those_that_the_program_tests(source_text: ModuleType) -> None:
    """They lead to the branches."""
    # GIVEN the code of the program, without its comments
    text = source_text.lines_of(PROGRAM, free=False)
    # WHEN the constants are listed
    constants = source_text.constants(text)
    # THEN the numbers around each limit are there too
    assert {"Q", "249", "250", "251"} <= set(constants)
    assert "777" not in constants


@pytest.mark.parametrize("name", ["source_text.py", "source_inputs.py"])
def test_nothing_comes_from_the_translator(root: Path, name: str) -> None:
    """A mistake of the parser would otherwise shape the inputs meant to find it."""
    # GIVEN a script that makes inputs
    tree = ast.parse((root / "checks" / name).read_text(encoding="utf-8"))
    # WHEN its imports are listed
    imported = {node.module or "" for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)}
    imported |= {alias.name for node in ast.walk(tree) if isinstance(node, ast.Import) for alias in node.names}
    # THEN none is of the package
    assert not [module for module in imported if module.startswith("cobolean")]

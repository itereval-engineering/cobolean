"""The name given by ASSIGN is read like GnuCOBOL 3.1.2 reads it."""

import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

import pytest

Command = Callable[..., subprocess.CompletedProcess[str]]

PROGRAM = """\
IDENTIFICATION DIVISION.
PROGRAM-ID. T.
ENVIRONMENT DIVISION.
INPUT-OUTPUT SECTION.
FILE-CONTROL.
    SELECT F ASSIGN TO {assign} ORGANIZATION SEQUENTIAL FILE STATUS ST.
DATA DIVISION.
FILE SECTION.
FD F{clause}.
01 R PIC X(3).
WORKING-STORAGE SECTION.
01 ST PIC XX.
PROCEDURE DIVISION.
    OPEN OUTPUT F.
    DISPLAY ST.
    STOP RUN.
"""


@pytest.mark.parametrize(("assign", "clause"), [('"{}"', ""), ("DISK", ' VALUE OF FILE-ID IS "{}"')])
@pytest.mark.parametrize(("name", "status", "files"), [("  ", "31", []), ("A ", "00", ["A"])])
def test_spaces_at_the_end_of_a_file_name_are_dropped(
    cobolean: Command, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, run_python: Command, assign: str, clause: str, name: str, status: str, files: list[str]
) -> None:
    """A name made of spaces is no name; a file called "A " would never be found by the other programs."""
    # GIVEN a program that creates this file
    source = tmp_path / "T.cbl"
    source.write_text(PROGRAM.format(assign=assign.format(name), clause=clause.format(name)), encoding="utf-8")
    translation = cobolean(source, "--free", "-o", tmp_path / "out")
    assert translation.returncode == 0, translation.stdout + translation.stderr
    # WHEN it runs in an empty folder
    work = tmp_path / "work"
    work.mkdir()
    monkeypatch.chdir(work)
    result = run_python(tmp_path / "out" / "t.py")
    # THEN the status and the file are those of the compiled COBOL program
    assert result.stdout == status + "\n"
    assert [p.name for p in work.iterdir()] == files


@pytest.mark.parametrize(
    ("name", "variable", "stops"),
    [
        ("CLIENT", "DD_CLIENT", True),
        ("CLIENT", "dd_CLIENT", True),
        ("CLIENT", "CLIENT", True),
        ("CLIENT.DAT", "DD_CLIENT_DAT", True),
        ("./CLIENT", "COB_FILE_PATH", True),
        ("CLIENT", "DD_client", False),
        ("./CLIENT", "DD_CLIENT", False),
    ],
)
def test_environment_variable_that_changes_the_file(
    cobolean: Command, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, run_python: Command, name: str, variable: str, stops: bool
) -> None:
    """GnuCOBOL would open another file: the translation stops before it touches one."""
    if sys.platform == "win32" and variable in ("dd_CLIENT", "DD_client"):
        pytest.skip("Windows does not keep the case of the names of variables")
    # GIVEN a program that creates a file, and a variable of the environment
    source = tmp_path / "T.cbl"
    source.write_text(PROGRAM.format(assign=f'"{name}"', clause=""), encoding="utf-8")
    translation = cobolean(source, "--free", "-o", tmp_path / "out")
    assert translation.returncode == 0, translation.stdout + translation.stderr
    work = tmp_path / "work"
    work.mkdir()
    monkeypatch.chdir(work)
    monkeypatch.setenv(variable, "other")
    # WHEN it runs
    result = run_python(tmp_path / "out" / "t.py")
    # THEN it stops and names the variable, if GnuCOBOL reads it
    assert result.returncode == (77 if stops else 0), result.stderr
    assert (variable in result.stderr) == stops
    assert len(list(work.iterdir())) == (0 if stops else 1)


@pytest.mark.parametrize(
    ("mode", "clause", "name"), [("INPUT", "SEQUENTIAL", "text/f"), ("EXTEND", "SEQUENTIAL", "text/a/f"), ("OUTPUT", "INDEXED RECORD KEY R", "text")]
)
def test_file_of_another_kind(
    cobolean: Command, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, run_python: Command, mode: str, clause: str, name: str
) -> None:
    """A file where a folder is expected, or a text where OPEN OUTPUT expects an indexed file: the text is kept."""
    # GIVEN a text file and a program that takes it for something else
    source = tmp_path / "T.cbl"
    program = PROGRAM.format(assign=f'"{name}"', clause="").replace("OUTPUT F", mode + " F").replace("ORGANIZATION SEQUENTIAL", "ORGANIZATION " + clause)
    source.write_text(program, encoding="utf-8")
    translation = cobolean(source, "--free", "-o", tmp_path / "out")
    assert translation.returncode == 0, translation.stdout + translation.stderr
    monkeypatch.chdir(tmp_path)
    (tmp_path / "text").write_text("a text\n", encoding="utf-8")
    # WHEN it runs
    result = run_python(tmp_path / "out" / "t.py")
    # THEN it stops, and the text is still there
    assert result.returncode == 77, result.stdout + result.stderr
    assert (tmp_path / "text").read_text(encoding="utf-8") == "a text\n"


@pytest.mark.parametrize(
    ("assign", "file"),
    [
        ("PRINTER", "PRINTER"),
        ("PRINTER-1", "PRINTER-1"),
        ("PRINT", "LPT1"),
        ('PRINTER "u"', "u"),
        ("PRINTER LIST", "LIST"),
        ("EXTERNAL My-Sales", "Sales"),
        ("EXTERNAL ST", "ST"),
    ],
)
def test_file_of_a_device(cobolean: Command, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, run_python: Command, assign: str, file: str) -> None:
    """A device before a name changes nothing. EXTERNAL gives the word after its last hyphen, even if a field has this name."""
    if sys.platform == "win32" and file == "LPT1":
        pytest.skip("Windows keeps this name for a printer")
    # GIVEN a program that creates this file
    source = tmp_path / "T.cbl"
    source.write_text(PROGRAM.format(assign=assign, clause=""), encoding="utf-8")
    translation = cobolean(source, "--free", "-o", tmp_path / "out")
    assert translation.returncode == 0, translation.stdout + translation.stderr
    # WHEN it runs in an empty folder
    work = tmp_path / "work"
    work.mkdir()
    monkeypatch.chdir(work)
    run_python(tmp_path / "out" / "t.py")
    # THEN the file is that of the compiled COBOL program
    assert [p.name for p in work.iterdir()] == [file]

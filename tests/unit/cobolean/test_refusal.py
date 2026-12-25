"""A program outside the model must be refused as a whole, never half translated."""

import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest

Command = Callable[..., subprocess.CompletedProcess[str]]


POINTER_PROGRAM = """\
       IDENTIFICATION DIVISION.
       PROGRAM-ID. X.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 P POINTER.
       PROCEDURE DIVISION.
           STOP RUN.
"""


def test_unsupported_program_writes_nothing(cobolean: Command, tmp_path: Path) -> None:
    """A partial translation would look usable and be wrong."""
    # GIVEN a program that uses a pointer, which is not modelled
    source = tmp_path / "X.cbl"
    source.write_text(POINTER_PROGRAM, encoding="utf-8")
    output = tmp_path / "out"
    # WHEN it is translated
    result = cobolean(source, "-o", output)
    # THEN it is refused with the line number, and no file exists
    assert result.returncode == 2
    assert "line 5" in result.stdout + result.stderr
    assert not output.exists()


def test_a_missing_copybook_is_named(cobolean: Command, tmp_path: Path) -> None:
    """The reader has to ask someone for this very file."""
    # GIVEN a program that copies a member of IBM MQ
    source = tmp_path / "X.cbl"
    source.write_text(POINTER_PROGRAM.replace("01 P POINTER.", "COPY CMQODV."), encoding="utf-8")
    # WHEN it is translated
    result = cobolean(source, "--ibm", "EXTEND")
    # THEN the refusal names the file and who delivers it
    assert result.returncode == 2
    assert "CMQODV.cpy" in result.stdout + result.stderr
    assert "IBM MQ delivers it" in result.stdout + result.stderr


@pytest.mark.parametrize(
    ("text", "damaged", "reason"),
    [
        ("       PROCEDURE DIVISION.\n", "", "no COBOL statement found"),
        ("       01 P POINTER.\n", "       01 P PIC X(3) VALUE ALL 01.\n", "text expected after ALL"),
        ("       01 P POINTER.\n", "       0.00 P PIC X(3).\n", "level number expected"),
    ],
)
def test_a_damaged_source_is_refused_and_does_not_crash(cobolean: Command, tmp_path: Path, text: str, damaged: str, reason: str) -> None:
    """A source is often cut or badly transferred: the reader needs the line, not a traceback."""
    # GIVEN a program with a damaged line
    source = tmp_path / "X.cbl"
    source.write_text(POINTER_PROGRAM.replace("POINTER", "PIC X", text != "       01 P POINTER.\n").replace(text, damaged), encoding="utf-8")
    # WHEN it is translated
    result = cobolean(source, "--ibm", "EXTEND")
    # THEN it is refused with a reason
    assert result.returncode == 2
    assert reason in result.stdout + result.stderr

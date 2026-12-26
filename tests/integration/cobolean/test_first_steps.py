"""What a newcomer meets first: a typo, a missing tool, a folder that cannot be written."""

import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest

from cobolean.installed import installed

Command = Callable[..., subprocess.CompletedProcess[str]]

PROGRAM = """\
       IDENTIFICATION DIVISION.
       PROGRAM-ID. TEXTS.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 A PIC 9(3) VALUE 7.
       PROCEDURE DIVISION.
       MAIN-PARA.
           DISPLAY A.
           STOP RUN.
"""


@pytest.fixture
def source(tmp_path: Path) -> Path:
    file = tmp_path / "TEXTS.cbl"
    file.write_text(PROGRAM, encoding="utf-8")
    return file


@pytest.mark.parametrize(
    ("before", "after", "line", "expected"),
    [
        ("DISPLAY A", "DISPLYA A", "line 8", "Check the spelling"),
        ("DISPLAY A", "DISPLAY B", "line 8", "B is not declared"),
        ("PROCEDURE DIVISION.", "PROCEDUR DIVISION.", "program:", "the spelling of this header"),
        ("VALUE 7.", "VALUE 7", "program:", "the period before it"),
        ("DISPLAY A", "PERFORM NOWHERE", "line 8", "the paragraph NOWHERE does not exist"),
        ("DISPLAY A", "COMPUTE A = 1.5 ** 2.5", "line 8", "put one of the constants in a field"),
    ],
)
def test_refusal_says_what_to_do(cobolean: Command, source: Path, before: str, after: str, line: str, expected: str) -> None:
    """A refusal without advice leaves the user alone with our vocabulary."""
    # GIVEN a program with one mistake
    source.write_text(PROGRAM.replace(before, after), encoding="utf-8")
    # WHEN it is translated
    result = cobolean(source, "-o", source.parent / "out")
    # THEN the refusal gives the line and the advice
    assert result.returncode == 2
    assert line in result.stderr
    assert expected in result.stderr


def test_unwritable_output_is_not_a_refused_proof(cobolean: Command, source: Path) -> None:
    """Exit code 1 means that the proof is refused, so no other error may use it."""
    # GIVEN an output folder whose name is taken by a file
    taken = source.parent / "taken"
    taken.write_text("", encoding="utf-8")
    # WHEN the program is translated
    result = cobolean(source, "-o", taken)
    # THEN the message is one line, and the code is not 1
    assert result.returncode == 2
    assert "Traceback" not in result.stderr
    assert "taken" in result.stderr


@pytest.mark.skipif(not installed("javac"), reason="needs a JDK")
def test_java_program_named_like_a_class_of_the_library(cobolean: Command, source: Path) -> None:
    """TEXTS gave a file Texts.java that held the class TextsProgram, which javac refuses."""
    # GIVEN a program named like a class of the library
    output = source.parent / "out"
    # WHEN it is translated to Java
    result = cobolean(source, "-o", output, "--target", "java")
    # THEN it compiles
    assert result.returncode == 0, result.stderr
    assert (output / "classes" / "TextsProgram.class").exists()


def test_program_that_nothing_calls_is_announced(cobolean: Command, source: Path) -> None:
    """Without a word, the user would believe that the whole file is translated."""
    # GIVEN a file with a second program, which the first one does not call
    source.write_text(f"{PROGRAM}       END PROGRAM TEXTS.\n{PROGRAM.replace('TEXTS', 'OTHER')}       END PROGRAM OTHER.\n", encoding="utf-8")
    # WHEN it is translated
    result = cobolean(source, "-o", source.parent / "out")
    # THEN the first is written, and the message names the second
    assert result.returncode == 0
    assert "Not translated: OTHER" in result.stderr

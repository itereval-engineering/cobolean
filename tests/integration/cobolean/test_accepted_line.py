"""The end of a typed line is not a part of what ACCEPT gives, on each system."""

import os
import shutil
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

import pytest

Command = Callable[..., subprocess.CompletedProcess[str]]

PROGRAM = """\
IDENTIFICATION DIVISION.
PROGRAM-ID. T.
DATA DIVISION.
WORKING-STORAGE SECTION.
01 R PIC X(4).
PROCEDURE DIVISION.
    PERFORM 3 TIMES
        ACCEPT R
        DISPLAY R "|"
    END-PERFORM.
    STOP RUN.
"""


@pytest.mark.parametrize(
    ("target", "command"),
    [
        ("python", [sys.executable, "t.py"]),
        pytest.param("java", ["java", "-cp", "classes", "T"], marks=pytest.mark.skipif(not shutil.which("javac"), reason="needs a JDK")),
        pytest.param("rust", ["target/release/t"], marks=pytest.mark.skipif(not shutil.which("cargo"), reason="needs Rust")),
    ],
)
def test_accept_does_not_keep_the_end_of_the_line(cobolean: Command, tmp_path: Path, target: str, command: list[str]) -> None:
    """Windows ends a line with two characters: the first one would stay in the field, and nobody would see it."""
    # GIVEN a program that reads three lines
    source, output = tmp_path / "T.cbl", tmp_path / "out"
    source.write_text(PROGRAM, encoding="utf-8")
    translation = cobolean(source, "--free", "-o", output, "--target", target)
    assert translation.returncode == 0, translation.stdout + translation.stderr
    # WHEN they are typed with the end of line of the system: a short one, an empty one, a full one
    typed = os.linesep.join(["ab", "", "abcd", ""]).encode()
    result = subprocess.run([shutil.which(output / command[0]) or command[0], *command[1:]], cwd=output, input=typed, capture_output=True, check=False)
    # THEN each field holds the characters and spaces
    assert result.stdout.decode().splitlines() == ["ab  |", "    |", "abcd|"], result.stderr

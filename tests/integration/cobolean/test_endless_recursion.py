"""A paragraph that performs itself without end: GnuCOBOL crashes, and the translations stop with a message."""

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
01 N PIC 9(5) VALUE 1.
PROCEDURE DIVISION.
MAIN-P.
    DISPLAY "START".
    PERFORM AGAIN.
    STOP RUN.
AGAIN.
    IF N > 0 PERFORM AGAIN END-IF.
    DISPLAY "NEVER".
"""


@pytest.mark.parametrize(
    ("target", "command"),
    [
        ("python", [sys.executable, "t.py"]),
        pytest.param("java", ["java", "-cp", "classes", "T"], marks=pytest.mark.skipif(not shutil.which("javac"), reason="needs a JDK")),
        pytest.param("rust", ["target/release/t"], marks=pytest.mark.skipif(not shutil.which("cargo"), reason="needs Rust")),
    ],
)
def test_an_endless_recursion_stops_with_a_message(cobolean: Command, tmp_path: Path, target: str, command: list[str]) -> None:
    """A stack that overflows would end the Rust program at once, and lose what it had shown."""
    # GIVEN a program that performs a paragraph inside itself without end
    source, output = tmp_path / "T.cbl", tmp_path / "out"
    source.write_text(PROGRAM, encoding="utf-8")
    translation = cobolean(source, "--free", "-o", output, "--target", target)
    assert translation.returncode == 0, translation.stdout + translation.stderr
    # WHEN it runs
    result = subprocess.run([shutil.which(output / command[0]) or command[0], *command[1:]], cwd=output, capture_output=True, text=True, check=False)
    # THEN it stops as outside the model, and what it had shown is there
    assert result.returncode == 77, result.stderr[-500:]
    assert "OUT OF MODEL" in result.stderr
    assert result.stdout == "START\n"

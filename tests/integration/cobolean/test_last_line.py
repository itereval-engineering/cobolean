"""The end of a LINE SEQUENTIAL file, compared with what GnuCOBOL 3.1.2 reads."""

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
ENVIRONMENT DIVISION.
INPUT-OUTPUT SECTION.
FILE-CONTROL.
    SELECT F ASSIGN TO {file}
        ORGANIZATION LINE SEQUENTIAL FILE STATUS S.
DATA DIVISION.
FILE SECTION.
FD F.
01 R PIC X(3).
WORKING-STORAGE SECTION.
01 S PIC XX.
PROCEDURE DIVISION.
    OPEN INPUT F.
    PERFORM UNTIL S = "10"
        READ F AT END DISPLAY "END" NOT AT END DISPLAY R "|" END-READ
    END-PERFORM.
    CLOSE F.
    STOP RUN.
"""


ENDINGS = [
    (b"abc\n\r", ["abc|"]),
    (b"abc\n\r\r", ["abc|"]),
    (b"\r", []),
    (b"", []),
    (b"abc\n\r\n", ["abc|", "   |"]),
    (b"abc\n \r", ["abc|", "   |"]),
    (b"abc\nab\r", ["abc|", "ab |"]),
]


@pytest.mark.parametrize(("content", "lines"), ENDINGS)
def test_carriage_returns_alone_at_the_end_are_no_line(cobolean: Command, run_python: Command, tmp_path: Path, content: bytes, lines: list[str]) -> None:
    """GnuCOBOL skips the carriage returns before it looks for the end of the file."""
    # GIVEN a file whose last line may hold carriage returns only
    source = tmp_path / "T.cbl"
    source.write_text(PROGRAM.format(file=f'"{tmp_path / "F1"}"'), encoding="utf-8")
    (tmp_path / "F1").write_bytes(content)
    # WHEN the translated program reads it
    translation = cobolean(source, "--free", "-o", tmp_path / "out")
    assert translation.returncode == 0, translation.stdout + translation.stderr
    result = run_python(tmp_path / "out" / "t.py")
    # THEN these returns are not a line
    assert result.stdout.splitlines() == [*lines, "END"]


@pytest.mark.parametrize(
    ("target", "command"),
    [
        ("python", [sys.executable, "t.py"]),
        pytest.param("java", ["java", "-cp", "classes", "T"], marks=pytest.mark.skipif(not shutil.which("javac"), reason="needs a JDK")),
        pytest.param("rust", ["target/release/t"], marks=pytest.mark.skipif(not shutil.which("cargo"), reason="needs Rust")),
    ],
)
def test_the_keyboard_as_a_file_ends_in_the_same_way(cobolean: Command, tmp_path: Path, target: str, command: list[str]) -> None:
    """Java and Rust read the standard input by another way than the files on disk."""
    # GIVEN a program that reads the standard input as a file
    source, output = tmp_path / "T.cbl", tmp_path / "out"
    source.write_text(PROGRAM.format(file="KEYBOARD"), encoding="utf-8")
    translation = cobolean(source, "--free", "-o", output, "--target", target)
    assert translation.returncode == 0, translation.stdout + translation.stderr
    for content, lines in ENDINGS:
        # WHEN it reads each ending
        result = subprocess.run([shutil.which(output / command[0]) or command[0], *command[1:]], cwd=output, input=content, capture_output=True, check=False)
        # THEN carriage returns alone are not a line
        assert result.stdout.decode().splitlines() == [*lines, "END"], content

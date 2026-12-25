"""The Rust folder is what the user keeps: it must not depend on where Cobolean is installed."""

import shutil
import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest

Command = Callable[..., subprocess.CompletedProcess[str]]

ACCENTED = """\
       IDENTIFICATION DIVISION.
       PROGRAM-ID. ACCENT.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT F ASSIGN TO "été.dat" ORGANIZATION LINE SEQUENTIAL.
       DATA DIVISION.
       FILE SECTION.
       FD F.
       01 R PIC X(3).
       PROCEDURE DIVISION.
       MAIN-PARA.
           OPEN OUTPUT F.
           MOVE "ABC" TO R.
           WRITE R.
           CLOSE F.
           STOP RUN.
"""


@pytest.mark.skipif(shutil.which("cargo") is None, reason="cargo is not installed")
def test_rust_project_still_compiles_after_a_move(root: Path, cobolean: Command, tmp_path: Path) -> None:
    """An absolute path to our library would break it on another machine."""
    # GIVEN a translated program, moved without its compiled files
    written = cobolean(root / "docs" / "examples" / "PAYROLL.cbl", "-o", tmp_path / "first", "--target", "rust")
    assert written.returncode == 0, written.stderr
    moved = shutil.move(tmp_path / "first", tmp_path / "second")
    shutil.rmtree(moved / "target")  # ty: ignore[unsupported-operator]
    # WHEN it is compiled and run there
    result = subprocess.run(["cargo", "run", "--release", "--quiet"], cwd=moved, input="40\n", capture_output=True, text=True, encoding="utf-8", check=False)
    # THEN it prints what the COBOL program prints, and no file names our folders
    assert result.returncode == 0, result.stderr
    assert result.stdout.rstrip("\n") == "PAY   514.39"
    assert str(root) not in (moved / "Cargo.toml").read_text(encoding="utf-8")  # ty: ignore[unsupported-operator]


def test_rust_does_not_overwrite_the_files_of_the_user(root: Path, cobolean: Command, tmp_path: Path) -> None:
    """The library goes to `cobol/`, a name that a COBOL project may already use."""
    # GIVEN a folder `cobol` with a Cargo project of the user
    mine = tmp_path / "cobol" / "Cargo.toml"
    mine.parent.mkdir()
    mine.write_text('[package]\nname = "mine"\n', encoding="utf-8")
    # WHEN a program is translated beside it
    result = cobolean(root / "docs" / "examples" / "PAYROLL.cbl", "-o", tmp_path, "--target", "rust")
    # THEN nothing is written
    assert result.returncode == 2
    assert mine.read_text(encoding="utf-8") == '[package]\nname = "mine"\n'
    assert not (tmp_path / "src").exists()


@pytest.mark.skipif(shutil.which("cargo") is None, reason="cargo is not installed")
def test_rust_accepts_an_accented_file_name(cobolean: Command, tmp_path: Path) -> None:
    """rustc once refused such a program, because `\\x` in a text stops at 7F."""
    # GIVEN a program with a file whose name has a Latin-1 letter
    source = tmp_path / "accent.cbl"
    source.write_bytes(ACCENTED.encode("latin-1"))
    # WHEN it is translated and compiled
    written = cobolean(source, "-o", tmp_path / "out", "--target", "rust")
    # THEN rustc accepts it, and the program stops when it opens the file, as in Python
    assert written.returncode == 0, written.stderr
    result = subprocess.run([tmp_path / "out" / "target" / "release" / "accent"], cwd=tmp_path, capture_output=True, text=True, encoding="utf-8", check=False)
    assert result.returncode == 77
    assert "file name with a character outside printable ASCII" in result.stderr

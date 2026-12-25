"""Data and files whose state GnuCOBOL 3.1.2 leaves in a way that the model does not describe."""

import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest

Command = Callable[..., subprocess.CompletedProcess[str]]

LOCAL = """\
IDENTIFICATION DIVISION.
PROGRAM-ID. T.
DATA DIVISION.
LOCAL-STORAGE SECTION.
01 E PIC $ZZ9.
PROCEDURE DIVISION.
    DISPLAY E.
    STOP RUN.
"""

OVERTAKEN = """\
IDENTIFICATION DIVISION.
PROGRAM-ID. T.
ENVIRONMENT DIVISION.
INPUT-OUTPUT SECTION.
FILE-CONTROL.
    SELECT F ASSIGN TO "F" ORGANIZATION INDEXED ACCESS MODE DYNAMIC
        RECORD KEY K ALTERNATE RECORD KEY A WITH DUPLICATES.
DATA DIVISION.
FILE SECTION.
FD F.
01 R. 05 K PIC X. 05 A PIC X.
PROCEDURE DIVISION.
    OPEN OUTPUT F. MOVE "cy" TO R WRITE R. MOVE "dx" TO R WRITE R. CLOSE F.
    OPEN I-O F. MOVE "x" TO A READ F KEY IS A END-READ. DELETE F.
    MOVE "a{key}" TO R WRITE R.
    READ F NEXT END-READ. DISPLAY R.
    CLOSE F.
    STOP RUN.
"""


def test_currency_sign_in_local_storage_is_refused(cobolean: Command, tmp_path: Path) -> None:
    """GnuCOBOL fills such a field with a character that depends on the memory."""
    # GIVEN a field with a currency sign, without VALUE
    source = tmp_path / "T.cbl"
    source.write_text(LOCAL, encoding="utf-8")
    # WHEN it is translated
    result = cobolean(source, "--free", "-o", tmp_path / "out")
    # THEN nothing is written
    assert result.returncode == 2


@pytest.mark.parametrize(("key", "status"), [("x", 77), ("z", 0)])
def test_next_record_after_a_new_one_took_the_key(
    cobolean: Command, run_python: Command, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, key: str, status: int
) -> None:
    """GnuCOBOL reads on from another place than the standard says: the translation stops."""
    # GIVEN a record read by its alternate key then deleted, and a new record
    source = tmp_path / "T.cbl"
    source.write_text(OVERTAKEN.format(key=key), encoding="utf-8")
    translation = cobolean(source, "--free", "-o", tmp_path / "out")
    assert translation.returncode == 0, translation.stdout + translation.stderr
    monkeypatch.chdir(tmp_path)
    # WHEN the next record is read
    result = run_python(tmp_path / "out" / "t.py")
    # THEN it is out of the model only if the new record has the key of the deleted one
    assert result.returncode == status, result.stdout + result.stderr

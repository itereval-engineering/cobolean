"""ACCEPT FROM DATE into an edited field, compared with what GnuCOBOL 3.1.2 prints."""

import re
import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest

Command = Callable[..., subprocess.CompletedProcess[str]]

PROGRAM = """\
IDENTIFICATION DIVISION.
PROGRAM-ID. T.
DATA DIVISION.
WORKING-STORAGE SECTION.
01 A PIC {picture}.
PROCEDURE DIVISION.
    ACCEPT A FROM {moment}.
    DISPLAY A.
    STOP RUN.
"""


@pytest.mark.parametrize(
    ("picture", "moment", "expected"),
    [
        ("XX/XX/XX", "DATE", r"\d\d/\d\d/\d\d"),
        ("X(4)BXXBXX", "DATE YYYYMMDD", r"20\d\d \d\d \d\d"),
        ("99/99/99", "DATE", r"\d\d/\d\d/\d\d"),
        ("X(6)", "DATE", r"\d{6}"),
    ],
)
def test_date_into_an_edited_field(cobolean: Command, run_python: Command, tmp_path: Path, picture: str, moment: str, expected: str) -> None:
    """The date is moved like any other text."""
    # GIVEN a program that reads the date
    source = tmp_path / "T.cbl"
    source.write_text(PROGRAM.format(picture=picture, moment=moment), encoding="utf-8")
    translation = cobolean(source, "--free", "-o", tmp_path / "out")
    assert translation.returncode == 0, translation.stdout + translation.stderr
    # WHEN it runs
    result = run_python(tmp_path / "out" / "t.py")
    # THEN the field is edited
    assert re.fullmatch(expected + r"\n", result.stdout), result.stdout

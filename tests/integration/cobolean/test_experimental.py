"""Whoever translates a program must learn which parts of the result were never compared with the real thing."""

import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest

Command = Callable[..., subprocess.CompletedProcess[str]]


@pytest.mark.parametrize(
    ("program", "expected"),
    [
        ("examples/branch/LISTING.cbl", ["EXEC SQL is experimental"]),
        ("examples/branch/BRANCH01.cbl", ["EXEC SQL is experimental", "EXEC CICS is experimental"]),
        ("docs/examples/PAYROLL.cbl", []),
    ],
)
def test_translation_says_what_is_experimental(root: Path, cobolean: Command, tmp_path: Path, program: str, expected: list[str]) -> None:
    """The proof cannot see a wrong answer of Db2 or CICS, so silence would mislead."""
    # GIVEN a program with or without commands to Db2 and CICS
    source = root / program
    # WHEN it is translated
    result = cobolean(source, "--ibm", "COMPAT", "-o", tmp_path)
    # THEN the message names what is experimental, and nothing else
    assert result.returncode == 0, result.stderr
    assert result.stderr.count("experimental") == len(expected)
    assert all(text in result.stderr for text in expected)

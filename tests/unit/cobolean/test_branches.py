"""Marking the branches of a translation, and comparing indexed files: parts of the differential tests that need no other compiler."""

import importlib
import os
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path
from types import ModuleType

import pytest

Command = Callable[..., subprocess.CompletedProcess[str]]


@pytest.fixture
def check(root: Path, monkeypatch: pytest.MonkeyPatch) -> Callable[[str], ModuleType]:
    """Import a script of checks/, whose folder is not a package."""
    monkeypatch.syspath_prepend(str(root / "checks"))
    return importlib.import_module


def test_each_way_out_is_recorded(check: Callable[[str], ModuleType], cobolean: Command, root: Path, tmp_path: Path) -> None:
    """PAYROLL has an IF and a size error."""
    # GIVEN the translation of PAYROLL, with its branches marked
    branches = check("branches")
    assert cobolean(root / "docs" / "examples" / "PAYROLL.cbl", "-o", tmp_path).returncode == 0
    marked, total = branches.instrument((tmp_path / "payroll.py").read_text(encoding="utf-8"))
    (tmp_path / "marked.py").write_text(marked, encoding="utf-8")
    log = branches.empty_log(tmp_path)
    # WHEN it runs with less, then more, than 35 hours
    taken = []
    for hours in ("10\n", "40\n"):
        log.write_bytes(b"")
        run = subprocess.run(
            [sys.executable, str(tmp_path / "marked.py")], input=hours, env={**os.environ, branches.LOG: str(log)}, capture_output=True, text=True
        )
        assert run.returncode == 0, run.stderr
        taken.append(branches.taken(log))
    # THEN the two runs differ by the IF, and both have a calculation that fits
    assert total == 4
    assert len(taken[0] ^ taken[1]) == 2
    assert len(taken[0] & taken[1]) == 1


def test_equal_alternate_keys_keep_their_order(check: Callable[[str], ModuleType]) -> None:
    """The order of arrival decides what READ NEXT gives."""
    # GIVEN three records, two of which have the alternate key A, as GnuCOBOL lists them
    same_order = check("indexed_files").same_order
    alternate = [(b"A", b"02"), (b"A", b"01"), (b"B", b"03")]
    # WHEN they are compared with the ranks of arrival in our file
    keys = [b"01", b"02", b"03"]
    # THEN only the same order is accepted
    assert same_order(alternate, keys, [2, 1, 3])
    assert not same_order(alternate, keys, [1, 2, 3])


def test_ranks_are_separated_from_the_records(check: Callable[[str], ModuleType]) -> None:
    """Our files keep them after the records."""
    # GIVEN a file of two records of 3 bytes, with one alternate key
    content = b"AAABBB" + b"\0\0\0\2\0\0\0\1" + b"\0\0\0\1COBOLEAN"
    # WHEN it is split
    records, ranks = check("indexed_files").split(content, 2)
    # THEN the records and the ranks come out
    assert (records, ranks) == (b"AAABBB", [(2,), (1,)])

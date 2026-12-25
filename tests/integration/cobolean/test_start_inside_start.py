"""START among the statements of INVALID KEY of another START."""

import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest

Command = Callable[..., subprocess.CompletedProcess[str]]

SOURCE = """identification division.
program-id. t.
environment division.
input-output section.
file-control.
    select k assign to "k.dat" organization indexed access dynamic record key kk.
data division.
file section.
fd k.
01 r.
   05 kk pic x(3).
procedure division.
    open input k.
    start k key = kk invalid key start k key > kk end-start end-start.
    stop run.
"""


@pytest.mark.parametrize(("options", "code"), [((), 2), (("--ibm", "COMPAT"), 0)], ids=["GnuCOBOL", "IBM"])
def test_start_inside_start(cobolean: Command, tmp_path: Path, options: tuple[str, ...], code: int) -> None:
    """GnuCOBOL 3.1.2 compares the key of the outer START with the relation of the inner one."""
    # GIVEN a START that runs when another one fails
    source = tmp_path / "t.cob"
    source.write_text(SOURCE, encoding="utf-8")
    # WHEN it is translated
    translation = cobolean("--free", *options, source, "-o", tmp_path / "out")
    # THEN only the IBM mode accepts it
    assert translation.returncode == code, translation.stdout + translation.stderr
    assert code == 0 or "START inside START" in translation.stdout + translation.stderr

"""Forms that the reader once took for others: the proof held, and the result was wrong."""

import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest

Command = Callable[..., subprocess.CompletedProcess[str]]
HEAD = """identification division.
program-id. a.
{environment}data division.
working-storage section.
{data}
procedure division.
{body}
    stop run.
"""
COMMA = """environment division.
configuration section.
special-names.
    decimal-point
    is comma.
"""

# what GnuCOBOL 3.1.2 displays for each of them
READ_RIGHT = {
    "a product after a sum in a subscript": (
        "",
        "01 t.\n   03 e pic 9(3) occurs 900.\n01 i pic 9(3) value 1.\n01 l pic 9(3) value 2.\n01 n pic 9(3).",
        "    perform varying n from 1 by 1 until n > 900 move n to e (n) end-perform\n    display e (i + l * 100) display e (l * 100 + i)",
        ["201", "201"],
    ),
    "a USAGE after INDEXED BY": (
        "",
        "01 t.\n   03 x pic s9(4) occurs 4 indexed by ix comp-5.\n01 n pic 9(3).",
        "    move length of t to n display n",
        ["008"],
    ),
    "DECIMAL-POINT IS COMMA on two lines": (COMMA, "01 a pic 9v99 value 1,25.\n01 b pic 9,99.", "    move a to b display b", ["1,25"]),
    "REPLACE of a part of a name": (
        "",
        "01 ws pic 99 value 50.\n01 b pic 99 value 8.\n01 ws-b pic 99 value 77.\n01 n pic s999.",
        "    display 1.\n    replace ==:P:== by ==ws==.\n    compute n = :P:-b display n.\n    replace off.",
        ["1", "+077"],
    ),
    "a sign at the end of a number": ("", "01 a pic s9(4)v9 value 100.\n01 b pic -(4)9.9.", "    compute a = a * 1.8- 32 move a to b display b", ["  148.0"]),
}


@pytest.mark.parametrize("name", READ_RIGHT)
def test_what_was_read_wrong_is_read_right(cobolean: Command, run_python: Command, tmp_path: Path, name: str) -> None:
    """Lean proved three of these translations: it compares with what was read."""
    # GIVEN a form that the first reading once took for another
    environment, data, body, expected = READ_RIGHT[name]
    source = tmp_path / "a.cob"
    source.write_text(HEAD.format(environment=environment, data=data, body=body))
    # WHEN it is translated and run
    translation = cobolean("--free", source, "-o", tmp_path)
    assert translation.returncode == 0, translation.stderr
    result = run_python(tmp_path / "a.py")
    # THEN the result is that of GnuCOBOL
    assert result.stdout.splitlines() == expected, result.stderr

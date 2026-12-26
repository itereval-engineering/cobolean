"""The proof of the Python library is about its own text: both must change together."""

import subprocess
import sys
from pathlib import Path

import pytest


@pytest.fixture
def reader(root: Path, monkeypatch: pytest.MonkeyPatch):
    """The program that writes the library in Lean."""
    monkeypatch.syspath_prepend(str(root / "checks"))
    import python_library

    return python_library


def test_the_lean_text_is_that_of_the_library(root: Path) -> None:
    """A function changed without its Lean text would keep a proof about the old one."""
    # GIVEN the library and its Lean text, as they are in the repository
    # WHEN the text is written again
    result = subprocess.run([sys.executable, root / "checks" / "python_library.py", "--check"], capture_output=True, text=True)
    # THEN it is the same
    assert result.returncode == 0, result.stdout + result.stderr


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("    q = abs(a) // abs(b)\n", "    q = int(abs(a) / abs(b))\n"),
        ("    n, s = _num(a)\n    return n // 10**s\n", "    n, s = _num(a)\n    return n >> s\n"),
        ("_CUT = decimal.Context(prec=200", "_CUT = decimal.Context(prec=20"),
        ("a.adjusted() < 60", "a.adjusted() < 600"),
        ('    if not b.isdigit():\n        raise CobolError("invalid digits")\n', '    if not b.isascii():\n        raise CobolError("invalid digits")\n'),
        ("            b[i] -= 0x40\n", '            b[i:] = b"0"\n'),
        ("            slow(None, v, off)\n\n", "            slow(None, v, home)\n            mem[off] = 0\n\n"),
        ("            n = v.quantize(unit, rounding)\n", "            n = round(v, scale)\n"),
        ("            last[1] = v\n", "            last[2] = v\n"),
        ('_MINUS = b"{ABCDEFGHI", b"}JKLMNOPQR"', '_MINUS = b"{ABCDEFGHI", b"}JKLMNOPQS"'),
        ("_put_num(k, _kept(k, n, s, mode))", "_put_num(k, _kept(k, n, s, 'value'))"),
        ("MAX_EXPONENT = 9999\n", "MAX_EXPONENT = 9999\n_tdiv = divmod\n"),
    ],
)
def test_what_the_reader_does_not_know_stops_it(reader, old: str, new: str) -> None:
    """Guessing the meaning of an unknown form would prove another function than the one that runs."""
    # GIVEN the library with a form that the reader has no rule for
    source = reader.SOURCE.read_text(encoding="utf-8")
    assert source.count(old) == 1
    # WHEN it is read
    # THEN nothing is written
    with pytest.raises(reader.Unknown):
        reader.written(source.replace(old, new))

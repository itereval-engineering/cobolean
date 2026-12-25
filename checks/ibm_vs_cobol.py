"""IBM mode against GnuCOBOL set as close to IBM as it can be: binaries of 2, 4 or 8 bytes, EBCDIC signs, fields without VALUE at zero.

    CORPUS=FOLDER python3 checks/ibm_vs_cobol.py [ID...]     # writes FOLDER/diff_ibm.json when no id is given

GnuCOBOL cannot imitate everything. What only the documentation of IBM describes is therefore neutralized on both sides:
decimals of intermediate results, EBCDIC order, check of each file of an OPEN, signs shown by DISPLAY, conversion by ACCEPT. The
rest of the IBM mode is compared: sizes, zones, truncations, initial values, files.
Run scan.py with IBM=COMPAT first. scan.py describes the corpus."""

import subprocess
import sys
import traceback
from pathlib import Path

import difftest
import scan
from difftest import FAILURES, Verdict
from scan import Row

from cobolean.dialect import Ibm
from cobolean.parser import Item, parse
from cobolean.paths import PYTHON_RUNTIME
from cobolean.source import Unsupported

S = scan.WORK / "ibm_as_gnucobol"
FLAGS = ["-fbinary-size=2-4-8", "-fsign=EBCDIC", "-fdefaultbyte=0"]
#: added to cobolrt.py: the functions of the IBM mode that GnuCOBOL cannot imitate become the ordinary ones
NEUTRAL_RUNTIME = """
_TO_EBCDIC = _OF_EBCDIC = bytes(range(256))
EBCDIC_HIGH_VALUES = HIGH_VALUES
accept_raw = accept
_edit_ibm = _edit


def _header(f):
    return 0


_strict = text_to_num


def text_to_num(s, int_digits, scale):
    object.__setattr__(W.ws, "_ibm", False)
    try:
        return _strict(s or " ", int_digits, scale)
    finally:
        object.__setattr__(W.ws, "_ibm", True)


def _zoned(k, v, b):
    if k.usage == "zcomp5":
        k = Num(k.digits, k.scale, k.signed, "comp5" if k.size > 1 else "comp")
        k.size = {2: 2, 4: 4}.get(len(b), 8)
    s = _show(k, v)
    return _swap(s) if W.ws._comma else s
"""


class Neutral(Ibm):
    """The IBM dialect with the arithmetic and the characters of GnuCOBOL."""

    def arithmetic(self, e: tuple, scales: list[int], items: dict[str, Item], line: int) -> tuple:
        """Keep every decimal, but refuse what the real mode refuses."""
        super().arithmetic(e, scales, items, line)
        return e

    @staticmethod
    def hexadecimal(text: str) -> str:
        """Read X"..." as ASCII."""
        return text


#: GnuCOBOL checks only the last file of an OPEN, and lets a program run past its end
DIALECT = Neutral("COMPAT", "\xff", checks_each_file=False, past_end=False)


def _compile(row: Row, executable: Path) -> subprocess.CompletedProcess[bytes] | None:
    return None if executable.exists() else difftest.compile_cobol(row, executable, "-x")


def one(row: Row) -> tuple[str, list[Verdict] | None]:
    """Translate, compile and test a program; None when it is refused."""
    try:
        used: dict[str, Row] = {}
        program = parse(scan.load(row, None), scan.finder(row, used, None), DIALECT)
        if program.issues or not program.paras:
            return row["id"], None
        compilation = _compile(row, S / "bin" / row["id"])
        if compilation and compilation.returncode:
            return row["id"], [("does not compile", compilation.stderr[-200:].decode("latin-1"))]
        difftest.write_python(row, program, S / "py")
        return row["id"], difftest.test(row, program, used, 2)
    except Unsupported:
        return row["id"], None
    except Exception:
        return row["id"], [("tool error", traceback.format_exc()[-300:])]


def total(verdicts: list[Verdict]) -> str:
    """Sum up a program: one difference condemns it."""
    seen = {status for status, _ in verdicts}
    return "difference" if seen & set(FAILURES) else "ok" if "ok" in seen else verdicts[0][0]


def main() -> None:
    """Test the selection and keep the verdicts of a full run."""
    scan.IBM = None  # the input files are those of GnuCOBOL
    rows = scan.selection(sys.argv[1:], suffix="_ibm")
    difftest.S, difftest.FLAGS = S, FLAGS
    difftest.prepare_work()
    (S / "py" / "cobolrt.py").write_text((PYTHON_RUNTIME / "cobolrt.py").read_text() + NEUTRAL_RUNTIME)
    with scan.pool(5) as workers:
        results = {i: verdicts for i, verdicts in workers.imap_unordered(one, rows, chunksize=2) if verdicts}
    if len(sys.argv) == 1:
        scan.save("diff_ibm.json", results)
    difftest.report(results, total)


if __name__ == "__main__":
    main()

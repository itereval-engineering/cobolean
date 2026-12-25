"""EBCDIC order: `compare_ebcdic`, used by the comparisons of the IBM mode, against GnuCOBOL with an EBCDIC collating sequence.

    python3 checks/ibm_ebcdic.py

Every pair of printable ASCII characters is compared. GnuCOBOL uses another EBCDIC code page for `^` and `|`: these two differ."""

import itertools
import subprocess
import sys
import tempfile
from pathlib import Path

from cobolean.paths import PYTHON_RUNTIME

sys.path.insert(0, str(PYTHON_RUNTIME))
from cobolrt import compare_ebcdic

CHARACTERS = [chr(c) for c in range(32, 127)]
SIGNS = {-1: "<", 0: "=", 1: ">"}
SOURCE = """\
IDENTIFICATION DIVISION.
PROGRAM-ID. T.
ENVIRONMENT DIVISION.
CONFIGURATION SECTION.
OBJECT-COMPUTER. X PROGRAM COLLATING SEQUENCE IS E.
SPECIAL-NAMES. ALPHABET E IS EBCDIC.
DATA DIVISION.
WORKING-STORAGE SECTION.
01 A PIC X.
01 B PIC X.
PROCEDURE DIVISION.
PERFORM {pairs} TIMES
ACCEPT A
ACCEPT B
IF A < B DISPLAY '<' ELSE IF A > B DISPLAY '>' ELSE DISPLAY '=' END-IF END-IF
END-PERFORM.
"""


def cobol_order(pairs: list[tuple[str, str]]) -> list[str]:
    """Ask GnuCOBOL for the order of each pair."""
    with tempfile.TemporaryDirectory() as folder:
        (Path(folder) / "t.cob").write_text(SOURCE.format(pairs=len(pairs)))
        subprocess.run(["cobc", "-x", "-w", "-free", "t.cob"], cwd=folder, check=True, capture_output=True)
        typed = "".join(f"{a}\n{b}\n" for a, b in pairs)
        return subprocess.run([Path(folder) / "t"], input=typed, capture_output=True, text=True).stdout.splitlines()


def main() -> None:
    """Count the differences and name the characters that cause them."""
    pairs = list(itertools.product(CHARACTERS, CHARACTERS))
    order = cobol_order(pairs)
    if len(order) != len(pairs):
        sys.exit(f"GnuCOBOL gave {len(order)} answers for {len(pairs)} comparisons")
    different = [pair for pair, sign in zip(pairs, order, strict=True) if SIGNS[compare_ebcdic(*pair)] != sign]
    suspects = sorted(c for c in {c for pair in different for c in pair} if sum(c in pair for pair in different) > 8)
    explained = all(set(suspects) & set(pair) for pair in different)
    print(f"{len(pairs)} comparisons, {len(different)} differences, all on {suspects}: {explained} (another EBCDIC code page for these characters)")


if __name__ == "__main__":
    main()

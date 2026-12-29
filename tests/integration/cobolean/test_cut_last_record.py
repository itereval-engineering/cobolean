"""A sequential file whose last record is cut. The expected lines are those of GnuCOBOL 3.1.2."""

import subprocess
from collections.abc import Callable
from pathlib import Path

Command = Callable[..., subprocess.CompletedProcess[str]]
PROGRAM = """\
IDENTIFICATION DIVISION.
PROGRAM-ID. T.
ENVIRONMENT DIVISION.
INPUT-OUTPUT SECTION.
FILE-CONTROL.
    SELECT F ASSIGN TO "f.dat" ORGANIZATION SEQUENTIAL FILE STATUS FS.
DATA DIVISION.
FILE SECTION.
FD F.
01 R PIC X(6).
WORKING-STORAGE SECTION.
01 FS PIC XX.
01 W PIC X(8).
PROCEDURE DIVISION.
    OPEN INPUT F.
    PERFORM 3 TIMES
        READ F INTO W AT END DISPLAY "END" NOT AT END DISPLAY "READ" END-READ
        DISPLAY FS "[" R "][" W "]"
    END-PERFORM
    CLOSE F.
    OPEN I-O F. READ F. READ F. DISPLAY FS.
    REWRITE R FROM "new". DISPLAY FS.
    CLOSE F.
    STOP RUN.
"""


def test_the_end_of_the_area_keeps_the_record_before(run_translated: Command, tmp_path: Path) -> None:
    """Files that were cut or edited by hand end this way: the record is read, with the status 04."""
    # GIVEN a file of one record and a half
    (tmp_path / "out").mkdir()
    (tmp_path / "out" / "f.dat").write_bytes(b"abcdefghi")
    # WHEN the translated program reads it
    result = run_translated(PROGRAM)
    # THEN it shows what GnuCOBOL shows, and does not write over the cut record
    assert result.stdout.splitlines() == ["READ", "00[abcdef][abcdef  ]", "READ", "04[ghidef][ghidef  ]", "END", "10[ghidef][ghidef  ]", "04", "43"], (
        result.stderr
    )
    assert (tmp_path / "out" / "f.dat").read_bytes() == b"abcdefghi"

"""INDEXED files with records of several sizes, compared with what GnuCOBOL 3.1.2 prints."""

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
    SELECT F ASSIGN TO "f.idx" ORGANIZATION INDEXED ACCESS DYNAMIC RECORD KEY K.
DATA DIVISION.
FILE SECTION.
FD F.
01 WHOLE.
   05 K PIC X(3).
   05 DATA-PART PIC X(6).
01 SHORT.
   05 FILLER PIC X(3).
   05 START-PART PIC X(2).
WORKING-STORAGE SECTION.
01 COPIED PIC X(9).
PROCEDURE DIVISION.
    OPEN OUTPUT F.
    MOVE "001abcdef" TO WHOLE. WRITE WHOLE.
    MOVE "002ghijkl" TO {written}. WRITE {written}.
    CLOSE F.
    OPEN I-O F.
    READ F NEXT RECORD. MOVE "zz" TO START-PART. REWRITE WHOLE.
    MOVE "001" TO K. READ F INTO COPIED. DISPLAY WHOLE "|" SHORT "|" COPIED.
    READ F NEXT RECORD. DISPLAY WHOLE "|" SHORT.
    CLOSE F.
    STOP RUN.
"""


def test_the_shorter_record_shares_the_area_of_the_whole_one(cobolean: Command, run_python: Command, tmp_path: Path, monkeypatch) -> None:
    """When every WRITE names the largest record, all the records of the file have its size."""
    # GIVEN a file whose shorter record is never written
    source = tmp_path / "t.cob"
    source.write_text(PROGRAM.format(written="WHOLE"))
    # WHEN the program is translated and run
    result = cobolean("--free", source, "-o", tmp_path)
    assert result.returncode == 0, result.stderr
    monkeypatch.chdir(tmp_path)
    # THEN it shows what GnuCOBOL shows
    assert run_python(tmp_path / "t.py").stdout == "001zzcdef|001zz|001zzcdef\n002ghijkl|002gh\n"


def test_a_short_record_that_is_written_is_refused(cobolean: Command, tmp_path: Path) -> None:
    """After it is read, the end of the area keeps what it held: this is not modelled."""
    # GIVEN a program that writes the shorter record
    source = tmp_path / "t.cob"
    source.write_text(PROGRAM.format(written="SHORT"))
    # WHEN it is translated, THEN it is refused
    result = cobolean("--free", source, "-o", tmp_path / "out")
    assert result.returncode == 2
    assert "INDEXED with records of several sizes" in result.stderr + result.stdout

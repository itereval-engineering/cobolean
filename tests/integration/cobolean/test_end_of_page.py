"""LINAGE and AT END-OF-PAGE, compared with the files that GnuCOBOL 3.1.2 writes."""

import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest

Command = Callable[..., subprocess.CompletedProcess[str]]
PROGRAM = """\
IDENTIFICATION DIVISION.
PROGRAM-ID. T.
ENVIRONMENT DIVISION.
INPUT-OUTPUT SECTION.
FILE-CONTROL.
    SELECT F ASSIGN TO "f.txt".
DATA DIVISION.
FILE SECTION.
FD F {linage}.
01 R PIC X(4).
WORKING-STORAGE SECTION.
01 N PIC 9 VALUE 2.
01 I PIC 9.
PROCEDURE DIVISION.
    OPEN OUTPUT F.
    PERFORM VARYING I FROM 1 BY 1 UNTIL I > 5
        MOVE I TO R
        WRITE R {advancing} {phrases} END-WRITE
        DISPLAY LINAGE-COUNTER
    END-PERFORM.
    CLOSE F.
    STOP RUN.
"""
BOTH = 'AT END-OF-PAGE DISPLAY "END" NOT AT EOP DISPLAY "GO"'
MARGINS = "LINAGE IS 4 LINES LINES AT TOP 2 LINES AT BOTTOM 1"


@pytest.mark.parametrize(
    ("linage", "advancing", "phrases", "shown", "written"),
    [
        ("LINAGE 4", "", BOTH, "GO 2 GO 3 GO 4 END 1 GO 2", "1\n2\n3\n4\n5\n"),
        (MARGINS, "AFTER 1", BOTH, "GO 2 GO 3 GO 4 END 1 GO 2", "\n\n1\n2\n3\n\n\n\n4\n5\n"),
        (MARGINS, "AFTER N LINES", BOTH, "GO 3 END 1 GO 3 END 1 GO 3", "\n\n\n1\n\n\n\n\n2\n\n3\n\n\n\n\n4\n\n5\n"),
        (MARGINS, "BEFORE 2", "", "3 1 3 1 3", "\n\n1\n\n2\n\n\n\n\n3\n\n4\n\n\n\n\n5\n\n"),
        ("LINAGE 5 WITH FOOTING AT 4", "BEFORE 1", BOTH, "GO 2 GO 3 END 4 END 5 END 1", "1\n2\n3\n4\n5\n"),
        ("LINAGE 2 TOP 1", "AFTER PAGE", BOTH, "GO 1 GO 1 GO 1 GO 1 GO 1", "\n\n\n1\n\n\n2\n\n\n3\n\n\n4\n\n\n5\n"),
        ("LINAGE 2", "", 'NOT AT EOP DISPLAY "GO"', "GO 2 GO 1 GO 2 GO 1 GO 2", "1\n2\n3\n4\n5\n"),
    ],
)
def test_the_pages_are_those_of_gnucobol(
    cobolean: Command, run_python: Command, tmp_path: Path, monkeypatch, linage: str, advancing: str, phrases: str, shown: str, written: str
) -> None:
    """The lines are counted, and each page gets its margins."""
    # GIVEN a program that writes a file with LINAGE
    source = tmp_path / "t.cob"
    source.write_text(PROGRAM.format(linage=linage, advancing=advancing, phrases=phrases))
    # WHEN it is translated and run
    result = cobolean("--free", source, "-o", tmp_path)
    assert result.returncode == 0, result.stderr
    monkeypatch.chdir(tmp_path)
    output = run_python(tmp_path / "t.py").stdout.split()
    # THEN the counter, the phrases and the file are those of GnuCOBOL
    assert [x.lstrip("0") for x in output] == shown.split()
    assert (tmp_path / "f.txt").read_text() == written


@pytest.mark.parametrize("advancing", ["AFTER 9", ""])
def test_a_file_without_linage_never_ends_a_page(cobolean: Command, run_python: Command, tmp_path: Path, monkeypatch, advancing: str) -> None:
    # GIVEN a WRITE with both phrases in a file without LINAGE
    source = tmp_path / "t.cob"
    source.write_text(PROGRAM.format(linage="", advancing=advancing, phrases=BOTH).replace("DISPLAY LINAGE-COUNTER", ""))
    # WHEN it is translated and run
    result = cobolean("--free", source, "-o", tmp_path)
    assert result.returncode == 0, result.stderr
    monkeypatch.chdir(tmp_path)
    # THEN only NOT AT END-OF-PAGE runs
    assert run_python(tmp_path / "t.py").stdout == "GO\n" * 5


@pytest.mark.parametrize("linage", ["LINAGE N", "LINAGE 0", "LINAGE 5 FOOTING 6"])
def test_other_pages_are_refused(cobolean: Command, tmp_path: Path, linage: str) -> None:
    """GnuCOBOL gives the status 57 to the OPEN, or stops: this is not modelled."""
    # GIVEN a page whose size is given by a field, or is impossible
    source = tmp_path / "t.cob"
    source.write_text(PROGRAM.format(linage=linage, advancing="", phrases=""))
    # WHEN it is translated, THEN it is refused
    assert cobolean("--free", source, "-o", tmp_path / "out").returncode == 2


@pytest.mark.parametrize("change", ["MOVE 0 TO LINAGE-COUNTER", "ADD 1 TO LINAGE-COUNTER", "INITIALIZE LINAGE-COUNTER"])
def test_a_counter_that_the_program_changes_is_refused(cobolean: Command, tmp_path: Path, change: str) -> None:
    """After MOVE 0 TO LINAGE-COUNTER, GnuCOBOL stops at the next WRITE."""
    # GIVEN a program that changes the counter of the lines
    source = tmp_path / "t.cob"
    source.write_text(PROGRAM.format(linage="LINAGE 5", advancing="", phrases="").replace("DISPLAY LINAGE-COUNTER", change))
    # WHEN it is translated, THEN it is refused with the reason
    result = cobolean("--free", source, "-o", tmp_path / "out")
    assert result.returncode == 2
    assert "LINAGE-COUNTER changed by the program" in result.stderr + result.stdout

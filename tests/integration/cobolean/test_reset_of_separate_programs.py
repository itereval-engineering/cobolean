"""Programs of one source that GnuCOBOL 3.1.2 resets, or does not reset, with another one."""

import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest

Command = Callable[..., subprocess.CompletedProcess[str]]

PLAIN = """\
IDENTIFICATION DIVISION.
PROGRAM-ID. S1{options}.
PROCEDURE DIVISION.
    CONTINUE.
END PROGRAM S1.
"""
CONTAINER = """\
IDENTIFICATION DIVISION.
PROGRAM-ID. T1.
PROCEDURE DIVISION.
    CALL "U1".
IDENTIFICATION DIVISION.
PROGRAM-ID. U1.
DATA DIVISION.
WORKING-STORAGE SECTION.
01 N PIC 9 VALUE 0.
PROCEDURE DIVISION.
    ADD 1 TO N.
    DISPLAY N.
END PROGRAM U1.
END PROGRAM T1.
"""
SEPARATE = """\
IDENTIFICATION DIVISION.
PROGRAM-ID. MAIN1.
PROCEDURE DIVISION.
    CALL "S1". CALL "T1". CALL "S1". CALL "T1".
    STOP RUN.
END PROGRAM MAIN1.
"""


@pytest.mark.parametrize("container_first", [True, False])
def test_reset_before_a_separate_container(cobolean: Command, run_python: Command, tmp_path: Path, container_first: bool) -> None:
    """GnuCOBOL also resets the contained programs of the separate programs that come after."""
    # GIVEN an INITIAL program and a separate one that contains another
    plain = PLAIN.format(options=" INITIAL")
    source = tmp_path / "MAIN1.cbl"
    source.write_text(SEPARATE + (CONTAINER + plain if container_first else plain + CONTAINER), encoding="utf-8")
    # WHEN it is translated
    translation = cobolean(source, "--free", "-o", tmp_path / "out")
    # THEN it is refused if the container comes after
    assert translation.returncode == (0 if container_first else 2), translation.stdout + translation.stderr
    if container_first:
        assert run_python(tmp_path / "out" / "main1.py").stdout == "1\n2\n"


@pytest.mark.parametrize(("caller", "called", "code"), [(" RECURSIVE", " IS RECURSIVE", 2), (" RECURSIVE", "", 0), ("", " RECURSIVE", 0)])
def test_cancel_between_recursive_programs(cobolean: Command, tmp_path: Path, caller: str, called: str, code: int) -> None:
    """After some calls, GnuCOBOL does not reset a RECURSIVE program that another one cancels."""
    # GIVEN a program that cancels another one
    main = SEPARATE.replace("MAIN1.\nPROC", f"MAIN1{caller}.\nPROC").replace('CALL "T1"', 'CANCEL "S1"')
    source = tmp_path / "MAIN1.cbl"
    source.write_text(main + PLAIN.format(options=called), encoding="utf-8")
    # WHEN it is translated
    translation = cobolean(source, "--free", "-o", tmp_path / "out")
    # THEN it is refused if both are RECURSIVE
    assert translation.returncode == code, translation.stdout + translation.stderr

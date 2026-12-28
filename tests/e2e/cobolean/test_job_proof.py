"""Lean must accept the script of a job, and refuse one that runs other steps or other files."""

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from cobolean import proving
from cobolean.installed import installed
from cobolean.jcl import lean_writer, reader, script_reader, script_writer

pytestmark = pytest.mark.skipif(shutil.which("lake") is None, reason="Lean is not installed")
JOB = """//T JOB 1,COND=(16,LT)
//A   EXEC PGM=IEFBR14
//D   DD DSN=MY.OLD,DISP=(MOD,DELETE)
//M   DD DSN=MY.LOG,DISP=MOD
//L   DD DSN=MY.LIB,DISP=(,CATLG),DSORG=PO
//B   EXEC PGM=PAYS,PARM='07',COND=(4,LT,A)
//IN  DD DSN=MY.DAILY(0),DISP=SHR
//    DD *
MORE
//OUT DD DSN=&&T,DISP=(,PASS),LRECL=80
// IF B.RC <= 4 AND NOT ABEND THEN
//C   EXEC PGM=SORT
//SORTIN DD DSN=&&T,DISP=(OLD,DELETE)
//SORTOUT DD DSN=MY.NEW,DISP=(,CATLG,DELETE)
//SYSIN DD *
  SORT FIELDS=(1,5,CH,A)
// ELSE
//D   EXEC PGM=REPAIR
// ENDIF
//E   EXEC PGM=REPAIR,COND=((8,EQ),ONLY)
"""


ENDS = """       IDENTIFICATION DIVISION.
       PROGRAM-ID. ENDS.
       DATA DIVISION.
       LINKAGE SECTION.
       01  P.
           05  P-LENGTH PIC S9(4) COMP.
           05  P-CODE   PIC 9(4).
       PROCEDURE DIVISION USING P.
           IF P-CODE = 9999
               CALL 'NOTHERE'
           END-IF.
           MOVE P-CODE TO RETURN-CODE.
           GOBACK.
"""


@pytest.fixture
def jobs_folder(tmp_path: Path) -> Path:
    """A job of two steps, and their program."""
    (tmp_path / "ENDS.cbl").write_text(ENDS, encoding="ascii")
    (tmp_path / "T.jcl").write_text("//T JOB 1\n//A EXEC PGM=ENDS,PARM='3000'\n//B EXEC PGM=ENDS,PARM='9999'\n", encoding="ascii")
    return tmp_path


def python(*args: str | Path) -> subprocess.CompletedProcess[str]:
    """In its own process, the way a user does it."""
    return subprocess.run([sys.executable, *map(str, args)], capture_output=True, text=True, check=False)


def check(tmp_path: Path, old: str, new: str) -> None:
    """Prove the script of the job, with `old` replaced by `new` after it was written."""
    (tmp_path / "T.jcl").write_text(JOB, encoding="ascii")
    job, issues = reader.read(tmp_path / "T.jcl", [], {}, [])
    assert job, issues
    text = script_writer.Writer(job).text("T.jcl", False)
    assert old in text
    file = tmp_path / "job.lean"
    file.write_text(lean_writer.statement(job, script_reader.script(text.replace(old, new, 1), job.name, False)), encoding="utf-8")
    proving.check(file, "JobProof")


def test_the_script_is_proved(tmp_path: Path) -> None:
    """Every kind of condition and of data set."""
    check(tmp_path, "", "")


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ("rc <= 4", "rc < 4"),
        ('rc <= 4 for rc in job.codes("A")', 'rc < 4 for rc in job.codes("A")'),
        ('rc <= 4 for rc in job.codes("A")', "rc <= 4 for rc in job.codes()"),
        ("rc <= 16", "rc <= 15"),
        ("job.abended()", 'job.abended("A")'),
        ('"MY.DAILY(0)"', '"MY.DAILY(-1)"'),
        ('"catalog", "delete"', '"catalog"'),
        ('parm="07"', 'parm="08"'),
        ('"MORE"', '"LESS"'),
        ("lrecl=80", "lrecl=81"),
        ('"CH", "A"', '"CH", "D"'),
        ('cobol("REPAIR")', 'cobol("PAYS")'),
    ],
)
def test_an_altered_script_is_refused(tmp_path: Path, old: str, new: str) -> None:
    """A check that accepts everything would look exactly like a check that works."""
    with pytest.raises(proving.ProofError):
        check(tmp_path, old, new)


@pytest.mark.parametrize(("target", "tool"), [("java", "javac"), ("rust", "cargo")])
def test_other_languages_say_how_they_end(jobs_folder: Path, target: str, tool: str) -> None:
    """A return code over 255, then an abend."""
    if not installed(tool):
        pytest.skip(f"{tool} is not installed")
    out = jobs_folder / "out"
    done = python("-m", "cobolean.jcl.cli", jobs_folder / "T.jcl", "-o", out, "--target", target, "--prove")
    assert done.returncode == 0, done.stderr
    assert done.stdout.count("Proved by Lean") == 3
    run = python(out / "job.py", "--data", out / "data", "--sysout", out / "spool")
    assert run.stdout.splitlines() == ["A                  code 3000", "B                  abend", "T: abend"], run.stderr

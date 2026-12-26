"""Jobs that bring their own source, their own data, or several jobs in one file."""

import pytest

HELLO = """       IDENTIFICATION DIVISION.
       PROGRAM-ID. HELLO.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  T PIC X(6).
       PROCEDURE DIVISION.
           ACCEPT T.
           DISPLAY "HELLO " T.
           MOVE 4 TO RETURN-CODE.
           STOP RUN.
"""


def spool(jobs, name: str) -> str:  # noqa: ANN001
    """A report of the job."""
    return (jobs.folder / "spool" / name).read_text()


@pytest.mark.parametrize(("proc", "step"), [("IGYWCLG", "COBOL"), ("COBUCG", "COB")])
def test_compile_and_go(jobs, proc: str, step: str) -> None:  # noqa: ANN001
    """The source is in the job, and the last step of IBM's procedure runs it."""
    jcl = f"//R EXEC {proc}\n//{step}.SYSIN DD *\n{HELLO}/*\n//GO.SYSIN DD *\nBOB\n/*\n//Z EXEC PGM=IEFBR14,COND=(4,EQ,R.GO)\n"
    lines = jobs.steps(jcl)
    assert lines[-2:] == ["R.GO               code 4", "T: ended, highest code 4"]
    assert spool(jobs, "R.GO.SYSOUT") == "HELLO BOB   \n"


def test_a_program_linked_under_another_name(jobs) -> None:  # noqa: ANN001
    """The compiler, the linkage editor, then the program by the name of its load module."""
    jcl = f"//C EXEC PGM=IGYCRCTL\n//SYSIN DD *\n{HELLO}/*\n//L EXEC PGM=HEWL\n//SYSLMOD DD DSN=MY.LOAD(OTHER),DISP=SHR\n"
    assert jobs.steps(jcl + "//G EXEC PGM=OTHER\n//SYSIN DD *\nX\n")[-2] == "G                  code 4"


def test_data_without_a_dd_statement_is_sysin(jobs) -> None:  # noqa: ANN001
    """z/OS adds //SYSIN DD * itself. The note says it, because it can also be a typing mistake."""
    done = jobs.translate(f"//T JOB 1\n//R EXEC IGYWCLG\n//COBOL.SYSIN DD *\n{HELLO}/*\nANN\n/*\n")
    assert done.returncode == 2, done.stdout  # SYSIN of the first step a second time, and none for GO
    jcl = "//T JOB 1\n//C EXEC PGM=COPIES\n//INFILE DD DUMMY\n//OUTFILE DD DUMMY\nANN\n/*\n"
    done = jobs.translate(jcl)
    assert "the records of line 5 have no DD statement" in done.stderr
    assert jobs.run().returncode == 0
    assert spool(jobs, "C.SYSOUT") == "ANN       000\n"


def test_the_program_sees_the_first_of_two_dd_statements(jobs) -> None:  # noqa: ANN001
    """Both are allocated."""
    jcl = "//C EXEC PGM=COPIES\n//INFILE DD DUMMY\n//OUTFILE DD DUMMY\n//SYSIN DD *\nONE\n//SYSIN DD *\nTWO\n//INFILE DD DSN=NEW,DISP=(,CATLG)\n"
    assert jobs.steps(jcl)[-1] == "T: ended, highest code 0"
    assert spool(jobs, "C.SYSOUT") == "ONE       000\n"
    assert jobs.names() == ["NEW"]


def test_symbols_inside_the_data(jobs) -> None:  # noqa: ANN001
    """The texts that follow stay in their columns while there are blanks."""
    jcl = (
        "// EXPORT SYMLIST=*\n// SET A=X,LONG=ABCDEFGH\n//S EXEC PGM=IEBGENER\n//SYSPRINT DD SYSOUT=*\n//SYSIN DD DUMMY\n//SYSUT2 DD SYSOUT=*\n"
        "//SYSUT1 DD *,SYMBOLS=JCLONLY\n1&A..B     END\n2&LONG     END\n3&LONG END\n/*\n"
    )
    assert jobs.steps(jcl)[-1] == "T: ended, highest code 0"
    assert spool(jobs, "S.SYSUT2").splitlines() == ["1X.B       END", "2ABCDEFGH  END", "3ABCDEFGH END"]


def test_mod_without_a_disposition(jobs) -> None:  # noqa: ANN001
    """The data set that was there stays; the one that the step creates goes."""
    jobs.put("THERE", "X")
    assert jobs.steps("//A EXEC PGM=IEFBR14\n//D DD DSN=THERE,DISP=MOD\n//E DD DSN=MADE,DISP=MOD\n")[-1] == "T: ended, highest code 0"
    assert jobs.names() == ["THERE"]


def test_several_jobs_in_a_file(jobs) -> None:  # noqa: ANN001
    """One folder for each. A refusal in the second one keeps its line."""
    done = jobs.translate("//T JOB 1\n//A EXEC PGM=IEFBR14\n//U JOB 2\n//B EXEC PGM=IEFBR14\n")
    assert done.returncode == 0, done.stderr
    assert {p.name for p in (jobs.folder / "out").iterdir()} == {"T", "U"}
    assert "line 4: program IEBCOMPR" in jobs.translate("//T JOB 1\n//A EXEC PGM=IEFBR14\n//U JOB 2\n//B EXEC PGM=IEBCOMPR\n").stderr


@pytest.mark.parametrize("name", ["OTHER", "S", "MYPROC"])
def test_assume_done(jobs, name: str) -> None:  # noqa: ANN001
    """A program, a step or a procedure that this machine does not have."""
    what = "MYPROC" if name == "MYPROC" else "PGM=OTHER"
    done = jobs.translate(f"//T JOB 1\n//S EXEC {what}\n", "--assume-done", name)
    assert done.returncode == 0, done.stderr
    assert "NOT run" in jobs.run().stderr

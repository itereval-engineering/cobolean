"""A job that is not understood in full is refused with its line, before anything is written."""

import pytest

RUN = "//A EXEC PGM=COPIES\n//INFILE DD DUMMY\n//OUTFILE DD DUMMY\n"


@pytest.mark.parametrize(
    ("jcl", "why"),
    [
        ("//A EXEC PGM=NOWHERE\n", "line 2: program NOWHERE: its source is not found"),
        ("//A EXEC PGM=IEBCOMPR\n", "line 2: program IEBCOMPR"),
        ("//A EXEC PROCX\n", "procedure PROCX: not found"),
        ("//A EXEC PGM=IEFBR14\n//D DD DSN=A.&X..Y,DISP=SHR\n", "line 3: symbol &X without a value"),
        ("//A EXEC PGM=IEFBR14\n//B EXEC PGM=IEFBR14,COND=(0,NE,LATER)\n", "step LATER: no step before has this name"),
        ("//A EXEC PGM=IEFBR14\n// IF RC = 0 THEN\n//B EXEC PGM=IEFBR14\n", "IF without ENDIF"),
        ("//A EXEC PGM=IEFBR14,COND=(0,XX)\n", "COND=(0,XX)"),
        ("//A EXEC PGM=IEFBR14\n//D DD PATH='/tmp/x'\n", "DD parameter PATH"),
        ("//A EXEC PGM=IEFBR14\n//D DD DSN='../../etc/passwd',DISP=(OLD,DELETE)\n", "DSN="),
        ("//A EXEC PGM=IDCAMS\n//SYSPRINT DD SYSOUT=*\n//SYSIN DD *\n  ALTER X ADDVOLUMES(Y)\n", "IDCAMS ALTER"),
        ("//A EXEC PGM=IEFBR14\n//D DD DSN=TRANSACTIONS.X,DISP=SHR\n", "more than 8 characters between two periods, which z/OS refuses too"),
        ("//A EXEC PGM=*.LKED.SYSLMOD\n", "the source of this program is not in the job"),
        ("//A EXEC PGM=IDCAMS\n//SYSPRINT DD SYSOUT=*\n//SYSIN DD *,SYMBOLS=JCLONLY\n  DELETE &X\n", "symbol &X inside the data"),
        ("//A EXEC PGM=ENDS,PARM='TOO LONG FOR IT'\n", "PARM of 15 characters, and program ENDS has room for 4"),
        (RUN, "reads SYSIN with ACCEPT, and there is no DD SYSIN"),
        ("//A EXEC PGM=COPIES\n//SYSIN DD *\nX\n//OUTFILE DD DUMMY\n", "opens a file on DD INFILE, which is not there"),
        (RUN + "//SYSIN DD *\nX\n//SYSOUT DD DSN=X,DISP=(,CATLG)\n", "what DISPLAY writes goes to a data set"),
        ("//A EXEC PGM=COPIES\n//INFILE DD DUMMY\n//OUTFILE DD DSN=X,DISP=(,CATLG),LRECL=133\n//SYSIN DD *\nX\n", "LRECL=133, and records of 80"),
    ],
)
def test_refusal_names_the_cause(jobs, jcl: str, why: str) -> None:  # noqa: ANN001
    """Guessing would run the wrong files."""
    assert why in jobs.refusal(jcl)


def test_an_abend_under_ikjeft01_is_not_guessed(jobs) -> None:  # noqa: ANN001
    """TSO turns the abend into a return code, and the next steps run."""
    jcl = "//A EXEC PGM=IKJEFT01\n//SYSTSPRT DD SYSOUT=*\n//SYSTSIN DD *\n DSN SYSTEM(DB2P)\n RUN PROGRAM(ENDS) PLAN(P) PARM('9999')\n END\n/*\n"
    assert jobs.steps(jcl) == ["T: stopped, outside the model"]


def test_survey_gives_every_reason(jobs) -> None:  # noqa: ANN001
    """The way to know what to convert by hand in a folder of jobs."""
    (jobs.folder / "all").mkdir()
    (jobs.folder / "all" / "GOOD.jcl").write_text("//T JOB 1\n//A EXEC PGM=IEFBR14\n")
    (jobs.folder / "all" / "BAD.jcl").write_text("//T JOB 1\n//A EXEC PGM=IEBCOMPR\n//B EXEC PGM=ICETOOL\n")
    done = jobs.python("-m", "cobolean.jcl.cli", jobs.folder / "all", "--survey", jobs.folder / "s.csv")
    assert done.returncode == 0, done.stderr
    bad, good = (jobs.folder / "s.csv").read_text().splitlines()[1:]
    assert good == "GOOD.jcl,yes,,"
    assert "line 2: program IEBCOMPR | line 3: program ICETOOL" in bad

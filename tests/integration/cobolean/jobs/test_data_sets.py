"""What becomes of the data sets: DISP, temporary data sets, generations, concatenation, procedures."""

import pytest

GENER = "//{0} EXEC PGM=IEBGENER\n//SYSPRINT DD SYSOUT=*\n//SYSIN DD DUMMY\n//SYSUT1 DD {1}\n//SYSUT2 DD {2}\n"


def test_a_program_reads_what_the_step_before_wrote(jobs) -> None:  # noqa: ANN001
    """Control statements, a temporary data set, SYSIN and SYSOUT."""
    jcl = (
        "//MAKE EXEC PGM=IEBGENER\n//SYSPRINT DD SYSOUT=*\n//SYSIN DD DUMMY\n//SYSUT2 DD DSN=&&T,DISP=(,PASS)\n//SYSUT1 DD *\nONE\nTWO\n/*\n"
        "//RUN EXEC PGM=COPIES\n//INFILE DD DSN=&&T,DISP=(OLD,DELETE)\n//        DD *\nTHREE\n/*\n"
        "//OUTFILE DD DSN=MY.OUT,DISP=(NEW,CATLG,DELETE)\n//SYSIN DD *\nHELLO\n/*\n//SYSOUT DD SYSOUT=*\n"
    )
    assert jobs.steps(jcl)[-1] == "T: ended, highest code 0"
    assert jobs.data("MY.OUT").decode() == "".join(x.ljust(80) for x in ("ONE", "TWO", "THREE"))
    assert (jobs.folder / "spool" / "RUN.SYSOUT").read_text() == "HELLO     003\n"
    assert jobs.names() == ["MY.OUT"]


def test_defaults_of_disp(jobs) -> None:  # noqa: ANN001
    """A new data set that is not cataloged goes; OLD keeps; the third value is for an abend."""
    jobs.put("IN", "X")
    jcl = GENER.format("A", "DSN=IN,DISP=SHR", "DSN=GONE,DISP=NEW") + GENER.format("B", "DSN=IN,DISP=SHR", "DSN=STAYS,DISP=(,CATLG,DELETE)")
    jcl += "//C EXEC PGM=ENDS,PARM='9999'\n//X DD DSN=LOST,DISP=(NEW,CATLG,DELETE)\n//Y DD DSN=SAVED,DISP=(NEW,DELETE,CATLG)\n//Z DD DSN=IN,DISP=(OLD,KEEP,DELETE)\n"
    done = jobs.translate("//T JOB 1\n" + jcl)
    assert done.returncode == 0, done.stderr
    assert jobs.run("--describe", "IN=FB,80").returncode == 64
    assert jobs.names() == ["SAVED", "STAYS"]


def test_mod_adds_at_the_end(jobs) -> None:  # noqa: ANN001
    """OPEN OUTPUT of a program adds too."""
    jcl = GENER.format("A", "*\nONE", "DSN=LOG,DISP=(MOD,CATLG)") + GENER.format("B", "*\nTWO", "DSN=LOG,DISP=(MOD,CATLG)")
    jcl += "//C EXEC PGM=COPIES\n//INFILE DD *\nTHREE\n//OUTFILE DD DSN=LOG,DISP=(MOD,CATLG)\n//SYSIN DD *\nX\n"
    assert jobs.steps(jcl)[-1] == "T: ended, highest code 0"
    assert jobs.data("LOG").decode().split() == ["ONE", "TWO", "THREE"]


def test_generations_count_from_the_start_of_the_job(jobs) -> None:  # noqa: ANN001
    """(+1) names the same data set in every step, and becomes (0) for the next job. LIMIT(2) removes the oldest."""
    define = "//DEF EXEC PGM=IDCAMS\n//SYSPRINT DD SYSOUT=*\n//SYSIN DD *\n  DEFINE GDG (NAME(DAILY) LIMIT(2) SCRATCH)\n/*\n"
    assert jobs.steps(define)[-1] == "T: ended, highest code 0"
    twice = GENER.format("A", "*\nFIRST", "DSN=DAILY(+1),DISP=(,CATLG)") + GENER.format("B", "DSN=DAILY(+1),DISP=SHR", "DSN=DAILY(+2),DISP=(,CATLG)")
    assert jobs.steps(twice)[-1] == "T: ended, highest code 0"
    assert jobs.names() == ["DAILY.G0001V00", "DAILY.G0002V00"]
    last = GENER.format("A", "DSN=DAILY(0),DISP=SHR", "DSN=DAILY(+1),DISP=(,CATLG)") + GENER.format("B", "DSN=DAILY(-1),DISP=SHR", "SYSOUT=*")
    # the generation -1 is the first one, that the new one removes: the job stops as z/OS would
    assert jobs.steps(last)[-1] == "T: JCL error"
    assert jobs.names() == ["DAILY.G0002V00", "DAILY.G0003V00"]


def test_procedure_with_symbols_and_overrides(jobs) -> None:  # noqa: ANN001
    """The value of EXEC wins over the one of PROC, and a DD statement of the job replaces parameters of the procedure."""
    proc = (
        "//COPYP PROC HLQ=WRONG,NAME=DATA\n//S1 EXEC PGM=IEBGENER\n//SYSPRINT DD SYSOUT=*\n//SYSIN DD DUMMY\n"
        "//SYSUT1 DD DSN=&HLQ..&NAME,DISP=SHR\n//SYSUT2 DD DSN=&HLQ..COPY,DISP=(,CATLG)\n"
    )
    jobs.put("PAY.DATA", "X")
    jcl = "// SET H=PAY\n//RUN EXEC COPYP,HLQ=&H\n//S1.SYSUT2 DD DSN=PAY.OTHER\n"
    done = jobs.translate("//T JOB 1\n" + jcl, COPYP=proc)
    assert done.returncode == 0, done.stderr
    result = jobs.run("--describe", "PAY.DATA=FB,80")
    assert result.stdout.splitlines() == ["RUN.S1             code 0", "T: ended, highest code 0"], result.stderr
    assert jobs.names() == ["PAY.DATA", "PAY.OTHER"]


def test_a_new_data_set_that_exists_is_a_jcl_error(jobs) -> None:  # noqa: ANN001
    """The way z/OS tells that the clean-up step is missing."""
    jobs.put("THERE", "X")
    assert jobs.steps(GENER.format("A", "*\nX", "DSN=THERE,DISP=(NEW,CATLG)")) == ["T: JCL error"]
    assert jobs.data("THERE") == b"X".ljust(80)


@pytest.mark.parametrize("disp", ["(MOD,DELETE)", "(MOD,DELETE,DELETE)"])
def test_iefbr14_cleans_up(jobs, disp: str) -> None:  # noqa: ANN001
    """With MOD, whether the data set exists or not."""
    jobs.put("THERE", "X")
    jcl = f"//A EXEC PGM=IEFBR14\n//D DD DSN=THERE,DISP={disp}\n//E DD DSN=MISSING,DISP={disp}\n"
    assert jobs.steps(jcl)[-1] == "T: ended, highest code 0"
    assert jobs.names() == []


def test_records_of_another_size_stop_the_job(jobs) -> None:  # noqa: ANN001
    """On z/OS the program gets file status 39. It must not read the bytes at the wrong places."""
    jobs.put("IN", "X")
    jcl = "//A EXEC PGM=COPIES\n//INFILE DD DSN=IN,DISP=SHR\n//OUTFILE DD DUMMY\n//SYSIN DD *\nX\n"
    assert jobs.translate("//T JOB 1\n" + jcl).returncode == 0
    result = jobs.run("--describe", "IN=FB,40")
    assert result.returncode == 77
    assert "records of 40 in IN, of 80 in the program" in result.stderr

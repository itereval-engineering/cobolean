"""SORT and IDCAMS, against results worked out by hand from their documentation."""

import json

import pytest

SORT = "//S EXEC PGM=SORT\n//SYSOUT DD SYSOUT=*\n//SORTIN DD *\n{0}/*\n//SORTOUT DD DSN=OUT,DISP=(,CATLG)\n//SYSIN DD *\n{1}\n/*\n"
ROWS = "BOB  0030X\nANN  0010Y\nBOB  0005Z\nCID  0010X\n"


FORMED = ["BOB   30  30000030", "ANN   10  10000010", "BOB    5   5000005", "CID   10  10000010"]
IFTHEN = """  SORT FIELDS=COPY
  OUTREC IFTHEN=(WHEN=INIT,BUILD=(1,10,C'+')),
    IFTHEN=(WHEN=(6,4,ZD,GT,10),BUILD=(1,3,11,1,C'many')),
    IFTHEN=(WHEN=NONE,BUILD=(1,3,11,1,C'few'))"""


@pytest.mark.parametrize(
    ("control", "expected"),
    [
        ("  SORT FIELDS=(1,5,CH,A)", ["ANN  0010Y", "BOB  0030X", "BOB  0005Z", "CID  0010X"]),
        ("  SORT FIELDS=(6,4,ZD,D,1,5,CH,D)", ["BOB  0030X", "CID  0010X", "ANN  0010Y", "BOB  0005Z"]),
        ("  SORT FIELDS=(1,5,CH,A)\n  SUM FIELDS=(6,3,ZD)", ["ANN  0010Y", "BOB  0030X", "CID  0010X"]),
        ("  SORT FIELDS=(1,5,CH,A)\n  SUM FIELDS=NONE", ["ANN  0010Y", "BOB  0030X", "CID  0010X"]),
        ("  SORT FIELDS=COPY\n  INCLUDE COND=(10,1,CH,EQ,C'X')", ["BOB  0030X", "CID  0010X"]),
        ("  SORT FIELDS=COPY\n  OMIT COND=(1,3,CH,EQ,C'BOB',AND,\n    6,4,ZD,GT,5)", ["ANN  0010Y", "BOB  0005Z", "CID  0010X"]),
        ("  OPTION COPY,SKIPREC=1,STOPAFT=2", ["ANN  0010Y", "BOB  0005Z"]),
        ("  SORT FIELDS=(1,3,CH,A)\n  OUTREC FIELDS=(10,1,C'-',1,3,75X)", ["Y-ANN", "X-BOB", "Z-BOB", "X-CID"]),
        ("  OPTION COPY,SKIPREC=2\n  SORT FIELDS=(1,5,CH,A),SKIPREC=1", ["BOB  0005Z", "CID  0010X"]),
        ("  SORT FIELDS=COPY\n  INCLUDE COND=(1,3,CH,EQ,C'ANNA')", ["ANN  0010Y"]),
        ("  SORT FIELDS=COPY\n  OUTFIL FNAMES=SORTOUT,INCLUDE=(1,3,CH,EQ,C'CID')", ["CID  0010X"]),
        ("  SORT FIELDS=COPY\n  OUTREC BUILD=(1,3,6,4,ZD,EDIT=(I.IIT),\n    6,4,UFF,M10,6,4,ZD,TO=ZD,LENGTH=6)", FORMED),
        ("  SORT FIELDS=COPY\n  OUTREC BUILD=(1,3,SEQNUM,2,ZD,START=8)", ["BOB08", "ANN09", "BOB10", "CID11"]),
        (IFTHEN, ["BOB+many", "ANN+few", "BOB+few", "CID+few"]),
        ("  SORT FIELDS=COPY\n  INREC OVERLAY=(1:C'NEW')", ["NEW  0030X", "NEW  0010Y", "NEW  0005Z", "NEW  0010X"]),
    ],
)
def test_sort(jobs, control: str, expected: list[str]) -> None:  # noqa: ANN001
    """The order, the choice and the form of the records."""
    assert jobs.steps(SORT.format(ROWS, control))[-1] == "T: ended, highest code 0"
    out = jobs.data("OUT").decode()
    size = len(out) // len(expected)
    assert [out[i : i + size].rstrip() for i in range(0, len(out), size)] == expected


def test_sum_adds_the_equal_keys(jobs) -> None:  # noqa: ANN001
    """The first record of each key, with the total. The last digit of a sum carries its sign, as in EBCDIC."""
    jcl = "//T JOB 1\n" + SORT.format(ROWS, "  SORT FIELDS=(1,5,CH,A)\n  SUM FIELDS=(6,4,ZD)")
    assert jobs.translate(jcl, "--ibm", "COMPAT").returncode == 0
    assert jobs.run().returncode == 0
    assert jobs.data("OUT")[80:90] == "BOB  0035X".encode("cp037")


@pytest.mark.parametrize(
    "control",
    ["  MERGE FIELDS=(1,5,CH,A),STOPAFT=1", "  JOINKEYS FILE=F1,FIELDS=(1,5,A)", "  SORT FIELDS=(1,5,XX,A)", "  SORT FIELDS=COPY\n  OUTREC EDIT=(TTT)", ""],
)
def test_sort_refuses_what_it_does_not_know(jobs, control: str) -> None:  # noqa: ANN001
    """Skipping a control statement would sort something else."""
    assert "line" in jobs.refusal(SORT.format(ROWS, control))


def test_sort_stops_on_digits_that_are_not(jobs) -> None:  # noqa: ANN001
    """A number that is not one has no order."""
    assert jobs.steps(SORT.format("AB\nCD\n", "  SORT FIELDS=(1,2,ZD,A)")) == ["T: stopped, outside the model"]


def idcams(*commands: str) -> str:
    """A step that runs these commands."""
    return "//I EXEC PGM=IDCAMS\n//SYSPRINT DD SYSOUT=*\n//SYSIN DD *\n" + "\n".join(commands) + "\n/*\n"


@pytest.mark.parametrize(
    ("commands", "code"),
    [
        (["  DELETE NOT.THERE CLUSTER"], 8),
        (["  DELETE NOT.THERE CLUSTER", "  SET MAXCC=0"], 0),
        (["  DELETE NOT.THERE", "  IF LASTCC = 8 THEN -", "    SET MAXCC = 4"], 4),
        (["  DELETE NOT.THERE", "  IF MAXCC LE 4 THEN DO", "    SET MAXCC = 0", "  END", "  ELSE SET MAXCC=12"], 12),
        (["  DELETE THERE"], 0),
        (["  SET LASTCC=12"], 12),
        (["  SET MAXCC=99"], 16),
        (["  DELETE NOT.THERE", "  SET MAXCC=0", "  IF LASTCC=8 THEN SET MAXCC=5"], 5),
        (["  IF LASTCC=0 THEN", "  DELETE NOT.THERE"], 8),
        (["  IF LASTCC=4 THEN -", "", "  DELETE NOT.THERE"], 8),
        (["  IF LASTCC=4 THEN -", "  /* a comment */ -", "  DELETE NOT.THERE"], 0),
        (["  DELETE (THERE NOT.THERE)"], 8),
        (["  DELETE A.*.C", "  LISTCAT ENTRIES(A.B.C)"], 4),
        (["  DELETE *.B.D"], 8),
        (["  DELETE THERE CLUSTER"], 8),
        (["  DELETE A.B.C NONVSAM CATALOG(X)"], 8),
        (["  LISTCAT LEVEL(A.B)"], 0),
        (["  LISTCAT LVL(A.B.C)"], 4),
        (["  ALTER THERE NEWNAME(NEW)", "  DELETE NEW"], 0),
        (["  ALTER NOT.THERE NEWNAME(NEW)"], 8),
        (["  PRINT INDATASET(EMPTY) COUNT(1)"], 4),
        (["  DEFINE CLUSTER (NAME(K) INDEXED KEYS(9 0) RECORDSIZE(5 5))"], 12),
    ],
)
def test_condition_codes_of_idcams(jobs, commands: list[str], code: int) -> None:  # noqa: ANN001
    """The next steps depend on them."""
    make = "//G EXEC PGM=IEBGENER\n//SYSPRINT DD SYSOUT=*\n//SYSIN DD DUMMY\n//SYSUT2 DD DSN=THERE,DISP=(,CATLG)\n//SYSUT1 DD *\nX\n/*\n"
    jobs.put("EMPTY")
    jobs.steps(make + idcams("  DEFINE CLUSTER (NAME(A.B.C) INDEXED KEYS(1 0) RECORDSIZE(5 9))"))
    assert jobs.steps(idcams(*commands))[-1] == f"T: ended, highest code {code}"


def test_repro_loads_an_indexed_file(jobs) -> None:  # noqa: ANN001
    """REPLACE changes the records whose key is already there."""
    define = idcams("  DEFINE CLUSTER (NAME(K) -", "    INDEXED KEYS(3 0) RECORDSIZE(80 80))")
    load = "//L{0} EXEC PGM=IDCAMS\n//SYSPRINT DD SYSOUT=*\n//IN DD *\n{1}/*\n//SYSIN DD *\n  REPRO INFILE(IN) OUTDATASET(K){2}\n/*\n"
    jcl = define + load.format(1, "A01 OLD\nA02 OLD\n", "") + load.format(2, "A00 NEW\nA02 NEW\n", " REPLACE")
    assert jobs.steps(jcl)[-1] == "T: ended, highest code 0"
    assert jobs.data("K").decode().split() == ["A00", "NEW", "A01", "OLD", "A02", "NEW"]
    assert json.loads(jobs.data(".catalog.json"))["entries"]["K"]["key"] == [0, 3]


def test_repro_adds_to_a_sequential_cluster(jobs) -> None:  # noqa: ANN001
    """Unless REUSE empties it first."""
    define = idcams("  DEFINE CLUSTER (NAME(E) NONINDEXED REUSE RECORDSIZE(80 80))")
    copy = "  REPRO INDATASET(IN) OUTDATASET(E)"
    jobs.steps(
        "//G EXEC PGM=IEBGENER\n//SYSPRINT DD SYSOUT=*\n//SYSIN DD DUMMY\n//SYSUT2 DD DSN=IN,DISP=(,CATLG)\n//SYSUT1 DD *\nX\n/*\n"
        + define
        + idcams(copy, copy)
    )
    assert len(jobs.data("E")) == 160
    jobs.steps(idcams(copy + " REUSE"))
    assert len(jobs.data("E")) == 80


@pytest.mark.parametrize(
    "record",
    [
        "DELETE X",
        "  DELETE X - /* C */\n    CLUSTER",
        "  PRINT INDATASET(X) SKIP(2)",
        "  DELETE X.*.*",
        "  DELETE (",
        "  IF LASTCC=0 THEN DELETE X\n\n  ELSE DELETE Y",
    ],
)
def test_commands_that_idcams_does_not_read(jobs, record: str) -> None:  # noqa: ANN001
    """Column 1 is outside the margins, one asterisk is allowed, and a blank line parts ELSE from its IF."""
    assert "IDCAMS" in jobs.refusal(idcams(record))


def test_a_report_in_a_data_set_cannot_be_read(jobs) -> None:  # noqa: ANN001
    """Its text is not that of z/OS."""
    jcl = "//A EXEC PGM=IDCAMS\n//SYSPRINT DD DSN=R,DISP=(,CATLG)\n//SYSIN DD *\n LISTCAT\n/*\n"
    read = "//B EXEC PGM=IEBGENER\n//SYSPRINT DD SYSOUT=*\n//SYSIN DD DUMMY\n//SYSUT1 DD DSN=R,DISP=SHR\n//SYSUT2 DD SYSOUT=*\n"
    assert jobs.steps(jcl + read)[-1] == "T: stopped, outside the model"


def test_repro_does_not_choose_between_two_records(jobs) -> None:  # noqa: ANN001
    """Without REPLACE, IDCAMS counts errors in a way that is not modelled."""
    define = idcams("  DEFINE CLUSTER (NAME(K) INDEXED KEYS(3 0) RECORDSIZE(80 80))")
    load = "//L EXEC PGM=IDCAMS\n//SYSPRINT DD SYSOUT=*\n//IN DD *\nA01\nA01\n/*\n//SYSIN DD *\n  REPRO INFILE(IN) OUTDATASET(K)\n/*\n"
    assert jobs.steps(define + load)[-1] == "T: stopped, outside the model"

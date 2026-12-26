"""Libraries: DISP on a member is about its library, and IEBUPDTE, IEBCOPY and IEBGENER write members."""

import pytest

SYS = "//SYSPRINT DD SYSOUT=*\n"
SHOWS = """       IDENTIFICATION DIVISION.
       PROGRAM-ID. SHOWS.
       DATA DIVISION.
       LINKAGE SECTION.
       01  P.
           05  P-LENGTH PIC S9(4) COMP.
           05  P-TEXT   PIC X(3).
       PROCEDURE DIVISION USING P.
           DISPLAY P-TEXT.
           GOBACK.
"""
UPDATE = (
    "//UP EXEC PGM=IEBUPDTE,PARM=NEW\n//SYSUT2 DD DSN=A.LIB,DISP=(NEW,CATLG),\n// SPACE=(TRK,(1,1,5)),DCB=(RECFM=FB,LRECL=80)\n"
    "//SYSIN DD DATA\n./ ADD NAME=ONE\n./ NUMBER NEW1=10,INCR=10\nFIRST\n//SECOND\n./ ADD NAME=TWO\nOTHER\n./ ENDUP\n/*\n"
)


def test_iebupdte_writes_members(jobs) -> None:  # noqa: ANN001
    """With their numbers when ./ NUMBER asks for them."""
    assert jobs.steps(UPDATE)[-1] == "T: ended, highest code 0"
    assert jobs.data("A.LIB(ONE)") == b"FIRST".ljust(72) + b"00000010" + b"//SECOND".ljust(72) + b"00000020"
    assert jobs.data("A.LIB(TWO)") == b"OTHER".ljust(80)


@pytest.mark.parametrize(
    ("control", "names"),
    [
        ("  COPY OUTDD=O,INDD=I\n", ["B.LIB(ONE)", "B.LIB(TWO)"]),
        ("  COPY OUTDD=O,INDD=((I,R))\n  SELECT MEMBER=((ONE,UN),TWO)\n", ["B.LIB(TWO)", "B.LIB(UN)"]),
        ("  C O=O,I=I\n  E M=(TWO)\n", ["B.LIB(ONE)"]),
    ],
)
def test_iebcopy(jobs, control: str, names: list[str]) -> None:  # noqa: ANN001
    """All the members, some of them, all but some of them."""
    copy = f"//C EXEC PGM=IEBCOPY\n//I DD DSN=A.LIB,DISP=SHR\n//O DD DSN=B.LIB,DISP=(NEW,CATLG),DSNTYPE=LIBRARY\n//SYSIN DD *\n{control}/*\n"
    assert jobs.steps(UPDATE + copy)[-1] == "T: ended, highest code 0"
    assert [n for n in jobs.names() if n.startswith("B")] == names


@pytest.mark.parametrize("control", ["  COPY OUTDD=O,INDD=I\n", "  COPY OUTDD=O,INDD=I\n  SELECT MEMBER=GHOST\n"])
def test_iebcopy_stops_on_a_doubt(jobs, control: str) -> None:  # noqa: ANN001
    """A member that is already there without R, and one that no input holds."""
    jobs.put("B.LIB(ONE)", "OLD")
    lines = jobs.steps(UPDATE + f"//C EXEC PGM=IEBCOPY\n//I DD DSN=A.LIB,DISP=SHR\n//O DD DSN=B.LIB,DISP=OLD\n//SYSIN DD *\n{control}/*\n")
    assert lines[-1] == "T: stopped, outside the model"
    assert jobs.data("B.LIB(ONE)") == b"OLD".ljust(80)


def test_deleting_a_member_with_disp_deletes_its_library(jobs) -> None:  # noqa: ANN001
    """As on z/OS. IDCAMS deletes one member."""
    one = "//D EXEC PGM=IDCAMS\n//SYSPRINT DD SYSOUT=*\n//SYSIN DD *\n  DELETE A.LIB(TWO)\n/*\n"
    jobs.steps(UPDATE + one)
    assert jobs.names() == ["A.LIB(ONE)"]
    assert jobs.steps("//E EXEC PGM=IEFBR14\n//X DD DSN=A.LIB(ONE),DISP=(OLD,DELETE)\n")[-1] == "T: ended, highest code 0"
    assert jobs.names() == []


def test_a_passed_library(jobs) -> None:  # noqa: ANN001
    """The next steps read its members, and add some."""
    jcl = "".join(
        f"//{s} EXEC PGM=IEBGENER\n{SYS}//SYSIN DD DUMMY\n//SYSUT1 DD {a}\n//SYSUT2 DD {b}\n"
        for s, a, b in [
            ("A", "*\nX\n/*", "DSN=&&L(ONE),DISP=(NEW,PASS)"),
            ("B", "DSN=&&L(ONE),DISP=(OLD,PASS)", "DSN=&&L(TWO),DISP=(OLD,PASS)"),
            ("C", "DSN=&&L(TWO),DISP=OLD", "DSN=OUT,DISP=(,CATLG)"),
        ]
    )
    assert jobs.steps(jcl)[-1] == "T: ended, highest code 0"
    assert jobs.names() == ["OUT"]


@pytest.mark.parametrize(("disp", "end"), [("SHR", "JCL error"), ("(MOD,CATLG)", "JCL error"), ("OLD", "stopped, outside the model")])
def test_what_a_member_cannot_do(jobs, disp: str, end: str) -> None:  # noqa: ANN001
    """No library, a member that MOD finds already there, and a whole library read as a file."""
    jobs.put("L(ONE)", "X")
    name = {"SHR": "NONE(ONE)", "OLD": "L"}.get(disp, "L(ONE)")
    lines = jobs.steps(f"//A EXEC PGM=IEBGENER\n{SYS}//SYSIN DD DUMMY\n//SYSUT2 DD SYSOUT=*\n//SYSUT1 DD DSN={name},DISP={disp}\n")
    assert lines[-1] == f"T: {end}"


@pytest.mark.parametrize(
    ("fields", "out"),
    [("FIELD=(5,1,,3),FIELD=(2,'X:',,1)", b"X:ABCDE"), ("FIELD=(7,1)", b"ABCDEFG"), ("FIELD=(5,1,,3)", None)],
)
def test_fields_of_iebgener(jobs, fields: str, out: bytes | None) -> None:  # noqa: ANN001
    """What no field fills is unknown on z/OS: the script stops."""
    jcl = f"//A EXEC PGM=IEBGENER\n{SYS}//SYSUT1 DD *\nABCDEFGHIJ\n/*\n//SYSUT2 DD DSN=OUT,DISP=(,CATLG),LRECL=7,RECFM=FB\n"
    lines = jobs.steps(jcl + f"//SYSIN DD *\n  GENERATE MAXFLDS=2,MAXLITS=2\n  RECORD {fields}\n/*\n")
    assert lines[-1] == ("T: ended, highest code 0" if out else "T: stopped, outside the model")
    assert not out or jobs.data("OUT") == out


def test_keep_without_a_volume(jobs) -> None:  # noqa: ANN001
    """SMS catalogs it. With a volume, the job is refused."""
    assert jobs.steps("//A EXEC PGM=IEFBR14\n//X DD DSN=KEPT,DISP=(NEW,KEEP)\n")[-1] == "T: ended, highest code 0"
    assert jobs.names() == ["KEPT"]


def test_a_passed_data_set_and_an_abend(jobs) -> None:  # noqa: ANN001
    """Whether z/OS catalogs it then is not known: the script says so."""
    jcl = "//A EXEC PGM=IEFBR14\n//X DD DSN=P,DISP=(NEW,PASS,CATLG)\n//B EXEC PGM=ENDS,PARM=9999\n"
    assert jobs.steps(jcl)[-1] == "T: stopped, outside the model"


def test_apostrophes_and_ampersands_of_parm(jobs) -> None:  # noqa: ANN001
    """&& stands for one ampersand; a continuation after column 16 is refused by z/OS too."""
    assert "columns 4 to 16" in jobs.refusal("//A EXEC PGM=ENDS,\n//                PARM=0001\n")
    (jobs.folder / "cobol" / "SHOWS.cbl").write_text(SHOWS, encoding="ascii")
    assert jobs.steps("//A EXEC PGM=SHOWS,PARM='A&&B'\n")[-1] == "T: ended, highest code 0"
    assert (jobs.folder / "spool" / "A.SYSOUT").read_text(encoding="latin-1").strip() == "A&B"

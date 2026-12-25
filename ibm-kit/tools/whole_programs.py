"""Whole programs drawn at random: indexed files, sequential files, SORT and MERGE of files, CALL.

Each function returns a Program. One displayed line = one test. As in families.py, never change an existing draw:
add a function, or increase the number of programs at the end of the list."""

import random
from dataclasses import dataclass, field

import families
from families import SEP, Test, literal, value


@dataclass
class DataFile:
    dd: str
    length: int
    key: tuple = ()  # (offset, length): indexed file (KSDS)
    alternate: tuple = ()  # alternate key with duplicates: (offset, length, DD of the path)


@dataclass
class Program:
    name: str
    rule: str
    source: str
    tests: list
    files: list = field(default_factory=list)


class Writer:
    def __init__(self, rule, k, first_id):
        self.rule, self.name, self.n = rule, f"K{rule}{k:02d}", first_id
        self.tests, self.L = [], []

    def test(self, title):
        self.n += 1
        i = f"{self.rule}{self.n:04d}"
        self.tests.append(Test([], [], title, ident=i, rule=self.rule))
        return i

    def __call__(self, *x):
        self.L.extend(x)


CHARACTERS = "ABCXYZabcxyz0189-*"


def indexed_file(k, first_id):
    """Random operations on an indexed file: status codes, EBCDIC order of the keys, position of the next read."""
    r, e = random.Random(f"kit-ibm-1-VSM{k}"), Writer("VSM", k, first_id)
    characters = CHARACTERS if k > 4 else "ABCDEFWXYZ"  # four programs whose keys have the same order in ASCII and in EBCDIC
    keys = sorted({"".join(r.choice(characters) for _ in range(3)) for _ in range(14)})
    r.shuffle(keys)
    present, positioned = set(), False

    def write(c):
        e(f"MOVE '{c}' TO CV.", f"MOVE {literal(value(r, 7), 2)} TO MV.", f"MOVE '{families.word(r, 6)}' TO TV.", "WRITE EV.")

    def write_first(l):
        for c in l:
            write(c)
            present.add(c)
            e(f"DISPLAY '{e.test('WRITE')} ' SV.")

    e("OPEN OUTPUT FV.", f"DISPLAY '{e.test('OPEN OUTPUT')} ' SV.")
    if k > 1:
        write_first(keys[:3])  # the first program opens a file that was never filled, a special case of VSAM
    e("CLOSE FV.", "OPEN I-O FV.", "DISPLAY '" + e.test("OPEN I-O" + (" of an empty file" if k == 1 else "")) + " ' SV.")
    write_first(keys[:3] if k == 1 else keys[3:6])
    shown = "' ' CV ' ' ZV ' ' TV"
    for _ in range(34):
        o = r.choice(["W", "R", "R", "RW", "D", "S", "N", "N", "N"])
        c = r.choice(keys)
        if o == "W":
            write(c)
            e(f"DISPLAY '{e.test('WRITE, ' + ('duplicate' if c in present else 'new') + ' key')} ' SV.")
            present.add(c)
        elif o == "R":
            i = e.test("READ by " + ("" if c in present else "missing ") + "key")
            e(f"MOVE '{c}' TO CV.", "READ FV.", f"IF SV = '00' MOVE MV TO ZV DISPLAY '{i} ' SV {shown} ELSE DISPLAY '{i} ' SV END-IF.")
            positioned = c in present
        elif o == "RW":
            i = e.test("REWRITE" + ("" if c in present else ", missing key"))
            e(f"MOVE '{c}' TO CV.", f"MOVE {literal(value(r, 7), 2)} TO MV.", f"MOVE '{families.word(r, 6)}' TO TV.", "REWRITE EV.", f"DISPLAY '{i} ' SV.")
        elif o == "D":
            i = e.test("DELETE" + ("" if c in present else ", missing key"))
            present.discard(c)
            e(f"MOVE '{c}' TO CV.", "DELETE FV.", f"DISPLAY '{i} ' SV.")
        elif o == "S":
            op = r.choice(["=", ">", ">=", "NOT <"])
            i = e.test(f"START {op}")
            e(f"MOVE '{c}' TO CV.", f"START FV KEY IS {op} CV.", f"DISPLAY '{i} ' SV.")
            positioned = True
        elif positioned:
            i = e.test("READ NEXT")
            e("READ FV NEXT.", f"IF SV = '00' MOVE MV TO ZV DISPLAY '{i} ' SV {shown} ELSE DISPLAY '{i} ' SV END-IF.")
    e("CLOSE FV.", "OPEN INPUT FV.")
    for _ in range(len(present) + 2):
        i = e.test("reading back in key order")
        e("READ FV NEXT.", f"IF SV = '00' MOVE MV TO ZV DISPLAY '{i} ' SV {shown} ELSE DISPLAY '{i} ' SV END-IF.")
    e("CLOSE FV.", f"DISPLAY '{e.test('CLOSE')} ' SV.")
    src = (
        f"""IDENTIFICATION DIVISION.
PROGRAM-ID. {e.name}.
ENVIRONMENT DIVISION.
INPUT-OUTPUT SECTION.
FILE-CONTROL.
SELECT FV ASSIGN TO FICV{k} ORGANIZATION IS INDEXED
ACCESS IS DYNAMIC RECORD KEY IS CV FILE STATUS IS SV.
DATA DIVISION.
FILE SECTION.
FD FV.
01 EV.
05 CV PIC X(3).
05 MV PIC S9(5)V9(2) COMP-3.
05 TV PIC X(6).
WORKING-STORAGE SECTION.
01 SV PIC XX.
01 ZV PIC S9(5)V9(2) {SEP}.
PROCEDURE DIVISION.
MAIN.
DISPLAY '*START {e.name}'.
"""
        + "\n".join(e.L)
        + f"\nDISPLAY '*END {e.name}'\nSTOP RUN.\n"
    )
    return Program(e.name, "VSM", src, e.tests, [DataFile(f"FICV{k}", 13, (0, 3))])


#: Fields of a record to sort: (name, PIC, usage, digits, decimals)
FIELDS = [("CA", "X(2)", "", 0, 0), ("CB", "S9(3)", "COMP-3", 3, 0), ("CC", "S9(4)", "COMP", 4, 0), ("CD", "S9(3)V9(1)", "", 4, 1), ("CE", "9(2)", "", 2, 0)]


def file_sort(k, first_id):
    """SORT USING GIVING, input and output procedures, MERGE; DUPLICATES keeps the order of arrival."""
    r, e = random.Random(f"kit-ibm-1-SRF{k}"), Writer("SRF", k, first_id)
    kind = ["USING GIVING", "procedures", "MERGE"][k % 3]
    n = 12
    fields = [z for z in FIELDS]
    ks = r.sample([0, 3, 4] if k > 12 else range(5), r.randint(1, 3))  # from 13 on, without a COMP or COMP-3 key
    directions = [r.choice(["ASCENDING", "DESCENDING"]) for _ in ks]
    key = " ".join(f"ON {s} KEY {fields[z][0]}-S" for z, s in zip(ks, directions))

    def fill(suffix, j):
        for name, p, u, c, d in fields:
            v = (
                f"'{r.choice(CHARACTERS)}{r.choice(CHARACTERS[:9])}'"
                if not c
                else literal(value(r, c, "S" in p) if r.random() < 0.7 else r.choice([0, 1, 2]), d)
            )
            e(f"MOVE {v} TO {name}-{suffix}.")
        e(f"MOVE {j} TO NO-{suffix}.")

    def file(f, js):
        e(f"OPEN OUTPUT F{f}.")
        for j in js:
            fill(f, j)
            e(f"WRITE REC-{f}.")
        e(f"CLOSE F{f}.")

    line = "NO-B ' <' CA-B '> ' VB ' ' VC ' ' VD ' ' CE-B"
    conversions = "MOVE CB-B TO VB MOVE CC-B TO VC MOVE CD-B TO VD"
    if kind == "USING GIVING":
        file("A", range(1, n + 1))
        e(f"SORT FS {key}", "WITH DUPLICATES IN ORDER", "USING FA GIVING FB.")
    elif kind == "MERGE":  # two files, first sorted on the same keys
        file("A", range(1, 7))
        e(f"SORT FS {key}", "WITH DUPLICATES IN ORDER", "USING FA GIVING FC.")
        file("A", range(7, n + 1))
        e(f"SORT FS {key}", "WITH DUPLICATES IN ORDER", "USING FA GIVING FD.")
        e(f"MERGE FM {key.replace('-S', '-M')}", "USING FC FD GIVING FB.")
    else:
        file("A", range(1, n + 1))
        e(f"SORT FS {key}", "WITH DUPLICATES IN ORDER", "INPUT PROCEDURE IS PAR-1", "OUTPUT PROCEDURE IS PAR-2.")
    e("OPEN INPUT FB.")
    for _ in range(n + 1):
        i = e.test(kind + ", sorted record")
        e("READ FB.", f"IF SB = '00' {conversions}", f"DISPLAY '{i} ' {line}", f"ELSE DISPLAY '{i} ' SB END-IF.")
    e("CLOSE FB.")
    record = lambda s: "\n".join(
        [f"01 REC-{s}."] + [f"05 {name}-{s} PIC {p} {u}.".replace(" .", ".") for name, p, u, _, _ in fields] + [f"05 NO-{s} PIC 9(2)."]
    )
    seq = lambda f, dd, st="": f"SELECT F{f} ASSIGN TO {dd}{k}{st}."
    src = (
        f"""IDENTIFICATION DIVISION.
PROGRAM-ID. {e.name}.
ENVIRONMENT DIVISION.
INPUT-OUTPUT SECTION.
FILE-CONTROL.
{seq("A", "FICA")}
{seq("B", "FICB", " FILE STATUS IS SB")}
{seq("C", "FICC")}
{seq("D", "FICD")}
SELECT FS ASSIGN TO SORTWK1.
SELECT FM ASSIGN TO SORTWK2.
DATA DIVISION.
FILE SECTION.
FD FA.
{record("A")}
FD FB.
{record("B")}
FD FC.
{record("C")}
FD FD.
{record("D")}
SD FS.
{record("S")}
SD FM.
{record("M")}
WORKING-STORAGE SECTION.
01 SB PIC XX.
01 DONE PIC X VALUE 'N'.
01 VB PIC S9(3) {SEP}.
01 VC PIC S9(4) {SEP}.
01 VD PIC S9(3)V9(1) {SEP}.
PROCEDURE DIVISION.
MAIN.
DISPLAY '*START {e.name}'.
""".replace("FD FD.", "FD FX.").replace("SELECT FD ", "SELECT FX ")
        + "\n".join(e.L).replace("FC FD GIVING", "FC FX GIVING").replace("GIVING FD.", "GIVING FX.")
        + f"""
DISPLAY '*END {e.name}'
STOP RUN.
PAR-1.
OPEN INPUT FA.
PERFORM UNTIL DONE = 'Y'
READ FA AT END MOVE 'Y' TO DONE
NOT AT END
MOVE REC-A TO REC-S
IF CE-S NOT = 1 RELEASE REC-S END-IF
END-READ
END-PERFORM.
CLOSE FA.
PAR-2.
MOVE 'N' TO DONE.
OPEN OUTPUT FB.
PERFORM UNTIL DONE = 'Y'
RETURN FS AT END MOVE 'Y' TO DONE
NOT AT END
MOVE REC-S TO REC-B
ADD 1 TO CB-B
WRITE REC-B
END-RETURN
END-PERFORM.
CLOSE FB.
"""
    )
    return Program(e.name, "SRF", src, e.tests, [DataFile(f"{d}{k}", 14) for d in ("FICA", "FICB", "FICC", "FICD")])


def sequential_file(k, first_id):
    """OPEN EXTEND, REWRITE, error status codes of a sequential file."""
    r, e = random.Random(f"kit-ibm-1-SEQ{k}"), Writer("SEQ", k, first_id)
    show = lambda t: e(f"DISPLAY '{e.test(t)} ' SQ.")

    def write(n):
        for _ in range(n):
            e(f"MOVE '{families.word(r, 5)}' TO TQ.", f"MOVE {literal(value(r, 5), 2)} TO NQ.", "WRITE EQ.")
            show("WRITE")

    def read_back(n):
        for _ in range(n):
            i = e.test("READ")
            e("READ FQ.", f"IF SQ = '00' MOVE NQ TO ZQ DISPLAY '{i} ' SQ ' <' TQ '> ' ZQ ELSE DISPLAY '{i} ' SQ END-IF.")

    n = r.randint(3, 5)
    m = r.randint(1, 3)
    e("OPEN OUTPUT FQ.")
    show("OPEN OUTPUT")
    write(n)
    e("CLOSE FQ.")
    e("OPEN EXTEND FQ.")
    show("OPEN EXTEND")
    write(m)
    e("CLOSE FQ.")
    show("CLOSE")
    e("OPEN INPUT FQ.")
    read_back(n + m + 1)
    e("WRITE EQ.")
    show("WRITE to a file opened for reading")
    e("CLOSE FQ.")
    e("OPEN I-O FQ.")
    show("OPEN I-O")
    for _ in range(r.randint(1, 3)):
        read_back(1)
        e(f"MOVE '{families.word(r, 5)}' TO TQ.", "ADD 1 TO NQ.", "REWRITE EQ.")
        show("REWRITE")
    e("REWRITE EQ.")
    show("REWRITE without READ")
    e("CLOSE FQ.", "CLOSE FQ.")
    show("CLOSE of a closed file")
    e("OPEN INPUT FQ.")
    read_back(n + m + 1)
    read_back(1)
    e("OPEN INPUT FQ.")
    show("OPEN of an open file")
    e("CLOSE FQ.")
    src = (
        f"""IDENTIFICATION DIVISION.
PROGRAM-ID. {e.name}.
ENVIRONMENT DIVISION.
INPUT-OUTPUT SECTION.
FILE-CONTROL.
SELECT FQ ASSIGN TO FICQ{k} FILE STATUS IS SQ.
DATA DIVISION.
FILE SECTION.
FD FQ.
01 EQ.
05 TQ PIC X(5).
05 NQ PIC S9(3)V9(2) COMP-3.
WORKING-STORAGE SECTION.
01 SQ PIC XX.
01 ZQ PIC S9(3)V9(2) {SEP}.
PROCEDURE DIVISION.
MAIN.
DISPLAY '*START {e.name}'.
"""
        + "\n".join(e.L)
        + f"\nDISPLAY '*END {e.name}'\nSTOP RUN.\n"
    )
    return Program(e.name, "SEQ", src, e.tests, [DataFile(f"FICQ{k}", 8)])


def calls(k, first_id):
    """CALL: by reference, by content, groups, storage kept between two calls, LOCAL-STORAGE, RETURN-CODE, chained call."""
    r, e = random.Random(f"kit-ibm-1-CAL{k}"), Writer("CAL", k, first_id)
    local = k == 4  # on its own: the model refuses LOCAL-STORAGE today
    for _ in range(8 if local else 40):
        g = r.choice(["LOCAL", "LOCAL", "GARDE"] if local else ["CALC", "CALC", "CONT", "GARDE", "GROUPE", "TEXTE", "CHAINE", "CODE"])
        if g in ("CALC", "CONT"):
            i = e.test("CALL " + ("BY CONTENT" if g == "CONT" else "BY REFERENCE"))
            o = r.choice("+-*")
            e(
                f"MOVE {literal(value(r, 5), 2)} TO PA.",
                f"MOVE {literal(value(r, 4), 0)} TO PB.",
                f"MOVE '{o}' TO PO.",
                "MOVE 0 TO PR.",
                f"CALL 'SPCAL{k}' USING " + ("BY CONTENT PA PB PO BY REFERENCE PR." if g == "CONT" else "PA PB PO PR."),
                "MOVE PA TO ZA.",
                "MOVE PB TO ZB.",
                f"DISPLAY '{i} ' ZA ' ' ZB ' ' PO ' ' PR.",
            )
        elif g == "GARDE":
            e(f"CALL 'SPGAR{k}' USING PB.", "MOVE PB TO ZB.", f"DISPLAY '{e.test('WORKING-STORAGE kept between two calls')} ' ZB.")
        elif g == "LOCAL":
            e(f"CALL 'SPLOC{k}' USING PB.", "MOVE PB TO ZB.", f"DISPLAY '{e.test('LOCAL-STORAGE reset')} ' ZB.")
        elif g == "GROUPE":
            e(
                *[f"MOVE {value(r, 3)} TO TN(" + str(x) + ")." for x in (1, 2, 3)],
                f"CALL 'SPGRP{k}' USING TG.",
                "MOVE TS TO ZB.",
                f"DISPLAY '{e.test('group and table')} ' ZB ' ' TM.",
            )
        elif g == "TEXTE":
            e(f"MOVE '{families.word(r, 8)}' TO PT.", f"CALL 'SPTXT{k}' USING PT.", f"DISPLAY '{e.test('text changed in place')} <' PT '>'.")
        elif g == "CHAINE":
            e(f"MOVE {literal(value(r, 3), 0)} TO PB.", f"CALL 'SPCHN{k}' USING PB.", "MOVE PB TO ZB.", f"DISPLAY '{e.test('chained call')} ' ZB.")
        else:
            i = e.test("RETURN-CODE returned by the called program")
            e(f"MOVE {r.randint(0, 4000)} TO PB.", f"CALL 'SPCOD{k}' USING PB.", "MOVE RETURN-CODE TO ZB.", "MOVE 0 TO RETURN-CODE.", f"DISPLAY '{i} ' ZB.")

    def sp(name, ws, link, using, body):
        return f"IDENTIFICATION DIVISION.\nPROGRAM-ID. {name}{k}.\nDATA DIVISION.\n{ws}LINKAGE SECTION.\n{link}PROCEDURE DIVISION USING {using}.\nMAIN.\n{body}\nEND PROGRAM {name}{k}.\n"

    src = (
        f"""IDENTIFICATION DIVISION.
PROGRAM-ID. {e.name}.
DATA DIVISION.
WORKING-STORAGE SECTION.
01 PA PIC S9(3)V9(2) COMP-3.
01 PB PIC S9(4) COMP.
01 PO PIC X.
01 PR PIC S9(9)V9(2) {SEP}.
01 PT PIC X(8).
01 TG.
05 TN PIC S9(3) COMP-3 OCCURS 3.
05 TS PIC S9(4) COMP.
05 TM PIC X(3).
01 ZA PIC S9(3)V9(2) {SEP}.
01 ZB PIC S9(4) {SEP}.
PROCEDURE DIVISION.
MAIN.
DISPLAY '*START {e.name}'.
MOVE 0 TO PB.
"""
        + "\n".join(e.L)
        + f"\nDISPLAY '*END {e.name}'\nSTOP RUN.\nEND PROGRAM {e.name}.\n"
        + sp(
            "SPCAL",
            "",
            f"01 A PIC S9(3)V9(2) COMP-3.\n01 B PIC S9(4) COMP.\n01 O PIC X.\n01 R PIC S9(9)V9(2) {SEP}.\n",
            "A B O R",
            "EVALUATE O\nWHEN '+' COMPUTE R = A + B\nWHEN '-' COMPUTE R = A - B\nWHEN OTHER COMPUTE R = A * B\nEND-EVALUATE.\nMOVE 1 TO A.\nMOVE 2 TO B.\nGOBACK.",
        )
        + sp("SPGAR", "WORKING-STORAGE SECTION.\n01 N PIC S9(4) COMP VALUE 10.\n", "01 B PIC S9(4) COMP.\n", "B", "ADD 3 TO N.\nMOVE N TO B.\nEXIT PROGRAM.")
        + (
            sp("SPLOC", "LOCAL-STORAGE SECTION.\n01 N PIC S9(4) COMP VALUE 10.\n", "01 B PIC S9(4) COMP.\n", "B", "ADD 3 TO N.\nMOVE N TO B.\nGOBACK.")
            if local
            else ""
        )
        + sp(
            "SPGRP",
            "WORKING-STORAGE SECTION.\n01 I PIC S9(4) COMP VALUE 0.\n",
            "01 G.\n05 N PIC S9(3) COMP-3 OCCURS 3.\n05 S PIC S9(4) COMP.\n05 M PIC X(3).\n",
            "G",
            "MOVE 0 TO S.\nPERFORM VARYING I FROM 1 BY 1 UNTIL I > 3\nADD N(I) TO S\nEND-PERFORM.\nIF S < 0 MOVE 'NEG' TO M ELSE MOVE 'POS' TO M END-IF.\nGOBACK.",
        )
        + sp("SPTXT", "", "01 T PIC X(8).\n", "T", "MOVE T(5:4) TO T(1:4).\nINSPECT T REPLACING ALL 'A' BY '*'.\nGOBACK.")
        + sp("SPCHN", "", "01 B PIC S9(4) COMP.\n", "B", f"ADD 1 TO B.\nCALL 'SPDBL{k}' USING B.\nADD 1 TO B.\nGOBACK.")
        + sp("SPDBL", "", "01 B PIC S9(4) COMP.\n", "B", "COMPUTE B = B * 2.\nGOBACK.")
        + sp("SPCOD", "", "01 B PIC S9(4) COMP.\n", "B", "MOVE B TO RETURN-CODE.\nGOBACK.")
    )
    return Program(e.name, "CAL", src, e.tests)


RULES = {
    "VSM": ("Indexed files (VSAM KSDS)", indexed_file, 8),
    "SEQ": ("Sequential files: EXTEND, REWRITE, status codes", sequential_file, 3),
    "SRF": ("SORT and MERGE of files", file_sort, 18),
    "CAL": ("CALL between programs", calls, 4),
}


def every_program():
    out = []
    for code, (_, f, n) in RULES.items():
        d = 0
        for k in range(1, n + 1):
            p = f(k, d)
            d += len(p.tests)
            out.append(p)
            if code == "VSM" and k > 4 or code == "SRF" and "KEY CA-S" in p.source:
                for t in p.tests:
                    t.needs = ("ebcdic", "order")
            p.tests[0].source = p.source
    return out

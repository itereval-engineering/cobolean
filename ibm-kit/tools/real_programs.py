"""Real programs: the CardDemo batch chain (AWS, Apache-2.0) with its data, from the loading to the report.

    python3 tools/real_programs.py CARDDEMO

CARDDEMO is a clone of aws-mainframe-modernization-carddemo. Writes KIT8.json and KIT9.json in real_programs/, KIT8.txt and KIT9.txt in expected/.
The sources of CardDemo are used as they are, with COPY replaced by its text. Around them, small programs load the files
from cards, announce each step and display the contents of the files produced. Bytes that depend on the time, or that the
program never filled, are displayed as question marks. The expected output comes from the translator in IBM mode."""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
COMMIT = "59cc6c2fd7ebd7ef7925cad552a01a4b8b6e4d5e"

# dd: length, key (position, length), alternate key, CardDemo data
VSAM = {
    "ACCTFILE": (300, (0, 11), None, "ACCTDATA"),
    "CARDFILE": (150, (0, 16), None, "CARDDATA"),
    "XREFFILE": (50, (0, 16), (25, 11), "CARDXREF"),
    "CUSTFILE": (500, (0, 9), None, "CUSTDATA"),
    "TCATBALF": (50, (0, 17), None, "TCATBALF"),
    "DISCGRP": (50, (0, 16), None, "DISCGRP"),
    "TRANTYPE": (60, (0, 2), None, "TRANTYPE"),
    "TRANCATG": (60, (0, 6), None, "TRANCATG"),
    "TRANFILE": (350, (0, 16), None, None),
}
SEQ = {"DALYTRAN": 350, "DALYREJS": 430, "TRANSACT": 350, "TRANSEQ": 350, "TRANREPT": 133, "DATEPARM": 80, "OUTFILE": 107, "ARRYFILE": 110}
CHUNK = 79  # bytes of data per card, after a D that avoids // and /* at the start


def pic(n):
    return f"PIC X({n})"


def select(dd, name, vsam, mode="SEQUENTIAL", alternate=None):
    s = [f"           SELECT {name} ASSIGN TO {dd}"]
    if vsam:
        s += ["               ORGANIZATION IS INDEXED", f"               ACCESS MODE IS {mode}", f"               RECORD KEY IS {name}-KEY"]
        if alternate:
            s.append(f"      *NOTZOS    ALTERNATE RECORD KEY IS {name}-KEY2")
    else:
        s.append("               ORGANIZATION IS SEQUENTIAL")
    return s + [f"               FILE STATUS IS {name}-ST."]


def fd(name, length, key=None, second_key=None):
    s = [f"       FD  {name}.", f"       01  {name}-R."]
    if not key:
        return s + [f"           05 {name}-D {pic(length)}."]
    s.append(f"           05 {name}-KEY {pic(key[1])}.")
    p = key[1]
    if second_key:
        s += [f"           05 FILLER {pic(second_key[0] - p)}.", f"           05 {name}-KEY2 {pic(second_key[1])}."]
        p = sum(second_key)
    return s + [f"           05 FILLER {pic(length - p)}."]


def prog(name, selects, fds, ws, proc):
    L = ["       IDENTIFICATION DIVISION.", f"       PROGRAM-ID. {name}."]
    if selects:
        L += ["       ENVIRONMENT DIVISION.", "       INPUT-OUTPUT SECTION.", "       FILE-CONTROL.", *selects]
    L.append("       DATA DIVISION.")
    if fds:
        L += ["       FILE SECTION.", *fds]
    L += ["       WORKING-STORAGE SECTION.", *ws, "       PROCEDURE DIVISION.", *proc]
    assert all(len(x) <= 72 for x in L), [x for x in L if len(x) > 72]
    return "\n".join(L) + "\n"


def announcement(name, what):
    return prog(name, [], [], ["       01  W PIC X VALUE SPACE."], [f"           DISPLAY '*STEP {what}'.", "           STOP RUN."])


def loader(name, dd):
    v = dd in VSAM
    n, key, second_key, _ = VSAM[dd] if v else (SEQ[dd], None, None, None)
    return prog(
        name,
        select("CARDS", "CARDS", False) + select(dd, "OUTFILE", v, alternate=second_key),
        fd("CARDS", 80) + fd("OUTFILE", n, key, second_key),
        [
            "       01  CARDS-ST PIC XX.",
            "       01  OUTFILE-ST PIC XX.",
            "       01  DONE PIC X VALUE 'N'.",
            "       01  NR PIC 9(5) VALUE 0.",
            "       01  P PIC 9(4) VALUE 1.",
            "       01  T PIC 9(4).",
            f"       01  E {pic(n)}.",
        ],
        [
            f"           DISPLAY '*STEP LOAD {dd}'.",
            "           OPEN INPUT CARDS OUTPUT OUTFILE.",
            "           DISPLAY 'OPEN ' CARDS-ST ' ' OUTFILE-ST.",
            "           PERFORM UNTIL DONE = 'Y'",
            "               READ CARDS AT END MOVE 'Y' TO DONE",
            "               NOT AT END",
            f"                   COMPUTE T = {n} + 1 - P",
            f"                   IF T > {CHUNK} MOVE {CHUNK} TO T END-IF",
            "                   MOVE CARDS-R(2:T) TO E(P:T)",
            "                   ADD T TO P",
            f"                   IF P > {n}",
            "                       WRITE OUTFILE-R FROM E",
            "                       IF OUTFILE-ST NOT = '00'",
            "                           DISPLAY 'WRITE ' OUTFILE-ST ' ' NR",
            "                       END-IF",
            "                       ADD 1 TO NR",
            "                       MOVE 1 TO P",
            "                   END-IF",
            "               END-READ",
            "           END-PERFORM.",
            "           CLOSE CARDS OUTFILE.",
            "           DISPLAY 'RECORDS ' NR.",
            "           STOP RUN.",
        ],
    )


def dump_program(name, dd, masks=(), hexadecimal=False):
    """Display each record in chunks; `masks`: (position from 0, length)."""
    v = dd in VSAM
    n, key, second_key, _ = VSAM[dd] if v else (SEQ[dd], None, None, None)
    step = 40 if hexadecimal else 100
    ws = [
        "       01  INFILE-ST PIC XX.",
        "       01  DONE PIC X VALUE 'N'.",
        "       01  NR PIC 9(5) VALUE 0.",
        "       01  P PIC 9(4).",
        "       01  T PIC 9(4).",
        f"       01  E {pic(n)}.",
    ]
    body = [f"                       IF T > {step} MOVE {step} TO T END-IF"]
    if hexadecimal:
        ws += [
            "       01  H PIC X(80).",
            "       01  I PIC 9(4).",
            "       01  Q PIC 9(4).",
            "       01  R PIC 9(4).",
            "       01  B.",
            "           05 B1 PIC X VALUE LOW-VALUE.",
            "           05 B2 PIC X.",
            "       01  N REDEFINES B PIC 9(4) COMP.",
            "       01  C PIC X(16) VALUE '0123456789ABCDEF'.",
        ]
        body += [
            "                       MOVE SPACES TO H",
            "                       PERFORM VARYING I FROM 0 BY 1 UNTIL I >= T",
            "                           MOVE E(P + I:1) TO B2",
            "                           DIVIDE N BY 16 GIVING Q REMAINDER R",
            "                           MOVE C(Q + 1:1) TO H(2 * I + 1:1)",
            "                           MOVE C(R + 1:1) TO H(2 * I + 2:1)",
            "                       END-PERFORM",
            "                       DISPLAY NR ' ' P ' ' H",
        ]
    else:
        body.append("                       DISPLAY NR ' ' P ' ' E(P:T)")
    m = [x for a, l in masks for x in ([f"                   MOVE ALL '?' TO E({a + 1}:{l})"])]
    return prog(
        name,
        select(dd, "INFILE", v, alternate=second_key),
        fd("INFILE", n, key, second_key),
        ws,
        [
            f"           DISPLAY '*STEP CONTENT {dd}'.",
            "           OPEN INPUT INFILE.",
            "           DISPLAY 'OPEN ' INFILE-ST.",
            "           PERFORM UNTIL DONE = 'Y'",
            "               READ INFILE NEXT RECORD INTO E" if v else "               READ INFILE INTO E",
            "               AT END MOVE 'Y' TO DONE",
            "               NOT AT END",
            "                   ADD 1 TO NR",
            *m,
            f"                   PERFORM VARYING P FROM 1 BY {step} UNTIL P > {n}",
            f"                       COMPUTE T = {n} + 1 - P",
            *body,
            "                   END-PERFORM",
            "               END-READ",
            "           END-PERFORM.",
            "           CLOSE INFILE.",
            "           STOP RUN.",
        ],
    )


def variable_records(name):
    """VBRCFILE of CBACT01C: variable lengths."""
    s = select("VBRCFILE", "INFILE", False)
    f = [
        "       FD  INFILE",
        "           RECORDING MODE IS V",
        "           RECORD IS VARYING IN SIZE",
        "           FROM 10 TO 80 DEPENDING ON L.",
        "       01  INFILE-R PIC X(80).",
    ]
    return prog(
        name,
        s,
        f,
        ["       01  INFILE-ST PIC XX.", "       01  DONE PIC X VALUE 'N'.", "       01  L PIC 9(4)."],
        [
            "           DISPLAY '*STEP CONTENT VBRCFILE'.",
            "           OPEN INPUT INFILE.",
            "           DISPLAY 'OPEN ' INFILE-ST.",
            "           PERFORM UNTIL DONE = 'Y'",
            "               READ INFILE AT END MOVE 'Y' TO DONE",
            "               NOT AT END DISPLAY L ' ' INFILE-R(1:L)",
            "               END-READ",
            "           END-PERFORM.",
            "           CLOSE INFILE.",
            "           STOP RUN.",
        ],
    )


def sort_program(name):
    """Replaces the DFSORT step of TRANREPT.jcl: the transactions in the order of the cards."""
    s = select("TRANFILE", "INFILE", True) + select("TRANSEQ", "OUTFILE", False) + ["           SELECT FS ASSIGN TO SORTWK01."]
    f = (
        fd("INFILE", 350, (0, 16))
        + fd("OUTFILE", 350)
        + [
            "       SD  FS.",
            "       01  FS-R.",
            "           05 FS-N PIC X(16).",
            "           05 FILLER PIC X(246).",
            "           05 FS-C PIC X(16).",
            "           05 FILLER PIC X(72).",
        ]
    )
    return prog(
        name,
        s,
        f,
        ["       01  INFILE-ST PIC XX.", "       01  OUTFILE-ST PIC XX.", "       01  DONE PIC X VALUE 'N'.", "       01  NR PIC 9(5) VALUE 0."],
        [
            "           DISPLAY '*STEP SORT TRANFILE'.",
            "           SORT FS ON ASCENDING KEY FS-C FS-N",
            "               INPUT PROCEDURE READING GIVING OUTFILE.",
            "           DISPLAY 'SORT ' NR.",
            "           STOP RUN.",
            "       READING.",
            "           OPEN INPUT INFILE.",
            "           PERFORM UNTIL DONE = 'Y'",
            "               READ INFILE NEXT RECORD AT END MOVE 'Y' TO DONE",
            "               NOT AT END ADD 1 TO NR RELEASE FS-R FROM INFILE-R",
            "               END-READ",
            "           END-PERFORM.",
            "           CLOSE INFILE.",
        ],
    )


COBDATFT = """       IDENTIFICATION DIVISION.
      * COBOL equivalent of COBDATFT.asm (CardDemo).
       PROGRAM-ID. COBDATFT.
       DATA DIVISION.
       LINKAGE SECTION.
       01  Z.
           05 TI PIC X.
           05 DI PIC X(20).
           05 TS PIC X.
           05 DS PIC X(20).
           05 MSG PIC X(38).
       PROCEDURE DIVISION USING Z.
           IF TI = '1' AND DI(5:1) NOT = '-' AND TS NOT = '2'
               MOVE DI(1:4) TO DS(1:4)
               MOVE '-' TO DS(5:1)
               MOVE DI(5:2) TO DS(6:2)
               MOVE '-' TO DS(8:1)
               MOVE DI(7:2) TO DS(9:2)
           ELSE
               IF TI = '2' AND TS NOT = '1'
                   MOVE DI(1:4) TO DS(1:4)
                   MOVE DI(6:2) TO DS(5:2)
                   MOVE DI(9:2) TO DS(7:2)
               ELSE
                   MOVE 'INVALID INPUT' TO MSG(1:13)
               END-IF
           END-IF.
           GOBACK.
"""
DRIVER = """       IDENTIFICATION DIVISION.
       PROGRAM-ID. DRIVER.
      * Passes the date as the PARM of INTCALC.jcl does.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  P.
           05 PL PIC S9(4) COMP VALUE 10.
           05 PD PIC X(10) VALUE '2022071800'.
       PROCEDURE DIVISION.
           CALL 'CBACT04C' USING P.
           STOP RUN.
"""


def source(cd, name):
    """The CardDemo program, with COPY replaced by its text; nothing else changes."""
    out = []
    for x in (cd / "app/cbl" / f"{name}.cbl").read_text().split("\n"):
        m = re.match(r"^.{6} +COPY +(\w+) *\.", x[:72])
        if m and x[6] == " ":
            out += [y.rstrip() for y in (cd / "app/cpy" / f"{m[1]}.cpy").read_text().rstrip("\n").split("\n")]
        else:
            out.append(x.rstrip())
    while out and not out[-1].strip():
        out.pop()
    return "\n".join(x[:72].rstrip() for x in out) + "\n"


def cards(cd, dd):
    if dd == "DATEPARM":
        r = ["0001-01-01 9999-12-31".ljust(80)]  # the processing date is the current day: everything must be selected
    else:
        n = VSAM[dd][0] if dd in VSAM else SEQ[dd]
        b = (cd / "app/data/EBCDIC" / f"AWS.M2.CARDDEMO.{VSAM[dd][3] if dd in VSAM else dd}.PS").read_bytes()
        r = [b[i : i + n].decode("cp037") for i in range(0, len(b), n)]
    return [("D" + x[k : k + CHUNK]).rstrip() for x in r for k in range(0, len(x), CHUNK)]


def steps(cd):
    """[{name, title, sources: [(PROGRAM-ID, text)], cards, dd: {dd of the program: file}, creates}]"""
    E = []

    def add_test(title, f, dds, data=None, created=()):
        name = f"KC{len(E) + 1:02}"
        s = f(name)
        E.append({"name": name, "title": title, "sources": [[name, s]] if isinstance(s, str) else s, "cards": data or [], "dd": dds, "creates": list(created)})

    def load(dd):
        add_test(f"LOAD {dd}", lambda n: loader(n, dd), {dd: dd}, cards(cd, dd), [dd])

    def content(dd, *a, **k):
        add_test(f"CONTENT {dd}", lambda n: dump_program(n, dd, *a, **k), {dd: dd})

    def application(name, dds, created=(), before=(), after=()):
        add_test(None, lambda n: announcement(n, name), {})
        add_test(name, lambda n: [*before, [name, source(cd, name)], *after], dds, created=created)

    same_names = lambda *x: {d: d for d in x}
    for dd in ("ACCTFILE", "CARDFILE", "XREFFILE", "CUSTFILE", "TCATBALF", "DISCGRP", "TRANTYPE", "TRANCATG", "DALYTRAN", "DATEPARM"):
        load(dd)
    application("CBACT02C", same_names("CARDFILE"))
    application("CBACT03C", same_names("XREFFILE"))
    application("CBCUS01C", same_names("CUSTFILE"))
    application("CBACT01C", same_names("ACCTFILE", "OUTFILE", "ARRYFILE", "VBRCFILE"), ["OUTFILE", "ARRYFILE", "VBRCFILE"], after=[["COBDATFT", COBDATFT]])
    content("OUTFILE", hexadecimal=True)
    content("ARRYFILE", hexadecimal=True)
    add_test("CONTENT VBRCFILE", variable_records, same_names("VBRCFILE"))
    application("CBTRN02C", same_names("DALYTRAN", "TRANFILE", "XREFFILE", "DALYREJS", "ACCTFILE", "TCATBALF"), ["TRANFILE", "DALYREJS"])
    content("TRANFILE", MASKS["TRANFILE"])
    content("DALYREJS", MASKS["DALYREJS"])
    content("ACCTFILE")
    content("TCATBALF", MASKS["TCATBALF"])
    application("CBTRN01C", same_names("DALYTRAN", "CUSTFILE", "XREFFILE", "CARDFILE", "ACCTFILE", "TRANFILE"))
    application("CBACT04C", same_names("TCATBALF", "XREFFILE", "ACCTFILE", "DISCGRP", "TRANSACT"), ["TRANSACT"], before=[["DRIVER", DRIVER]])
    content("TRANSACT", MASKS["TRANSACT"])
    content("ACCTFILE")
    add_test("SORT TRANFILE", sort_program, same_names("TRANFILE", "TRANSEQ"), created=["TRANSEQ"])
    application(
        "CBTRN03C",
        {"TRANFILE": "TRANSEQ", "CARDXREF": "XREFFILE", "TRANTYPE": "TRANTYPE", "TRANCATG": "TRANCATG", "TRANREPT": "TRANREPT", "DATEPARM": "DATEPARM"},
        ["TRANREPT"],
    )
    content("TRANREPT")
    return E


# TRANFILE: processing time, FILLER; TRANSACT: end of the area filled by STRING, times, FILLER
MASKS = {"TRANFILE": [(304, 46)], "DALYREJS": [], "TCATBALF": [], "TRANSACT": [(56, 76), (278, 72)]}


def collection():
    """Public programs taken as they are from repositories under open source licences (real_programs/collection/sources.json), without files or input."""
    E, D = [], HERE / "real_programs" / "collection"
    for x in json.loads((D / "sources.json").read_text(encoding="utf-8")):
        s = (D / f"{x['id']}.cbl").read_text()
        title = f"{x['repository'].split('/')[1]}/{Path(x['path']).name}".upper()[:38]
        for t, L in ((None, None), (title, [[re.search(r"PROGRAM-ID\s*\.\s*[\"']?([\w-]+)", s, re.I)[1], s]])):
            name = f"KD{len(E) + 1:02}"
            E.append({"name": name, "title": t, "sources": L or [[name, announcement(name, title)]], "cards": [], "dd": {}, "creates": []})
    return E


def single_source(e):
    """All the programs of a step in a single file, as SYSIN receives it."""
    if len(e["sources"]) == 1:
        return e["sources"][0][1]
    return "".join(s.rstrip("\n") + f"\n       END PROGRAM {n}.\n" for n, s in e["sources"])


def run_translation(E, repository, tolerate=False):
    """Run the whole chain with the translator in IBM mode, files in EBCDIC; returns the lines displayed.
    tolerate: a program that the translator refuses or stops stays in the job, without an expected value."""
    out = []
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        w = t / "files"
        w.mkdir()
        for e in E:
            d = t / e["name"]
            d.mkdir()
            for n, s in e["sources"]:
                (d / f"{n}.cbl").write_text(s.replace("      *NOTZOS", "             "))
            p = e["sources"][0][0]
            r = subprocess.run(
                [sys.executable, "-m", "cobolean", str(d / f"{p}.cbl"), "--ibm", "COMPAT", "-o", str(d / "py")], capture_output=True, text=True, cwd=repository
            )
            if tolerate and r.returncode == 2:
                out.append("*NO EXPECTED VALUE " + r.stderr.strip().split("\n")[-1].strip())
                print(e["name"], e["title"], out[-1])
                continue
            assert r.returncode == 0, (e["title"], r.stderr)
            if e["cards"]:
                (w / "CARDS").write_bytes("".join(x.ljust(80) for x in e["cards"]).encode("cp037"))
            links = {dd: f for dd, f in e["dd"].items() if dd != f}
            for dd, f in links.items():
                link_name(w, dd, f)
            r = subprocess.run([sys.executable, str(d / "py" / (re.sub(r"\W", "_", p.lower()) + ".py"))], cwd=w, capture_output=True, timeout=100)
            for dd in links:
                unlink_name(w, dd)
            if tolerate and r.stderr.startswith(b"OUT OF MODEL"):
                out.append("*NO EXPECTED VALUE " + r.stderr.decode().split("\n")[0].strip())
                print(e["name"], e["title"], out[-1])
                continue
            assert not r.stderr, (e["title"], r.stderr.decode()[-600:])
            # transactions displayed as they are by CBTRN03C: processing time, and a FILLER never filled
            out += [
                re.sub(r"\d{4}(-\d\d){3}(\.\d\d){2}\.\d{6}|\0", lambda m: "?" * len(m[0]), x).rstrip()
                for x in r.stdout.decode("latin-1").split("\n")
                if x.strip()
            ]
            print(e["name"], e["title"], r.returncode, len(out), flush=True)
    return out


def link_name(w, dd, f):
    if (w / dd).exists():
        (w / dd).rename(w / f"{dd}.kept")
    (w / dd).symlink_to(w / f)


def unlink_name(w, dd):
    (w / dd).unlink()
    if (w / f"{dd}.kept").exists():
        (w / f"{dd}.kept").rename(w / dd)


def main():
    cd = Path(sys.argv[1]).resolve()
    repository = Path(os.environ.get("COBOLEAN", HERE.parent)).resolve()
    assert subprocess.run(["git", "-C", str(cd), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip() == COMMIT
    F = {
        **{k: {"length": v[0], "key": v[1], "key2": v[2]} for k, v in VSAM.items()},
        **{k: {"length": n, "key": None} for k, n in SEQ.items()},
        "VBRCFILE": {"length": 84, "key": None, "variable": True},
    }
    for name, E, f in (("KIT8", steps(cd), F), ("KIT9", collection(), {})):
        L = run_translation(E, repository, name == "KIT9")
        (HERE / "real_programs" / f"{name}.json").write_text(
            json.dumps(
                {"files": f, "steps": [{**{k: v for k, v in e.items() if k != "sources"}, "source": single_source(e)} for e in E]},
                ensure_ascii=False,
                indent=0,
            )
        )
        (HERE / "expected" / f"{name}.txt").write_text("\n".join(L) + "\n")
    for x in ("LICENSE", "NOTICE"):
        shutil.copy(cd / x, HERE / "real_programs" / f"{x}-CardDemo")


if __name__ == "__main__":
    main()

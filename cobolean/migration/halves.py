"""The COBOL texts that let one part of a program be translated while the other stays in COBOL.

Each is a small COBOL program, translated and proved with the rest. It asks the outside with EXEC SQL CALL, and the proof of a
translation holds whatever the outside answers: here, the other part (see `crossing/`)."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from cobolean.migration.reference import keyed_fields

HEAD = """       IDENTIFICATION DIVISION.
       PROGRAM-ID. {name}.
{files}       WORKING-STORAGE SECTION.
           EXEC SQL INCLUDE SQLCA END-EXEC.
       01  COBOLEAN-NAME PIC X(31) VALUE {value}.
       01  COBOLEAN-CODE PIC S9(9) COMP-5 VALUE 0.
       01  COBOLEAN-ENDED PIC 9 VALUE 0.
"""
STUB = """       PROCEDURE DIVISION{using}.
       COBOLEAN-CROSS.
           EXEC SQL CALL COBOLEAN_CALL(:COBOLEAN-NAME,
               :COBOLEAN-ENDED, :COBOLEAN-CODE{given}) END-EXEC.
           MOVE COBOLEAN-CODE TO RETURN-CODE.
           IF COBOLEAN-ENDED = 1 STOP RUN.
{opened}           GOBACK.
"""
HOST = """       PROCEDURE DIVISION.
       COBOLEAN-LOOP.
           EXEC SQL CALL COBOLEAN_NEXT({called},
               :COBOLEAN-NAME, :COBOLEAN-CODE{given}) END-EXEC.
           IF COBOLEAN-NAME = SPACES
               MOVE 0 TO RETURN-CODE
               STOP RUN.
{calls}{opened}           GO TO COBOLEAN-LOOP.
"""
#: the COBOL side when the main program is translated
SERVER = """       IDENTIFICATION DIVISION.
       PROGRAM-ID. COBOLEANHOST.
       PROCEDURE DIVISION.
           CALL 'cobolean_serve'.
           STOP RUN.
"""
MODES = {"input": "INPUT", "output": "OUTPUT", "io": "I-O", "extend": "EXTEND"}


def _record(k: int, about: Mapping[str, Any]) -> list[str]:
    """The record of a file, with its keys."""
    size = about["lrecl"][-1] - 4 * (about["recfm"] == "V")
    varying = ["           RECORD IS VARYING IN SIZE", f"               FROM 1 TO {size} CHARACTERS"] if about["recfm"] == "V" else []
    keys = [about["key"], *about["alternate"]] if about["org"] == "indexed" else []
    return [f"       FD  COBOLEAN-F{k}", *varying, "           .", f"       01  COBOLEAN-R{k}.", *keyed_fields(size, keys, f"COBOLEAN-K{k}")]


def declared(files: Mapping[str, Mapping[str, Any]]) -> tuple[str, str]:
    """The files of the other part. The job gives a program the files that it opens: these are named, and never opened."""
    if not files:
        return "       DATA DIVISION.\n", ""
    selects, records, opened = [], [], ["           IF COBOLEAN-ENDED = 9"]
    for k, about in enumerate(files.values(), 1):
        optional = "OPTIONAL " * about["optional"]
        organization = {"line": "LINE SEQUENTIAL", "indexed": "INDEXED"}.get(about["org"], "SEQUENTIAL")
        selects += [f"           SELECT {optional}COBOLEAN-F{k}", f"               ASSIGN TO {about['assign']}", f"               ORGANIZATION {organization}"]
        if about["org"] == "indexed":
            selects += ["               ACCESS DYNAMIC", f"               RECORD KEY COBOLEAN-K{k}-1"]
            selects += [f"               ALTERNATE RECORD KEY COBOLEAN-K{k}-{n}" for n in range(2, len(about["alternate"]) + 2)]
        selects += ["               ."]
        records += _record(k, about)
        opened += [f"               OPEN {MODES[m]} COBOLEAN-F{k}" for m in about["modes"]]
        opened += [f"               WRITE COBOLEAN-R{k} AFTER 1"] * bool(about["print"])
    opened += ["           END-IF.\n"]
    before = ["       ENVIRONMENT DIVISION.", "       INPUT-OUTPUT SECTION.", "       FILE-CONTROL."]
    return "\n".join([*before, *selects, "       DATA DIVISION.", "       FILE SECTION.", *records, ""]), "\n".join(opened)


def _given(names: Sequence[str]) -> str:
    return "".join(f",\n               :{n}" for n in names)


def stub(name: str, sizes: Sequence[int], files: Mapping[str, Mapping[str, Any]]) -> str:
    """The program that a translated program calls instead of the one that stays in COBOL."""
    areas = [f"COBOLEAN-A{k}" for k in range(1, len(sizes) + 1)]
    fields, opened = declared(files)
    linkage = "".join(f"       01  {a} PIC X({size}).\n" for a, size in zip(areas, sizes, strict=True))
    using = "\n           USING" + "".join(f"\n               {a}" for a in areas) if areas else ""
    head = HEAD.format(name=name, files=fields, value=f"\n               '{name}'")
    return head + ("       LINKAGE SECTION.\n" + linkage if areas else "") + STUB.format(using=using, given=_given(areas), opened=opened)


def host(name: str, called: Mapping[str, Sequence[int]], files: Mapping[str, Mapping[str, Any]]) -> str:
    """The main program of the translated part, when the real one stays in COBOL: it runs what the COBOL calls."""
    fields, opened = declared(files)
    areas = {program: [f"COBOLEAN-A{n}-{k}" for k in range(1, len(sizes) + 1)] for n, (program, sizes) in enumerate(called.items(), 1)}
    storage, calls = "", ""
    for program, sizes in called.items():
        storage += "".join(f"       01  {a} PIC X({size}).\n" for a, size in zip(areas[program], sizes, strict=True))
        using = "".join(f"\n                   {'USING ' * (not k)}{a}" for k, a in enumerate(areas[program]))
        calls += f"           IF COBOLEAN-NAME = '{program}'\n               CALL '{program}'{using}\n               MOVE RETURN-CODE TO COBOLEAN-CODE.\n"
    layout = ",".join(f"\n               '{program} {len(sizes)}'" for program, sizes in called.items())
    text = HOST.format(called=layout, given=_given([a for n in areas.values() for a in n]), calls=calls, opened=opened)
    return HEAD.format(name=name, files=fields, value="SPACES") + storage + text


def in_c(called: Mapping[str, Sequence[int]]) -> str:
    """`calls.c`: what a COBOL program calls instead of a translated one."""
    lines = ['#include "crossing.h"', ""]
    for program, sizes in called.items():
        function = ("_" * program[0].isdigit()) + program.replace("-", "__")
        areas = [f"a{k}" for k in range(len(sizes))]
        lines += [f"int {function}({', '.join(f'void *{a}' for a in areas) or 'void'})", "{"]
        lines += [f"    static const int sizes[] = {{{', '.join(map(str, sizes)) or '0'}}};", ""]
        passed = ", ".join([str(len(sizes)), "sizes", *areas])
        lines += [f'    return cobolean_cross("{program}", {passed});', "}", ""]
    return "\n".join(lines)

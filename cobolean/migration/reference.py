"""The original COBOL, compiled by GnuCOBOL, and its indexed files.

GnuCOBOL keeps an indexed file in a format of its own. Between two steps, files are in the format of the job: records of fixed
size sorted by key. A small COBOL program fills the file of GnuCOBOL before the run, and reads it back after."""

from __future__ import annotations

import shutil
import subprocess
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from cobolean.migration.ledger import MigrationError

FLAGS = ["-x", "-w", "-O2"]
MARK = b"COBOLEAN"  # after the records of a translation whose alternate keys changed: see cobolrt.py
LOADER = """       IDENTIFICATION DIVISION.
       PROGRAM-ID. LOADER.
       ENVIRONMENT DIVISION.
       INPUT-OUTPUT SECTION.
       FILE-CONTROL.
           SELECT F ASSIGN TO FLAT ORGANIZATION SEQUENTIAL.
           SELECT X ASSIGN TO KEYED ORGANIZATION INDEXED
               ACCESS SEQUENTIAL RECORD KEY K-1{others}
               FILE STATUS ST.
       DATA DIVISION.
       FILE SECTION.
       FD  F.
       01  F-REC PIC X({size}).
       FD  X.
       01  X-REC.
{fields}
       WORKING-STORAGE SECTION.
       01  ST PIC XX.
       01  WORK PIC X.
       01  DONE PIC X VALUE 'N'.
       PROCEDURE DIVISION.
           ACCEPT WORK.
           IF WORK = 'L'
               OPEN INPUT F OUTPUT X
               PERFORM UNTIL DONE = 'Y'
                   READ F AT END MOVE 'Y' TO DONE
                   NOT AT END WRITE X-REC FROM F-REC
                       IF ST NOT = '00' AND ST NOT = '02'
                           DISPLAY 'LOAD ' ST
                           STOP RUN RETURNING 9 END-IF
                   END-READ
               END-PERFORM
           ELSE
               OPEN INPUT X OUTPUT F
               IF ST NOT = '00' DISPLAY 'UNLOAD ' ST
                   STOP RUN RETURNING 9 END-IF
               PERFORM UNTIL DONE = 'Y'
                   READ X NEXT AT END MOVE 'Y' TO DONE
                   NOT AT END WRITE F-REC FROM X-REC
                   END-READ
               END-PERFORM
           END-IF.
           CLOSE F X.
           STOP RUN.
"""


def version() -> str:
    """The compiler that gives the reference."""
    done = subprocess.run(["cobc", "--version"], capture_output=True, text=True, check=True)
    return done.stdout.splitlines()[0]


def compiled(output: Path, sources: Sequence[Path], copybooks: Sequence[Path], *flags: str) -> None:
    """One program with those that it calls."""
    include = [x for folder in copybooks for x in ("-I", str(folder.resolve()))]
    command = ["cobc", *FLAGS, *flags, *include, "-o", str(output.resolve()), *(str(s.resolve()) for s in sources)]
    done = subprocess.run(command, capture_output=True, text=True, check=False, cwd=output.parent)
    if done.returncode or not output.exists():
        raise MigrationError(f"GnuCOBOL does not compile {sources[0].name}:\n{done.stderr[:2000]}")


def loader_name(about: Mapping[str, Any]) -> str:
    """The same loader for all the files of the same form."""
    return "-".join(["loader", str(about["lrecl"][0]), *(f"{at}.{size}" for at, size in [about["key"], *about["alternate"]])])


def keyed_fields(size: int, keys: Sequence[Sequence[int]], name: str) -> list[str]:
    """The fields of a record of which only the size and the places of the keys matter."""
    fields, at = [], 0
    for start, length, n in sorted((k[0], k[1], n) for n, k in enumerate(keys, 1)):
        if start < at:
            raise MigrationError(f"keys that share bytes in a file of {size}: the COBOL side cannot be run here")
        fields += [f"           05 FILLER PIC X({start - at})."] * (start > at)
        fields += [f"           05 {name}-{n} PIC X({length})."]
        at = start + length
    return fields + [f"           05 FILLER PIC X({size - at})."] * (size > at)


def loader_source(about: Mapping[str, Any]) -> str:
    """The loader of a file: the size of its records, and the places of its keys."""
    size, keys = about["lrecl"][0], [about["key"], *about["alternate"]]
    others = "".join(f"\n               ALTERNATE RECORD KEY K-{n}" for n in range(2, len(keys) + 1))
    return LOADER.format(others=others, size=size, fields="\n".join(keyed_fields(size, keys, "K")))


def make_loader(folder: Path, about: Mapping[str, Any]) -> None:
    """Compile the loader of a file, once."""
    program = folder / loader_name(about)
    if not program.exists():
        source = program.with_suffix(program.suffix + ".cbl")
        source.write_text(loader_source(about), encoding="ascii")
        compiled(program, [source], [])


def _load(loader: Path, box: Path, work: str) -> None:
    done = subprocess.run([str(loader)], cwd=box, input=work, capture_output=True, text=True, check=False)
    if done.returncode:
        raise MigrationError(f"an indexed file cannot be converted for GnuCOBOL: {done.stdout.strip()} {done.stderr.strip()}")


def fill(loader: Path, records: bytes, target: Path, box: Path) -> None:
    """The records of the job -> an indexed file of GnuCOBOL."""
    if records.endswith(MARK):
        raise MigrationError(f"{target.name}: the order of its equal alternate keys cannot be given to GnuCOBOL")
    box.mkdir()
    (box / "FLAT").write_bytes(records)
    _load(loader, box, "L\n")
    for f in box.glob("KEYED*"):  # each alternate key has its own file
        f.replace(target.parent / (target.name + f.name[len("KEYED") :]))
    shutil.rmtree(box)


def empty(loader: Path, source: Path, box: Path) -> bytes:
    """The opposite of `fill`."""
    box.mkdir()
    for f in source.parent.glob(f"{source.name}*"):
        shutil.copy(f, box / f"KEYED{f.name[len(source.name) :]}")
    _load(loader, box, "U\n")
    records = (box / "FLAT").read_bytes()
    shutil.rmtree(box)
    return records

"""Make the indexed files of GnuCOBOL from records in the order of their key: only a COBOL program can write its format."""

import subprocess
from pathlib import Path

from source_text import InputFile

PROGRAM = """IDENTIFICATION DIVISION.
PROGRAM-ID. LOADER.
ENVIRONMENT DIVISION.
INPUT-OUTPUT SECTION.
FILE-CONTROL.
    SELECT F ASSIGN TO "{flat}" ORGANIZATION SEQUENTIAL.
    SELECT X ASSIGN TO "{indexed}" ORGANIZATION INDEXED ACCESS SEQUENTIAL
        RECORD KEY K0{alternates}.
DATA DIVISION.
FILE SECTION.
FD F.
01 F-REC PIC X({size}).
FD X.
01 X-REC.
{fields}
WORKING-STORAGE SECTION.
01 DONE PIC X VALUE "N".
PROCEDURE DIVISION.
    OPEN INPUT F OUTPUT X.
    PERFORM UNTIL DONE = "Y"
        READ F AT END MOVE "Y" TO DONE
            NOT AT END WRITE X-REC FROM F-REC
        END-READ
    END-PERFORM.
    CLOSE F X.
    STOP RUN.
"""


def source(file: InputFile, flat: str) -> str:
    """Write the program that loads this file from `flat`; the names are those of the disk, seen from where it runs."""
    size, at, fields = sum(f.size for f in file.fields), 0, []
    for start, length, n in sorted((key.start, key.size, n) for n, key in enumerate(file.keys)):
        if start > at:
            fields.append(f"   05 FILLER PIC X({start - at}).")
        fields.append(f"   05 K{n} PIC X({length}).")
        at = start + length
    if size > at:
        fields.append(f"   05 FILLER PIC X({size - at}).")
    others = "".join(f"\n        ALTERNATE RECORD KEY K{n}{' WITH DUPLICATES' * key.duplicates}" for n, key in enumerate(file.keys) if n)
    return PROGRAM.format(flat=flat, indexed=file.name, alternates=others, size=size, fields="\n".join(fields))


def convert(file: InputFile, loader: Path, folder: Path) -> None:
    """Replace the records at the name of the file by the indexed file of GnuCOBOL; `loader` keeps the compiled program."""
    if not loader.exists():
        text = loader.with_suffix(".cob")
        text.write_text(source(file, "loader.flat"), encoding="latin-1")
        subprocess.run(["cobc", "-x", "-free", "-w", "-o", str(loader), str(text)], check=True, capture_output=True, cwd=loader.parent)
    flat = folder / "loader.flat"
    (folder / file.name).replace(flat)
    subprocess.run([str(loader)], cwd=folder, check=True, capture_output=True, timeout=20)
    flat.unlink()

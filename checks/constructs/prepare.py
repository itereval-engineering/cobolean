"""Make a small corpus of the programs of this folder, each for a construct that was once wrong, to try the scripts that need one.

    python3 checks/constructs/prepare.py FOLDER
    CORPUS=FOLDER python3 checks/scan.py          # then difftest.py, prove.py, lean_vs_cobol.py...

The programs compiled by GnuCOBOL go to CHECKS_WORK/bin (checks/scan.py describes the corpus and this variable)."""

import json
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from functools import partial
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from scan import WORK, Row

HERE = Path(__file__).resolve().parent
REPOSITORY = "constructs"


def compile_program(sources: Path, name: str) -> Row | None:
    """Compile a program and describe it as scan.py expects; None if GnuCOBOL refuses it."""
    identifier = (Path(name).stem + "0" * 16)[:16].replace("_", "x")
    r = subprocess.run(["cobc", "-x", "-w", "-o", str(WORK / "bin" / identifier), name], cwd=sources, capture_output=True, text=True)
    if r.returncode:
        print(name, r.stderr[:600])
        return None
    return {"id": identifier, "repo": REPOSITORY, "path": name, "fmt": "fixed", "ok": True}


def main(corpus: Path) -> None:
    """Copy the sources, compile them, and write the lists of the corpus."""
    sources = corpus / "sources" / REPOSITORY
    sources.mkdir(parents=True, exist_ok=True)
    (WORK / "bin").mkdir(parents=True, exist_ok=True)
    programs = sorted(HERE.glob("*.cob"))
    for file in (*programs, *HERE.glob("*.cpy")):
        shutil.copy(file, sources)
    with ThreadPoolExecutor(4) as workers:
        rows = [row for row in workers.map(partial(compile_program, sources), [file.name for file in programs]) if row]
    for name in ("selection.jsonl", "corpus.jsonl", "compiled.jsonl"):
        (corpus / name).write_text("".join(json.dumps(row) + "\n" for row in rows))
    print(f"{len(rows)} programs in {corpus}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(Path(sys.argv[1]).resolve())

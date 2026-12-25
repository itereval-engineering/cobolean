"""Where the text of a copybook is found."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

#: what IBM delivers with Db2 and CICS
SUPPLIED = Path(__file__).resolve().parent / "copybooks"

#: a program may have the name of its copybook; members downloaded from a mainframe have any extension
COPYBOOKS = (("", ".cpy", ".copy"), (".cbl", ".cob"), (".dcl", ".inc", ".txt"))


@lru_cache(maxsize=1024)
def members(folder: Path, changed: int) -> dict[str, Path]:
    """The files of a folder by name in lower case: the names of a mainframe have no case. `changed` renews the answer."""
    return {p.name.lower(): p for p in sorted(folder.iterdir(), reverse=True) if p.is_file()}


def member(folder: Path, name: str) -> Path | None:
    """The file of that name, or the first one that differs only by its case."""
    if (folder / name).is_file():
        return folder / name
    return members(folder, folder.stat().st_mtime_ns).get(name.lower()) if folder.is_dir() else None


def find_copy(name: str, folders: list[Path]) -> Path | None:
    """The copybook in the first folder that has it, else the source of the map of a screen."""
    for ends in COPYBOOKS:
        for folder in [*folders, SUPPLIED]:
            for end in ends:
                if found := member(folder, name + end):
                    return found
    for folder in folders:
        for place in (folder, folder / "bms", folder.parent / "bms"):
            if found := member(place, name + ".bms"):
                return found
    return None

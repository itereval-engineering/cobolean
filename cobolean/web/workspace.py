"""The programs that the interface can open. Nothing here writes in the user's folder."""

import os
import tempfile
from collections.abc import Iterator
from dataclasses import dataclass, field
from pathlib import Path

from cobolean.web import bank

PROGRAMS = {".cbl", ".cob", ".cobol"}
COPYBOOKS = {".cpy", ".copy", ".bms", ".dcl"}
SKIPPED = {"node_modules", "__pycache__", "target", "build", "dist"}
MAX_FILES = 50_000
MAX_SOURCE = 20 * 1024 * 1024
EXAMPLES = Path(__file__).resolve().parent / "examples"


class NotAllowed(Exception):
    """The browser asked for something outside the opened folders."""


def walk(root: Path) -> Iterator[Path]:
    """The files under a folder, without hidden and generated folders."""
    seen = 0
    for folder, folders, files in os.walk(root):
        folders[:] = sorted(d for d in folders if not d.startswith(".") and d not in SKIPPED)
        for name in sorted(files):
            seen += 1
            if seen > MAX_FILES:
                return
            yield Path(folder) / name


def decode(data: bytes) -> tuple[str, str]:
    """The text of a source and its encoding."""
    try:
        return data.decode("utf-8"), "utf-8"
    except UnicodeDecodeError:
        return data.decode("latin-1"), "latin-1"


@dataclass
class Workspace:
    """Four collections: the user's folder, what was dropped on the page, a bank, and small examples."""

    folder: Path | None = None
    copy_folders: list[Path] = field(default_factory=list)
    first: str = ""
    scratch: tempfile.TemporaryDirectory = field(default_factory=lambda: tempfile.TemporaryDirectory(prefix="cobolean-"))

    def __post_init__(self) -> None:
        self.dropped = Path(self.scratch.name) / "dropped"
        self.dropped.mkdir()

    @classmethod
    def open(cls, target: Path | None, copy_folders: list[Path]) -> "Workspace":
        """Open a folder, or the folder of a program."""
        if target is None:
            return cls(None, copy_folders, f"bank/{bank.FIRST}" if bank.BANK.is_dir() else "examples/PAYROLL.cbl")
        target = target.resolve()
        if target.is_file():
            return cls(target.parent, copy_folders, f"folder/{target.name}")
        return cls(target, copy_folders)

    def roots(self) -> dict[str, Path]:
        """The folder of each collection."""
        roots = {"examples": EXAMPLES, "dropped": self.dropped, **({"bank": bank.BANK} if bank.BANK.is_dir() else {})}
        return {"folder": self.folder, **roots} if self.folder else roots

    def allowed(self, collection: str) -> list[Path]:
        """The folders that a program of this collection may read: its own, and those of the command line."""
        root = self.roots().get(collection)
        return [p.resolve() for p in ([root] if root else []) + self.copy_folders]

    def inside(self, path: Path, collection: str) -> bool:
        """A link may lead out of the folder that holds it."""
        real = path.resolve()
        return any(real.is_relative_to(root) for root in self.allowed(collection))

    def path(self, identifier: str) -> Path:
        """The file that an identifier names. It must be inside its collection, even through links."""
        collection, _, relative = identifier.partition("/")
        root = self.roots().get(collection)
        if root is None or not relative or "\0" in relative:
            raise NotAllowed("Unknown file.")
        path = root / relative
        if not path.resolve().is_relative_to(root.resolve()):
            raise NotAllowed("This file is outside the opened folder.")
        if path.suffix.lower() not in PROGRAMS and identifier != self.first:
            raise NotAllowed("This file is not a COBOL program.")
        if not path.is_file():
            raise NotAllowed("This file no longer exists.")
        return path

    def programs(self, collection: str) -> list[dict[str, object]]:
        """The programs of a collection."""
        root = self.roots().get(collection)
        if root is None:
            return []
        return [
            {"id": f"{collection}/{p.relative_to(root).as_posix()}", "path": p.relative_to(root).as_posix(), "size": p.stat().st_size}
            for p in walk(root)
            if p.suffix.lower() in PROGRAMS and p.is_file() and p.resolve().is_relative_to(root.resolve())
        ]

    def copybooks(self, collection: str) -> dict[str, list[Path]]:
        """Folder with copybooks -> its files. The folders given on the command line come first."""
        found: dict[str, list[Path]] = {}
        given = [f for folder in self.copy_folders if folder.is_dir() for f in sorted(folder.iterdir()) if f.is_file()]
        root = self.roots().get(collection)
        for file in [*given, *(f for f in (walk(root) if root else ()) if f.suffix.lower() in COPYBOOKS)]:
            files = found.setdefault(str(file.parent), [])
            if file not in files and self.inside(file, collection):
                files.append(file)
        return found

    def source(self, identifier: str) -> dict[str, object]:
        """The text of a program, for the screen."""
        path = self.path(identifier)
        if path.stat().st_size > MAX_SOURCE:
            raise NotAllowed("This file is too large to be a COBOL source.")
        text, encoding = decode(path.read_bytes())
        return {"id": identifier, "text": text.replace("\r", ""), "encoding": encoding, "name": path.name}

    def drop(self, files: list[tuple[str, bytes]]) -> list[str]:
        """Keep a copy of files dropped on the page, for this session. Returns the programs among them."""
        opened = []
        for name, data in files:
            clean = Path(name.replace("\\", "/")).name
            if not clean or clean.startswith("."):
                continue
            (self.dropped / clean).write_bytes(data)
            if Path(clean).suffix.lower() in PROGRAMS:
                opened.append(f"dropped/{clean}")
        return opened

    def close(self) -> None:
        """Delete the session's own files."""
        self.scratch.cleanup()

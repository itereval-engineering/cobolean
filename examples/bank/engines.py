"""Run one program of the bank the way JCL would, from COBOL compiled by GnuCOBOL or from one of its translations."""

import os
import shutil
import statistics
import subprocess
import sys
import time
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

import records

LANGUAGES = ("python", "java", "rust")
CLOCK = "2022-07-18 09:26:53"  # the programs stamp records with the time, so every run must see the same one
OUTSIDE_THE_MODEL = 77

#: DD name -> (dataset, layout of an indexed file or None for a sequential one)
Files = Mapping[str, tuple[str, str | None]]


@dataclass
class Result:
    """All that a job leaves behind, and how long the program took, start included."""

    program: str
    code: int
    screen: bytes
    error: str
    files: dict[str, bytes | None]
    seconds: float


def _loader_source(layout: str) -> str:
    """GnuCOBOL keeps indexed files in its own format: only a COBOL program can fill them and read them back."""
    size, key, _ = records.LAYOUT[layout]
    alternate = (25, 11) if layout == "XREF" else None
    fields, at = [], 0
    for (offset, length), name in [(key, "K-REC"), *([(alternate, "K-ALT")] if alternate else [])]:
        fields += [f"           05 FILLER PIC X({offset - at})."] if offset > at else []
        fields += [f"           05 {name} PIC X({length})."]
        at = offset + length
    fields += [f"           05 FILLER PIC X({size - at})."] if size > at else []
    template = (Path(__file__).parent / "glue" / "LOADER.txt").read_text(encoding="utf-8")
    second = "\n               ALTERNATE RECORD KEY K-ALT" if alternate else ""
    return template.replace("{ALTERNATE}", second).replace("{SIZE}", str(size)).replace("{FIELDS}", "\n".join(fields))


def _fresh(folder: Path) -> Path:
    shutil.rmtree(folder, ignore_errors=True)
    folder.mkdir(parents=True)
    return folder


def fake_clock() -> Path:
    """The library that freezes time for a process and its children."""
    found = next((p for p in Path("/usr/lib").glob("*/faketime/libfaketime.so.1")), None)
    if not found:
        sys.exit("libfaketime not found: install the package faketime.")
    return found


class Engine:
    """The compiled COBOL, or one translation, with one folder per program."""

    def __init__(self, language: str, folder: Path) -> None:
        self.language, self.folder = language, folder
        kept = {k: v for k, v in os.environ.items() if k in ("PATH", "HOME")}
        self.environment = {**kept, "TZ": "UTC", "LANG": "C.UTF-8", "LD_PRELOAD": str(fake_clock()), "FAKETIME": CLOCK}

    def command(self, program: str) -> list[str]:
        """What to type to run a program."""
        place, name = self.folder / program, program.lower()
        if self.language == "python":
            return [sys.executable, str(place / f"{name}.py")]
        if self.language == "java":
            return ["java", "-cp", str(place / "classes"), name.capitalize()]
        return [str(place / name)]

    def _loader(self, layout: str) -> Path:
        program = self.folder / f"load-{layout}"
        if not program.exists():
            source = self.folder / f"load-{layout}.cbl"
            source.write_text(_loader_source(layout), encoding="utf-8")
            subprocess.run(["cobc", "-x", "-w", "-o", str(program), str(source)], check=True, stderr=subprocess.DEVNULL)
        return program

    def _convert(self, layout: str, action: bytes, box: Path) -> None:
        done = subprocess.run([str(self._loader(layout))], cwd=box, input=action, capture_output=True)
        if done.returncode:
            sys.exit(f"{layout}: {done.stdout.decode()}{done.stderr.decode()}")

    def fill(self, layout: str, flat: Path, target: Path) -> None:
        """Make an indexed file from records sorted by key, which is what the translations use as it is."""
        if self.language != "cobol":
            shutil.copy(flat, target)
            return
        box = _fresh(target.parent.parent / "loader")
        shutil.copy(flat, box / "FLAT")
        self._convert(layout, b"L\n", box)
        for f in box.glob("KEYED*"):  # an alternate key has its own file
            shutil.move(f, target.parent / (target.name + f.name[len("KEYED") :]))

    def empty(self, layout: str, source: Path, flat: Path) -> None:
        """The opposite of fill."""
        if self.language != "cobol":
            flat.write_bytes(records.without_ranks(layout, source.read_bytes()))
            return
        box = _fresh(source.parent.parent / "loader")
        for f in source.parent.glob(f"{source.name}*"):
            shutil.copy(f, box / f"KEYED{f.name[len(source.name) :]}")
        self._convert(layout, b"U\n", box)
        shutil.copy(box / "FLAT", flat)

    def run(self, program: str, state: Path, reads: Files, writes: Files, stdin: bytes = b"", repeat: int = 1) -> Result:
        """Run in a folder that holds only the files of the job. A dataset in both `reads` and `writes` is updated."""
        box, seconds, done = state / "job", [], None
        for _ in range(repeat):
            _fresh(box)
            for name, (dataset, layout) in reads.items():
                if layout:
                    self.fill(layout, state / dataset, box / name)
                else:
                    shutil.copy(state / dataset, box / name)
            start = time.perf_counter()
            done = subprocess.run(self.command(program), cwd=box, input=stdin, capture_output=True, env=self.environment)
            seconds.append(time.perf_counter() - start)
        assert done is not None
        files = {dataset: self._keep(box / name, layout, state / dataset) for name, (dataset, layout) in writes.items()}
        return Result(program, done.returncode, done.stdout, done.stderr.decode("latin-1")[-400:], files, statistics.median(seconds))

    def _keep(self, written: Path, layout: str | None, dataset: Path) -> bytes | None:
        if not written.exists():
            return None
        if layout:
            self.empty(layout, written, dataset)
        else:
            shutil.copy(written, dataset)
        return dataset.read_bytes()


def differences(expected: Result, got: Result) -> list[str]:
    """Empty when the screen, the return code and every file are the same, byte for byte."""
    found = []
    if got.code == OUTSIDE_THE_MODEL:
        found.append(f"stopped, outside the model: {got.error.strip()[-200:]}")
    elif got.code != expected.code:
        found.append(f"return code {got.code} instead of {expected.code}: {got.error.strip()[-200:]}")
    pairs = [("screen", expected.screen, got.screen), *((f, content, got.files.get(f)) for f, content in expected.files.items())]
    for name, a, b in pairs:
        if a != b:
            a, b = a or b"", b or b""
            at = next((i for i, (x, y) in enumerate(zip(a, b, strict=False)) if x != y), min(len(a), len(b)))
            found.append(f"{name}: {len(b)} bytes instead of {len(a)}, first difference at byte {at}")
    return found

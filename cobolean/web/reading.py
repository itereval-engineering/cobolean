"""One program read by the translator, with what the screen needs besides: which files were read, and which line gave which.

This module wraps functions of the translator while it runs, so it belongs in a process of its own (`worker.py`)."""

import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from collections.abc import Callable
from pathlib import Path
from typing import Any

from cobolean import java_writer, library, loading, python_writer, rust_writer, source
from cobolean.experimental import refusal
from cobolean.library import SUPPLIED
from cobolean.parser import Program
from cobolean.source import Tok, Unsupported
from cobolean.targets import TARGETS, Target
from cobolean.web.linemap import FILE_STEP, Trace, add_headers, carry, replace_everywhere, trace_parser

WRITERS = {"python": python_writer.Gen, "java": java_writer.Gen, "rust": rust_writer.Gen}
EXTENSIONS = {"python": ".py", "java": ".java", "rust": ".rs"}


class NotTranslated(Exception):
    """The writer of one language gave up on a program that the others may accept."""


class Reading:
    """The program of a request."""

    def __init__(self, request: dict[str, Any]):
        self.source, self.language = Path(request["source"]), request["target"]
        given = request["options"]
        folders = [Path(p) for p in given.get("copy_folders", [])]
        self.options = loading.ReadOptions(given.get("free"), folders, given.get("ibm"), given.get("quote") or None)
        self.roots = [Path(p).resolve() for p in (*request["roots"], SUPPLIED)]
        self.read: list[Path] = []
        self.contents: list[str] = []
        self.files = [self.source]
        self.watch(Path(request["shown"]))
        self.stay_inside()
        self.number_called_programs()

    def watch(self, shown: Path) -> None:
        """Note each file that is read. `shown` holds the text on screen, read in place of the file on disk."""
        original = source.read

        def read(path: Path, ibm: bool = False) -> str:
            text = original(shown if Path(path) == self.source else path, ibm)
            self.read.append(Path(path))
            self.contents.append(hashlib.sha256(text.encode("utf-8", "surrogatepass")).hexdigest())
            return text

        replace_everywhere("read", original, read)

    def inside(self, path: Path) -> bool:
        """A source may name any file, and a link may lead anywhere: only the opened folders count."""
        real = path.resolve()
        return any(real.is_relative_to(root) for root in self.roots)

    def stay_inside(self) -> None:
        """Copybooks and called programs elsewhere are treated as missing."""
        find, programs = library.find_copy, loading.cobol_files

        def find_copy(name: str, folders: list[Path]) -> Path | None:
            found = find(name, folders)
            return found if found and self.inside(found) else None

        replace_everywhere("find_copy", find, find_copy)
        replace_everywhere("cobol_files", programs, lambda folder: [f for f in programs(folder) if self.inside(f)])

    def covers(self, text: str) -> str:
        """The fingerprint of a verdict: the translation, everything that was read to make it, and the options."""
        options = [self.options.free, self.options.ibm, self.options.quote]
        return hashlib.sha256(json.dumps([self.language, text, self.contents, options]).encode()).hexdigest()

    def number_called_programs(self) -> None:
        """Shift the lines of each called program, to tell them from those of the main one."""
        original = loading.called_programs

        def called_programs(*args: Any) -> Callable[[str], list[Tok] | None]:
            find = original(*args)

            def shifted(name: str) -> list[Tok] | None:
                first = len(self.read)
                tokens = find(name)
                if tokens:
                    self.files.append(self.read[first])
                    for token in tokens:
                        token.line += (len(self.files) - 1) * FILE_STEP
                return tokens

            return shifted

        loading.called_programs = called_programs  # ty: ignore[invalid-assignment]

    def load(self) -> tuple[Program | None, list[Unsupported]]:
        """The program, or why it is refused."""
        return loading.load(self.source, self.options)

    def target(self, program: Program, output: Path) -> Target:
        """The translator's own object for the language."""
        return TARGETS[self.language](program, self.source, output)

    def writer(self, program: Program) -> Any:
        """The object that writes the program."""
        kind = WRITERS[self.language]
        return kind(program, self.target(program, Path()).name) if self.language == "java" else kind(program)  # ty: ignore[too-many-positional-arguments, missing-argument]

    def file_name(self, program: Program) -> str:
        """The name to show. In Rust the real one is always `main.rs`."""
        return self.target(program, Path()).name + EXTENSIONS[self.language]

    def written(self, target: Target) -> str:
        """The text that the proof is about."""
        name = "src/main.rs" if self.language == "rust" else self.file_name(target.program)
        return (target.output / name).read_text(encoding="utf-8")

    def translate(self, program: Program) -> tuple[str, list[int]]:
        """The text, exactly as the command writes it, and the COBOL line of each of its lines."""
        if reason := refusal(program, self.language):
            raise NotTranslated(reason)
        try:
            text = self.writer(program).program(self.source.name)
        except (Exception, SystemExit) as error:
            raise NotTranslated(f"{type(error).__name__}: {error}") from error
        lines = self.lines(text)
        if self.language != "rust":
            return text, lines
        final = rust_layout(text)
        return final, carry(text, final, lines) if lines else []

    def lines(self, text: str) -> list[int]:
        """Translate a second time to learn where each line comes from. Empty unless the text is the same."""
        known = list(self.read), list(self.files), list(self.contents)
        try:
            del self.files[1:]
            named = trace_parser()
            program, refused = self.load()
            if refused or program is None:
                return []
            writer = self.writer(program)
            trace = Trace(type(writer))
            if writer.program(self.source.name) != text:
                return []
            paragraphs = {name: named[name] for name, _, _ in program.paras if name in named}
            return add_headers(text, trace.map(text), self.language, writer, paragraphs)
        except (Exception, SystemExit) as error:
            print(f"line map: {type(error).__name__}: {error}", file=sys.stderr)
            return []
        finally:
            self.read, self.files, self.contents = known

    @staticmethod
    def outside(text: str) -> list[str]:
        """The systems that the program needs to run."""
        systems = {"SQL": "SQL", "CICS": "CICS", "SCREEN": "a terminal"}
        return [name for system, name in systems.items() if any(f'{start}"{system}' in text for start in ("exchange(", "exchange(b"))]


def rust_layout(text: str) -> str:
    """The proof is about the text after rustfmt, so this is the one to show. The options are those of `RustTarget.write`."""
    if not shutil.which("rustfmt"):
        return text
    with tempfile.TemporaryDirectory() as folder:
        file = Path(folder) / "main.rs"
        file.write_text(text, encoding="utf-8", newline="\n")
        subprocess.run(["rustfmt", "--edition", "2021", "--config", "max_width=120", str(file)], check=False, stderr=subprocess.DEVNULL)
        return file.read_text(encoding="utf-8")

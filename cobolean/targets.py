"""The languages Cobolean writes: how to write a program, compile it, and read it back for the proof."""

import contextlib
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path, PurePath

from cobolean import java_writer, paths, python_reader, python_writer, rust_writer
from cobolean.parser import Program
from cobolean.proving import NAMESPACE, ProofError

#: javac and java print a line for each of these variables
JAVA_ENVIRONMENT = {k: v for k, v in os.environ.items() if k not in ("JAVA_TOOL_OPTIONS", "_JAVA_OPTIONS")}

#: Windows wants an extension
EXECUTABLE = ".exe" if os.name == "nt" else ""


def quoted(path: PurePath) -> str:
    """A path to paste in a terminal: a space in it needs quotes."""
    return f'"{path}"' if " " in str(path) else str(path)


class TargetError(Exception):
    """The program is not written, for a reason the user can act on."""


#: in the proofs of every language: the same folder can receive another translation of the program
LEAN_MARK = ".Check\nset_option maxRecDepth"


@dataclass
class Target:
    """One translation: the program, the name of its source, and the folder that receives the result."""

    program: Program
    source: Path
    output: Path

    proof = "Proof"  # the Lean library that proves the translation
    side = "py"  # the name of the translated program in Lean
    needs = ""  # the command without which nothing can be written
    needs_to_prove = ""  # the command that reads the program back
    toolchain = ""  # what to install to have them

    @property
    def name(self) -> str:
        """The name of the file to write, without its extension."""
        raise NotImplementedError

    @property
    def lean_file(self) -> Path:
        """The proof goes beside the program, so that anyone can check it again."""
        return self.output / f"{self.name}.lean"

    def owned(self) -> Sequence[tuple[str, str]]:
        """The files to write, each with a text that only Cobolean puts there."""
        raise NotImplementedError

    def check_free(self) -> None:
        """Never overwrite a file that Cobolean did not write."""
        for name, mark in self.owned():
            file = self.output / name
            if file.exists() and mark not in file.read_text(encoding="utf-8", errors="replace"):
                raise TargetError(f"{file} exists and does not come from Cobolean: nothing is written. Choose another folder with -o.")

    def write(self) -> list[str]:
        """Write the program and its library. Returns what to tell the user."""
        raise NotImplementedError

    def read_back(self) -> str:
        """The Lean term of the program, read from the text just written: the proof is about that text."""
        raise NotImplementedError


class PythonTarget(Target):
    """Python 3.10 or later, with no dependency."""

    @property
    def name(self) -> str:
        """Never the name of a module of Python or of the library, which this file would hide."""
        name = re.sub(r"\W", "_", self.source.stem.lower())
        return f"{name}_cobol" if name in sys.stdlib_module_names or name in ("answers", "cobolrt", "region", "terminal") else name

    def owned(self) -> Sequence[tuple[str, str]]:
        return (
            (f"{self.name}.py", "from cobolrt import *"),
            ("cobolrt.py", "Python programs translated from COBOL"),
            (f"{self.name}.lean", LEAN_MARK),
        )

    def write(self) -> list[str]:
        text = python_writer.generate(self.program, self.source.name)
        try:
            compile(text, self.name, "exec")
        except (SyntaxError, RecursionError, MemoryError) as error:
            raise TargetError(
                f"nothing is written: Python cannot run statements nested this deep ({error}). Use --target java, or move the inner ones to a paragraph."
            ) from error
        file = self.output / f"{self.name}.py"
        file.write_text(text, encoding="utf-8", newline="\n")
        shutil.copy(paths.PYTHON_RUNTIME / "cobolrt.py", self.output)
        messages = [f"Written: {file}"]
        if 'exchange("SCREEN ' in text:
            shutil.copy(paths.PYTHON_RUNTIME / "terminal.py", self.output)
            messages.append("This program shows full screens: terminal.py, beside it, drives the terminal.")
        if re.search(r'exchange\((?!"SCREEN |"FILE DETAILS")', text):
            for name in ("region.py", "answers.py"):
                shutil.copy(paths.PYTHON_RUNTIME / name, self.output)
            messages.append("This program uses EXEC SQL, EXEC CICS or FUNCTION RANDOM: region.py, beside it, explains how to run it without a mainframe.")
        return messages

    def read_back(self) -> str:
        return python_reader.Reader((self.output / f"{self.name}.py").read_text(encoding="utf-8")).program(NAMESPACE)


class JavaTarget(Target):
    """Java 21, with the library as source files."""

    proof = "JavaProof"
    side = "java"
    needs = needs_to_prove = "javac"
    toolchain = "a Java 21 JDK"

    @property
    def name(self) -> str:
        """The name of a class, never one of the library: PAY-ROLL gives PayRoll, TEXTS gives TextsProgram."""
        name = "".join(x[:1].upper() + x[1:].lower() for x in re.split(r"\W|_", self.source.stem) if x)
        name = name if name[:1].isalpha() else f"P{name}"
        return f"{name}Program" if name in java_writer.CLASSES else name

    def owned(self) -> Sequence[tuple[str, str]]:
        return (f"{self.name}.java", "import cobol.*;"), (f"{self.name}.lean", LEAN_MARK), ("cobol/Storage.java", "package cobol;")

    def write(self) -> list[str]:
        file, classes = self.output / f"{self.name}.java", self.output / "classes"
        file.write_text(java_writer.Gen(self.program, self.name).program(self.source.name), encoding="utf-8", newline="\n")
        shutil.copytree(paths.JAVA_RUNTIME / "cobol", self.output / "cobol", dirs_exist_ok=True)
        shutil.copytree(_java_library(), classes, dirs_exist_ok=True)
        # an empty source path: javac would compile the library again
        result = _run_java(["javac", "-nowarn", "-encoding", "UTF-8", "-sourcepath", "", "-cp", str(classes), "-d", str(classes), str(file)])
        if "code too large" in result.stderr:
            raise TargetError("A loop of this program is larger than a Java method may be (64 KB), and cannot be cut.")
        if result.returncode:
            raise TargetError(f"javac refuses the program:\n{result.stderr[:3000]}")
        return [f"Written: {file}", f"To run it: java -cp {quoted(classes)} {self.name}"]

    def read_back(self) -> str:
        source = paths.READERS / "Java2Lean.java"
        classes = _cache("java2lean", source)
        if not (classes / "Java2Lean.class").exists():
            _run_java(["javac", "-encoding", "UTF-8", "-d", str(classes), str(source)]).check_returncode()
        file = self.output / f"{self.name}.java"
        result = _run_java(
            ["java", "-Dstdout.encoding=UTF-8", "-XX:TieredStopAtLevel=1", "-Xss64m", "-cp", str(classes), "Java2Lean", str(file), str(self.output)]
        )
        if result.returncode:
            raise ProofError(f"the Java program could not be read back:\n{result.stderr[:3000]}")
        return result.stdout


class RustTarget(Target):
    """Rust 2021. The program is a Cargo project, because rustc must give their types to the expressions."""

    proof = "RustProof"
    side = "rust"
    needs_to_prove = "cargo"
    toolchain = "Rust, with cargo (https://rustup.rs)"

    @property
    def name(self) -> str:
        """The name of the file; Cargo asks for a letter first."""
        name = re.sub(r"\W", "_", self.source.stem.lower())
        return name if name[:1].isalpha() else f"p{name}"

    def owned(self) -> Sequence[tuple[str, str]]:
        return (
            ("src/main.rs", "use cobol::*;"),
            ("Cargo.toml", "cobol = { path = "),
            (f"{self.name}.lean", LEAN_MARK),
            ("cobol/Cargo.toml", 'name = "cobol"'),
        )

    def write(self) -> list[str]:
        (self.output / "src").mkdir(exist_ok=True)
        file = self.output / "src" / "main.rs"
        file.write_text(rust_writer.generate(self.program, self.source.name), encoding="utf-8", newline="\n")
        format_rust(file)
        for place, library_file in rust_library().items():
            (self.output / place).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(library_file, self.output / place)
        (self.output / "Cargo.toml").write_text(rust_manifest(self.name), encoding="utf-8", newline="\n")
        if not shutil.which("cargo"):
            return [f"Written: {file}", "Cargo is not installed: the program is not compiled."]
        result = subprocess.run(["cargo", "build", "--release", "--quiet"], cwd=self.output, capture_output=True, text=True, encoding="utf-8")
        if result.returncode:
            refused = f"could not compile `{self.name}`" in result.stderr
            reason = "rustc refuses the program" if refused else "cargo could not build the library (the first build downloads its dependencies from crates.io)"
            raise TargetError(f"{reason}:\n{result.stderr[:3000]}")
        return [f"Written: {file}", f"To run it: {quoted(self.output / 'target' / 'release' / f'{self.name}{EXECUTABLE}')}"]

    def read_back(self) -> str:
        return read_rust(self.output / "src" / "main.rs")


def rust_library() -> dict[str, Path]:
    """Place -> file. The library goes beside the program, so that the folder still compiles on another machine."""
    library = Path(os.environ.get("COBOLEAN_RUST_RUNTIME") or paths.RUST_RUNTIME)
    files = [library / "Cargo.toml", library / "Cargo.lock", *sorted(f for f in (library / "src").rglob("*") if f.is_file())]
    return {f"cobol/{f.relative_to(library).as_posix()}": f for f in files}


def rust_manifest(name: str) -> str:
    """The Cargo.toml of a translated program."""
    return (
        f'[package]\nname = "{name}"\nversion = "0.1.0"\nedition = "2021"\n\n[dependencies]\ncobol = {{ path = "cobol" }}\n\n'
        "# Cargo ignores the profile of a library: an overflow must stop the program\n[profile.release]\noverflow-checks = true\n"
    )


TARGETS: dict[str, type[Target]] = {"python": PythonTarget, "java": JavaTarget, "rust": RustTarget}


def _run_java(command: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(command, capture_output=True, text=True, encoding="utf-8", env=JAVA_ENVIRONMENT)


def _java_library() -> Path:
    """The classes of the library, compiled once for all the programs: javac takes longer on it than on most of them."""
    sources = sorted((paths.JAVA_RUNTIME / "cobol").glob("*.java"))
    folder = _cache("java-library", *sources)
    if not (folder / "classes").exists():
        with tempfile.TemporaryDirectory(dir=folder) as work:
            # the classes must run on any Java from 21, whatever the JDK that fills the cache
            _run_java(["javac", "-nowarn", "--release", "21", "-encoding", "UTF-8", "-d", f"{work}/classes", *map(str, sources)]).check_returncode()
            with contextlib.suppress(OSError):  # another translation has just finished the same work
                Path(work, "classes").rename(folder / "classes")
    return folder / "classes"


def _cache(name: str, *sources: Path) -> Path:
    """A folder for what is compiled once, which changes when its sources do."""
    key = hashlib.sha256(b"".join(f.read_bytes() for f in sources)).hexdigest()[:12]
    folder = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache")) / "cobolean" / f"{name}-{key}"
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def format_rust(file: Path) -> None:
    """Done before reading the file back, because the proof is about the final text."""
    if shutil.which("rustfmt"):
        subprocess.run(["rustfmt", "--edition", "2021", "--config", "max_width=120", str(file)], check=False, stderr=subprocess.DEVNULL)


def read_rust(file: Path) -> str:
    """The Lean term of a Rust file. Whatever the reader does not know is an error, never skipped."""
    source = paths.READERS / "rust2lean"
    target = _cache("rust2lean", *sorted(source.glob("src/*.rs")), source / "Cargo.lock")
    reader = target / "release" / f"rust2lean{EXECUTABLE}"
    if not reader.exists():
        subprocess.run(["cargo", "build", "--release", "--quiet", "--locked", "--target-dir", str(target)], cwd=source, check=True)
    result = subprocess.run([str(reader), str(file)], capture_output=True, text=True, encoding="utf-8")
    if result.returncode:
        raise ProofError(f"the Rust program could not be read back: {result.stderr.strip()}")
    return result.stdout

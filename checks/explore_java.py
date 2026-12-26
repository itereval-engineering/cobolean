"""Run the Java translations against GnuCOBOL, on the inputs that explore.py kept.

    CPU_SECONDS=3 CORPUS=FOLDER python3 checks/explore_java.py            # the programs that scan.py accepts
    CPU_SECONDS=3 CORPUS=FOLDER python3 checks/explore_java.py ID...      # the programs whose id starts so

Run explore.py without an id first: it writes FOLDER/explore.json. `java` and `javac` 21 must be in the PATH. One second of CPU
is too short for the Java machine when several run at once: runs would be cut, and counted as endless.
The branches are those of the Python translation, but both come from the same tree, so the same inputs reach them."""

import os
import shutil
import sys
import traceback
from pathlib import Path

import difftest
import explore
import scan
from sandbox import Outcome
from scan import Row
from source_inputs import Inputs

from cobolean import java_writer, targets
from cobolean.parser import parse
from cobolean.paths import JAVA_RUNTIME
from cobolean.source import Unsupported

SOURCES, CLASSES = difftest.S / "java", difftest.S / "classes"
TOGETHER = 40  # programs for one javac, which takes longer to start than to compile one
#: a small machine: the sandbox gives 2 GB of addresses
JAVA = "java -Xshare:auto -XX:ActiveProcessorCount=1 -XX:-UsePerfData -XX:TieredStopAtLevel=1 -XX:+UseSerialGC -Xmx256m -Xss16m -XX:ReservedCodeCacheSize=32m -XX:CompressedClassSpaceSize=64m".split()
REAL_WAITS = (("FAKETIME_DONT_FAKE_MONOTONIC", "1"), ("DONT_FAKE_MONOTONIC", "1"))  # the machine measures its own pauses


class JavaSubject(explore.Subject):
    """A program whose translation to judge is the one in Java."""

    def _translated(self, program: Path, inputs: Inputs, *extra: tuple[str, str]) -> Outcome:
        return self.run([*JAVA, "-cp", str(CLASSES), class_name(self.row)], inputs, (*REAL_WAITS, *extra))


def class_name(row: Row) -> str:
    return f"P{row['id']}"


def write(row: Row) -> str | None:
    """Translate a program; None when it is refused."""
    try:
        program = parse(scan.load(row), scan.finder(row, {}))
    except Unsupported:
        return None
    if program.issues or not program.paras:
        return None
    name = class_name(row)
    (SOURCES / f"{name}.java").write_text(java_writer.Gen(program, name).program(row["path"]), encoding="utf-8", newline="\n")
    return name


def javac(names: list[str]) -> str:
    """Compile programs together. Returns the messages when one is refused."""
    files = [str(SOURCES / f"{name}.java") for name in names]
    command = ["javac", "-nowarn", "-encoding", "UTF-8", "-sourcepath", "", "-cp", str(CLASSES), "-d", str(CLASSES), *files]
    result = targets._run_java(command)
    return result.stderr if result.returncode else ""


def compile_all(names: list[str]) -> list[str]:
    """Compile a group, then each program alone if one of them stops the others. Returns what is wrong."""
    if not javac(names):
        return []
    return [f"{name}: {problem[:300]}" for name in names if (problem := javac([name]))]


def one(row: Row) -> tuple[str, list[difftest.Verdict] | None]:
    """Judge a program on each input; None when it is refused, or was not explored."""
    kept = explore.found().get(row["id"], {"kept": []})["kept"]
    if not kept or not (CLASSES / f"{class_name(row)}.class").exists():
        return row["id"], None
    try:
        subject = JavaSubject(row)
    except Unsupported:
        return row["id"], None
    except Exception:
        return row["id"], [("tool error", traceback.format_exc()[-300:])]
    try:
        return row["id"], [subject.judge(explore.from_text(inputs)) for inputs in kept]
    finally:
        subject.marked.unlink(missing_ok=True)


def main() -> None:
    """Translate and compile the selection, then compare its runs."""
    rows = scan.selection(sys.argv[1:], suffix="")
    difftest.prepare_work()
    for folder in (SOURCES, CLASSES):
        shutil.rmtree(folder, ignore_errors=True)
        folder.mkdir()
    targets._run_java(["javac", "-nowarn", "-encoding", "UTF-8", "-d", str(CLASSES), *map(str, (JAVA_RUNTIME / "cobol").glob("*.java"))]).check_returncode()
    with scan.pool(os.cpu_count() or 4) as workers:
        names = [name for name in workers.map(write, rows, chunksize=4) if name]
        groups = [names[i : i + TOGETHER] for i in range(0, len(names), TOGETHER)]
        refused = [problem for problems in workers.imap_unordered(compile_all, groups) for problem in problems]
        print(f"{len(names)} programs written, refused by javac: {len(refused)}", *refused[:5], sep="\n", flush=True)
        results = {i: verdicts for i, verdicts in workers.imap_unordered(one, rows) if verdicts}
    difftest.report(results)


if __name__ == "__main__":
    main()

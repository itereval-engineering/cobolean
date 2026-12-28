"""Translate a JCL job: the COBOL programs that it runs, and a Python script that runs its steps in order.

    cobolean-job JOB.jcl -o FOLDER --programs COBOL [--procs PROCLIB] [--ibm COMPAT] [--target java] [--prove]
    cobolean-job FOLDER --survey survey.csv --procs PROCLIB    # which jobs can be read, and what blocks the others

Then `python3 FOLDER/job.py --data DATA` runs the job on the data sets of DATA. If a statement is not supported, nothing is
written: the refusal gives the line and the cause (exit code 2)."""

from __future__ import annotations

import argparse
import csv
import json
import shutil
import sys
import tempfile
from pathlib import Path

from cobolean import paths, proving
from cobolean.cli import REFUSED, UNPROVED
from cobolean.experimental import notices
from cobolean.installed import installed
from cobolean.jcl import lean_writer, reader, script_reader, script_writer
from cobolean.jcl.model import Job, Refused
from cobolean.jcl.programs import Ready, Shelf, gather
from cobolean.loading import ReadOptions
from cobolean.targets import TARGETS, Target, TargetError

JOBS = {".jcl", ".jcls", ".job"}


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="cobolean-job", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("source", type=Path, help="a job, or a folder with --survey")
    parser.add_argument("-o", "--output", type=Path, default=Path("job"), help="folder that receives the script and the programs")
    parser.add_argument("--programs", type=Path, action="append", default=[], help="folder of COBOL programs (repeatable)")
    parser.add_argument("--procs", type=Path, action="append", default=[], help="folder of procedures, INCLUDE and control statements (repeatable)")
    parser.add_argument("--symbol", action="append", default=[], metavar="NAME=VALUE", help="a symbol of the system, such as SYSUID")
    parser.add_argument(
        "--assume-done", action="append", default=[], type=str.upper, metavar="NAME", help="do not run this program, step or procedure: take it as done"
    )
    parser.add_argument("-I", "--copybooks", type=Path, action="append", default=[], help="folder of COPY files (repeatable)")
    parser.add_argument("--target", type=str.lower, choices=sorted(TARGETS), default="python", help="language of the programs")
    parser.add_argument("--ibm", type=str.upper, choices=["COMPAT", "EXTEND"], help="IBM Enterprise COBOL and EBCDIC files, with this value of ARITH")
    parser.add_argument("--quote", choices=["double", "single"], help="what QUOTE stands for in the COBOL programs")
    parser.add_argument("--survey", type=Path, help="write a CSV table about a folder of jobs, without translating")
    parser.add_argument("--prove", action="store_true", help="have Lean 4 check the script and every program")
    return parser


def _symbols(given: list[str], parser: argparse.ArgumentParser) -> dict[str, str]:
    if wrong := [x for x in given if "=" not in x]:
        parser.error(f"--symbol {wrong[0]}: NAME=VALUE is expected")
    return {name.upper(): value for name, _, value in (x.partition("=") for x in given)}


def _command(target: Target, folder: str) -> list[str]:
    """How the script starts the program, from its own folder."""
    here = f"{{here}}/programs/{folder}"
    if target.proof == "JavaProof":
        return ["java", "-cp", f"{here}/classes", target.name]
    if target.proof == "RustProof":
        return [f"{here}/target/release/{target.name}"]
    return ["{python}", f"{here}/{target.name}.py"]


def _write_programs(ready: list[Ready], args: argparse.Namespace, output: Path) -> list[Target]:
    targets, table = [], []
    for r in ready:
        folder = output / "programs" / r.folder
        target = TARGETS[args.target](r.program, Path(f"{r.name}.cbl"), folder)
        target.check_free()
        folder.mkdir(parents=True, exist_ok=True)
        target.write()
        print(f"Written: {folder}")
        for notice in notices(r.program, args.target):
            print(notice, file=sys.stderr)
        targets.append(target)
        table.append({"name": r.name, "parm": r.parm, "command": _command(target, r.folder), "files": r.files, "under_tso": r.under_tso})
    (output / "programs.json").write_text(json.dumps(table, indent=1) + "\n", encoding="utf-8")
    return targets


def _write_script(job: Job, args: argparse.Namespace, output: Path) -> str:
    text = script_writer.Writer(job).text(args.source.name.replace('"', "_").replace("\\", "_"), bool(args.ibm))
    compile(text, "job.py", "exec")
    (output / "job.py").write_text(text, encoding="utf-8", newline="\n")
    shutil.copytree(paths.PYTHON_RUNTIME / "jobrt", output / "jobrt", dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__"))
    print(f"Written: {output / 'job.py'}")
    return text


def _prove(job: Job, targets: list[Target], output: Path, ibm: bool) -> int:
    """The script first, then each program."""
    worst = 0
    lean = output / "job.lean"
    script = output / "job.py"
    checks = [
        (lean, "JobProof", "the steps of the job", lambda: lean_writer.statement(job, script_reader.script(script.read_text(encoding="utf-8"), job.name, ibm)))
    ]
    for t in targets:
        checks.append((t.lean_file, t.proof, t.source.stem, lambda t=t: proving.statement(t.program, t.read_back(), t.proof, t.side)))
    for file, proof, what, statement in checks:
        try:
            file.write_text(statement(), encoding="utf-8", newline="\n")
            proving.check(file, proof)
            print(f"Proved by Lean: {what}")
        except (proving.ProofError, script_reader.Bad) as error:
            print(f"{error}\nPROOF REFUSED: {what}", file=sys.stderr)
            worst = 1
        except proving.ProofUnavailable as error:
            print(f"{error}\nNOT PROVED: {what}. Lean could not compile the model.", file=sys.stderr)
            worst = worst or UNPROVED
    return worst


def _survey(args: argparse.Namespace, symbols: dict[str, str]) -> int:
    """One line per job: its steps, its programs, and every reason to refuse it."""
    rows, accepted = [], 0
    for f in sorted(p for p in args.source.rglob("*") if p.is_file() and p.suffix.lower() in JOBS):
        for job, refusals in reader.read_all(f, args.procs, symbols, args.assume_done):
            accepted += job is not None
            programs = sorted({s.program for s in job.steps() if s.kind == "cobol"}) if job else []
            rows.append([f.relative_to(args.source), "yes" if job else "no", " ".join(programs), " | ".join(map(str, refusals))])
    with args.survey.open("w", encoding="utf-8", newline="") as h:
        csv.writer(h).writerows([["job", "accepted", "COBOL programs", "refusals"], *rows])
    print(f"{accepted} of {len(rows)} jobs can be read. The COBOL programs are not checked. See {args.survey}")
    return 0


def _refused(issues: list[Refused]) -> int:
    print("Refused, nothing is written:\n  " + "\n  ".join(map(str, issues)), file=sys.stderr)
    return REFUSED


def main() -> int:
    """Entry point. Same exit codes as `cobolean`."""
    parser = _parser()
    args = parser.parse_args()
    if not args.source.exists():
        parser.error(f"{args.source} does not exist")
    if bool(args.survey) != args.source.is_dir():
        parser.error("--survey needs a folder, and a folder needs --survey")
    symbols = _symbols(args.symbol, parser)
    if args.survey:
        return _survey(args, symbols)
    target = TARGETS[args.target]
    for command in ("lake" if args.prove else "", target.needs, target.needs_to_prove if args.prove else ""):
        if command and not installed(command):
            parser.error(f"{command} is not found")
    found = reader.read_all(args.source, args.procs, symbols, args.assume_done)
    if issues := [i for _, refusals in found for i in refusals]:
        return _refused(issues)
    jobs = [job for job, _ in found if job]
    with tempfile.TemporaryDirectory() as work:
        folders = [args.source.parent, *args.programs]
        options = ReadOptions(None, args.copybooks, args.ibm, args.quote)
        gathered = []
        for k, job in enumerate(jobs):
            shelf = Shelf(folders, options)
            Path(work, str(k)).mkdir()
            shelf.add(job, Path(work, str(k)))
            gathered.append(gather(job, shelf))
        if issues := [i for _, refusals in gathered for i in refusals]:
            return _refused(issues)
        outputs = [args.output] if len(jobs) == 1 else [args.output / name for name in _names(jobs)]
        return max(_translate(job, ready, args, output) for job, (ready, _), output in zip(jobs, gathered, outputs, strict=True))


def _names(jobs: list[Job]) -> list[str]:
    """A folder for each job of the file. Two jobs can have the same name."""
    names = [j.name for j in jobs]
    return [f"{n}-{names[:k].count(n) + 1}" if names[:k].count(n) else n for k, n in enumerate(names)]


def _translate(job: Job, ready: list[Ready], args: argparse.Namespace, output: Path) -> int:
    script = output / "job.py"
    if script.exists() and "from jobrt import *" not in script.read_text(encoding="utf-8", errors="replace"):
        print(f"{script} exists and does not come from Cobolean: nothing is written. Choose another folder with -o.", file=sys.stderr)
        return REFUSED
    try:
        output.mkdir(parents=True, exist_ok=True)
        targets = _write_programs(ready, args, output)
        _write_script(job, args, output)
    except (TargetError, OSError) as error:
        print(error, file=sys.stderr)
        return REFUSED
    for notice in job.notices:
        print(f"Note: {notice}", file=sys.stderr)
    return _prove(job, targets, output, bool(args.ibm)) if args.prove else 0


if __name__ == "__main__":
    sys.exit(main())

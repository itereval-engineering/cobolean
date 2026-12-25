"""Translate a COBOL program to Python, Java or Rust and, with --prove, have Lean check the equivalence.

    cobolean PROG.cbl [-o FOLDER] [--target java] [-I COPYBOOKS ...] [--ibm COMPAT|EXTEND] [--prove]
    cobolean FOLDER --survey survey.csv        # which programs of a folder can be translated, and what blocks the others

Programs reached by CALL are looked for in the folder of the source. A CALL to a program that is not found is translated
as GnuCOBOL behaves when the module is missing. If a statement is not modelled, nothing is written: the refusal gives the
line, the cause and what to do about it (exit code 2).

EXEC SQL, EXEC CICS, full screens and --target rust are experimental.
"""

import argparse
import sys
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

from cobolean import proving
from cobolean.compiler_profile import CompilerProfile
from cobolean.experimental import notices, refusal
from cobolean.installed import installed
from cobolean.loading import ReadOptions, load
from cobolean.refusals import explain
from cobolean.survey import survey
from cobolean.targets import TARGETS, Target, TargetError

REFUSED = 2
UNPROVED = 3


def _version() -> str:
    """The version to quote in a bug report."""
    try:
        return version("cobolean")
    except PackageNotFoundError:
        return "(not installed)"


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="cobolean", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--version", action="version", version=f"%(prog)s {_version()}")
    parser.add_argument("source", type=Path, help="a program, or a folder with --survey")
    parser.add_argument("-o", "--output", type=Path, default=Path("."), help="folder that receives the program")
    parser.add_argument("-I", "--copybooks", type=Path, action="append", default=[], help="folder of COPY files (repeatable)")
    parser.add_argument("--target", type=str.lower, choices=sorted(TARGETS), default="python", help="language to write (default: python)")
    form = parser.add_mutually_exclusive_group()
    form.add_argument("--free", action="store_const", const=True, help="free format; otherwise the format is recognised")
    form.add_argument("--fixed", dest="free", action="store_const", const=False, help="fixed format, columns 7 to 72")
    parser.add_argument("--ibm", type=str.upper, choices=["COMPAT", "EXTEND"], help="IBM Enterprise COBOL, with this value of the ARITH option")
    parser.add_argument("--quote", choices=["double", "single"], help="what QUOTE stands for: option QUOTE or APOST of the IBM compiler")
    parser.add_argument("--profile", type=Path, help="report of the IBM test kit: refuse what that compiler does not confirm")
    parser.add_argument("--survey", type=Path, help="write a CSV table about a whole folder, without translating")
    parser.add_argument("--prove", action="store_true", help="have Lean 4 check the equivalence")
    return parser


def _read_options(parser: argparse.ArgumentParser, args: argparse.Namespace) -> ReadOptions:
    if not args.source.exists():
        parser.error(f"{args.source} does not exist")
    if bool(args.survey) != args.source.is_dir():
        parser.error("--survey needs a folder, and a folder needs --survey")
    if args.prove and not installed("lake"):
        parser.error("--prove needs Lean 4 (https://lean-lang.org/install). The translation alone does not.")
    target = TARGETS[args.target]
    for command in (target.needs, target.needs_to_prove if args.prove else ""):
        if command and not args.survey and not installed(command):
            parser.error(f"--target {args.target} needs {target.toolchain}: {command} is not found")
    try:
        profile = CompilerProfile.read(args.profile) if args.profile else None
    except (OSError, ValueError, KeyError) as error:
        parser.error(f"{args.profile} is not a report of the test kit ({error})")
    if profile and profile.arith != args.ibm:
        parser.error(f"this profile was measured with ARITH({profile.arith}): add --ibm {profile.arith}")
    return ReadOptions(args.free, args.copybooks, args.ibm, args.quote, profile)


def _prove(target: Target) -> int:
    try:
        target.lean_file.write_text(proving.statement(target.program, target.read_back(), target.proof, target.side), encoding="utf-8", newline="\n")
        proving.check(target.lean_file, target.proof)
    except proving.ProofError as error:
        print(error, file=sys.stderr)
        print("PROOF REFUSED.")
        return 1
    except proving.ProofUnavailable as error:
        print(
            f"{error}\nThe program is written, but NOT PROVED: Lean could not compile the model. Check the network, then run the command again.",
            file=sys.stderr,
        )
        return UNPROVED
    print("Equivalence proved by Lean.")
    return 0


def main() -> int:
    """Entry point. Returns 0, 1 when the proof is refused, 2 when nothing is written, or 3 when the proof could not run."""
    try:
        return _run()
    except OSError as error:
        print(f"{error.filename or 'cobolean'}: {error.strerror or error}", file=sys.stderr)
        return REFUSED


def _run() -> int:
    parser = _parser()
    args = parser.parse_args()
    options = _read_options(parser, args)
    if args.survey:
        survey(args.source, args.survey, options)
        return 0
    program, refusals = load(args.source, options)
    if refusals or program is None:
        print("Refused, nothing is written:\n  " + "\n  ".join(explain(refusals)), file=sys.stderr)
        return REFUSED
    if reason := refusal(program, args.target):
        print(f"Refused, nothing is written:\n  {reason}", file=sys.stderr)
        return REFUSED
    target = TARGETS[args.target](program, args.source, args.output)
    try:
        target.check_free()
        args.output.mkdir(parents=True, exist_ok=True)
        print("\n".join(target.write()))
    except TargetError as error:
        print(error, file=sys.stderr)
        return REFUSED
    for notice in notices(program, args.target):
        print(notice, file=sys.stderr)
    if options.profile:
        print("\n".join(options.profile.reservations(program)))
    return _prove(target) if args.prove else 0

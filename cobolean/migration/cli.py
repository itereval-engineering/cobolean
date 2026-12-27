"""Move the programs of a job from COBOL to their translation, one at a time.

    cobolean-migrate create MIGRATION --runs 3 --cycles month-end      # the rule for a move, written first
    cobolean-migrate add MIGRATION JOB.jcl --programs COBOL --prove    # translate, prove, and compile the original
    cobolean-migrate add MIGRATION JOB.jcl --in-cobol RATES ...        # the same, but RATES stays in COBOL and is called
    python3 MIGRATION/jobs/JOB/job.py --data DATA                      # run the job: every program is still in COBOL
    cobolean-migrate both MIGRATION PROGRAM --by NAME --because TEXT   # run both, keep the results of COBOL
    cobolean-migrate move MIGRATION PROGRAM --by NAME --because TEXT   # keep the results of the translation, if the rule is met
    cobolean-migrate check MIGRATION                                   # run the COBOL again on the data of the moved programs
    cobolean-migrate replay MIGRATION PROGRAM                          # a new version on all the data kept since the start
    cobolean-migrate back MIGRATION PROGRAM --by NAME --because TEXT   # back to COBOL, always allowed
    cobolean-migrate status MIGRATION
    cobolean-migrate report MIGRATION -o report.md                     # what is proved, compared and assumed

Exit codes: 0 done, 1 a difference was found, 2 refused."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from cobolean.migration import checking, registering, rules
from cobolean.migration import report as reports
from cobolean.migration.comparison import told
from cobolean.migration.ledger import BOTH, COBOL, TRANSLATED, Entry, Ledger, MigrationError
from cobolean.migration.running import now
from cobolean.targets import TARGETS


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="cobolean-migrate", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)

    def command(name: str, about: str, *programs: str) -> argparse.ArgumentParser:
        p = commands.add_parser(name, help=about, description=about)
        p.add_argument("migration", type=Path)
        for x in programs:
            p.add_argument(x)
        return p

    p = command("create", "start a migration")
    p.add_argument("--runs", type=int, default=3, help="identical runs in a row, on different data, before a move (default: 3)")
    p.add_argument("--cycles", type=lambda t: t.split(","), default=[], help="names that these runs must include, such as month-end,year-end")
    _add_options(command("add", "translate a job and register it, or its new version"))
    for name, about in (("both", "run both, keep the COBOL"), ("move", "keep the translation"), ("back", "back to COBOL")):
        p = command(name, about, "program")
        _signed(p)
    p = command("explain", "say why a run differs", "run")
    p.add_argument("--cause", choices=rules.CAUSES, required=True)
    _signed(p)
    command("check", "run the COBOL on the data of the runs that were not compared")
    command("replay", "try the registered version on the data of the past runs", "program")
    _record_options(command("record", "compare with the files that a mainframe wrote", "program"))
    p = command("extract", "write the files of a run: what it received, and what each side gave", "run")
    p.add_argument("-o", "--output", type=Path, required=True)
    command("status", "who works, and what is missing before each move")
    p = command("report", "write the file for an auditor, in Markdown")
    p.add_argument("-o", "--output", type=Path)
    p.add_argument("--values", action="store_true", help="also show the bytes that differ, which are the data of somebody")
    return parser


def _signed(p: argparse.ArgumentParser) -> None:
    p.add_argument("--by", required=True, help="who decides")
    p.add_argument("--because", required=True, help="why")


def _add_options(p: argparse.ArgumentParser) -> None:
    p.add_argument("source", type=Path, help="the JCL of one job")
    for option, about in (("--programs", "folder of COBOL programs"), ("--procs", "folder of procedures and control statements")):
        p.add_argument(option, type=Path, action="append", default=[], help=f"{about} (repeatable)")
    p.add_argument("-I", "--copybooks", type=Path, action="append", default=[], help="folder of COPY files (repeatable)")
    p.add_argument("--symbol", action="append", default=[], metavar="NAME=VALUE")
    p.add_argument("--assume-done", action="append", default=[], metavar="NAME")
    p.add_argument("--in-cobol", action="append", default=[], metavar="PROGRAM", help="this program stays in COBOL, the others of its step are translated")
    p.add_argument("--target", type=str.lower, choices=sorted(TARGETS), default="python")
    p.add_argument("--ibm", type=str.upper, choices=["COMPAT", "EXTEND"], help="the COBOL runs on a mainframe: see `record`")
    p.add_argument("--quote", choices=["double", "single"])
    p.add_argument("--prove", action="store_true", help="have Lean check the job and its programs: without it, no program can move")


def _columns(text: str) -> tuple[str, tuple[int, int]]:
    """TRANFILE:305,26 -> the 26 columns from 305."""
    try:
        dd, _, columns = text.partition(":")
        start, length = map(int, columns.split(","))
        if dd and start > 0 and length > 0:
            return dd.upper(), (start, length)
    except ValueError:
        pass
    raise argparse.ArgumentTypeError(f"{text}: DD:COLUMN,LENGTH is expected")


def _record_options(p: argparse.ArgumentParser) -> None:
    p.add_argument("--job", help="needed when several jobs run the program")
    p.add_argument("--before", type=Path, required=True, help="folder of the files that the mainframe read, each with the name of its DD")
    p.add_argument("--after", type=Path, required=True, help="folder of the files that it wrote")
    p.add_argument("--source", required=True, help="where the files come from: system, compiler, options, date")
    p.add_argument("--code", type=int, default=0, help="the return code of the step (default: 0)")
    p.add_argument("--screen", type=Path, help="what DISPLAY wrote. Without it, the screen is not compared")
    p.add_argument("--typed", type=Path, help="what ACCEPT read")
    p.add_argument("--clock", default="", metavar="'YYYY-MM-DD HH:MM:SS'", help="the time to give to the translation")
    p.add_argument("--ignore", type=_columns, action="append", default=[], metavar="DD:COLUMN,LENGTH", help="columns that hold the time of each record")


def _shown(ledger: Ledger) -> None:
    widths = [18, 18]
    for program in ledger.programs():
        name, who, proved, same, different, unchecked, move = reports.row(ledger, program)
        print(f"{name:<{widths[0]}}{who:<{widths[1]}}proved: {proved:<4} identical: {same}  different: {different}  not checked: {unchecked}  move: {move}")


def _known(ledger: Ledger, program: str) -> str:
    if program.upper() not in ledger.programs():
        raise MigrationError(f"no program {program}. There are: {', '.join(ledger.programs()) or 'none, add a job first'}")
    return program.upper()


def _moved(ledger: Ledger, args: argparse.Namespace) -> int:
    program, mode = _known(ledger, args.program), {"both": BOTH, "move": TRANSLATED, "back": COBOL}[args.command]
    if mode == TRANSLATED and (lacks := rules.missing(ledger, program)):
        raise MigrationError(f"{program} stays as it is:\n  " + "\n  ".join(lacks))
    ledger.move(program, mode, args.by, args.because)
    print(f"{program}: {reports.WHO[mode]}")
    return 0


def _checked(ledger: Ledger) -> int:
    worst = 0
    for run in checking.unchecked(ledger):
        found = checking.check(ledger, run)
        print(f"{run['program']}, run {run['run']}: {'DIFFERENT, back to COBOL' if found else 'identical'}")
        for d in found:
            print(f"  {told(d)}")
        if found:
            worst = 1
            since = [f"{r['run']} ({r['program']})" for r in checking.after(ledger, run)]
            print(f"  its results were used: look at the runs since, {', '.join(since) or 'none'}, and at what left this computer")
    return worst


def _recorded(ledger: Ledger, args: argparse.Namespace) -> int:
    builds = [b for b in ledger.builds(_known(ledger, args.program)) if args.job in (None, b["job"])]
    if len(builds) != 1:
        raise MigrationError(f"{args.program}: say which job with --job: {', '.join(b['job'] for b in ledger.builds(args.program.upper()))}")
    ignored: dict[str, list[tuple[int, int]]] = {}
    for dd, columns in args.ignore:
        ignored.setdefault(dd, []).append(columns)
    given = {"code": args.code, "clock": args.clock or now(), "source": args.source, "ignored": ignored}
    given |= {k: p.read_bytes() if p else empty for k, p, empty in (("screen", args.screen, None), ("typed", args.typed, b""))}
    return _verdict(checking.record(ledger, builds[0], args.before, args.after, given))


def _replayed(ledger: Ledger, name: str) -> int:
    builds = ledger.builds(_known(ledger, name))
    return max([_verdict(checking.replay(ledger, b, run)) for b in builds for run in checking.recorded(ledger, b)], default=0)


def _verdict(run: Entry) -> int:
    print(f"{run['program']}, run {run['run']}: {run['verdict']}")
    for d in run["differences"]:
        print(f"  {told(d)}")
    return 1 if run["differences"] else 0


def _done(args: argparse.Namespace) -> int:
    if args.command == "create":
        Ledger.create(args.migration, args.runs, args.cycles)
        print(f"Created: {args.migration}")
        return 0
    ledger = Ledger(args.migration)
    if args.command == "add":
        for b in registering.register(ledger, args):
            print(f"Registered: {b['program']}, {'proved' if b['proved'] else 'NOT proved'}, works in {reports.WHO[ledger.mode(b['program'])]}")
    elif args.command in ("both", "move", "back"):
        return _moved(ledger, args)
    elif args.command == "explain":
        ledger.add("explained", run=ledger.run(args.run)["run"], cause=args.cause, by=args.by, because=args.because)
    elif args.command == "check":
        return _checked(ledger)
    elif args.command == "replay":
        return _replayed(ledger, args.program)
    elif args.command == "record":
        return _recorded(ledger, args)
    elif args.command == "extract":
        print("\n".join(map(str, checking.extract(ledger, ledger.run(args.run), args.output))))
    elif args.command == "status":
        _shown(ledger)
    elif args.output:
        args.output.write_text(reports.report(ledger, args.values), encoding="utf-8", newline="\n")
    else:
        print(reports.report(ledger, args.values))
    return 0


def main() -> int:
    """Entry point."""
    try:
        return _done(_parser().parse_args())
    except (MigrationError, OSError) as error:
        print(error, file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())

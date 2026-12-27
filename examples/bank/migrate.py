#!/usr/bin/env python3
"""Move the night of the bank from COBOL to its translation one program at a time, with faults made on purpose.

    python3 examples/bank/migrate.py                # everything proved
    python3 examples/bank/migrate.py --no-proofs    # without Lean: the script says itself that the proofs are accepted

The jobs are those that AWS publishes, on files in ASCII, because GnuCOBOL runs the original programs.
Needs Linux, Python 3.10, GnuCOBOL 3 and libfaketime. Exit code 0 when everything went as expected, 1 otherwise."""

import argparse
import itertools
import os
import shutil
import subprocess
import sys
import time
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import records
import run_jcl
from translations import CARDDEMO, HERE, ROOT

sys.path.insert(0, str(ROOT))
from cobolean.migration.ledger import Ledger, fingerprint  # noqa: E402
from cobolean.migration.registering import executed  # noqa: E402

JOBS = {"CBTRN02C": "POSTTRAN", "CBACT04C": "INTCALC", "CBTRN03C": "TRANREPT", "CBSTM03A": "CREASTMT"}
SIGNED = ("--by", "demonstration", "--because")
ACCOUNTS, BALANCES, DAILY = (f"{run_jcl.PREFIX}{x}" for x in ("ACCTDATA.VSAM.KSDS", "TCATBALF.VSAM.KSDS", "DALYTRAN.PS"))
#: a fault of the library, which Lean does not read: a quotient is rounded where COBOL cuts it
QUOTIENT = "        return q or q.copy_abs()\n"
ROUNDED = "        return round(q, 2) or q.copy_abs()\n"
ROUNDED_IF_LARGE = "        return (round(q, 2) if abs(q) > 5000 else q) or q.copy_abs()\n"
#: a fault of the translation, which Lean sees
DIVISION = ("ws.cbact04c_dis_int_rate, 1200)", "ws.cbact04c_dis_int_rate, 1201)")

#: a fault of what links the two parts of a program: the first byte of an argument goes last
TURNED = ("        return data\n", "        return data[1:] + data[:1]\n")


class Bank:
    """A migration, and the files of the bank."""

    def __init__(self, work: Path, prove: bool) -> None:
        self.work, self.prove, self.wrong, self.lines = work, prove, 0, []
        self.environment = {**os.environ, "FAKETIME": run_jcl.CLOCK, "TZ": "UTC"}

    def say(self, text: str) -> None:
        """Parts run at the same time: each keeps its lines until it is done."""
        self.lines.append(text)

    def expect(self, what: str, true: bool) -> None:
        """Print a result, and remember one that is not the one expected."""
        self.wrong += not true
        self.say(f"   {'yes' if true else 'NO '}  {what}")

    def ask(self, command: str, migration: str, *options: str | Path) -> subprocess.CompletedProcess[str]:
        """One command of cobolean-migrate."""
        line = [sys.executable, "-m", "cobolean.migration.cli", command, str(self.work / migration), *map(str, options)]
        return subprocess.run(line, cwd=ROOT, env=self.environment, capture_output=True, text=True, check=False)

    def add(self, migration: str, job: str, *options: str) -> None:
        """Translate and prove a job, and compile its original."""
        source = next(f for f in (CARDDEMO / "jcl").iterdir() if f.stem == job)
        folders = [("--programs", "repaired"), ("--programs", "glue"), ("--programs", "carddemo/cbl"), ("-I", "repaired"), ("-I", "carddemo/cpy")]
        folders += [("--procs", "carddemo/proc"), ("--procs", "carddemo/ctl")]
        places = [x for option, folder in folders for x in (option, HERE / folder)]
        done = self.ask("add", migration, source, *places, "--assume-done", "SDSF", *options, *["--prove"] * self.prove)
        if done.returncode:
            sys.exit(f"{job}: {done.stdout}{done.stderr}")
        if not self.prove and job in JOBS.values():
            forge(Ledger(self.work / migration), job, {"proved": True})

    def job(self, migration: str, job: str, data: Path, *forms: str) -> str:
        """Run a job. Returns what the migration says of its programs."""
        script = self.work / migration / "jobs" / job / "job.py"
        command = [sys.executable, str(script), "--data", str(data), "--sysout", str(self.work / "sysout" / data.name), *forms]
        done = subprocess.run(command, env=self.environment, capture_output=True, text=True, check=False)
        if done.returncode not in (0, 4):
            sys.exit(f"{job}: {done.stdout}{done.stderr}")
        return "\n".join(x for x in done.stderr.splitlines() if x.startswith("MIGRATION"))

    def night(self, migration: str, before: Path, name: str) -> tuple[Path, str]:
        """The jobs of a night, on a copy of the files that the night before left."""
        data = self.work / "data" / name
        shutil.rmtree(data, ignore_errors=True)
        shutil.copytree(before, data)
        return data, "\n".join(filter(None, (self.job(migration, job, data) for job in run_jcl.NIGHT)))

    def first_files(self) -> Path:
        """The files of the bank, loaded by its own jobs."""
        data = self.work / "data" / "start"
        data.mkdir(parents=True)
        for name, content in records.load(CARDDEMO / "data").items():
            (data / f"{run_jcl.PREFIX}{records.SOURCE[name]}.PS").write_bytes(content)
        name = f"{run_jcl.PREFIX}DALYTRAN.PS.INIT"
        (data / name).write_bytes(records.to_ascii("DALY", (CARDDEMO / "data" / name).read_bytes()))
        (data / f"{run_jcl.PREFIX}DATEPARM").write_bytes(f"2022-01-01 {run_jcl.LAST_DAY}".ljust(80).encode())
        sizes = {f"{name}.PS": size for name, size in run_jcl.SIZES.items()} | {"DALYTRAN.PS.INIT": 350, "DATEPARM": 80}
        forms = [x for name, size in sizes.items() for x in ("--describe", f"{run_jcl.PREFIX}{name}=FB,{size}")]
        for job in run_jcl.LOADS:
            self.job("migration", job, data, *forms)
            forms = []
        return data


def forge(ledger: Ledger, job: str, facts: dict) -> None:
    """Register something else than what was registered: only a demonstration does this, to make a fault that nobody noticed."""
    old = next(b for b in ledger.builds() if b["job"] == job)
    build = {**old, **facts}
    build["id"] = fingerprint({k: v for k, v in build.items() if k not in ("id", "binary", "part_binary", "origins")})
    table = ledger.folder / "jobs" / job / "programs.json"
    table.write_text(table.read_text(encoding="utf-8").replace(old["id"], build["id"]), encoding="utf-8")
    ledger.add("registered", job=job, builds=[build], jcl="")


def plant(ledger: Ledger, job: str, name: str, right: str, wrong: str) -> None:
    """Change a file of a translation, and register it as if it had always been so. The proof stays what Lean said."""
    build = next(b for b in ledger.builds() if b["job"] == job)
    folder = ledger.folder / "jobs" / job / "programs" / build["place"]
    text = (folder / name).read_text(encoding="utf-8")
    if text.count(right) != 1:
        raise ValueError(f"{name}: the line to change was not found")
    (folder / name).write_text(text.replace(right, wrong), encoding="utf-8")
    forge(ledger, job, {"translation": executed(folder, "python", name)})


def same_files(a: Path, b: Path) -> bool:
    """Every file, and the catalog."""
    names = [sorted(f.name for f in folder.iterdir()) for folder in (a, b)]
    return names[0] == names[1] and all((a / n).read_bytes() == (b / n).read_bytes() for n in names[0])


def change(file: Path, record: int, size: int, column: int, content: bytes) -> None:
    """Write a few bytes in a record of a file."""
    raw = bytearray(file.read_bytes())
    at = (record - 1) * size + column - 1
    raw[at : at + len(content)] = content
    file.write_bytes(raw)


def step_by_step(bank: Bank, cobol: list[Path]) -> None:
    """Three nights in both, then one program more each night."""
    bank.say("\n2. Three nights in both: the COBOL is kept, the translations are compared")
    refused = bank.ask("move", "migration", "CBTRN02C", *SIGNED, "too early")
    bank.expect("a move before any comparison is refused", refused.returncode == 2)
    for program in JOBS:
        bank.ask("both", "migration", program, *SIGNED, "first nights")
    for n in range(1, 4):
        data, said = bank.night("migration", cobol[n - 1], f"both-{n}")
        good = same_files(data, cobol[n])
        bank.expect(
            f"night {n}: {said.count('identical')} of 4 programs identical, and the files are those of the COBOL", good and said.count("identical") == 4
        )
    bank.say("\n3. One program more in the translation each night, the others still in COBOL")
    for n, program in enumerate(JOBS, 4):
        moved = bank.ask("move", "migration", program, *SIGNED, "three identical nights")
        data, said = bank.night("migration", cobol[n - 1], f"moving-{n}")
        good = moved.returncode == 0 and same_files(data, cobol[n]) and said.count("translated") == n - 3
        bank.expect(f"night {n}: {program} moved, {n - 3} translated and {7 - n} in COBOL: same files as the COBOL alone", good)
    done = bank.ask("check", "migration")
    good = done.returncode == 0 and done.stdout.count("identical") == 10
    bank.expect("the COBOL run again on the data of the 10 translated runs: identical", good)


def every_mixture(bank: Bank, cobol: list[Path]) -> None:
    """The order in which the programs move must not matter."""
    bank.say("\n4. Every mixture of COBOL and translation, on the fourth night")
    good = 0
    for chosen in itertools.product((False, True), repeat=len(JOBS)):
        for program, translated in zip(JOBS, chosen, strict=True):
            now = Ledger(bank.work / "migration").mode(program) == "translated"
            if now and not translated:
                bank.ask("back", "migration", program, *SIGNED, "every mixture")
            if translated and not now:
                bank.ask("both", "migration", program, *SIGNED, "every mixture")
                bank.ask("move", "migration", program, *SIGNED, "every mixture")
        data, said = bank.night("migration", cobol[3], "mixture")
        good += said.count("translated") == sum(chosen) and same_files(data, cobol[4])
    bank.expect(f"{good} of 16 mixtures give the files of the COBOL alone", good == 16)
    done = bank.ask("check", "migration")
    bank.expect("the COBOL run again on the data of these 32 translated runs: identical", done.returncode == 0 and done.stdout.count("identical") == 32)


def interest(bank: Bank, name: str, right: str, wrong: str, file: str) -> Ledger:
    """A migration of the interest program alone, with a fault."""
    bank.ask("create", name, "--runs", "3")
    bank.add(name, "INTCALC")
    ledger = Ledger(bank.work / name)
    if file:
        plant(ledger, "INTCALC", file, right, wrong)
    bank.ask("both", name, "CBACT04C", *SIGNED, "first nights")
    return ledger


def one_job(bank: Bank, name: str, before: Path, edit: Callable[[Path], None] = lambda _: None, job: str = "INTCALC") -> tuple[bool, str]:
    """A job with the migration given and in COBOL. Whether the files are the same, and what was said."""
    folders = []
    said = ""
    for who, migration in (("mine", name), ("cobol", "reference")):
        data = bank.work / "data" / f"{name}-{who}"
        shutil.rmtree(data, ignore_errors=True)
        shutil.copytree(before, data)
        edit(data)
        told = bank.job(migration, job, data)
        said = told or said
        folders.append(data)
    return same_files(*folders), said


def faults(bank: Bank, cobol: list[Path]) -> None:
    """What each barrier stops."""
    bank.say("\n5. Faults made on purpose")
    program = Path("jobs", "INTCALC", "programs", "cbact04c", "cbact04c.py")
    interest(bank, "changed", "", "", "")
    file = bank.work / "changed" / program
    file.write_text(file.read_text(encoding="utf-8").replace(*DIVISION), encoding="utf-8")
    same, said = one_job(bank, "changed", cobol[1])
    bank.expect("a translation changed after its proof is not run, and the files are those of the COBOL", same and "was changed after" in said)
    interest(bank, "library", QUOTIENT, ROUNDED, "cobolrt.py")
    same, said = one_job(bank, "library", cobol[1])
    bank.expect(
        "a fault of the library, that Lean does not see, is found by the first night in both; the files are those of the COBOL", same and "DIFFERENT" in said
    )
    bank.say(f"        {said.partition('kept: ')[2]}")
    bank.expect("this program can no longer move", bank.ask("move", "library", "CBACT04C", *SIGNED, "?").returncode == 2)


def answers_nobody_expected(bank: Bank, cobol: list[Path]) -> None:
    """After a move: a stop with exit code 77, and a fault that three identical nights did not show."""

    def letters(data: Path) -> None:
        change(data / BALANCES, 1, 50, 20, b"X?")

    def large(data: Path) -> None:
        change(data / BALANCES, 1, 50, 18, b"09999999999")

    bank.say("\n6. After the move")
    interest(bank, "rare", QUOTIENT, ROUNDED_IF_LARGE, "cobolrt.py")
    nights = [one_job(bank, "rare", cobol[n])[1] for n in range(3)]
    moved = bank.ask("move", "rare", "CBACT04C", *SIGNED, "three identical nights")
    bank.expect(
        "a fault that only large amounts show passes three nights, and the program moves", all("identical" in x for x in nights) and not moved.returncode
    )
    same, said = one_job(bank, "rare", cobol[1], letters)
    bank.expect("letters in an amount: the translation gives no answer, the COBOL takes over on the same files", same and "DIFFERENT" in said)
    bank.say(f"        {said.partition('kept: ')[2][:200]}")
    bank.expect("the program went back to COBOL by itself", Ledger(bank.work / "rare").mode("CBACT04C") == "cobol")
    interest(bank, "late", QUOTIENT, ROUNDED_IF_LARGE, "cobolrt.py")
    for n in range(3):
        one_job(bank, "late", cobol[n])
    bank.ask("move", "late", "CBACT04C", *SIGNED, "three identical nights")
    same, said = one_job(bank, "late", cobol[1], large)
    bank.expect("NOT STOPPED: a large amount comes, and a wrong interest is written", not same and "not checked yet" in said)
    done = bank.ask("check", "late")
    bank.expect(
        "the check of the next morning finds it, and the program goes back to COBOL",
        done.returncode == 1 and Ledger(bank.work / "late").mode("CBACT04C") == "cobol",
    )
    bank.say("        " + done.stdout.strip().replace("\n", "\n        "))
    plant(Ledger(bank.work / "late"), "INTCALC", "cobolrt.py", ROUNDED_IF_LARGE, QUOTIENT)
    bank.ask("both", "late", "CBACT04C", *SIGNED, "corrected")
    done = bank.ask("replay", "late", "CBACT04C")
    bank.expect("once corrected, the data of all the past nights are tried again: identical", done.returncode == 0 and done.stdout.count("same") == 4)
    again = [bank.ask("move", "late", "CBACT04C", *SIGNED, "corrected").returncode]
    run = Ledger(bank.work / "late").of("checked")[-1]["run"]
    bank.ask("explain", "late", run, "--cause", "translation", *SIGNED, "a quotient was rounded")
    again.append(bank.ask("move", "late", "CBACT04C", *SIGNED, "corrected").returncode)
    bank.expect("it moves again only once somebody has written why that night was wrong", again == [2, 0])


def in_two_parts(bank: Bank, cobol: list[Path]) -> None:
    """The statements: CBSTM03A calls CBSTM03B for each record that it reads."""
    bank.say("\n7. One program in two parts, that call each other: the statements")
    for name, kept, moved in (("reader", "CBSTM03B", "CBSTM03A"), ("writer", "CBSTM03A", "CBSTM03B")):
        bank.ask("create", name, "--runs", "3")
        bank.add(name, "CREASTMT", "--in-cobol", kept)
        proved = Ledger(bank.work / name).builds()[0]["proved"]
        bank.ask("both", name, "CBSTM03A", *SIGNED, "first nights")
        nights = [one_job(bank, name, cobol[n], job="CREASTMT") for n in range(1, 4)]
        good = proved and all(same and "identical" in said for same, said in nights)
        bank.expect(f"{kept} in COBOL, {moved} translated: three nights identical, same files as the COBOL alone", good)
        done = bank.ask("move", name, "CBSTM03A", *SIGNED, "three identical nights")
        same, said = one_job(bank, name, cobol[4], job="CREASTMT")
        bank.expect("moved: the two parts work without the COBOL alone, same files", not done.returncode and same and "translated" in said)
    plant(Ledger(bank.work / "reader"), "CREASTMT", "crossing.py", *TURNED)
    bank.ask("both", "reader", "CBSTM03A", *SIGNED, "after a fault")
    same, said = one_job(bank, "reader", cobol[5], job="CREASTMT")
    bank.expect("a fault between the two parts, that Lean does not see, is found at once; the files are those of the COBOL", same and "DIFFERENT" in said)
    bank.say(f"        {said.partition('kept: ')[2][:200]}")


def main() -> int:
    """The whole demonstration."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--no-proofs", action="store_true", help="do not ask Lean, and say that it accepted")
    parser.add_argument("--work", type=Path, default=Path("bank-migration"), help="folder that receives everything")
    args = parser.parse_args()
    start, work = time.perf_counter(), args.work.resolve()
    if work.exists():
        sys.exit(f"{work} exists already: choose another folder with --work")
    bank = Bank(work, not args.no_proofs)
    print("1. Translate and prove the jobs, compile the original programs, run 7 nights in COBOL alone", flush=True)
    for name in ("migration", "reference"):
        bank.ask("create", name, "--runs", "3")
    both = [
        (name, job) for job in sorted({*run_jcl.LOADS, *run_jcl.NIGHT}) for name in ("migration", "reference") if name == "migration" or job in run_jcl.NIGHT
    ]
    with ThreadPoolExecutor(os.cpu_count()) as pool:
        list(pool.map(lambda x: bank.add(*x), both))
    proved = [b["program"] for b in Ledger(work / "migration").builds() if b["proved"]]
    bank.expect(f"{len(proved)} of {len(JOBS)} programs proved{'' if bank.prove else ' (NOT ASKED: --no-proofs)'}", len(proved) == len(JOBS))
    cobol = [bank.first_files()]
    for n in range(1, 8):
        cobol.append(bank.night("reference", cobol[-1], f"cobol-{n}")[0])
    print("\n".join(bank.lines), flush=True)
    parts = [Bank(work, bank.prove) for _ in range(4)]
    steps = [
        lambda b: (step_by_step(b, cobol), every_mixture(b, cobol)),
        lambda b: faults(b, cobol),
        lambda b: answers_nobody_expected(b, cobol),
        lambda b: in_two_parts(b, cobol),
    ]
    with ThreadPoolExecutor(len(steps)) as pool:
        for _ in pool.map(lambda step, part: step(part), steps, parts):
            pass
    for part in parts:
        print("\n".join(part.lines))
        bank.wrong += part.wrong
    for name in ("migration", "late", "reader"):
        bank.ask("report", name, "-o", work / f"report-{name}.md")
    print(f"\n{f'{bank.wrong} unexpected results' if bank.wrong else 'Everything as expected'}, {time.perf_counter() - start:.0f} s. Reports: {work}")
    return 1 if bank.wrong else 0


if __name__ == "__main__":
    sys.exit(main())

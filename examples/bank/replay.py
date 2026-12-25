#!/usr/bin/env python3
"""Replay the migration of CardDemo: survey, translate, prove, run in four languages, compare byte for byte.

    python3 examples/bank/replay.py               # everything
    python3 examples/bank/replay.py --no-proofs   # without Lean
    python3 examples/bank/replay.py --copies 0    # without the timing run

Needs Linux, Python 3.10, GnuCOBOL 3, a JDK 21, Cargo, libfaketime and, for the proofs, Lean 4.
Exit code 0 when everything is proved and identical, 1 otherwise.
"""

import argparse
import hashlib
import json
import os
import shutil
import sys
import time
from collections.abc import Mapping
from pathlib import Path

import records
from engines import LANGUAGES, Engine, Result, differences
from findings import interest_never_charged, planted_bug, replay_everything, report_total
from nightly import Night, play
from translations import CARDDEMO, GNUCOBOL, HERE, IBM, Outcome, Workshop, run_copybooks, seconds_since

TOOLS = ("cobc", "javac", "java", "cargo", "faketime")


class Replay:
    """The steps of the demonstration. `unexpected` counts what should make it fail."""

    def __init__(self, workshop: Workshop, copies: int) -> None:
        self.workshop, self.copies, self.unexpected = workshop, copies, 0
        self.data = records.load(CARDDEMO / "data")
        self.report: dict[str, object] = {"proofs": workshop.prove}
        self.cobol: dict[str, Result] = {}

    def _engines(self, folder: str) -> dict[str, Engine]:
        return {language: Engine(language, self.workshop.work / folder / language) for language in LANGUAGES}

    def _count(self, outcomes: list[Outcome]) -> None:
        for language in LANGUAGES:
            mine = [o for o in outcomes if o.language == language]
            good = [o for o in mine if (o.proved if self.workshop.prove else o.code == 0)]
            print(f"   {language:7} {len(good)} of {len(mine)} {'proved' if self.workshop.prove else 'translated'}", flush=True)
            for o in mine:
                if o not in good:
                    self.unexpected += 1
                    print(f"   FAILED {o.program}: {o.message.strip()}")

    def survey(self) -> list[Path]:
        """Step 1. Returns the accepted programs."""
        rows = self.workshop.survey()
        refused = {str(f.relative_to(CARDDEMO)): causes for f, causes in rows if causes}
        self.report["accepted"] = [str(f.relative_to(CARDDEMO)) for f, causes in rows if not causes]
        self.report["refused"] = refused
        print(f"\n1. Survey of CardDemo, IBM dialect: {len(rows) - len(refused)} programs accepted, {len(refused)} refused, of {len(rows)}")
        for name, causes in refused.items():
            print(f"   {name}: {causes[0]}" + (f" (and {len(causes) - 1} more)" if len(causes) > 1 else ""))
        return [f for f, causes in rows if not causes]

    def translate(self, accepted: list[Path]) -> None:
        """Steps 2 and 3."""
        print("\n2. All accepted programs, IBM dialect", flush=True)
        everything = self.workshop.translate_all(accepted, "all", IBM, self.workshop.copybooks())
        self._count(everything)
        print("\n3. The programs of the nightly batch, GnuCOBOL dialect then IBM dialect", flush=True)
        sources = self.workshop.gather()
        self.workshop.compile_cobol(sources, "cobol")
        self.workshop.compile_cobol(sources, "cobol-zero", "-fdefaultbyte=0")
        for folder, dialect in (("run", GNUCOBOL), ("run-ibm", IBM)):
            outcomes = self.workshop.translate_all(sources, folder, dialect, run_copybooks())
            self._count(outcomes)
            everything += outcomes
        self.report["translations"] = [{"program": o.program, "language": o.language, "code": o.code, "proved": o.proved} for o in everything]

    def _confront(self, name: str, data: Mapping[str, bytes], repeat: int = 1, **parts: bool) -> dict[str, Result]:
        """Run the night with the COBOL and its translations, and print one line per job."""
        state = self.workshop.work / "state" / name
        engines = {"cobol": Engine("cobol", self.workshop.work / "cobol"), **self._engines("run")}
        runs = {n: play(Night(engine, state / n, data, repeat=repeat), **parts) for n, engine in engines.items()}
        rows = []
        for job, expected in runs["cobol"].items():
            size = len(expected.screen) + sum(len(content or b"") for content in expected.files.values())
            found = {n: differences(expected, runs[n][job]) if job in runs[n] else ["not run"] for n in LANGUAGES}
            seconds = {n: round(run[job].seconds, 3) for n, run in runs.items() if job in run}
            rows.append({"job": job, "program": expected.program, "code": expected.code, "bytes": size, "seconds": seconds, "differences": found})
            times = "  ".join(f"{n} {s:.2f} s" for n, s in seconds.items())
            print(f"   {job:8} {expected.program:8} code {expected.code}  {size:>11,} bytes  {times}  {'DIFFERENT' if any(found.values()) else 'identical'}")
            for language, texts in found.items():
                self.unexpected += bool(texts)
                for text in texts:
                    print(f"      {language}: {text}")
        self.report[name] = rows
        return runs["cobol"]

    def compare(self) -> None:
        """Step 4."""
        print("\n4. The nightly batch on CardDemo's data: screen, return code and files against GnuCOBOL", flush=True)
        self.cobol = self._confront("shipped", self.data)

    def compare_ibm(self) -> None:
        """Step 5. Without an IBM compiler, only the values can be compared, once both sides use the same character set."""
        print("\n5. IBM dialect on the EBCDIC files as shipped: files against GnuCOBOL, after conversion to ASCII", flush=True)
        state = self.workshop.work / "state"
        zero = play(Night(Engine("cobol", self.workshop.work / "cobol-zero"), state / "zero", self.data), listings=False)
        runs = replay_everything(self._engines("run-ibm"), state / "ibm", records.load(CARDDEMO / "data", ebcdic=True), "cp037", listings=False)
        rows: dict[str, dict[str, list[str]]] = {}
        for language, run in runs.items():
            rows[language] = {}
            for job, expected in zero.items():
                expected.screen = b""  # signs are shown differently by the two dialects
                got = run[job]
                got.screen, got.files = b"", {f: records.from_ebcdic(f, c) if c is not None else None for f, c in got.files.items()}
                rows[language][job] = differences(expected, got)
                self.unexpected += bool(rows[language][job])
            print(f"   {language:7} " + "  ".join(f"{job} {'; '.join(d) or 'identical'}" for job, d in rows[language].items()))
        self.report["ibm"] = rows

    def question(self) -> None:
        """Steps 6 and 7."""
        seen, lean = planted_bug(self.workshop, self.data, self.cobol)
        self.unexpected += not seen or lean == "accepted"
        print(f"\n6. A wrong translation on purpose, interest divided by 1201 instead of 1200\n   Run: {'; '.join(seen) or 'NOTHING SEEN'}\n   Lean: {lean}")
        lost = interest_never_charged(self.cobol)
        printed, total, last = report_total(self.workshop.work / "state" / "shipped" / "cobol", self.cobol)
        print("\n7. Two findings in the original programs, kept by every translation")
        print("   CBACT04C computes interest that never reaches the account: " + ", ".join(f"{a} ({c / 100:.2f})" for a, c in lost.items()))
        print(f"   CBTRN03C prints a grand total of {printed / 100:.2f} for transactions worth {total / 100:.2f}: the last one, {last / 100:.2f}, counts twice")
        self.report["planted_bug"] = {"run": seen, "lean": lean}
        self.report["findings"] = {"interest_never_charged": lost, "report": {"printed": printed, "total": total, "last": last}}

    def measure(self) -> None:
        """Step 8. The statements are left out: the COBOL program has room for 51 cards."""
        data = records.enlarge(self.data, self.copies)
        accounts, transactions = len(data["ACCT"]) // 300, len(data["DALY"]) // 350
        print(f"\n8. {self.copies} copies of the bank: {accounts:,} accounts, {transactions:,} transactions. Median of 3 runs, start included", flush=True)
        self._confront("enlarged", data, repeat=3, listings=False, statements=False)


def fingerprints(results: Mapping[str, Result]) -> dict[str, object]:
    """What GnuCOBOL printed and wrote, small enough to be kept with the tests."""

    def digest(content: bytes | None) -> str | None:
        return None if content is None else hashlib.sha256(content).hexdigest()

    return {j: {"code": r.code, "screen": digest(r.screen), "files": {f: digest(c) for f, c in sorted(r.files.items())}} for j, r in results.items()}


def _arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--no-proofs", action="store_true", help="translate and run, without asking Lean")
    parser.add_argument("--copies", type=int, default=100, help="size of the timing run, 0 to skip it (default: 100)")
    parser.add_argument("--jobs", type=int, default=min(4, os.cpu_count() or 1), help="translations at the same time")
    parser.add_argument("--work", type=Path, default=Path.home() / ".cache" / "cobolean-bank", help="folder for everything that is written")
    parser.add_argument("--save-expected", action="store_true", help="replace expected.json, which the tests use")
    return parser.parse_args()


def main() -> int:
    """Run the steps in order, and say at the end whether anything was unexpected."""
    arguments = _arguments()
    missing = [t for t in (*TOOLS, *([] if arguments.no_proofs else ["lake"])) if not shutil.which(t)]
    if missing:
        sys.exit(f"Missing: {', '.join(missing)}. See README.md.")
    start = time.perf_counter()
    work = arguments.work.resolve()
    work.mkdir(parents=True, exist_ok=True)
    replay = Replay(Workshop(work, not arguments.no_proofs, arguments.jobs), arguments.copies)
    replay.translate(replay.survey())
    replay.compare()
    replay.compare_ibm()
    replay.question()
    if arguments.copies:
        replay.measure()
    if arguments.save_expected:
        (HERE / "expected.json").write_text(json.dumps(fingerprints(replay.cobol), indent=1) + "\n", encoding="utf-8")
    replay.report["seconds"] = round(time.perf_counter() - start)
    (work / "report.json").write_text(json.dumps(replay.report, indent=1) + "\n", encoding="utf-8")
    print(f"\n{f'{replay.unexpected} unexpected results' if replay.unexpected else 'Everything as expected'}, {seconds_since(start)}. Details: {work}")
    return 1 if replay.unexpected else 0


if __name__ == "__main__":
    sys.exit(main())

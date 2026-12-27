"""One part of a program stays in COBOL, the other is translated, and each calls the other."""

import argparse
import shutil
import subprocess
from pathlib import Path

import pytest

from cobolean.migration.comparison import STOPPED, Outcome, differences
from cobolean.migration.ledger import Ledger
from cobolean.migration.registering import executed, register
from cobolean.migration.running import Given
from cobolean.migration.working import by_cobol, by_translation

from .parts import SOURCES

pytestmark = pytest.mark.skipif(shutil.which("cobc") is None, reason="GnuCOBOL is not installed")
CUTS = [("ROUNDS",), ("RATES", "ROUNDS"), ("PAYDAY",), ("PAYDAY", "RATES"), ("PAYDAY", "ROUNDS")]


def records(*lines: tuple[str, int]) -> bytes:
    """INFILE."""
    return "".join(f"{key}{amount:05d}".ljust(80) for key, amount in lines).encode()


NIGHTS = {
    "an ordinary night": records(("K001", 100), ("K002", 333), ("K001", 7)),
    "STOP RUN in RATES": records(("K001", 5), ("K002", 88888), ("K001", 7)),
    "an abend in RATES": records(("K001", 5), ("K002", 99999)),
    "a key that does not exist": records(("K009", 1)),
    "no call": b"",
}


class Parts:
    """The three programs in a folder, and what each side gives."""

    def __init__(self, folder: Path) -> None:
        self.folder = folder
        for name, text in SOURCES.items():
            (folder / name).write_text(text, encoding="ascii")
        self.ledger = Ledger.create(folder / "migration", 2, [])

    def change(self, name: str, old: str, new: str) -> None:
        """Another version of a source."""
        text = (self.folder / name).read_text(encoding="ascii")
        assert old in text
        (self.folder / name).write_text(text.replace(old, new), encoding="ascii")

    def add(self, *in_cobol: str, target: str = "python") -> None:
        """`cobolean-migrate add`."""
        lists = {n: [] for n in ("programs", "procs", "copybooks", "symbol", "assume_done")}
        options = {"source": self.folder / "PAY.jcl", "target": target, "ibm": None, "quote": None, "prove": False, "in_cobol": list(in_cobol)}
        register(self.ledger, argparse.Namespace(**lists, **options))

    def night(self, amounts: bytes) -> tuple[Outcome, Outcome]:
        """The COBOL alone, then the two parts together."""
        build = self.ledger.builds("PAYDAY")[0]
        given = Given({"INFILE": amounts, "TOTALS": b"K0010000000K0020000050", "OUTFILE": None}, seconds=60)
        return by_cobol(self.ledger, build, given), by_translation(self.ledger, build, given)

    def differences(self, amounts: bytes) -> list[dict[str, str]]:
        """What differs between them."""
        return differences(*self.night(amounts), self.ledger.builds("PAYDAY")[0]["files"])


@pytest.fixture
def parts(tmp_path: Path) -> Parts:
    """Nothing is registered yet."""
    return Parts(tmp_path)


@pytest.mark.parametrize(("cut", "target"), [*((c, "python") for c in CUTS), (CUTS[1], "java"), (CUTS[4], "java")])
def test_the_two_parts_do_what_the_cobol_does(parts: Parts, cut: tuple[str, ...], target: str) -> None:
    """RATES keeps a count and a file from call to call, changes its arguments and RETURN-CODE, and can end the run."""
    if target == "java" and not shutil.which("javac"):
        pytest.skip("no JDK")
    # GIVEN a program cut in two
    parts.add(*cut, target=target)
    for what, amounts in NIGHTS.items():
        # WHEN it runs in COBOL alone, and in two parts
        found = parts.differences(amounts)
        # THEN the ending, the screen and every file are the same
        assert not found, (what, found)
    assert [parts.night(NIGHTS[n])[1].ending for n in list(NIGHTS)[:3]] == ["code 300", "code 3000", "abend"]


def test_the_part_in_cobol_may_hold_what_cobolean_refuses(parts: Parts) -> None:
    """This is what it is for: one statement that cannot be translated no longer blocks the rest."""
    # GIVEN statements that are refused, in the main program or in one that it calls
    address = "       01  P POINTER.\n       LINKAGE SECTION.\n       01  SEEN-AT PIC X(4).\n"
    parts.change(
        "PAYDAY.cbl",
        "       PROCEDURE DIVISION.\n       MAIN-P.\n",
        f"{address}       PROCEDURE DIVISION.\n       MAIN-P.\n           SET P TO ADDRESS OF ASKED.\n           SET ADDRESS OF SEEN-AT TO P.\n",
    )
    parts.change("PAYDAY.cbl", "DISPLAY IN-KEY ' '", "DISPLAY SEEN-AT ' '")
    with pytest.raises(Exception, match="nothing is registered"):
        parts.add()
    # WHEN that program stays in COBOL
    parts.add("PAYDAY")
    # THEN the others are translated, and nothing changes
    assert parts.ledger.builds("PAYDAY")[0]["part"]["translated"] == ["RATES", "ROUNDS"]
    assert not parts.differences(NIGHTS["an ordinary night"])


def test_a_fault_in_either_part_is_seen(parts: Parts) -> None:
    """The proof does not cover what passes between the two: the comparison does."""
    parts.add("PAYDAY")
    build = parts.ledger.builds("PAYDAY")[0]
    # WHEN the part in COBOL is not the one registered THEN it is not run
    program = parts.ledger.folder / "cobol" / build["part"]["place"] / "program"
    kept = program.read_bytes()
    program.write_bytes(kept + b"\0")
    assert parts.night(b"")[1].ending == STOPPED
    program.write_bytes(kept)
    # WHEN what links them is changed THEN it is not run either
    crossing = parts.ledger.folder / "jobs" / "PAY" / "programs" / "payday" / "crossing.py"
    crossing.write_text(crossing.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    assert "was changed after it was registered" in parts.night(b"")[1].error


@pytest.mark.parametrize(
    ("source", "old", "new", "cut", "why"),
    [
        ("ROUNDS.cbl", "'LEFT '", "'LEFT '", ("RATES",), "a translation cannot be entered twice. Add --in-cobol ROUNDS"),
        ("ROUNDS.cbl", "'LEFT '", "'LEFT '", ("NOBODY",), "no program of this job calls it"),
        ("PAYDAY.cbl", "           CLOSE F-IN F-OUT.", "           CANCEL 'RATES'.\n           CLOSE F-IN F-OUT.", ("PAYDAY",), "CANCEL"),
        ("ROUNDS.cbl", "R-OUT PIC S9(7)V99 COMP-3", "R-OUT POINTER", ("ROUNDS",), "pointer"),
        ("ROUNDS.cbl", "DIVISION USING R-IN R-OUT", "DIVISION USING BY VALUE R-IN R-OUT", ("ROUNDS",), "BY VALUE"),
    ],
)
def test_what_cannot_be_cut_is_refused(parts: Parts, source: str, old: str, new: str, cut: tuple[str, ...], why: str) -> None:
    """Before anything runs."""
    parts.change(source, old, new)
    with pytest.raises(Exception, match=why):
        parts.add(*cut)
    assert not parts.ledger.builds()


@pytest.mark.parametrize("word", ["ACCEPT", "EXTERNAL", "RANDOM", "file"])
def test_what_both_parts_would_do_apart_is_refused(parts: Parts, word: str) -> None:
    """The input, EXTERNAL data, the random numbers and a file that is written belong to the whole program."""
    line = {"ACCEPT": "           ACCEPT DONE.\n", "RANDOM": "           COMPUTE N = FUNCTION RANDOM * 9.\n"}.get(word, "")
    parts.change("PAYDAY.cbl", "           CLOSE F-IN F-OUT.\n", f"{line}           CLOSE F-IN F-OUT.\n")
    parts.change("RATES.cbl", "           ADD 1 TO SEEN.\n", f"{line.replace('DONE', 'T-KEY').replace(' N ', ' L-N ')}           ADD 1 TO SEEN.\n")
    if word == "EXTERNAL":
        for name in ("PAYDAY.cbl", "RATES.cbl"):
            parts.change(name, "       WORKING-STORAGE SECTION.\n", "       WORKING-STORAGE SECTION.\n       01  SHARED PIC X(4) EXTERNAL.\n")
    if word == "file":
        parts.change("RATES.cbl", "ASSIGN TO TOTALS", "ASSIGN TO OUTFILE")
    with pytest.raises(Exception, match="both parts open OUTFILE" if word == "file" else word):
        parts.add("PAYDAY")


@pytest.mark.parametrize(
    ("given", "why"),
    [("ASKED", "fewer arguments"), ("A-KEY N", "shorter than its LINKAGE"), ("ASKED A-KEY", "arguments that overlap")],
)
def test_a_call_that_does_not_fit_gives_no_answer(parts: Parts, given: str, why: str) -> None:
    """Here COBOL would read, or change, bytes that are not those of the argument: no guess is made."""
    parts.change("PAYDAY.cbl", "USING ASKED N.", f"USING {given}.")
    parts.add("PAYDAY")
    build = parts.ledger.builds("PAYDAY")[0]
    new = by_translation(parts.ledger, build, Given({"INFILE": NIGHTS["an ordinary night"], "TOTALS": b"K0010000000K0020000050", "OUTFILE": None}))
    assert new.ending == STOPPED and why in new.error


def test_a_part_that_dies_or_hangs_gives_no_answer(parts: Parts) -> None:
    """The other part must not wait for ever, nor take silence for an answer."""
    parts.add("PAYDAY")
    build = parts.ledger.builds("PAYDAY")[0]
    crossing = parts.ledger.folder / "jobs" / "PAY" / "programs" / "payday" / "crossing.py"
    text = crossing.read_text(encoding="utf-8")
    for fault, why in (("os._exit(0)", "without an ending"), ("os.system('sleep 30')", "stopped after 2 seconds")):
        crossing.write_text(
            text.replace("        line = self.coming.readline()\n", f"        line = self.coming.readline()\n        {fault}\n"), encoding="utf-8"
        )
        now = {**build, "translation": executed(crossing.parent, "python", "payday")}
        new = by_translation(parts.ledger, now, Given({"INFILE": NIGHTS["an ordinary night"], "TOTALS": b"K0010000000", "OUTFILE": None}, seconds=2))
        assert new.ending == STOPPED and why in new.error


def test_the_command_line_and_the_report_name_the_part_in_cobol(parts: Parts, run_python) -> None:
    """An auditor must see that a part is still in COBOL, and that the calls between the two are not proved."""

    def ask(*options: str | Path) -> subprocess.CompletedProcess[str]:
        return run_python("-m", "cobolean.migration.cli", options[0], parts.ledger.folder, *options[1:])

    done = ask("add", parts.folder / "PAY.jcl", "--in-cobol", "rounds")
    assert done.returncode == 0 and "Db2" not in done.stderr, done.stderr
    assert "ROUNDS in COBOL" in ask("status").stdout
    report = ask("report").stdout
    assert "ROUNDS stays in COBOL" in report and "compared, not proved" in report
    for option in (["--ibm", "COMPAT"], ["--target", "rust"]):
        assert ask("add", parts.folder / "PAY.jcl", "--in-cobol", "ROUNDS", *option).returncode == 2

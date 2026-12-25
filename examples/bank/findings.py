"""Two questions the batch lets us answer: is a wrong translation caught, and what does the original do that may surprise?"""

import shutil
from collections.abc import Mapping
from pathlib import Path

import records
from engines import Engine, Result, differences
from nightly import Night, play
from translations import Workshop

RIGHT, WRONG = "cbact04c_dis_int_rate, 1200)", "cbact04c_dis_int_rate, 1201)"  # yearly rate in percent -> monthly interest


def planted_bug(workshop: Workshop, data: Mapping[str, bytes], expected: Mapping[str, Result]) -> tuple[list[str], str]:
    """Divide the interest by 1201 instead of 1200 in the Python. Returns what the run shows, and what Lean says."""
    folder = workshop.work / "wrong"
    shutil.rmtree(folder, ignore_errors=True)
    shutil.copytree(workshop.work / "run" / "python", folder)
    program = folder / "INTDRV" / "intdrv.py"
    text = program.read_text(encoding="utf-8")
    if text.count(RIGHT) != 1:
        raise ValueError(f"{program}: the line to change was not found")
    program.write_text(text.replace(RIGHT, WRONG), encoding="utf-8")
    night = Night(Engine("python", folder), workshop.work / "state" / "wrong", data)
    night.post_and_charge()
    lean = workshop.lean_on(workshop.work / "source" / "INTDRV" / "INTDRV.cbl", program) if workshop.prove else "not asked"
    return differences(expected["INTCALC"], night.results["INTCALC"]), lean


def interest_never_charged(results: Mapping[str, Result]) -> dict[str, int]:
    """Accounts whose balance does not receive the interest computed for them, in cents."""
    interest: dict[str, int] = {}
    for r in records.split(results["INTCALC"].files["INTEREST"] or b"", 350):
        account = r[32:132].decode().split("a/c ")[1][:11]
        interest[account] = interest.get(account, 0) + records.cents(r[132:143])
    before, after = (records.split(results[job].files["ACCT"] or b"", 300) for job in ("POSTTRAN", "INTCALC"))
    received = {b[:11].decode(): records.cents(a[12:24]) - records.cents(b[12:24]) for b, a in zip(before, after, strict=True)}
    return {account: due for account, due in interest.items() if received[account] != due}


def report_total(state: Path, results: Mapping[str, Result]) -> tuple[int, int, int]:
    """In cents: the grand total printed, the sum of the transactions listed, and the last transaction."""
    listed = [records.cents(r[132:143]) for r in records.split((state / "TRAN.DAILY").read_bytes(), 350)]
    lines = records.split(results["TRANREPT"].files["REPORT"] or b"", 133)
    line = next(x for x in lines if x.startswith(b"Grand Total")).decode()
    printed = line.rstrip()[line.rindex("..") + 2 :]
    sign = -1 if "-" in printed else 1
    return sign * int("".join(c for c in printed if c.isdigit())), sum(listed), listed[-1]


def replay_everything(
    engines: Mapping[str, Engine], state: Path, data: Mapping[str, bytes], encoding: str = "ascii", **parts: bool
) -> dict[str, dict[str, Result]]:
    """The same night by every engine."""
    return {name: play(Night(engine, state / name, data, encoding), **parts) for name, engine in engines.items()}

"""The file that an auditor reads: what is proved, what was compared, what is assumed, and who decided."""

from __future__ import annotations

from typing import Any

from cobolean.migration.comparison import told
from cobolean.migration.ledger import Entry, Ledger
from cobolean.migration.registering import GNUCOBOL
from cobolean.migration.rules import DIFFERENT, SAME, UNCHECKED, cause, changed_sources, compared_since_the_last_difference, missing, runs, verdict

ASSUMED = """- **The reading of the COBOL.** Two readers written separately agree on the source; both could be wrong in the same way.
- **The models of COBOL and of the target language**, and the libraries that the translation uses. They are tested. Only the calculations of the Python library have a proof of their own.
- **Python, Java or Rust itself, the operating system and the disks.**
- **What a run shows, for the data of that run only.** A case that no compared run met is covered by the proof alone.
"""
BY_GNUCOBOL = """- **GnuCOBOL gives the reference, not IBM.** Nothing here was compared with Enterprise COBOL on z/OS, unless a run below says so.
"""
BY_PRECOMPILER = """- **For EXEC SQL, the original was compiled after a precompiler of Cobolean**, not that of the database, and both sides follow the same table
  of what a statement reads and fills. What the database answers is neither proved nor compared: both programs received the same answers.
"""
LEFT = """The risk is reduced, not zero. What is left:

- a mistake shared by the two readers, the model and the reference compiler;
- a case that no compared run contained, together with a mistake in a part that is tested and not proved;
- results already used by others when a later check finds a difference. The files of every run are kept, so that it can be done again;
- what these tools do not see: an order of jobs that changes, two jobs outside this migration that write the same file, a print or a transfer already sent.
"""
WHO = {"cobol": "COBOL", "both": "both, COBOL kept", "translated": "translation"}


def _cell(text: Any) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ")


def table(head: list[str], rows: list[list[Any]]) -> str:
    """A table of Markdown."""
    lines = [head, ["---"] * len(head), *rows]
    return "\n".join("| " + " | ".join(map(_cell, line)) + " |" for line in lines) + "\n"


def in_cobol(builds: list[Entry]) -> list[str]:
    """The programs that stay in COBOL even when the translation works."""
    return sorted({n for b in builds for n in b.get("part", {}).get("in_cobol", [])})


def row(ledger: Ledger, program: str) -> list[Any]:
    """One line for a program."""
    all_runs = runs(ledger, program)
    verdicts = [verdict(ledger, r) for r in all_runs]
    builds = ledger.builds(program)
    proved = "yes" if all(b["proved"] for b in builds) else "NO"
    counts = [verdicts.count(v) for v in (SAME, DIFFERENT, UNCHECKED)]
    lacks = missing(ledger, program)
    move = "done" if ledger.mode(program) == "translated" else "allowed" if not lacks else f"not yet: {lacks[0]}"
    who = WHO[ledger.mode(program)] + (f", with {', '.join(kept)} in COBOL" if (kept := in_cobol(builds)) else "")
    return [program, who, proved, *counts, move]


HEAD = ["Program", "Who works", "Proved by Lean", "Identical runs", "Different", "Not checked", "Move to the translation"]


def _bytes(run: Entry) -> int:
    """How many bytes were compared: the screen, and the files."""
    side = run["cobol"] or run["translated"]
    screen = side["screen"][1] if run.get("screen_compared", True) else 0
    return screen + sum(c[1] for c in side["files"].values() if c)


def _run_row(ledger: Ledger, run: Entry) -> list[Any]:
    why = cause(ledger, run["run"])
    now = verdict(ledger, run)
    note = f"cause: {why['cause']}, {why['because']} ({why['by']})" if why else "nobody has explained why" if now == DIFFERENT else ""
    if ignored := run.get("ignored"):
        note += " Not compared: " + ", ".join(f"{dd} columns {c}-{c + n - 1}" for dd, columns in ignored.items() for c, n in columns)
    if not run.get("screen_compared", True):
        note += " Screen not compared."
    reference = run.get("source") or ("GnuCOBOL, later" if run["mode"] == "translated" and now != UNCHECKED else "GnuCOBOL" if now != UNCHECKED else "")
    if run.get("replay_of"):
        note += f" Data of run {run['replay_of']}, again."
    times = " / ".join(f"{run[side]['seconds']:.2f}" if run[side] else "-" for side in ("cobol", "translated")) if not run.get("source") else "-"
    return [run["run"], run["when"], run["job"], run["cycle"], reference, run["kept"], f"{_bytes(run):,}", times, now, note.strip()]


def _found(ledger: Ledger, program: str, values: bool) -> str:
    lines = []
    for run in runs(ledger, program):
        checks = ledger.of("checked", run=run["run"])
        for d in checks[-1]["differences"] if checks else run["differences"]:
            lines.append(f"- run {run['run']}: {told(d) if values else d['where']}")
    return "\n".join(["**What differed**", "", *lines, ""]) if lines else ""


def _build(ledger: Ledger, build: Entry) -> str:
    good = compared_since_the_last_difference(ledger, build)
    sources = ", ".join(f"`{name}` {seen[:12]}" for name, seen in build["sources"].items())
    proof = "accepted: for every input, the translation behaves as the COBOL, as modelled in Lean" if build["proved"] else "**no proof**"
    lines = [f"- In job {build['job']}" + (f", with PARM `{build['parm']}`" if build["parm"] is not None else "") + f", in {build['target']}"]
    lines += [f"- Sources: {sources}", f"- Registration: {build['id'][:16]}", f"- Proof: {proof}"]
    if sql := build.get("sql"):
        lines += [f"- {len(sql['statements'])} SQL statements: their order and every value sent were compared; the database worked once a run."]
    if part := build.get("part"):
        kept, moved = ", ".join(part["in_cobol"]), ", ".join(part["translated"])
        lines += [f"- **{kept} stays in COBOL**; {moved} is translated, and only this part is under the proof, whatever the COBOL answers."]
        lines += ["- The calls between the two parts, their arguments and their return codes were compared, not proved."]
    lines += [f"- Identical runs in a row, on different data: {len({r['entry'] for r in good})}"]
    lines += [f"- **Changed since: {f}**" for f in changed_sources(build)]
    return "\n".join(lines) + "\n"


def _program(ledger: Ledger, program: str, values: bool) -> str:
    moves = [[m["when"], WHO[m["mode"]], m["by"], m["because"]] for m in ledger.of("mode", program=program)]
    lacks = missing(ledger, program)
    parts = [f"## {program}\n", f"Works now: **{WHO[ledger.mode(program)]}**.\n", "**What is registered**\n"]
    parts += [_build(ledger, b) for b in ledger.builds(program)]
    parts += ["**Who decided**\n", table(["When (UTC)", "Who works", "Decided by", "Reason"], moves) if moves else "Nobody yet: the COBOL works.\n"]
    head = ["Run", "When (UTC)", "Job", "Cycle", "Compared with", "Results kept", "Bytes", "Seconds, COBOL / translation", "Verdict", "Note"]
    all_runs = runs(ledger, program)
    parts += ["**What was compared**\n", table(head, [_run_row(ledger, r) for r in all_runs]) if all_runs else "Nothing yet.\n"]
    parts += [_found(ledger, program, values)]
    if ledger.mode(program) != "translated" and lacks:
        parts += ["**What is missing before a move**\n", "\n".join(f"- {x}" for x in lacks) + "\n"]
    return "\n".join(p for p in parts if p)


def report(ledger: Ledger, values: bool = False) -> str:
    """The whole file, in Markdown."""
    programs, policy = ledger.programs(), ledger.policy
    rule = f"a proof accepted by Lean, {policy['runs']} identical runs in a row on different data, no difference left without an explanation"
    rule += f", and an identical run for each of: {', '.join(policy['cycles'])}" if policy["cycles"] else ""
    assumed = ASSUMED + (BY_GNUCOBOL if any(b["reference"] == GNUCOBOL for b in ledger.builds()) else "")
    assumed += BY_PRECOMPILER if any("sql" in b for b in ledger.builds()) else ""
    clocks = "" if all(r["clock"] for r in ledger.of("run")) else "- **Some runs did not have a fixed time.** Each program read the clock by itself.\n"
    parts = [
        "# Migration file\n",
        f"Written from a journal of {len(ledger.entries)} entries, whose chain is intact. Last fingerprint, to keep elsewhere:\n\n`{ledger.last}`\n",
        table(HEAD, [row(ledger, p) for p in programs]),
        f"**The rule for a move**, written on {policy['when']} before any run: {rule}.\n",
        "## How to read this\n",
        "- **Proved**: checked by Lean for every input, on models of COBOL and of the target language.",
        "- **Compared**: both programs ran on the same files at the same time; the return code, the screen and every byte of every file were compared.",
        "- **Assumed**: neither proved nor compared here. Listed at the end.\n",
        *(_program(ledger, p, values) for p in programs),
        "## What is assumed\n",
        assumed + clocks,
        "## What can still go wrong\n",
        LEFT,
    ]
    return "\n".join(parts)

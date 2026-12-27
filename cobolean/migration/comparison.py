"""What differs between two runs of a program: how it ended, its screen, and every byte of every file."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from typing import Any

STOPPED = "stopped"  # no answer: exit code 77, a crash, too long
SHOWN = 24


@dataclass
class Outcome:
    """All that a run leaves behind."""

    ending: str  # `code 4`, `abend` or `stopped`
    screen: bytes = b""
    error: str = ""
    files: dict[str, bytes | None] = field(default_factory=dict)  # DD name -> content, None when there is no file
    others: list[str] = field(default_factory=list)  # files that no DD statement names
    seconds: float = 0.0
    sql: list[Any] | None = None  # the SQL statements, with their values and their answers: see desk.py

    @property
    def ended(self) -> bool:
        """With a return code."""
        return self.ending.startswith("code ")


def shown(content: bytes) -> str:
    """A few bytes, as text when they are text."""
    text = content.decode("latin-1")
    return repr(text)[1:-1] if all(" " <= c <= "~" or c == "\n" for c in text) else f"hex {content.hex()}"


def _place(at: int, about: Mapping[str, Any]) -> tuple[int, int]:
    """The record and the column of a byte. In a file of variable records there is only the place in the file."""
    size = about["lrecl"][-1] if about.get("recfm") == "F" and not about.get("print") else 0
    return (at // size + 1, at % size + 1) if size else (0, at + 1)


def _hidden(content: bytes, about: Mapping[str, Any], ignored: Sequence[tuple[int, int]]) -> bytes:
    """The content without the columns that nobody can compare, such as the time when a record was written."""
    size = about["lrecl"][-1]
    hidden = bytearray(content)
    for column, length in ignored:
        for start in range(column - 1, len(hidden), size):
            end = min(start + length, len(hidden))
            hidden[start:end] = b"?" * (end - start)
    return bytes(hidden)


def _found(what: str, where: str, values: str = "") -> dict[str, str]:
    """The values are apart: they are the data of somebody, and a report does not need them."""
    return {"what": what, "where": where, "values": values}


def told(found: Mapping[str, str]) -> str:
    """A difference for the people who run the job."""
    return f"{found['where']}: {found['values']}" if found["values"] else found["where"]


def difference(name: str, expected: bytes | None, got: bytes | None, about: Mapping[str, Any]) -> dict[str, str] | None:
    """The first byte that differs, with its record and its field."""
    if expected == got:
        return None
    if expected is None or got is None:
        return _found(name, f"{name}: {'written by the translation only' if expected is None else 'not written by the translation'}")
    at = next((i for i, (a, b) in enumerate(zip(expected, got, strict=False)) if a != b), min(len(expected), len(got)))
    record, column = _place(at, about)
    fields = [f for f in about.get("fields", []) if record and f[1] < column <= f[1] + f[2]]
    start, size = (at - column + 1 + fields[0][1], fields[0][2]) if fields and fields[0][2] <= SHOWN else (max(at - SHOWN // 2, at - column + 1), SHOWN)
    where = f"record {record}, column {column}" if record else f"byte {at + 1}"
    where += f", field {fields[0][0]}" if fields and fields[0][0] else ""
    a, b = (shown(x[start : start + size]) for x in (expected, got))
    text = f"{name}: {where}"
    if len(expected) != len(got):
        text += f" ({len(expected):,} bytes against {len(got):,})"
    elif record:
        size = about["lrecl"][-1]
        wrong = sum(expected[i : i + size] != got[i : i + size] for i in range(0, len(expected), size))
        text += f" ({wrong:,} of {len(expected) // size:,} records differ)"
    return _found(name, text, f"{a or 'the end'} in COBOL, {b or 'the end'} in the translation")


def _sql(cobol: Outcome, translated: Outcome) -> list[dict[str, str]]:
    """The first statement that differs. After it, the two programs no longer receive the same answers."""
    if cobol.sql is None or translated.sql is None:
        return []
    ours, theirs = ([a[:2] for a in side.sql or []] for side in (cobol, translated))
    n = next((k for k, (a, b) in enumerate(zip(ours, theirs, strict=False)) if a != b), min(len(ours), len(theirs)))
    if n == len(ours) == len(theirs):
        return []
    a, b = (side[n] if n < len(side) else None for side in (ours, theirs))
    if a and b and a[0] == b[0]:
        k = next(k for k, (x, y) in enumerate(zip(a[1], b[1], strict=True)) if x != y)
        values = " in COBOL, ".join(shown(x[1][k].encode("latin-1")) for x in (a, b)) + " in the translation"
        return [_found("SQL", f"SQL statement {n + 1}, value {k + 1} of {a[0][4:60]}", values)]
    said = " in COBOL, ".join(x[0][4:60] if x else "none" for x in (a, b)) + " in the translation"
    return [_found("SQL", f"SQL statement {n + 1}: {said}")]


def differences(
    cobol: Outcome, translated: Outcome, files: Mapping[str, Any], ignored: Mapping[str, Sequence[tuple[int, int]]] | None = None
) -> list[dict[str, str]]:
    """Empty when nothing differs. A translation that gave no answer is a difference like another."""
    asked = _sql(cobol, translated)
    if translated.ending == STOPPED:
        return [*asked, _found("ending", f"the translation gave no answer, COBOL ended with {cobol.ending}", translated.error.strip()[-300:])]
    found: list[dict[str, str] | None] = [*asked]
    if cobol.ending != translated.ending:
        found.append(_found("ending", f"ending: {cobol.ending} in COBOL, {translated.ending} in the translation"))
    found.append(difference("screen", cobol.screen, translated.screen, {}))
    for dd, about in files.items():
        a, b = cobol.files.get(dd), translated.files.get(dd)
        if columns := (ignored or {}).get(dd):
            a, b = (x if x is None else _hidden(x, about, columns) for x in (a, b))
        found.append(difference(dd, a, b, about))
    for run, who in ((cobol, "COBOL"), (translated, "the translation")):
        found += [_found(name, f"{name}: written by {who}, and no DD statement names it") for name in run.others]
    return [f for f in found if f]

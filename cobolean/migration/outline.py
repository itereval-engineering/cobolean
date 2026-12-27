"""What must be known of a program that stays in COBOL: its arguments and its files. The rest is not read, so it may hold anything."""

from __future__ import annotations

import re
from pathlib import Path

from cobolean.jcl.programs import files_of
from cobolean.loading import ReadOptions, tokens, words
from cobolean.migration.ledger import MigrationError
from cobolean.parser import Program, parse
from cobolean.parser.model import Item, has_pointer
from cobolean.refusals import explain
from cobolean.source import Tok, Unsupported

MODES = {"INPUT", "OUTPUT", "I-O", "EXTEND"}
GIVEN = {"USING": "INPUT", "GIVING": "OUTPUT"}


def program_ids(source: Path) -> list[str]:
    """The programs that a source holds."""
    return [n.upper() for n in re.findall(r"PROGRAM-ID\s*\.\s*[\"']?([\w$#@-]+)", source.read_bytes().decode("latin-1"), re.I)]


def _procedure(toks: list[Tok]) -> int:
    """The place of PROCEDURE DIVISION."""
    for k, t in enumerate(toks[:-1]):
        if t.kind == "word" and t.text == "PROCEDURE" and toks[k + 1].text == "DIVISION":
            return k
    raise MigrationError("no PROCEDURE DIVISION")


def called(toks: list[Tok], known: set[str]) -> list[str]:
    """The programs of this folder that a program may call. After a CALL of a field, any literal may be the name."""
    calls = [toks[k + 1] for k, t in enumerate(toks[:-1]) if t.kind == "word" and t.text == "CALL"]
    named = [t for t in toks if t.kind == "str"] if any(t.kind != "str" for t in calls) else calls
    return list(dict.fromkeys(n for t in named if (n := t.text.strip().upper()) in known))


def _names(toks: list[Tok], k: int, files: set[str]) -> list[str]:
    """The files named from here on."""
    found = []
    while k < len(toks) and (toks[k].text in files or toks[k].text == ","):
        found += [toks[k].text] * (toks[k].text in files)
        k += 1
    return found


def _on_files(toks: list[Tok], files: set[str]) -> str:
    """The statements that say how each file is used: OPEN, SORT and WRITE with a line of a printer."""
    found, mode, printed = [], "", ""
    inside = False
    for k, t in enumerate(toks):
        if t.kind != "word":
            if t.kind == "dot":
                inside, mode, printed = False, "", ""
            continue
        if t.text in ("OPEN", "SORT", "MERGE", "WRITE"):
            inside, mode, printed = t.text != "WRITE", "", toks[k + 1].text if t.text == "WRITE" else ""
        elif inside and t.text in MODES:
            mode = t.text
        elif inside and t.text in GIVEN:
            found += [f"OPEN {GIVEN[t.text]} {f}." for f in _names(toks, k + 1, files)]
        elif mode and t.text in files:
            found.append(f"OPEN {mode} {t.text}.")
        elif printed and t.text in ("AFTER", "BEFORE") and toks[k - 1].text != "TEST":
            found.append(f"WRITE {printed} AFTER 1.")
            printed = ""
    return "\n".join(dict.fromkeys(found))


def _without_storage(head: list[Tok]) -> list[Tok]:
    """The program without the data of its own, when they cannot be read: neither its files nor its arguments need them."""
    skipped = {"WORKING-STORAGE", "LOCAL-STORAGE", "SCREEN", "REPORT", *["LINKAGE"] * all(t.text != "USING" for t in head[_procedure(head) :])}
    kept: list[Tok] = []
    own: list[Tok] = []
    inside = False
    for k, t in enumerate(head):
        if t.kind == "word" and (t.text == "PROCEDURE" or k + 1 < len(head) and head[k + 1].text == "SECTION"):
            inside = t.text in skipped
        (own if inside else kept).append(t)
    out, k = [], 0
    while k < len(kept):  # FILE STATUS IS NAME
        if kept[k].text == "STATUS" and kept[k].kind == "word":
            out = out[:-1] if out[-1].text == "FILE" else out
            k += 3 if kept[k + 1].text == "IS" else 2
            continue
        out.append(kept[k])
        k += 1
    names = {t.text for t in own if t.kind == "word"}
    if moved := next((t.text for n, t in enumerate(out) if t.text in names and "ASSIGN" in [x.text for x in out[max(0, n - 2) : n]]), ""):
        raise MigrationError(f"a file is assigned to {moved}, whose value is not known before the run")
    return out


def _parsed(source: Path, toks: list[Tok]) -> Program:
    try:
        program = parse(toks, lambda _: None, None)
    except Unsupported as refusal:
        raise MigrationError(f"{source.name}: its data cannot be read: {refusal}") from None
    if program.issues:
        raise MigrationError(f"{source.name}: its data cannot be read: {'; '.join(explain(program.issues)[:4])}")
    return program


def outline(source: Path, options: ReadOptions) -> Program:
    """The program with its data, and only the statements that say how it uses its files."""
    toks = tokens(source, options)
    k = _procedure(toks)
    end = next(n for n in range(k, len(toks)) if toks[n].kind == "dot")
    if any(t.text in ("RETURNING", "GIVING", "VALUE") for t in toks[k:end]):
        raise MigrationError(f"{source.name}: PROCEDURE DIVISION with BY VALUE or RETURNING, which cannot cross")
    files = {toks[n + 1].text for n, t in enumerate(toks[:k]) if t.text == "FD"}
    head, uses = toks[: end + 1], words(f"COBOLEAN-FILES.\n{_on_files(toks[end:], files)}\nGOBACK.\n", True, False)
    try:
        return _parsed(source, [*head, *uses])
    except MigrationError:
        return _parsed(source, [*_without_storage(head), *uses])


def _depends(item: Item) -> bool:
    return bool(item.odo or item.length_field) or any(map(_depends, item.children))


def arguments(program: Program, name: str) -> list[int]:
    """The size of each argument."""
    found = []
    for wanted in program.using:
        item = next(x for x in program.linkage if x.cob == wanted)
        if has_pointer(item):
            raise MigrationError(f"{name}: its argument {wanted} holds an address, which means nothing on the other side")
        if _depends(item):
            raise MigrationError(f"{name}: its argument {wanted} has a size that changes, which cannot cross")
        found.append(item.size)
    return found


def files(program: Program, name: str) -> dict:
    """What it says of its files, by DD name."""
    return files_of(program, name, 0)

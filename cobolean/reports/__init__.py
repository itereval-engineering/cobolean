"""The Report Writer, replaced by the ordinary COBOL that prints the same reports."""

from __future__ import annotations

from cobolean.reports.description import Report, refused
from cobolean.reports.endless import Endless
from cobolean.reports.entries import Entries
from cobolean.reports.limits import check
from cobolean.reports.removed import removed
from cobolean.reports.text import Names, cobol
from cobolean.reports.verbs import Verbs
from cobolean.source import Tok

__all__ = ["has_reports", "only_the_rest", "without_reports"]

SECTIONS = ("FILE", "WORKING-STORAGE", "LOCAL-STORAGE", "LINKAGE", "REPORT", "SCREEN", "COMMUNICATION")
VERBS = ("INITIATE", "GENERATE", "TERMINATE")


def has_reports(toks: list[Tok]) -> bool:
    """Is there a REPORT SECTION?"""
    return section(toks, "REPORT") is not None


def section(toks: list[Tok], name: str) -> tuple[int, int] | None:
    """Where the entries of a section of the DATA DIVISION are."""
    heads = [i for i in range(len(toks) - 1) if toks[i + 1].text == "SECTION" and toks[i].text in SECTIONS and toks[i].kind == "word"]
    start = next((i for i in heads if toks[i].text == name), None)
    if start is None:
        return None
    heads += [i for i in range(start, len(toks)) if toks[i].text == "PROCEDURE" and toks[i].kind == "word"]
    return start + 3, min([i for i in heads if i > start], default=len(toks))


def only_the_rest(toks: list[Tok]) -> list[Tok]:
    """The program with nothing about its reports, when they are refused."""
    where = section(toks, "REPORT")
    return removed(toks, where, VERBS) if where else toks


def without_reports(toks: list[Tok]) -> list[Tok]:
    """The same program without its REPORT SECTION."""
    where = section(toks, "REPORT")
    if where is None:
        return toks
    if any(t.text == "DECIMAL-POINT" for t in toks[: where[0]]):
        raise refused("DECIMAL-POINT IS COMMA", toks[where[0]].line)
    before, after = toks[: where[0] - 3], toks[where[1] :]
    reports = Entries(toks[where[0] : where[1]], constants(before)).reports()
    if not reports:
        return before + after
    names = Names(toks)
    written = []
    for r in reports:
        check(r)
        known(r, after)
        v = (Verbs if r.limit else Endless)(r, names, [declared(before + after, c, r.line) for c in r.controls])
        before = with_file(before, v)
        written.append(v)
    if len({t for v in written for t in v.generate}) < sum(len(v.generate) for v in written):
        raise refused("DETAIL groups of one name", reports[0].line)
    after = with_statements(after, written)
    data = [t for v in written for t in v.storage()]
    paragraphs = [t for v in written for t in v.write()]
    at = section(before, "WORKING-STORAGE")
    if at is None:
        before, at = [*before, *cobol(reports[0].line, "WORKING-STORAGE SECTION.\n")], (0, len(before) + 3)
    return before[: at[1]] + data + before[at[1] :] + at_the_end(after, paragraphs, names, reports[0].line)


def constants(toks: list[Tok]) -> dict[str, Tok]:
    """The texts that entries of level 78 name."""
    found = {}
    for level, name, value, text, end in zip(toks, toks[1:], toks[2:], toks[3:], toks[4:], strict=False):
        if level.text == "78" and value.text == "VALUE" and text.kind == "str" and end.kind == "dot":
            found[name.text] = text
    return found


def known(r: Report, procedure: list[Tok]) -> None:
    """The entries of the report are used by its own statements only."""
    if any(not g.name for g in r.of("DE")):
        raise refused("DETAIL without a name", r.line)
    own = {i.name for _, i in r.items() if i.name} | {g.name for g in r.groups if g.kind != "DE" and g.name}
    for t in [*procedure, *(t for _, i in r.items() if i.kind == "SOURCE" for t in i.given[0])]:
        if t.kind == "word" and t.text in own:
            raise refused("entry of the report used elsewhere", t.line, t.text)


def declared(toks: list[Tok], control: list[Tok], line: int) -> list[Tok]:
    """The clauses that give a control its type."""
    if len(control) > 1:
        raise refused("control with a qualifier or a subscript", line, control[0].text)
    found = [i for i in range(1, len(toks) - 1) if toks[i].text == control[0].text and toks[i - 1].kind == "num" and toks[i - 2].kind == "dot"]
    if len(found) != 1:
        raise refused("control that is not a single field", line, control[0].text)
    i, clauses = found[0] + 1, []
    while i < len(toks) and toks[i].kind != "dot":
        if toks[i].text in ("VALUE", "VALUES"):
            break
        clauses.append(toks[i])
        i += 1
    if not any(t.kind == "pic" for t in clauses) or any(t.text in ("OCCURS", "REDEFINES", "EXTERNAL", "GLOBAL") for t in clauses):
        raise refused("control that is not a simple field", line, control[0].text)
    return clauses


def with_file(toks: list[Tok], v: Verbs) -> list[Tok]:
    """The file of the report becomes a LINE SEQUENTIAL file with records."""
    r = v.r
    at = [i for i in range(len(toks)) if toks[i].text in ("REPORT", "REPORTS") and any(t.text == r.name for t in toks[i + 1 : i + 3])]
    if len(at) != 1:
        raise refused("report without its file", r.line, r.name)
    fd = max(i for i in range(at[0]) if toks[i].text == "FD")
    end = next(i for i in range(at[0], len(toks)) if toks[i].kind == "dot")
    clauses = [t for t in toks[at[0] + 1 : end] if t.text not in ("IS", "ARE")]
    if clauses[0].text != r.name or len(clauses) > 1 and clauses[1].text not in ("RECORD", "LABEL", "BLOCK", "RECORDING", "DATA"):
        raise refused("file of several reports", r.line)
    if end + 1 < len(toks) and toks[end + 1].kind == "num":
        raise refused("file with a report and records", toks[end + 1].line)
    name = toks[fd + 1]
    entry = [*toks[fd : fd + 2], *cobol(name.line, "."), *v.file_records()]
    return selected(toks[:fd], name.text, name.line) + entry + toks[end + 1 :]


def selected(toks: list[Tok], file: str, line: int) -> list[Tok]:
    """SELECT with ORGANIZATION LINE SEQUENTIAL: GnuCOBOL writes the lines of a report as a text."""
    start = next((i for i in range(len(toks) - 2) if toks[i].text == "SELECT" and file in (toks[i + 1].text, toks[i + 2].text)), None)
    if start is None:
        raise refused("report without its file", line, file)
    end = next(i for i in range(start, len(toks)) if toks[i].kind == "dot")
    kept: list[Tok] = []
    for t in toks[start:end]:
        if t.text == "SEQUENTIAL" and not (kept[-1].text in ("MODE", "ACCESS") or kept[-1].text == "IS" and kept[-2].text in ("MODE", "ACCESS")):
            while kept[-1].text in ("LINE", "RECORD", "BINARY", "IS", "ORGANIZATION", "ORGANISATION"):
                kept.pop()
            continue
        kept.append(t)
    if any(t.text in ("INDEXED", "RELATIVE", "PRINTER", "LINE") for t in kept):
        raise refused("organization of the file", line, file)
    return toks[:start] + kept + cobol(toks[end].line, "ORGANIZATION IS LINE SEQUENTIAL") + toks[end:]


def with_statements(toks: list[Tok], written: list[Verbs]) -> list[Tok]:
    """INITIATE, GENERATE and TERMINATE become PERFORM; the counters get their names."""
    out: list[Tok] = []
    i = 0
    targets: dict[tuple[str, str], str] = {}
    for v in written:
        targets |= {("INITIATE", v.r.name): v.initiate, ("TERMINATE", v.r.name): v.terminate}
        targets |= {("GENERATE", name): paragraph for name, paragraph in v.generate.items()}
    while i < len(toks):
        t = toks[i]
        if t.kind == "word" and t.text in VERBS:
            start = i
            i += 1
            while i < len(toks) and (t.text, toks[i].text) in targets:
                out += cobol(t.line, f"PERFORM {targets[t.text, toks[i].text]}")
                i += 1
            if i == start + 1:
                raise refused(f"{t.text} of what is not a {'DETAIL' if t.text == 'GENERATE' else 'report'}", t.line, toks[i].text if i < len(toks) else "")
            continue
        if t.kind == "word" and t.text in ("LINE-COUNTER", "PAGE-COUNTER"):
            of = toks[i + 2].text if toks[i + 1].text in ("OF", "IN") else ""
            v = next((v for v in written if v.r.name == of or not of and len(written) == 1), None)
            if v is None:
                raise refused("counter that several reports have", t.line, t.text)
            if t.text == "PAGE-COUNTER" and not v.r.limit:
                raise refused("PAGE-COUNTER without a PAGE clause", t.line)
            out += cobol(t.line, v.at if t.text == "LINE-COUNTER" else v.page)
            i += 3 if of else 1
            continue
        if t.text == "REPORTING" or t.text == "SUPPRESS":
            raise refused("USE BEFORE REPORTING", t.line)
        out.append(t)
        i += 1
    return out


def at_the_end(toks: list[Tok], paragraphs: list[Tok], names: Names, line: int) -> list[Tok]:
    """The paragraphs go after the last one of the program, which must not run into them."""
    end = next((i for i in range(len(toks) - 1) if toks[i].text == "END" and toks[i + 1].text == "PROGRAM"), len(toks))
    point = [] if end and toks[end - 1].kind == "dot" else cobol(line, ".")
    guard = cobol(line, f"{names.new('REPORT-WRITER')} SECTION.\n{names.new('END-OF-THE-PROGRAM')}.\nGOBACK.\n")
    return toks[:end] + point + guard + paragraphs + toks[end:]

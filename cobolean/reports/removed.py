"""A program without what is about its reports, to find what else blocks it once a report is refused."""

from __future__ import annotations

from cobolean.reports.text import cobol
from cobolean.source import Tok

COUNTERS = ("LINE-COUNTER", "PAGE-COUNTER")


def removed(toks: list[Tok], entries: tuple[int, int], verbs: tuple[str, ...]) -> list[Tok]:
    """`entries`: where those of the REPORT SECTION are."""
    out: list[Tok] = []
    kept = toks[: entries[0] - 3] + toks[entries[1] :]
    i = 0
    while i < len(kept):
        t = kept[i]
        if t.kind == "word" and t.text in ("REPORT", "REPORTS") and in_fd(out):
            i = next((j for j in range(i, len(kept)) if kept[j].kind == "dot"), len(kept))
            out += cobol(t.line, ".\n01 FILLER PIC X")
            continue
        if t.kind == "word" and t.text in verbs and i + 1 < len(kept):
            out += cobol(t.line, "CONTINUE")
            i += 2
            continue
        out += cobol(t.line, "ZERO") if t.kind == "word" and t.text in COUNTERS else [t]
        i += 1
    return out


def in_fd(toks: list[Tok]) -> bool:
    """Is the entry that is being read an FD?"""
    start = next((i for i in range(len(toks) - 1, -1, -1) if toks[i].kind == "dot"), -1)
    return start + 1 < len(toks) and toks[start + 1].text == "FD"

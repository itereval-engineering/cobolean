"""The clause LINAGE, and what GnuCOBOL 3.1.2 does with it: a page has its lines, then the empty ones of its margins."""

from __future__ import annotations

from dataclasses import dataclass, replace

from cobolean.second_reading.words import CannotRead, Word

COUNTER = "LINAGE-COUNTER"


@dataclass(frozen=True)
class Page:
    """The numbers of LINAGE."""

    lines: int = 0
    footing: int = 0
    top: int = 0
    bottom: int = 0


@dataclass(frozen=True)
class Turn:
    """What a WRITE does: the empty lines before the record, the ends of line after it, the next line, and whether the page ends."""

    before: int
    after: int
    counter: int
    ends: bool


def page_of(fd: list[Word]) -> Page | None:
    """`fd`: the words of the entry of a file."""
    texts = [str(w) for w in fd]
    if "LINAGE" not in texts:
        return None
    page, part = Page(), "lines"
    for w in fd[texts.index("LINAGE") + 1 :]:
        if str(w) in ("FOOTING", "TOP", "BOTTOM"):
            part = str(w).lower()
        elif w.kind == "num" and w.text.isdigit() and part:
            page, part = replace(page, **{part: int(w.text)}), ""
        elif str(w) not in ("IS", "LINE", "LINES", "WITH", "AT"):
            if part:
                raise CannotRead(w.line, "LINAGE given by a field")
            break
    return page


def turn(page: Page, counter: int, top: int, after: bool, lines: int | None) -> Turn:
    """WRITE at the line `counter` with `top` empty lines not written yet. `after`: AFTER ADVANCING; `lines`: None for PAGE."""
    past = lines is None or counter + lines > page.lines
    empty = page.lines - counter + page.bottom + page.top if past else max((lines or 0) - 1, 0)
    there = page.lines + 1 if past else counter + (lines or 0)
    ends = lines is not None and (past or 0 < page.footing <= there)
    return Turn(top + empty * after, 1 + empty * (not after), 1 if past else there, ends)


def pages_differ(mine: Page | None, theirs: dict) -> bool:
    given = theirs.get("page")
    found = Page(given["LINES"], given["FOOTING"], given["TOP"], given["BOTTOM"]) if given else None
    return mine != found

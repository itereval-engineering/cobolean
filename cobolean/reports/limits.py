"""Reports whose pages GnuCOBOL lays out in a way that is not followed here."""

from __future__ import annotations

from itertools import pairwise

from cobolean.reports.description import Group, Report, refused


def check(r: Report) -> None:
    """Refuse a report that is not in the part that was compared with GnuCOBOL."""
    groups(r)
    if r.limit:
        fixed_groups(r)
        body_groups(r)
    else:
        endless(r)
    totals(r)
    if r.width and any(i.end > r.width + 1 for _, i in r.items()):
        raise refused("item past the last column", r.line)
    for g in r.groups:
        for x in g.lines:
            if any(a.end > b.column for a, b in pairwise(x.items)):
                raise refused("VALUE that runs into the next item", x.line)


def groups(r: Report) -> None:
    """Which groups the report has."""
    for kind in ("RH", "PH", "PF", "RF"):
        r.one(kind)
    if not r.of("DE"):
        raise refused("no DETAIL group", r.line)
    if len(r.of("CH")) > 1:  # GnuCOBOL prints them from the last control to the first one
        raise refused("several CONTROL HEADING groups", r.of("CH")[1].line)
    if r.of("CH") and not r.of("CH")[0].level:  # GnuCOBOL never prints it
        raise refused("CONTROL HEADING FINAL", r.of("CH")[0].line)
    levels = [g.level for g in r.of("CF")]
    if len(set(levels)) < len(levels):
        raise refused("two CONTROL FOOTING groups of one control", r.line)
    for level in range(1, len(r.controls) + 1):
        if level not in levels + [g.level for g in r.of("CH")]:  # cobc writes a C program that does not compile
            raise refused("control without a heading or a footing", r.line)


def endless(r: Report) -> None:
    """Without a PAGE clause, GnuCOBOL starts a new page before each line, and writes its headings, its footings and the items
    of GROUP INDICATE again."""
    if r.one("PH") or r.one("PF"):
        raise refused("PAGE HEADING or PAGE FOOTING without a PAGE clause", r.line)
    if any(i.given[0][0].text == "PAGE-COUNTER" for _, i in r.items()):
        raise refused("PAGE-COUNTER without a PAGE clause", r.line)
    if any(g.after for g in r.groups):
        raise refused("NEXT GROUP without a PAGE clause", r.line)
    if joined := next((x for g in r.groups for x in g.lines if x.joined), None):  # INITIATE fails: "LINE 1 exceeds PAGE LIMIT"
        raise refused("LINE and COLUMN in one entry without a PAGE clause", joined.line)
    if g := r.one("RF"):
        if not all(x.relative for x in g.lines):
            raise refused("REPORT FOOTING at a line number", g.line)
        line_counter(g)
    for g in r.of("CH") + r.of("DE") + r.of("CF"):
        relative(g)
    for _, i in r.items():
        i.once = False  # GROUP INDICATE prints on each new page


def fixed_groups(r: Report) -> None:
    """The groups that have their place in the page."""
    at = r.heading - 1
    for kind in ("RH", "PH"):
        g = r.one(kind)
        if g is None:
            continue
        if not rises(g) or not g.lines[0].relative and g.lines[0].number <= at:
            raise refused("heading that does not start at a line number after the one before", g.line)
        at = g.last
    if at >= r.first:
        raise refused("heading that reaches FIRST DETAIL", r.line)
    if g := r.one("PF"):
        if g.lines[0].relative or not rises(g) or g.lines[0].number <= r.last or g.last > r.limit:
            raise refused("PAGE FOOTING that is not at a line number after LAST DETAIL", g.line)
    if g := r.one("RF"):
        if not all(x.relative for x in g.lines) or g.height > r.limit:
            raise refused("REPORT FOOTING at a line number, or longer than the page", g.line)
        line_counter(g)  # 0, or the size of the page
    if r.one("PF") and r.last - 2 + tallest(r) >= r.limit:
        for g in r.of("PH") + r.of("PF"):
            line_counter(g)
    for g in r.groups:
        if g.kind != "CF" and g.after:
            raise refused("NEXT GROUP of a group that is not a CONTROL FOOTING", g.line)


def line_counter(g: Group) -> None:
    """Refuse a group that prints the LINE-COUNTER where GnuCOBOL has another value than the line."""
    if any(i.given[0][0].text == "LINE-COUNTER" for x in g.lines for i in x.items):
        raise refused(f"LINE-COUNTER in {WHERE[g.kind]}", g.line)


def rises(g: Group) -> bool:
    """Is each line after the one before?"""
    at = 0
    for x in g.lines:
        if not x.relative and x.number <= at:
            return False
        at = at + x.number if x.relative else x.number
    return True


def body_groups(r: Report) -> None:
    """The groups that follow each other in the page."""
    room = r.last - r.first + 1
    heading = r.of("CH")[0].height if r.of("CH") else 0
    for g in r.of("CH") + r.of("DE") + r.of("CF"):
        relative(g)
        if r.follows and any(x.number > 1 for x in g.lines):
            raise refused("LINE PLUS 2 or more without FIRST DETAIL", g.line)
        if g.height > room:
            raise refused("group that does not fit in a page", g.line)
    for g in r.of("DE"):
        if heading + max(needed(g), g.height) > room:
            raise refused("first group that does not fit in a page", g.line)
    for g in r.of("CF"):
        if not g.after:
            continue
        if any(len(d.lines) > 1 for d in r.of("DE")):
            raise refused("NEXT GROUP before a DETAIL of several lines", g.line)
        if r.limit < r.last + g.after + tallest(r) + 2 or lost_footing(r):
            raise refused("NEXT GROUP near the end of the page", g.line)


def relative(g: Group) -> None:
    """Refuse a group of the body at a line of the page."""
    if not all(x.relative for x in g.lines):
        raise refused("body group at a line number", g.line)


def needed(g: Group) -> int:
    """The lines that GnuCOBOL wants below the last one, before it starts a DETAIL."""
    return 1 + (sum(x.number for x in g.lines if x.number > 1) if len(g.lines) > 1 else 0)


def tallest(r: Report) -> int:
    """The largest number of a LINE PLUS clause in the body."""
    return max(x.number for g in r.groups if g.kind in ("CH", "DE", "CF") for x in g.lines)


def lost_footing(r: Report) -> bool:
    """Can the next line be past the PAGE FOOTING? GnuCOBOL then writes a page without a body."""
    pf = r.one("PF")
    return pf is not None and r.last - 1 + tallest(r) > pf.lines[0].number


def totals(r: Report) -> None:
    """SUM: of fields of the program, or of the totals of a control below."""
    named: dict[str, Group] = {}
    for g, i in r.items():
        if i.kind == "SUM" and i.name:
            if i.name in named:
                raise refused("two totals of one name", g.line, i.name)
            named[i.name] = g
    for g, i in r.items():
        if i.kind != "SUM":
            continue
        if g.kind != "CF":
            raise refused("SUM outside a CONTROL FOOTING", g.line)
        for s in i.given:
            below = named.get(s[0].text)
            if below is not None and (len(s) > 1 or below.level <= g.level):
                raise refused("SUM of a total that is not of a control below", g.line, s[0].text)


WHERE = {"RF": "the REPORT FOOTING", "PH": "a PAGE HEADING, when a line can be a page below", "PF": "a PAGE FOOTING, when a line can be a page below"}

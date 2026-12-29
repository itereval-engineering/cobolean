"""INITIATE, GENERATE and TERMINATE as paragraphs."""

from __future__ import annotations

from cobolean.reports.description import COUNTERS, Group, Report
from cobolean.reports.limits import needed
from cobolean.reports.pages import Pages
from cobolean.reports.text import Names, cobol
from cobolean.source import Tok


class Verbs(Pages):
    """The paragraphs of the three statements, and the controls."""

    def __init__(self, r: Report, names: Names, pictures: list[list[Tok]]) -> None:
        super().__init__(r, names)
        self.pictures = pictures  # the clauses that declare each control
        self.started = self.flag("STARTED")
        self.back, self.forth = (f" SUBTRACT 1 FROM {self.at}", f" ADD 1 TO {self.at}") if r.limit else ("", "")
        self.broken = self.counter("CONTROL-BREAK") if r.controls else ""
        self.old = [names.new(f"{r.name}-OLD-{c[0].text}") for c in r.controls]
        self.new = [names.new(f"{r.name}-NEW-{c[0].text}") for c in r.controls]
        self.skip_unknown = names.new(f"{r.name}-NEXT-GROUP-AT-LAST-DETAIL") if self.skipped else ""
        self.initiate, self.terminate = names.new(f"{r.name}-INITIATE"), names.new(f"{r.name}-TERMINATE")
        self.generate = {g.name: names.new(f"{r.name}-GENERATE-{g.name}") for g in r.of("DE")}
        self.sums: dict[int, str] = {}
        self.sum_types: list[tuple[str, int]] = []
        for _, i in r.items():
            if i.kind == "SUM":
                self.sums[id(i)] = names.new(f"{r.name}-SUM-{i.name or '-'.join(t.text for t in i.given[0] if t.kind == 'word')}")
                self.sum_types.append((self.sums[id(i)], i.decimals))
            elif i.number and i.given[0][0].text not in COUNTERS:
                i.value = names.new(f"{r.name}-NUMBER-{'-'.join(t.text for t in i.given[0] if t.kind == 'word')}")

    def write(self) -> list[Tok]:
        """All the paragraphs of the report."""
        self.start()
        for g in self.r.of("DE"):
            self.detail(g)
        self.stop()
        for g in self.r.groups:
            self.print_group(g, self.sums)
        self.page_logic()
        return self.paragraphs

    def move(self, a: str | list[Tok], b: str | list[Tok]) -> list[str | list[Tok]]:
        """MOVE a TO b."""
        return [" MOVE ", a, " TO ", b]

    # -- the statements --------------------------------------------------------------------
    def start(self) -> None:
        """INITIATE."""
        zero = [self.at, self.fresh, self.top, self.ending, self.started, *([self.skipped] if self.skipped else []), *(n for n, _ in self.sum_types)]
        self.paragraph(self.initiate, f" MOVE 1 TO {self.page}" + "".join(f" MOVE 0 TO {n}" for n in zero))

    def remember(self) -> list[str | list[Tok]]:
        """Keep the controls of this GENERATE for the next one."""
        return [p for c, old in zip(self.r.controls, self.old, strict=True) for p in self.move(c, old)]

    def detail(self, g: Group) -> None:
        """GENERATE of a group."""
        r = self.r
        first = "".join(f" PERFORM {self.groups[id(h)]}" for kind in ("RH", "PH") if (h := r.one(kind)))
        heading = r.of("CH")[0] if r.of("CH") else None
        parts: list[str | list[Tok]] = [f" IF {self.started} = 0 MOVE 1 TO {self.started}{first} MOVE 1 TO {self.fresh}{self.indicate()}"]
        parts += self.remember()
        if heading:
            parts.append(f" PERFORM {self.groups[id(heading)]}")
        parts.append(" ELSE")
        if r.controls:
            parts += self.control_break(g, heading)
        else:
            parts.append(self.before_detail(needed(g)))
        parts.append(" END-IF")
        for item, terms in self.added():
            parts += [" ADD ", *terms, f" TO {item}"]
        parts.append(f" PERFORM {self.groups[id(g)]}")
        self.paragraph(self.generate[g.name], *parts)

    def control_break(self, g: Group, heading: Group | None) -> list[str | list[Tok]]:
        """Find the first control that changed, then print the footings and the heading."""
        r = self.r
        parts: list[str | list[Tok]] = [f" MOVE 0 TO {self.broken}"]
        for n in range(len(r.controls), 0, -1):
            parts += [" IF ", r.controls[n - 1], f" NOT = {self.old[n - 1]} MOVE {n} TO {self.broken} END-IF"]
        parts.append(f" IF {self.broken} = 0{self.before_detail(needed(g))} ELSE{self.before_detail(1)}")
        parts += self.footings()
        if heading:
            test = f" IF {self.broken} <= {heading.level}" if heading.level < len(r.controls) else ""
            parts.append(f"{test} PERFORM {self.groups[id(heading)]}" + (" END-IF" if test else ""))
        parts += self.remember()
        if len(g.lines) > 1:
            parts.append(self.before_detail(needed(g)))
        return [*parts, " END-IF"]

    def footings(self) -> list[str | list[Tok]]:
        """The CONTROL FOOTING groups of a break, from the last control to the first one. They see the old controls."""
        r = self.r
        parts: list[str | list[Tok]] = []
        for c, new, old in zip(r.controls, self.new, self.old, strict=True):
            parts += [*self.move(c, new), *self.move(old, c)]
        for n in range(len(r.controls), 0, -1):
            if g := r.footing(n):
                inside = self.footing(g, True)
                parts += [f" IF {self.broken} <= {n}", *inside, " END-IF"] if n < len(r.controls) else inside
            parts += self.move(self.new[n - 1], r.controls[n - 1])
        return parts

    def footing(self, g: Group, breaking: bool) -> list[str | list[Tok]]:
        """Print a CONTROL FOOTING, then start its totals again."""
        parts: list[str | list[Tok]] = [f" PERFORM {self.groups[id(g)]}{self.indicate() if breaking else ''}"]
        if breaking and g.after:  # past LAST DETAIL, what GnuCOBOL does depends on too many things: stop
            parts.append(f" IF {self.at} >= {self.r.last} MOVE 1 TO {self.skip_unknown} ({self.at}) ELSE MOVE {g.after} TO {self.skipped} END-IF")
        own = [(i.name, self.sums[id(i)]) for x in g.lines for i in x.items if i.kind == "SUM"]
        for other, i in self.r.items():
            if i.kind == "SUM" and other is not g:
                parts += [f" ADD {total} TO {self.sums[id(i)]}" for s in i.given for name, total in own if name == s[0].text]
        return parts + [f" MOVE 0 TO {n}" for _, n in own]

    def added(self) -> list[tuple[str, list[list[Tok]]]]:
        """What each GENERATE adds to each total: not the totals of other groups."""
        named = {i.name for _, i in self.r.items() if i.kind == "SUM" and i.name}
        found = [(self.sums[id(i)], [s for s in i.given if s[0].text not in named]) for _, i in self.r.items() if i.kind == "SUM"]
        return [(item, terms) for item, terms in found if terms]

    def stop(self) -> None:
        """TERMINATE."""
        r = self.r
        parts: list[str | list[Tok]] = [f" IF {self.started} = 1 MOVE 0 TO {self.started}"]
        if r.of("CF"):
            parts.append(f"{self.back} MOVE {self.top} TO {self.ending}")
            for n in [*range(len(r.controls), 0, -1), 0]:  # with the present controls
                if g := r.footing(n):
                    parts += self.footing(g, False)
            parts.append(self.forth)
        if pf := r.one("PF"):
            parts.append(f"{self.back} PERFORM {self.groups[id(pf)]}{self.forth}")
        parts.append(self.up_to(r.limit))
        if rf := r.one("RF"):
            parts.append(f" PERFORM {self.groups[id(rf)]}")
        self.paragraph(self.terminate, *parts, " END-IF")

    # -- the data --------------------------------------------------------------------------
    def storage(self) -> list[Tok]:
        """The entries of the WORKING-STORAGE SECTION."""
        found: list[Tok] = []
        line = self.r.line
        for name, usage in self.counters:
            found += cobol(line, f"01 {name} {usage} VALUE 0.\n")
        for name, decimals in self.sum_types:
            found += cobol(line, f"01 {name} PIC S9({18 - decimals}){f'V9({decimals})' if decimals else ''} COMP-3 VALUE 0.\n")
        for clauses, old, new in zip(self.pictures, self.old, self.new, strict=True):
            found += cobol(line, f"01 {old} ", clauses, f".\n01 {new} ", clauses, ".\n")
        for _, i in self.r.items():
            found += cobol(line, f"01 {i.value} PIC S{i.number} COMP-3 VALUE 0.\n") if i.value else []
        if self.skipped:
            found += cobol(line, f"01 {self.skip_unknown}-TABLE. 05 {self.skip_unknown} PIC 9 OCCURS 1.\n")
        return found

    def file_records(self) -> list[Tok]:
        """The records of the file: the whole line, then the items of each line."""
        r = self.r
        width = max((x.items[-1].end - 1 for g in r.groups for x in g.lines if x.items), default=1)
        found = cobol(r.line, f"01 {self.record} PIC X({width}).\n")
        for g in r.groups:
            for n, x in enumerate(g.lines, 1):
                if not x.items:
                    continue
                found += cobol(x.line, f"01 {self.names.new(f'{self.groups[id(g)]}-LINE-{n}')}.\n")
                at = 1
                for i in x.items:
                    i.item = self.names.new(f"{self.groups[id(g)]}-{n}-COLUMN-{i.column}")
                    if i.column > at:
                        found += cobol(x.line, f"05 FILLER PIC X({i.column - at}).\n")
                    found += cobol(x.line, f"05 {i.item} ", i.clauses, ".\n")
                    at = i.end
        return found

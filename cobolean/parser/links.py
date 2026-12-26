"""Names of paragraphs and sections -> the paragraphs of the translation."""

from __future__ import annotations

from cobolean.parser.state import ParserState
from cobolean.parser.trees import falls_through, mark_of, marked, walk_stmts
from cobolean.source import Unsupported


class LinkParser(ParserState):
    """What PERFORM, GO TO and EXIT SECTION reach, once every paragraph is known."""

    def link(self) -> None:
        self.here = -1  # the paragraph being linked
        try:
            self.switches(self.place)
        except Unsupported as e:
            self.p.issue(e)
        self.ends: set[str] = set()  # the paragraphs, other than sections, where a PERFORM ends
        self.exits: list[tuple[str, int]] = []  # EXIT SECTION in the last paragraph of a section
        linked = []
        for here, (name, cobol, body) in enumerate(self.p.paras):
            self.here = here
            linked.append((name, cobol, self.linked_body(body)))
        self.p.paras = linked
        self.check_performs()

    def linked_body(self, body: list) -> list:
        found = []
        for s in body:
            try:
                found.append(marked(self.linked(s), mark_of(s)))
            except Unsupported as e:
                self.p.issue(e)
        return found

    def linked(self, s: tuple) -> tuple:
        """The statement with the names of the translation."""
        if s[0] == "performref":
            if s[2][1] not in self.sections:
                self.ends.add(self.last(s[2]))
            return ("perform", self.first(s[1]), self.last(s[2]))
        if s[0] == "gotoref":
            return ("goto", self.first(s[1]))
        if s[0] == "exitsection":
            return self.exit_section(s[1])
        return tuple([marked(self.linked(y), mark_of(y)) for y in x] if isinstance(x, list) else x for x in s)

    def exit_section(self, ln: int) -> tuple:
        """A jump to the last paragraph of the section, or a return from it."""
        section = next((r for r in self.sections.values() if r[0] <= self.here <= r[1]), None)
        if section is None:
            raise Unsupported("EXIT SECTION", ln)
        if section[1] != self.here:
            return ("goto", self.p.paras[section[1]][0])
        self.exits.append((self.p.paras[self.here][0], ln))
        return ("return",)

    def section_of(self, here: int) -> str:
        """The name of the section of this paragraph; "" without one."""
        return next((name for name, r in self.sections.items() if r[0] <= here <= r[1]), "")

    def place(self, ref: tuple) -> tuple[int, str]:
        """The number of a paragraph and its section; for a section, the number of its first paragraph and ""."""
        _, name, section, ln = ref
        found = [x for x in self.para_names.get(name, []) if not section or x[1] == section]
        if len(found) > 1 and not section:  # the paragraph of the same section comes first
            found = [x for x in found if x[1] == self.section_of(self.here)] or found
        if len(found) != 1:
            raise Unsupported("ambiguous paragraph" if found else "unknown paragraph", ln, name)
        return found[0]

    def first(self, ref: tuple) -> str:
        return self.p.paras[self.place(ref)[0]][0]

    def last(self, ref: tuple) -> str:
        i, section = self.place(ref)
        if section == "" and ref[1] in self.sections:
            i = self.sections[ref[1]][1]
        return self.p.paras[i][0]

    def check_performs(self) -> None:
        """Refuse the PERFORM whose return does not follow the model."""
        for name, ln in self.exits:
            if name in self.ends:  # performed on its own: GnuCOBOL goes on with the next section
                self.p.issue(Unsupported("EXIT SECTION from a paragraph that is performed", ln))
        order = {n: k for k, (n, _, _) in enumerate(self.p.paras)}
        for n, _, b in self.p.paras:
            for s in walk_stmts(b):
                if s[0] == "times" and self.comes_back(order, order[n], s[2]):
                    self.p.issue(Unsupported("PERFORM TIMES that performs itself"))  # GnuCOBOL has one counter for all of them
        for _, _, b in self.p.paras:
            for s in walk_stmts(b):
                if s[0] == "perform" and order[s[2]] < order[s[1]]:
                    self.p.issue(Unsupported("PERFORM THRU backwards"))

    def comes_back(self, order: dict, here: int, body: list) -> bool:
        """Can the paragraphs that `body` performs run paragraph number `here`?"""
        seen, todo = set(), [(order[s[1]], order[s[2]]) for s in walk_stmts(body) if s[0] == "perform"]
        while todo:
            a, b = todo.pop()
            if (a, b) in seen:
                continue
            seen.add((a, b))
            if a <= here <= b:
                return True
            for _, _, x in self.p.paras[a : b + 1]:
                for s in walk_stmts(x):
                    if s[0] == "perform":
                        todo.append((order[s[1]], order[s[2]]))
                    elif s[0] == "goto" and not a <= order[s[1]] <= b:
                        first = last = order[s[1]]
                        while last + 1 < len(self.p.paras) and falls_through(self.p.paras[last][2]):
                            last += 1
                        todo.append((first, last))
        return False

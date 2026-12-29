"""EXIT, STOP RUN, GOBACK, SORT, MERGE and SEARCH, in both readings."""

from __future__ import annotations

from cobolean.second_reading.actions import Actions
from cobolean.second_reading.conditions import Conditions
from cobolean.second_reading.meaning import equal
from cobolean.second_reading.operands import Names
from cobolean.second_reading.procedure import Procedure
from cobolean.second_reading.records import Field
from cobolean.second_reading.selects import Select
from cobolean.second_reading.statements import Statement
from cobolean.second_reading.words import CannotRead, Cursor, Word

#: what a statement that leaves something may be in the tree: how it ends the paragraph, the loop or the program
ENDS = {
    "PERFORM": {"break"},
    "CYCLE": {"continue"},
    "PARAGRAPH": {"return"},
    "SECTION": {"return"},
    "RUN": {"stop", "stoprun"},
    "GOBACK": {"stop", "goback"},
}


class Leaving:
    """The statements that go out of something, and those that go through a whole file or a whole table."""

    names: Names
    files: dict[str, Select]
    cobol_files: dict[str, str]
    places: dict[str, int]
    procedure: Procedure
    section: str

    def ranged(self, c: Cursor) -> tuple[int, int]:
        raise NotImplementedError

    # -- EXIT, STOP RUN, GOBACK ------------------------------------------------------------------
    @staticmethod
    def leaves(how: str, theirs: Actions) -> str:
        return "" if theirs.others and set(theirs.others) <= ENDS[how] else "what it leaves"

    def code_differs(self, words: list[Word], theirs: Actions) -> str:
        """The value of RETURNING, the word itself being optional after STOP RUN."""
        given = words[int(bool(words) and str(words[0]) in ("RETURNING", "GIVING")) :]
        found = theirs.codes + [x.value for x in theirs.stores]
        if not given or not found:
            return "" if not given and not found else "RETURNING"
        c = Conditions(given, self.names, set())
        code = c.expression()
        return "" if c.c.done and len(found) == 1 and equal(code, found[0]) else "RETURNING"

    def must_leave(self, s: Statement) -> bool:
        """What the tree must have: NEXT SENTENCE that skips something, and EXIT but for EXIT alone and EXIT PROGRAM in the program that starts."""
        words = [str(w) for w in s.head]
        called = bool(self.procedure.using) and "CHAINING" not in self.procedure.using
        return s.skips or s.verb == "EXIT" and bool(words) and (called if words[0] == "PROGRAM" else words[-1] in ENDS)

    def exit_differs(self, s: Statement, theirs: Actions) -> str:
        """EXIT PROGRAM does nothing in the program that starts."""
        how = str(s.head[-1]) if s.head else ""
        if how == "SECTION" and theirs.jumps:  # to the last paragraph, or to the empty one that the first reading adds after it
            return "" if [self.places.get(a) for a, _ in theirs.jumps] == [self.procedure.reach(self.section, "", s.word.line)[1]] else "where it goes"
        words = [str(w) for w in s.head]
        if words[:1] == ["PROGRAM"]:
            return self.code_differs(s.head[1:], theirs)
        return self.leaves(how, theirs) if how in ENDS else ""

    def stop_differs(self, s: Statement, theirs: Actions) -> str:
        return self.leaves("RUN", theirs) or self.code_differs(s.head[1:], theirs) if s.head and str(s.head[0]) == "RUN" else ""

    def goback_differs(self, s: Statement, theirs: Actions) -> str:
        return self.leaves("GOBACK", theirs) or self.code_differs(s.head, theirs)

    # -- SEARCH ----------------------------------------------------------------------------------
    def search_differs(self, s: Statement, theirs: Actions) -> str:
        """An index of the table is what a SEARCH changes. SEARCH ALL also needs two bounds, that the first reading adds."""
        c = Conditions(s.head, self.names, set())
        binary = c.c.skip("ALL")
        name, around = c.c.take(), []
        while c.c.skip("OF", "IN"):
            around.append(c.c.take().text)
        table = self.names.find(name.text, around, name.line)
        own = set(table.indexes) if isinstance(table, Field) else set()
        other = {c.field()[1]} if c.c.skip("VARYING") else set()
        changed = {x.where[1] for x in theirs.stores}
        if binary != bool(theirs.known):
            return "ALL"
        return "" if changed <= own | other and changed & own else "the table"

    # -- SORT and MERGE --------------------------------------------------------------------------
    def merge_differs(self, s: Statement, theirs: Actions) -> str:
        return self.sort_differs(s, theirs)

    def sort_differs(self, s: Statement, theirs: Actions) -> str:
        c = Conditions(s.head, self.names, set())
        sorted_file = c.c.see()
        table = None if sorted_file in self.files else c.field()
        c.c.i += table is None
        ways = ["asc" if str(w) == "ASCENDING" else "desc" for w in s.head if str(w) in ("ASCENDING", "DESCENDING")]
        keys = self.sort_keys(c)
        if table is not None and not keys and len(ways) == 1:  # the elements themselves
            keys = [(ways[0], table)]
        elif table is not None and not ways and not self.names.ibm:
            keys = self.own_key(table)
        by = {name: given for name, given in theirs.runs}
        given = by.get("sort_file", ())[1:] or by.get("sort_table", ())[2:]
        found = list(zip([x[1] for x in given[::2]], given[1::2], strict=True))
        if len(keys) != len(found) or any(a != b or x[1] != y[1] and not self.names.is_added(y[1]) for (a, x), (b, y) in zip(keys, found, strict=True)):
            return "a key"
        if table is not None:
            return "" if "sort_table" in by and by["sort_table"][0][1] == table[1] else "the table"
        return self.sorted_files(c.c, theirs, by)

    def own_key(self, table: tuple) -> list[tuple[str, tuple]]:
        """SORT of a table without KEY: GnuCOBOL takes the first key of OCCURS only."""
        f = next(x for x in self.names.data.fields if x.place == table[1])
        for order, name in f.keys[:1]:
            found = [x for x in self.names.data.named(name, []) if x is f or f in x.above()]
            if len(found) == 1:
                return [("asc" if order == "ASCENDING" else "desc", ("field", found[0].place, (), None))]
        return []

    @staticmethod
    def sort_keys(c: Conditions) -> list[tuple[str, tuple]]:
        keys: list[tuple[str, tuple]] = []
        while c.c.see() in ("ON", "ASCENDING", "DESCENDING"):
            c.c.skip("ON")
            way = "asc" if c.c.expect("ASCENDING", "DESCENDING") == "ASCENDING" else "desc"
            c.c.skip("KEY")
            c.c.skip("IS")
            while c.names.is_field(c.c.see()):
                keys.append((way, c.field()))
        return keys

    def sorted_files(self, c: Cursor, theirs: Actions, by: dict[str, tuple]) -> str:
        """Where the records come from, and where they go: files, or paragraphs."""
        jumps, lists = [], {"USING": [], "GIVING": []}
        while not c.done:
            word = c.take()
            if word.text in lists:
                while c.see() in self.files:
                    lists[word.text].append(c.take().text)
            elif word.text == "PROCEDURE":
                c.skip("IS")
                jumps.append(self.ranged(c))
            elif word.text == "SEQUENCE":  # only the usual one is translated
                c.skip("IS")
                c.i += 1
            elif word.text not in ("INPUT", "OUTPUT", "WITH", "DUPLICATES", "IN", "ORDER", "COLLATING"):
                raise CannotRead(word.line, f"{word.text} in SORT")
        for name, files in (("sort_using", lists["USING"]), ("sort_giving", lists["GIVING"])):
            if [self.cobol_files.get(x[1]) for x in by.get(name, ())[1:]] != files:
                return "a file"
        return "" if [(self.places.get(a), self.places.get(b)) for a, b in theirs.jumps] == jumps else "the paragraph that it runs"

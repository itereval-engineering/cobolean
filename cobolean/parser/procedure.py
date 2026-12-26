"""PROCEDURE DIVISION, its sections and its paragraphs."""

from __future__ import annotations

from cobolean.parser.model import ENDS, VERBS
from cobolean.parser.state import ParserState
from cobolean.parser.trees import walk_stmts
from cobolean.source import Unsupported


class ProcedureParser(ParserState):
    """PROCEDURE DIVISION, its sections and its paragraphs."""

    # -- procedure division ----------------------------------------------------------------------
    def procedure_header(self) -> None:
        while not self.at("."):
            u = self.next()
            if u.text == "RETURNING":
                raise Unsupported("PROCEDURE RETURNING", u.line)
            if u.text == "VALUE" and u.text not in self.p.by:
                raise Unsupported("PROCEDURE USING BY VALUE", u.line)
            if u.kind == "word" and u.text not in ("USING", "BY", "REFERENCE", "VALUE", "CHAINING", "OPTIONAL"):
                self.p.using.append(u.text)
        if self.in_cics:
            given = ("DFHEIBLK", "DFHCOMMAREA")  # the translator of CICS puts them first
            self.p.using = [*(given if self.prefix else ()), *(x for x in self.p.using if x not in given)]
        self.next()

    def procedure(self) -> None:
        self.sections: dict[str, list[int]] = {}
        self.para_names: dict[str, list[tuple[int, str]]] = {}
        self.altered: dict[tuple, tuple] = {}
        self.use: list[tuple] = []  # USE AFTER ERROR: (file or open mode, section)
        self.section = ""  # the section being read
        self.paragraph = ("", "", self.cics_start() if self.in_cics and not self.prefix else [])  # its name in the translation, in COBOL, its statements
        self.ndecl = 0  # paragraphs in DECLARATIVES
        if self.at("DECLARATIVES"):
            self.i += 2
        while self.i < len(self.t) and not self.program_ends():
            if not self.header():
                self.sentence_or_refusal()
        self.end_paragraph()
        self.end_section(self.section)
        if len(self.p.paras) == self.ndecl:
            self.p.paras.append((self.pyname("start", self.pool), "", []))
        self.link()
        self.declaratives(self.ndecl)

    def program_ends(self) -> bool:
        """At END PROGRAM or at the next program."""
        follows = self.up(1)
        return self.token().kind == "word" and self.at("END") and follows == "PROGRAM" or self.at("IDENTIFICATION", "ID") and follows == "DIVISION"

    def header(self) -> bool:
        """Read what stands between sentences: a section, a paragraph, USE, the end of DECLARATIVES. False if it is a sentence."""
        t, follows = self.token(), self.up(1)
        named = t.kind in ("word", "num") and t.text not in VERBS
        if t.kind == "dot":
            self.next()
        elif named and follows == "SECTION":
            self.start_section(t.text)
        elif t.kind == "word" and t.text == "END" and follows == "DECLARATIVES":
            self.end_paragraph()
            self.end_section(self.section)
            self.ndecl, self.section, self.paragraph = len(self.p.paras), "", ("", "", [])
            self.skip_to_dot()
        elif t.kind == "word" and t.text == "USE":
            self.use_statement(self.section)
        elif named and t.text not in ENDS and follows == ".":
            self.start_paragraph(t.text)
        else:
            return False
        return True

    def start_section(self, name: str) -> None:
        self.end_paragraph()
        self.end_section(self.section)
        self.section = name
        self.paragraph = (self.pyname(name, self.pool), name, [])
        first = len(self.p.paras)
        self.sections[name] = [first, first]
        self.para_names.setdefault(name, []).append((first, ""))
        self.skip_to_dot()

    def start_paragraph(self, name: str) -> None:
        self.end_paragraph()
        self.paragraph = (self.pyname(name, self.pool), name, [])
        place = len(self.p.paras)
        self.para_names.setdefault(name, []).append((place, self.section))
        if self.section:
            self.sections[self.section][1] = place
        self.i += 2

    def end_paragraph(self) -> None:
        """Keep the paragraph just read. Statements before the first name form one without a name."""
        name, cobol, body = self.paragraph
        if name:
            self.p.paras.append(self.paragraph)
        elif body:
            self.p.paras.append((self.pyname("start", self.pool), cobol, body))

    def sentence_or_refusal(self) -> None:
        t, before = self.token(), self.i
        self.sentence(self.paragraph[2])
        if self.i == before:
            self.p.issue(Unsupported("syntax", t.line, f"unexpected {t.text!r}"))
            self.i += 1

    def end_section(self, section: str) -> None:
        """EXIT SECTION from another paragraph than the last one jumps to an empty paragraph added at the end."""
        paras = self.p.paras
        first, last = self.sections.get(section, (0, 0))
        if any(s[0] == "exitsection" for _, _, b in paras[first:last] for s in walk_stmts(b)):
            self.sections[section][1] = len(paras)
            paras.append((self.pyname(f"end of {section}", self.pool), "", []))

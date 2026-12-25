"""USE AFTER ERROR: the sections of DECLARATIVES that a failed file statement performs."""

from __future__ import annotations

from cobolean.parser.state import ParserState
from cobolean.parser.trees import FILE_STATEMENTS, flat, walk_stmts
from cobolean.source import Unsupported


class DeclarativeParser(ParserState):
    """The DECLARATIVES of a program."""

    def use_statement(self, section: str) -> None:
        """USE AFTER ERROR PROCEDURE ON file... | INPUT | OUTPUT | I-O | EXTEND."""
        ln = self.next().line
        try:
            if self.at("GLOBAL", "BEFORE", "FOR", "DEBUGGING") or not section:
                raise Unsupported("USE " + ("GLOBAL" if self.at("GLOBAL") else "FOR DEBUGGING, REPORTING"), ln)
            self.opt("AFTER")
            self.opt("STANDARD")
            self.need("ERROR", "EXCEPTION")
            self.opt("PROCEDURE")
            self.opt("ON")
            n = len(self.use)
            while self.peek() is not None and self.token().kind != "dot":
                f = self.p.files.get(self.up())
                if f is None and self.up() not in ("INPUT", "OUTPUT", "I-O", "EXTEND"):
                    raise Unsupported("syntax", ln)
                self.use.append((f["cob"] if f else self.up().lower().replace("-", ""), f is not None, section))
                self.next()
            if len(self.use) == n or len({u[:2] for u in self.use}) < len(self.use):
                raise Unsupported("syntax", ln)
        except Unsupported as e:
            self.p.issue(e)
        self.skip_to_dot()

    def declaratives(self, ndecl: int) -> None:
        """The paragraphs of DECLARATIVES go to the end; each file statement that fails without a phrase of its own
        performs the USE section of its file, or else of the mode in which it was opened."""
        p = self.p
        p.ndecl = ndecl
        if not ndecl:
            return
        names = [n for n, _, _ in p.paras]
        self.jumps_between(set(names[:ndecl]))
        by = {u[:2]: ("perform", *(names[k] for k in self.sections[u[2]])) for u in self.use}
        if by:
            for f in p.files.values():
                f["declared"] = not f.get("sd")
            failures = Failures(p.files, by)
            p.paras = [(n, c, flat(b, failures.handled)) for n, c, b in p.paras]
        p.paras = p.paras[ndecl:] + p.paras[:ndecl]

    def jumps_between(self, inside: set[str]) -> None:
        """Refuse GO TO and PERFORM that cross the end of DECLARATIVES. `inside`: the paragraphs before it."""
        for n, _, b in self.p.paras:
            for s in walk_stmts(b):
                if s[0] == "goto" and (s[1] in inside) != (n in inside) or s[0] == "perform" and (s[1] in inside) != (s[2] in inside):
                    self.p.issue(Unsupported("jump between DECLARATIVES and the program"))


class Failures:
    """Adds the USE sections to the file statements."""

    def __init__(self, files: dict[str, dict], sections: dict[tuple, tuple]) -> None:
        self.files = {f["name"]: f for f in files.values()}
        self.sections = sections  # (file or open mode, is it a file) -> the PERFORM of its section

    def failure(self, f: dict) -> list[tuple]:
        """What a failed statement on `f` does."""
        file = ("str", f["name"])
        if (f["cob"], True) in self.sections:
            return [self.sections[f["cob"], True]]
        r = [("eff", "file_error", (file,))]
        for mode in ("extend", "io", "output", "input"):
            if (mode, False) in self.sections:
                r = [("if", ("test", ("prim", "opened_as", (file, ("str", mode)))), [self.sections[mode, False]], r)]
        return r

    def handled(self, s: tuple) -> list[tuple] | None:
        """The statement followed by its USE section; None if it is not a statement on such a file."""
        if s[0] not in ("eff", "effif") or s[1] not in FILE_STATEMENTS:
            return None
        f = self.files[s[2][0][1]]
        if f.get("sd"):
            return None
        check = s[2][1] if s[1].startswith("open_") or s[1].startswith("close") and len(s[2]) > 1 else None
        if check == ("num", 0, 0):
            return [s]
        failed = [("eff", "several_files", ())] if check == ("num", 2, 0) else self.failure(f)
        if s[0] == "eff":
            return [s, ("if", ("test", ("prim", "failed", (("str", f["name"]),))), failed, [])]
        on = [("if", s[4][0][1], flat(s[4][0][2], self.handled), failed)] if s[4] else failed
        return [(*s[:3], flat(s[3], self.handled), on)]

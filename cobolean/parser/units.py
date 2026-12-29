"""Entry point: parse a source file and the programs it contains."""

from __future__ import annotations

import itertools
import re
import sys
from collections.abc import Callable
from dataclasses import replace
from typing import TYPE_CHECKING

from cobolean.dialect import dialect
from cobolean.parser.any_length import bindings, give_storage
from cobolean.parser.application import App
from cobolean.parser.c_library import in_c_library
from cobolean.parser.called_programs import cancel, misses, reset, resets_others, sleep_code, visible
from cobolean.parser.computed_calls import computed_calls, same_translator
from cobolean.parser.final_checks import check_numbers, checked, whole
from cobolean.parser.model import Program
from cobolean.parser.scaled import write_scaled
from cobolean.parser.trees import SYSTEM, falls_through, flat, walk_stmts
from cobolean.parser.whole_parser import Parser
from cobolean.reports import has_reports, only_the_rest, without_reports
from cobolean.second_reading.check import confirm
from cobolean.source import Tok, Unsupported, says_decimal_comma

if TYPE_CHECKING:
    from cobolean.dialect import Ibm


def parse(toks: list[Tok], find: Callable | None = None, ibm: Ibm | None = None, terminal: bool = False) -> Program:
    """`find(name)`: tokens of the source that defines a called program, or None.
    `terminal`: a statement of the application needs a terminal (found by a first reading).
    `ibm`: an `Ibm` for the dialect of IBM Enterprise COBOL, else GnuCOBOL."""
    sys.setrecursionlimit(max(sys.getrecursionlimit(), 20_000))  # long chains of ELSE IF
    wrong_options, asked = None, ibm
    if ibm:
        try:
            ibm = ibm.with_options(toks)
        except Unsupported as e:
            wrong_options = e
    app = App(find, ibm, terminal)
    units = app.split(toks) or [("", toks, "")]
    name, source, _ = units[0]
    calls = Calls(app)
    main = calls.read((name.upper(), source, ""), units, "", [name.upper()])
    if app.asks_terminal and not terminal:
        return parse(toks, find, ibm, True)
    in_cics = [q for q in calls.order if q.in_cics]
    if len(in_cics) > 1 and any(q.handlers for q in in_cics):  # a label in force in one program, a condition in another
        main.p.issue(Unsupported("HANDLE in CICS programs that call each other"))
    if len({q.p.dpc for q in calls.order}) > 1:  # GnuCOBOL: each its own
        main.p.issue(Unsupported("DECIMAL-POINT IS COMMA in one program and not in another that it calls"))
    p = merge(main, calls.order)
    if asked and asked.arith == "COMPAT" and any(e.tag == OVER_18 for e in p.issues) and not sets_arith(toks):
        p = parse(toks, find, replace(asked, arith="EXTEND"), terminal)
        p.widened = True
        return p
    if wrong_options:
        p.issue(wrong_options)
    reached = {q.unit for q in calls.order}
    p.external, p.rules, p.unreached = app.external, app.rules, [name for name, *_ in units[1:] if name not in reached]
    return p


OVER_18 = "PIC over 18 digits (IBM)"  # the compiler of IBM accepts it with ARITH(EXTEND) only, so this option is known


def sets_arith(toks: list[Tok]) -> bool:
    """Does a CBL or PROCESS statement choose the ARITH option?"""
    before = itertools.takewhile(lambda t: t.text not in ("IDENTIFICATION", "ID", "PROGRAM-ID"), toks)
    return any(t.text in ("ARITH", "AR") for t in before)


Unit = tuple[str, list[Tok], str]  # the name of a program, its tokens, the program that contains it


class Calls:
    """Reads a program, then each program that it calls, once."""

    def __init__(self, app: App) -> None:
        self.app = app
        self.order: list[Parser] = []  # the programs read, the main one first

    def read(self, unit: Unit, siblings: list[Unit], prefix: str, chain: list[str]) -> Parser:
        """`siblings`: the programs of the same source; `chain`: the names of the programs from the main one to this one."""
        name, source, outer = unit
        refused = None
        if has_reports(source):
            try:
                source = self.reports(source)
            except Unsupported as e:
                refused, source = e, only_the_rest(source)
        q = Parser(source, self.app, prefix)
        q.program()
        if refused:
            q.p.issue(refused)
        if not q.p.dpc and any(says_decimal_comma(toks) for _, toks, _ in siblings):  # the numbers of the file are cut with the comma
            q.p.issue(Unsupported("DECIMAL-POINT IS COMMA in another program of the same source"))
        if not q.p.issues and (refusal := confirm(source, q)):
            q.p.issue(refusal)
        for f in q.p.files.values():
            f["rec"] = f.get("disk") or f.get("whole") or f["rec"]
        write_scaled(q.p)
        check_numbers(q.p, q.t, bool(q.ibm))
        q.exchanged([s for _, _, b in q.p.paras for s in b])
        self.order.append(q)
        q.unit, q.outer, q.calls = name, outer, {}
        self.app.rules |= q.p.rules
        if any(s[0] == "cancelheld" or s[0] == "callref" and s[4] for _, _, b in q.p.paras for s in walk_stmts(b)):
            computed_calls(q, source, siblings, chain, self.app.find)
        for s in [s for _, _, b in q.p.paras for s in walk_stmts(b) if s[0] == "callref"]:
            called, line = s[1].strip().upper(), s[5]
            if called not in q.calls:
                try:
                    q.calls[called] = self.called(s[1], line, siblings, chain)
                    same_translator(q, q.calls[called], s[2], line)
                except Unsupported as e:
                    q.p.issue(e)
        return q

    def reports(self, source: list[Tok]) -> list[Tok]:
        """The program without its REPORT SECTION. Both readings start from it."""
        if self.app.ibm:
            raise Unsupported("Report Writer (IBM)", next(t.line for t in source if t.text == "REPORT"))
        return without_reports(source)

    def called(self, written: str, line: int, siblings: list[Unit], chain: list[str]) -> Parser | None:
        """The program that CALL reaches; None if its source is not there."""
        name = written.strip().upper()
        if name in chain:
            raise Unsupported("recursive CALL", line, name)
        same = [u for u in siblings if u[0] == name]
        if len(same) > 1:
            raise Unsupported("programs of the same name", line, name)
        if not same:
            siblings = self.source_of(written, line)
            if not siblings:
                return None
            same = [u for u in siblings if u[0] == name]
            if not same:
                raise Unsupported("CALL of a program not in the repository", line, name)
        if not visible(same[0], chain[-1], siblings):
            raise Unsupported("CALL of a contained program from outside", line, name)
        source = same[0][1]
        key = (name, source[0].line, len(source))
        if key not in self.app.done:
            if len(self.app.done) > 120:
                raise Unsupported("CALL of too many programs", line)
            self.app.done[key] = self.read(same[0], siblings, re.sub(r"[^a-z0-9]", "_", name.lower()) + "_", [*chain, name])
        return self.app.done[key]

    def source_of(self, written: str, line: int) -> list[Unit]:
        """The programs of the file that defines the one called; none if there is no such file."""
        name = written.strip().upper()
        tokens = self.app.find(name) if self.app.find else None
        if tokens is None:
            if in_c_library(written.strip()) or name in SYSTEM or written in "\x91\xe4\xe5\xf4\xf5" or name[:4] == "CBL_" or name[:2] == "C$":
                raise Unsupported("CALL of a system routine", line, name)
            self.app.external.add(written.strip())
            return []
        ibm = self.app.ibm
        if ibm and ibm.with_options(tokens) != ibm:
            raise Unsupported("called program with other options (IBM)", line, name)
        found = self.app.split(tokens)
        if not found:
            raise Unsupported("CALL of a program not in the repository", line, name)
        return found


def close_program(q: Parser, main: Parser, several: bool) -> None:
    """A GO TO out of a PERFORM can run past the last paragraph of a program: it ends there, and does not go on with the
    declaratives or with the next program."""
    n = len(q.p.paras) - q.p.ndecl
    if not n or not (several or q.p.ndecl) or q is main and main.ibm and main.ibm.past_end or not falls_through(q.p.paras[n - 1][2]):
        return
    if any(s[0] == "goto" for _, _, b in q.p.paras for s in walk_stmts(b)):
        name = q.pyname("end-of-program", {*q.names, *(x for x, _, _ in q.p.paras)})
        q.p.paras.insert(n, (name, "END-OF-PROGRAM", [("stop",) if q is main else ("goback",)]))


def shared_tally(order: list[Parser]) -> None:
    """A contained program uses the TALLY of the program around it."""
    for q in order:
        if q.outer and any(x.name.endswith("tally") and x.section == "INDEX" for x in q.p.by.get("TALLY", [])):
            q.p.issue(Unsupported("TALLY in a contained program"))


def merge(main: Parser, order: list[Parser]) -> Program:
    """One program: the paragraphs and the data of the programs called follow those of the main one."""
    p = main.p
    uses_rc = any(q.rc_item or any(s[0] == "stoprun" and s[1] is not None for _, _, b in q.p.paras for s in walk_stmts(b)) for q in order)
    if uses_rc:
        for q in order:
            o = next((x for x in order if x.unit == q.outer and q.outer), None)
            if o is not None and q.rc_item is None:
                q.rc_item = o.rc()  # contained programs share RETURN-CODE
            elif o is not None:
                q.p.issue(Unsupported("RETURN-CODE in a contained program"))
            sleep_code(q)
    shared_tally(order)
    paras = []
    for q in order:
        close_program(q, main, len(order) > 1)
    for q in order:

        def f(s, q=q):
            if s[0] == "stoprun":
                r = []
                if s[1] is not None:
                    r.append(("assign", "move", main.rc().name, (), s[1]))
                elif uses_rc and q.rc_item is not main.rc_item:
                    r.append(("assign", "move", main.rc().name, (), ("load", "value", q.rc().name, ())))
                return r + [("stop",)]
            if s[0] == "callref":
                _, cob, binds, ret, _, ln, on, no, caught, bad = s
                c = q.calls.get(cob.strip().upper(), "")
                if c == "":
                    return []  # already an issue
                if c is None:  # not there: GnuCOBOL runs ON EXCEPTION, or stops
                    if cob.strip().upper() in main.app.entries:
                        p.issue(Unsupported("CALL of an ENTRY", ln))
                    return flat(on, f) if caught else [("eff", "call_external", (("str", cob.strip()),))]
                if caught and not main.ibm and misses(c):  # GnuCOBOL still sees the exception of the inner CALL
                    p.issue(Unsupported("CALL ON EXCEPTION of a program whose own CALL can fail", ln))
                if bad or not c.p.paras:
                    p.issue(bad or Unsupported("CALL of a program without procedure", ln))
                    return []
                using = c.p.using
                if why := "fewer arguments" if len(binds) < len(using) and c.outer else q.shared(binds, using, c.p.distinct):
                    p.issue(Unsupported("CALL with " + why, ln))
                    return []
                try:
                    r, before, after = bindings(q, c, binds, ln)
                except Unsupported as refused:
                    p.issue(refused)
                    return []
                if c.initial and any(x.get("used") for x in c.p.files.values()):
                    p.issue(Unsupported("PROGRAM-ID INITIAL with files", ln))
                if c.initial and (any(d and d.outer for d in c.calls.values()) or resets_others(c, order)):  # GnuCOBOL also resets those that it contains
                    p.issue(Unsupported("PROGRAM-ID INITIAL that calls a contained program", ln))
                r += reset(c, lambda x: c.initial or x.section == "LOCAL-STORAGE")
                r += [*before, ("call", c.p.paras[0][0], c.p.paras[-1 - c.p.ndecl][0]), *after]
                if ret is not None or uses_rc and c.rc_item is not q.rc_item:
                    t = (ret[0].name, tuple(ret[1])) if ret is not None else (q.rc().name, ())
                    lost = not uses_rc or c.initial and not main.ibm  # GnuCOBOL: that of an INITIAL program is already 0 again
                    r.append(("assign", "move", *t, ("num", 0, 0) if lost else ("load", "value", c.rc().name, ())))
                return r + flat(no, f)
            if s[0] == "cancelref":
                return cancel(s[1], q, order, p, s[2])
            return None

        try:
            paras += [(n, c, flat(b, f)) for n, c, b in q.p.paras]
        except Unsupported as e:
            p.issue(e)
        if q is not main:
            for e in q.p.issues:
                p.issue(e)
            p.stmts += q.p.stmts
            for f_ in q.p.files.values():
                p.files[(q.prefix, f_["cob"])] = f_  # ty: ignore[invalid-assignment]
            for x in q.p.items:  # EXTERNAL records of the same name are the same storage
                if getattr(x, "external", False) and x.parent is None and not x.redefines:
                    y = next((y for y in p.items if y.cob == x.cob and getattr(y, "external", False) and y.parent is None and not y.redefines), None)
                    if y is not None and y.size != x.size:
                        p.issue(Unsupported("EXTERNAL records of different sizes", 0, x.cob))
                    elif y is not None:
                        x.redefines = y.name
            p.items += q.p.items
            p.all += q.p.all
        for f_ in q.p.files.values():
            if f_.get("used"):
                kind, a = f_["assign"] or ("lit", "")
                by = q.p.by.get(a.upper(), []) if kind == "word" else []
                f_["to"] = by[0].name if by else ""
                f_["to_item"] = by[0] if by else None
                for k in ("status", "depending"):
                    if f_[k]:
                        c = q.p.by.get(f_[k], [])
                        if not c:
                            p.issue(Unsupported("unknown name", f_["line"], f_[k]))
                        f_[k + "_name"] = c[0].name if c else ""
                    else:
                        f_[k + "_name"] = f_["sized"].name if k == "depending" and f_.get("sized") else ""
    give_storage(main, order)
    p.nmain = len(main.p.paras) - main.p.ndecl
    p.paras, p.units = paras, len(order)
    p.linkage = [x for x in p.items if x.section == "LINKAGE"]
    p.items = [x for x in p.items if x.section != "LINKAGE"]
    odo = {a.name for x in p.all if x.odo for a in x.chain()}
    if odo and any(whole(s, odo) for _, _, b in paras for s in walk_stmts(b)):
        p.issue(Unsupported("OCCURS DEPENDING ON group"))
    p.ibm = main.ibm
    if p.ibm:
        if p.ibm.past_end:  # IBM stops a main program that runs past its last statement
            p.paras.insert(p.nmain, (main.pyname("end-of-program", {*main.names, *(n for n, _, _ in p.paras)}), "END-OF-PROGRAM", [("eff", "past_end", ())]))
            p.nmain += 1
        dialect(p)
    return checked(p)

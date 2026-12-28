"""EXEC SQL and EXEC CICS -> commands sent to the world outside the program. TRUSTED (part of the COBOL -> Lean translator).

A command becomes one call `exchange(command, n, *arguments, *areas)`. The text of the command keeps the SQL statement or
the CICS options; `<k` stands for the k-th argument sent and `>k` for the k-th area that the answer fills. What the database
or CICS does is not modelled: the theorem holds for any sequence of answers."""

from __future__ import annotations

import re

from cobolean.cics_options import BOTH, FILLED, PRIVATE, SENT, command_of, direction, inquired
from cobolean.cics_storage import GivenStorage
from cobolean.cics_values import declared_values, resp_values, value_fields
from cobolean.host_variables import HostVariables
from cobolean.lexer import tokenize
from cobolean.library import SUPPLIED
from cobolean.source import Unsupported


class Command:
    """The text of a command and its arguments, in the order they are met."""

    def __init__(self) -> None:
        self.sent: list[tuple] = []
        self.areas: list[tuple] = []

    def send(self, e: tuple) -> str:
        self.sent.append(e)
        return f"<{len(self.sent) - 1}"

    def fill(self, e: tuple) -> str:
        self.areas.append(e)
        return f">{len(self.areas) - 1}"

    def effect(self, text: str) -> tuple:
        """A CICS command ends the program if the answer says so."""
        args = (("str", text), ("num", len(self.sent), 0), *self.sent, *self.areas)
        return ("effif", "exchange", args, [("stop",)], []) if text.startswith("CICS") else ("eff", "exchange", args)


class Outside(HostVariables, GivenStorage):
    """The part of the parser for EXEC ... END-EXEC (mixed into `parser.Parser`)."""

    def start_cics(self) -> None:
        """Prepares a program that uses CICS: its EIB, and the paragraphs of its HANDLE commands."""
        self.t = resp_values(self.t)
        words = {t.text for t in self.t if t.kind == "word"}
        self.in_cics = "CICS" in words and any(a.text == "EXEC" and b.text == "CICS" for a, b in zip(self.t, self.t[1:], strict=False))
        self.exchanges = "EXEC" in words
        if self.ibm and (quotes := [t for t in self.t if t.kind == "word" and t.text in ("QUOTE", "QUOTES")]):  # ty: ignore[missing-attribute]
            if self.in_cics and not self.ibm.quote:  # IBM: QUOTE for the compiler, APOST for the CICS translator  # ty: ignore[missing-attribute]
                self.p.issue(Unsupported("QUOTE in a CICS program", quotes[0].line))  # ty: ignore[missing-attribute]
            for t in quotes if self.ibm.quote == "'" else ():  # ty: ignore[missing-attribute]
                t.text = "APOSTROPHE-QUOTE"
        self.values: list[str] = []
        if not self.in_cics:
            return
        k = next((i for i, (a, b) in enumerate(zip(self.t, self.t[1:], strict=False)) if b.text == "DIVISION" and a.text in ("DATA", "PROCEDURE")), None)
        if k is not None and not any(a.kind == "num" and b.text == "DFHEIBLK" for a, b in zip(self.t, self.t[1:], strict=False)):
            line = self.t[k].line
            self.values = [] if self.prefix else value_fields(self.t)  # ty: ignore[missing-attribute]
            head = "" if self.t[k].text == "DATA" else "DATA DIVISION. "
            areas = (SUPPLIED / "DFHEIBLK.cpy").read_text(encoding="utf-8") + self.unused_commarea() + declared_values(self.values)
            eib = tokenize(head + "WORKING-STORAGE SECTION.\n" + areas, True)
            for x in eib:
                x.line = line
            at = k if head else next(i for i in range(k, len(self.t)) if self.t[i].kind == "dot") + 1
            self.t[at:at] = eib
        self.handlers = self.labels()
        if self.handlers:
            self.next_label = self.hidden("next-label", ("num", 4, 0, False, "disp"), ("num", 0, 0))  # ty: ignore[missing-attribute]

    def unused_commarea(self) -> str:
        """The translator of CICS declares DFHCOMMAREA in a program that does not. IBM does not give its size, so a program
        may only pass it on, after DFHEIBLK."""
        found = [a.text for a, b in zip(self.t, self.t[1:], strict=False) if b.text == "DFHCOMMAREA"]
        return "\n01 DFHCOMMAREA PIC X." if all(x == "DFHEIBLK" for x in found) and (found or self.prefix) else ""  # ty: ignore[missing-attribute]

    def s_exec(self, out: list[tuple], ln: int) -> None:
        if self.ibm is None and not self.at("SQL"):  # ty: ignore[missing-attribute]
            raise Unsupported("EXEC without --ibm", ln)
        k = self.next().text  # ty: ignore[missing-attribute]
        if k == "SQL":
            sql = self.next().text  # ty: ignore[missing-attribute]
            self.need("END-EXEC")  # ty: ignore[missing-attribute]
            self.sql(out, sql, ln)
        elif k == "CICS":
            self.cics(out, ln)
        else:
            raise Unsupported("EXEC " + k, ln)

    def exec_data(self) -> None:
        """EXEC SQL in the DATA DIVISION: declarations."""
        ln = self.line  # ty: ignore[missing-attribute]
        self.need("EXEC")  # ty: ignore[missing-attribute]
        if self.next().text != "SQL":  # ty: ignore[missing-attribute]
            raise Unsupported("EXEC in the DATA DIVISION", ln)
        sql = self.next().text  # ty: ignore[missing-attribute]
        self.need("END-EXEC")  # ty: ignore[missing-attribute]
        self.opt(".")  # ty: ignore[missing-attribute]
        if not self.sql_declaration(sql, ln):
            raise Unsupported("EXEC SQL in the DATA DIVISION", ln)

    # SQL ----------------------------------------------------------------------------------------
    def sql_declaration(self, sql: str, ln: int) -> bool:
        if m := re.match(r"DECLARE\s+(\S+)\s+(?:\w+\s+)*?CURSOR\b.*?\bFOR\s+(.*)$", sql, re.I | re.S):
            self.cursors[m[1].upper()] = m[2]  # ty: ignore[missing-attribute]
            return True
        return bool(re.match(r"(BEGIN|END)\s+DECLARE\s+SECTION$|DECLARE\s+\S+\s+(TABLE|STATEMENT)\b", sql, re.I))

    def sql(self, out: list[tuple], sql: str, ln: int) -> None:
        verb = re.match(r"\w*", sql)[0].upper()  # ty: ignore[not-subscriptable]
        if self.sql_declaration(sql, ln):
            if self.ibm is None and verb == "DECLARE" and re.search(r"\bCURSOR\b", sql, re.I):  # ty: ignore[missing-attribute]
                c = Command()  # a precompiler for GnuCOBOL may write a CALL here too: the answer says if RETURN-CODE changes
                out.append(c.effect(f"SQL DECLARE {sql.split()[1]} RETURN-CODE={c.fill(('load', 'ref', self.rc().name, ()))}"))  # ty: ignore[missing-attribute]
            return
        if m := re.match(r"WHENEVER\s+(NOT\s+FOUND|SQLERROR|SQLWARNING)\s+(CONTINUE|GO\s*TO\s+:?\s*(\S+))$", sql, re.I):
            self.whenever[re.sub(r"\s+", " ", m[1].upper())] = m[3] and m[3].upper()  # ty: ignore[missing-attribute]
            return
        if verb in ("WHENEVER", "DESCRIBE", "ALLOCATE", "ASSOCIATE", "INCLUDE") or re.search(r"\bFOR\s+\S+\s+ROWS\b|\bROWSET\b|\bDESCRIPTOR\b", sql, re.I):
            raise Unsupported("EXEC SQL " + (verb if verb in ("WHENEVER", "DESCRIBE", "ALLOCATE", "ASSOCIATE", "INCLUDE") else "form"), ln)
        if m := re.match(r"OPEN\s+(\S+)$", sql, re.I):
            if m[1].upper() not in self.cursors:  # ty: ignore[missing-attribute]
                raise Unsupported("cursor without DECLARE", ln, m[1])
            sql = f"OPEN {m[1]} FOR {self.cursors[m[1].upper()]}"  # ty: ignore[missing-attribute]
        c = Command()
        text = "SQL " + self.host_variables(c, verb, sql, ln)
        if "SQLCODE" not in self.p.by:  # ty: ignore[missing-attribute]
            raise Unsupported("EXEC SQL without SQLCA", ln)
        ca = self.p.by["SQLCA"][0] if "SQLCA" in self.p.by else self.p.by["SQLCODE"][0]  # ty: ignore[missing-attribute]
        if self.ibm is None:  # the precompilers for GnuCOBOL write a CALL, and any CALL sets RETURN-CODE  # ty: ignore[missing-attribute]
            text += f" RETURN-CODE={c.fill(('load', 'ref', self.rc().name, ()))}"  # ty: ignore[missing-attribute]
        text += f" {ca.cob}={c.fill(('load', 'ref', ca.name, ()))}"
        out.append(c.effect(text))
        code = ("load", "value", self.resolve("SQLCODE", [], ln).name, ())  # ty: ignore[missing-attribute]
        for event, test in (("SQLERROR", ("cmp", "lt", code, ("num", 0, 0))), ("NOT FOUND", ("cmp", "eq", code, ("num", 100, 0)))):
            if label := self.whenever.get(event):  # ty: ignore[missing-attribute]
                out.append(("if", test, [("gotoref", ("para", label, None, ln))], []))
        if label := self.whenever.get("SQLWARNING"):  # ty: ignore[missing-attribute]
            warn = ("cmp", "eq", ("prim", "compare", (("load", "text", self.resolve("SQLWARN0", [], ln).name, ()), ("str", "W"))), ("num", 0, 0))  # ty: ignore[missing-attribute]
            out.append(
                (
                    "if",
                    ("or", ("and", ("cmp", "gt", code, ("num", 0, 0)), ("cmp", "ne", code, ("num", 100, 0))), warn),
                    [("gotoref", ("para", label, None, ln))],
                    [],
                )
            )

    # CICS ---------------------------------------------------------------------------------------
    def sent_value(self, ln: int) -> tuple:
        """A value sent by a command: a field as its bytes, a literal, or a number."""
        if self.at("DFHVALUE") and self.up(1) == "(" and self.up(3) == ")":  # its number is left to who answers  # ty: ignore[missing-attribute]
            self.i += 4
            return ("str", f"DFHVALUE({self.t[self.i - 2].text})")
        save = self.i
        v = self.value()  # ty: ignore[missing-attribute]
        if not self.at(")"):  # ty: ignore[missing-attribute]
            self.i = save
            v = ("expr", self.expr())  # ty: ignore[missing-attribute]
        if v[0] == "ref":
            return self.load(v[1], "text") if v[1][2] is not None else ("load", "ref", v[1][0].name, tuple(v[1][1]))  # ty: ignore[missing-attribute]
        if v[0] == "num":
            if v[2]:
                raise Unsupported("decimal literal in EXEC CICS", ln)
            return ("num", int(v[1]), 0)
        if v[0] in ("str", "expr", "text"):
            return ("str", v[1]) if v[0] == "str" else v[1]
        raise Unsupported("figurative constant in EXEC CICS", ln)

    def option_names(self) -> list[str]:
        """The names of the options of the command that begins here."""
        names, k, depth = [], 0, 0
        while self.up(k) != "END-EXEC":  # ty: ignore[missing-attribute]
            if self.peek(k) is None:  # ty: ignore[missing-attribute]
                raise self.bad("EXEC CICS without END-EXEC")  # ty: ignore[missing-attribute]
            depth += {"(": 1, ")": -1}.get(self.up(k), 0)  # ty: ignore[missing-attribute]
            if not depth and self.up(k) != ")":  # ty: ignore[missing-attribute]
                names.append(self.peek(k).text)  # ty: ignore[missing-attribute]
            k += 1
        return names

    def cics(self, out: list[tuple], ln: int) -> None:
        verb = self.next().text  # ty: ignore[missing-attribute]
        names = self.option_names()
        command = command_of(verb, names)
        if command is None:
            raise Unsupported(f"EXEC CICS {verb}", ln)
        if verb == "INQUIRE" and inquired(names) is None:
            raise Unsupported("EXEC CICS INQUIRE of an unknown resource", ln)
        c, words, given = Command(), [verb], {}
        self.sent_area = self.storage = None
        while not self.opt("END-EXEC"):  # ty: ignore[missing-attribute]
            name = self.next().text  # ty: ignore[missing-attribute]
            if not self.opt("("):  # ty: ignore[missing-attribute]
                words.append(name)
                continue
            address = self.at("ADDRESS")  # ty: ignore[missing-attribute]
            if verb == "HANDLE" and (name == "LABEL" or "ABEND" not in words):
                words.append(f"{name}={self.handlers.index(self.next().text) + 1}")  # ty: ignore[missing-attribute]
            else:
                given[name] = self.option(c, command, name, names, ln)
                words.append(f"{'AREA' if name == 'SET' and address else name}={given[name]}")
            self.need(")")  # ty: ignore[missing-attribute]
        self.implied(c, verb, words, given, ln)
        self.answered(out, c, words, ln)

    def option(self, c: Command, command: str, name: str, names: list[str], ln: int) -> str:
        """The value of one option, sent, filled, or both."""
        if self.at("ADDRESS") and "ADDRESS" not in self.p.by or name == "SET" and command != "SET" or command == "ADDRESS" and name[:4] != "RESP":  # ty: ignore[missing-attribute]
            return self.given_address(c, command, name, ln)
        way = direction(command, name, names)
        if way is None:
            raise Unsupported(f"EXEC CICS {command} {name}", ln)
        if way != SENT and self.is_data() and getattr(self.p.by[self.up()][0], "pointer", False):  # ty: ignore[missing-attribute]
            return self.given_address(c, command, name, ln)
        if way == FILLED:
            return c.fill(self.loc(self.ref()))  # ty: ignore[missing-attribute]
        if (way == BOTH or name in ("COMMAREA", "FROM")) and self.is_data():  # ty: ignore[missing-attribute]
            self.sent_area = self.p.by[self.peek().text][0]  # ty: ignore[missing-attribute]
        area = self.is_data()  # ty: ignore[missing-attribute]
        e = self.sent_value(ln)
        self.sent_area = self.sent_area if e[:2] == ("load", "ref") or name not in ("COMMAREA", "FROM") else None  # a part has its own length
        if name == "MAP" and e[0] == "str":
            self.map_name = e[1].strip().upper()
        if way == SENT or not area:
            return c.send(e)
        if e[:2] != ("load", "ref"):
            raise Unsupported(f"EXEC CICS {command} {name} of a part of a field", ln)
        return c.send(e) + c.fill(e)

    def given_address(self, c: Command, command: str, name: str, ln: int) -> str:
        """An option that gives an address: a pointer keeps it, and what it points to is not modelled. SET(ADDRESS OF X) is
        another case: the storage is for this program alone."""
        if name == "SET" and command in PRIVATE and self.at("ADDRESS") and "ADDRESS" not in self.p.by and self.up(1) == "OF":  # ty: ignore[missing-attribute]
            self.i += 2
            return self.given_storage(c, f"EXEC CICS {command} SET", ln)
        moves = command == "ADDRESS" and name in ("SET", "USING")  # ADDRESS SET(...) USING(...) is a SET statement: USING is sent
        known = not moves and (name in ("SET", "ENTRY") or command in ("ADDRESS", "ASSIGN", "INQUIRE"))
        if not (known and self.is_data() and getattr(self.p.by[self.up()][0], "pointer", False)):  # ty: ignore[missing-attribute]
            raise Unsupported(f"EXEC CICS {command} {name}", ln)
        self.addressed = self.addressed or ln
        return c.fill(self.loc(self.ref()))  # ty: ignore[missing-attribute]

    def implied(self, c: Command, verb: str, words: list[str], given: dict[str, str], ln: int):
        """The options that the CICS translator adds: LENGTH, and the area of a map."""
        shares = verb in ("LINK", "XCTL", "RETURN", "START", "SEND", "WRITEQ") and "MAP" not in given
        if shares and not {"LENGTH", "FLENGTH"} & {*given} and self.sent_area and (size := self.extent(self.sent_area)):  # ty: ignore[missing-attribute]
            words.append(f"LENGTH={c.send(size)}")  # the translator writes LENGTH(LENGTH OF area)
        if verb in ("SEND", "RECEIVE") and "MAP" in given and not {"FROM", "INTO", "MAPONLY"} & {*given, *words}:
            i = [a for a in c.sent if a[0] == "str" and a[1].strip().upper() == getattr(self, "map_name", None)]
            if not i:  # the name of the area comes from the name of the map
                raise Unsupported("EXEC CICS MAP without FROM or INTO", ln)
            it = self.resolve(self.map_name + ("O" if verb == "SEND" else "I"), [], ln)  # ty: ignore[missing-attribute]
            area = ("load", "ref", it.name, ())
            words.append(f"FROM={c.send(area)}" if verb == "SEND" else f"INTO={c.fill(area)}")

    def answered(self, out, c: Command, words: list[str], ln: int):
        """The command, and the jump that a HANDLE command in force may cause."""
        eib = self.p.by["DFHEIBLK"][0]  # ty: ignore[missing-attribute]
        words.append(f"EIB={c.fill(('load', 'ref', eib.name, ()))}")
        if self.handlers:
            words.append(f"NEXT={c.fill(('load', 'ref', self.next_label.name, ()))}")
            out.append(("assign", "move", self.next_label.name, (), ("num", 0, 0)))
        before, after = self.storage_of(c, words)
        out += [*before, c.effect("CICS " + " ".join(words)), *after]
        jump = []
        for k in range(len(self.handlers), 0, -1):
            jump = [
                ("if", ("cmp", "eq", ("load", "value", self.next_label.name, ()), ("num", k, 0)), [("gotoref", ("para", self.handlers[k - 1], None, ln))], jump)
            ]
        out += jump

    def cics_start(self) -> list:
        """What a task receives when it starts: the EIB, the COMMAREA if the program declares one, and the numbers of DFHVALUE."""
        c, text = Command(), "CICS TASK"
        for n, k in (("DFHEIBLK", "EIB"), ("DFHCOMMAREA", "COMMAREA"), *((x, x) for x in self.values)):
            if n in self.p.by:  # ty: ignore[missing-attribute]
                text += f" {k}={c.fill(('load', 'ref', self.p.by[n][0].name, ()))}"  # ty: ignore[missing-attribute]
        return [c.effect(text)]

    def labels(self) -> list[str]:
        """The paragraphs named by HANDLE CONDITION, HANDLE AID and HANDLE ABEND LABEL."""
        found, i = [], 0
        t = self.t
        while i < len(t):
            if t[i].text == "HANDLE" and t[i - 1].text == "CICS":
                abend = t[i + 1].text == "ABEND"
                while i < len(t) and t[i].text != "END-EXEC":
                    if t[i].text == "(" and t[i + 2].text == ")" and (t[i - 1].text == "LABEL" or not abend) and t[i + 1].text not in found:
                        found.append(t[i + 1].text)
                    i += 1
            i += 1
        return found

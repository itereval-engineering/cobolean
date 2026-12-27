"""IDENTIFICATION and ENVIRONMENT divisions."""

from __future__ import annotations

from cobolean.parser.model import Program
from cobolean.parser.special_names import SpecialNamesParser
from cobolean.parser.trees import DEVICES, LINE_DEVICES, UNITS
from cobolean.source import Unsupported

#: the clauses of SELECT that may follow ORGANIZATION RELATIVE; another word is the RELATIVE KEY
AFTER_ORGANIZATION = (
    "ACCESS",
    "ALTERNATE",
    "ASSIGN",
    "FILE",
    "LOCK",
    "ORGANISATION",
    "ORGANIZATION",
    "PADDING",
    "RECORD",
    "RELATIVE",
    "RESERVE",
    "SHARING",
    "STATUS",
)

#: the clauses of SELECT that may follow ASSIGN; another word is the name of the file
AFTER_ASSIGN = (
    "ACCESS",
    "ALTERNATE",
    "FILE",
    "INDEXED",
    "LINE",
    "LOCK",
    "ORGANISATION",
    "ORGANIZATION",
    "PADDING",
    "RECORD",
    "RELATIVE",
    "RESERVE",
    "SEQUENTIAL",
    "SHARING",
    "STATUS",
)


class EnvironmentParser(SpecialNamesParser):
    """IDENTIFICATION and ENVIRONMENT divisions."""

    # -- divisions -------------------------------------------------------------------------
    def program(self) -> Program:
        p = self.p
        while self.i < len(self.t):
            u = self.up()
            if u == "PROGRAM-ID":
                self.i += 1
                self.opt(".")
                self.program_id = self.token().raw or self.token().text
                p.name = self.next().text
                self.initial = "INITIAL" in [self.up(k) for k in range(next((k for k in range(5) if self.up(k) == "."), 0))]
                while self.peek() is not None and self.up(1) != "DIVISION" and not self.opt("."):
                    self.i += 1  # the period after the name is often forgotten, and compilers accept it
            elif u in ("ENVIRONMENT", "DATA", "PROCEDURE", "IDENTIFICATION", "ID") and self.up(1) == "DIVISION":
                if u == "ENVIRONMENT":
                    self.skip_to_dot()
                    self.environment()
                elif u == "DATA":
                    self.skip_to_dot()
                    self.data()
                elif u == "PROCEDURE":
                    self.i += 2
                    try:
                        self.procedure_header()
                    except Unsupported as e:
                        self.p.issue(e)
                        self.skip_to_dot()
                    self.procedure()
                    break
                else:
                    self.skip_to_dot()
            else:
                if u == "OPTIONS" and self.up(1) == ".":
                    self.p.issue(self.bad("OPTIONS"))
                self.i += 1
        if not p.paras:
            p.issue(Unsupported("no PROCEDURE DIVISION"))  # no line: this one is the end of the file
        self.keep_addresses()
        return p

    def environment(self) -> None:
        while self.i < len(self.t):
            u = self.up()
            if u in ("DATA", "PROCEDURE") and self.up(1) == "DIVISION":
                return
            if u == "SELECT":
                try:
                    self.select()
                except Unsupported as e:
                    self.p.issue(e)
                    self.skip_to_dot()
                continue
            if not self.ibm and self.crt_status_clause(u):
                continue
            if u == "DECIMAL-POINT":
                self.p.dpc = True
            if (
                u
                in (
                    "SYSERR",
                    "STDERR",
                    "SYSOUT",
                    "SYSIN",
                    "CONSOLE",
                    "C01",
                    "TOP",
                    "FORMFEED",
                    "ARGUMENT-NUMBER",
                    "ARGUMENT-VALUE",
                    "ENVIRONMENT-NAME",
                    "ENVIRONMENT-VALUE",
                    "SYSPUNCH",
                    "PRINTER",
                )
                and self.up(1) == "IS"
                and self.token(2).kind == "word"
            ):
                self.mnem[self.token(2).text] = u
                self.i += 3
                continue
            if u == "CURRENCY" and (self.ibm or not self.unused_currency()):
                self.p.issue(self.bad("CURRENCY SIGN"))
            if u == "ALPHABET" and self.harmless_alphabet():
                continue
            if u == "CLASS" and not self.ibm and self.char_class():
                continue
            if u in ("CLASS", "SWITCH-1", "UPSI-0", "ALPHABET", "CRT", "CURSOR", "SYMBOLIC", "NUMERIC"):
                self.p.issue(self.bad("SPECIAL-NAMES " + u))
            if u == "SAME" and "RECORD" in (self.up(1), self.up(2)):
                self.same_record_area()
            self.repository(u)
            self.i += 1

    def repository(self, u: str) -> None:
        """FUNCTION ALL INTRINSIC, and PROGRAM name AS "module": CALL name then calls this module."""
        if u == "FUNCTION" and "INTRINSIC" in [self.up(k) for k in range(1, 6)]:
            self.p.intrinsic = True
        if u == "PROGRAM" and self.up(1) not in ("COLLATING", "SEQUENCE") and self.token(1).kind == "word" and not self.ibm:
            self.i += 1
            name, module = self.token(), self.token(2)
            self.programs[name.text] = module.text if self.up(1) == "AS" and module.kind == "str" else name.raw or name.text

    def same_record_area(self):
        """SAME RECORD AREA FOR file file...: the files share the bytes of their records."""
        if self.up(1) != "RECORD":
            self.p.issue(self.bad("SAME RECORD AREA"))
            return
        self.i += 2
        self.opt("AREA")
        self.opt("FOR")
        files = []
        while self.up(0) in self.p.files:
            files.append(self.next().text)
        self.same.append((files, self.line))
        self.i -= 1

    def record_key(self, f: dict) -> None:
        self.opt("KEY")
        self.opt("IS")
        f["key"] = self.next().text
        while self.at("OF", "IN"):  # two fields of this name in the record are refused
            self.i += 2

    def select(self) -> None:
        self.next()
        optional = self.opt("OPTIONAL")
        n = self.next()
        f = dict(
            cob=n.text,
            name="",
            line=n.line,
            org="sequential",
            assign=None,
            status=None,
            key=None,
            depending=None,
            varying=0,
            access="sequential",
            rec=None,
            alt=[],
            optional=optional,
        )
        while not self.at("."):
            u = self.up()
            if u == "ASSIGN":
                self.i += 1
                self.opt("TO")
                device = False
                while self.at("DYNAMIC", "EXTERNAL", *DEVICES, *LINE_DEVICES, *([] if self.ibm else UNITS)):
                    if self.at("EXTERNAL") and not self.ibm and self.token(1).kind == "word":  # the word after its last hyphen, even if a field has this name
                        self.i += 1
                        f["assign"] = ("external", self.spelled(self.next()).rsplit("-", 1)[-1])  # ty: ignore[invalid-assignment]
                        break
                    if self.at("EXTERNAL"):
                        raise self.bad("ASSIGN " + self.up())
                    if self.at(*UNITS) and self.token(1).kind != "str" and self.up(1) in (".", *AFTER_ASSIGN):
                        f["assign"], f["forced"] = ("lit", UNITS[self.next().text]), True  # ty: ignore[invalid-assignment]
                        break
                    device = device or not self.at("DYNAMIC")
                    if self.at(*LINE_DEVICES) and not self.ibm:
                        f["org"] = "line"
                    self.i += 1
                if f["assign"]:
                    continue
                if self.at("KEYBOARD", "DISPLAY"):
                    raise self.bad(f"ASSIGN {self.up()} (IBM)")
                if device and self.at("LINE") and self.up(1) == "ADVANCING":
                    raise self.bad("ASSIGN " + self.up())
                if device and self.at(".", *AFTER_ASSIGN):
                    f["assign"], f["device"] = ("word", self.spelled(n)), True  # ty: ignore[invalid-assignment]
                    continue
                t = self.next()
                f["assign"] = ("lit", t.text if self.ibm else t.text.rstrip()) if t.kind == "str" else ("word", self.spelled(t))  # ty: ignore[invalid-assignment]
            elif u in ("ORGANIZATION", "ORGANISATION"):
                self.i += 1
                self.opt("IS")
            elif u == "LINE":
                self.i += 1
                self.need("SEQUENTIAL")
                f["org"] = "line"
            elif u == "SEQUENTIAL":
                self.i += 1
                f["org"] = "sequential"
            elif u in ("INDEXED", "RELATIVE"):
                self.i += 1
                if u == "RELATIVE" and not self.at(".", *AFTER_ORGANIZATION):
                    self.opt("KEY")
                    self.opt("IS")
                    f["key"] = self.next().text
                else:
                    f["org"] = u.lower()
            elif u == "ACCESS":
                self.i += 1
                self.opt("MODE")
                self.opt("IS")
                f["access"] = self.next().text.lower()
            elif u == "RECORD":
                self.i += 1
                if self.opt("DELIMITER"):
                    raise self.bad("RECORD DELIMITER")
                self.record_key(f)
            elif u == "ALTERNATE":
                self.i += 1
                self.opt("RECORD")
                self.opt("KEY")
                self.opt("IS")
                a = self.next().text
                if self.at("=", "SOURCE", "OF", "IN"):
                    raise self.bad("ALTERNATE KEY form")
                dup = False
                if self.at("WITH", "DUPLICATES"):
                    self.opt("WITH")
                    self.need("DUPLICATES")
                    dup = True
                if self.at("SUPPRESS"):
                    raise self.bad("ALTERNATE KEY SUPPRESS")
                f["alt"].append((a, dup))  # ty: ignore[missing-union-attribute]
            elif u in ("FILE", "STATUS", "SORT"):
                self.i += 1
                self.opt("STATUS")
                self.opt("IS")
                f["status"] = self.next().text
                if self.at("OF", "IN"):
                    self.i += 2
            elif u in ("LOCK", "SHARING"):
                self.i += 1
                self.opt("MODE")
                self.opt("IS")
                self.opt("WITH")
                self.next()
            elif u in ("RESERVE",):
                self.i += 2
                self.opt("AREA", "AREAS")
            else:
                raise self.bad("SELECT " + (u or "clause"))
        self.next()
        if f.get("forced"):
            f["org"] = "line"
        self.p.files[f["cob"]] = f  # ty: ignore[invalid-assignment]

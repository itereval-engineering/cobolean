"""Procedures, INCLUDE and symbols: a job as written -> the steps that run, with their DD statements."""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field, replace
from pathlib import Path

from cobolean.jcl.model import Refused
from cobolean.jcl.statements import Statement, inside, parameters, pieces, split, unquoted
from cobolean.jcl.symbols import defined, in_data, replaced
from cobolean.library import member

ENDS = ("", ".prc", ".proc", ".jcl", ".jcl.txt", ".txt")
#: and of the members that hold control statements
CONTROLS = ("", ".ctl", ".cntl", ".ctc", ".sysin", ".srt", ".txt", ".jcl", ".sql", ".parm", ".prm")
#: IBM's procedures that compile a program: the translation takes their place
COMPILERS = {
    **dict.fromkeys(("IGYWC", "IGYQC"), ("COBOL",)),
    **dict.fromkeys(("IGYWCL", "IGYQCL", "IGYWCLB"), ("COBOL", "LKED")),
    **dict.fromkeys(("IGYWCLG", "IGYQCLG"), ("COBOL", "LKED", "GO")),
    **dict.fromkeys(("IGYWCG", "IGYQCG"), ("COBOL", "GO")),
    "COBUC": ("COB",),
    "COBUCL": ("COB", "LKED"),
    "COBUCG": ("COB", "GO"),
    "COBUCLG": ("COB", "LKED", "GO"),
    **dict.fromkeys(("DSNHICOB", "DSNHCOB2", "DFHYITVL", "DFHZITCL", "DFHMAPS"), ("",)),
}
#: parameters of EXEC that are for its steps, not symbols
FOR_STEPS = ("PARM", "COND", "TIME", "REGION", "ACCT", "DYNAMNBR", "ADDRSPC", "PERFORM", "MEMLIMIT", "RD")


@dataclass
class RawDD:
    """A DD statement and those without a name that follow it."""

    name: str
    parts: list[Statement]


@dataclass
class RawStep:
    """An EXEC PGM statement with its DD statements, all symbols replaced."""

    name: str
    text: str
    line: int
    words: dict[str, str]
    dds: list[RawDD] = field(default_factory=list)


@dataclass
class Marker:
    """IF, ELSE or ENDIF between two steps."""

    op: str
    text: str
    line: int
    prefix: str = ""  # the step that runs the procedure it is in


class Library:
    """Where the members of the procedure libraries are."""

    def __init__(self, folders: Sequence[Path]) -> None:
        self.folders = folders

    def find(self, name: str) -> list[Statement] | None:
        """The statements of a member, or None."""
        for folder in self.folders:
            for end in ENDS:
                if found := member(folder, name + end):
                    return split(found.read_bytes().decode("latin-1").replace("\r\n", "\n"))
        return None

    def records(self, name: str) -> tuple[str, ...] | None:
        """The records of a member that holds control statements, or None."""
        for folder in self.folders:
            for end in CONTROLS:
                if found := member(folder, name + end):
                    text = found.read_bytes().decode("latin-1").replace("\r\n", "\n")
                    return tuple(x[:80].ljust(80) for x in text.removesuffix("\n").split("\n"))
        return None


class Expander:
    """Runs through the statements in order: SET changes the symbols from its place on."""

    def __init__(self, library: Library, symbols: dict[str, str], assumed: Sequence[str] = ()) -> None:
        self.library, self.symbols, self.assumed = library, dict(symbols), assumed
        self.listed: set[str] = set()  # EXPORT SYMLIST: the names that the data of the job can use, once they get a value
        self.exported = dict(symbols)
        self.procs: dict[str, list[Statement]] = {}
        self.depth = 0

    def expand(self, statements: Sequence[Statement], prefix: str = "") -> list[RawStep | Marker]:
        """`prefix`: the name of the step that runs the procedure being read."""
        out: list[RawStep | Marker] = []
        i, inner = 0, len(prefix) > 0
        while i < len(statements):
            s = statements[i]
            i += 1
            if s.op == "PROC" and not inner:
                end = next((k for k in range(i, len(statements)) if statements[k].op == "PEND"), None)
                if end is None:
                    raise Refused("PROC without PEND", s.line)
                self.procs[s.name] = [s, *statements[i:end]]
                i = end + 1
            elif s.op == "SET":
                self.give(defined(parameters(s)[1], self.symbols, s.line))
            elif s.op == "EXPORT":
                self.listed |= {unquoted(x) for x in pieces(inside(parameters(s)[1].get("SYMLIST", "")), s.line)}
            elif s.op == "INCLUDE":
                out += self.expand(self.included(s), prefix)
            elif s.op == "EXEC":
                end = i
                while end < len(statements) and statements[end].op in ("DD", "INCLUDE", "OUTPUT"):
                    end += 1
                out += self.exec(s, self.dds(statements[i:end]), prefix)
                i = end
            elif s.op in ("IF", "ELSE", "ENDIF"):
                out.append(Marker(s.op, replaced(s.text, self.symbols, s.line), s.line, prefix))
            elif s.op == "DD" and s.name not in ("JOBLIB", "JOBCAT", "") and (inner or out or s.name != "STEPLIB"):
                raise Refused(f"DD {s.name} outside a step", s.line)
        return out

    def give(self, values: dict[str, str]) -> None:
        """New values of symbols."""
        self.symbols |= values
        self.exported |= {k: v for k, v in values.items() if k in self.listed or "*" in self.listed}

    def included(self, s: Statement) -> list[Statement]:
        name = parameters(s)[1].get("MEMBER", "")
        found = self.library.find(replaced(name, self.symbols, s.line))
        if found is None:
            raise Refused(f"INCLUDE MEMBER={name}: not found (add its folder with --procs)", s.line)
        return found

    def dds(self, statements: Sequence[Statement]) -> list[RawDD]:
        found: list[RawDD] = []
        for s in statements:
            if s.op == "INCLUDE":
                found += self.dds(self.included(s))
            elif s.op == "DD":
                if "SYMBOLS=" in s.text:
                    s = replace(s, data=[in_data(x, self.exported, s.line + k + 1) for k, x in enumerate(s.data)])
                s = replace(s, text=replaced(s.text, self.symbols, s.line))
                if s.name:
                    found.append(RawDD(s.name, [s]))
                elif found:
                    found[-1].parts.append(s)
                else:
                    raise Refused("DD without a name", s.line)
        return found

    def exec(self, s: Statement, dds: list[RawDD], prefix: str) -> list[RawStep | Marker]:
        s = replace(s, text=replaced(s.text, self.symbols, s.line))
        places, words = parameters(s)
        name = f"{prefix}.{s.name}".strip(".") if prefix else s.name
        if "PGM" in words:
            return [RawStep(name, str(s), s.line, words, dds)]
        proc = words.pop("PROC", places[0] if places else "")
        if not proc:
            raise Refused("EXEC without PGM or PROC", s.line)
        found = self.procs.get(proc) or self.library.find(proc)
        if found is None and proc in self.assumed:
            return [RawStep(name, str(s), s.line, {"PGM": proc, **{k: v for k, v in words.items() if k == "COND"}})]
        if found is None and proc in COMPILERS:
            return self.compiled(s, words, dds, name)
        if found is None:
            raise Refused(f"procedure {proc}: not found (add its folder with --procs)", s.line)
        return self.procedure(s, found, words, dds, name)

    def compiled(self, s: Statement, words: dict[str, str], dds: list[RawDD], name: str) -> list[RawStep | Marker]:
        """One of IBM's procedures: it compiles, may link, and may run the program."""
        kinds = COMPILERS[parameters(s)[0][0] if parameters(s)[0] else parameters(s)[1]["PROC"]]
        steps: list[RawStep | Marker] = []
        for kind in kinds:
            pgm = {"GO": "*.LKED.SYSLMOD", "LKED": "HEWL"}.get(kind, "IGYCRCTL")
            steps.append(RawStep(f"{name}.{kind}".strip("."), str(s), s.line, {"PGM": pgm}))
        self.overridden(s, steps, {k: v for k, v in words.items() if k.split(".")[0] in ("PARM", "COND")}, dds)
        return steps

    def procedure(self, s: Statement, body: list[Statement], words: dict[str, str], dds: list[RawDD], name: str) -> list[RawStep | Marker]:
        """The steps of a procedure. The symbols that it sets are its own."""
        if self.depth > 15:
            raise Refused("procedures nested more than 15 deep", s.line)
        outside, listed, exported = dict(self.symbols), set(self.listed), dict(self.exported)
        head = parameters(body[0])[1] if body and body[0].op == "PROC" else {}
        given = {k: v for k, v in words.items() if k.split(".")[0] not in FOR_STEPS}
        self.give(defined(head, outside, s.line) | defined(given, outside, s.line))
        self.depth += 1
        steps = self.expand([x for x in body if x.op not in ("PROC", "PEND", "NULL")], name or "?")
        self.depth -= 1
        self.symbols, self.listed, self.exported = outside, listed, exported
        self.overridden(s, steps, {k: v for k, v in words.items() if k not in given}, dds)
        return steps

    def overridden(self, s: Statement, steps: list[RawStep | Marker], words: dict[str, str], dds: list[RawDD]) -> None:
        """What the calling EXEC and its DD statements change in the procedure."""
        real = [x for x in steps if isinstance(x, RawStep)]
        if not real:
            raise Refused("procedure without steps", s.line)
        short = {x.name.rsplit(".", 1)[-1]: x for x in reversed(real)}
        for word, value in words.items():
            key, _, step = word.partition(".")
            if step and step not in short:
                raise Refused(f"{word}: the procedure has no such step", s.line)
            for x in [short[step]] if step else real[:1] if key == "PARM" else real:
                x.words[key] = value
            if key == "PARM" and not step:
                for x in real[1:]:
                    x.words.pop("PARM", None)
        target = real[0]
        for dd in dds:
            step, _, dd_name = dd.name.rpartition(".")
            if step:
                if step not in short:
                    raise Refused(f"DD {dd.name}: the procedure has no such step", s.line)
                target = short[step]
            override(target, RawDD(dd_name, [replace(p, name=dd_name if k == 0 else "") for k, p in enumerate(dd.parts)]))


def override(step: RawStep, dd: RawDD) -> None:
    """Replace the parameters of a DD statement of the procedure, or add the statement."""
    old = next((x for x in step.dds if x.name == dd.name), None)
    if old is None:
        step.dds.append(dd)
        return
    for k, new in enumerate(dd.parts):
        if k < len(old.parts):
            old.parts[k] = merged(old.parts[k], new)
        else:
            old.parts.append(new)


#: a DD statement holds one of these; writing one of them in an override cancels the others
KINDS = ("DSN", "DSNAME", "SYSOUT", "DUMMY", "*", "DATA", "DDNAME", "PATH")


def merged(old: Statement, new: Statement) -> Statement:
    """The DD statement of a procedure with the parameters of the one that overrides it."""
    if not new.text:
        return old
    places, words = parameters(new)
    if any(p in ("*", "DATA", "DUMMY") for p in places):
        return new
    was_places, was = parameters(old)
    if any(k in words for k in KINDS):
        was_places = []
        was = {k: v for k, v in was.items() if k not in KINDS}
    if "DCB" in words and "DCB" in was:
        was["DCB"] = joined_dcb(was["DCB"], words.pop("DCB"), new.line)
    text = ",".join([*was_places, *(f"{k}={v}" for k, v in {**was, **words}.items())])
    return replace(new, text=text, data=old.data if was_places else [])


def joined_dcb(old: str, new: str, line: int) -> str:
    """DCB is replaced one subparameter at a time."""

    def cut(text: str) -> tuple[list[str], dict[str, str]]:
        return parameters(Statement("", "DD", ",".join(pieces(inside(text), line)), line))

    places, words = cut(old)
    more, others = cut(new)
    return "(" + ",".join([*(more or places), *(f"{k}={v}" for k, v in {**words, **others}.items())]) + ")"

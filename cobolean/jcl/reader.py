"""A job on disk -> a `Job`, or the reasons to refuse it. TRUSTED: the proof is about the job that it reads."""

from __future__ import annotations

import re
from collections.abc import Sequence
from dataclasses import replace
from pathlib import Path

from cobolean.jcl import utilities
from cobolean.jcl.conditions import cond, expression
from cobolean.jcl.datasets import cataloged, dd
from cobolean.jcl.model import DD, If, Job, Part, Refused, Step
from cobolean.jcl.modules import Modules
from cobolean.jcl.procedures import Expander, Library, Marker, RawDD, RawStep
from cobolean.jcl.statements import Statement, inside, jobs, parameters, pieces, split, unquoted
from cobolean.jcl.symbols import replaced

#: they help to run or to debug a program, not to give it data
NOT_DATA = {"STEPLIB", "JOBLIB", "STEPCAT", "JOBCAT", "SYSUDUMP", "SYSABEND", "SYSMDUMP", "SYSDBOUT", "CEEDUMP", "SYSTSPRT", "ABNLIGNR"}


class Reader:
    """Builds the job from its expanded steps."""

    def __init__(self, library: Library, symbols: dict[str, str], assumed: Sequence[str] = ()) -> None:
        self.assumed = assumed  # programs, steps and procedures that the user takes as done
        self.expander = Expander(library, symbols, assumed)
        self.modules = Modules()
        self.issues: list[Refused] = []
        self.notices: list[str] = []
        self.steps: list[Step] = []
        self.names: list[str] = []  # as written, one per step
        self.prefix = ""  # the step that runs the procedure being read

    def attempt(self, action, *args):  # noqa: ANN001, ANN201
        """The result, or None with the reason kept: a survey wants every reason."""
        try:
            return action(*args)
        except Refused as refusal:
            self.issues.append(refusal)
            return None

    def job(self, text: str) -> Job:
        """The whole source holds one job."""
        statements = split(text)
        heads = [s for s in statements if s.op == "JOB"]
        if len(heads) != 1:
            raise Refused("no JOB statement" if not heads else "several jobs in one file", heads[1].line if heads else 0)
        end = next((k for k, s in enumerate(statements) if s.op == "NULL" and s.line > heads[0].line), len(statements))
        head = Statement(heads[0].name, "JOB", replaced(heads[0].text, self.expander.symbols, heads[0].line), heads[0].line)
        words = parameters(head)[1]
        if "TYPRUN" in words:
            raise Refused("JOB TYPRUN= asks for a job that does not run", head.line)
        whole = cond(words.get("COND"), head.line, None)
        body = [s for s in statements[:end] if s.op != "JOB"]
        items = self.expander.expand(body)
        first = next((x.name for x in items if isinstance(x, RawStep)), "")
        if words.get("RESTART", "*") not in ("*", first):
            raise Refused(f"JOB RESTART={words['RESTART']}: the job does not start at its first step", head.line)
        read = self.block(items, 0, False)[0]
        if not self.steps and not self.issues:
            raise Refused("a job without steps")
        return Job(head.name, whole, read, self.notices, self.modules.sources, self.modules.linked)

    def block(self, items: Sequence[RawStep | Marker], i: int, nested: bool) -> tuple[tuple[Step | If, ...], int]:
        """The steps up to the ELSE or ENDIF that closes this level."""
        out: list[Step | If] = []
        while i < len(items):
            x = items[i]
            if isinstance(x, RawStep):
                if step := self.attempt(self.step, x):
                    out.append(step)
                i += 1
            elif x.op == "IF":
                self.prefix = x.prefix
                test = self.attempt(expression, x.text, x.line, self.find)
                if not self.names:
                    self.issues.append(Refused("IF before the first step", x.line))
                then, i = self.block(items, i + 1, True)
                other: tuple[Step | If, ...] = ()
                if i < len(items) and items[i].op == "ELSE":  # ty: ignore[missing-union-attribute]
                    other, i = self.block(items, i + 1, True)
                if i >= len(items) or items[i].op != "ENDIF":  # ty: ignore[missing-union-attribute]
                    raise Refused("IF without ENDIF", x.line)
                i += 1
                if test:
                    out.append(If(test, then, other, x.line))
            elif nested:
                return tuple(out), i
            else:
                raise Refused(f"{x.op} without IF", x.line)
        return tuple(out), i

    def find(self, name: str, line: int) -> str:
        """The step before this place that has this name. A name used twice does not say which one it means."""
        before = self.names[: len(self.steps)]
        inner = f"{self.prefix}.{name}"
        name = inner if self.prefix and inner in before else name  # a procedure names its own steps first
        found = [k for k, n in enumerate(before) if n == name]
        if len(found) != 1:
            raise Refused(f"step {name}: {'no step before has this name' if not found else 'several steps have this name'}", line)
        return self.steps[found[0]].name

    def earlier(self, place: str, line: int, dds: Sequence[DD]) -> Part:
        """The data set of *.DD, *.STEP.DD or *.STEP.PROCSTEP.DD."""
        step, _, name = place.rpartition(".")
        if step:
            found = self.find(step, line)
            dds = next((s.dds for s in self.steps if s.name == found), ())
        dd = next((d for d in dds if d.name == name), None)
        if not dd:
            raise Refused(f"*.{place}: not found", line)
        return dd.parts[0]

    def step(self, raw: RawStep) -> Step | None:
        """A step, its files, and what its control statements ask for."""
        written = raw.name.strip("?.")
        name = written or f"STEP{len(self.names) + 1}"
        self.prefix = name.rpartition(".")[0]
        same = self.names.count(name)
        self.names.append(name)
        unique = f"{name}#{same + 1}" if same else name
        hold = Step(unique, "", "", None, cond(None, 0, None), (), raw.line, text=raw.text)
        self.steps.append(hold)
        problems = len(self.issues)
        program = self.attempt(self.modules.program, raw) or ""
        assumed = program in self.assumed or name in self.assumed
        if utilities.makes_programs(program) or assumed:
            self.modules.note(raw)
            raw.dds = []  # its files are sources and load modules, or not our business
        dds: list[DD] = []
        for r in resolved(raw.dds):
            if r.name not in NOT_DATA and (found := self.attempt(dd, r, lambda place, line: self.earlier(place, line, dds))):  # noqa: B023
                found = self.noted(unique, r, found)
                twice = sum(d.name.partition("#")[0] == found.name for d in dds)  # both are allocated, and the program sees the first one
                dds.append(replace(found, name=f"{found.name}#{twice + 1}") if twice else found)
        self.steps.pop()
        when = self.attempt(cond, raw.words.get("COND"), raw.line, self.find)
        parm = self.attempt(parm_text, raw.words.get("PARM"), raw.line)
        self.steps.append(hold)
        if len(self.issues) > problems:
            return None
        step = Step(unique, "cobol", program, parm, when, tuple(dds), raw.line, text=raw.text)
        self.steps[-1] = step
        if assumed:
            self.notices.append(f"step {unique}: {program} is not run. You take it as done, with return code 0")
            found = replace(step, kind="utility", program="assumed_done", args=(program,), parm=None)
        else:
            found = self.attempt(utilities.read, self.with_members(step), self.notices)
        if found:
            self.steps[-1] = found
        return found

    def noted(self, step: str, raw: RawDD, found: DD) -> DD:
        """The DD statement, with what the user has to know of it."""
        if raw.parts[0].generated:
            self.notices.append(f"step {step}: the records of line {raw.parts[0].line} have no DD statement. z/OS gives them the name SYSIN")
        settled = tuple(map(cataloged, found.parts))
        if settled != found.parts:
            self.notices.append(f"line {found.line}: DISP=(NEW,KEEP) without a volume. SMS catalogs this data set, and so does the script")
        return replace(found, parts=settled)

    def with_members(self, step: Step) -> Step:
        """Control statements that are a member of a library, when this member is in one of the folders."""

        def part(p: Part) -> Part:
            m = re.fullmatch(r".*\((\S+)\)", p.name)
            lines = self.expander.library.records(m.group(1)) if m and p.kind == "dataset" else None
            if lines is None:
                return p
            self.notices.append(f"step {step.name}: {p.name} is read from the folders of the job, when the script is written")
            return Part("inline", lines=lines, recfm="F", lrecl=80)

        if not utilities.has_controls(step.program):
            return step
        return replace(step, dds=tuple(replace(d, parts=tuple(map(part, d.parts))) if d.name in utilities.CONTROL_DDS else d for d in step.dds))


def resolved(raw: Sequence[RawDD]) -> list[RawDD]:
    """DDNAME=X takes the statement X that comes later in the step, or nothing."""
    out, taken = [], set()
    for k, r in enumerate(raw):
        words = parameters(r.parts[0])[1]
        if "DDNAME" in words:
            later = next((x for x in raw[k + 1 :] if x.name == words["DDNAME"]), None)
            taken.add(words["DDNAME"])
            r = RawDD(r.name, later.parts if later else [Statement(r.name, "DD", "DUMMY", r.parts[0].line)])
        out.append(r)
    return [r for r in out if r.name not in taken]


def parm_text(text: str | None, line: int) -> str | None:
    """PARM='A,B', PARM=A or PARM=(A,'B'): one text of at most 100 characters."""
    if text is None:
        return None
    if text.startswith("("):
        text = ",".join(unquoted(p) for p in pieces(inside(text), line))
    text = unquoted(text).replace("&&", "&")
    if len(text) > 100:
        raise Refused("PARM longer than 100 characters", line)
    return text


def read(file: Path, procs: Sequence[Path], symbols: dict[str, str], assumed: Sequence[str] = ()) -> tuple[Job | None, list[Refused]]:
    """The only job of a file, and every reason to refuse it."""
    found = read_all(file, procs, symbols, assumed)
    if len(found) > 1:
        return None, [Refused("several jobs in one file")]
    return found[0]


def read_all(file: Path, procs: Sequence[Path], symbols: dict[str, str], assumed: Sequence[str] = ()) -> list[tuple[Job | None, list[Refused]]]:
    """The jobs of a file, in its order, each with the reasons to refuse it."""
    text = file.read_bytes().decode("latin-1").replace("\r\n", "\n")
    try:
        texts = jobs(text)
    except Refused as refusal:
        return [(None, [refusal])]
    return [_read(x, Library([file.parent, *procs]), symbols, assumed) for x in texts]


def _read(text: str, library: Library, symbols: dict[str, str], assumed: Sequence[str]) -> tuple[Job | None, list[Refused]]:
    reader = Reader(library, {"SYSUID": "USER", **symbols}, assumed)
    if re.search(r"&SYSUID", text) and "SYSUID" not in symbols:
        reader.notices.append("&SYSUID stands for USER (choose another name with --symbol SYSUID=NAME)")
    try:
        job = reader.job(text)
    except Refused as refusal:
        return None, [*reader.issues, refusal]
    return (None if reader.issues else job), reader.issues

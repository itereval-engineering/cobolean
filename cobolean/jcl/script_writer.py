"""A job -> the Python script that runs it. Not trusted: with --prove, Lean checks what is written here."""

from __future__ import annotations

import re

from cobolean.jcl.model import Expr, If, Job, Part, Step, Test, Value

SIGNS = {"GT": ">", "GE": ">=", "EQ": "==", "LT": "<", "LE": "<=", "NE": "!="}
#: `code op rc` bypasses the step: it runs if `rc DENIED code` for every return code
DENIED = {"GT": ">=", "GE": ">", "EQ": "!=", "LT": "<=", "LE": "<", "NE": "=="}
#: the parameters of the utilities, in the order of `Step.args`; an empty one is not written
PARAMETERS = {
    "sort": ("keys", "mode", "include", "before", "total", "after", "limits", "outputs"),
    "iefbr14": (),
    "iebgener": ("fields", "member"),
    "compiled": (),
    "assumed_done": ("program",),
}
AFTER = {"KEEP": "keep", "": "keep if there", "DELETE": "delete", "CATLG": "catalog", "PASS": "pass"}
WIDTH = 150


def quoted(text: str) -> str:
    """A Python string between double quotes."""
    return '"' + "".join("\\" + c if c in '"\\' else c if " " <= c <= "~" else f"\\x{ord(c):02x}" for c in text) + '"'


def value(v: Value) -> str:
    """An argument of a utility."""
    if isinstance(v, list):
        return "[" + ", ".join(map(value, v)) + "]"
    return quoted(v) if isinstance(v, str) else str(v)


def _bypass(t: Test) -> str:
    return f"all(rc {DENIED[t.op]} {t.code} for rc in job.codes({quoted(t.step) if t.step else ''}))"


def _expression(e: Expr) -> str:
    step = quoted(e.step) if e.step else ""
    if e.kind == "rc":
        return f"any(rc {SIGNS[e.op]} {e.code} for rc in {f'job.codes({step})' if step else 'job.highest_code()'})"
    if e.kind in ("abend", "run"):
        return f"job.{'abended' if e.kind == 'abend' else 'started'}({step})"
    if e.kind == "not":
        inner = _expression(e.of[0])
        return f"not ({inner})" if e.of[0].kind in ("and", "or") else f"not {inner}"
    return f" {e.kind} ".join(f"({_expression(x)})" if x.kind in ("and", "or") else _expression(x) for x in e.of)


def disposition(p: Part) -> tuple[str, str, str]:
    """The defaults of DISP written out: the function to call, what follows the step, and what follows an abend."""
    mode = {"": "new", "NEW": "new", "OLD": "old", "SHR": "old", "MOD": "mod"}[p.status]

    def settled(after: str) -> str:
        return "pass" if after in ("keep", "catalog") and p.kind == "temp" else after

    after = settled(AFTER[p.normal] if p.normal or mode == "mod" else "keep" if mode == "old" else "delete")
    return mode, after, settled(AFTER[p.abnormal]) if p.abnormal else after


def dataset_name(p: Part) -> str:
    """The name in the script: `&&TEMP`, `A.B(MEMBER)`, `A.B(+1)`."""
    generation = "" if p.generation is None else f"({p.generation:+d})" if p.generation else "(0)"
    return ("&&" if p.kind == "temp" else "") + p.name + generation


def _part(p: Part) -> str:
    form = [f'recfm="{p.recfm}"'] * bool(p.recfm) + [f"lrecl={p.lrecl}"] * bool(p.lrecl)
    if p.kind == "inline":
        if not p.lines:
            return "data()"
        return "data(\n" + "".join(f"        {quoted(x.rstrip())},\n" for x in p.lines) + "    )"
    if p.kind in ("dummy", "sysout"):
        return f"{p.kind}({', '.join(form)})"
    mode, after, abnormal = disposition(p)
    form += ["library=True"] * p.library
    ends = [after, abnormal] if abnormal != after else [after] if (mode, after) != ("old", "keep") else []
    return f"{mode}({', '.join([quoted(dataset_name(p)), *map(quoted, ends), *form])})"


def _program(s: Step) -> str:
    if s.kind == "cobol":
        return f"cobol({quoted(s.program)}{f', parm={quoted(s.parm)}' if s.parm is not None else ''})"
    if s.program not in PARAMETERS:
        lines = "".join(f"    {value(v)},\n" for v in s.args)
        return f"{s.program}(\n{lines})" if len(value(list(s.args))) > 80 else f"{s.program}({', '.join(map(value, s.args))})"
    named = [f"{k}={value(v)}" for k, v in zip(PARAMETERS[s.program], s.args, strict=True) if v]
    if len(", ".join(named)) > 80:
        return f"{s.program}(\n" + "".join(f"    {n},\n" for n in named) + ")"
    return f"{s.program}({', '.join(named)})"


class Writer:
    """Writes the steps in the order of the job, each under the conditions that let it run."""

    def __init__(self, job: Job) -> None:
        self.job, self.out = job, []

    def text(self, source: str, ibm: bool) -> str:
        """The whole script."""
        head = f'"""{source}"""\nfrom jobrt import *\n\n\ndef main(job):\n'
        self.block(self.job.body, 1, False)
        end = f'\n\nif __name__ == "__main__":\n    run({quoted(self.job.name)}, main{", ibm=True" if ibm else ""})\n'
        return head + "\n".join(self.out or ["    pass"]) + "\n" + end

    def block(self, body: tuple[Step | If, ...], depth: int, free: bool) -> None:
        if not body:
            self.out.append("    " * depth + "pass")
        for k, s in enumerate(body):
            if k:
                self.out.append("")
            if isinstance(s, If):
                self.branches(s, depth, free)
            else:
                self.step(s, depth, free)

    def branches(self, s: If, depth: int, free: bool) -> None:
        free = free or s.test.tests_abend()
        self.out.append("    " * depth + f"if {_expression(s.test)}:")
        self.block(s.then, depth + 1, free)
        if s.other:
            self.out.append("    " * depth + "else:")
            self.block(s.other, depth + 1, free)

    def step(self, s: Step, depth: int, free: bool) -> None:
        tests = [_bypass(t) for t in self.job.cond.tests]
        if s.cond.after_abend == "ONLY":
            tests.append("job.abended()")
        elif not s.cond.after_abend and not free:
            tests.append("not job.abended()")
        tests += [_bypass(t) for t in s.cond.tests]
        pad = "    " * depth
        self.out.append(f"{pad}# {s.line}: {re.sub(r'[^ -~]', '?', s.text)[:WIDTH]}")
        if tests:
            self.out.append(f"{pad}if {' and '.join(tests)}:")
            pad += "    "
        lines = [f"job.step({quoted(s.name)}, {_program(s)}, {{" if s.dds else f"job.step({quoted(s.name)}, {_program(s)}, {{}})"]
        for d in s.dds:
            files = _part(d.parts[0]) if len(d.parts) == 1 else "[" + ", ".join(map(_part, d.parts)) + "]"
            lines.append(f"    {quoted(d.name)}: {files},")
        lines += ["})"] * bool(s.dds)
        self.out += [pad + x for x in "\n".join(lines).split("\n")]

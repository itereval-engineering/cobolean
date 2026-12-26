"""A job -> the Lean term `Jcl.Job`. TRUSTED, like the reader: it says which job the theorem talks about."""

from __future__ import annotations

from cobolean.jcl.model import Cond, Expr, If, Job, Part, Step, Value
from cobolean.jcl.script_writer import dataset_name
from cobolean.python_reader import ls, lst

STATUS = {"": ".omitted", "NEW": ".new", "OLD": ".old", "SHR": ".shr", "MOD": ".mod"}
AFTER = {"": "none", "KEEP": "(some .keep)", "DELETE": "(some .delete)", "CATLG": "(some .catalog)", "PASS": "(some .pass)"}


def _tests(c: Cond) -> str:
    return lst(f"⟨{t.code}, .{t.op.lower()}, {ls(t.step)}⟩" for t in c.tests)


def _expression(e: Expr) -> str:
    if e.kind == "rc":
        return f"(.rc {ls(e.step)} .{e.op.lower()} {e.code})"
    if e.kind in ("abend", "run"):
        return f"(.{e.kind} {ls(e.step)})"
    return f"(.{e.kind} {' '.join(map(_expression, e.of))})"


def _value(v: Value) -> str:
    if isinstance(v, list):
        return f"(.list {lst(map(_value, v))})"
    return f"(.str {ls(v)})" if isinstance(v, str) else f"(.int ({v}))"


def _part(p: Part) -> str:
    form = f"{ls(p.recfm)} {p.lrecl}"
    if p.kind == "inline":
        return f"(.data {lst(ls(x.rstrip()) for x in p.lines)})"
    if p.kind in ("dummy", "sysout"):
        return f"(.{p.kind} {form})"
    temporary = "true" if p.kind == "temp" else "false"
    return f"(.dataset {ls(dataset_name(p))} {temporary} {STATUS[p.status]} {AFTER[p.normal]} {AFTER[p.abnormal]} {form} {'true' if p.library else 'false'})"


def _step(s: Step) -> str:
    if s.kind == "cobol":
        program = f".cobol {ls(s.program)} {f'(some {ls(s.parm)})' if s.parm is not None else 'none'}"
    else:
        program = f".utility {ls(s.program)} {lst(map(_value, s.args))}"
    dds = lst(f"({ls(d.name)}, {lst(map(_part, d.parts))})" for d in s.dds)
    after = {"": ".no", "EVEN": ".even", "ONLY": ".only"}[s.cond.after_abend]
    return f".step {{ name := {ls(s.name)}, program := {program}, tests := {_tests(s.cond)}, afterAbend := {after}, dds := {dds} }}"


def _block(body: tuple[Step | If, ...]) -> str:
    return "[" + ",\n  ".join(f".ite {_expression(s.test)} {_block(s.then)} {_block(s.other)}" if isinstance(s, If) else _step(s) for s in body) + "]"


def job(j: Job) -> str:
    """The definition `Prog.job`."""
    return f"def Prog.job : Jcl.Job where\n  tests := {_tests(j.cond)}\n  body := {_block(j.body)}"


def statement(j: Job, script: str) -> str:
    """The Lean file: the job, the script, their equality, and what follows from it for any behaviour of the programs."""
    return (
        f"import JobProof.Check\nset_option maxRecDepth 100000\nset_option maxHeartbeats 0\nopen Job\n\n{job(j)}\n\n{script}\n\n"
        "theorem Prog.check : JobProof.compile Prog.job = Prog.script := by kernel_rfl\n"
        "theorem Prog.equivalent {σ : Type} (cobol : World σ) (run : Program → Places → σ → Option (σ × Ending))\n"
        "    (same : ∀ p dds f, run p dds f = cobol.run p dds f) (files : σ) :\n"
        "    Prog.script.exec { cobol with run } files = Prog.job.exec cobol files :=\n"
        "  JobProof.equivalent Prog.check cobol run same files\n#print axioms Prog.equivalent\n"
    )

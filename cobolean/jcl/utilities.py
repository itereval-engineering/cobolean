"""The programs that come with z/OS: what their control statements ask for."""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import replace

from cobolean.jcl import idcams, libraries, sorting
from cobolean.jcl.model import Refused, Step

#: they make a program from its source: the translation takes their place
COMPILE = {"IGYCRCTL", "IKFCBL00", "IEWL", "HEWL", "HEWLH096", "IEWBLINK", "LINKEDIT", "DFHECP1$", "DFHEAP1$", "DSNHPC", "ASMA90"}
SORTS = {"SORT", "DFSORT", "SYNCSORT", "ICEMAN", "ICEMAN2"}
REFUSED = {
    *("ICETOOL", "IEBCOMPR", "IEBPTPCH", "IEHPROGM", "IEHLIST", "ICKDSF", "ADRDSSU", "AMASPZAP", "IRXJCL", "BPXBATCH", "BPXBATSL"),
    *("FTP", "SDSF", "DFHCSDUP", "DSNUTILB", "DFSRRC00", "IRRDBU00", "IFASMFDP", "IEBDG", "SMTP", "IEBEDIT", "EZACFSM1", "AOPBATCH"),
}


#: the DD statements that hold control statements
CONTROL_DDS = {"SYSIN", "SYSTSIN", "SYMNAMES"}


def makes_programs(program: str) -> bool:
    """Whether the step compiles, links or binds."""
    return program in COMPILE or program.startswith("compile:")


def has_controls(program: str) -> bool:
    """Whether its SYSIN holds control statements, and not data for a COBOL program."""
    return program in SORTS or program in READERS


def lines_of(step: Step, name: str) -> list[str] | None:
    """The control statements of a DD, which have to be in the job: elsewhere, their content is not known yet."""
    dd = step.dd(name)
    if dd is None or all(p.kind == "dummy" for p in dd.parts):
        return None
    if any(p.kind != "inline" for p in dd.parts):
        raise Refused(f"DD {name}: control statements that are not in the job", dd.line)
    return [x for p in dd.parts for x in p.lines]


def _utility(step: Step, program: str, args: list, *controls: str) -> Step:
    return replace(step.without(set(controls)), kind="utility", program=program, args=tuple(args), parm=None)


def _need(step: Step, *names: str) -> None:
    for name in names:
        if not step.dd(name):
            raise Refused(f"{step.program} without DD {name}", step.line)


def _nothing(step: Step, notices: list[str]) -> Step:
    return _utility(step, "iefbr14", [])


def _compile(step: Step, notices: list[str]) -> Step:
    notices.append(
        f"step {step.name}: {step.program.removeprefix('compile:')} makes a program from its source. The translation takes its place, with return code 0"
    )
    return replace(step, kind="utility", program="compiled", args=(), parm=None, dds=())


def _copy(step: Step, notices: list[str]) -> Step:
    _need(step, "SYSUT1", "SYSUT2")
    if step.parm:
        raise Refused(f"{step.program} with PARM", step.line)
    args = libraries.fields([x for x in lines_of(step, "SYSIN") or [] if x.strip()], step.line)
    return _utility(step, "iebgener", args, "SYSIN", "SYSPRINT")


def _copy_members(step: Step, notices: list[str]) -> Step:
    if step.parm:
        raise Refused("IEBCOPY with PARM", step.line)
    groups = libraries.copies(lines_of(step, "SYSIN") or [], step.line)
    _need(step, *(str(name) for g in groups if isinstance(g, list) for name in (g[0], *(i[0] for i in g[1]))))  # ty: ignore[not-iterable, not-subscriptable]
    return _utility(step, "iebcopy", groups, "SYSIN", "SYSPRINT", "SYSUT3", "SYSUT4")


def _update(step: Step, notices: list[str]) -> Step:
    """IEBUPDTE that only adds or replaces whole members."""
    _need(step, "SYSIN", "SYSUT2")
    if step.parm not in (None, "NEW", "MOD"):
        raise Refused(f"IEBUPDTE PARM='{step.parm}'", step.line)
    return _utility(step, "iebupdte", libraries.updates(lines_of(step, "SYSIN") or [], step.line), "SYSPRINT")


def _sort(step: Step, notices: list[str]) -> Step:
    if step.parm:
        raise Refused(f"{step.program} with PARM", step.line)
    control = lines_of(step, "SYSIN")
    if control is None:
        raise Refused(f"{step.program} without SYSIN", step.line)
    args = sorting.read(control, lines_of(step, "SYMNAMES") or [], step.line)
    for dd in [d for d in step.dds if re.fullmatch(r"SORTWK\w+|SYSPRINT|SYSOUT|SORTDIAG|SORTMSG", d.name)]:
        step = step.without({dd.name})
    _need(step, *(["SORTOUT"] if not args[-1] else []))
    if not any(d.name.startswith("SORTIN") for d in step.dds):
        raise Refused(f"{step.program} without SORTIN", step.line)
    if args[0] and args[1] != ["merge"]:
        notices.append(f"step {step.name}: records with the same key keep their order. On z/OS, this depends on the option EQUALS")
    return _utility(step, "sort", args, "SYSIN", "SYMNAMES")


def _idcams(step: Step, notices: list[str]) -> Step:
    if step.parm:
        raise Refused("IDCAMS with PARM", step.line)
    printed = step.dd("SYSPRINT")
    commands = idcams.read(lines_of(step, "SYSIN") or [], step.line)
    if not printed or printed.parts[0].kind in ("sysout", "dummy"):
        return _utility(step, "idcams", commands, "SYSIN", "SYSPRINT")
    notices.append(f"step {step.name}: the report of IDCAMS goes to a data set. Its text is not that of z/OS, and a step that reads it stops")
    return _utility(step, "idcams", commands, "SYSIN")


def _tso(step: Step, notices: list[str]) -> Step:
    """IKJEFT01 with DSN and RUN PROGRAM(X): the way to run a program that uses Db2."""
    control = lines_of(step, "SYSTSIN")
    commands = [x for x in re.sub(r"[-+] *\n", " ", "\n".join(x[:72].rstrip() for x in control or [])).upper().split("\n") if x.strip()]
    others = [x for x in commands if not re.match(r"\s*(DSN\s+S(YSTEM)?\s*\(\w+\)\s*$|END\s*$|BIND\s|RUN\s)", x)]
    runs = [x for x in commands if x.split()[0] == "RUN"]
    if step.parm or others or len(runs) > 1 or not commands:
        raise Refused(f"{step.program}: TSO commands other than DSN, BIND and RUN", step.line)
    if not runs:
        return _compile(step, notices)
    program = re.search(r"\bPROG(?:RAM)?\s*\(\s*(\w+)\s*\)", runs[0])
    if not program or program.group(1).startswith("DSN"):
        raise Refused(f"{step.program}: RUN of a program that is not COBOL", step.line)
    if len(runs) != len([x for x in commands if x.split()[0] in ("RUN", "BIND")]):
        raise Refused(f"{step.program}: BIND and RUN in the same step", step.line)
    parm = re.search(r"\bPARMS?\s*\(\s*'([^']*)'\s*\)", runs[0])
    notices.append(f"step {step.name}: {program.group(1)} asks Db2: see docs/sql-and-cics.md for what answers it")
    return replace(
        step.without({"SYSTSIN", "SYSTSPRT"}),
        kind="cobol",
        program=program.group(1),
        parm=parm.group(1) if parm else None,
        under_tso=step.program == "IKJEFT01",
    )


READERS: dict[str, Callable[[Step, list[str]], Step]] = {
    "IEFBR14": _nothing,
    "IEBGENER": _copy,
    "ICEGENER": _copy,
    "IEBCOPY": _copy_members,
    "IEBUPDTE": _update,
    "IDCAMS": _idcams,
    "IKJEFT01": _tso,
    "IKJEFT1B": _tso,
}


def read(step: Step, notices: list[str]) -> Step:
    """A step that runs a utility, with what it asks for; any other step runs a COBOL program."""
    volumes = {d.name for d in step.dds if any(p.kind == "volume" for p in d.parts)}
    if volumes and step.program not in ("IDCAMS", "IEFBR14"):
        raise Refused("DD with a volume and without DSN", step.line)
    step = step.without(volumes)
    if step.program in SORTS:
        return _sort(step, notices)
    if makes_programs(step.program):
        return _compile(step, notices)
    if step.program in READERS:
        return READERS[step.program](step, notices)
    if step.program in REFUSED:
        raise Refused(f"program {step.program}", step.line)
    if not re.fullmatch(r"[A-Z@#$][A-Z0-9@#$]{0,7}", step.program):
        raise Refused(f"PGM={step.program}", step.line)
    return step

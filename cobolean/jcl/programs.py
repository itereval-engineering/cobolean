"""The COBOL programs that a job runs: where they are, how their files meet the DD statements, and their translation."""

from __future__ import annotations

import re
import tempfile
from collections.abc import Callable, Iterator, Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from cobolean.dialect import Ibm
from cobolean.jcl.model import Job, Refused, Step
from cobolean.loading import QUOTES, ReadOptions, cobol_files, load, tokens
from cobolean.parser import Program, parse
from cobolean.parser.trees import walk_stmts
from cobolean.refusals import explain
from cobolean.source import Tok

OPENS = {"open_input": "input", "open_output": "output", "open_extend": "extend", "open_io": "io"}
DRIVER = """       IDENTIFICATION DIVISION.
       PROGRAM-ID. JCLPARM.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  JCL-PARM.
           05  JCL-PARM-LENGTH PIC S9(4) COMP VALUE {length}.
{fields}
       PROCEDURE DIVISION.
           CALL '{name}' USING JCL-PARM.
           GOBACK.
"""
#: a main program that runs past its last statement is terminated on z/OS. Called by the driver, it would return: this section,
#: added after the program, stops it as well. The name of the program that is not there is the message.
PAST_THE_END = """       JCL-PAST-THE-END SECTION.
       JCL-PAST-THE-END-1.
           CALL 'RAN PAST THE LAST STATEMENT'.
"""


@dataclass
class Ready:
    """A program to translate, for one value of PARM."""

    name: str
    parm: str | None
    program: Program
    folder: str  # its place in the folder of the job
    files: dict[str, dict[str, Any]] = field(default_factory=dict)  # DD name -> what the program says of the file
    under_tso: bool = False


class Shelf:
    """The programs of the folders given, by the name of their file, then by their PROGRAM-ID."""

    def __init__(self, folders: Sequence[Path], options: ReadOptions) -> None:
        self.options = options
        self.files: dict[str, Path] = {}
        self.ids: dict[str, Path] = {}
        for f in (f for folder in folders for f in cobol_files(folder)):
            self.files.setdefault(f.stem.upper(), f)
            for name in re.findall(r"PROGRAM-ID\s*\.\s*[\"']?([\w$-]+)", f.read_bytes().decode("latin-1"), re.I):
                self.ids.setdefault(name.upper(), f)

    def add(self, job: Job, folder: Path) -> None:
        """The sources that the job holds come first. They are written to `folder`, to be read like the others."""
        for name, text in job.sources.items():
            file = folder / f"{name}.cbl"
            file.write_text(text, encoding="latin-1")
            self.files[name] = self.ids[name] = file
        for module, source in job.modules.items():
            if file := self.files.get(source) or self.ids.get(source):
                self.files[module] = file

    def source(self, step: Step) -> Path:
        """The source of the program of a step."""
        found = self.files.get(step.program) or self.ids.get(step.program)
        if not found:
            raise Refused(f"program {step.program}: its source is not found (add its folder with --programs)", step.line)
        return found

    def find(self, main: Path, called_by_driver: bool) -> Callable[[str], list[Tok] | None]:
        """What CALL reaches. The main program is not called again, but the driver calls it."""

        def called(name: str) -> list[Tok] | None:
            f = self.ids.get(name.upper()) or self.files.get(name.upper())
            if not f or f == main and not called_by_driver:
                return None
            return tokens(f, self.options) + (self.small(PAST_THE_END) if f == main and self.options.ibm else [])

        return called

    def program(self, step: Step) -> Program:
        """The program of the step, called with its PARM if it expects one."""
        source = self.source(step)
        program, refusals = load(source, self.options)
        if refusals or program is None:
            raise Refused(f"program {step.program}: " + "; ".join(explain(refusals)[:4]), step.line)
        if not program.using:
            return self.parsed(tokens(source, self.options), source, step)
        if len(re.findall(r"^.{6} *PROGRAM-ID\b", source.read_bytes().decode("latin-1"), re.I | re.M)) > 1:
            raise Refused(f"program {step.program}: a PARM for a source that holds several programs", step.line)
        text = driver(program, step, self.program_id(source, step))
        return self.parsed(self.small(text), source, step, True)

    def small(self, text: str) -> list[Tok]:
        """The tokens of a text written here."""
        with tempfile.TemporaryDirectory() as work:
            file = Path(work, "JCLPARM.cbl")
            file.write_text(text, encoding="latin-1")
            return tokens(file, ReadOptions(False, [], self.options.ibm, self.options.quote))

    def program_id(self, source: Path, step: Step) -> str:
        """CALL finds a program by its PROGRAM-ID."""
        m = re.search(r"PROGRAM-ID\s*\.\s*[\"']?([\w$-]+)", source.read_bytes().decode("latin-1"), re.I)
        if not m or self.ids.get(m.group(1).upper()) != source:
            raise Refused(f"program {step.program}: several sources have its PROGRAM-ID", step.line)
        return m.group(1).upper()

    def parsed(self, toks: list[Tok], source: Path, step: Step, called_by_driver: bool = False) -> Program:
        dialect = Ibm(self.options.ibm, quote=QUOTES[self.options.quote]) if self.options.ibm else None
        program = parse(toks, self.find(source, called_by_driver), dialect)
        if program.issues:
            raise Refused(f"program {step.program}: " + "; ".join(explain(program.issues)[:4]), step.line)
        return program


def driver(program: Program, step: Step, name: str) -> str:
    """A COBOL program that calls the real one the way z/OS does: the length of PARM, then its characters.

    Translating it with the rest puts the passing of PARM under the proof. After the characters given, the area holds spaces;
    on z/OS it holds anything."""
    area = [x for x in program.linkage if x.cob == program.using[0]]
    if len(program.using) != 1 or len(area) != 1 or len(area[0].children) < 2 or area[0].children[0].size != 2 or area[0].children[0].kind[0] != "num":
        raise Refused(f"program {step.program}: PROCEDURE DIVISION USING something else than a length and the text of PARM", step.line)
    room, parm = area[0].size - 2, step.parm or ""
    if len(parm) > room:
        raise Refused(f"PARM of {len(parm)} characters, and program {step.program} has room for {room}", step.line)
    fields = []
    padded = parm.ljust(room) if room <= 200 else parm + " "
    for at in range(0, len(padded), 30):
        cut = padded[at : at + 30]
        size = len(cut) if len(padded) == room or at + 30 < len(padded) else room - at
        quoted = "SPACES" if not cut.strip() else "'" + cut.replace("'", "''") + "'"
        fields += [f"           05  FILLER PIC X({size}) VALUE", f"               {quoted}."]
    return DRIVER.format(length=len(parm), fields="\n".join(fields), name=name)


def _offset(item: Any) -> int:
    """The place of a field in its record."""
    if item.parent is None:
        return 0
    at, places = 0, {}
    for c in item.parent.children:
        places[c.name] = places.get(c.redefines, at) if c.redefines else at
        if c is item:
            return _offset(item.parent) + places[c.name]
        at += 0 if c.redefines else c.size * max(1, c.occurs)
    raise AssertionError


def _effects(program: Program) -> Iterator[tuple[str, str]]:
    """(library function, file) for every statement on a file."""
    for _, _, body in program.paras:
        for s in walk_stmts(body):
            if s[0] in ("eff", "effif") and s[2]:
                names = [a[1] for a in s[2] if isinstance(a, tuple) and a[0] == "str"]
                for name in names[1:] if s[1] in ("sort_using", "sort_giving") else names[:1]:
                    yield s[1], name


def files_of(program: Program, name: str, line: int) -> dict[str, dict[str, Any]]:
    """What the program says of each file that it opens, by DD name: the last word of ASSIGN TO UT-S-CUSTOMER."""
    done = list(_effects(program))
    found: dict[str, dict[str, Any]] = {}
    for f in program.files.values():
        if not f.get("used") or f.get("sd"):
            continue
        modes = {OPENS[e] for e, n in done if n == f["name"] and e in OPENS}
        modes |= {{"sort_using": "input", "sort_giving": "output"}[e] for e, n in done if n == f["name"] and e in ("sort_using", "sort_giving")}
        if not modes:
            continue
        assign = f["assign"][1] if f["assign"] else ""
        dd = assign.upper().rpartition("-")[2]
        if f.get("to") or not re.fullmatch(r"[A-Z@#$][A-Z0-9@#$]{0,7}", dd) or not re.fullmatch(r"[\w@#$-]+", assign):
            raise Refused(f"program {name}: file {f['cob']} is not assigned to a DD name", line)
        if dd in found:
            raise Refused(f"program {name}: two files on DD {dd}", line)
        size, printed = f["rec"].size, any(e in ("write_after", "write_before") for e, n in done if n == f["name"])
        recfm = "L" if f["org"] == "line" else "V" if f["varying"] else "F"
        found[dd] = {
            "assign": assign,
            "org": f["org"],
            "modes": sorted(modes),
            "recfm": recfm,
            # a printed line has a control character before it: one more on z/OS
            "lrecl": [size + 4] if recfm == "V" else [size + 1, size] if printed else [size],
            "print": printed,
            "optional": bool(f.get("optional")),
            "key": [_offset(f["keys"][0]), f["keys"][0].size] if f.get("keys") else [],
            "alternate": [[_offset(k), k.size] for k in f.get("keys", [])[1:]],
        }
    return found


def _accepts(program: Program) -> bool:
    """Whether the program reads SYSIN with ACCEPT."""
    reads = {"accept", "accept_raw", "accept_omitted"}
    return any(s[0] in ("eff", "effif") and s[1] in reads for _, _, body in program.paras for s in walk_stmts(body))


def _checked(step: Step, ready: Ready) -> None:
    """What can be refused before the job runs: a file without a DD statement, records of another size."""
    for dd, f in ready.files.items():
        found = step.dd(dd)
        if found is None:
            if not f["optional"]:
                raise Refused(f"step {step.name}: program {step.program} opens a file on DD {dd}, which is not there", step.line)
            continue
        for p in found.parts:
            if p.kind == "inline" and f["org"] == "sequential" and 80 not in f["lrecl"]:
                raise Refused(f"DD {dd}: records of 80 in the job, of {f['lrecl'][0]} in program {step.program}", found.line)
            if p.kind in ("dataset", "temp") and p.lrecl and f["org"] == "sequential" and p.lrecl not in f["lrecl"]:
                raise Refused(f"DD {dd}: LRECL={p.lrecl}, and records of {f['lrecl'][0]} in program {step.program} (file status 39 on z/OS)", found.line)
    if step.dd("SYSIN") is None and _accepts(ready.program):
        raise Refused(f"step {step.name}: program {step.program} reads SYSIN with ACCEPT, and there is no DD SYSIN", step.line)
    screen = step.dd("SYSOUT")
    if screen and "SYSOUT" not in ready.files and screen.parts[0].kind not in ("sysout", "dummy"):
        raise Refused("DD SYSOUT: what DISPLAY writes goes to a data set", screen.line)


def gather(job: Job, shelf: Shelf) -> tuple[list[Ready], list[Refused]]:
    """Every program of the job, once for each PARM."""
    found: dict[tuple[str, str | None], Ready] = {}
    issues: list[Refused] = []
    for step in (s for s in job.steps() if s.kind == "cobol"):
        key = (step.program, step.parm)
        try:
            if key not in found:
                same = sum(1 for name, _ in found if name == step.program)
                program = shelf.program(step)
                folder = step.program.lower() + (f"-{same + 1}" if same else "")
                found[key] = Ready(step.program, step.parm, program, folder, files_of(program, step.program, step.line))
            found[key].under_tso |= step.under_tso
            _checked(step, found[key])
        except Refused as refusal:
            issues.append(refusal)
    return list(found.values()), issues

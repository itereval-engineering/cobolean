"""The steps of a job: their data sets are allocated, a program runs, they are disposed of. TRUSTED: tested, not proved."""

import json
import re
import shutil
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

from jobrt.catalog import Catalog, JclError, Outside


@dataclass
class Place:
    """A data set as a DD statement gives it."""

    mode: str
    name: str = ""
    after: str = "keep"
    after_abend: str = "keep"
    recfm: str = ""
    lrecl: int = 0
    lines: tuple = ()
    library: bool = False


@dataclass
class File:
    """A data set that the step holds."""

    place: Place
    name: str  # in the catalog, or && and a name
    path: Path
    entry: dict
    created: bool = False
    append: bool = False  # DISP=MOD on a data set that exists
    library: dict | None = None  # for a member: the entry of its library

    @property
    def whole(self):
        """The data set that the disposition is about: for a member, its library."""
        return self.name if self.library is None else self.name.partition("(")[0]


@dataclass
class Step:
    """What a program sees: its data sets, and a folder of its own."""

    job: "Job"
    name: str
    files: dict = field(default_factory=dict)  # DD name -> list of File
    box: Path = Path()

    def report(self, dd, text):
        """Add to a report of the step."""
        with open(self.job.sysout / f"{self.job.unique(self.name)}.{dd}", "a", encoding="utf-8") as h:
            h.write(text + "\n")


class Job:
    """The state that the script consults."""

    def __init__(self, name, folder, spool, ibm):
        self.name, self.ibm, self.sysout = name, ibm, spool
        self.catalog = Catalog(folder, "EBCDIC" if ibm else "ASCII")
        self.ends = []  # (step, return code, or None after an abend)
        self.passed = {}  # name -> entry; a data set that is not cataloged, and waits for the next steps
        self.after_abend = {}  # name -> what an abend makes of a data set that is passed
        self.members = {}  # member of a temporary library -> its entry
        self.numbers = {}  # group -> its generations when the job started
        self.work = Path(tempfile.mkdtemp(prefix="job-"))
        groups = {k: e for k, e in self.catalog.entries.items() if e["kind"] == "group"}
        self.numbers = {k: list(e["numbers"]) for k, e in groups.items()}
        self.programs = json.loads((Path(sys.argv[0]).resolve().parent / "programs.json").read_text(encoding="utf-8"))

    # -- the conditions
    def codes(self, step=""):
        return [c for n, c in self.ends if c is not None and step in ("", n)]

    def highest_code(self):
        return [max(self.codes())] if self.codes() else []

    def abended(self, step=""):
        return any(c is None and step in ("", n) for n, c in self.ends)

    def started(self, step):
        return any(n == step for n, _ in self.ends)

    # -- the steps
    @staticmethod
    def unique(step):
        return step.replace("#", "_")

    def step(self, name, program, dds):
        step = Step(self, name, box=self.work / f"{len(self.ends)}")
        step.box.mkdir()
        step.files = self.allocate(step, dds)
        code = program(step)
        for files in step.files.values():
            for f in files:
                self.dispose(f, f.place.after if code is not None else f.place.after_abend)
        self.ends.append((name, code))
        self.catalog.save()
        shutil.rmtree(step.box)
        print(f"{name:<18} {'abend' if code is None else f'code {code}'}", flush=True)

    def allocate(self, step, dds):
        """Every data set is looked for before any is created: a step that cannot have them all does not start."""
        files = {dd: [self.find(step, dd, k, p) for k, p in enumerate(places if isinstance(places, list) else [places])] for dd, places in dds.items()}
        created = [f.whole for fs in files.values() for f in fs if f.created]
        if len(set(created)) != len(created):
            raise JclError(f"{step.name}: the same new data set twice")
        for f in (f for fs in files.values() for f in fs if f.created and f.library is None and f.entry["kind"] != "library"):
            f.path.write_bytes(b"")
        return files

    def find(self, step, dd, k, p):
        if p.mode == "sysout":
            path = self.sysout / f"{self.unique(step.name)}.{dd}"
            path.write_bytes(b"")
            return File(p, "", path, {"kind": "sequential"})
        if p.mode in ("dummy", "data"):
            path = step.box / f"{p.mode}-{dd}-{k}"
            path.write_bytes(b"".join(self.encode(x.ljust(80)) for x in p.lines))
            return File(p, "", path, {"kind": "sequential", "recfm": "F" if p.lines or p.mode == "data" else p.recfm, "lrecl": p.lrecl})
        name = self.absolute(p.name)
        if name.endswith(")"):
            return self.member(dd, p, name)
        entry = self.passed.get(name) or self.catalog.entry(name)
        path = self.temporary(name) if name.startswith("&&") else self.catalog.path(self.catalog.base(name))
        if p.mode == "new" and entry is not None:
            raise JclError(f"{dd}: {name} exists already")
        if p.mode == "old" and entry is None:
            raise JclError(f"{dd}: {name} not found in {self.catalog.folder}")
        if entry is None:
            return File(p, name, path, {"kind": "library" if p.library else "sequential", "recfm": p.recfm, "lrecl": p.lrecl, "new": True}, True)
        if entry["kind"] == "group":
            raise Outside(f"{dd}: all the generations of {name} at once")
        if entry["kind"] in ("path", "index"):
            entry = self.catalog.entry(self.catalog.base(name)) or entry
        return File(p, name, path, entry, append=p.mode == "mod")

    def member(self, dd, p, name):
        """A member of a library. The library has to exist, unless DISP creates it; OLD and SHR can add a member."""
        library = name.partition("(")[0]
        path = self.temporary(name) if name.startswith("&&") else self.catalog.path(name)
        holder = self.passed.get(library) or self.catalog.entry(library)
        if holder is None and p.mode == "old":
            raise JclError(f"{dd}: {library} not found in {self.catalog.folder}")
        if holder is None:
            return File(p, name, path, {"kind": "sequential", "absent": True}, True, library={"kind": "library", "recfm": p.recfm, "lrecl": p.lrecl})
        if holder["kind"] != "library":
            raise Outside(f"{dd}: {library} is not a library")
        if p.mode != "old" and path.exists():
            raise JclError(f"{dd}: {name} exists already")
        if p.mode == "new":
            raise Outside(f"{dd}: a new member with DISP=NEW, in a library that exists")
        form = {k: holder[k] for k in ("recfm", "lrecl") if holder.get(k)}
        known = (
            (self.members.get(name) or self.catalog.entries.get(name) or {"kind": "sequential"}) if path.exists() else {"kind": "sequential", "absent": True}
        )
        return File(p, name, path, form | known, library=holder)

    def temporary(self, name):
        return self.work / ("temp-" + name[2:].replace("#", "_"))

    def absolute(self, name):
        """PAY.DAILY(+1) -> PAY.DAILY.G0002V00. The number counts from the start of the job, whatever its steps have created."""
        m = re.fullmatch(r"(.+)\(([+-]?\d+)\)", name)
        if not m:
            return name
        group, n = m.group(1), int(m.group(2))
        entry = self.catalog.entries.get(group)
        if not entry or entry["kind"] != "group":
            raise JclError(f"{group} is not a generation data group (IDCAMS: DEFINE GDG)")
        numbers = self.numbers.setdefault(group, [])
        if n > 0:
            number = (numbers[-1] if numbers else 0) + n
            if number > 9999:
                raise Outside(f"{group}: more than 9999 generations")
            return f"{group}.G{number:04d}V00"
        if len(numbers) < 1 - n:
            raise JclError(f"{name}: no such generation")
        return f"{group}.G{numbers[n - 1]:04d}V00"

    def dispose(self, f, after):
        """What becomes of a data set. A member stays or goes with its library."""
        if not f.name:
            return
        name, waits = f.whole, f.created or f.whole in self.passed
        entry = self.settled(f)
        if after == "keep if there":
            if name in self.passed:
                raise Outside(f"{name}: DISP=MOD without what becomes of a data set that a step has passed")
            after = "delete" if f.created else "keep"
        if after == "delete":
            self.passed.pop(name, None)
            self.forget(name)
        elif after == "pass" and waits:
            self.passed[name] = entry
            self.after_abend[name] = f.place.after_abend
        elif after == "catalog" and waits:
            self.passed.pop(name, None)
            self.catalog.add(name, entry)
        elif after == "keep" and waits:
            raise Outside(f"{name} is kept without a name in the catalog")

    def settled(self, f):
        """What to remember of the data set, or of the library once a member is known."""
        entry = {k: v for k, v in f.entry.items() if k not in ("new", "absent")}
        if f.library is None:
            return entry
        if f.path.exists():
            (self.members if f.name.startswith("&&") else self.catalog.entries)[f.name] = entry
            for k in ("recfm", "lrecl"):
                f.library[k] = f.library.get(k) or entry.get(k)
        return f.library

    def forget(self, name):
        """The files of a data set go, those of its members too."""
        if not name.startswith("&&"):
            self.catalog.remove(name)
            return
        for path in [self.temporary(name), *(p for p in self.work.iterdir() if p.name.startswith(self.temporary(name).name + "("))]:
            path.unlink(missing_ok=True)

    def unreceived(self):
        """A data set that was still passed, and that DISP=(,PASS,CATLG) might catalog when the job goes wrong."""
        return next((n for n in self.passed if self.after_abend[n] in ("catalog", "keep")), "")

    def finish(self):
        """At the end of the job, what was passed and never cataloged goes."""
        for name in self.passed:
            self.forget(name)
        self.catalog.save()

    # -- characters
    def encode(self, text):
        raw = text.encode("latin-1")
        return raw.translate(_tables()[0]) if self.ibm else raw

    def decode(self, raw):
        return (raw.translate(_tables()[1]) if self.ibm else raw).decode("latin-1")


_TABLES = []


def _tables():
    """ASCII to EBCDIC (code page 037, as the translated programs), and back."""
    if not _TABLES:
        to = bytes(range(256)).decode("latin-1").encode("cp037")
        _TABLES[:] = [to, bytes(to.index(i) for i in range(256))]
    return _TABLES

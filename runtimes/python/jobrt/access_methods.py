"""IDCAMS. TRUSTED: tested against its documentation, not proved, and never compared with a mainframe."""

from jobrt.catalog import Outside
from jobrt.records import insert, load, load_one, store
from jobrt.steps import File, Place


class _Idcams:
    def __init__(self, step):
        self.step, self.catalog = step, step.job.catalog
        self.lastcc = self.maxcc = 0

    def run(self, commands):
        for name, *args in commands:
            if name == "set":  # LASTCC can raise MAXCC, and MAXCC says nothing of the last command
                setattr(self, args[0], min(args[1], 16))
                self.maxcc = max(self.maxcc, self.lastcc) if args[0] == "lastcc" else self.maxcc
            elif name == "if":
                which, op, n, then, other = args
                a = getattr(self, which)
                self.run(then if {"EQ": a == n, "NE": a != n, "GT": a > n, "GE": a >= n, "LT": a < n, "LE": a <= n}[op] else other)
            else:
                self.lastcc = getattr(self, name)(*args)
                self.maxcc = max(self.maxcc, self.lastcc)
                self.step.report("SYSPRINT", f"{name.upper().replace('_', ' ')} {' '.join(map(str, args))}: condition code {self.lastcc}")

    def _matching(self, pattern):
        """The names that a generic name stands for: * is one qualifier. A name without * stands for itself."""
        if "*" not in pattern:
            return [pattern] if self.catalog.entry(pattern) is not None else []
        asked = pattern.split(".")
        cut = [n.split(".") for n in self.catalog.names()]
        return [".".join(n) for n in cut if len(n) == len(asked) and all(a in ("*", x) for a, x in zip(asked, n, strict=True))]

    def delete(self, kind, *patterns):
        code = 0
        for pattern in patterns:
            found = self._matching(pattern)
            code = max([code, *(self._deleted(kind, n) for n in found)]) if found else 8
        return code

    def _deleted(self, kind, name):
        entry = self.catalog.entry(name)
        if entry["kind"] == "group":
            raise Outside(f"IDCAMS DELETE {name}, a generation data group, without GDG")
        if kind and name not in self.catalog.entries and entry["kind"] == "sequential":
            raise Outside(f"IDCAMS DELETE {name} {kind.upper()}: a file put there by hand, whose type is not known")
        real = entry["kind"] if entry["kind"] in ("index", "path") else "cluster" if entry["kind"] == "indexed" or entry.get("esds") else "nonvsam"
        if kind not in ("", real):
            return 8
        self.catalog.remove(name)
        return 0

    def delete_group(self, force, *names):
        return max(self._group_deleted(name, force) for name in names)

    def _group_deleted(self, name, force):
        entry = self.catalog.entry(name)
        if entry is None or entry["kind"] != "group" or entry["numbers"] and not force:
            return 8
        for n in list(entry["numbers"]):
            self.catalog.remove(f"{name}.G{n:04d}V00")
        self.catalog.remove(name)
        self.step.job.numbers.pop(name, None)
        return 0

    def alter(self, name, limit):
        entry = self.catalog.entry(name)
        if entry is None:
            return 8
        if limit and entry["kind"] != "group":
            raise Outside(f"IDCAMS ALTER LIMIT of {name}, which is not a generation data group")
        if limit and len(entry["numbers"]) > limit:
            raise Outside(f"IDCAMS ALTER LIMIT({limit}) of {name}, which has {len(entry['numbers'])} generations")
        entry["limit"] = limit or entry.get("limit", 0)
        return 0

    def rename(self, name, new):
        if self.catalog.entry(name) is None:
            return 8
        if self.catalog.entry(new) is not None or self.catalog.generation(name)[1] or self.catalog.entry(name)["kind"] == "group":
            raise Outside(f"IDCAMS ALTER {name} NEWNAME({new}): the new name exists, or a generation gets another name")
        self.catalog.rename(name, new)
        return 0

    def _define(self, name, entry, content=True):
        if self.catalog.entry(name) is not None:
            return 12
        self.catalog.entries[name] = entry
        if content:
            self.catalog.path(name).write_bytes(b"")
        return 0

    def define_cluster(self, name, lrecl, key_size, key_at, reuse):
        if key_at + key_size > lrecl or not key_size:
            return 12
        return self._define(name, {"kind": "indexed", "lrecl": lrecl, "key": [key_at, key_size], "reuse": bool(reuse)})

    def define_sequential(self, name, lrecl, reuse):
        return self._define(name, {"kind": "sequential", "recfm": "F", "lrecl": lrecl, "esds": True, "reuse": bool(reuse)})

    def define_group(self, name, limit, empty):
        return self._define(name, {"kind": "group", "limit": limit, "empty": bool(empty), "numbers": []}, False)

    def define_index(self, name, of, key_size, key_at):
        base = self.catalog.entry(of)
        if base is None or base["kind"] != "indexed":
            return 12
        return self._define(name, {"kind": "index", "of": of, "key": [key_at, key_size]}, False)

    def define_path(self, name, of):
        if self.catalog.entry(of) is None:
            return 12
        return self._define(name, {"kind": "path", "of": of}, False)

    def build_index(self, *places):
        """The index is made when a program opens the file: only its definition counts."""
        for kind, name in (places[:2], places[2:]):
            if self._file(kind, name) is None:
                return 12
        return 0

    def _file(self, kind, name):
        """The data set behind INFILE(dd) or INDATASET(name), or None."""
        if kind == "dd":
            found = self.step.files.get(name)
            return found[0] if found else None
        entry = self.catalog.entry(self.catalog.base(name))
        return File(Place("old", name), name, self.catalog.path(self.catalog.base(name)), entry) if entry else None

    def repro(self, kind, name, to_kind, to_name, replace, reuse):
        source, target = self._file(kind, name), self._file(to_kind, to_name)
        if source is None or target is None:
            return 12
        if source.entry["kind"] == "indexed" and not source.path.stat().st_size:
            raise Outside(f"IDCAMS REPRO of {source.name}, which was never loaded")
        records = load(self.step, name) if kind == "dd" else load_one(self.step, source)
        if target.entry["kind"] != "indexed" and not target.entry.get("esds"):
            store(self.step, target, records)
            return 0
        if reuse and target.path.stat().st_size:
            if not target.entry.get("reuse"):
                return 12
            target.path.write_bytes(b"")
        if target.entry["kind"] == "indexed":
            insert(target, records, bool(replace))
        else:  # the records of an entry-sequenced cluster go after those that are there
            target.append = True
            store(self.step, target, records)
        return 0

    def print(self, kind, name):
        f = self._file(kind, name)
        if f and f.path.exists() and not f.path.stat().st_size:
            if f.entry["kind"] == "indexed":
                raise Outside(f"IDCAMS PRINT of {f.name}, which was never loaded")
            return self._not_shown("PRINT", False, 4)
        return self._not_shown("PRINT", f is not None, 12)

    def listcat(self, *names):
        return self._not_shown("LISTCAT", all(self._matching(n) for n in names), 4)

    def listcat_level(self, level):
        """The names that start with these qualifiers and have more."""
        asked = level.split(".")
        cut = [n.split(".") for n in self.catalog.names()]
        found = any(len(n) > len(asked) and all(a in ("*", x) for a, x in zip(asked, n, strict=False)) for n in cut)
        return self._not_shown("LISTCAT", found, 4)

    def _not_shown(self, command, found, code):
        self.step.report("SYSPRINT", f"(Cobolean does not reproduce the report of {command})")
        return 0 if found else code

    def verify(self, kind, name):
        return 0 if self._file(kind, name) is not None else 12


def run(step, commands):
    """The highest condition code, or the one that SET MAXCC gives."""
    r = _Idcams(step)
    r.run(commands)
    for f in step.files.get("SYSPRINT", []):  # the report, whose text is not that of z/OS: nothing can read it
        f.path.touch()
        f.entry.update(kind="sequential", print=True)
    return r.maxcc

"""IEBCOPY, IEBUPDTE and IEBGENER. TRUSTED: tested against their documentation, not proved, never compared with a mainframe."""

from jobrt.catalog import Outside
from jobrt.records import Records, load, load_one, store
from jobrt.steps import File, Place


class Library:
    """The members of a library that a step holds."""

    def __init__(self, step, dd):
        if dd not in step.files or len(step.files[dd]) != 1:
            raise Outside(f"{dd}: one library is expected")
        self.step, self.job, self.file = step, step.job, step.files[dd][0]
        if self.file.entry["kind"] != "library":
            raise Outside(f"{dd}: {self.file.name or self.file.place.mode} is not a library")

    def path(self, member):
        name = f"{self.file.name}({member})"
        return self.job.temporary(name) if name.startswith("&&") else self.job.catalog.path(name)

    def names(self):
        start = self.path("").name[:-1]
        return sorted(p.name[len(start) : -1] for p in self.path("").parent.iterdir() if p.name.startswith(start))

    def member(self, name):
        """The member, as if a DD statement named it."""
        full, form = f"{self.file.name}({name})", {k: self.file.entry[k] for k in ("recfm", "lrecl") if self.file.entry.get(k)}
        known = self.job.members.get(full) or self.job.catalog.entries.get(full) or {}
        return File(Place("old", full), full, self.path(name), {"kind": "sequential"} | form | known, library=self.file.entry)

    def write(self, name, records):
        f = self.member(name)
        store(self.step, f, records)
        self.job.settled(f)


def copied(step, fields, member):
    """IEBGENER: copy, with the form of the input if the output does not give one."""
    records, target = load(step, "SYSUT1"), step.files["SYSUT2"][0]
    if fields:
        size = target.place.lrecl or (0 if target.created else target.entry.get("lrecl")) or records.lrecl
        if records.variable:
            raise Outside("IEBGENER: RECORD FIELD= for records of variable size")
        records = Records([_edited(step, fields, r, size) for r in records.rows], False, size)
    if member:
        Library(step, "SYSUT2").write(member, records)
    else:
        store(step, target, records)
    return 0


def _edited(step, fields, row, size):
    """The fields take their places. What no field fills is anything on z/OS: this stops."""
    out, filled = bytearray(size), set()
    for length, source, column in fields:
        piece = step.job.encode(source) if isinstance(source, str) else row[source - 1 : source - 1 + length]
        if len(piece) != length or column - 1 + length > size:
            raise Outside(f"IEBGENER: a field of {length} at {column} does not fit in the records")
        out[column - 1 : column - 1 + length] = piece
        filled |= set(range(column - 1, column - 1 + length))
    if len(filled) != size:
        raise Outside(f"IEBGENER: the fields fill {len(filled)} of the {size} characters of the new record")
    return bytes(out)


def iebcopy(step, groups):
    """Members of some libraries to another one. Where the documentation leaves a doubt on the return code, this stops."""
    for output, inputs, way, members in groups:
        target = Library(step, output)
        there = set(target.names())
        for source, name, new, replace in _chosen(step, inputs, way, members):
            if source.file.name == target.file.name:
                if name != new:
                    raise Outside("IEBCOPY: another name in the same library")
                continue  # a library copied to itself is compressed
            if new in there and not replace:
                raise Outside(f"IEBCOPY: {new} is already in {target.file.name}, and the copy does not say R")
            target.write(new, load_one(step, source.member(name)))
            there.add(new)
    return 0


def _chosen(step, inputs, way, members):
    """(library, member, new name, replace), in the order of the copy."""
    libraries = [(Library(step, dd), replace) for dd, replace in inputs]
    if way != "select":
        return [(lib, n, n, replace) for lib, replace in libraries for n in lib.names() if n not in members]
    out = []
    for name, new, replace in members:
        found = next(((lib, r) for lib, r in libraries if name in lib.names()), None)
        if not found:
            raise Outside(f"IEBCOPY: SELECT MEMBER={name}, which no input holds")
        out.append((found[0], name, new, replace or found[1]))
    return out


def iebupdte(step, members):
    """The members that the control statements hold, numbered in columns 73 to 80 if they ask for it."""
    lines, target = load(step, "SYSIN").rows, Library(step, "SYSUT2")
    for name, start, end, first, increment, replace in members:
        if (name in target.names()) != bool(replace):
            raise Outside(f"IEBUPDTE: {name} is {'not ' if replace else 'already '}in {target.file.name}")
        rows = lines[start:end]
        if increment:
            rows = [r[:72] + step.job.encode(f"{first + k * increment:08d}"[-8:]) for k, r in enumerate(rows)]
        target.write(name, Records(rows, False, 80))
    return 0

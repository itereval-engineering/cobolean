"""The catalog of a job: the data sets of a folder, and what their files do not say. TRUSTED: tested, not proved."""

import json
import re


class JclError(Exception):
    """The job stops: no step runs any more, not even with COND=EVEN."""


class Outside(Exception):
    """A case that is not modelled."""


class Catalog:
    """The data sets of a folder. An entry says what the file does not: kind, recfm, lrecl, key."""

    def __init__(self, folder, encoding):
        self.folder, self.place = folder, folder / ".catalog.json"
        known = json.loads(self.place.read_text(encoding="utf-8")) if self.place.exists() else {"encoding": encoding, "entries": {}}
        if known["encoding"] != encoding:
            raise Outside(f"the files of {folder} are in {known['encoding']}, and this job reads {encoding}")
        self.encoding, self.entries = encoding, known["entries"]

    def save(self):
        text = json.dumps({"encoding": self.encoding, "entries": self.entries}, indent=1, sort_keys=True)
        draft = self.place.with_suffix(".new")
        draft.write_text(text, encoding="utf-8")
        draft.replace(self.place)

    def path(self, name):
        return self.folder / name

    def entry(self, name):
        """What is known of a data set, or None if it does not exist. A file put there by hand has no entry yet."""
        if name in self.entries:
            return self.entries[name]
        if self.path(name).is_file():
            return {"kind": "sequential"}
        return {"kind": "library"} if self.members(name) else None

    def names(self):
        """Every data set, a library counting once."""
        files = {p.name.partition("(")[0] for p in self.folder.iterdir() if p.is_file() and not p.name.startswith(".")}
        return sorted(files | {n.partition("(")[0] for n in self.entries})

    def rename(self, name, new):
        """The data set, its members, and what is known of them, under another name."""
        for old in [name, *(f"{name}({m})" for m in self.members(name))]:
            if self.path(old).exists():
                self.path(old).replace(self.path(new + old[len(name) :]))
            if old in self.entries:
                self.entries[new + old[len(name) :]] = self.entries.pop(old)
        for entry in self.entries.values():
            if entry.get("of") == name:
                entry["of"] = new

    def members(self, library):
        """The members of a library: the files NAME(MEMBER)."""
        return sorted(p.name[len(library) + 1 : -1] for p in self.folder.iterdir() if p.name.startswith(library + "(") and p.name.endswith(")"))

    def describe(self, text):
        """--describe PAY.MASTER=FB,80: a mainframe keeps this in the label of the data set, a file does not."""
        m = re.fullmatch(r"([^=]+)=([FV]B?),(\d+)", text)
        if not m or not self.path(m.group(1)).is_file():
            raise JclError(f"--describe {text}: NAME=FB,80 is expected, for a file of {self.folder}")
        self.entries[m.group(1)] = {"kind": "sequential", "recfm": m.group(2), "lrecl": int(m.group(3))}

    def base(self, name):
        """The indexed file behind a path or an alternate index."""
        while (e := self.entries.get(name)) and e["kind"] in ("path", "index"):
            name = e["of"]
        return name

    def add(self, name, entry):
        self.entries[name] = entry
        base, group, number = self.generation(name)
        if group and number not in group["numbers"]:
            self.roll(base, group, number)

    def generation(self, name):
        """PAY.DAILY.G0002V00 -> PAY.DAILY, the entry of this group if there is one, and 2."""
        base, _, last = name.rpartition(".")
        entry = self.entries.get(base) if re.fullmatch(r"G\d{4}V00", last) else None
        return (base, entry, int(last[1:5])) if entry and entry["kind"] == "group" else (base, None, 0)

    def roll(self, name, group, number):
        """A new generation; the oldest go when there are more than LIMIT."""
        numbers = sorted([*group["numbers"], number])
        gone = [] if len(numbers) <= group["limit"] else numbers[:-1] if group["empty"] else numbers[: len(numbers) - group["limit"]]
        group["numbers"] = [n for n in numbers if n not in gone]
        for n in gone:
            self.remove(f"{name}.G{n:04d}V00")

    def remove(self, name):
        """Delete a data set, the members of a library, and the indexes and paths that depend on it."""
        for member in self.members(name):
            self.remove(f"{name}({member})")
        self.entries.pop(name, None)
        self.path(name).unlink(missing_ok=True)
        _, group, number = self.generation(name)
        if group and number in group["numbers"]:
            group["numbers"].remove(number)
        for other in [k for k, e in self.entries.items() if e.get("of") == name]:
            self.remove(other)

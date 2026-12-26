"""The steps that compile and link: which source is behind the name of a program."""

from __future__ import annotations

import re

from cobolean.jcl.model import Refused
from cobolean.jcl.procedures import RawStep
from cobolean.jcl.statements import parameters, unquoted

PROGRAM_ID = re.compile(r"PROGRAM-ID\s*\.\s*[\"']?([\w$-]+)", re.I)


def _member(raw: RawStep, name: str) -> str:
    """The member in brackets of the data set of a DD statement."""
    dd = next((d for d in raw.dds if d.name == name), None)
    m = re.search(r"\(([A-Z@#$][A-Z0-9@#$]*)\)$", unquoted(parameters(dd.parts[0])[1].get("DSN", ""))) if dd else None
    return m.group(1) if m else ""


class Modules:
    """What the steps read so far have made."""

    def __init__(self) -> None:
        self.sources: dict[str, str] = {}
        self.linked: dict[str, str] = {}
        self.last = ""  # the source compiled last

    def note(self, raw: RawStep) -> None:
        """A step that compiles or links: its SYSIN holds a source, or the name to give to the program."""
        data = "\n".join(x for d in raw.dds if d.name == "SYSIN" for p in d.parts for x in p.data)
        if m := PROGRAM_ID.search(data):
            self.last = m.group(1).upper()
            self.sources[self.last] = data + "\n"
        elif raw.words["PGM"] == "IGYCRCTL" and _member(raw, "SYSIN"):
            self.last = _member(raw, "SYSIN")
        named = re.search(r"^ +NAME +([A-Z@#$][A-Z0-9@#$]*)", data, re.M)
        name = named.group(1) if named and not m else _member(raw, "SYSLMOD")
        if name and self.last:
            self.linked[name] = self.last

    def program(self, raw: RawStep) -> str:
        """PGM=, or the program that a step before has linked: PGM=*.LKED.SYSLMOD."""
        name = raw.words["PGM"]
        if not name.startswith("*."):
            return name
        if not self.last or not name.endswith(".SYSLMOD"):
            raise Refused(f"PGM={name}: the source of this program is not in the job", raw.line)
        return self.last

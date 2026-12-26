"""The commands of IDCAMS -> lists: ["delete", type, name...], ["define_cluster", name, ...], ["if", ...]."""

from __future__ import annotations

import re
from collections.abc import Sequence

from cobolean.jcl.idcams_define import NO_EFFECT, Definitions
from cobolean.jcl.idcams_text import ENDS, tokens
from cobolean.jcl.model import Refused, Value

OPS = {"EQ": "EQ", "=": "EQ", "NE": "NE", "¬=": "NE", "GT": "GT", ">": "GT", "LT": "LT", "<": "LT", "GE": "GE", ">=": "GE", "LE": "LE", "<=": "LE"}

#: the type of entry that DELETE names
KINDS = {"CLUSTER": "cluster", "CL": "cluster", "NONVSAM": "nonvsam", "NVSAM": "nonvsam", "AIX": "index", "ALTERNATEINDEX": "index", "PATH": "path"}
KINDS |= {"GDG": "group", "GENERATIONDATAGROUP": "group"}
#: what LISTCAT shows of each entry: its report is not reproduced
LISTED = {"CATALOG", "CAT", "ALL", "NAME", "VOLUME", "ALLOCATION", "HISTORY", "GDG", "CLUSTER", "NONVSAM", "ALIAS"}


class _Reader(Definitions):
    def commands(self, inner: bool = False) -> list[Value]:
        out: list[Value] = []
        while self.i < len(self.t):
            if self.up() in ENDS:
                self.i += 1
            elif self.up() == "END" and inner:
                self.i += 1
                return out
            else:
                out.append(self.command())
        if inner:
            raise self.bad("DO without END")
        return out

    def command(self) -> list[Value]:
        word = self.take()
        if word == "IF":
            return self.conditional()
        if word == "SET":
            name, eq, value = self.take(), self.take(), self.take()
            if name not in ("MAXCC", "LASTCC") or eq != "=" or not value.isdigit():
                raise self.bad(f"SET {name}")
            return ["set", name.lower(), int(value)]
        known = {"DELETE": self.delete, "DEL": self.delete, "REPRO": self.repro, "DEFINE": self.define, "DEF": self.define}
        known |= {
            "PRINT": self.shown,
            "LISTCAT": self.listed,
            "LISTC": self.listed,
            "VERIFY": self.verify,
            "ALTER": self.alter,
            "BLDINDEX": self.index,
            "BIX": self.index,
        }
        if word not in known:
            raise self.bad(word)
        return known[word]()

    def conditional(self) -> list[Value]:
        name, op, value = self.take(), OPS.get(self.take()), self.take()
        if name not in ("MAXCC", "LASTCC") or not op or not value.isdigit() or self.take() != "THEN":
            raise self.bad("IF")
        then = self.clause()
        k = self.i
        while self.up() in ENDS:
            self.i += 1
        other: list[Value] = []
        if self.up() == "ELSE":
            if ";;" in self.t[k : self.i]:
                raise self.bad("ELSE after a blank line or a comment, which z/OS does not join to its IF")
            self.i += 1
            other = self.clause()
        else:
            self.i = k
        return ["if", name.lower(), op, int(value), then, other]

    def clause(self) -> list[Value]:
        if self.up() == "DO":
            self.i += 1
            return self.commands(True)
        if self.up() in ENDS:  # THEN and nothing: a null clause
            return []
        return [self.command()]

    def entries(self) -> list[str]:
        """The names of DELETE and ALTER: one, or a list between brackets; one * can stand for a qualifier."""
        if self.up() == "(":
            names = self.bracket()
        else:
            names = [self.take()]
            if self.up() == "(":  # a member
                names = [f"{self.name(names[0])}({self.name(' '.join(self.bracket()))})"]
                return names
        return [self.pattern(n) for n in names] or [self.pattern("")]

    def pattern(self, text: str) -> str:
        """A name where one qualifier can be an asterisk."""
        stars = text.strip("'").split(".").count("*")
        self.name(re.sub(r"(?<![^.])\*(?![^.])", "X", text) if stars == 1 else text)
        return text.strip("'")

    def delete(self) -> list[Value]:
        names = self.entries()
        others = [w for w in self.words() if w[0] not in ("CATALOG", "CAT", "FILE")]  # there is one catalog, and no volume
        kinds = {w for w, v in others if v is None}
        if len(kinds) != len(others) or kinds - {*KINDS, "PURGE", "PRG", "ERASE", "NOERASE", "SCRATCH", "FORCE"}:
            raise self.bad(f"DELETE {' '.join(w for w, _ in others)}")
        found = {KINDS[w] for w in kinds if w in KINDS}
        if len(found) > 1 or "FORCE" in kinds and found != {"group"}:
            raise self.bad(f"DELETE {' '.join(sorted(kinds))}")
        if found == {"group"}:
            if any("*" in n for n in names):
                raise self.bad("DELETE GDG of a generic name")
            return ["delete_group", int("FORCE" in kinds), *names]
        return ["delete", *(found or {""}), *names]

    def alter(self) -> list[Value]:
        """A new name, or the LIMIT of a group. The other attributes choose a place or a sharing rule."""
        names = self.entries()
        words = dict(self.words())
        if len(names) != 1 or "*" in names[0] or set(words) - NO_EFFECT - {"NEWNAME", "NEWNM", "LIMIT", "SCRATCH", "NOSCRATCH", "GDG", "CLUSTER"}:
            raise self.bad(f"ALTER {' '.join(sorted(words))}")
        new, limit = words.get("NEWNAME", words.get("NEWNM")), words.get("LIMIT")
        if new and (len(new) != 1 or limit or "(" in names[0]):
            raise self.bad("ALTER NEWNAME")
        if limit and (len(limit) != 1 or not limit[0].isdigit() or not 0 < int(limit[0]) < 256):
            raise self.bad("ALTER LIMIT")
        return ["rename", names[0], self.name(new[0])] if new else ["alter", names[0], int(limit[0]) if limit else 0]

    def places(self, words: dict[str, list[str] | None], *more: str) -> list[tuple[str, str]]:
        """INFILE(DD) or INDATASET(NAME), and their short names."""
        out = []
        for end, keys in (("in", ("INFILE", "IFILE", "INDATASET", "IDS")), ("out", ("OUTFILE", "OFILE", "OUTDATASET", "ODS"))):
            found = [(k, words[k]) for k in keys if k in words]
            if end == "out" and not more:
                continue
            if len(found) != 1 or not found[0][1] or len(found[0][1]) != 1:
                raise self.bad("without one input and one output" if more else "without one input")
            key, value = found[0]
            out.append(("dd" if "FILE" in key else "dataset", self.name(value[0])))  # ty: ignore[not-subscriptable]
        return out

    def repro(self) -> list[Value]:
        words = dict(self.words())
        if extra := set(words) - set("INFILE IFILE INDATASET IDS OUTFILE OFILE OUTDATASET ODS REPLACE REP NOREPLACE REUSE RUS NOREUSE".split()):
            raise self.bad(f"REPRO {' '.join(sorted(extra))}")
        source, target = self.places(words, "out")
        return ["repro", *source, *target, int("REPLACE" in words or "REP" in words), int("REUSE" in words or "RUS" in words)]

    def shown(self) -> list[Value]:
        """PRINT: its report is not reproduced, only its return code, which tells an empty file."""
        words = dict(self.words())
        if extra := set(words) - {"INFILE", "IFILE", "INDATASET", "IDS", "CHARACTER", "CHAR", "HEX", "DUMP", "COUNT"}:
            raise self.bad(f"PRINT {' '.join(sorted(extra))}")
        return ["print", *self.places(words)[0]]

    def listed(self) -> list[Value]:
        """LISTCAT: the return code says whether the entries are there."""
        words = dict(self.words())
        entries = words.pop("ENTRIES", words.pop("ENTRY", words.pop("ENT", None)))
        level = words.pop("LEVEL", words.pop("LVL", None))
        if set(words) - LISTED or entries and level:
            raise self.bad(f"LISTCAT {' '.join(sorted(set(words) - LISTED))}")
        if level:
            if len(level) != 1:
                raise self.bad("LISTCAT LEVEL")
            return ["listcat_level", self.pattern(level[0])]
        return ["listcat", *[self.pattern(e) for e in entries or []]]

    def verify(self) -> list[Value]:
        words = dict(self.words())
        value = next(iter(words.values()), None)
        if len(words) != 1 or not value or len(value) != 1:
            raise self.bad("VERIFY")
        key = next(iter(words))
        if key not in ("FILE", "DATASET", "FDS", "DS"):
            raise self.bad(f"VERIFY {key}")
        return ["verify", "dd" if key.startswith("F") else "dataset", self.name(value[0])]

    def index(self) -> list[Value]:
        words = dict(self.words())
        source, target = self.places({k: v for k, v in words.items() if k not in ("INTERNALSORT", "EXTERNALSORT", "ISORT", "ESORT")}, "out")
        return ["build_index", *source, *target]


def read(control: Sequence[str], line: int) -> list[Value]:
    """The commands, in order."""
    found = _Reader(tokens(control, line), line).commands()
    if not found:
        raise Refused("IDCAMS without commands", line)
    return found

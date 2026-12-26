"""DEFINE, of IDCAMS."""

from __future__ import annotations

from cobolean.jcl.idcams_text import Words
from cobolean.jcl.model import Value

#: attributes that choose a place, a speed or a sharing rule
NO_EFFECT = set(
    """VOLUMES VOLUME VOL CYLINDERS CYLINDER CYL TRACKS TRACK TRK RECORDS REC KB MB MEGABYTES KILOBYTES SHAREOPTIONS SHR ERASE NOERASE FREESPACE
    FSPC CISZ CONTROLINTERVALSIZE NOREUSE SPEED RECOVERY UNIQUE BUFFERSPACE BUFSPC BUFFERS OWNER FOR TO SPANNED NONSPANNED STORCLAS DATACLAS
    MGMTCLAS LOG WRITECHECK NOWRITECHECK BUFSP BUFSPACE IMBED REPLICATE NOREPLICATE NOIMBED""".split()
)


class Definitions(Words):
    """DEFINE CLUSTER, GENERATIONDATAGROUP, ALTERNATEINDEX and PATH."""

    def define(self) -> list[Value]:
        """One DEFINE. DATA and INDEX can follow the definition of the cluster, or stand inside it."""
        kind = self.take()
        if self.up() != "(":
            raise self.bad(f"DEFINE {kind}")
        attributes = self.attributes(self.bracket())
        rest = self.words()
        if other := [w for w, _ in rest if w not in ("DATA", "INDEX", "CATALOG", "CAT")]:
            raise self.bad(f"DEFINE {kind} {other[0]}")
        for _, inner in (r for r in rest if r[0] in ("DATA", "INDEX")):  # KEYS or RECORDSIZE may be given for the DATA component
            attributes = {**{k: v for k, v in self.attributes(inner or []).items() if k in ("KEYS", "RECORDSIZE", "RECSZ")}, **attributes}
        kinds = {"CLUSTER": self.cluster, "CL": self.cluster, "GDG": self.group, "GENERATIONDATAGROUP": self.group}
        kinds |= {"AIX": self.alternate, "ALTERNATEINDEX": self.alternate, "PATH": self.path}
        if kind not in kinds:
            raise self.bad(f"DEFINE {kind}")
        return kinds[kind](attributes)

    def attributes(self, words: list[str]) -> dict[str, list[str]]:
        inner = Words([*words, ";"], self.line)
        return {k: v or [] for k, v in inner.words()}

    def named(self, a: dict[str, list[str]], allowed: set[str]) -> str:
        if extra := set(a) - allowed - NO_EFFECT - {"NAME"}:
            raise self.bad(f"DEFINE {' '.join(sorted(extra))}")
        if len(a.get("NAME", [])) != 1:
            raise self.bad("DEFINE without NAME")
        return self.name(a["NAME"][0])

    def numbers(self, a: dict[str, list[str]], *keys: str) -> list[int]:
        found = next((a[k] for k in keys if k in a), [])
        if len(found) != 2 or not all(x.isdigit() for x in found):
            raise self.bad(f"DEFINE without {keys[0]}(n n)")
        return [int(x) for x in found]

    def cluster(self, a: dict[str, list[str]]) -> list[Value]:
        name = self.named(a, {"INDEXED", "IXD", "NONINDEXED", "NIXD", "KEYS", "RECORDSIZE", "RECSZ", "REUSE", "RUS"})
        average, longest = self.numbers(a, "RECORDSIZE", "RECSZ")  # a shorter record stops the script, see jobrt/records.py
        if average > longest:
            raise self.bad(f"DEFINE CLUSTER RECORDSIZE({average} {longest})")
        reuse = int("REUSE" in a or "RUS" in a)
        if "NONINDEXED" in a or "NIXD" in a:
            return ["define_sequential", name, longest, reuse]
        return ["define_cluster", name, longest, *self.numbers(a, "KEYS"), reuse]

    def group(self, a: dict[str, list[str]]) -> list[Value]:
        name = self.named(
            a,
            set("LIMIT LIM SCRATCH SCR NOSCRATCH NSCR EMPTY EMP NOEMPTY NEMP FIFO LIFO PURGE NOPURGE EXTENDED NOEXTENDED".split()),
        )
        limit = a.get("LIMIT", a.get("LIM", []))
        if len(limit) != 1 or not limit[0].isdigit() or not 0 < int(limit[0]) < 256:
            raise self.bad("DEFINE GDG without LIMIT")
        return ["define_group", name, int(limit[0]), int("EMPTY" in a or "EMP" in a)]

    def alternate(self, a: dict[str, list[str]]) -> list[Value]:
        name = self.named(a, {"RELATE", "REL", "KEYS", "RECORDSIZE", "RECSZ", "REUSE", "UNIQUEKEY", "UNQK", "NONUNIQUEKEY", "NUNQK", "UPGRADE", "UPG"})
        related = a.get("RELATE", a.get("REL", []))
        if len(related) != 1 or {"UNIQUEKEY", "UNQK"} & set(a) and {"NONUNIQUEKEY", "NUNQK"} & set(a):
            raise self.bad("DEFINE ALTERNATEINDEX without RELATE")
        return ["define_index", name, self.name(related[0]), *self.numbers(a, "KEYS")]

    def path(self, a: dict[str, list[str]]) -> list[Value]:
        name = self.named(a, {"PATHENTRY", "PENT", "UPDATE", "NOUPDATE"})
        entry = a.get("PATHENTRY", a.get("PENT", []))
        if len(entry) != 1:
            raise self.bad("DEFINE PATH without PATHENTRY")
        return ["define_path", name, self.name(entry[0])]

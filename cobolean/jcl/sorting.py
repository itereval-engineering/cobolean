"""The control statements of SORT, as DFSORT documents them -> the arguments of `sort` in the script."""

from __future__ import annotations

import re
from collections.abc import Sequence

from cobolean.jcl.model import Refused, Value
from cobolean.jcl.sort_forms import Forms
from cobolean.jcl.statements import inside, pieces, scan

FORMATS = ("CH", "ZD", "PD", "BI", "FI")
OPS = ("EQ", "NE", "GT", "GE", "LT", "LE")
#: options that change the speed or the messages, not the records
NO_EFFECT = re.compile(
    r"(DYNALLOC\w*|EQUALS|MAINSIZE|HIPRMAX|FILSZ|SIZE|MSGPRT|VLSHRT|NOVLSHRT|CKPT|NOCHECK|SOLRF|ZDPRINT|WRKSEC|LIST|NOLIST|RESINV|AVGRLEN)(=.*)?"
)
SYMBOL = re.compile(r"([A-Za-z_$#@][A-Za-z0-9_$#@-]*),(.*)")


class _Symbols:
    """SYMNAMES: names for fields and constants."""

    def __init__(self, records: Sequence[str], line: int) -> None:
        self.known: dict[str, str] = {}
        for record in records:
            text = scan(record[:80].strip())[0]
            if not text or text.startswith("*"):
                continue
            m = SYMBOL.fullmatch(text)
            if not m or not re.fullmatch(r"\d+,\d+(,(CH|ZD|PD|BI|FI))?|C'(?:[^']|'')*'|X'[0-9A-F]+'|[+-]?\d+", m.group(2)):
                raise Refused(f"SYMNAMES {text}", line)
            self.known[m.group(1)] = m.group(2)

    def replaced(self, text: str, with_format: bool) -> str:
        """The operands with the meaning of the names."""
        if not self.known:
            return text

        def value(m: re.Match[str]) -> str:
            found = self.known.get(m.group())
            if found is None:
                return m.group()
            return re.sub(r"^(\d+,\d+),\w\w$", r"\1", found) if not with_format else found

        parts = re.split(r"([CX]?'(?:[^']|'')*')", text)
        return "".join(p if k % 2 else re.sub(r"[A-Za-z_$#@][A-Za-z0-9_$#@-]*", value, p) for k, p in enumerate(parts))


def statements(records: Sequence[str], line: int) -> list[tuple[str, str]]:
    """(operation, operands), continuations joined: a line that ends with a comma or a hyphen goes on."""
    found: list[tuple[str, str]] = []
    more = False
    for record in records:
        text = record[:71].rstrip()
        if not text or text.startswith("*"):
            continue
        if more:
            taken, quoted = scan(text.lstrip())
            name, before = found.pop()
            found.append((name, before + taken.rstrip("-")))
        else:
            head = re.match(r" +(\S+)(?: +(.*))?$", text)
            if not head:
                raise Refused(f"sort statement in column 1: {text[:30]}", line)
            taken, quoted = scan(head.group(2) or "")
            found.append((head.group(1).upper(), taken.rstrip("-")))
        if quoted:
            raise Refused("sort: text continued on the next line", line)
        more = taken.endswith((",", "-"))
    if more:
        raise Refused("sort statement that is not finished", line)
    return found


COPY: list[Value] = ["copy"]


class _Reader:
    def __init__(self, symbols: _Symbols, line: int) -> None:
        self.symbols, self.line, self.forms = symbols, line, Forms(line, self.selection)
        self.keys: list[Value] = []
        self.mode: list[Value] = []
        self.include: list[Value] = []
        self.before: list[Value] = []
        self.total: list[Value] = []
        self.after: list[Value] = []
        self.limits: list[Value] = []
        self.outputs: list[Value] = []
        self.seen: set[str] = set()
        self.copies = False  # OPTION COPY
        self.strong: set[str] = set()  # the limits that OPTION gives

    def bad(self, text: str) -> Refused:
        return Refused(f"sort: {text[:70]}", self.line)

    def number(self, text: str) -> int:
        if not text.isdigit():
            raise self.bad(text)
        return int(text)

    def words(self, text: str, *allowed: str) -> dict[str, str]:
        found = {}
        for p in pieces(text, self.line):
            key, eq, value = p.partition("=")
            if key not in allowed or not eq:
                raise self.bad(p)
            found[key] = value
        return found

    def statement(self, name: str, text: str) -> None:
        if name in self.seen and name != "OUTFIL":
            raise self.bad(f"two {name} statements")
        self.seen.add(name)
        if name in ("SORT", "MERGE"):
            self.sort(name, self.symbols.replaced(text, True))
        elif name in ("INCLUDE", "OMIT"):
            self.include = self.selection(name, self.symbols.replaced(text, True))
        elif name == "SUM":
            self.sum(self.symbols.replaced(text, True))
        elif name in ("INREC", "OUTREC"):
            form = self.form(self.symbols.replaced(text, "IFTHEN=" in text))
            if name == "INREC":
                self.before = form
            else:
                self.after = form
        elif name == "OUTFIL":
            self.outfil(text)
        elif name == "OPTION":
            self.option(text)
        elif name == "RECORD":
            if not re.fullmatch(r"TYPE=[FV]B?(,LENGTH=\(?[\d,]+\)?)?|LENGTH=\(?[\d,]+\)?", text):
                raise self.bad(f"RECORD {text}")
        elif name != "END":
            raise self.bad(name)

    def sort(self, name: str, text: str) -> None:
        parts = pieces(text, self.line)
        fields = next((p[7:] for p in parts if p.startswith("FIELDS=")), "")
        common = next((p[7:] for p in parts if p.startswith("FORMAT=")), "")
        for p in parts:
            if not p.startswith(("FIELDS=", "FORMAT=")):
                self.option(p, False)
        if name == "MERGE":
            self.mode = ["merge"]
        if fields in ("COPY", "(COPY)") or self.copies:
            self.keys, self.mode = [], COPY
            return
        cells = pieces(inside(fields), self.line)
        width = 3 if common else 4
        if not cells or len(cells) % width:
            raise self.bad(f"{name} {text}")
        for k in range(0, len(cells), width):
            start, size, *form = cells[k : k + width]
            order = form[-1]
            kind = form[0] if len(form) == 2 else common
            if order not in ("A", "D"):
                raise self.bad(f"order {order}")
            self.keys.append([*self.field(start, size, kind), order])

    def field(self, start: str, size: str, kind: str) -> list[Value]:
        if kind not in FORMATS:
            raise self.bad(f"format {kind}")
        n, at = self.number(size), self.number(start)
        if at < 1 or n < 1 or kind in ("FI", "BI") and n > 256 or kind == "ZD" and n > 31 or kind == "PD" and n > 16:
            raise self.bad(f"field {start},{size},{kind}")
        return [at, n, kind]

    def option(self, text: str, strong: bool = True) -> None:
        """OPTION wins over what SORT and MERGE say, whatever their order."""
        for p in pieces(text, self.line):
            key, _, value = p.partition("=")
            if key == "COPY":
                self.keys, self.mode, self.copies = [], COPY, True
            elif key in ("SKIPREC", "STOPAFT"):
                self.limit(key, self.number(value), strong)
            elif not NO_EFFECT.fullmatch(p):
                raise self.bad(f"option {p}")

    def limit(self, key: str, n: int, strong: bool) -> None:
        if not n and key == "STOPAFT":
            raise self.bad("STOPAFT=0")
        if strong or key not in self.strong:
            self.limits = [*(x for x in self.limits if isinstance(x, list) and x[0] != key.lower()), [key.lower(), n]]
        self.strong |= {key} if strong else set()

    def sum(self, text: str) -> None:
        fields = self.words(text, "FIELDS")["FIELDS"]
        if fields in ("NONE", "(NONE)"):
            self.total = ["none"]
            return
        cells = pieces(inside(fields), self.line)
        if not cells or len(cells) % 3 or any(k not in ("ZD", "PD", "BI", "FI") for k in cells[2::3]):
            raise self.bad(f"SUM {text}")
        self.total = [self.field(*cells[k : k + 3]) for k in range(0, len(cells), 3)]

    def outfil(self, text: str) -> None:
        parts = pieces(text, self.line)
        formed = [p.replace("OUTREC=", "FIELDS=", 1) for p in parts if p.startswith(("BUILD=", "OUTREC=", "OVERLAY=", "IFTHEN=", "IFOUTLEN="))]
        words = self.words(",".join(p for p in parts if p.replace("OUTREC=", "FIELDS=", 1) not in formed), "FNAMES", "FILES", "INCLUDE", "OMIT")
        if "FILES" in words or "FNAMES" not in words or "INCLUDE" in words and "OMIT" in words:
            raise self.bad(f"OUTFIL {text}")
        chosen: list[Value] = []
        for k in ("INCLUDE", "OMIT"):
            if k in words:
                chosen = self.selection(k, "COND=" + self.symbols.replaced(words[k], True))
        form = self.symbols.replaced(",".join(formed), "IFTHEN=" in text)
        names: list[Value] = [*pieces(inside(words["FNAMES"]), self.line)]
        self.outputs.append([names, chosen, self.form(form) if form else []])

    def form(self, text: str) -> list[Value]:
        """FIELDS=, BUILD=, OVERLAY= or IFTHEN=."""
        parts = [p.partition("=") for p in pieces(text, self.line)]
        if any(k not in ("FIELDS", "BUILD", "OVERLAY", "IFTHEN", "IFOUTLEN") for k, _, _ in parts):
            raise self.bad(text)
        return self.forms.form([(k, v) for k, _, v in parts])

    # -- the records that stay
    def selection(self, name: str, text: str) -> list[Value]:
        parts = pieces(text, self.line)
        common = next((p[7:] for p in parts if p.startswith("FORMAT=")), "")
        cond = next((p[5:] for p in parts if p.startswith("COND=")), "")
        if not cond.startswith("(") or len(parts) > 1 + bool(common):
            raise self.bad(f"{name} {text}")
        tree = self.logic(cond, common)
        return ["not", tree] if name == "OMIT" else tree

    def logic(self, text: str, common: str) -> list[Value]:
        """A test, or tests joined by AND and OR: AND comes first."""
        cells = pieces(inside(text), self.line)
        groups: list[list[list[str]]] = [[[]]]
        for c in cells:
            if c in ("AND", "&"):
                groups[-1].append([])
            elif c in ("OR", "|"):
                groups.append([[]])
            else:
                groups[-1][-1].append(c)
        either = [self.joined("and", [self.test(t, common) for t in g]) for g in groups]
        return self.joined("or", either)

    @staticmethod
    def joined(op: str, trees: list[list[Value]]) -> list[Value]:
        first, *others = trees
        for t in others:
            first = [op, first, t]
        return first

    def test(self, cells: list[str], common: str) -> list[Value]:
        if len(cells) == 1 and cells[0].startswith("("):
            return self.logic(cells[0], common)
        at = next((k for k, c in enumerate(cells) if c in OPS), 0)
        if at not in (2, 3):
            raise self.bad(",".join(cells))
        left = self.side(cells[:at], common)
        right = self.side(cells[at + 1 :], common)
        text = left[3] in ("CH", "BI")
        if right[0] in ("text", "hex") and (right[0] == "text") != (left[3] == "CH") and left[2] > len(right[1]) // (1 if right[0] == "text" else 2):  # ty: ignore[invalid-argument-type, unsupported-operator]
            raise self.bad(f"a constant shorter than its field, of another type: {','.join(cells)}")
        if (right[0] == "number") == text or right[0] == "field" and (right[3] in ("CH", "BI")) != text:
            raise self.bad(f"comparison {','.join(cells)}")
        return [cells[at].lower(), left, right]

    def side(self, cells: list[str], common: str) -> list[Value]:
        if len(cells) == 1:
            if re.fullmatch(r"[+-]?\d+", cells[0]):
                return ["number", int(cells[0])]
            return self.forms.constant(cells[0])
        if len(cells) == 2 and common:
            cells = [*cells, common]
        if len(cells) != 3:
            raise self.bad(",".join(cells))
        return ["field", *self.field(*cells)]


def read(control: Sequence[str], names: Sequence[str], line: int) -> list[Value]:
    """keys, mode, include, before, total, after, limits, outputs: see `sort` in jobrt.py."""
    r = _Reader(_Symbols(names, line), line)
    for name, text in statements(control, line):
        r.statement(name, text)
    if not r.keys and not r.mode:
        raise Refused("sort without SORT or MERGE", line)
    if r.limits and r.mode == ["merge"]:
        raise Refused("MERGE with SKIPREC or STOPAFT", line)
    if r.total and not r.keys:
        raise Refused("SUM without a key", line)
    return [r.keys, r.mode, r.include, r.before, r.total, r.after, r.limits, r.outputs]

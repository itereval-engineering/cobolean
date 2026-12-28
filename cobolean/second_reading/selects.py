"""The files, as SELECT declares them."""

from __future__ import annotations

from dataclasses import dataclass, field

from cobolean.second_reading.linage import page_of, pages_differ
from cobolean.second_reading.words import CannotRead, Cursor, Word


@dataclass
class Select:
    """`keys`: RECORD KEY then each ALTERNATE KEY, or RELATIVE KEY; `words`: all those of the entry."""

    name: str
    line: int
    organization: str = "sequential"
    access: str = "sequential"
    keys: list[str] = field(default_factory=list)
    status: str = ""
    optional: bool = False
    words: list[Word] = field(default_factory=list)


def selects(head: list[Word]) -> dict[str, Select]:
    """`head`: the words before the DATA DIVISION."""
    c, found = Cursor(head), {}
    while not c.done:
        if c.take().text == "SELECT" and c.i > 1 and c.kind(-2) == "dot":
            optional = c.skip("OPTIONAL")
            f = Select(c.see(), c.line, optional=optional)
            c.i += 1
            start = c.i
            clauses(c, f)
            f.words = c.words[start : c.i]
            found[f.name] = f
    return found


def clauses(c: Cursor, f: Select) -> None:
    """Up to the period; what ASSIGN names is not compared here."""
    while c.kind() != "dot":
        u = c.take().text
        if u == "LINE" and c.skip("SEQUENTIAL"):
            f.organization = "line"
        elif u in ("SEQUENTIAL", "INDEXED"):
            f.organization = u.lower()
        elif u == "RELATIVE":
            if c.kind() == "dot" or c.see() in ("ACCESS", "FILE", "STATUS", "ASSIGN", "ORGANIZATION", "LOCK", "SHARING", "RESERVE", "RELATIVE", "RECORD"):
                f.organization = "relative"
            else:
                f.keys = [key(c)]
        elif u == "ACCESS":
            c.skip("MODE")
            c.skip("IS")
            f.access = c.take().text.lower()
        elif u == "RECORD" and c.see() != "SEQUENTIAL" and c.see() != "DELIMITER":
            f.keys.insert(0, key(c))
        elif u == "ALTERNATE":
            c.skip("RECORD")
            f.keys.append(key(c))
        elif u == "STATUS":
            c.skip("IS")
            f.status = c.take().text


def key(c: Cursor) -> str:
    c.skip("KEY")
    c.skip("IS")
    if c.kind() != "word":
        raise CannotRead(c.line, "the key of a file")
    return c.take().text


#: the devices of ASSIGN whose files are made of lines, whatever ORGANIZATION says
LINES = {"KEYBOARD", "DISPLAY", "PRINTER", "PRINTER-1", "PRINT", "CARD-PUNCH", "CARD-READER", "CASSETTE", "MAGNETIC-TAPE", "INPUT", "OUTPUT", "INPUT-OUTPUT"}
DEVICES = {"<stdin>": "KEYBOARD", "<stdout>": "DISPLAY", "LPT1": "PRINT"}


def by_device(mine: Select) -> bool:
    """A device after ASSIGN says that the file is made of lines."""
    texts = [w.text for w in mine.words]
    k = texts.index("ASSIGN") + 1 if "ASSIGN" in texts else len(texts)
    return any(x in LINES for x in texts[k : k + 3])


def assigned_differs(mine: Select, fd: list[Word], theirs: dict) -> bool:
    """The name that ASSIGN gives must be in the entry, or in VALUE OF FILE-ID; without one, it is that of the file."""
    if not theirs["assign"]:
        return False
    kind, name = theirs["assign"]
    texts = {w.text.rstrip() if w.kind == "str" else w.text.upper() for w in [*mine.words, *fd]} | {mine.name}
    if kind == "external":  # GnuCOBOL keeps what follows the last hyphen
        given = [w.text for w in mine.words]
        return "EXTERNAL" not in given or given[given.index("EXTERNAL") + 1].rpartition("-")[2] != name.upper()
    return not {DEVICES.get(name, name), name.rstrip() if kind == "lit" else name.upper()} & texts


def sizes(fd: list[Word]) -> tuple[list[int], str]:
    """The numbers of RECORD CONTAINS or RECORD VARYING, and the field of DEPENDING ON."""
    c, found, field_ = Cursor(fd), [], ""
    while not c.done:
        if c.take().text != "RECORD" or c.i > 1 and c.see(-2) in ("LABEL", "DATA") or c.see() == "KEY":
            continue
        for word in ("IS", "CONTAINS", "VARYING", "IN", "SIZE", "FROM"):
            c.skip(word)
        while c.kind() == "num" or c.see() == "TO":
            word = c.take()
            found += [int(word.text)] if word.kind == "num" else []
        c.skip("CHARACTERS")
        if c.skip("DEPENDING"):
            c.skip("ON")
            field_ = c.take().text
    return found, field_


def record_differs(fd: list[Word], theirs: dict) -> bool:
    found, name = sizes(fd)
    return [x for x in (theirs.get("cmin"), theirs.get("cmax")) if x] != [x for x in found if x] or name != (theirs["depending"] or "")


def file_differs(mine: Select, fd: list[Word], theirs: dict) -> str:
    """What the two readings do not say the same about a file, or "" . `fd`: the words of its entry in the DATA DIVISION."""
    if assigned_differs(mine, fd, theirs):
        return "ASSIGN"
    if record_differs(fd, theirs):
        return "RECORD"
    relative = bool(theirs.get("disk"))
    organization = "relative" if relative else theirs["org"]
    if pages_differ(page := page_of(fd), theirs):
        return "LINAGE"
    if mine.organization != organization and not (organization == "line" and (by_device(mine) or page)):  # with LINAGE, a text file
        return "ORGANIZATION"
    if mine.access != theirs["access"]:
        return "ACCESS"
    if mine.status != (theirs["status"] or ""):
        return "FILE STATUS"
    if mine.optional != bool(theirs["optional"]):
        return "OPTIONAL"
    if organization in ("line", "sequential"):
        return ""
    keys = [theirs["key"]] if relative or "keys" not in theirs else [x.cob for x in theirs["keys"]]
    return "" if mine.keys[: len(keys)] == keys or not mine.keys and keys == [None] else "the keys"

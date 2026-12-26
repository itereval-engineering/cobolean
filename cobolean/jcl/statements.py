"""The text of a job -> its statements: names, operations, operands and data in the stream."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from cobolean.jcl.model import Refused

#: the statements that Cobolean reads; any other is refused
OPERATIONS = {"JOB", "EXEC", "DD", "PROC", "PEND", "SET", "IF", "ELSE", "ENDIF", "JCLLIB", "INCLUDE", "OUTPUT", "EXPORT", "NULL"}


@dataclass
class Statement:
    """One statement, its continuations joined."""

    name: str
    op: str
    text: str  # the operands, without the comment
    line: int
    data: list[str] = field(default_factory=list)  # the records that follow DD *
    generated: bool = False  # records without a DD statement: z/OS puts //SYSIN DD * before them

    def __str__(self) -> str:
        return " ".join(x for x in (f"//{self.name}", self.op, self.text) if x)


def scan(text: str, quoted: bool = False) -> tuple[str, bool]:
    """The operands at the start of `text`, which end at the first blank outside quotes, and whether a quote is still open."""
    for i, c in enumerate(text):
        if c == "'":
            quoted = not quoted
        elif c == " " and not quoted:
            return text[:i], False
    return text, quoted


class _Lines:
    """Reads statements one after the other. Columns 73 to 80 hold sequence numbers."""

    def __init__(self, text: str) -> None:
        self.lines = [x.rstrip("\r")[:80] for x in text.replace("\t", " ").split("\n")]
        while self.lines and not self.lines[-1].strip():
            self.lines.pop()
        self.i = 0

    def card(self) -> str:
        """Columns 1 to 71 of the current line."""
        return self.lines[self.i][:71].ljust(71)

    def comments(self) -> None:
        while self.i < len(self.lines) and self.lines[self.i].startswith("//*"):
            self.i += 1

    def continuation(self, line: int) -> str:
        """The next line of the same statement, without its slashes."""
        self.comments()
        if self.i >= len(self.lines) or not re.match(r"// +\S", self.lines[self.i]):
            raise Refused("statement continued on a line that is not there", line)
        found = self.card()
        self.i += 1
        return found

    def rest(self, text: str, line: int) -> str:
        """The operands with their continuations: after a comma, or inside quotes from column 16 of the next line."""
        whole, quoted = scan(text)
        while quoted or whole.endswith(","):
            card = self.continuation(line)
            if quoted and card[2:15].strip():
                raise Refused("text continued before column 16", line)
            if not quoted and not card[2:16].strip():
                raise Refused("continuation that does not begin in columns 4 to 16, as z/OS asks", line)
            more, quoted = scan(card[15:] if quoted else card[2:].lstrip(), quoted)
            whole += more
        return whole

    def expression(self, text: str, line: int) -> str:
        """IF goes on until THEN, on as many lines as it takes."""
        while not re.search(r"\bTHEN\b", text):
            text += " " + self.continuation(line)[2:].strip()
        return text[: re.search(r"\bTHEN\b", text).start()].strip()  # ty: ignore[missing-union-attribute]

    def stream(self, text: str) -> list[str]:
        """The records after DD * or DD DATA."""
        end = re.search(r"DLM=(?:'([^']+)'|([^,\s]+))", text)
        mark = (end.group(1) or end.group(2)) if end else "/*"
        until_statement = text.startswith("*") and not end
        found = []
        while self.i < len(self.lines):
            record = self.lines[self.i]
            if record.startswith(mark):
                self.i += 1
                break
            if until_statement and record.startswith("//"):
                break
            found.append(record.ljust(80))
            self.i += 1
        return found


def split(text: str) -> list[Statement]:
    """Every statement of the source, up to the null statement that ends the job."""
    r, found = _Lines(text), []
    while r.i < len(r.lines):
        if r.lines[r.i].startswith("//*") or not r.lines[r.i].strip() or r.lines[r.i].startswith("/*"):
            r.i += 1
            continue
        card, line = r.card(), r.i + 1
        if not card.startswith("//"):
            if not found or found[-1].op not in ("EXEC", "DD"):
                raise Refused("line that is neither a statement nor data", line)
            found.append(Statement("SYSIN", "DD", "*", line, r.stream("*"), True))
            continue
        r.i += 1
        if not card[2:].strip():
            found.append(Statement("", "NULL", "", line))
            continue
        head = re.match(r"//(\S*)\s+(\S+)(?:\s+(.*))?$", card)
        if not head or head.group(2) not in OPERATIONS:
            raise Refused(f"statement {(head.group(2) if head else card)[:30]}", line)
        name, op, rest = head.group(1), head.group(2), (head.group(3) or "").lstrip()
        if op in ("ELSE", "ENDIF", "PEND") or not rest:
            found.append(Statement(name, op, "", line))
            continue
        statement = Statement(name, op, r.expression(rest, line) if op == "IF" else r.rest(rest, line), line)
        if op == "DD" and re.match(r"(\*|DATA)(,|$)", statement.text):
            statement.data = r.stream(statement.text)
        found.append(statement)
    return found


def jobs(text: str) -> list[str]:
    """The source of each job of a file, its lines at the same place."""
    heads = [s.line for s in split(text) if s.op == "JOB"]
    lines = text.split("\n")
    if len(heads) < 2:
        return [text]
    return ["\n".join(["//*"] * (start - 1) + lines[start - 1 : end - 1]) for start, end in zip(heads, [*heads[1:], len(lines) + 1], strict=True)]


def pieces(text: str, line: int = 0) -> list[str]:
    """`A=1,B=(2,3),'x,y'` -> its parts, cut at the commas outside brackets and quotes."""
    found, depth, quoted, start = [], 0, False, 0
    for i, c in enumerate(text):
        if c == "'":
            quoted = not quoted
        elif not quoted and c in "()":
            depth += 1 if c == "(" else -1
        elif c == "," and not quoted and not depth:
            found.append(text[start:i])
            start = i + 1
    if quoted or depth:
        raise Refused("brackets or apostrophes that do not match", line)
    return [*found, text[start:]] if text else []


def unquoted(text: str) -> str:
    """The value of a parameter, without its apostrophes."""
    return text[1:-1].replace("''", "'") if len(text) > 1 and text[0] == text[-1] == "'" else text


def inside(text: str) -> str:
    """The text without the brackets around it."""
    return text[1:-1] if text.startswith("(") and text.endswith(")") else text


def parameters(statement: Statement) -> tuple[list[str], dict[str, str]]:
    """The positional parameters, and those with a keyword."""
    places, words = [], {}
    for piece in pieces(statement.text, statement.line):
        word = re.match(r"([A-Z@#$][A-Z0-9@#$]*(?:\.[A-Z0-9@#$]+)?)=(.*)$", piece, re.S)
        if word:
            words[word.group(1)] = word.group(2)
        else:
            places.append(piece)
    return places, words

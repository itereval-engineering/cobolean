"""Links each translated line to the COBOL line it comes from, without changing the translation.

The translator does not keep this link. It is recovered by wrapping a few of its functions while it runs. The caller
compares the traced text with the ordinary one, so a mistake here can only lose the link, never alter the result."""

import re
import sys
from collections.abc import Callable
from types import ModuleType
from typing import Any

from cobolean import dialect as dialects
from cobolean.parser import Parser, trees

#: The lines of the n-th called program are numbered from n * FILE_STEP, so that a line also says which file it is in.
FILE_STEP = 10_000_000


class Located(trees.Marked):
    """A statement of the resolved tree that remembers its COBOL line, and the word that the second reading looks for."""

    line: int


class Line(str):
    """A line of translated text that remembers its COBOL line."""

    source: int


def locate(statement: tuple, line: int) -> tuple:
    """Attach a line, unless an inner statement already has one."""
    if isinstance(statement, Located) or not line:
        return statement
    located = Located(statement)
    located.line = line
    located.at = trees.mark_of(statement)
    return located


def mark(text: str, line: int) -> str:
    """Attach a line to a piece of text, unless a more precise one is known."""
    if isinstance(text, Line) or not line:
        return text
    marked = Line(text)
    marked.source = line
    return marked


def replace_everywhere(name: str, old: Any, new: Any) -> None:
    """A function imported with `from x import f` has one reference in each module."""
    for module in list(sys.modules.values()):
        if isinstance(module, ModuleType) and module.__dict__.get(name) is old:
            setattr(module, name, new)


def flat_keeping_lines(body: list, f: Callable[[tuple], list | None]) -> list:
    """The same function as in the translator, with the lines kept."""
    out: list = []
    for s in body:
        line = getattr(s, "line", 0)
        r = f(s)
        new = r if r is not None else [tuple(flat_keeping_lines(x, f) if isinstance(x, list) else x for x in s)]
        out += [locate(trees.marked(x, trees.mark_of(s)), line) for x in new]
    return out


def trace_parser() -> dict[str, int]:
    """Make the parser keep the line of each statement. Returns a table that it fills: name of a paragraph -> its line."""
    original, pyname = Parser.stmt, Parser.pyname
    named: dict[str, int] = {}

    def name(self: Any, cob: str, pool: set[str]) -> str:
        result = pyname(self, cob, pool)
        if pool is self.pool:
            named[result] = self.line
        return result

    Parser.pyname = name

    def stmt(self: Any, out: list) -> None:
        first, line = len(out), self.line
        original(self, out)
        out[first:] = [locate(s, line) for s in out[first:]]

    Parser.stmt = stmt

    replace_everywhere("flat", trees.flat, flat_keeping_lines)
    link, dialect = Parser.link, dialects.dialect

    def link_keeping_lines(self: Any) -> None:
        keep_lines(self.p, lambda: link(self))

    def dialect_keeping_lines(program: Any) -> None:
        keep_lines(program, lambda: dialect(program))

    Parser.link = link_keeping_lines
    replace_everywhere("dialect", dialect, dialect_keeping_lines)
    return named


def keep_lines(program: Any, rebuild: Callable[[], None]) -> None:
    """Some passes of the translator write the whole tree again, with the same shape."""
    before = [body for _, _, body in program.paras]
    rebuild()
    for old, (_, _, new) in zip(before, program.paras, strict=False):
        copy_lines(old, new)


def copy_lines(old: list, new: list) -> None:
    """Give the statements of `new` the lines of those at the same place in `old`."""
    if len(old) != len(new):
        return
    for i, (a, b) in enumerate(zip(old, new, strict=True)):
        for x, y in zip(a, b, strict=False):
            if isinstance(x, list) and isinstance(y, list):
                copy_lines(x, y)
        new[i] = locate(b, getattr(a, "line", 0))


class Trace:
    """Records the text of a generator, block by block."""

    def __init__(self, generator: type):
        self.blocks: list[list[str]] = []
        self.generator = generator
        self.wrap("stmt", lambda s: getattr(s, "line", 0))
        self.wrap("item", lambda item: item.line)
        self.depth = 0

    def wrap(self, name: str, line_of: Callable[[Any], int]) -> None:
        """Mark the lines that a method returns with the line of its first argument."""
        original = getattr(self.generator, name)

        def wrapped(gen: Any, node: Any, *args: Any, **kwargs: Any) -> list[str]:
            self.depth += 1
            try:
                lines = original(gen, node, *args, **kwargs)
            finally:
                self.depth -= 1
            lines = [mark(x, line_of(node)) for x in lines]
            if self.depth == 0:
                self.blocks.append(lines)
            return lines

        setattr(self.generator, name, wrapped)

    def map(self, text: str) -> list[int]:
        """The COBOL line of each line of the final text, or 0."""
        final = text.split("\n")
        places: dict[str, list[int]] = {}
        for i, line in enumerate(final):
            places.setdefault(line, []).append(i)
        found, taken, at = [0] * len(final), [False] * len(final), 0
        for block in self.blocks:
            starts = places.get(block[0], []) if block else []
            free = [i for i in starts if not taken[i] and final[i : i + len(block)] == block]
            start = next((i for i in free if i >= at), free[0] if free else None)
            if start is None:
                continue
            at = start + len(block)
            for i, line in enumerate(block, start):
                found[i], taken[i] = getattr(line, "source", 0), True
        return found


#: how each generator begins the function of a paragraph, and where it keeps the name of that function
HEADERS = {"python": ("def {}():", None), "java": ("    static void {}() {{", "id"), "rust": ("fn {}(ws: &mut Ws) -> Flow {{", "fn")}


def add_headers(text: str, lines: list[int], target: str, generator: Any, paragraphs: dict[str, int]) -> list[int]:
    """Link the first line of each function to the name of its paragraph, and each file to its SELECT."""
    form, names = HEADERS[target]
    renamed = getattr(generator, names) if names else {}
    wanted = {form.format(renamed.get(name, name)): line for name, line in paragraphs.items()}
    wanted |= {generator.file(f): f["line"] for f in generator.p.files.values() if f.get("used")}
    return [line or wanted.get(x, 0) for x, line in zip(text.split("\n"), lines, strict=True)]


#: rustfmt adds and removes these around what it moves
IGNORED = r"[\s,{}]"


def carry(before: str, after: str, lines: list[int]) -> list[int]:
    """The same map after a formatter moved the line breaks. Empty if the formatter changed more than that."""
    owner: list[int] = []
    plain = []
    for text, line in zip(before.split("\n"), lines, strict=True):
        kept = re.sub(IGNORED, "", text)
        plain.append(kept)
        owner += [line] * len(kept)
    result, at = [], 0
    for text in after.split("\n"):
        size = len(re.sub(IGNORED, "", text))
        result.append(owner[at] if size and at < len(owner) else 0)
        at += size
    return result if "".join(plain) == re.sub(IGNORED, "", after) else []

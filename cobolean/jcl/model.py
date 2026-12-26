"""What a job is once its procedures are expanded and its symbols replaced."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass, field, replace

from cobolean.source import Unsupported

#: an argument of a utility: numbers, texts and lists of them, so that Python and Lean can hold the same thing
Value = int | str | list["Value"]


class Refused(Unsupported):
    """A statement of the job that Cobolean does not run."""

    def __init__(self, what: str, line: int = 0) -> None:
        super().__init__(what, line)
        self.what, self.line = what, line

    def __str__(self) -> str:
        return f"line {self.line}: {self.what}" if self.line else self.what


@dataclass(frozen=True)
class Test:
    """One test of COND: the step is bypassed if `code op return-code` holds for the step, or for any step before it."""

    code: int
    op: str  # GT GE EQ LT LE NE
    step: str = ""


@dataclass(frozen=True)
class Cond:
    """COND of a step or of the job."""

    tests: tuple[Test, ...] = ()
    after_abend: str = ""  # EVEN or ONLY


@dataclass(frozen=True)
class Expr:
    """The expression of an IF: rc, abend, run, not, and, or."""

    kind: str
    step: str = ""
    op: str = ""
    code: int = 0
    of: tuple[Expr, ...] = ()

    def tests_abend(self) -> bool:
        """Whether the expression has the keyword ABEND: steps under it may then run after an abend."""
        return self.kind == "abend" or any(e.tests_abend() for e in self.of)


@dataclass(frozen=True)
class Part:
    """One data set of a DD statement; a concatenation has several."""

    kind: str  # dataset, temp, dummy, sysout, inline, or volume, which utilities.read takes away
    name: str = ""  # the name of the data set, with its member in brackets
    generation: int | None = None
    status: str = ""  # NEW OLD SHR MOD, as written
    normal: str = ""  # the disposition when the step ends, as written
    abnormal: str = ""  # and when it abends
    lines: tuple[str, ...] = ()
    recfm: str = ""
    lrecl: int = 0
    library: bool = False  # a whole library (DSORG=PO), without a member


@dataclass(frozen=True)
class DD:
    """A DD statement, with its concatenation."""

    name: str
    parts: tuple[Part, ...]
    line: int = 0


@dataclass(frozen=True)
class Step:
    """A step: what it runs, and its files."""

    name: str
    kind: str  # cobol or utility
    program: str
    parm: str | None
    cond: Cond
    dds: tuple[DD, ...]
    line: int = 0
    args: tuple[Value, ...] = ()  # what the control statements of a utility ask for
    text: str = ""  # the EXEC statement, for the comment
    under_tso: bool = False  # started by IKJEFT01, which hides an abend behind a return code

    def dd(self, name: str) -> DD | None:
        """The DD statement of that name."""
        return next((d for d in self.dds if d.name == name), None)

    def without(self, names: set[str]) -> Step:
        """The same step without the DD statements of these names."""
        return replace(self, dds=tuple(d for d in self.dds if d.name not in names))


@dataclass(frozen=True)
class If:
    """IF expression THEN steps ELSE steps ENDIF."""

    test: Expr
    then: tuple[Step | If, ...]
    other: tuple[Step | If, ...]
    line: int = 0


@dataclass
class Job:
    """A whole job."""

    name: str
    cond: Cond
    body: tuple[Step | If, ...]
    notices: list[str] = field(default_factory=list)
    sources: dict[str, str] = field(default_factory=dict)  # the COBOL that the job holds, by PROGRAM-ID
    modules: dict[str, str] = field(default_factory=dict)  # the name of a program once linked -> of its source

    def steps(self) -> Iterator[Step]:
        """Every step, in the order of the source."""

        def walk(body: tuple[Step | If, ...]) -> Iterator[Step]:
            for s in body:
                if isinstance(s, If):
                    yield from walk(s.then)
                    yield from walk(s.other)
                else:
                    yield s

        return walk(self.body)

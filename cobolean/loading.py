"""Read a COBOL program and the programs it calls from disk."""

import re
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

from cobolean.compiler_profile import CompilerProfile
from cobolean.copying import copybook, expand_copy
from cobolean.dialect import Ibm
from cobolean.lexer import joined, tokenize
from cobolean.library import SUPPLIED
from cobolean.parser import Program, parse
from cobolean.second_reading.copies import confirmed_copies
from cobolean.second_reading.text import confirmed
from cobolean.source import Tok, Unsupported, read, says_decimal_comma
from cobolean.source_format import first_format, free_format

EXTENSIONS = {".cbl", ".cob", ".cobol"}
QUOTES = {None: "", "double": '"', "single": "'"}


@dataclass
class ReadOptions:
    """What the command line says about the source."""

    free: bool | None = None  # None: recognise the format
    copybooks: list[Path] = field(default_factory=list)
    ibm: str | None = None  # the ARITH option of the IBM compiler, or None for GnuCOBOL
    quote: str | None = None
    profile: CompilerProfile | None = None


def decimal_comma(text: str, free: bool) -> bool:
    """The comma changes how numbers are cut into tokens, so it must be known before tokenizing."""
    lines = (line if free else line[6:72] for line in text.split("\n"))
    kept = (line[not free :] for line in lines if not line.lstrip().startswith("*>") and (free or line[:1] not in ("*", "/")))
    return re.search(r"DECIMAL-POINT\s+(IS\s+)?COMMA", "\n".join(kept), re.I) is not None


def words(text: str, free: bool, comma: bool) -> list[Tok]:
    """The tokens of a text, which two readings must find."""
    return confirmed(tokenize(text, free, comma), text, free, comma)


def with_copies(text: str, dirs: list[Path], free: bool, comma: bool, ibm: bool) -> list[Tok]:
    """The tokens of a program and of its copybooks, which two readings must find."""

    def library(name: str, by_sql: bool) -> tuple[str, bool]:
        if by_sql and ibm and name.upper() == "SQLCA":
            return (SUPPLIED / "SQLCA.cpy").read_text(encoding="utf-8"), True
        return copybook(name, dirs, ibm, 0)[1], free

    found = confirmed_copies(expand_copy(words(text, free, comma), dirs, free, comma, ibm, text), text, library, free, comma)
    if says_decimal_comma(found) and not comma:  # the numbers of the text are cut with the point
        raise Unsupported("DECIMAL-POINT IS COMMA in a copybook")
    return found if ibm else joined(found)


def tokens(file: Path, options: ReadOptions) -> list[Tok]:
    """The tokens of a file, with its COPY statements replaced by the copybooks."""
    ibm = bool(options.ibm)
    text = read(file, ibm)
    free = free_format(text) if options.free is None else first_format(text, options.free)
    comma = decimal_comma(text, free)
    return with_copies(text, [file.parent, *options.copybooks], free, comma, ibm)


def cobol_files(folder: Path) -> list[Path]:
    """Sorted, so that the choice between two programs of the same name never changes."""
    return sorted(f for f in folder.iterdir() if f.is_file() and f.suffix.lower() in EXTENSIONS)


def called_programs(source: Path, options: ReadOptions) -> Callable[[str], list[Tok] | None]:
    """CALL finds a program by its PROGRAM-ID, not by the name of its file."""
    known: dict[str, Path] = {}
    for f in cobol_files(source.parent):
        if f.resolve() != source.resolve():
            for name in re.findall(r"PROGRAM-ID\s*\.\s*[\"']?([\w$-]+)", f.read_bytes().decode("latin-1"), re.I):
                known.setdefault(name.upper(), f)
    return lambda name: tokens(known[name], options) if name in known else None


def load(source: Path, options: ReadOptions) -> tuple[Program | None, list[Unsupported]]:
    """The program and the reasons to refuse it: a source that cannot be read is a refusal, never a crash."""
    try:
        dialect = Ibm(options.ibm, quote=QUOTES[options.quote]) if options.ibm else None
        program = parse(tokens(source, options), called_programs(source, options), dialect)
        if not program.issues and all(name == "END-OF-PROGRAM" for _, name, _ in program.paras):
            return None, [Unsupported("no PROCEDURE DIVISION", 1)]
        if options.profile and program.widened:
            return None, [Unsupported("PIC over 18 digits", 1)]  # the profile was measured with ARITH(COMPAT)
        if options.profile and not program.issues:
            options.profile.check(program)
        return program, program.issues
    except Unsupported as refusal:
        return None, [refusal]
    except (LookupError, ValueError, TypeError, AttributeError, AssertionError, RecursionError) as error:
        return None, [Unsupported("source that cannot be read", 0, type(error).__name__)]

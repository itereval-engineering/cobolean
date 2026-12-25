"""Read a COBOL program and the programs it calls from disk."""

import re
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path

from cobolean.compiler_profile import CompilerProfile
from cobolean.copying import expand_copy
from cobolean.dialect import Ibm
from cobolean.lexer import tokenize
from cobolean.parser import Program, parse
from cobolean.source import Tok, Unsupported, read
from cobolean.source_format import free_format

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
    lines = (line for line in text.split("\n") if not line.lstrip().startswith("*") and line[6:7] not in ("*", "/"))
    return re.search(r"DECIMAL-POINT\s+(IS\s+)?COMMA", "\n".join(line if free else line[7:72] for line in lines), re.I) is not None


def tokens(file: Path, options: ReadOptions) -> list[Tok]:
    """The tokens of a file, with its COPY statements replaced by the copybooks."""
    ibm = bool(options.ibm)
    text = read(file, ibm)
    free = free_format(text) if options.free is None else options.free
    comma = decimal_comma(text, free)
    return expand_copy(tokenize(text, free, comma), [file.parent, *options.copybooks], free, comma, ibm)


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
        if options.profile and not program.issues:
            options.profile.check(program)
        return program, program.issues
    except Unsupported as refusal:
        return None, [refusal]
    except (LookupError, ValueError, TypeError, AttributeError, AssertionError, RecursionError) as error:
        return None, [Unsupported("source that cannot be read", 0, type(error).__name__)]

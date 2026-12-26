"""What the user must know before relying on the result: what has no reference to be compared with, and what is left out."""

from cobolean.parser import Program
from cobolean.parser.trees import walk_stmts

NOTICES = {
    "SQL": "EXEC SQL is experimental: it was never compared with a real Db2, and the proof does not cover what Db2 answers.",
    "SCREEN": "Full screens (SCREEN SECTION, DISPLAY AT, ACCEPT AT) are experimental: they were compared with GnuCOBOL in a simulated terminal "
    "only, and the proof does not cover what the terminal shows or what is typed.",
    "CICS": "EXEC CICS is experimental: it was never compared with a real CICS, and the proof does not cover what CICS answers.",
    "RANDOM": "FUNCTION RANDOM in IBM mode is left to the world outside: IBM does not say how its numbers are drawn, and the proof does not cover "
    "the value of a COMPUTE that uses it.",
    "rust": "The Rust target is experimental.",
}


def systems(program: Program) -> set[str]:
    """What the program needs besides its own text."""
    commands = [s[2][0][1] for _, _, body in program.paras for s in walk_stmts(body) if s[0] in ("eff", "effif") and s[1] == "exchange"]
    return {system for system in ("SQL", "SCREEN", "CICS", "RANDOM") if any(command.startswith(system) for command in commands)}


WIDENED = "Read with ARITH(EXTEND): a number has more than 18 digits, which the compiler of IBM accepts with this option only."


def notices(program: Program, target: str) -> list[str]:
    """The warnings that this translation deserves."""
    used = systems(program)
    unreached = [f"Not translated: {name} is in the same file, but no CALL reaches it. Put it in a file of its own." for name in program.unreached]
    options = [WIDENED] if program.widened else []
    return options + unreached + [text for name, text in NOTICES.items() if name in used or name == target]

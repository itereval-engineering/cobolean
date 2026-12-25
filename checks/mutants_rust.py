"""Slip bugs into the Rust written: the reader or Lean must refuse each of them.

    uv run python checks/mutants_rust.py FOLDER N [SEED]      # FOLDER: the output of prove_rust.py

A bug "without effect" is another text that reads back as the same program (one more pair of parentheses, for example). It is counted
apart, and only when the Lean term read back is the same to the character."""

import collections
import random
import re
import sys
import tempfile
import time
from collections.abc import Callable
from functools import partial
from multiprocessing import Pool
from pathlib import Path
from typing import NamedTuple

import rust_batch as batch

from cobolean import proving, targets

GROUP_SIZE = 200_000
LARGEST = 60_000  # a larger program slows the check down and has no other kind of bug
CAUGHT_BY_LEAN, ACCEPTED, UNKNOWN, NO_EFFECT = "Lean", "ACCEPTED", "no verdict", "no effect"

Change = Callable[[re.Match[str], random.Random], str]


class Trial(NamedTuple):
    """One bug: where the changed program is, what kind it is, and the verdict or the theorem still to check."""

    number: int
    program: str
    kind: str
    verdict: str
    theorem: str


def one_of(*texts: str) -> Change:
    """Replace a form by another of the same family."""
    return lambda found, rnd: rnd.choice([t for t in texts if t != found[0]])


def becomes(text: str) -> Change:
    return lambda _found, _rnd: text


def next_number(group: int) -> Change:
    return lambda found, _rnd: found[0].replace(found[group], str(int(found[group]) + 1), 1)


RULES: dict[str, tuple[str, Change]] = {
    "operator": (r" [-+*] ", one_of(" + ", " - ", " * ")),
    "comparison": (r" (==|!=|<=|>=|<|>) ", one_of(" == ", " != ", " <= ", " >= ", " < ", " > ")),
    "and / or": (r"&&|\|\|", one_of("&&", "||")),
    "negation removed": (r"!(?=ws|\(|is_)", becomes("")),
    "rounding, overflow": (
        r"\bset(_raw|_rounded|_checked_rounded|_checked)?(?=(_at)?\()",
        one_of("set", "set_raw", "set_rounded", "set_checked", "set_checked_rounded"),
    ),
    "reading": (r"\bws\.(get|text|show|digits|zoned|loc)(?=(_at)?\()", one_of("ws.get", "ws.text", "ws.show", "ws.digits", "ws.loc")),
    "`?` forgotten": (r"\?", becomes("")),
    "integer": (r"(?<=[ (])(\d+)(?=[),\]])", next_number(1)),
    "decimal": (r"(?<=dec!\()(-?\d+)", next_number(1)),
    "text": (r'b"([^"\\]+)"', lambda found, _rnd: f'b"{found[1]}_"'),
    "jump": (r"return (Err\((StopRun|GoBack|GoTo\([\w:]+\))\)|Ok\(\(\)\));", one_of("return Err(StopRun);", "return Err(GoBack);", "return Ok(());")),
    "function": (
        r"\b(as_picture_rounded|as_picture|is_class|round_to|within|edit_text|unbind)(?=\()",
        one_of("as_picture", "as_picture_rounded", "is_upper", "part", "trim", "reset"),
    ),
    "loop": (r"\b(break|continue);", one_of("break;", "continue;")),
    "rank": (r"(?<= = )(Field|Para|FileId)\((\d+)\)", next_number(2)),
    "sign removed": (r"\.signed\(\)", becomes("")),
    "option removed": (r"\.(occurs|redefines|number|chars|all|usage|key|status|indexed|line|random)\([^()]*\)", becomes("")),
    "end": (r"\n    Ok\(\(\)\)\n", becomes("\n    return Err(StopRun);\n")),
    "if": (r"\} else \{", becomes("}\n{")),
    "while": (r"\bwhile ", becomes("if ")),
    "field": (r"(?<=\()[A-Z][A-Z0-9_]+(?=[,)])", one_of()),
    "subscripts before value": (r"_at\((\w+), (.+), (&\[.*\])\)\?;", lambda found, _rnd: f"_at({found[1]}, {found[3]}, {found[2]})?;"),
}
IN_FUNCTIONS = ("integer", "field")  # elsewhere, these forms belong to the tables of data
HIDING = [
    "fn div(ws: &mut Ws) -> Flow {\n    Ok(())\n}\n",
    "const SPACES: Field = Field(0);\n",
    "macro_rules! dec { ($x:tt) => { 0 } }\n",
    "use std::*;\n",
    "impl Ws { fn fits(&mut self) {} }\n",
    "#[cfg(test)]\nfn x(ws: &mut Ws) -> Flow {\n    Ok(())\n}\n",
]


def move_line(text: str, rnd: random.Random) -> str:
    """Remove, repeat or exchange statements."""
    lines = text.split("\n")
    statements = [i for i, line in enumerate(lines) if re.match(r"\s+[\w.]+\(.*\)\?;$", line)]
    if not statements:
        return text
    i, how = rnd.choice(statements), rnd.random()
    if how < 0.4:
        del lines[i]
    elif how < 0.6:
        lines.insert(i, lines[i])
    elif i + 1 in statements:
        lines[i], lines[i + 1] = lines[i + 1], lines[i]
    return "\n".join(lines)


def apply_rule(kind: str, text: str, rnd: random.Random) -> str:
    """The text with one form changed, or the same text when it has no such form."""
    pattern, change = RULES[kind]
    places = [x for x in re.finditer(pattern, text) if kind not in IN_FUNCTIONS or x.start() > text.index("\nfn ")]
    if not places:
        return text
    found = rnd.choice(places)
    if kind == "field":
        change = one_of(*re.findall(r"^const (\w+): Field", text, re.M), found[0], "SPACES")
    return text[: found.start()] + change(found, rnd) + text[found.end() :]


def slip_bug(text: str, rnd: random.Random) -> tuple[str, str]:
    """A kind of bug, and the program with it."""
    while True:
        kind = rnd.choice([*RULES, "line", "hiding"])
        if kind == "hiding":
            return kind, text + rnd.choice(HIDING)
        changed = move_line(text, rnd) if kind == "line" else apply_rule(kind, text, rnd)
        if changed != text:
            return kind, changed


def attempt(folder: Path, work: Path, seed: str, job: tuple[int, str]) -> Trial:
    """Change one program and read it back."""
    number, name = job
    kind, text = slip_bug((folder / f"{name}.rs").read_text(encoding="utf-8"), random.Random(f"{seed}/{number}"))
    file = work / f"m{number}.rs"
    file.write_text(text, encoding="utf-8")
    try:
        rust = targets.read_rust(file)
    except proving.ProofError:
        return Trial(number, name, kind, "reader", "")
    part = (folder / f"{name}.part").read_text(encoding="utf-8")
    first = re.search(r"\n\n/-- \w+ -/\ndef Prog\.r0", part)
    if first is None:
        raise ValueError(f"{name}.part does not come from prove_rust.py")
    begin, end = first.start() + 2, part.index("\ntheorem Prog.check")
    if part[begin:end].strip() == rust.strip():
        return Trial(number, name, kind, NO_EFFECT, "")
    theorem = re.sub(r"^namespace \w+", f"namespace M{number}", re.sub(r"end \w+\n$", f"end M{number}\n", part[:begin] + rust + part[end:]))
    return Trial(number, name, kind, "", theorem)


def judge(work: Path, group: list[batch.Statement]) -> dict[str, str]:
    """A refusal is an equality that the kernel finds false, and nothing else."""
    answer = batch.ask_lean(work / f"{group[0].name}.lean", group)
    found = dict.fromkeys(re.findall(r"\(kernel\) declaration type mismatch, '(M\d+)\.Prog\.check'", answer), CAUGHT_BY_LEAN)
    found |= dict.fromkeys(batch.accepted(answer), ACCEPTED)
    return {s.name: found.get(s.name, UNKNOWN) for s in group}


def show(results: list[Trial], work: Path) -> None:
    """The counts, then the bugs that someone has to look at."""
    print(dict(collections.Counter(t.verdict for t in results)))
    for kind in sorted({t.kind for t in results}):
        print(f"  {kind:24} {dict(collections.Counter(t.verdict for t in results if t.kind == kind))}")
    for t in results:
        if t.verdict in (ACCEPTED, UNKNOWN, NO_EFFECT):
            print(f"{t.verdict}: {t.kind}, {work / f'm{t.number}.rs'}, from {t.program}")


def main() -> int:
    start = time.time()
    folder, count, seed = Path(sys.argv[1]).resolve(), int(sys.argv[2]), sys.argv[3] if len(sys.argv) > 3 else "1"
    work = Path(tempfile.mkdtemp())
    batch.lean_environment()
    names = sorted(name for _, name in batch.proved_programs(folder) if (folder / f"{name}.part").stat().st_size < LARGEST)
    rnd = random.Random(seed)
    with Pool(4) as pool:
        trials = pool.map(partial(attempt, folder, work, seed), [(i, rnd.choice(names)) for i in range(count)], chunksize=8)
        lots = batch.groups([batch.Statement(f"M{t.number}", t.theorem) for t in trials if not t.verdict], GROUP_SIZE)
        verdicts = {k: v for found in pool.imap_unordered(partial(judge, work), lots) for k, v in found.items()}
    results = [t._replace(verdict=t.verdict or verdicts[f"M{t.number}"]) for t in trials]
    print(f"{len(results)} bugs, {time.time() - start:.0f} s")
    show(results, work)
    return 1 if any(t.verdict in (ACCEPTED, UNKNOWN) for t in results) else 0


if __name__ == "__main__":
    sys.exit(main())

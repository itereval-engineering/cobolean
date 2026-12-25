"""Files and functions must stay small; the known exceptions may only shrink."""

import ast
import json
from pathlib import Path

MAX_FILE_LINES = 300
MAX_FUNCTION_LINES = 40
SOURCES = ("cobolean", "runtimes", "checks", "tests")
BASELINE = Path(__file__).with_name("size_baseline.json")


def oversized(root: Path) -> dict[str, int]:
    """Measure what is over the limits, keyed by a name that survives line shifts."""
    found: dict[str, int] = {}
    for path in sorted(p for source in SOURCES for p in (root / source).rglob("*.py")):
        text = path.read_text(encoding="utf-8")
        name = path.relative_to(root).as_posix()
        if (lines := text.count("\n")) > MAX_FILE_LINES:
            found[name] = lines
        for node in ast.walk(ast.parse(text)):
            if isinstance(node, ast.FunctionDef | ast.AsyncFunctionDef):
                length = (node.end_lineno or node.lineno) - node.lineno + 1
                if length > MAX_FUNCTION_LINES:
                    key = f"{name}:{node.name}"
                    found[key] = max(length, found.get(key, 0))
    return found


def test_no_new_or_growing_oversized_code(root: Path) -> None:
    """Without a ratchet, the exceptions would become the norm."""
    # GIVEN the accepted exceptions
    accepted = json.loads(BASELINE.read_text(encoding="utf-8"))
    # WHEN the sources are measured
    measured = oversized(root)
    # THEN nothing is new or longer than before
    assert {name: size for name, size in measured.items() if size > accepted.get(name, 0)} == {}


def test_baseline_is_tightened_when_code_shrinks(root: Path) -> None:
    """A stale entry would leave room to grow back."""
    # GIVEN the accepted exceptions
    accepted = json.loads(BASELINE.read_text(encoding="utf-8"))
    # WHEN the sources are measured
    measured = oversized(root)
    # THEN every exception is still needed, at its exact size
    assert {name: size for name, size in accepted.items() if measured.get(name) != size} == {}

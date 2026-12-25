"""The indexed files of the Python runtime must stop where GnuCOBOL and the model part ways."""

import subprocess
from collections.abc import Callable
from pathlib import Path

from cobolean.paths import PYTHON_RUNTIME

Command = Callable[..., subprocess.CompletedProcess[str]]
PROGRAM = f"""
import sys
sys.path.insert(0, {str(PYTHON_RUNTIME)!r})
from cobolrt import *
ws = Storage(
    [Item("r", children=[Item("k", Text(1)), Item("a", Text(1)), Item("d", Text(1))]), Item("st", Text(2))],
    files=[File("f", sys.argv[1], "r", org="indexed", access="dynamic", key="k", alt=[("a", True)], status="st")],
)
def main():
    open_output("f", 0)
    for record in ("1Px", "2Py", "3Pz"):
        write_or("f", record)
    close("f")
    open_io("f", 0)
    ws.a = "P"
    read_key("f", 1, 1)
    ws.k = "1"
    delete("f", 1)
    rewrite("f", "2PY", 1)
    display(ws.text.st)
    read_at_end("f")
    raise StopRun
run(ws, [main], main)
"""


def test_rewrite_with_the_key_of_a_deleted_record_stops_the_next_read(run_python: Command, tmp_path: Path) -> None:
    """A quick path for REWRITE once skipped this stop, and the program went on with a result nobody had checked."""
    # GIVEN a program that deletes the last record read, then rewrites, keys unchanged, a record with the same alternate key
    program = tmp_path / "program.py"
    program.write_text(PROGRAM, encoding="utf-8")
    # WHEN it reads the next record
    result = run_python(program, tmp_path / "records")
    # THEN it stops instead of answering
    assert (result.returncode, result.stdout) == (77, "00\n")
    assert "another record took the key" in result.stderr

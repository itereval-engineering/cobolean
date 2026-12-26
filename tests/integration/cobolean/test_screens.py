"""Full-screen programs show, after each key, what GnuCOBOL 3.1.2 shows."""

import importlib.util
import shutil
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path
from types import ModuleType

import pytest

Command = Callable[..., subprocess.CompletedProcess[str]]
PROGRAMS = sorted((Path(__file__).parent / "screens").glob("*.cob"))
#: language -> what its programs need
TOOLS = {"python": "python3", "java": "java", "rust": "cargo"}
#: cargo compiles the library again for each program: two of them hold most statements and keys
CASES = [(source, target) for source in PROGRAMS for target in TOOLS if target != "rust" or source.stem in ("form", "positions")]
HEAD = (
    "identification division.\nprogram-id. p.\n{special}data division.\nworking-storage section.\n01 x pic x(5).\n01 e pic zz9.\n{screen}procedure division.\n"
)


def _screens(root: Path) -> ModuleType:
    spec = importlib.util.spec_from_file_location("screens", root / "checks" / "screens.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.mark.parametrize(("source", "target"), CASES, ids=lambda x: x if isinstance(x, str) else x.stem)
def test_program_shows_the_gnucobol_screens(root: Path, tmp_path: Path, monkeypatch, source: Path, target: str) -> None:
    """The file `.screens` next to each program was recorded by checks/screens.py from GnuCOBOL."""
    pytest.importorskip("curses")
    if not shutil.which(TOOLS[target]):
        pytest.skip(f"{TOOLS[target]} is not installed")
    monkeypatch.chdir(root)
    screens = _screens(root)
    # GIVEN a full-screen program, translated
    command = screens.translated(source, tmp_path, target)
    recorded = source.with_suffix(".screens").read_text()
    expected = [f"--- {x}".rstrip("\n") for x in recorded.split("--- ")[1:]]
    # WHEN the same keys are typed
    shown = screens.session(command, screens.keys(source), tmp_path, expected)
    # THEN every screen is the same, up to the end of the program
    assert shown == expected


@pytest.mark.parametrize(
    ("statement", "special", "screen"),
    [
        ("display x line 3 col 3 with blank line size 3.", "", ""),
        ("display x at line plus 1.", "", ""),
        ("accept x at 0101 on exception display x at 0202 end-accept.", "", ""),
        ("display x.", "environment division.\nconfiguration section.\nspecial-names. console is crt.\n", ""),
        ("display s.", "", "screen section.\n01 s.\n 02 line 1 pic x(5) from missing.\n"),
        ("display x at 0101 with blank screen x at 0201 with erase eol.", "", ""),
        ("display s.", "", "screen section.\n01 s.\n 02 line 2 col 1 value 'a'.\n 02 line 2 col 9 value 'b' blank line.\n"),
        ("accept s.", "", "screen section.\n01 s.\n 02 line 2 col 1 pic x(5) from x.\n"),
        ("accept s.", "", "screen section.\n01 s.\n 02 line 2 col 1 pic x(5) using x.\n 02 line 3 col 1 pic x(5) to x.\n"),
    ],
)
def test_a_form_that_was_not_compared_is_refused(cobolean: Command, tmp_path: Path, statement: str, special: str, screen: str) -> None:
    """A screen that looks right most of the time would hide the case where a person reads the wrong amount."""
    # GIVEN a program with a full-screen form whose effect in GnuCOBOL is not established
    source = tmp_path / "p.cob"
    source.write_text(f"{HEAD.format(special=special, screen=screen)} {statement} accept x at 0305. stop run.\n")
    # WHEN it is translated, THEN it is refused and nothing is written
    result = cobolean("--free", source, "-o", tmp_path / "out")
    assert result.returncode != 0
    assert "Refused" in result.stderr + result.stdout
    assert not (tmp_path / "out").exists()


@pytest.mark.parametrize("target", ["java", "rust"])
def test_the_other_languages_stop_without_a_terminal(root: Path, tmp_path: Path, monkeypatch, target: str) -> None:
    if sys.platform == "win32":
        pytest.skip("a full screen needs a terminal of Linux or macOS")
    # GIVEN a full-screen program, translated to Java or Rust
    if not shutil.which(TOOLS[target]):
        pytest.skip(f"{TOOLS[target]} is not installed")
    monkeypatch.chdir(root)
    source = tmp_path / "p.cob"
    source.write_text(f"{HEAD.format(special='', screen='')} display 'a' at 0101. display 'not shown'. stop run.\n")
    command = _screens(root).translated(source, tmp_path / "out", target)
    # WHEN it runs without a terminal, THEN it fails with a message, as GnuCOBOL does
    monkeypatch.delenv("TERM", raising=False)
    result = subprocess.run(command, capture_output=True, text=True, stdin=subprocess.DEVNULL, check=False)
    assert result.returncode == 1, result.stderr
    assert "Error opening terminal: unknown." in result.stderr
    # AND it stops out of caution when nobody can type
    monkeypatch.setenv("TERM", "vt100")
    result = subprocess.run(command, capture_output=True, text=True, stdin=subprocess.DEVNULL, check=False)
    assert result.returncode == 77, result.stderr
    assert "the keyboard is closed" in result.stderr


def test_a_program_without_a_terminal_stops(cobolean: Command, run_python: Command, tmp_path: Path, monkeypatch) -> None:
    """Without a terminal nothing can be shown: the program must say so, never go on in silence."""
    # GIVEN a full-screen program
    source = tmp_path / "p.cob"
    source.write_text(f"{HEAD.format(special='', screen='')} display 'a' at 0101. display 'not shown'. stop run.\n")
    assert cobolean("--free", source, "-o", tmp_path).returncode == 0
    # WHEN it runs without a terminal
    monkeypatch.delenv("TERM", raising=False)
    result = run_python(tmp_path / "p.py")
    # THEN it fails with a message
    assert result.returncode != 0
    assert "terminal" in result.stderr
    # AND it stops out of caution when the module that drives the terminal is missing
    (tmp_path / "terminal.py").unlink()
    result = run_python(tmp_path / "p.py")
    assert result.returncode == 77, result.stderr


def test_a_file_is_kept_when_the_terminal_is_missing(cobolean: Command, run_python: Command, tmp_path: Path, monkeypatch) -> None:
    """GnuCOBOL has already written the records when it finds that there is no terminal: a person would look for them."""
    pytest.importorskip("curses")
    # GIVEN a program that writes a record, then shows a full screen
    source = tmp_path / "p.cob"
    source.write_text(
        "identification division.\nprogram-id. p.\nenvironment division.\ninput-output section.\nfile-control.\n"
        ' select f assign to "f.txt" organization line sequential.\ndata division.\nfile section.\nfd f.\n01 r pic x(5).\n'
        "procedure division.\n open output f. move 'abc' to r. write r. display 'a' at 0101. close f. stop run.\n"
    )
    assert cobolean("--free", source, "-o", tmp_path).returncode == 0
    monkeypatch.delenv("TERM", raising=False)
    monkeypatch.chdir(tmp_path)
    # WHEN it runs without a terminal
    result = run_python(tmp_path / "p.py")
    # THEN it fails, and the record is in the file
    assert result.returncode == 1, result.stderr
    assert (tmp_path / "f.txt").read_text() == "abc\n"

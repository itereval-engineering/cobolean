"""Full-screen programs show, after each key, what GnuCOBOL 3.1.2 shows."""

import importlib.util
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

import pytest

Command = Callable[..., subprocess.CompletedProcess[str]]
PROGRAMS = sorted((Path(__file__).parent / "screens").glob("*.cob"))
HEAD = (
    "identification division.\nprogram-id. p.\n{special}data division.\nworking-storage section.\n01 x pic x(5).\n01 e pic zz9.\n{screen}procedure division.\n"
)


@pytest.mark.parametrize("source", PROGRAMS, ids=lambda path: path.stem)
def test_program_shows_the_gnucobol_screens(root: Path, cobolean: Command, tmp_path: Path, source: Path) -> None:
    """The file `.screens` next to each program was recorded by checks/screens.py from GnuCOBOL."""
    pytest.importorskip("curses")
    spec = importlib.util.spec_from_file_location("screens", root / "checks" / "screens.py")
    assert spec and spec.loader
    screens = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(screens)
    # GIVEN a full-screen program, translated
    translation = cobolean("--free", source, "-o", tmp_path)
    assert translation.returncode == 0, translation.stderr
    assert (tmp_path / "terminal.py").exists()
    recorded = source.with_suffix(".screens").read_text()
    expected = [f"--- {x}".rstrip("\n") for x in recorded.split("--- ")[1:]]
    # WHEN the same keys are typed
    shown = screens.session([sys.executable, str(tmp_path / f"{source.stem}.py")], screens.keys(source), tmp_path, expected)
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
def test_the_other_languages_refuse_a_screen(cobolean: Command, tmp_path: Path, target: str) -> None:
    """Their libraries have no terminal: a program that compiles and then stops at once would waste the time of its reader."""
    # GIVEN a full-screen program
    source = tmp_path / "p.cob"
    source.write_text(f"{HEAD.format(special='', screen='')} display 'a' at 0101. stop run.\n")
    # WHEN it is translated to a language without screens, THEN the reason is given and nothing is written
    result = cobolean("--free", source, "-o", tmp_path / "out", "--target", target)
    assert result.returncode == 2, result.stderr
    assert "Python only" in result.stderr
    assert not (tmp_path / "out").exists()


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

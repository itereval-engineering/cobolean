"""What COPY REPLACING and REPLACE put in a program is found again by the second reading."""

from collections.abc import Callable
from pathlib import Path

import pytest

from cobolean import copying, replacing
from cobolean.loading import with_copies
from cobolean.source import Tok, Unsupported

MAIN = "PROCEDURE DIVISION.\n"
READ = {  # copybook, REPLACING, what GnuCOBOL makes of them
    "a mark in a name": ("MOVE :T:-A TO B-:T:.", "==:T:== BY ==WS==", "MOVE WS-A TO B-WS ."),
    "a mark in a PICTURE": ("01 A PIC X(:N:).", "==:N:== BY ==12==", "01 A PIC X(12) ."),
    "a mark in a literal stays": ("DISPLAY ':T:' :T:.", "==:T:== BY ==A==", "DISPLAY :T: A ."),
    "a mark that gives two words": ("MOVE :T:-A TO B.", "==:T:== BY ==C OF D==", "MOVE C OF D-A TO B ."),
    "the start of a name": ("ADD T-A TO T-B, C.", "LEADING ==T-== BY ==N-==", "ADD N-A TO N-B C ."),
    "several words": ("MOVE A TO B.", "==A TO== BY ==1 TO C==", "MOVE 1 TO C B ."),
    "only whole words": ("ADD A TO A-B, A.", "A BY C", "ADD C TO A-B C ."),
    "what is put there is not replaced again": ("ADD A TO B.", "A BY B B BY A", "ADD B TO A ."),
}


def read(tmp_path: Path, copybook: str, asked: str) -> list[Tok]:
    (tmp_path / "BK.cpy").write_text(copybook + "\n")
    return with_copies(f"{MAIN}COPY BK REPLACING {asked}.", [tmp_path], True, False, False)


@pytest.mark.parametrize("name", READ)
def test_both_readings_replace_as_gnucobol_does(tmp_path: Path, name: str) -> None:
    """The two of them could still share a mistake: the right words are written here."""
    # GIVEN a copybook and a COPY REPLACING
    copybook, asked, expected = READ[name]
    # WHEN the program is read
    found = read(tmp_path, copybook, asked)
    # THEN it has the words that GnuCOBOL finds
    assert " ".join(t.text for t in found[3:]) == expected


def test_a_comma_stays_before_a_replaced_word(tmp_path: Path) -> None:
    """Without it, E (I, -1) would be E (I - 1)."""
    # GIVEN a subscript after a comma
    # WHEN it is replaced
    found = read(tmp_path, "DISPLAY E (I, K).", "K BY ==-1==")
    # THEN the comma is still there
    assert [t.before for t in found if t.text == "-"] == [","]


@pytest.mark.parametrize(
    ("module", "name", "wrong", "copybook", "asked"),
    [
        (copying, "replace_tokens", lambda ts, _reps: ts, "MOVE A TO B.", "A BY C"),
        (copying, "replace_parts", lambda text, *_: text.replace(":T:-", "WS "), "MOVE :T:-A TO B.", "==:T:== BY ==WS=="),
        (replacing, "_written", lambda tokens: "".join(x.text for x in tokens), "MOVE :T:-A TO B.", "==:T:== BY ==C OF D=="),
    ],
)
def test_a_wrong_replacement_is_refused(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path, module: object, name: str, wrong: Callable, copybook: str, asked: str
) -> None:
    """The proof would hold for a program that nobody wrote."""
    # GIVEN a copybook that is read right
    assert read(tmp_path, copybook, asked)
    # WHEN the first reading replaces something else, or nothing
    monkeypatch.setattr(module, name, wrong)
    # THEN the program is refused
    with pytest.raises(Unsupported, match="two readings differ"):
        read(tmp_path, copybook, asked)


def test_replace_of_a_part_of_a_name_makes_one_name(tmp_path: Path) -> None:
    """REPLACE gave WS - B, a subtraction, where the name is WS-B."""
    # GIVEN a REPLACE of a part of names
    text = MAIN + "REPLACE ==:P:== BY ==WS==. COMPUTE N = :P:-B - A-:P: - T-:P:-1."
    # WHEN it is read
    found = with_copies(text, [tmp_path], True, False, False)
    # THEN the names are whole, and the subtractions stay
    assert [t.text for t in found[3:]] == ["COMPUTE", "N", "=", "WS-B", "-", "A-WS", "-", "T-WS-1", "."]

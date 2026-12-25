"""The page may only open files of the opened folder, and never changes them."""

from collections.abc import Iterator
from pathlib import Path

import pytest

from cobolean.web.workspace import NotAllowed, Workspace


@pytest.fixture
def workspace(tmp_path: Path) -> Iterator[Workspace]:
    """A folder with a program, next to a file that must stay out of reach."""
    (tmp_path / "secret.cbl").write_text("SECRET", encoding="utf-8")
    folder = tmp_path / "work"
    (folder / "sub").mkdir(parents=True)
    (folder / "sub" / "A.cbl").write_bytes(b"* caf\xe9\r\n")
    (folder / "B.cpy").write_text("01 X PIC X.", encoding="utf-8")
    opened = Workspace.open(folder, [])
    yield opened
    opened.close()


@pytest.mark.parametrize("identifier", ["folder/../secret.cbl", "folder/link.cbl", "other/A.cbl", "folder/", "folder/sub", "", "folder/a\0.cbl"])
def test_files_outside_the_folder_are_refused(workspace: Workspace, tmp_path: Path, identifier: str) -> None:
    """Otherwise any page error could read the whole disk."""
    # GIVEN a link inside the folder that leads outside
    (tmp_path / "work" / "link.cbl").symlink_to(tmp_path / "secret.cbl")
    # WHEN a file outside is asked for, THEN it is refused
    with pytest.raises(NotAllowed):
        workspace.path(identifier)


def test_programs_and_copybooks_are_found(workspace: Workspace, tmp_path: Path) -> None:
    """Copybooks are not programs: listing them would offer files that cannot be translated."""
    # GIVEN a folder with one program and one copybook, WHEN it is listed
    programs, copybooks = workspace.programs("folder"), workspace.copybooks("folder")
    # THEN each is in its own list
    assert [p["id"] for p in programs] == ["folder/sub/A.cbl"]
    assert copybooks == {str(tmp_path / "work"): [tmp_path / "work" / "B.cpy"]}


def test_old_encodings_are_readable(workspace: Workspace) -> None:
    """Many COBOL sources are not in UTF-8."""
    # GIVEN a Latin-1 file, WHEN it is read
    source = workspace.source("folder/sub/A.cbl")
    # THEN the text is right, and the encoding is known so that an edit can be written back the same way
    assert (source["text"], source["encoding"]) == ("* café\n", "latin-1")


def test_dropped_names_cannot_leave_the_session_folder(workspace: Workspace) -> None:
    """The browser chooses the names of dropped files."""
    # GIVEN names that try to climb out, WHEN they are dropped
    opened = workspace.drop([("../../evil.cbl", b"X"), ("..\\win.cbl", b"X"), (".hidden.cbl", b"X"), ("..", b"X")])
    # THEN only plain names are kept, inside the session's folder
    assert opened == ["dropped/evil.cbl", "dropped/win.cbl"]
    assert sorted(p.name for p in workspace.dropped.iterdir()) == ["evil.cbl", "win.cbl"]

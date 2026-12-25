"""The command given to run a program can be pasted in a terminal."""

from pathlib import PurePosixPath

import pytest

from cobolean.targets import quoted


@pytest.mark.parametrize(("path", "expected"), [("out/classes", "out/classes"), ("my programs/classes", '"my programs/classes"')])
def test_quotes_a_path_with_a_space(path: str, expected: str) -> None:
    # GIVEN a folder of the user
    # WHEN
    text = quoted(PurePosixPath(path))
    # THEN
    assert text == expected

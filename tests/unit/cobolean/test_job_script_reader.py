"""The reader of the script of a job refuses what is not in its Lean term."""

from pathlib import Path

import pytest

from cobolean.jcl import reader, script_reader, script_writer
from cobolean.python_syntax import Bad


@pytest.fixture
def script(tmp_path: Path) -> str:
    """The script of a job of one step."""
    (tmp_path / "T.jcl").write_text("//T JOB 1\n//A EXEC PGM=IEFBR14\n", encoding="ascii")
    job, issues = reader.read(tmp_path / "T.jcl", [], {}, [])
    assert job, issues
    return script_writer.Writer(job).text("T.jcl", False)


def test_the_script_is_read(script: str) -> None:
    """The other tests would prove nothing about a text that is always refused."""
    assert script_reader.script(script, "T", False).startswith("def Prog.script")


@pytest.mark.parametrize(
    ("old", "new"),
    [
        ('run("T", main)', 'run("U", main)'),
        ('run("T", main)', 'run("T", main, ibm=True)'),
        ('run("T", main)', 'run("T", main, ibm=True, other=print())'),
        ("def main(job):", "def main(job, *, extra=print()):"),
        ("def main(job):", "def main(job) -> print():"),
        ("from jobrt", "from .jobrt"),
    ],
)
def test_another_script_is_refused(script: str, old: str, new: str) -> None:
    """The name of the job and the format of its files were not compared with those that were asked."""
    assert old in script
    with pytest.raises(Bad):
        script_reader.script(script.replace(old, new, 1), "T", False)

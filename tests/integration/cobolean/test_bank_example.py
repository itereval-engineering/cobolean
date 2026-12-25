"""The bank example must keep giving, file by file, what its COBOL gave under GnuCOBOL."""

import json
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

import pytest

Command = Callable[..., subprocess.CompletedProcess[str]]

#: runs one night of the batch with the clock of the reference run, which a translated program reads once
NIGHT = """
import json, os, sys
from pathlib import Path
bank, folder, state = map(Path, sys.argv[1:])
sys.path.insert(0, str(bank))
import engines, records
from nightly import Night, play
from replay import fingerprints
START = "import os, runpy, sys, time; moment = time.strptime(%r, '%%Y-%%m-%%d %%H:%%M:%%S'); time.localtime = lambda *_: moment; " % engines.CLOCK
START += "sys.path.insert(0, os.path.dirname(sys.argv[1])); runpy.run_path(sys.argv[1], run_name='__main__')"
KEPT = {k: v for k, v in os.environ.items() if k == "SYSTEMROOT"}  # Windows needs it to start a program
class Frozen(engines.Engine):
    def __init__(self, folder):
        self.language, self.folder, self.environment = "python", folder, {**KEPT, "TZ": "UTC", "LANG": "C.UTF-8"}
    def command(self, program):
        return [sys.executable, "-c", START, str(self.folder / program / f"{program.lower()}.py")]
print(json.dumps(fingerprints(play(Night(Frozen(folder), state, records.load(bank / "carddemo" / "data"))))))
"""


@pytest.fixture
def translated_bank(root: Path, cobolean: Command, tmp_path: Path) -> Path:
    """The programs of the nightly batch, in Python."""
    bank = root / "examples" / "bank"
    sys.path.insert(0, str(bank))
    try:
        from translations import PROGRAMS, Workshop, run_copybooks
    finally:
        sys.path.remove(str(bank))
    copybooks = [x for folder in run_copybooks() for x in ("-I", folder)]
    for source in Workshop(tmp_path, prove=False, jobs=1).gather():
        done = cobolean(source, "-o", tmp_path / "python" / source.stem, *copybooks)
        assert done.returncode == 0, done.stderr
    assert len(list((tmp_path / "python").iterdir())) == len(PROGRAMS)
    return tmp_path / "python"


def test_translated_batch_gives_the_files_of_the_cobol(root: Path, run_python: Command, translated_bank: Path, tmp_path: Path) -> None:
    """expected.json holds fingerprints of GnuCOBOL's own results, never of a translation."""
    # GIVEN the results of the original programs
    bank = root / "examples" / "bank"
    expected = json.loads((bank / "expected.json").read_text(encoding="utf-8"))
    # WHEN the translated programs run the same night on the same data
    done = run_python("-c", NIGHT, bank, translated_bank, tmp_path / "state")
    # THEN every screen, return code and file is the same
    assert done.returncode == 0, done.stderr
    assert json.loads(done.stdout) == expected

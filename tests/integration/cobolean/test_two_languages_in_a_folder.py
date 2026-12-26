"""The same program translated to several languages in the same folder."""

import shutil
import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest

Command = Callable[..., subprocess.CompletedProcess[str]]
SOURCE = "identification division.\nprogram-id. a.\nprocedure division.\n    display 'A'.\n    stop run.\n"


@pytest.mark.skipif(not shutil.which("lake"), reason="needs Lean")
def test_another_proof_can_take_the_place_of_the_first(cobolean: Command, tmp_path: Path) -> None:
    # GIVEN a proof that Cobolean wrote for another language
    source = tmp_path / "a.cob"
    source.write_text(SOURCE)
    (tmp_path / "a.lean").write_text("import JavaProof.Check\nset_option maxRecDepth 100000\n")
    # WHEN the program is translated to Python in the same folder
    result = cobolean("--free", source, "-o", tmp_path, "--prove")
    # THEN the new proof replaces it
    assert result.returncode == 0, result.stderr
    assert (tmp_path / "a.lean").read_text().startswith("import Proof.Check")


def test_a_file_of_the_user_is_kept(cobolean: Command, tmp_path: Path) -> None:
    # GIVEN a file with the name of the proof, that Cobolean did not write
    source = tmp_path / "a.cob"
    source.write_text(SOURCE)
    (tmp_path / "a.lean").write_text("theorem mine : True := trivial\n")
    # WHEN the program is translated
    result = cobolean("--free", source, "-o", tmp_path)
    # THEN nothing is written
    assert result.returncode == 2
    assert (tmp_path / "a.lean").read_text() == "theorem mine : True := trivial\n"

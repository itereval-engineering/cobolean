"""Programs that are translated, then run, in each language."""

import shutil
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

import pytest

Command = Callable[..., subprocess.CompletedProcess[str]]
LANGUAGES = {
    "python": [sys.executable, "t.py"],
    "java": ["java", "-cp", "classes", "T"],
    "rust": ["target/release/t"],
}


@pytest.fixture(
    params=[
        "python",
        pytest.param("java", marks=pytest.mark.skipif(not shutil.which("javac"), reason="needs a JDK")),
        pytest.param("rust", marks=pytest.mark.skipif(not shutil.which("cargo"), reason="needs Rust")),
    ]
)
def run_translated(request: pytest.FixtureRequest, cobolean: Command, tmp_path: Path) -> Command:
    """Translates a program named T, in free format, and runs it in its folder. It is called with the source and what is typed."""

    def run(source: str, typed: str = "") -> subprocess.CompletedProcess[str]:
        folder = tmp_path / "out"
        (tmp_path / "T.cbl").write_text(source, encoding="utf-8")
        translation = cobolean(tmp_path / "T.cbl", "--free", "-o", folder, "--target", request.param)
        assert translation.returncode == 0, translation.stdout + translation.stderr
        command, *more = LANGUAGES[request.param]
        found = shutil.which(folder / command) or command
        return subprocess.run([found, *more], cwd=folder, input=typed, capture_output=True, text=True, encoding="latin-1", check=False)

    return run

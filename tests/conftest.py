"""Shared access to the translator, run the way a user runs it."""

import subprocess
import sys
from collections.abc import Callable
from functools import partial
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
Command = Callable[..., subprocess.CompletedProcess[str]]


@pytest.fixture
def root() -> Path:
    """Locate the repository, whatever directory pytest starts from."""
    return ROOT


@pytest.fixture
def run_python() -> Command:
    """Run Python in its own process, because a translated program keeps its state in modules."""

    def run(*args: str | Path, stdin: str = "") -> subprocess.CompletedProcess[str]:
        return subprocess.run([sys.executable, *map(str, args)], input=stdin, capture_output=True, text=True, encoding="utf-8", check=False)

    return run


@pytest.fixture
def cobolean(run_python: Command) -> Command:
    """Run the command line the way a user does."""
    return partial(run_python, "-m", "cobolean")

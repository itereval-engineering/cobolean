"""The Java library compiled with the probes of a check, so that no check needs a folder prepared by hand."""

import atexit
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from cobolean import paths
from cobolean.targets import JAVA_ENVIRONMENT

SOURCES = paths.JAVA_RUNTIME / "cobol"


def compiled(*probes: Path, sources: Path = SOURCES) -> Path:
    """The folder of the classes, deleted at the end of the process."""
    classes = Path(tempfile.mkdtemp(prefix="cobolean-java-"))
    atexit.register(shutil.rmtree, classes, ignore_errors=True)
    command = ["javac", "-nowarn", "-d", str(classes), *map(str, sorted(sources.glob("*.java"))), *map(str, probes)]
    result = subprocess.run(command, capture_output=True, text=True, env=JAVA_ENVIRONMENT)
    if result.returncode:
        sys.exit(f"The Java library does not compile.\n{result.stderr[-3000:]}")
    return classes

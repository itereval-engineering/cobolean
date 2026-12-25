"""Where ironwork is, for the scripts that compare with it. It is a third-party COBOL compiler that aims at IBM Enterprise COBOL.

IRONWORK is a command that runs it in a sandbox: `$IRONWORK FOLDER run /w/t.cbl [options]`, where the sandbox sees FOLDER as /w.
ironwork follows the same documentation as we do and was never compared with a real IBM compiler: an agreement shows that two
independent readings of the documentation coincide, nothing more."""

import os
import shutil
import subprocess
import sys


def command() -> str:
    """Give the command, or stop with an explanation, since these checks mean nothing without ironwork."""
    given = os.environ.get("IRONWORK")
    if not given or not shutil.which(given):
        sys.exit("IRONWORK must be a command that runs ironwork in a sandbox (see checks/ironwork.py)." + (f" {given} cannot run." if given else ""))
    return given


def run(folder: str) -> subprocess.CompletedProcess[str]:
    """Run the program `t.cbl` of a folder."""
    os.chmod(folder, 0o755)  # the sandbox may use another user
    return subprocess.run([command(), folder, "run", "/w/t.cbl"], capture_output=True, text=True)

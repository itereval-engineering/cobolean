"""Is a program of another language on this computer?"""

import shutil
import subprocess
import sys
from functools import cache


@cache
def installed(program: str) -> bool:
    """macOS always has `java` and `javac`: without a JDK they only say where to get one."""
    if not shutil.which(program):
        return False
    if sys.platform != "darwin" or program not in ("java", "javac"):
        return True
    return subprocess.run([program, "-version"], capture_output=True).returncode == 0

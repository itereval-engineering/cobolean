"""The C functions that a CALL finds in GnuCOBOL when no program has their name."""

import ctypes
import os

#: where GnuCOBOL finds functions: the C library, then the libraries that it needs itself. None: those of the process, which Windows cannot name
C_LIBRARIES = ("msvcrt",) if os.name == "nt" else (None, "libm.so.6", "libncursesw.so.6", "libtinfo.so.6", "libgmp.so.10", "libdb-5.3.so", "libxml2.so.2")


def _in_library(library: str | None, name: str) -> bool:
    try:
        return hasattr(ctypes.CDLL(library), name)
    except OSError:  # not installed here
        return False


def in_c_library(name: str) -> bool:
    """GnuCOBOL also finds the functions of the libraries of the process, such as `timeout` of ncurses."""
    return name.isidentifier() and any(_in_library(library, name) for library in C_LIBRARIES)

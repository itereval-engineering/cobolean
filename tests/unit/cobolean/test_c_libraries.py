"""A CALL of a function that GnuCOBOL finds in the libraries it needs is refused, not taken for a missing program."""

import ctypes

import pytest

from cobolean.parser import c_library


def test_a_library_that_is_not_installed_hides_nothing(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(c_library, "C_LIBRARIES", ("no-such-library.so.0", *c_library.C_LIBRARIES))
    assert c_library.in_c_library("toupper")
    assert not c_library.in_c_library("PAYROLL")


def test_a_function_of_ncurses_is_found() -> None:
    try:
        ctypes.CDLL("libncursesw.so.6")
    except OSError:
        pytest.skip("ncurses is not installed")
    assert c_library.in_c_library("timeout")
    assert not c_library.in_c_library("TIMEOUT")

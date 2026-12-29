"""The readers of Java and Rust know every form that is translated, and refuse a text that Cobolean does not write."""

from functools import cache
from pathlib import Path

import pytest

from cobolean.installed import installed
from cobolean.loading import ReadOptions, load
from cobolean.proving import ProofError
from cobolean.targets import TARGETS, Target

SOURCE = """\
       IDENTIFICATION DIVISION.
       PROGRAM-ID. T.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01  A PIC X COMP-X.
       PROCEDURE DIVISION.
       P.
           SET ENVIRONMENT "NAME" TO "VALUE".
           MOVE 5 TO A.
           DISPLAY A.
           STOP RUN.
"""


@pytest.fixture(scope="module")
def translated(tmp_path_factory: pytest.TempPathFactory):
    """Translates the program in one language, once; the test is skipped when its compiler is not installed."""

    @cache
    def translate(target: str) -> tuple[Target, Path, str]:
        if not installed({"java": "javac", "rust": "cargo"}[target]):
            pytest.skip(f"no compiler for {target}")
        folder = tmp_path_factory.mktemp(target)
        source = folder / "T.cbl"
        source.write_text(SOURCE, encoding="ascii")
        program, _ = load(source, ReadOptions())
        assert program is not None
        translation = TARGETS[target](program, source, folder)
        translation.write()
        file = folder / {"java": f"{translation.name}.java", "rust": "src/main.rs"}[target]
        return translation, file, file.read_text(encoding="utf-8")

    return translate


@pytest.mark.parametrize("target", ["java", "rust"])
def test_the_two_forms_that_only_python_had(translated, target: str) -> None:
    """COMP-X and SET ENVIRONMENT were translated in three languages, and read back in Python only: --prove refused the others."""
    translation, file, text = translated(target)
    file.write_text(text, encoding="utf-8")
    term = translation.read_back()
    assert " 0 false .compx)" in term
    assert '.eff "set_environment" [(.str "NAME"), (.str "VALUE")]' in term


@pytest.mark.parametrize(
    ("target", "old", "new"),
    [
        ("java", "public final class", "public strictfp final class"),
        ("java", "public final class", "@Deprecated public final class"),
        ("java", "public final class", "final class"),
        ("java", "static final Num", "@Deprecated static final Num"),
        ("java", "static void p()", "static synchronized void p()"),
        ("java", "static void p()", "protected static void p()"),
        ("java", "static void p()", "static <X> void p()"),
        ("java", "static void p()", "static void p() throws RuntimeException"),
        ("java", "public static void main", "public static synchronized void main"),
        ("java", "public static void main", "public void main"),
        ("java", "static void p()", "static { System.exit(3); }\n    static void p()"),
        ("rust", "fn p(", "#[inline]\nfn p("),
        ("rust", "fn p(", "pub fn p("),
        ("rust", "fn main()", "impl Drop for Ws {}\nfn main()"),
    ],
)
def test_another_text_is_refused(translated, target: str, old: str, new: str) -> None:
    """`synchronized` changes nothing here, but the term said nothing of it: what a reader does not represent is an error."""
    # GIVEN a translation with one part changed
    translation, file, text = translated(target)
    assert old in text
    file.write_text(text.replace(old, new, 1), encoding="utf-8")
    # WHEN it is read back
    # THEN it is refused
    with pytest.raises(ProofError):
        translation.read_back()

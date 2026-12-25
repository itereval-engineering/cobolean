"""With --profile, a family of the test kit that is contradicted or absent must refuse what depends on it, and nothing else."""

import json
from pathlib import Path

import pytest

from cobolean.compiler_profile import RULES, CompilerProfile
from cobolean.dialect import Ibm
from cobolean.lexer import tokenize
from cobolean.parser import parse
from cobolean.source import Tok

FIELDS = """IDENTIFICATION DIVISION. PROGRAM-ID. P. DATA DIVISION. WORKING-STORAGE SECTION.
01 A PIC S9(5)V99 COMP-3 VALUE 7. 01 B PIC S9(3) COMP-3 VALUE 3. 01 C PIC S9(5)V9(3) COMP-3. 01 T PIC X(9) VALUE 'ABC'. 01 U PIC X(9).
01 E PIC Z(4)9.99. PROCEDURE DIVISION.
"""
FILES = """IDENTIFICATION DIVISION. PROGRAM-ID. P. ENVIRONMENT DIVISION. INPUT-OUTPUT SECTION. FILE-CONTROL.
SELECT S ASSIGN TO S. SELECT K ASSIGN TO K ORGANIZATION INDEXED ACCESS DYNAMIC RECORD KEY K1. SELECT W ASSIGN TO W. SELECT G ASSIGN TO G.
DATA DIVISION. FILE SECTION. FD S. 01 SR PIC X(9). FD K. 01 KR. 02 K1 PIC X(3). 02 K2 PIC X(6). FD G. 01 GR PIC X(9). SD W. 01 WR PIC X(9).
WORKING-STORAGE SECTION. 01 T PIC X(9). PROCEDURE DIVISION.
"""
OTHER = "IDENTIFICATION DIVISION. PROGRAM-ID. OTHER. DATA DIVISION. LINKAGE SECTION. 01 T PIC X(9). PROCEDURE DIVISION USING T. GOBACK."
#: declarations, statement, families of the kit that it depends on
CASES = [
    (FIELDS, "COMPUTE C ROUNDED = A / B.", {"RND", "ARR", "ARI"}),
    (FIELDS, "COMPUTE C = A / B.", {"DEC", "ARI"}),
    (FIELDS, "COMPUTE C = A / B ON SIZE ERROR MOVE 0 TO C.", {"DEC", "DZE", "ARI"}),
    (FIELDS, "ADD A TO C.", {"ARI"}),
    (FIELDS, "MOVE A TO E.", {"EDI"}),
    (FIELDS, "MOVE T TO U.", {"TXT"}),
    (FIELDS, "IF T > U DISPLAY 'X'.", {"ORD"}),
    (FIELDS, "IF A > B DISPLAY 'X'.", {"CMP"}),
    (FIELDS, "DISPLAY A.", {"AFF"}),
    (FIELDS, "INSPECT T REPLACING ALL 'A' BY 'B'.", {"CHA"}),
    (FIELDS, "INITIALIZE A.", {"GRP"}),
    (FILES, "OPEN INPUT S.", {"FIC", "SEQ"}),
    (FILES, "READ S AT END DISPLAY 'END'.", {"FIC", "SEQ"}),
    (FILES, "OPEN I-O K.", {"VSM"}),
    (FILES, "READ K INVALID KEY DISPLAY 'NO'.", {"VSM"}),
    (FILES, "REWRITE KR INVALID KEY DISPLAY 'NO'.", {"VSM"}),
    (FILES, "WRITE KR.", {"VSM"}),
    (FILES, "START K KEY >= K1 INVALID KEY DISPLAY 'NO'.", {"VSM"}),
    (FILES, "SORT W ASCENDING KEY WR USING S GIVING G.", {"SRF"}),
    (FILES, "CALL 'OTHER' USING T.", {"CAL"}),
]
#: families of the same rule as one above: the kit tests the rule twice
TWINS = {"COMPUTE C ROUNDED = A / B.": {"VAL"}, "MOVE A TO E.": {"EDS"}}
ALL_FAMILIES = {family for families, _ in RULES.values() for family in families}
IDENTICAL, DIFFERENT = "identical", "different"  # the words of the report of the kit

each_case = pytest.mark.parametrize(("declarations", "statement", "families"), CASES, ids=[statement for _, statement, _ in CASES])


def profile(folder: Path, states: dict[str, str]) -> CompilerProfile:
    """Read a report of the kit with one test for each family."""
    report = folder / "report.json"
    tests = {f"{family}001": state for family, state in states.items()}
    report.write_text(json.dumps({"system": "test", "arith": "COMPAT", "states": tests}), encoding="utf-8")
    return CompilerProfile.read(report)


def find_other(name: str) -> list[Tok] | None:
    """Provide the only program that the statements call."""
    return tokenize(OTHER, True) if name == "OTHER" else None


def refusals(declarations: str, statement: str, compiler: CompilerProfile) -> list[str]:
    """Check a program that the IBM mode accepts, and return what the profile refuses."""
    program = parse(tokenize(declarations + statement + " STOP RUN.", True), find_other, Ibm("COMPAT"))
    assert not program.issues
    compiler.check(program)
    return [str(issue) for issue in program.issues]


@each_case
def test_confirmed_rules_refuse_nothing(tmp_path: Path, declarations: str, statement: str, families: set[str]) -> None:
    """A profile that refused confirmed rules would make the option useless."""
    # GIVEN a compiler that agrees with every family
    compiler = profile(tmp_path, dict.fromkeys(ALL_FAMILIES, IDENTICAL))
    # WHEN the statement is checked
    refused = refusals(declarations, statement, compiler)
    # THEN it is accepted
    assert refused == []


@each_case
def test_contradicted_family_refuses_only_what_depends_on_it(tmp_path: Path, declarations: str, statement: str, families: set[str]) -> None:
    """A missed dependency would leave a wrong translation; an extra one would refuse good programs."""
    # GIVEN, for each family, a compiler that contradicts it alone
    states = dict.fromkeys(ALL_FAMILIES, IDENTICAL)
    compilers = {family: profile(tmp_path, {**states, family: DIFFERENT}) for family in ALL_FAMILIES}
    # WHEN the statement is checked with each
    refusing = {family for family, compiler in compilers.items() if refusals(declarations, statement, compiler)}
    # THEN the families that refuse it are those of its rules
    assert refusing == families | TWINS.get(statement, set())


@each_case
def test_untested_rules_are_refused(tmp_path: Path, declarations: str, statement: str, families: set[str]) -> None:
    """Silence of the kit is not a confirmation."""
    # GIVEN a report without any test
    compiler = profile(tmp_path, {})
    # WHEN the statement is checked
    refused = refusals(declarations, statement, compiler)
    # THEN it is refused, and the reason says so
    assert refused
    assert all("not tested" in reason for reason in refused)

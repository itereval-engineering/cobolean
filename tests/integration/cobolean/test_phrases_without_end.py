"""AT END and INVALID KEY after a statement without its END-: they belong to the first statement around that can take them."""

import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest

Command = Callable[..., subprocess.CompletedProcess[str]]
SOURCE = """identification division.
program-id. a.
environment division.
input-output section.
file-control.
    select e assign to "e.dat" organization line sequential.
    select k assign to "k.dat" organization indexed access mode dynamic record key kk.
data division.
file section.
fd e.
01 re pic x(4).
fd k.
01 rk.
   05 kk pic x(4).
procedure division.
    open output e. move "AAAA" to re. write re. move "BBBB" to re. write re. close e.
    open output k. move "TOTA" to kk. write rk. close k.
    open input e. open i-o k.
{body}
    close e k.
    stop run.
"""
READ = """    perform 3 times
      read e
        at end
          move "TOTA" to kk
          {inner}
        not at end
          display "read " re
      end-read
    end-perform."""
INVALID = """    move "TOTA" to kk
    {outer} invalid key
        display "invalid"
        read e at end display "end"
      not invalid key
        display "valid"."""


@pytest.mark.parametrize("inner", ["rewrite rk", "delete k", "start k key is equal to kk", "write rk", "write rk invalid key display 'there'"])
def test_not_at_end_belongs_to_the_read(cobolean: Command, run_python: Command, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, inner: str) -> None:
    """The statement took it: the records were read and not processed, in silence."""
    # GIVEN a statement without its END- between AT END and NOT AT END
    source = tmp_path / "a.cob"
    source.write_text(SOURCE.format(body=READ.format(inner=inner)))
    # WHEN it is translated and run
    translation = cobolean("--free", source, "-o", tmp_path)
    assert translation.returncode == 0, translation.stderr
    monkeypatch.chdir(tmp_path)
    result = run_python("a.py")
    # THEN each record is processed, as GnuCOBOL does
    assert result.stdout.splitlines() == ["read AAAA", "read BBBB", *(["there"] if "there" in inner else [])], result.stderr


@pytest.mark.parametrize("outer", ["rewrite rk", "delete k", "start k key is equal to kk", "read k"])
def test_not_invalid_key_does_not_belong_to_a_read_with_at_end(
    cobolean: Command, run_python: Command, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, outer: str
) -> None:
    # GIVEN a READ with AT END, and without END-READ, between INVALID KEY and NOT INVALID KEY
    source = tmp_path / "a.cob"
    source.write_text(SOURCE.format(body=INVALID.format(outer=outer)))
    # WHEN it is translated and run
    translation = cobolean("--free", source, "-o", tmp_path)
    assert translation.returncode == 0, translation.stderr
    monkeypatch.chdir(tmp_path)
    result = run_python("a.py")
    # THEN the phrase is that of the statement around
    assert result.stdout.splitlines() == ["valid"], result.stderr


REFUSED = {
    "accept": ('call "a" on exception accept re not on exception display "x" end-call.', "ACCEPT ON EXCEPTION"),
    "read by key": ('move "TOTA" to kk read k key is kk at end display "x" not at end display kk end-read.', "READ KEY"),
    "start in a display": (
        'start k key = kk invalid key display "x" on exception start k key > kk end-start end-display end-start.',
        "START inside START",
    ),
}


@pytest.mark.parametrize("name", REFUSED)
def test_what_gnucobol_reads_in_another_way_is_refused(cobolean: Command, tmp_path: Path, name: str) -> None:
    # GIVEN a statement that GnuCOBOL does not read as its text says
    body, reason = REFUSED[name]
    source = tmp_path / "a.cob"
    source.write_text(SOURCE.format(body="    " + body))
    # WHEN it is translated
    translation = cobolean("--free", source, "-o", tmp_path)
    # THEN it is refused, with the reason
    assert translation.returncode == 2
    assert reason in translation.stderr


@pytest.mark.parametrize(("next_", "code"), [("", 2), ("next ", 0)])
def test_ibm_reads_the_next_record_only_with_next(cobolean: Command, tmp_path: Path, next_: str, code: int) -> None:
    """Language Reference, READ statement: NEXT RECORD must be specified to read in sequence with ACCESS DYNAMIC."""
    # GIVEN a READ with AT END in a file of ACCESS DYNAMIC
    source = tmp_path / "a.cob"
    source.write_text(SOURCE.format(body=f'    read k {next_}at end display "x" end-read.'))
    # WHEN it is translated for IBM
    translation = cobolean("--free", "--ibm", "COMPAT", source, "-o", tmp_path)
    # THEN it is refused without NEXT, and the message says what to write
    assert translation.returncode == code, translation.stderr
    assert not code or "NEXT RECORD" in translation.stderr

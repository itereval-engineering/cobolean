"""Which steps run: COND, IF, return codes and abends. The expected results come from IBM's z/OS MVS JCL Reference."""

import pytest

ENDS = "//{0} EXEC PGM=ENDS,PARM='{1:04d}'{2}\n"


def step(name: str, code: int = 0, cond: str = "") -> str:
    """A step that gives this return code. 9999: an abend."""
    return ENDS.format(name, code, f",COND={cond}" if cond else "")


def ran(lines: list[str]) -> list[str]:
    """The names of the steps that ran."""
    return [x.split()[0] for x in lines[:-1]]


@pytest.mark.parametrize(
    ("cond", "runs"),
    [
        ("(4,LT)", False),  # 4 < 8: bypassed
        ("(8,LT)", True),
        ("(8,EQ)", False),
        ("(0,NE)", False),
        ("(8,GT,A)", True),
        ("(8,GT,B)", False),  # 8 > 4
        ("((8,GT,A),(4,EQ,B))", False),  # one test is enough
        ("((9,EQ,A),(9,EQ,B))", True),
    ],
)
def test_cond_says_when_a_step_is_bypassed(jobs, cond: str, runs: bool) -> None:  # noqa: ANN001
    """COND reads backwards: a test that holds stops the step."""
    lines = jobs.steps(step("A", 8) + step("B", 4) + step("C", 0, cond))
    assert ran(lines) == (["A", "B", "C"] if runs else ["A", "B"])
    assert lines[-1] == "T: ended, highest code 8"


def test_a_test_on_a_bypassed_step_does_not_hold(jobs) -> None:  # noqa: ANN001
    """B did not run, so it has no return code, not even 0."""
    lines = jobs.steps(step("A", 4) + step("B", 0, "(4,EQ)") + step("C", 0, "(0,EQ,B)"))
    assert ran(lines) == ["A", "C"]


def test_after_an_abend_only_even_and_only_run(jobs) -> None:  # noqa: ANN001
    """The rest of the job is flushed. The exit code says that it abended."""
    jcl = step("A", 9999) + step("B") + step("C", 0, "EVEN") + step("D", 0, "ONLY") + step("E", 0, "((0,EQ,C),EVEN)")
    assert jobs.steps(jcl) == ["A                  abend", "C                  code 0", "D                  code 0", "T: abend"]
    assert jobs.run().returncode == 64


def test_only_does_not_run_without_an_abend(jobs) -> None:  # noqa: ANN001
    """COND=ONLY is for the repair step."""
    assert ran(jobs.steps(step("A", 12) + step("B", 0, "ONLY") + step("C"))) == ["A", "C"]


@pytest.mark.parametrize(
    ("test", "branch"),
    [
        ("RC = 8", "YES"),  # the highest one, not the last one
        ("A.RC = 8 AND B.RC = 4", "YES"),
        ("A.RC LT 8 | B.RC > 4", "NO"),
        ("NOT (A.RC EQ 0)", "YES"),
        ("ABEND", "NO"),
        ("A.RUN", "YES"),
        ("C.RUN = FALSE", "YES"),
        ("C.RC = 0", "NO"),
        ("A.RC NE 8 OR B.RC = 4 AND A.RC = 0", "NO"),  # AND binds more than OR
    ],
)
def test_if_chooses_a_branch(jobs, test: str, branch: str) -> None:  # noqa: ANN001
    """The two branches, and the step after them."""
    jcl = step("A", 8) + step("B", 4) + step("C", 0, "(4,LT)") + f"// IF {test} THEN\n" + step("YES") + "// ELSE\n" + step("NO") + "// ENDIF\n" + step("Z")
    assert ran(jobs.steps(jcl)) == ["A", "B", branch, "Z"]


def test_an_if_on_abend_lets_its_steps_run(jobs) -> None:  # noqa: ANN001
    """An IF on a return code does not: its steps are flushed like the others."""
    jcl = step("A", 9999) + "// IF ABEND THEN\n" + step("B") + "// ENDIF\n" + "// IF A.RUN THEN\n" + step("C") + "// ENDIF\n" + step("D")
    assert ran(jobs.steps(jcl)) == ["A", "B"]


def test_a_jcl_error_stops_everything(jobs) -> None:  # noqa: ANN001
    """Not even COND=EVEN runs."""
    done = jobs.translate("//T JOB 1\n" + step("A") + "//B EXEC PGM=IEFBR14\n//D DD DSN=NOT.THERE,DISP=OLD\n" + step("C", 0, "EVEN"))
    assert done.returncode == 0, done.stderr
    result = jobs.run()
    assert (ran(result.stdout.splitlines()), result.returncode) == (["A"], 65)
    assert "NOT.THERE not found" in result.stderr


def test_a_return_code_over_255_is_whole(jobs) -> None:  # noqa: ANN001
    """The exit code of a process has 8 bits only."""
    lines = jobs.steps(step("A", 3000) + step("B", 0, "(3000,NE)"))
    assert lines == ["A                  code 3000", "B                  code 0", "T: ended, highest code 3000"]
    assert jobs.run().returncode == 63


def test_cond_of_the_job(jobs) -> None:  # noqa: ANN001
    """It is tested before every step."""
    done = jobs.translate("//T JOB 1,COND=(4,LT)\n" + step("A", 4) + step("B", 8) + step("C", 0, "EVEN"))
    assert done.returncode == 0, done.stderr
    assert ran(jobs.run().stdout.splitlines()) == ["A", "B"]

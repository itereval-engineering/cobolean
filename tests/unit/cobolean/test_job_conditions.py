"""Random jobs: the script runs the steps that a second reading of the rules, written here apart from the first, says."""

import random
import sys
from pathlib import Path

import pytest

from cobolean import paths
from cobolean.jcl import reader, script_writer

sys.path.insert(0, str(paths.PYTHON_RUNTIME))
from jobrt.steps import Job  # noqa: E402

OPS = {"GT": lambda a, b: a > b, "GE": lambda a, b: a >= b, "EQ": lambda a, b: a == b, "LT": lambda a, b: a < b, "LE": lambda a, b: a <= b}
OPS["NE"] = lambda a, b: a != b


class Played(Job):
    """The conditions of the real library, on steps that only end the way they are told."""

    def __init__(self, ends: dict[str, int | None]) -> None:
        self.told, self.ends = ends, []

    def step(self, name: str, program: object, dds: object) -> None:
        """Note how the step ends."""
        self.ends.append((name, self.told[name]))


class Dice:
    """Writes a job, and works out at the same time which steps run."""

    def __init__(self, seed: int) -> None:
        self.r = random.Random(seed)
        self.jcl = ["//T JOB 1"]
        self.names: list[str] = []
        self.told: dict[str, int | None] = {}
        self.ran: dict[str, int | None] = {}  # in the order of the job

    def codes(self, step: str) -> list[int]:
        """The return codes that a test sees."""
        return [c for n, c in self.ran.items() if c is not None and (not step or n == step)]

    def cond(self) -> tuple[str, bool]:
        """The text of COND, and whether it lets the step run."""
        abended = None in self.ran.values()
        if not self.names or self.r.random() < 0.4:
            return "", not abended
        parts, bypassed = [], False
        for _ in range(self.r.randint(1, 2)):
            n, op, step = self.r.choice((0, 4, 8)), self.r.choice(sorted(OPS)), self.r.choice(["", *self.names])
            parts.append(f"({n},{op}{',' + step if step else ''})")
            bypassed |= any(OPS[op](n, c) for c in self.codes(step))
        way = self.r.choice(["", "", "EVEN", "ONLY"])
        return f",COND=({','.join([*parts, *[way] * bool(way)])})", not bypassed and {"": not abended, "EVEN": True, "ONLY": abended}[way]

    def step(self, reached: bool, free: bool) -> None:
        """One step. `free`: an IF around it tests ABEND."""
        name = f"S{len(self.names)}"
        text, runs = self.cond()
        if free and ("EVEN" not in text and "ONLY" not in text):  # only the return codes still count
            held = None in self.ran.values()
            aside = dict(self.ran)
            self.ran = {k: v for k, v in self.ran.items() if v is not None}
            runs = runs if not held else self.passes(text)
            self.ran = aside
        self.jcl.append(f"//{name} EXEC PGM=X{text}")
        self.names.append(name)
        self.told[name] = self.r.choice((0, 0, 4, 8, None))
        if reached and runs:
            self.ran[name] = self.told[name]

    def passes(self, text: str) -> bool:
        """COND without EVEN or ONLY, read again from its text."""
        tests = [t.strip("()").split(",") for t in text.removeprefix(",COND=").split("),(")] if text else []
        return not any(OPS[t[1]](int(t[0]), c) for t in tests for c in self.codes(t[2] if len(t) > 2 else ""))

    def test(self) -> tuple[str, bool, bool]:
        """An expression, its value, and whether it speaks of ABEND."""
        step = self.r.choice(["", *self.names])
        kind = self.r.choice(["rc", "rc", "abend", "run", "not", "and"])
        if kind == "rc":
            op, n = self.r.choice(sorted(OPS)), self.r.choice((0, 4, 8))
            seen = self.codes(step) if step else [max(self.codes(""))] if self.codes("") else []
            return f"{step}.RC {op} {n}".strip("."), any(OPS[op](c, n) for c in seen), False
        if kind == "run":
            step = step or self.names[0]
            return f"{step}.RUN", step in self.ran, False
        if kind == "abend":
            return f"{step}.ABEND".strip("."), any(c is None and (not step or n == step) for n, c in self.ran.items()), True
        a, va, fa = self.test()
        if kind == "not":
            return f"NOT ({a})", not va, fa
        b, vb, fb = self.test()
        return (f"({a}) AND ({b})", va and vb, fa or fb) if self.r.random() < 0.5 else (f"({a}) OR ({b})", va or vb, fa or fb)

    def block(self, depth: int, reached: bool, free: bool) -> None:
        """Some steps, some of them inside an IF."""
        for _ in range(self.r.randint(1, 3)):
            if depth < 3 and self.names and self.r.random() < 0.4:
                text, value, speaks = next(t for t in iter(self.test, None) if len(t[0]) < 60)  # to fit on one line
                self.jcl.append(f"// IF {text} THEN")
                self.block(depth + 1, reached and value, free or speaks)
                self.jcl.append("// ELSE")
                self.block(depth + 1, reached and not value, free or speaks)
                self.jcl.append("// ENDIF")
            else:
                self.step(reached, free)


@pytest.mark.parametrize("lot", range(4))
def test_random_jobs(tmp_path: Path, lot: int) -> None:
    """A thousand jobs, with COND, EVEN, ONLY, IF, ELSE and abends."""
    file = tmp_path / "T.jcl"
    for seed in range(lot * 250, lot * 250 + 250):
        # GIVEN a job, and the steps that must run
        dice = Dice(seed)
        dice.block(0, True, False)
        file.write_text("\n".join(dice.jcl) + "\n", encoding="ascii")
        job, issues = reader.read(file, [], {}, [])
        assert job, (dice.jcl, issues)
        # WHEN the conditions of its script are run
        script = script_writer.Writer(job).text("T", False)
        names: dict = {}
        exec(compile(script[: script.index("if __name__")], "job.py", "exec"), names)
        played = Played(dice.told)
        names["main"](played)
        # THEN the same steps run
        assert played.ends == list(dice.ran.items()), "\n".join(dice.jcl)

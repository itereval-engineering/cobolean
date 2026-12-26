"""CardDemo's own JCL must keep giving, file by file, what its COBOL gave under GnuCOBOL."""

import json
import sys
from pathlib import Path

#: every translated program sees the clock of the reference run
FROZEN = "import time\nmoment = time.strptime('2022-07-05 09:26:53', '%Y-%m-%d %H:%M:%S')\ntime.localtime = lambda *_: moment\n"


def test_the_jobs_of_the_bank_give_the_files_of_the_cobol(root: Path, tmp_path: Path) -> None:
    """expected-jcl.json holds fingerprints of GnuCOBOL's own results, never of a translation."""
    bank = root / "examples" / "bank"
    sys.path.insert(0, str(bank))
    try:
        import run_jcl
    finally:
        sys.path.remove(str(bank))
    # GIVEN the jobs as AWS publishes them, translated
    for job in sorted(set(run_jcl.LOADS + run_jcl.NIGHT)):
        done = run_jcl.translate(job, tmp_path)
        assert done.returncode == 0, done.stderr
    (tmp_path / "clock").mkdir()
    (tmp_path / "clock" / "sitecustomize.py").write_text(FROZEN, encoding="ascii")
    # WHEN the night runs
    found = run_jcl.run(tmp_path, {"PYTHONPATH": str(tmp_path / "clock"), "TZ": "UTC"})
    # THEN every return code and file is the same
    assert run_jcl.fingerprints(found) == json.loads((bank / "expected-jcl.json").read_text(encoding="utf-8"))

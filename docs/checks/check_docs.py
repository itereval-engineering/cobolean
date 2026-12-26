"""Runs the commands of the documentation on a fresh copy of the repository, and compares what they print.

    python3 check_docs.py REPOSITORY [--work FOLDER] [--page NAME.md ...]

In a page, a ```sh block is run; the ```text block that follows it is the exact output expected. A block after a
`<!-- not run: reason -->` comment is skipped, and the reason is printed. Each page has its own copy of the repository,
its own home folder and its own virtual environment, so pages do not help each other. Lean, a JDK and cargo must be in
the PATH. Links between pages are checked too."""

import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

BLOCK = re.compile(r"(<!-- not run: (?P<why>.*?) -->\n)?```(?P<kind>sh|text)\n(?P<body>.*?)```", re.S)
INSTALL = "python3 -m venv .venv && . .venv/bin/activate && pip install --quiet ."
WARM = "cobolean docs/examples/PAYROLL.cbl -o /tmp/unused-$$ --prove && rm -r /tmp/unused-$$"
WARM_JOB = "cobolean-job docs/examples/job/PAYDAY.jcl -o /tmp/unused-$$ --prove && rm -r /tmp/unused-$$"
IGNORED = shutil.ignore_patterns(".venv", ".lake", "build", "target", "__pycache__", "*.egg-info", "out", ".git")


def broken_links(file: Path) -> list[str]:
    """Links to other files; a missing heading is not detected."""
    links = re.findall(r"\]\((?!https?:|#)([^)#]+)", file.read_text(encoding="utf-8"))
    return [f"{file.name}: broken link {x}" for x in links if not (file.parent / x).exists()]


def page(repo: Path, work: Path, name: str) -> list[str]:
    text = (repo / "docs" / name).read_text(encoding="utf-8")
    problems = broken_links(repo / "docs" / name)
    blocks = list(BLOCK.finditer(text))
    if not blocks:
        return problems
    copy, home = work / Path(name).stem / "repo", work / Path(name).stem / "home"
    shutil.copytree(repo, copy, ignore=IGNORED)
    home.mkdir()
    env = {k: v for k, v in os.environ.items() if k not in ("JAVA_TOOL_OPTIONS", "_JAVA_OPTIONS", "VIRTUAL_ENV", "XDG_CACHE_HOME")}
    env |= {
        "PYTHONUNBUFFERED": "1",
        "PIP_DISABLE_PIP_VERSION_CHECK": "1",
        "CARGO_HOME": env.get("CARGO_HOME", str(Path.home() / ".cargo")),
        "RUSTUP_HOME": env.get("RUSTUP_HOME", str(Path.home() / ".rustup")),
        "HOME": str(home),
    }
    shell = subprocess.Popen(["bash"], cwd=copy, env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)

    def run(command: str) -> tuple[str, int]:
        shell.stdin.write(command + "\nprintf '\\n@@end %s\\n' $?\n")
        shell.stdin.flush()
        out = []
        for line in shell.stdout:
            if m := re.match(r"@@end (\d+)", line):
                return "".join(out)[:-1], int(m[1])
            out.append(line)
        return "".join(out), -1

    if name != "installation.md":
        run(INSTALL)
        if name in ("first-program.md", "what-is-proved.md"):  # the message of the first proof belongs to installation.md
            run(WARM)
        if name == "jcl.md":
            run(WARM_JOB)
    for i, b in enumerate(blocks):
        if b["kind"] == "text":
            continue
        where = f"{name}:{text[: b.start()].count(chr(10)) + 1}"
        if b["why"]:
            print(f"skipped  {where}: {b['why']}")
            continue
        out, code = run(b["body"].rstrip("\n"))
        expected = blocks[i + 1]["body"] if i + 1 < len(blocks) and blocks[i + 1]["kind"] == "text" else None
        if code:
            problems.append(f"{where}: exit code {code}\n{out}")
        elif expected is not None and out != expected:
            problems.append(f"{where}: expected\n{expected}--- but got\n{out}")
        else:
            print(f"ok       {where}")
    if name == "ibm-mode.md":  # the commands that need a compiler, with the values that the model expects
        out, code = run(
            "python3 ibm-kit/compare.py ibm-kit/expected/COMPAT.txt --system zos -o report && "
            "cobolean docs/examples/PAYROLL.cbl --ibm COMPAT --profile report.json -o out/profile"
        )
        print("ok       ibm-mode.md: --profile") if not code else problems.append(f"ibm-mode.md: --profile: {out}")
    shell.stdin.close()
    shell.wait()
    return problems


def main() -> int:
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("repository", type=Path)
    a.add_argument("--work", type=Path)
    a.add_argument("--page", action="append", help="check only this page; can be repeated")
    o = a.parse_args()
    work = o.work or Path(tempfile.mkdtemp(prefix="docs-"))
    pages = o.page or sorted(p.name for p in (o.repository / "docs").glob("*.md"))
    with ThreadPoolExecutor(4) as x:
        problems = [p for r in x.map(lambda n: page(o.repository.resolve(), work.resolve(), n), pages) for p in r]
    for file in (o.repository / "README.md", *sorted((o.repository / "docs" / "internals").glob("*.md"))):
        problems += broken_links(file)
    print("\n".join(problems))
    print(f"{len(pages)} pages, {len(problems)} problem(s)")
    return bool(problems)


if __name__ == "__main__":
    sys.exit(main())

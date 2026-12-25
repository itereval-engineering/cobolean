"""One request to the translator: JSON on standard input, JSON lines on standard output.

    python -m cobolean.web.worker < request.json

A process of its own means that a program that crashes or blocks the translator cannot harm the server."""

import hashlib
import json
import os
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

from cobolean import proving
from cobolean.experimental import notices
from cobolean.source import Unsupported
from cobolean.targets import TargetError
from cobolean.web.reading import NotTranslated, Reading

Send = Callable[[dict[str, Any]], None]
MEMORY = 6 * 1024**3
#: what is running -> the stage shown to the user
STAGES = {
    ("lake", "build"): "model",
    ("lake", "env"): "check",
    ("cargo", "build", "--release", "--quiet", "--locked"): "reader",
    ("cargo", "build"): "compile",
    ("javac",): "compile",
    ("java",): "read",
}


def limit_memory() -> None:
    """A huge program must not take the whole machine. Only for the translator: Lean and Java reserve far more than they use."""
    try:
        import resource

        resource.setrlimit(resource.RLIMIT_DATA, (MEMORY, MEMORY))
    except (ImportError, ValueError, OSError):
        pass


def announce_stages(send: Send) -> None:
    """A proof can take minutes: say which step is running."""
    original = subprocess.run

    def run(command: Any, *args: Any, **kwargs: Any) -> Any:
        stage = next((name for start, name in STAGES.items() if tuple(command[: len(start)]) == start), "")
        if stage:
            send({"stage": stage})
        return original(command, *args, **kwargs)

    subprocess.run = run  # ty: ignore[invalid-assignment]


def fingerprint(text: str) -> str:
    """A proof is only shown next to the exact text it is about."""
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def refusal(issue: Unsupported) -> dict[str, Any]:
    """The translator's own reason, in pieces."""
    return {"tag": issue.tag, "detail": str(issue).split(issue.tag, 1)[-1].removeprefix(": "), "line": issue.line}


def data_files(program: Any) -> list[dict[str, Any]]:
    """The user has to provide the files that the program reads."""
    found = []
    for file in (f for f in program.files.values() if f.get("used")):
        name, by_field = (file["assign"] or ("", ""))[1], bool(file.get("to"))
        found.append(
            {"name": file["cob"], "path": "" if by_field else name, "field": name if by_field else "", "organization": file["org"], "record": file["rec"].size}
        )
    return found


def translate(request: dict[str, Any]) -> dict[str, Any]:
    """Translate one program, or say why not."""
    reading = Reading(request)
    program, refused = reading.load()
    if refused or program is None:
        result = {"status": "refused", "refusals": [refusal(x) for x in refused]}
    else:
        try:
            text, lines = reading.translate(program)
            result = {
                "status": "translated",
                "text": text,
                "lines": lines,
                "name": reading.file_name(program),
                "sha256": fingerprint(text),
                "covers": reading.covers(text),
                "paragraphs": len(program.paras),
                "statements": program.stmts,
                "fields": len(program.all),
                "data_files": data_files(program),
                "missing_programs": sorted(program.external),
                "outside": reading.outside(text),
                "notices": notices(program, reading.language),
            }
        except NotTranslated as error:
            result = {"status": "refused", "refusals": [{"tag": f"target {request['target']}", "detail": str(error), "line": 0}]}
    return {**result, "sources": [str(p) for p in reading.files], "read": list(dict.fromkeys(str(p) for p in reading.read))}


def prove(request: dict[str, Any]) -> dict[str, Any]:
    """Translate one program again and have Lean check it."""
    reading = Reading(request)
    program, refused = reading.load()
    if refused or program is None:
        return {"status": "refused"}
    target = reading.target(program, Path(request["output"]))
    try:
        target.write()
    except TargetError as error:
        return {"status": "failed", "reason": str(error)}
    text = reading.written(target)
    about = {"sha256": fingerprint(text), "covers": reading.covers(text)}
    try:
        target.lean_file.write_text(proving.statement(program, target.read_back(), target.proof, target.side), encoding="utf-8", newline="\n")
        proving.check(target.lean_file, target.proof)
    except proving.ProofError as error:
        print(error, file=sys.stderr)
        return {"status": "rejected", **about}
    theorem = target.lean_file.read_text(encoding="utf-8").strip().split("\n")[-4:]
    return {"status": "proved", **about, "proof": target.lean_file.name, "theorem": "\n".join(theorem)}


def survey(request: dict[str, Any], send: Send) -> dict[str, Any]:
    """Say for each program whether it can be translated."""
    for item in request["programs"]:
        send({"program": item["id"], **alone({**request, "op": "translate", "target": "python", "source": item["source"], "shown": item["source"]})})
    return {"status": "done"}


def alone(request: dict[str, Any]) -> dict[str, Any]:
    """One program of a survey, in a new process: one that blocks or crashes must not stop the others."""
    command = [sys.executable, "-m", "cobolean.web.worker"]
    try:
        done = subprocess.run(command, input=json.dumps(request), capture_output=True, text=True, encoding="utf-8", timeout=request["seconds"])
        result = json.loads(done.stdout.strip().split("\n")[-1])
    except subprocess.TimeoutExpired:
        return {"status": "error", "reason": "timeout"}
    except (ValueError, IndexError):
        return {"status": "error", "reason": "crash"}
    return {k: v for k, v in result.items() if k in ("status", "refusals", "statements", "paragraphs", "outside")}


def main() -> None:
    """Keep the real standard output for the answer: the translator prints on it too."""
    channel = os.fdopen(os.dup(1), "w", encoding="utf-8")
    os.dup2(2, 1)

    def send(message: dict[str, Any]) -> None:
        channel.write(json.dumps(message) + "\n")
        channel.flush()

    request = json.load(sys.stdin)
    if request["op"] == "translate":
        limit_memory()
        send(translate(request))
    elif request["op"] == "prove":
        announce_stages(send)
        send(prove(request))
    else:
        send(survey(request, send))


if __name__ == "__main__":
    main()

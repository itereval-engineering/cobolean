"""Says which programs of a folder can be translated, and what blocks the others."""

import os
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import TYPE_CHECKING, Any

from cobolean.web.jobs import Job
from cobolean.web.reasons import explain

if TYPE_CHECKING:
    from cobolean.web.service import Service

SECONDS_EACH = 60
WORKERS = 4


def survey(service: "Service", collection: str, options: dict[str, Any], job: Job) -> dict[str, Any]:
    """One row for each program, as soon as it is known."""
    root = service.workspace.roots()[collection]
    programs = [{"id": str(p["id"]), "source": str(root / str(p["path"]))} for p in service.workspace.programs(collection)]
    roots = [str(r) for r in service.workspace.allowed(collection)]
    job.stage = f"{len(programs)}"

    def heard(message: dict[str, Any]) -> None:
        if "program" in message:
            job.rows.append(row(message))

    def share(part: list[dict[str, str]]) -> None:
        if part:
            request = {"op": "survey", "programs": part, "options": options, "roots": roots, "seconds": SECONDS_EACH}
            job.ask(request, SECONDS_EACH * len(part) + 60, heard)

    workers = max(1, min(WORKERS, (os.cpu_count() or 2) - 1))
    with ThreadPoolExecutor(workers) as pool:
        for done in [pool.submit(share, programs[i::workers]) for i in range(workers)]:
            done.result()
    return {"programs": len(programs), "folder": str(Path(root).name)}


def row(message: dict[str, Any]) -> dict[str, Any]:
    """The line of the table."""
    result = {"id": message["program"], "status": message["status"], "statements": message.get("statements", 0), "outside": message.get("outside", [])}
    if message["status"] == "refused":
        causes = explain(message["refusals"])["causes"]
        result["causes"] = [{"title": c["title"], "family": c["family"], "line": next((p["line"] for p in c["places"] if not p["file"]), 0)} for c in causes]
    elif message["status"] == "error":
        title = "Analysis took too long" if message["reason"] == "timeout" else "Analysis failed"
        result["causes"] = [{"title": title, "family": title, "line": 0}]
    return result

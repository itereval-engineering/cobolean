"""Packs a translation with all it needs to run."""

import io
import re
import zipfile
from pathlib import Path
from typing import TYPE_CHECKING, Any

from cobolean import paths
from cobolean.targets import rust_library, rust_manifest
from cobolean.web.jobs import Job, Stopped
from cobolean.web.workspace import NotAllowed

if TYPE_CHECKING:
    from cobolean.web.service import Asked, Service

SECONDS = 90
RUN = {
    "python": "Run it with: python3 {name}",
    "java": "Compile it with: javac -d classes {name}\nRun it with: java -cp classes {stem}",
    "rust": "Run it with: cargo run --release",
}
NOTE = """{source} translated to {language} by Cobolean

{run}

{proof}
{notices}
What this means
- Lean compares two models: one of COBOL, one of {language}. The COBOL reader and the runtime library are tested, not proved.
- Nothing here was checked on a mainframe.
- Compare both programs on your own data before you rely on this translation.
- If you edit {name}, the proof no longer covers it.

SHA-256 of {name}
{sha256}
"""


def library(target: str, text: str) -> dict[str, Path]:
    """Name in the archive -> file."""
    if target == "java":
        return {f"cobol/{f.name}": f for f in sorted((paths.JAVA_RUNTIME / "cobol").glob("*.java"))}
    if target == "rust":
        return rust_library()
    names = ["cobolrt.py"]
    names += ["terminal.py"] if 'exchange("SCREEN ' in text else []
    names += ["region.py", "answers.py"] if re.search(r'exchange\((?!"SCREEN |"FILE DETAILS")', text) else []
    return {name: paths.PYTHON_RUNTIME / name for name in names}


def proof_of(service: "Service", identifier: str, covers: str) -> Path | None:
    """The proof, only if it is about this very text and the sources it comes from."""
    job = service.jobs.all.get(identifier)
    result = job.result if job else None
    if not result or result.get("status") != "proved" or result["covers"] != covers:
        return None
    return service.results / identifier / result["proof"]


def build(service: "Service", asked: "Asked", proof: str, covers: str) -> tuple[str, bytes]:
    """The name of the archive and its content."""
    folder = service.results / "export"
    folder.mkdir(exist_ok=True)
    try:
        result, _ = Job("export", "export").ask(service.request(asked, "translate", folder), SECONDS)
    except Stopped as error:
        raise NotAllowed(str(error)) from error
    if result["status"] != "translated":
        raise NotAllowed("The program is refused: there is nothing to download.")
    if covers and covers != result["covers"]:
        raise NotAllowed("A copybook or a called program changed on the disk. The translation was made again: look at it, then download it.")
    return f"{Path(result['name']).stem}-{asked.target}.zip", pack(asked, result, proof_of(service, proof, result["covers"]))


def pack(asked: "Asked", result: dict[str, Any], proof: Path | None) -> bytes:
    """The archive."""
    name, target = result["name"], asked.target
    stem = Path(name).stem
    language = target.capitalize()
    said = f"Proved: Lean accepted this translation. The proof is in {proof.name}." if proof else "Not proved: this translation was downloaded without a proof."
    note = NOTE.format(
        source=asked.source.name,
        language=language,
        run=RUN[target].format(name=name, stem=stem),
        proof=said,
        notices="".join(f"{n}\n" for n in result["notices"]),
        name=name,
        sha256=result["sha256"],
    )
    data = io.BytesIO()
    with zipfile.ZipFile(data, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr(f"{stem}/" + ("src/main.rs" if target == "rust" else name), result["text"])
        if target == "rust":
            archive.writestr(f"{stem}/Cargo.toml", rust_manifest(stem))
        archive.writestr(f"{stem}/READ-ME.txt", note)
        for place, file in library(target, result["text"]).items():
            archive.write(file, f"{stem}/{place}")
        if proof:
            archive.write(proof, f"{stem}/{proof.name}")
    return data.getvalue()

"""What the interface can do. The HTTP layer only carries these calls."""

import tempfile
import threading
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from cobolean.web import export, running, surveying
from cobolean.web.jobs import Job, Jobs, Stopped
from cobolean.web.reasons import explain
from cobolean.web.toolchain import LABELS
from cobolean.web.workspace import NotAllowed, Workspace, decode

TRANSLATE_SECONDS = 90
PROVE_SECONDS = 3600
DIALECTS = {"gnucobol": None, "ibm-compat": "COMPAT", "ibm-extend": "EXTEND"}
FORMATS = {"auto": None, "free": True, "fixed": False}
QUOTES = {"", "double", "single"}


@dataclass
class Asked:
    """A checked request about one program."""

    source: Path
    collection: str
    text: str | None
    target: str
    options: dict[str, Any]


class Service:
    """One session of the interface."""

    def __init__(self, workspace: Workspace):
        self.workspace = workspace
        self.jobs = Jobs()
        self.results = Path(workspace.scratch.name) / "results"
        self.results.mkdir()
        self.translating: Job | None = None
        self.proving = threading.Lock()

    def options(self, body: dict[str, Any], collection: str) -> dict[str, Any]:
        """The translator's options, from those of the page. Anything unknown is refused."""
        given = body.get("options") or {}
        dialect, form, quote = given.get("dialect", "gnucobol"), given.get("format", "auto"), given.get("quote", "")
        if dialect not in DIALECTS or form not in FORMATS or quote not in QUOTES:
            raise NotAllowed("Unknown setting.")
        skipped = set(given.get("skipped_copy_folders") or [])
        folders = [f for f in self.workspace.copybooks(collection) if f not in skipped]
        return {"ibm": DIALECTS[dialect], "free": FORMATS[form], "quote": quote, "copy_folders": folders}

    def read(self, body: dict[str, Any]) -> Asked:
        """Check a request."""
        identifier, target = str(body.get("file", "")), body.get("target", "python")
        if target not in LABELS:
            raise NotAllowed("Unknown language.")
        text = body.get("text")
        if text is not None and not isinstance(text, str):
            raise NotAllowed("Unknown text.")
        collection = identifier.partition("/")[0]
        return Asked(self.workspace.path(identifier), collection, text, target, self.options(body, collection))

    def request(self, asked: Asked, operation: str, folder: Path) -> dict[str, Any]:
        """The message for the translator. The text on screen goes in a file of its own: the original stays as it is."""
        shown = asked.source
        if asked.text is not None:
            shown = folder / "shown.cbl"
            encoding = decode(asked.source.read_bytes())[1]
            try:
                shown.write_bytes(asked.text.encode(encoding))
            except UnicodeEncodeError as error:
                raise NotAllowed(f"This file is in {encoding}, which has no character {asked.text[error.start]!r}.") from error
        roots = [str(r) for r in self.workspace.allowed(asked.collection)]
        return {"op": operation, "target": asked.target, "source": str(asked.source), "shown": str(shown), "options": asked.options, "roots": roots}

    def translate(self, body: dict[str, Any]) -> dict[str, Any]:
        """Translate the text on screen. A newer request stops an older one."""
        asked = self.read(body)
        job = Job("translate", "translate")
        before, self.translating = self.translating, job
        if before:
            before.stop()
        with tempfile.TemporaryDirectory(dir=self.results) as folder:
            try:
                result, _ = job.ask(self.request(asked, "translate", Path(folder)), TRANSLATE_SECONDS)
            except Stopped as error:
                return {"status": "replaced" if job.stopped else "error", "reason": str(error)}
        if result["status"] == "refused":
            result |= explain(result.pop("refusals"))
        return self.present(result, asked)

    def present(self, result: dict[str, Any], asked: Asked) -> dict[str, Any]:
        """Shorten paths for the screen, and point out copybooks with the same name."""
        root = self.workspace.roots()[asked.collection]
        result["copybooks"] = [self.short(p, root) for p in result.pop("read", []) if p not in result["sources"]]
        used = {Path(p).name.lower() for p in result["copybooks"]}
        names: dict[str, list[str]] = {}
        for folder in asked.options["copy_folders"]:
            for file in self.workspace.copybooks(asked.collection).get(folder, []) if used else []:
                names.setdefault(file.name.lower(), []).append(self.short(str(file), root))
        result["same_name"] = {n: files for n, files in names.items() if n in used and len(files) > 1}
        result["sources"] = [self.short(p, root) for p in result["sources"]]
        return result

    @staticmethod
    def short(path: str, root: Path) -> str:
        """A path relative to the opened folder, if it is inside."""
        place = Path(path)
        return place.relative_to(root).as_posix() if place.is_relative_to(root) else path

    def prove(self, body: dict[str, Any]) -> dict[str, Any]:
        """Have Lean check the translation of the text on screen. One at a time: proofs share the compiled models."""
        asked = self.read(body)

        def work(job: Job) -> dict[str, Any]:
            folder = self.results / job.id
            folder.mkdir()
            job.stage = "prepare"
            request = {**self.request(asked, "prove", folder), "output": str(folder)}

            def heard(message: dict[str, Any]) -> None:
                job.stage = message.get("stage", job.stage)

            job.stage = "queue"
            with self.proving:
                result, details = job.ask(request, PROVE_SECONDS, heard)
            return {**result, "details": details}

        return self.jobs.start("prove", work).view()

    def run(self, body: dict[str, Any]) -> dict[str, Any]:
        """Run the Python translation, because the user asked for it."""
        asked, typed = self.read({**body, "target": "python"}), str(body.get("stdin", ""))
        return self.jobs.start("run", lambda job: running.run(self, asked, typed, job)).view()

    def survey(self, body: dict[str, Any]) -> dict[str, Any]:
        """Check every program of a collection."""
        collection = str(body.get("collection", ""))
        options = self.options(body, collection)
        return self.jobs.start("survey", lambda job: surveying.survey(self, collection, options, job)).view()

    def export(self, body: dict[str, Any]) -> tuple[str, bytes]:
        """A zip with the translation, its library, and its proof if there is one."""
        return export.build(self, self.read(body), str(body.get("proof", "")), str(body.get("covers", "")))

    def close(self) -> None:
        """Stop the work and delete the session's files."""
        self.jobs.close()
        self.workspace.close()

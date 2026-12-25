"""Work that takes time: it runs in the background, reports its progress, and can be stopped."""

import contextlib
import itertools
import json
import os
import signal
import subprocess
import sys
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

#: the worker is a module: it starts from the folder that holds the package
HOME = Path(__file__).resolve().parents[2]
WORKER = [sys.executable, "-m", "cobolean.web.worker"]
#: ended jobs that the page can still ask about: a proof stays available for the download
KEPT = 5000
DETAILS = 20_000


class Stopped(Exception):
    """The user asked to stop, or the time is over."""


def environment() -> dict[str, str]:
    """Rust compiles the runtime library once for the whole session, not once per proof."""
    cache = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache")) / "cobolean" / "web-rust"
    return {"CARGO_TARGET_DIR": str(cache), **os.environ, "PYTHONIOENCODING": "utf-8"}


def kill(process: subprocess.Popen) -> None:
    """Stop a process and those it started."""
    with contextlib.suppress(ProcessLookupError, PermissionError):
        if os.name == "posix":
            os.killpg(process.pid, signal.SIGKILL)
        else:  # Windows: killing the parent alone would leave Lean or Java at work
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(process.pid)], check=False, capture_output=True)
            process.kill()


@dataclass
class Job:
    """One piece of work."""

    id: str
    kind: str
    started: float = field(default_factory=time.time)
    ended: float = 0
    stage: str = "waiting"
    result: dict[str, Any] | None = None
    error: str = ""
    rows: list[dict[str, Any]] = field(default_factory=list)
    processes: set[subprocess.Popen] = field(default_factory=set)
    stopped: bool = False

    def view(self, since: int = 0) -> dict[str, Any]:
        """What the page shows. `since`: the rows it already has."""
        seconds = (self.ended or time.time()) - self.started
        state = "failed" if self.error else "done" if self.ended else "running"
        return {
            "id": self.id,
            "kind": self.kind,
            "state": state,
            "stage": self.stage,
            "seconds": round(seconds, 1),
            "result": self.result,
            "error": self.error,
            "rows": self.rows[since:],
            "count": len(self.rows),
        }

    def stop(self) -> None:
        """Stop the work now."""
        self.stopped = True
        for process in list(self.processes):
            kill(process)

    def start_process(self, command: list[str], **options: Any) -> subprocess.Popen:
        """Start a process that `stop` can reach."""
        process = subprocess.Popen(command, start_new_session=os.name == "posix", **options)
        self.processes.add(process)
        if self.stopped:
            kill(process)
        return process

    def ask(self, request: dict[str, Any], seconds: float, heard: Callable[[dict[str, Any]], None] | None = None) -> tuple[dict[str, Any], str]:
        """Send a request to the translator. Returns its last message, and what it printed besides."""
        pipe = subprocess.PIPE
        process = self.start_process(WORKER, cwd=HOME, stdin=pipe, stdout=pipe, stderr=pipe, text=True, encoding="utf-8", env=environment())
        timer = threading.Timer(seconds, kill, [process])
        printed: list[str] = []
        listener = threading.Thread(target=lambda: printed.extend(process.stderr or ()), daemon=True)
        timer.start()
        listener.start()
        last: dict[str, Any] = {}
        try:
            with contextlib.suppress(BrokenPipeError), process.stdin:  # ty: ignore[invalid-context-manager]
                process.stdin.write(json.dumps(request))  # ty: ignore[missing-union-attribute]
            for line in process.stdout or ():
                last = json.loads(line)
                if heard:
                    heard(last)
            process.wait()
            listener.join(5)
        finally:
            late = not timer.is_alive()
            timer.cancel()
            self.processes.discard(process)
        details = "".join(printed)[-DETAILS:]
        if self.stopped:
            raise Stopped("Stopped.")
        if process.returncode:
            reason = f"Nothing after {seconds:.0f} seconds: stopped." if late else "The translator stopped unexpectedly."
            raise Stopped(f"{reason}\n{details}".strip())
        return last, details


class Jobs:
    """The jobs of a session."""

    def __init__(self) -> None:
        self.numbers = itertools.count(1)
        self.all: dict[str, Job] = {}
        self.lock = threading.Lock()

    def start(self, kind: str, work: Callable[[Job], dict[str, Any]]) -> Job:
        """Run `work` in the background."""
        job = Job(f"{kind}-{next(self.numbers)}", kind)
        with self.lock:
            self.all[job.id] = job
            for old in [j for j in self.all.values() if j.ended][:-KEPT]:
                del self.all[old.id]
        threading.Thread(target=self.follow, args=(job, work), daemon=True).start()
        return job

    @staticmethod
    def follow(job: Job, work: Callable[[Job], dict[str, Any]]) -> None:
        """Any failure must reach the page: a silent one would look like endless work."""
        try:
            job.result = work(job)
        except Stopped as error:
            job.error = str(error)
        except Exception as error:
            job.error = f"{type(error).__name__}: {error}"
        finally:
            job.ended = time.time()

    def close(self) -> None:
        """Stop everything."""
        for job in list(self.all.values()):
            if not job.ended:
                job.stop()

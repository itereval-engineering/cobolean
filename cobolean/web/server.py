"""The HTTP layer: this computer only, and only the browser that was given the key."""

import base64
import binascii
import hmac
import json
import mimetypes
import secrets
import threading
from collections.abc import Callable
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, unquote, urlsplit

from cobolean.web import bank
from cobolean.web.service import Service
from cobolean.web.toolchain import languages
from cobolean.web.workspace import NotAllowed

STATIC = Path(__file__).resolve().parent / "static"
ADDRESS = "127.0.0.1"
KEY_HEADER = "X-Cobolean-Key"
MAX_BODY = 64 * 1024 * 1024
POLICY = "default-src 'none'; script-src 'self'; style-src 'self'; font-src 'self'; img-src 'self' data:; connect-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'"
HEADERS = {
    "Content-Security-Policy": POLICY,
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
    "Cross-Origin-Opener-Policy": "same-origin",
    "Cross-Origin-Resource-Policy": "same-origin",
    "Cache-Control": "no-store",
}
LOCKED = "Open the full address printed in the terminal: it holds the key of this session."


class Server(ThreadingHTTPServer):
    """One session."""

    daemon_threads = True

    def __init__(self, port: int, service: Service):
        self.service = service
        self.key = secrets.token_urlsafe(24)
        self.once = secrets.token_urlsafe(24)
        self.lock = threading.Lock()
        self.files = {f"/{p.relative_to(STATIC).as_posix()}": p for p in STATIC.rglob("*") if p.is_file()}
        super().__init__((ADDRESS, port), Handler)
        self.port = self.server_address[1]
        self.hosts = {f"{name}:{self.port}" for name in (ADDRESS, "localhost")}

    @property
    def url(self) -> str:
        """The address to print. The browser keeps what follows # to itself."""
        return f"http://{ADDRESS}:{self.port}/#key={self.key}"

    @property
    def first_url(self) -> str:
        """The address for the browser's command line, which other accounts of this computer can see: it works once."""
        return f"http://{ADDRESS}:{self.port}/#once={self.once}"

    def enter(self, code: str) -> str:
        """The key, against the code that works once."""
        with self.lock:
            good, self.once = hmac.compare_digest(code.encode(), self.once.encode()), secrets.token_urlsafe(24)
        if not good:
            raise NotAllowed(LOCKED)
        return self.key


class Handler(BaseHTTPRequestHandler):
    """Answers the page. Every answer goes through `from_here` first, and everything about programs through `has_key`."""

    server: Server  # ty: ignore[incompatible-mutable-override]
    protocol_version = "HTTP/1.1"
    server_version = "Cobolean"
    sys_version = ""

    def log_message(self, format: str, *args: Any) -> None:
        """Stay quiet: the address holds the key."""

    def from_here(self) -> bool:
        """A page from elsewhere must not reach this server, even through a name that points to this computer."""
        origin = self.headers.get("Origin")
        if self.headers.get("Host") not in self.server.hosts or origin and urlsplit(origin).netloc not in self.server.hosts:
            self.fail(403, "This address is not allowed.")
            return False
        return True

    def has_key(self) -> bool:
        """The key is in a header, not in a cookie: a browser sends cookies to every server of this computer."""
        if hmac.compare_digest(self.headers.get(KEY_HEADER, "").encode(), self.server.key.encode()):
            return True
        self.fail(403, LOCKED)
        return False

    def send(self, status: int, kind: str, data: bytes, extra: dict[str, str] | None = None) -> None:
        """Send a whole answer."""
        self.send_response(status)
        for name, value in {**HEADERS, "Content-Type": kind, "Content-Length": str(len(data)), **(extra or {})}.items():
            self.send_header(name, value)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(data)

    def reply(self, value: Any, status: int = 200) -> None:
        """Send JSON."""
        self.send(status, "application/json", json.dumps(value).encode())

    def fail(self, status: int, reason: str) -> None:
        """Send an error. The rest of a request that was not read would be taken for the next one, so the connection ends."""
        self.close_connection = True
        self.reply({"error": reason}, status)

    def do_GET(self) -> None:
        """Pages, files and states."""
        address = urlsplit(self.path)
        if not self.from_here():
            return
        path = unquote(address.path)
        if path.startswith("/api/"):
            if self.has_key():
                self.guarded(lambda: self.get(path, parse_qs(address.query)))
            return
        file = self.server.files.get("/index.html" if path == "/" else path)
        if file is None:
            self.fail(404, "Not found.")
            return
        kind = {".js": "text/javascript", ".woff2": "font/woff2"}.get(file.suffix) or mimetypes.guess_type(file.name)[0] or "application/octet-stream"
        self.send(200, kind + ("; charset=utf-8" if kind.startswith("text/") else ""), file.read_bytes())

    def do_POST(self) -> None:
        """Actions. The browser sends this content type to another site only after asking, and this server never agrees."""
        path = urlsplit(self.path).path
        if not self.from_here() or path != "/api/enter" and not self.has_key():
            return
        length = self.headers.get("Content-Length", "")
        if self.headers.get("Content-Type") != "application/json" or not length.isdigit():
            self.fail(415, "Send JSON.")
            return
        if int(length) > MAX_BODY:
            self.fail(413, "These files are too large.")
            return
        data = self.rfile.read(int(length))
        self.guarded(lambda: self.post(path, json.loads(data)))

    def guarded(self, answer: Callable[[], None]) -> None:
        """Turn failures into messages for the page."""
        try:
            answer()
        except NotAllowed as error:
            self.reply({"error": str(error)}, 400)
        except (BrokenPipeError, ConnectionResetError):
            self.close_connection = True
        except (ValueError, TypeError, KeyError, AttributeError, binascii.Error):
            self.reply({"error": "This request cannot be read."}, 400)

    def get(self, path: str, query: dict[str, list[str]]) -> None:
        """Read something."""
        service, first = self.server.service, {k: v[0] for k, v in query.items()}
        if path == "/api/state":
            self.reply(self.state())
        elif path == "/api/source":
            self.reply(service.workspace.source(first.get("file", "")))
        elif path.startswith("/api/jobs/") and (job := service.jobs.all.get(path.removeprefix("/api/jobs/"))):
            self.reply(job.view(int(first.get("since", "0"))))
        else:
            self.fail(404, "Not found.")

    def state(self) -> dict[str, Any]:
        """What the page needs to start."""
        service = self.server.service
        workspace = service.workspace
        return {
            "languages": languages(),
            "folder": workspace.folder.name if workspace.folder else "",
            "first": workspace.first,
            "defaults": {"bank": bank.OPTIONS},
            "programs": {name: workspace.programs(name) for name in workspace.roots()},
            "copy_folders": {name: {f: len(files) for f, files in workspace.copybooks(name).items()} for name in workspace.roots()},
        }

    def post(self, path: str, body: dict[str, Any]) -> None:
        """Do something."""
        service = self.server.service
        actions = {"/api/translate": service.translate, "/api/prove": service.prove, "/api/run": service.run, "/api/survey": service.survey}
        if path in actions:
            self.reply(actions[path](body))
        elif path == "/api/enter":
            self.reply({"key": self.server.enter(str(body["code"]))})
        elif path == "/api/drop":
            files = [(str(f["name"]), base64.b64decode(f["data"], validate=True)) for f in body["files"]]
            self.reply({"opened": service.workspace.drop(files)})
        elif path == "/api/export":
            name, data = service.export(body)
            self.send(200, "application/zip", data, {"Content-Disposition": f'attachment; filename="{name}"'})
        elif path.startswith("/api/jobs/") and path.endswith("/stop") and (job := service.jobs.all.get(path.split("/")[3])):
            job.stop()
            self.reply(job.view())
        else:
            self.fail(404, "Not found.")

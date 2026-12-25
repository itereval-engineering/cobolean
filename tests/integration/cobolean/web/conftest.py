"""A real server, on a free port, for a folder of its own."""

import http.client
import json
import threading
import time
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest

from cobolean.web.server import Server
from cobolean.web.service import Service
from cobolean.web.workspace import EXAMPLES, Workspace


class Client:
    """Talks to the server like the page does."""

    def __init__(self, server: Server):
        self.server = server
        self.headers = {"X-Cobolean-Key": server.key, "Content-Type": "application/json"}

    def raw(self, method: str, path: str, body: Any = None, headers: dict[str, str] | None = None) -> tuple[int, dict[str, str], bytes]:
        """One request: status, headers, content."""
        connection = http.client.HTTPConnection("127.0.0.1", self.server.port, timeout=60)
        connection.request(method, path, None if body is None else json.dumps(body), self.headers if headers is None else headers)
        response = connection.getresponse()
        answer = response.status, dict(response.headers), response.read()
        connection.close()
        return answer

    def post(self, path: str, **body: Any) -> dict[str, Any]:
        """An action that must work."""
        status, _, data = self.raw("POST", path, body)
        assert status == 200, data
        return json.loads(data)

    def job(self, path: str, **body: Any) -> dict[str, Any]:
        """A job, followed to its end."""
        job = self.post(path, **body)
        while job["state"] == "running":
            time.sleep(0.05)
            job = json.loads(self.raw("GET", f"/api/jobs/{job['id']}")[2])
        return job


@pytest.fixture
def folder(tmp_path: Path) -> Path:
    """A copy of the examples, to check that nothing changes in it."""
    for file in EXAMPLES.iterdir():
        (tmp_path / file.name).write_bytes(file.read_bytes())
    return tmp_path


@pytest.fixture
def client(folder: Path) -> Iterator[Client]:
    """The server runs in a thread: its workers are processes of their own."""
    service = Service(Workspace.open(folder, []))
    server = Server(0, service)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield Client(server)
    server.shutdown()
    server.server_close()
    service.close()

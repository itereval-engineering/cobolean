"""Only the browser that was given the key may use the server."""

from typing import Any

import pytest

STATE = "/api/state"


def test_the_code_for_the_browser_works_once(client: Any) -> None:
    """Other accounts of the computer can read the command line of the browser."""
    # GIVEN the address given to the browser
    code = client.server.first_url.partition("#once=")[2]
    plain = {"Content-Type": "application/json"}
    # WHEN its code is used twice
    first, second = (client.raw("POST", "/api/enter", {"code": code}, plain) for _ in range(2))
    # THEN only the first gets the key
    assert (first[0], client.server.key.encode() in first[2]) == (200, True)
    assert (second[0], client.server.key.encode() in second[2]) == (400, False)


@pytest.mark.parametrize(
    "change",
    [{"X-Cobolean-Key": ""}, {"X-Cobolean-Key": "wrong"}, {"Host": "evil.example"}, {"Origin": "http://evil.example"}, {"Origin": "null"}],
    ids=["no key", "wrong key", "other name", "other site", "hidden site"],
)
@pytest.mark.parametrize("method", ["GET", "POST"])
def test_strangers_are_refused(client: Any, method: str, change: dict[str, str]) -> None:
    """A web page elsewhere could otherwise read the user's programs through their browser."""
    # GIVEN a request that is not from the page, WHEN it is sent
    status, _, data = client.raw(method, STATE if method == "GET" else "/api/run", {} if method == "POST" else None, {**client.headers, **change})
    # THEN it is refused, and learns nothing
    assert status == 403
    assert b"PAYROLL" not in data


def test_plain_forms_are_refused(client: Any) -> None:
    """A form on another site can send text without asking the browser first."""
    # GIVEN a request with the type of a form, WHEN it is sent, THEN it is refused
    assert client.raw("POST", "/api/run", {}, {**client.headers, "Content-Type": "text/plain"})[0] == 415


@pytest.mark.parametrize(
    "path", ["/../server.py", "/%2e%2e/server.py", "/js/../../server.py", "/api/source?file=folder/../../etc/passwd", "/api/source?file=folder/STOCK.DAT"]
)
def test_other_files_are_not_served(client: Any, path: str) -> None:
    """The server only knows the page's own files and the opened folder."""
    # GIVEN a path that climbs, WHEN it is asked for, THEN nothing is served
    assert client.raw("GET", path)[0] in (400, 404)


def test_the_page_can_only_talk_to_this_server(client: Any) -> None:
    """Programs may be confidential: the browser itself must stop anything from leaving."""
    # GIVEN the page, WHEN it is opened
    status, headers, page = client.raw("GET", "/")
    # THEN its policy forbids other addresses, and it does not refer to any
    assert status == 200
    policy = headers["Content-Security-Policy"]
    assert "default-src 'none'" in policy and "connect-src 'self'" in policy and "unsafe" not in policy
    files = [f.read_text(encoding="utf-8") for f in client.server.files.values() if f.suffix in (".js", ".css", ".html")]
    assert page in [f.encode() for f in files]
    assert not [f for f in files if "https://" in f or "http://" in f.replace("http://www.w3.org/2000/svg", "")]


def test_broken_requests_get_an_answer(client: Any) -> None:
    """An error must be shown, not lost."""
    # GIVEN requests without sense, WHEN they are sent, THEN each gets a reason
    for body in ([], {}, {"file": "folder/NONE.cbl"}, {"file": "folder/LOAN.cbl", "target": "perl"}, {"file": "folder/LOAN.cbl", "options": {"dialect": "x"}}):
        status, _, data = client.raw("POST", "/api/translate", body)
        assert (status, b"error" in data) == (400, True)

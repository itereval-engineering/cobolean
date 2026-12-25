"""The command `cobolean-web`."""

import argparse
import sys
import webbrowser
from pathlib import Path

from cobolean.web.server import Server
from cobolean.web.service import Service
from cobolean.web.workspace import Workspace

PORT = 8765


def options() -> argparse.ArgumentParser:
    """The command line."""
    parser = argparse.ArgumentParser(
        prog="cobolean-web",
        description="Open the Cobolean interface in your browser. Everything stays on this computer.",
        epilog="Your files are never modified.",
    )
    parser.add_argument("target", nargs="?", type=Path, help="a COBOL program, or a folder of programs (default: the examples)")
    parser.add_argument("-I", "--copybooks", type=Path, action="append", default=[], help="another folder with copybooks (can be repeated)")
    parser.add_argument("--port", type=int, help=f"the port to use (default: {PORT}, or a free one)")
    parser.add_argument("--no-browser", action="store_true", help="print the address without opening it")
    return parser


def listen(service: Service, port: int | None) -> Server:
    """Take the usual port, or a free one if it is busy. A port that the user chose is not replaced."""
    try:
        return Server(PORT if port is None else port, service)
    except OSError:
        if port is not None:
            raise
        return Server(0, service)


def main() -> int:
    """Start the server, and stop it with Ctrl+C."""
    parser = options()
    given = parser.parse_args()
    for path in [*([given.target] if given.target else []), *given.copybooks]:
        if not path.exists():
            parser.error(f"{path} does not exist")
    service = Service(Workspace.open(given.target, [p.resolve() for p in given.copybooks]))
    try:
        server = listen(service, given.port)
    except OSError as error:
        service.close()
        parser.error(f"port {given.port} cannot be used: {error.strerror}")
    print(f"Cobolean is running at {server.url}\nPress Ctrl+C to stop.", flush=True)
    if not given.no_browser:
        webbrowser.open(server.first_url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print()
    finally:
        server.server_close()
        service.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())

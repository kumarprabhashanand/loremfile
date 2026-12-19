"""A loremfile.dev that is not loremfile.dev.

Every test here runs against a loopback server that serves a handful of made-up fixtures.
The client reaches it through `LOREMFILE_BASE_URL`, which it accepts **only** for a
loopback address — so this fixture is also the reason that override exists, and
`test_only_loremfile_dev.py` is what keeps it from becoming a way to point the client
anywhere else.
"""

from __future__ import annotations

import contextlib
import hashlib
import http.server
import json
import threading
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
from loremfile_client import api


def entry(path: str, body: bytes, *, tags: list[str] | None = None) -> dict[str, Any]:
    fmt = path.split("/", 1)[0]
    return {
        "path": path,
        "format": fmt,
        "bytes": len(body),
        "sha256": hashlib.sha256(body).hexdigest(),
        "mime": "application/octet-stream",
        "description": f"a {fmt} file",
        "tags": tags or [fmt],
        "status": "active",
        "generator": "test.fake",
        "generator_params": {},
    }


def alias(path: str, of: str) -> dict[str, Any]:
    """What the manifest says about a `sample.{format}` copy: the original's bytes, and a
    `generator` that names it. There is no `aliasOf` field (docs/04 §1.4)."""
    original = entry(of, BODIES[of])
    return {
        **original,
        "path": path,
        "generator": "alias.copy",
        "generator_params": {"of": of},
    }


BODIES = {
    "pdf/small.pdf": b"%PDF-1.4 pretend\n",
    "pdf/other.pdf": b"%PDF-1.4 also pretend\n",
    "svg/square.svg": b"<svg xmlns='http://www.w3.org/2000/svg'/>\n",
    "txt/notes.txt": b"lorem ipsum\n",
}
#: alias path -> the file whose bytes it repeats. Served and listed, but not in BODIES, so a test
#: that walks BODIES is also a test that the clients leave aliases out unless asked.
ALIASES = {"pdf/sample.pdf": "pdf/small.pdf"}
MANIFEST: dict[str, Any] = {
    "catalog_version": "9.9.9",
    "count": len(BODIES) + len(ALIASES),
    "fixtures": [
        *(entry(path, body) for path, body in BODIES.items()),
        *(alias(path, of) for path, of in ALIASES.items()),
        {**entry("pdf/withdrawn.pdf", b"gone"), "status": "removed"},
    ],
}


class Handler(http.server.BaseHTTPRequestHandler):
    corrupt: set[str] = set()  # noqa: RUF012
    longer: set[str] = set()  # noqa: RUF012
    redirect: dict[str, str] = {}  # noqa: RUF012
    manifest_size: int | None = None

    def do_GET(self) -> None:
        path = self.path.lstrip("/")
        if path in self.redirect:
            self.send_response(302)
            self.send_header("Location", self.redirect[path])
            self.send_header("Content-Length", "0")
            self.end_headers()
            return
        path = path.removeprefix("moved/")
        if path == "manifest.json":
            body = json.dumps(MANIFEST).encode()
            body += b" " * max(0, (self.manifest_size or 0) - len(body))
        elif path in BODIES or path in ALIASES:
            body = b"tampered with" if path in self.corrupt else BODIES[ALIASES.get(path, path)]
            if path in self.longer:
                body += bytes(LONGER_BY)
        else:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        with contextlib.suppress(BrokenPipeError, ConnectionResetError):
            self.wfile.write(body)

    def log_message(self, *_args: Any) -> None:
        pass


LONGER_BY = 5 * api.CHUNK_BYTES


@pytest.fixture
def server(monkeypatch: pytest.MonkeyPatch) -> Iterator[str]:
    Handler.corrupt = set()
    Handler.longer = set()
    Handler.redirect = {}
    Handler.manifest_size = None
    httpd = http.server.HTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{httpd.server_address[1]}/"
    monkeypatch.setenv("LOREMFILE_BASE_URL", base)
    monkeypatch.setattr(api, "pace", lambda: None)
    yield base
    httpd.shutdown()


@pytest.fixture
def dest(tmp_path: Path) -> Path:
    return tmp_path / "fixtures"

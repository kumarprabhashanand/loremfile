"""The client talks to loremfile.dev and to nothing else.

Four ways of asking, because one of them alone would be easy to satisfy and still be
wrong: the constant is the production host; the override refuses anything that is not
loopback; no flag or environment variable reaches the base URL; and no other host appears
in the source at all. The override exists only so the rest of this suite can run without
touching production — the same seam, and the same loopback-only rule, as the repository's
GitHub Action.
"""

from __future__ import annotations

import ast
import http.server
import re
import threading
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
from loremfile_client import api, cli

from conftest import BODIES, Handler

PACKAGE = Path(api.__file__).parent


def test_the_constant_is_production() -> None:
    assert api.BASE_URL == "https://loremfile.dev/"


def test_with_no_override_it_is_production(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv(api.OVERRIDE, raising=False)
    assert api.base_url() == "https://loremfile.dev/"


@pytest.mark.parametrize(
    "value",
    [
        "https://loremfile.dev.evil.test/",  # the host name as a prefix
        "https://evil.test/loremfile.dev/",  # and as a path
        "http://127.0.0.1.evil.test:8080/",  # and the loopback address as a prefix
        "http://127.0.0.1:1@evil.test/",  # a loopback prefix that is only the userinfo
        "http://localhost:80@evil.test/",  # the same with the name
        "http://[::1]:1@evil.test/",  # and with the IPv6 address
        "https://example.com/",
        "file:///etc/passwd",
        "http://169.254.169.254/",  # the cloud metadata address
        " https://evil.test/",  # leading space
    ],
)
def test_the_override_refuses_anything_but_loopback(
    monkeypatch: pytest.MonkeyPatch, value: str
) -> None:
    monkeypatch.setenv(api.OVERRIDE, value)
    with pytest.raises(api.Refused, match="loopback address only"):
        api.base_url()


@pytest.mark.parametrize(
    "value", ["http://127.0.0.1:8080", "http://localhost:9/", "http://[::1]:1234"]
)
def test_the_override_accepts_loopback(monkeypatch: pytest.MonkeyPatch, value: str) -> None:
    """The control: the refusals above are refusals, not a function that rejects everything."""
    monkeypatch.setenv(api.OVERRIDE, value)
    assert api.base_url().startswith(value.rstrip("/"))


class Elsewhere(http.server.BaseHTTPRequestHandler):
    requests: list[str] = []  # noqa: RUF012

    def do_GET(self) -> None:
        Elsewhere.requests.append(self.path)
        self.send_response(200)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def log_message(self, *_args: Any) -> None:
        pass


@pytest.fixture
def elsewhere() -> Iterator[str]:
    Elsewhere.requests = []
    httpd = http.server.HTTPServer(("127.0.0.1", 0), Elsewhere)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{httpd.server_address[1]}"
    httpd.shutdown()
    httpd.server_close()


def test_a_redirect_to_another_origin_is_refused_before_any_request_reaches_it(
    server: str, elsewhere: str, tmp_path: Path
) -> None:
    dest = tmp_path / "fixtures"
    Handler.redirect = {"pdf/small.pdf": f"{elsewhere}/pdf/small.pdf"}
    assert cli.main(["get", "pdf/small.pdf", "--dest", str(dest)]) == cli.REFUSED
    assert Elsewhere.requests == []
    assert sorted((dest / "pdf").iterdir()) == []


def test_a_redirect_to_another_scheme_on_the_same_host_and_port_is_refused(server: str) -> None:
    port = server.rstrip("/").rsplit(":", 1)[1]
    Handler.redirect = {"pdf/small.pdf": f"https://127.0.0.1:{port}/moved/pdf/small.pdf"}
    with pytest.raises(api.Refused, match=r"redirected off loremfile\.dev"):
        api.fetch("pdf/small.pdf")


def test_control_a_redirect_on_the_same_origin_is_followed(server: str, tmp_path: Path) -> None:
    dest = tmp_path / "fixtures"
    Handler.redirect = {"pdf/small.pdf": "/moved/pdf/small.pdf"}
    assert cli.main(["get", "pdf/small.pdf", "--dest", str(dest)]) == cli.OK
    assert (dest / "pdf" / "small.pdf").read_bytes() == BODIES["pdf/small.pdf"]


def test_no_command_line_flag_reaches_the_host() -> None:
    """A mirror flag would contradict the README, so there must not be one — checked on
    the parser rather than by reading the source, so a flag added later is caught."""
    parser = cli.build_parser()
    options = {
        option
        for action in parser._subparsers._group_actions[0].choices.values()
        for action_option in action._actions
        for option in action_option.option_strings
    } | {option for action in parser._actions for option in action.option_strings}
    assert not {o for o in options if re.search(r"url|host|base|mirror|origin|server", o)}, options


def test_no_other_host_appears_in_the_source() -> None:
    """The last way: whatever the code does with them, these are the only hosts in it."""
    urls: set[str] = set()
    for source in PACKAGE.glob("*.py"):
        urls |= set(re.findall(r"https?://[A-Za-z0-9.\[\]:-]+", source.read_text(encoding="utf-8")))
    assert urls == {
        "https://loremfile.dev",
        "http://127.0.0.1:",
        "http://localhost:",
        "http://[::1]:",
    }, urls


def test_the_client_imports_nothing_but_the_standard_library() -> None:
    """Zero dependencies is a promise in the README and in pyproject; this is what keeps
    it true. Named modules, not a count: a new import is a decision."""
    allowed = {
        "argparse",
        "collections",
        "dataclasses",
        "hashlib",
        "http",
        "importlib",
        "json",
        "os",
        "pathlib",
        "sys",
        "tempfile",
        "time",
        "typing",
        "urllib",
        "loremfile_client",
        "__future__",
    }
    imported: set[str] = set()
    for source in PACKAGE.glob("*.py"):
        found: set[str] = set()
        for node in ast.walk(ast.parse(source.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Import):
                found |= {alias.name.split(".")[0] for alias in node.names}
            elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
                found.add(node.module.split(".")[0])
        # The one exemption, by name: only pytest imports the plugin, so pytest is present.
        if source.name == "pytest_plugin.py":
            assert "pytest" in found, "the exemption names a module that no longer needs it"
            found.discard("pytest")
        imported |= found
    assert imported, "empty-set control: the scan found the imports"
    assert imported <= allowed, imported - allowed

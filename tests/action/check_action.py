from __future__ import annotations

import hashlib
import http.server
import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import threading
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MIB = 1024 * 1024
A = b"%PDF-1.4 a pretend file\n"
B = b"lorem ipsum\n"
MINE = b"a file that was here first\n"
CHECKED = "each checked against the manifest"
UNCHECKED = "not checked against the manifest"
REFUSED_BASE = "::error::LOREMFILE_BASE_URL accepts a loopback address only"


def sha(body: bytes) -> str:
    return hashlib.sha256(body).hexdigest()


def entry(path: str, body: bytes, **fields: object) -> dict[str, object]:
    found: dict[str, object] = {
        "path": path,
        "format": path.split("/", 1)[0],
        "status": "active",
        "bytes": len(body),
        "sha256": sha(body),
    }
    found.update(fields)
    return found


def manifest(*entries: dict[str, object], size: int = 0) -> bytes:
    document = json.dumps({"catalog_version": "0.0.0", "count": len(entries), "fixtures": entries})
    return (document + " " * max(0, size - len(document))).encode()


def script(action: Path) -> str:
    lines = action.read_text(encoding="utf-8").splitlines()
    body = []
    for line in lines[lines.index("      run: |") + 1 :]:
        if line and not line.startswith("        "):
            break
        body.append(line[8:])
    return "\n".join(body) + "\n"


class Site:
    def __init__(
        self,
        files: dict[str, bytes],
        statuses: dict[str, int] | None = None,
        unsized: set[str] | None = None,
    ) -> None:
        self.files = files
        self.statuses = statuses or {}
        self.unsized = unsized or set()
        self.requests: list[str] = []
        site = self

        class Handler(http.server.BaseHTTPRequestHandler):
            def do_GET(self) -> None:
                path = self.path.lstrip("/")
                site.requests.append(path)
                status = site.statuses.get(path, 200 if path in site.files else 404)
                body = site.files[path] if status == 200 else b"an error page\n"
                try:
                    self.send_response(status)
                    if path not in site.unsized:
                        self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)
                except (BrokenPipeError, ConnectionResetError):
                    pass

            def log_message(self, *_args: object) -> None:
                pass

        self.httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.port = self.httpd.server_address[1]
        self.base = f"http://127.0.0.1:{self.port}"


@contextmanager
def serving(
    files: dict[str, bytes],
    statuses: dict[str, int] | None = None,
    unsized: set[str] | None = None,
) -> Iterator[Site]:
    site = Site(files, statuses, unsized)
    threading.Thread(target=site.httpd.serve_forever, daemon=True).start()
    try:
        yield site
    finally:
        site.httpd.shutdown()
        site.httpd.server_close()


@dataclass
class Run:
    code: int
    output: str
    files: dict[str, bytes]
    dest_exists: bool
    github_output: str
    modes: dict[str, int]

    @property
    def last(self) -> str:
        lines = self.output.strip().splitlines()
        return lines[-1] if lines else ""


class Action:
    def __init__(self, action: Path) -> None:
        self.text = script(action)
        self.bash = shutil.which("bash") or "bash"

    def run(
        self,
        base: str,
        *,
        paths: str = "",
        formats: str = "",
        verify: str = "true",
        held: dict[str, bytes] | None = None,
        modes: bool = False,
    ) -> Run:
        with tempfile.TemporaryDirectory() as scratch:
            work = Path(scratch) / "work"
            root = Path(scratch) / "root"
            work.mkdir()
            root.mkdir()
            for name, body in (held or {}).items():
                (root / name).parent.mkdir(parents=True, exist_ok=True)
                (root / name).write_bytes(body)
            (work / "action.sh").write_text(self.text, encoding="utf-8")
            (work / "output").write_text("", encoding="utf-8")
            env = {
                "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
                "TMPDIR": str(work),
                "PATHS": paths,
                "FORMATS": formats,
                "DEST": "out",
                "VERIFY": verify,
                "CATALOG_VERSION": "",
                "GITHUB_OUTPUT": str(work / "output"),
                "LOREMFILE_BASE_URL": base,
            }
            done = subprocess.run(  # noqa: S603
                [self.bash, str(work / "action.sh")],
                cwd=root,
                env=env,
                capture_output=True,
                text=True,
                timeout=300,
                check=False,
            )
            files = {
                str(path.relative_to(root)): path.read_bytes()
                for path in sorted(root.rglob("*"))
                if path.is_file()
            }
            return Run(
                code=done.returncode,
                output=done.stdout + done.stderr,
                files=files,
                dest_exists=(root / "out").exists(),
                github_output=(work / "output").read_text(encoding="utf-8"),
                modes={
                    str(path.relative_to(root)): stat.S_IMODE(path.stat().st_mode)
                    for path in sorted(root.rglob("*"))
                    if modes and path.is_file()
                },
            )


CASES: list[Callable[[Action], None]] = []


def case(function: Callable[[Action], None]) -> Callable[[Action], None]:
    CASES.append(function)
    return function


def expect(condition: bool, message: str, run: Run | None = None) -> None:
    if not condition:
        detail = f"\n    exit {run.code}; output:\n{run.output}" if run else ""
        raise AssertionError(message + detail)


@case
def a_verified_run_writes_the_files_and_says_they_were_checked(action: Action) -> None:
    files = {
        "manifest.json": manifest(entry("pdf/a.pdf", A), entry("txt/b.txt", B)),
        "pdf/a.pdf": A,
        "txt/b.txt": B,
    }
    with serving(files) as site:
        for base in (site.base, f"http://localhost:{site.port}/"):
            run = action.run(base, paths="pdf/a.pdf", formats="txt", held={"out/pdf/a.pdf": MINE})
            expect(run.code == 0, f"a good run from {base} failed", run)
            expect(run.files == {"out/pdf/a.pdf": A, "out/txt/b.txt": B}, f"files: {run.files}")
            expect("count=2" in run.github_output, f"outputs: {run.github_output!r}")
            expect(run.last == f"2 file(s) in out, {CHECKED}", f"last line: {run.last!r}")


@case
def a_path_a_format_selects_is_held_to_the_shape_guard_before_anything_is_written(
    action: Action,
) -> None:
    for bad in ("pdf/zz/../../../escape.pdf", "pdf/semi;colon.pdf"):
        files = {"manifest.json": manifest(entry("pdf/a.pdf", A), entry(bad, A)), "pdf/a.pdf": A}
        with serving(files) as site:
            run = action.run(site.base, formats="pdf")
            expect(run.code != 0, f"{bad!r} was accepted", run)
            expect(f"refusing '{bad}': not the shape of a fixture path" in run.output, "why", run)
            expect(run.files == {} and not run.dest_exists, f"written: {run.files}", run)
            expect(site.requests == ["manifest.json"], f"requests: {site.requests}")


@case
def a_mismatch_leaves_the_file_already_there_and_no_temporary_file(action: Action) -> None:
    files = {"manifest.json": manifest(entry("pdf/a.pdf", A, sha256="0" * 64)), "pdf/a.pdf": A}
    with serving(files) as site:
        run = action.run(site.base, paths="pdf/a.pdf", held={"out/pdf/a.pdf": MINE})
        expect(run.code != 0, "a mismatch passed", run)
        expect("downloaded sha256" in run.output, "why", run)
        expect(run.files == {"out/pdf/a.pdf": MINE}, f"files: {run.files}", run)


@case
def a_failed_request_leaves_the_file_already_there_and_no_temporary_file(action: Action) -> None:
    files = {"manifest.json": manifest(entry("pdf/a.pdf", A)), "pdf/a.pdf": A}
    with serving(files, {"pdf/a.pdf": 500}) as site:
        run = action.run(site.base, paths="pdf/a.pdf", held={"out/pdf/a.pdf": MINE})
        expect(run.code != 0, "a 500 passed", run)
        expect("answered 500" in run.output, "why", run)
        expect(run.files == {"out/pdf/a.pdf": MINE}, f"files: {run.files}", run)


@case
def a_fixture_is_capped_at_its_manifest_bytes(action: Action) -> None:
    files = {"manifest.json": manifest(entry("pdf/a.pdf", A, bytes=len(A) - 1)), "pdf/a.pdf": A}
    for unsized in (set(), {"pdf/a.pdf"}):
        with serving(files, unsized=unsized) as site:
            run = action.run(site.base, paths="pdf/a.pdf")
            expect(run.code != 0, f"a body over its manifest bytes passed ({unsized})", run)
            expect(f"is larger than {len(A) - 1} bytes" in run.output, "why", run)
            expect(run.files == {}, f"files: {run.files}", run)
    files = {
        "manifest.json": manifest(entry("txt/empty.txt", b"x", bytes=0)),
        "txt/empty.txt": b"x",
    }
    with serving(files) as site:
        run = action.run(site.base, paths="txt/empty.txt")
        expect(run.code != 0, "a byte arrived for a zero-byte fixture and passed", run)
        expect("is larger than 0 bytes" in run.output, "why", run)
        expect(run.files == {}, f"files: {run.files}", run)
    files = {"manifest.json": manifest(entry("txt/empty.txt", b"")), "txt/empty.txt": b""}
    with serving(files) as site:
        run = action.run(site.base, paths="txt/empty.txt")
        expect(run.code == 0, "control: a real zero-byte fixture failed", run)
        expect(run.files == {"out/txt/empty.txt": b""}, f"files: {run.files}", run)


@case
def the_manifest_is_capped_at_16_mib(action: Action) -> None:
    for size, accepted, unsized in (
        (16 * MIB + 1, False, set()),
        (16 * MIB + 1, False, {"manifest.json"}),
        (16 * MIB, True, set()),
    ):
        files = {"manifest.json": manifest(entry("pdf/a.pdf", A), size=size), "pdf/a.pdf": A}
        expect(len(files["manifest.json"]) == size, "control: the manifest is the size named")
        with serving(files, unsized=unsized) as site:
            run = action.run(site.base, paths="pdf/a.pdf")
        if accepted:
            expect(run.code == 0, "control: a manifest of exactly 16 MiB failed", run)
            continue
        expect(run.code != 0, f"a manifest of {size} bytes passed", run)
        expect(f"is larger than {16 * MIB} bytes" in run.output, "why", run)
        expect(site.requests == ["manifest.json"] and run.files == {}, "it went on", run)


@case
def verify_takes_true_or_false_and_nothing_else(action: Action) -> None:
    files = {"manifest.json": manifest(entry("pdf/a.pdf", A)), "pdf/a.pdf": A}
    with serving(files) as site:
        for value in ("yes", "False", "0", ""):
            run = action.run(site.base, paths="pdf/a.pdf", verify=value)
            expect(run.code != 0, f"verify {value!r} was accepted", run)
            expect(f"verify accepts true or false, not '{value}'" in run.output, "why", run)
        expect(site.requests == [], f"requests before refusing: {site.requests}")


@case
def a_written_file_has_the_mode_the_umask_gives_a_new_file(action: Action) -> None:
    files = {"manifest.json": manifest(entry("pdf/a.pdf", A)), "pdf/a.pdf": A}
    for umask in (0o022, 0o077):
        previous = os.umask(umask)
        try:
            with serving(files) as site:
                run = action.run(site.base, paths="pdf/a.pdf", modes=True)
        finally:
            os.umask(previous)
        expect(run.code == 0, f"a good run under umask {umask:03o} failed", run)
        mode = run.modes.get("out/pdf/a.pdf")
        expect(mode == 0o666 & ~umask, f"umask {umask:03o}: mode {mode!r}", run)


@case
def the_last_line_says_the_files_were_checked_only_when_they_were(action: Action) -> None:
    files = {"manifest.json": manifest(entry("pdf/a.pdf", A, sha256="0" * 64)), "pdf/a.pdf": A}
    with serving(files) as site:
        run = action.run(site.base, paths="pdf/a.pdf", verify="false")
        expect(run.code == 0, "verify false still checked the hash", run)
        expect(run.files == {"out/pdf/a.pdf": A}, f"files: {run.files}", run)
        expect(run.last == f"1 file(s) in out, {UNCHECKED}", f"last line: {run.last!r}", run)


@case
def the_base_url_is_a_loopback_address_with_a_port_and_nothing_else(action: Action) -> None:
    files = {"manifest.json": manifest(entry("pdf/a.pdf", A)), "pdf/a.pdf": A}
    with serving(files) as site:
        refused = (
            "http://127.0.0.1:1@example.com/",
            f"http://127.0.0.1:{site.port}@example.com/",
            f"http://localhost:{site.port}@example.com/",
            f"http://127.0.0.1:{site.port}/manifest",
            f"http://127.0.0.1:{site.port}.example.com/",
            f"https://127.0.0.1:{site.port}/",
            "http://127.0.0.1:/",
            "http://127.0.0.1",
        )
        for base in refused:
            run = action.run(base, paths="pdf/a.pdf")
            expect(run.code != 0, f"{base!r} was accepted", run)
            expect(REFUSED_BASE in run.output, f"{base!r} failed for another reason", run)
        expect(site.requests == [], f"requests before refusing: {site.requests}")


def main(argv: list[str]) -> int:
    action_file = Path(argv[1]) if len(argv) > 1 else ROOT / "action" / "action.yml"
    missing = [tool for tool in ("bash", "curl", "jq") if shutil.which(tool) is None]
    if missing:
        sys.stderr.write(f"check_action: needs {', '.join(missing)}\n")
        return 2
    action = Action(action_file)
    failed = 0
    for function in CASES:
        try:
            function(action)
        except AssertionError as error:
            failed += 1
            sys.stdout.write(f"FAIL {function.__name__}: {error}\n")
        else:
            sys.stdout.write(f"ok   {function.__name__}\n")
    sys.stdout.write(f"{len(CASES) - failed} of {len(CASES)} passed ({action_file})\n")
    return 1 if failed or not CASES else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))

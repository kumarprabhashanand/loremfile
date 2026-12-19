"""`get`, `list` and `verify` against the loopback server (conftest.py)."""

from __future__ import annotations

import hashlib
import json
import tracemalloc
from pathlib import Path

import pytest
from loremfile_client import api, cli

from conftest import ALIASES, BODIES, MANIFEST, Handler


def run(*argv: str) -> int:
    return cli.main(list(argv))


def test_get_writes_the_files_it_verified(server: str, dest: Path) -> None:
    assert run("get", "pdf/small.pdf", "txt/notes.txt", "--dest", str(dest)) == cli.OK
    assert (dest / "pdf" / "small.pdf").read_bytes() == BODIES["pdf/small.pdf"]
    assert (dest / "txt" / "notes.txt").read_bytes() == BODIES["txt/notes.txt"]


def test_get_by_format_takes_every_file_of_it(server: str, dest: Path) -> None:
    assert run("get", "--format", "pdf", "--dest", str(dest)) == cli.OK
    assert sorted(p.name for p in (dest / "pdf").iterdir()) == ["other.pdf", "small.pdf"]


def test_the_fake_manifest_carries_an_alias_the_way_the_real_one_does() -> None:
    """Control for the tests below: they mean nothing if the alias is not really there."""
    aliases = [e for e in MANIFEST["fixtures"] if e.get("generator") == "alias.copy"]
    assert [e["path"] for e in aliases] == list(ALIASES) == ["pdf/sample.pdf"]
    assert aliases[0]["generator_params"] == {"of": "pdf/small.pdf"}
    assert "aliasOf" not in aliases[0], "docs/04 §1.4: there is no such field"
    assert aliases[0]["sha256"] == next(
        e["sha256"] for e in MANIFEST["fixtures"] if e["path"] == "pdf/small.pdf"
    )


def test_get_by_format_leaves_the_aliases_out_unless_asked(server: str, dest: Path) -> None:
    assert run("get", "--format", "pdf", "--dest", str(dest)) == cli.OK
    assert not (dest / "pdf" / "sample.pdf").exists()
    assert run("get", "--format", "pdf", "--include-aliases", "--dest", str(dest)) == cli.OK
    assert (dest / "pdf" / "sample.pdf").read_bytes() == BODIES["pdf/small.pdf"]


def test_a_dry_run_counts_the_bytes_it_would_fetch_without_the_duplicate(
    server: str, capsys: pytest.CaptureFixture
) -> None:
    run("get", "--format", "pdf", "--dry-run", "--json")
    without = json.loads(capsys.readouterr().out)["summary"]
    run("get", "--format", "pdf", "--include-aliases", "--dry-run", "--json")
    with_aliases = json.loads(capsys.readouterr().out)["summary"]
    assert (without["files"], with_aliases["files"]) == (2, 3)
    assert with_aliases["bytes"] - without["bytes"] == len(BODIES["pdf/small.pdf"])


def test_a_path_named_outright_is_fetched_even_when_it_is_an_alias(server: str, dest: Path) -> None:
    assert run("get", "pdf/sample.pdf", "--dest", str(dest)) == cli.OK
    assert (dest / "pdf" / "sample.pdf").read_bytes() == BODIES["pdf/small.pdf"]


def test_filtering_on_the_field_the_manifest_does_not_have_would_match_nothing() -> None:
    """The mistake the 1.15.1 brief warns about, made on purpose: `aliasOf` finds no alias."""
    entries = api.active(MANIFEST)
    assert [e["path"] for e in entries if "aliasOf" in e] == []
    assert [e["path"] for e in entries if api.is_alias(e)] == ["pdf/sample.pdf"]


def test_list_leaves_the_aliases_out_unless_asked(
    server: str, capsys: pytest.CaptureFixture
) -> None:
    def listed(*argv: str) -> set[str]:
        run("list", *argv, "--json")
        return {item["path"] for item in json.loads(capsys.readouterr().out)["items"]}

    assert "pdf/sample.pdf" not in listed()
    assert "pdf/sample.pdf" not in listed("--format", "pdf")
    assert "pdf/sample.pdf" in listed("--format", "pdf", "--include-aliases")
    assert listed("--include-aliases") == listed() | set(ALIASES)


def test_verify_checks_an_alias_that_is_on_disk_and_by_format_only_with_the_flag(
    server: str, dest: Path
) -> None:
    assert run("get", "pdf/sample.pdf", "--dest", str(dest)) == cli.OK
    assert run("verify", "--dest", str(dest)) == cli.OK
    (dest / "pdf" / "sample.pdf").write_bytes(b"not what was published")
    assert run("verify", "--dest", str(dest)) == cli.FAILED, "a held alias is checked"
    assert run("verify", "--format", "pdf", "--dest", str(dest)) == cli.FAILED, (
        "small.pdf and other.pdf are missing"
    )
    (dest / "pdf" / "small.pdf").write_bytes(BODIES["pdf/small.pdf"])
    (dest / "pdf" / "other.pdf").write_bytes(BODIES["pdf/other.pdf"])
    assert run("verify", "--format", "pdf", "--dest", str(dest)) == cli.OK, (
        "the bad alias is skipped"
    )
    assert (
        run("verify", "--format", "pdf", "--include-aliases", "--dest", str(dest)) == cli.FAILED
    ), "and asked for, it is checked"


def test_a_withdrawn_entry_is_not_offered(server: str, dest: Path) -> None:
    assert run("get", "pdf/withdrawn.pdf", "--dest", str(dest)) == cli.REFUSED


def test_bytes_that_do_not_match_are_not_written(server: str, dest: Path) -> None:
    """The reason the package exists: a file that fails its hash must not reach the disk,
    and the command must not report success."""
    Handler.corrupt = {"pdf/small.pdf"}
    assert run("get", "pdf/small.pdf", "--dest", str(dest)) == cli.FAILED
    assert not (dest / "pdf" / "small.pdf").exists()


def test_an_unknown_path_is_refused_before_anything_is_fetched(server: str, dest: Path) -> None:
    assert run("get", "pdf/not-real.pdf", "--dest", str(dest)) == cli.REFUSED
    assert not dest.exists()


def test_naming_nothing_is_refused(server: str, dest: Path) -> None:
    assert run("get", "--dest", str(dest)) == cli.REFUSED


def test_a_catalog_version_that_has_moved_on_is_refused(server: str, dest: Path) -> None:
    assert (
        run("get", "pdf/small.pdf", "--dest", str(dest), "--catalog-version", "1.0.0")
        == cli.REFUSED
    )
    assert run("get", "pdf/small.pdf", "--dest", str(dest), "--catalog-version", "9.9.9") == cli.OK


def test_a_file_already_here_that_matches_is_hashed_and_skipped(
    server: str, dest: Path, capsys: pytest.CaptureFixture
) -> None:
    assert run("get", "pdf/small.pdf", "--dest", str(dest)) == cli.OK
    capsys.readouterr()
    assert run("get", "pdf/small.pdf", "--dest", str(dest), "--json") == cli.OK
    assert json.loads(capsys.readouterr().out)["items"] == [
        {"path": "pdf/small.pdf", "status": "skipped", "detail": "already here, sha256 matches"}
    ]


def test_a_file_already_here_that_differs_is_changed_kept_and_fails_unless_force(
    server: str, dest: Path, capsys: pytest.CaptureFixture
) -> None:
    assert run("get", "pdf/small.pdf", "--dest", str(dest)) == cli.OK
    (dest / "pdf" / "small.pdf").write_bytes(b"mine")
    capsys.readouterr()
    assert run("get", "pdf/small.pdf", "txt/notes.txt", "--dest", str(dest), "--json") == cli.FAILED
    assert json.loads(capsys.readouterr().out)["items"] == [
        {
            "path": "pdf/small.pdf",
            "status": "changed",
            "detail": "differs from the manifest; --force replaces it",
        },
        {"path": "txt/notes.txt", "status": "written", "detail": "12 bytes"},
    ]
    assert (dest / "pdf" / "small.pdf").read_bytes() == b"mine"
    assert run("get", "pdf/small.pdf", "--dest", str(dest), "--force") == cli.OK
    assert (dest / "pdf" / "small.pdf").read_bytes() == BODIES["pdf/small.pdf"]


def test_a_manifest_past_16_mib_is_unreachable_and_one_of_16_mib_is_read(
    server: str, capsys: pytest.CaptureFixture
) -> None:
    assert api.MAX_MANIFEST_BYTES == 16 * 1024 * 1024
    Handler.manifest_size = api.MAX_MANIFEST_BYTES + 1
    assert run("list", "--json") == cli.UNREACHABLE
    assert "manifest.json is larger than 16,777,216 bytes" in capsys.readouterr().err
    Handler.manifest_size = api.MAX_MANIFEST_BYTES
    assert run("list", "--json") == cli.OK, "control: exactly the limit is read"


def test_a_download_past_its_manifest_bytes_stops_at_once_and_leaves_nothing(
    server: str, dest: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture
) -> None:
    Handler.longer = {"pdf/small.pdf"}
    pulled: list[int] = []
    streaming = api.stream

    def counting(path: str):
        for chunk in streaming(path):
            pulled.append(len(chunk))
            yield chunk

    monkeypatch.setattr(api, "stream", counting)
    assert run("get", "pdf/small.pdf", "--dest", str(dest)) == cli.FAILED
    size = len(BODIES["pdf/small.pdf"])
    said = capsys.readouterr().err
    assert f"pdf/small.pdf: more than the {size} bytes the manifest gives" in said
    assert pulled == [api.CHUNK_BYTES], "it read on past the first chunk over the limit"
    assert sorted((dest / "pdf").iterdir()) == []


def test_a_directory_that_leads_outside_the_destination_is_refused(tmp_path: Path) -> None:
    dest = tmp_path / "fixtures"
    beside = tmp_path / "fixtures-beside"
    dest.mkdir()
    beside.mkdir()
    try:
        (dest / "pdf").symlink_to(beside, target_is_directory=True)
    except OSError:
        pytest.skip("this platform does not create a symlink here")
    with pytest.raises(api.Refused, match="it would be written outside"):
        api.target(dest, "pdf/small.pdf")
    assert api.target(dest, "txt/notes.txt") == (dest / "txt" / "notes.txt").resolve()


def test_a_dry_run_fetches_nothing(server: str, dest: Path, capsys: pytest.CaptureFixture) -> None:
    assert run("get", "--format", "pdf", "--dest", str(dest), "--dry-run", "--json") == cli.OK
    report = json.loads(capsys.readouterr().out)
    assert report["summary"]["files"] == 2
    assert report["summary"]["bytes"] == sum(
        len(BODIES[p]) for p in ("pdf/small.pdf", "pdf/other.pdf")
    )
    assert not dest.exists()


def test_list_filters_without_downloading(server: str, capsys: pytest.CaptureFixture) -> None:
    assert run("list", "--format", "pdf", "--json") == cli.OK
    assert {item["path"] for item in json.loads(capsys.readouterr().out)["items"]} == {
        "pdf/small.pdf",
        "pdf/other.pdf",
    }
    assert run("list", "--max-bytes", "13", "--json") == cli.OK
    listed = {item["path"] for item in json.loads(capsys.readouterr().out)["items"]}
    assert listed == {"txt/notes.txt"}, listed


def test_verify_reports_missing_and_changed_files(server: str, dest: Path) -> None:
    assert run("get", "--format", "pdf", "--dest", str(dest)) == cli.OK
    assert run("verify", "--dest", str(dest)) == cli.OK

    (dest / "pdf" / "small.pdf").write_bytes(b"not what was published")
    assert run("verify", "--dest", str(dest)) == cli.FAILED

    (dest / "pdf" / "small.pdf").unlink()
    assert run("verify", "pdf/small.pdf", "--dest", str(dest)) == cli.FAILED


def test_verify_on_an_empty_directory_checks_nothing_and_says_so(
    server: str, dest: Path, capsys: pytest.CaptureFixture
) -> None:
    """A verify that finds no files must not report success over an empty set silently."""
    dest.mkdir(parents=True)
    assert run("verify", "--dest", str(dest), "--json") == cli.OK
    assert json.loads(capsys.readouterr().out)["summary"] == {"checked": 0, "failing": 0}


def test_a_host_that_is_not_answering_is_a_separate_exit_code(
    monkeypatch: pytest.MonkeyPatch, dest: Path
) -> None:
    """Told apart from a verification failure on purpose: one is a broken network, the
    other is a broken file, and a script should be able to retry only the first."""
    monkeypatch.setenv(api.OVERRIDE, "http://127.0.0.1:1/")
    assert run("get", "pdf/small.pdf", "--dest", str(dest)) == cli.UNREACHABLE


def test_a_fixture_path_that_would_escape_the_destination_is_refused(dest: Path) -> None:
    with pytest.raises(api.Refused, match="not the shape of a fixture path"):
        api.target(dest, "../elsewhere.txt")
    with pytest.raises(api.Refused, match="not the shape of a fixture path"):
        api.target(dest, "/etc/passwd")


# --- how the bytes arrive (a 100 MB fixture must not be a 100 MB process) ----------------


def test_the_body_is_streamed_rather_than_held_in_memory(
    server: str, dest: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`fetch` reads a whole body at once and is for the manifest only. If a fixture ever
    goes through it again, the largest ones are 100 MB of a 512 MB container."""
    whole = api.fetch

    def only_the_manifest(path: str) -> bytes:
        if path != "manifest.json":
            raise AssertionError(f"{path} was read into memory instead of streamed")
        return whole(path)

    monkeypatch.setattr(api, "fetch", only_the_manifest)
    assert run("get", "pdf/small.pdf", "--dest", str(dest)) == cli.OK
    assert (dest / "pdf" / "small.pdf").read_bytes() == BODIES["pdf/small.pdf"]


def test_verify_hashes_a_file_without_reading_it_whole(dest: Path) -> None:
    """The promise `get` keeps, kept by `verify` too: a 100 MB fixture must not be a 100 MB
    process. Measured rather than read off the code — the peak Python allocation while
    checking a file 32 reads long stays within a few reads."""
    size = 32 * api.CHUNK_BYTES
    expected = hashlib.sha256()
    for _ in range(32):
        expected.update(bytes(api.CHUNK_BYTES))
    (dest / "bin").mkdir(parents=True)
    with (dest / "bin" / "large.bin").open("wb") as handle:
        handle.truncate(size)
    entry = {"path": "bin/large.bin", "sha256": expected.hexdigest(), "bytes": size}

    tracemalloc.start()
    try:
        result = api.verify(entry, dest)
        _current, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    assert result.status == "ok", result
    assert peak < 4 * api.CHUNK_BYTES, f"a peak of {peak:,} bytes to check {size:,}"


def test_a_mismatch_leaves_nothing_behind(server: str, dest: Path) -> None:
    """Not only nothing at the published path: nothing at all. A half-verified file under
    another name is still a file somebody's glob will pick up."""
    Handler.corrupt = {"pdf/small.pdf"}
    assert run("get", "pdf/small.pdf", "--dest", str(dest)) == cli.FAILED
    assert sorted((dest / "pdf").iterdir()) == [], "a partial file survived the mismatch"


def test_an_interrupted_download_leaves_nothing_behind(
    server: str, dest: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The same promise when the network drops rather than when the hash differs."""

    def cut_off(_path: str) -> object:
        yield b"%PDF-1.4 par"
        raise api.Unreachable("the connection went away")

    monkeypatch.setattr(api, "stream", cut_off)
    assert run("get", "pdf/small.pdf", "--dest", str(dest)) == cli.UNREACHABLE
    assert sorted((dest / "pdf").iterdir()) == []


def test_the_partial_file_is_written_beside_its_destination(
    server: str, dest: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """In the destination directory, so the final move is a rename on one filesystem and
    not a copy from /tmp — and so a crash cannot leave a stray file somewhere else."""
    seen: list[list[str]] = []
    streaming = api.stream

    def watching(path: str):
        for chunk in streaming(path):
            seen.append(sorted(p.name for p in (dest / "pdf").iterdir()))
            yield chunk

    monkeypatch.setattr(api, "stream", watching)
    assert run("get", "pdf/small.pdf", "--dest", str(dest)) == cli.OK
    assert any(
        names and names[0].startswith(".small.pdf") and names[0].endswith(".part") for names in seen
    ), seen
    assert sorted(p.name for p in (dest / "pdf").iterdir()) == ["small.pdf"]

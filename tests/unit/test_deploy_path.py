"""M4.4: the deploy's bucket side, and the arithmetic the launch set has to keep.

`r2.py` is the only place that talks to R2, so these run it against a fake client. What
is being tested is not boto3 — it is that the deploy asks the bucket the right questions:
a listing before any HEAD, a HEAD for the metadata a listing cannot return, and a refusal
rather than a guess when the metadata is not there.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from loremfile import build as build_module
from loremfile import cli
from loremfile.build import BuildError, Selection
from loremfile.catalog import ALIAS_GENERATOR, Catalog, Status
from loremfile.infra import locks, r2
from loremfile.infra.upload import MULTIPART_THRESHOLD

#: The staged first publish (`docs/09` §3.2). Ten small fixtures across ten prefixes,
#: chosen to exercise both sides of the CSP asymmetry, the charset'd content types and
#: the binary ones — the header contract is written into object metadata at upload and
#: frozen there by the bucket lock, so it has exactly one chance to be right.
STAGED_FIRST_PUBLISH = (
    "pdf/minimal.pdf",
    "svg/simple-shapes.svg",
    "png/1x1.png",
    "csv/people-10-semicolon.csv",
    "json/all-types.json",
    "xml/with-namespaces.xml",
    "txt/lorem-1kb.txt",
    "bin/1-byte.bin",
    "mp3/sine-440hz-3s.mp3",
    "docx/with-table.docx",
)

#: Stage two, on its own: the smallest object above the multipart threshold.
MULTIPART_PROBE = "csv/people-100k.csv"

CATALOG = Catalog.load()


def nothing_published() -> set[str]:
    """A bucket with nothing in it — the state of a first deploy."""
    return set()


class FakeBucket:
    """Enough of the S3 API for the deploy's read path, and a record of what was asked."""

    def __init__(self, objects: dict[str, dict[str, str]], *, page: int = 1000) -> None:
        self.objects = objects
        self.page = page
        self.heads: list[str] = []
        self.lists = 0

    def list_objects_v2(self, **kwargs: Any) -> dict[str, Any]:
        self.lists += 1
        keys = sorted(self.objects)
        prefix = kwargs.get("Prefix", "")
        if prefix:
            keys = [k for k in keys if k.startswith(prefix)]
        start = keys.index(kwargs["ContinuationToken"]) if kwargs.get("ContinuationToken") else 0
        window = keys[start : start + self.page]
        truncated = start + self.page < len(keys)
        return {
            "Contents": [{"Key": key} for key in window],
            "IsTruncated": truncated,
            "NextContinuationToken": keys[start + self.page] if truncated else None,
        }

    def head_object(self, **kwargs: Any) -> dict[str, Any]:
        self.heads.append(kwargs["Key"])
        return {"Metadata": dict(self.objects[kwargs["Key"]])}


def test_the_listing_is_paginated_rather_than_truncated_at_a_thousand() -> None:
    """A silently truncated listing would make published keys look absent and be
    re-uploaded — into a locked prefix, where the write is refused and the deploy fails
    for a reason that names the lock rather than the pagination."""
    bucket = FakeBucket({f"bin/{n:04d}.bin": {} for n in range(2500)}, page=1000)
    assert len(r2.list_keys(bucket, "loremfile-public")) == 2500
    assert bucket.lists == 3


def test_only_keys_the_bucket_holds_are_headed() -> None:
    """On a first deploy that is zero requests; thereafter one per published fixture."""
    bucket = FakeBucket({"pdf/a.pdf": {"sha256": "aa"}})
    live = r2.live_hashes(bucket, "loremfile-public", ["pdf/a.pdf", "pdf/absent.pdf"])

    assert live == {"pdf/a.pdf": "aa"}
    assert bucket.heads == ["pdf/a.pdf"], "an absent key must not be HEADed"


def test_an_object_without_sha256_metadata_reports_unverifiable_not_empty() -> None:
    """`""` would render as a hash mismatch against an empty string; the plan needs to
    be able to say which of the two things went wrong."""
    bucket = FakeBucket({"pdf/a.pdf": {"catalog-version": "1.0.0"}})
    assert r2.live_hashes(bucket, "loremfile-public", ["pdf/a.pdf"]) == {
        "pdf/a.pdf": r2.UNVERIFIABLE
    }


def test_metadata_keys_are_matched_case_insensitively() -> None:
    """S3 lowercases user metadata keys in some paths and not others."""
    bucket = FakeBucket({"pdf/a.pdf": {"SHA256": "bb"}})
    assert r2.live_hashes(bucket, "loremfile-public", ["pdf/a.pdf"]) == {"pdf/a.pdf": "bb"}


def test_missing_credentials_name_where_they_come_from(monkeypatch: pytest.MonkeyPatch) -> None:
    for name in (
        "R2_ACCESS_KEY_ID",
        "AWS_ACCESS_KEY_ID",
        "R2_SECRET_ACCESS_KEY",
        "AWS_SECRET_ACCESS_KEY",
        "CLOUDFLARE_ACCOUNT_ID",
    ):
        monkeypatch.delenv(name, raising=False)
    with pytest.raises(r2.R2Error, match="production"):
        r2.client()


# --- what `build --missing-in-bucket` selects -------------------------------


def test_missing_in_bucket_skips_what_is_published() -> None:
    published = {f.path for f in CATALOG.fixtures() if not f.expected_drift}
    chosen = build_module.select(
        CATALOG, selection=Selection.MISSING_IN_BUCKET, in_bucket=lambda: published
    )
    assert not [f for f in chosen if f.path in published]


def test_missing_in_bucket_never_selects_an_expected_drift_path() -> None:
    """Rebuilding one here would produce bytes the manifest does not describe, and
    `manifest check` would then fail on a fixture the deploy was never going to upload.
    The carry-forward artifact is the only source for these (docs/09 §3.2 gate 2)."""
    chosen = build_module.select(
        CATALOG, selection=Selection.MISSING_IN_BUCKET, in_bucket=nothing_published
    )
    assert not [f for f in chosen if f.expected_drift]


def test_missing_in_bucket_still_selects_everything_else() -> None:
    """Negative control: a selection that returned nothing would pass both tests above."""
    chosen = build_module.select(
        CATALOG, selection=Selection.MISSING_IN_BUCKET, in_bucket=nothing_published
    )
    assert len(chosen) > 100


def test_missing_in_bucket_without_a_listing_refuses_rather_than_building_everything() -> None:
    """Falling back to `--all` would rebuild the whole catalog on a deploy runner —
    including the paths that must never be rebuilt there."""
    with pytest.raises(BuildError, match="bucket listing"):
        build_module.select(CATALOG, selection=Selection.MISSING_IN_BUCKET)


# --- the lock gate reads the committed file, and says so --------------------


def test_the_committed_lock_rules_cover_every_catalogued_prefix() -> None:
    covered = {rule["prefix"] for rule in locks.committed_rules() if rule["enabled"]}
    needed = {f"{fixture.format}/" for fixture in CATALOG.fixtures()}
    assert not needed - covered


def test_the_lock_gate_is_what_stops_a_publish_to_an_uncovered_prefix() -> None:
    """Negative control for the test above: with the rule removed, the gate fires."""
    rules = [rule for rule in locks.committed_rules() if rule["prefix"] != "pdf/"]
    assert _unlocked(["pdf/a4-1page.pdf"], rules) == ["pdf/"]
    assert _unlocked(["pdf/a4-1page.pdf"], locks.committed_rules()) == []


def _unlocked(keys: list[str], rules: list[dict[str, Any]]) -> list[str]:
    from loremfile.infra.upload import unlocked_prefixes  # noqa: PLC0415 - local to the control

    return unlocked_prefixes(keys, rules)


# --- the launch set reconciles ----------------------------------------------

#: `docs/05` §9 and ADR-024. The launch set is an explicit list, not a query.
LAUNCH_SET = 228

#: Rows M3.7 (archives, fonts, mail, calendar, cert, wasm, web) and M3.8 (edge) still
#: have to add. Maintained by hand **on purpose**: it is the one number that cannot be
#: derived from the repository, so the test turns "someone added fixtures without
#: thinking about the launch scope" into a failing build rather than a slow drift.
#:
#: It is zero as of M3.8: every row `05` §9 names is now in the catalog. It stays here
#: rather than being deleted, because the next fixture added outside the launch set has
#: to make that explicit — a catalogued row with nothing to decrement means the launch
#: set itself is changing, which is a `05` §9 and ADR-024 decision.
REMAINING_M37_M38 = 0  # M3.7 and M3.8 are catalogued; §9 is fully enumerated

#: Fixtures catalogued after launch day, listed one by one in `05` §9. The launch set is
#: a historical number and does not move; this is how the catalog grows without blurring it.
AFTER_LAUNCH = (
    "csv/people-10-quoted-commas.csv",
    "edge/pdf-zip-polyglot.pdf",
    "edge/gif-zip-polyglot.gif",
    "csv/people-10-crlf.csv",
    "heic/640x480.heic",
    "pdf/form-fields-1page.pdf",
    "xlsx/3sheets-with-formulas.xlsx",
    "jpg/exif-orientation-8-640x480.jpg",
    "mp4/non-faststart-720p-5s.mp4",
    "zip/zip64-70000-empty-files.zip",
    "pdf/scanned-1page.pdf",
    "docx/with-tracked-changes.docx",
    "txt/utf16be-no-bom.txt",
    "m4a/aac-64k-44k-30s.m4a",
    "opus/cbr-32k-30s.opus",
    "wav/sine-440hz-3s-48k-24bit-stereo.wav",
    "md/long-with-toc-and-footnotes.md",
    "docx/anchored-image-with-alt-text.docx",
    "hls/360p-10s/index.m3u8",
    "hls/360p-10s/seg-000.ts",
    "hls/360p-10s/seg-001.ts",
    "hls/360p-10s/seg-002.ts",
    "hls/360p-10s/seg-003.ts",
    "hls/360p-10s/seg-004.ts",
    "hls/multi-bitrate/master.m3u8",
    "jpg/cmyk-640x640.jpg",
    # 1.9.0: four variants each on three single-fixture format pages.
    "ogg/flac-10s.ogg",
    "ogg/vorbis-mono-22k-10s.ogg",
    "ogg/vorbis-cover-art-10s.ogg",
    "ogg/chained-2-streams-10s.ogg",
    "tiff/lzw-640x480.tiff",
    "tiff/multipage-3pages.tiff",
    "tiff/16bit-gray-big-endian-640x480.tiff",
    "tiff/cmyk-640x480.tiff",
    "arrow/people-1000-zstd.arrow",
    "arrow/people-1000.arrows",
    "arrow/people-1000-10-batches.arrow",
    "arrow/all-types.arrow",
    # 1.10.0: four files each for wav, parquet and pptx, three for mkv (its fourth ships alone).
    "wav/sine-440hz-3s-44k-32bit-float-stereo.wav",
    "wav/with-list-chunk-3s.wav",
    "wav/sine-440hz-3s-44k-8bit-stereo.wav",
    "wav/sine-440hz-3s-44k-16bit-mono.wav",
    "mkv/multi-audio-2-tracks-720p-5s.mkv",
    "mkv/with-subtitles-720p-5s.mkv",
    "mkv/with-chapters-720p-5s.mkv",
    "parquet/nested-types.parquet",
    "parquet/people-1000-zstd.parquet",
    "parquet/people-1000-gzip.parquet",
    "parquet/people-1000-10-row-groups.parquet",
    "pptx/with-chart.pptx",
    "pptx/with-table.pptx",
    "pptx/with-hidden-slide.pptx",
    "pptx/aspect-4-3-5slides.pptx",
    # 1.11.0: the fourth mkv file, alone because it is expected_drift (docs/11 §7.9b).
    "mkv/vp9-opus-720p-5s.mkv",
    # 1.12.0: the phase-1 document rows that were not in the launch set (docs/05 §3.1, §3.5).
    "pdf/a4-100pages.pdf",
    "pdf/mixed-sizes-3pages.pdf",
    "pdf/a4-with-links-1page.pdf",
    "pdf/a4-with-outline-5pages.pdf",
    "pdf/a4-rotated-90-1page.pdf",
    "pdf/a4-latin1-accents-1page.pdf",
    "docx/10pages.docx",
    "docx/with-headers-footers.docx",
    "docx/with-headings-and-toc.docx",
    "docx/with-comments.docx",
    "docx/unicode-multilingual.docx",
    "xlsx/1sheet-100k-rows.xlsx",
    "xlsx/3sheets.xlsx",
    "xlsx/unicode-strings.xlsx",
    "xlsx/with-chart.xlsx",
    "xlsx/with-frozen-header-and-autofilter.xlsx",
    "xlsx/with-images.xlsx",
    "xlsx/with-merged-cells.xlsx",
    "pptx/10mb.pptx",
    "pptx/with-images.pptx",
    "pptx/with-notes.pptx",
    "pptx/with-table-and-chart.pptx",
    "rtf/with-table-and-formatting.rtf",
    "epub/epub2-3chapters.epub",
    "epub/with-images.epub",
    # 1.13.0: the phase-1 image rows that were not in the launch set (docs/05 §3.2).
    "png/3840x2160.png",
    "png/indexed-8bit-256x256.png",
    "png/16bit-256x256.png",
    "png/interlaced-512x512.png",
    "png/10mb.png",
    "jpg/grayscale-640x480.jpg",
    "jpg/quality-10-640x480.jpg",
    "jpg/exif-orientation-1-640x480.jpg",
    "jpg/exif-orientation-3-640x480.jpg",
    "jpg/exif-gps-640x480.jpg",
    "gif/static-256x256.gif",
    "gif/transparent-256x256.gif",
    "webp/lossless-640x480.webp",
    "webp/animated-10frames-256x256.webp",
    "avif/alpha-256x256.avif",
    "svg/text-and-gradient.svg",
    "svg/viewbox-responsive.svg",
    "svg/icons-24x24.svg",
    # 1.14.0: the phase-1 video rows that were not in the launch set (docs/05 §3.3).
    "mp4/720p-30s.mp4",
    "mp4/1080p-60s.mp4",
    "mp4/4k-5s.mp4",
    "mp4/square-720x720-5s.mp4",
    "mp4/60fps-720p-5s.mp4",
    "mp4/rotated-90-metadata-720p-5s.mp4",
    "webm/1080p-10s-vp9.webm",
    "webm/720p-5s-vp8.webm",
    "webm/alpha-vp9-512x512-5s.webm",
    # 1.16.0: the phase-1 audio rows that were not in the launch set (docs/05 §3.4).
    "mp3/sweep-20-20khz-10s.mp3",
    "mp3/noise-white-5s.mp3",
    "mp3/128kbps-30s.mp3",
    "mp3/320kbps-30s.mp3",
    "mp3/vbr-v2-30s.mp3",
    "mp3/mono-22khz-64kbps-30s.mp3",
    "wav/sine-440hz-3s-8k-8bit-mono.wav",
    "wav/sine-440hz-3s-96k-32bit-float.wav",
    "wav/silence-5s.wav",
    "wav/100mb.wav",
    "flac/24bit-96k-10s.flac",
    "jpg/exif-orientation-6-640x480-v2.jpg",
)


def test_the_launch_set_still_adds_up() -> None:
    originals = {f.path for f in CATALOG.fixtures() if f.generator != ALIAS_GENERATOR}
    active = {p for p in originals if CATALOG.by_path[p].status is Status.ACTIVE}
    assert set(AFTER_LAUNCH) <= originals, "control: the post-launch rows are catalogued"
    assert len(active) - len(AFTER_LAUNCH) + REMAINING_M37_M38 == LAUNCH_SET, (
        f"{len(active)} catalogued less {len(AFTER_LAUNCH)} added after launch, plus "
        f"{REMAINING_M37_M38} remaining != {LAUNCH_SET}. A fixture added after launch is "
        "named in AFTER_LAUNCH and listed in docs/05 §9; the launch set itself is a "
        "docs/05 §9 and ADR-024 decision, not a test edit."
    )


def test_every_catalogued_fixture_is_in_the_manifest() -> None:
    """228 in the manifest, none withheld. The five `expected_drift` rows entered with the
    entries of the CI run whose artifact holds their bytes (docs/11 §7.9b)."""
    manifest = json.loads((Path(__file__).resolve().parents[2] / "manifest.json").read_text())
    published = {e["path"] for e in manifest["fixtures"]}
    catalogued = {f.path for f in CATALOG.fixtures()}
    files = {
        e["path"]
        for e in manifest["fixtures"]
        if e["status"] == "active" and e["generator"] != ALIAS_GENERATOR
    }

    assert published == catalogued
    assert len(files) - len(AFTER_LAUNCH) + REMAINING_M37_M38 == LAUNCH_SET
    assert not [f.path for f in CATALOG.fixtures() if f.awaiting_publication]
    assert {f.path for f in CATALOG.fixtures() if f.expected_drift} <= published


# --- the staged first publish -----------------------------------------------


def test_only_narrows_the_plan_so_the_gates_still_cover_what_is_written() -> None:
    """A staged publish must not be a weaker pass. `--only` filters the entries *before*
    the plan is built, so the lock gate and the carry-forward gate run over exactly the
    keys about to be written."""
    entries = [
        {"path": "pdf/minimal.pdf", "sha256": "a" * 64, "bytes": 1},
        {"path": "png/1x1.png", "sha256": "b" * 64, "bytes": 1},
    ]
    assert [e["path"] for e in cli._restrict(entries, ("png/1x1.png",))] == ["png/1x1.png"]
    assert cli._restrict(entries, ()) == entries


def test_only_refuses_a_path_the_manifest_does_not_hold() -> None:
    """Ignoring it would report success over an empty selection: "verified 0 of the paths
    you named" and "verified them all" render identically in a summary line."""
    entries = [{"path": "pdf/minimal.pdf", "sha256": "a" * 64, "bytes": 1}]
    with pytest.raises(ValueError, match="not in the manifest"):
        cli._restrict(entries, ("pdf/typo.pdf",))


def test_the_staged_set_named_in_the_docs_exists_and_spans_the_header_branches() -> None:
    """`docs/09` §3.2's staged set is only useful if it exercises both sides of the CSP
    asymmetry and the charset'd and binary content types. If a path is ever renamed, this
    fails here rather than in a dispatch that half-publishes."""
    manifest = json.loads((Path(__file__).resolve().parents[2] / "manifest.json").read_text())
    by_path = {e["path"]: e for e in manifest["fixtures"]}
    for path in STAGED_FIRST_PUBLISH:
        assert path in by_path, path

    mimes = {by_path[p]["mime"] for p in STAGED_FIRST_PUBLISH}
    assert any(m.startswith("image/svg") for m in mimes), "a markup fixture, for the sandbox CSP"
    assert "application/pdf" in mimes, "a PDF, which must carry no CSP at all"
    assert any("charset=utf-8" in m for m in mimes), "a type whose charset is part of it"
    assert "application/octet-stream" in mimes
    assert len({p.split("/")[0] for p in STAGED_FIRST_PUBLISH}) >= 8, "several families"


def test_the_staged_set_stays_under_the_multipart_threshold() -> None:
    """Deliberate. Multipart is a separate untested path — `upload_file` splits at 16 MiB
    and sets the metadata at initiate rather than on each part — so it gets its own stage
    with one object, not a first stage with ten."""
    manifest = json.loads((Path(__file__).resolve().parents[2] / "manifest.json").read_text())
    by_path = {e["path"]: e for e in manifest["fixtures"]}
    assert all(by_path[p]["bytes"] < MULTIPART_THRESHOLD for p in STAGED_FIRST_PUBLISH)
    assert by_path[MULTIPART_PROBE]["bytes"] > MULTIPART_THRESHOLD

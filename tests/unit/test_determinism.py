"""M1.7: the determinism guard actually pins what it claims to (docs/06 §4)."""

from __future__ import annotations

import datetime as dt
import hashlib
import os
import random
import re
import secrets
import tempfile
import time
import uuid
from pathlib import Path

import pytest

from loremfile.build import fixtures_dir, load_generators
from loremfile.catalog import Catalog
from loremfile.config import SOURCE_DATE_EPOCH
from loremfile.generators.base import REGISTRY, GeneratorContext
from loremfile.util.determinism import (
    FIXED_DATETIME,
    SeededByteStream,
    assert_environment,
    deterministic,
    seed_for,
)


def sample() -> tuple[object, ...]:
    """One draw from every source the guard is supposed to control."""
    return (
        os.urandom(16),
        secrets.token_bytes(8),
        str(uuid.uuid4()),
        random.random(),
        random.randint(0, 10**9),
        random.getrandbits(64),
        time.time(),
        time.time_ns(),
        dt.datetime.now().isoformat(),
        dt.datetime.now(dt.UTC).isoformat(),
        dt.datetime.utcnow().isoformat(),
    )


def test_same_seed_gives_identical_draws() -> None:
    with deterministic(seed_for("bin/1mb.bin")):
        first = sample()
    with deterministic(seed_for("bin/1mb.bin")):
        second = sample()
    assert first == second


def test_different_paths_give_different_draws() -> None:
    with deterministic(seed_for("bin/1mb.bin")):
        first = sample()
    with deterministic(seed_for("bin/2mb.bin")):
        second = sample()
    assert first != second


def test_clocks_report_the_epoch() -> None:
    with deterministic(seed_for("x/y.bin")):
        assert time.time() == float(SOURCE_DATE_EPOCH)
        assert time.time_ns() == SOURCE_DATE_EPOCH * 1_000_000_000
        assert dt.datetime.now(dt.UTC) == FIXED_DATETIME
        assert dt.datetime.now().year == 2020
        assert dt.datetime.utcnow().isoformat() == "2020-01-01T00:00:00"


def test_datetime_arithmetic_still_works_inside_the_patch() -> None:
    """Libraries do arithmetic on now(); the subclass must behave like a datetime."""
    with deterministic(seed_for("x/y.bin")):
        later = dt.datetime.now(dt.UTC) + dt.timedelta(days=1)
        assert later.isoformat().startswith("2020-01-02")
        assert isinstance(dt.datetime.now(dt.UTC), dt.datetime)


def test_patches_are_removed_on_exit() -> None:
    with deterministic(seed_for("x/y.bin")):
        pinned = time.time()
    assert time.time() != pinned, "the clock must run again outside the block"
    assert os.urandom(8) != os.urandom(8), "urandom must be real again"


def test_patches_are_removed_even_after_an_exception() -> None:
    with pytest.raises(RuntimeError, match="boom"), deterministic(seed_for("x/y.bin")):
        raise RuntimeError("boom")
    assert time.time() != float(SOURCE_DATE_EPOCH)


def test_uuid4_is_reproducible_and_well_formed() -> None:
    with deterministic(seed_for("x/y.bin")):
        first = uuid.uuid4()
    with deterministic(seed_for("x/y.bin")):
        second = uuid.uuid4()
    assert first == second
    assert first.version == 4


def test_seed_is_sha256_of_the_prefixed_path() -> None:
    assert seed_for("pdf/a4-3pages.pdf") == hashlib.sha256(b"loremfile:pdf/a4-3pages.pdf").digest()
    assert len(seed_for("x")) == 32


# --- the byte stream -------------------------------------------------------


def test_stream_is_reproducible_and_endless() -> None:
    assert SeededByteStream(b"seed").read(1000) == SeededByteStream(b"seed").read(1000)
    assert len(SeededByteStream(b"seed").read(100_000)) == 100_000


def test_stream_is_continuous_across_reads() -> None:
    """Reading 10 then 10 must equal reading 20; otherwise buffering loses bytes."""
    split = SeededByteStream(b"seed")
    joined = SeededByteStream(b"seed")
    assert split.read(10) + split.read(10) == joined.read(20)


def test_stream_crosses_its_internal_block_boundary_cleanly() -> None:
    split = SeededByteStream(b"seed")
    joined = SeededByteStream(b"seed")
    assert split.read(4095) + split.read(4095) == joined.read(8190)


def test_stream_rejects_a_negative_size() -> None:
    with pytest.raises(ValueError, match="negative"):
        SeededByteStream(b"seed").read(-1)


def test_different_seeds_diverge() -> None:
    assert SeededByteStream(b"a").read(32) != SeededByteStream(b"b").read(32)


# --- the container environment --------------------------------------------


def test_environment_matches_the_image() -> None:
    """PYTHONHASHSEED cannot be set from inside a running interpreter, so it is the
    image's job; this asserts the image did it."""
    problems = assert_environment()
    assert not problems, "; ".join(problems)


# --- docs/06 §4's library determinism claims -------------------------------
#
# Every claim in that table is an assumption about a third-party library's internals.
# One of them was simply wrong — fastavro draws its sync marker from a compiled C
# extension, below the layer this guard patches — so the table is only worth anything
# if each verified row has a run-twice test standing behind it. These two tests make the
# document and the suite check each other: a verified claim with no proving fixture in
# the parametrisation fails, and a proving fixture that is not in the table fails too.

#: Proving fixtures for the rows docs/06 §4 marks verified. Adding a row to that table
#: without adding its path here fails `test_every_verified_claim_has_a_proving_test`.
PROVING_FIXTURES = [
    "avro/people-1000.avro",
    "avif/640x480.avif",
    "pdf/a4-encrypted-1page.pdf",
    "parquet/people-1000.parquet",
    "png/640x480.png",
    "sqlite/people-1000.sqlite",
    "kmz/placemarks-10.kmz",
    "docx/1page.docx",
    "xlsx/1sheet-10rows.xlsx",
    "pptx/1slide.pptx",
    "mp3/with-id3v2-tags-3s.mp3",
    "ogg/vorbis-cover-art-10s.ogg",
    "arrow/people-1000-zstd.arrow",
    "mp4/360p-5s.mp4",
    # M3.7: the AES salt comes from Cryptodome, which the guard now patches too.
    "zip/aes256-password-loremfile.zip",
    # M3.7: 7z stores a timestamp per entry; the generator stages files at the epoch.
    "7z/3-text-files.7z",
    # Catalog 1.5.0: x265 through heif-enc, and pypdf as a writer for the first time.
    "heic/640x480.heic",
    "pdf/form-fields-1page.pdf",
    # Catalog 1.10.0: XlsxWriter's clock, which the guard does not reach, pinned by hand.
    "pptx/with-chart.pptx",
    # Catalog 1.14.0: a geq-drawn alpha plane through libvpx-vp9, and VP8 with Vorbis.
    "webm/alpha-vp9-512x512-5s.webm",
    # Catalog 1.16.0: aevalsrc's sweep (libm's sin). The noise and the 24-bit FLAC are built twice
    # in test_catalog_1_16.py.
    "mp3/sweep-20-20khz-10s.mp3",
]

CLAIMS = (
    ("fastavro", "avro/people-1000.avro", "2026-09-07"),
    ("avifenc", "avif/640x480.avif", "2026-09-07"),
    ("fpdf2", "pdf/a4-encrypted-1page.pdf", "2026-09-08"),
    ("pyarrow", "parquet/people-1000.parquet", "2026-09-07"),
    ("pyarrow (IPC compression)", "arrow/people-1000-zstd.arrow", "2026-10-16"),
    ("XlsxWriter (chart data in python-pptx)", "pptx/with-chart.pptx", "2026-10-22"),
    ("Pillow", "png/640x480.png", "2026-09-07"),
    ("SQLite", "sqlite/people-1000.sqlite", "2026-09-07"),
    ("util.zipnorm", "kmz/placemarks-10.kmz", "2026-09-07"),
    ("pyzipper", "zip/aes256-password-loremfile.zip", "2026-09-16"),
    ("py7zr", "7z/3-text-files.7z", "2026-09-16"),
    ("cryptography", "pem/self-signed-ed25519-cert.pem", "unverified, no proving test yet"),
    ("mutagen", "mp3/with-id3v2-tags-3s.mp3", "2026-09-09"),
    ("mutagen (Ogg Vorbis)", "ogg/vorbis-cover-art-10s.ogg", "2026-10-16"),
    ("ffmpeg", "mp4/360p-5s.mp4", "2026-09-09"),
    (
        "ffmpeg (VP8 with Vorbis, VP9 with an alpha plane, the display matrix)",
        "webm/alpha-vp9-512x512-5s.webm",
        "2026-11-13",
    ),
    (
        "ffmpeg (a sweep from aevalsrc, seeded noise from anoisesrc, 24-bit FLAC)",
        "mp3/sweep-20-20khz-10s.mp3",
        "2026-11-14",
    ),
    ("python-docx", "docx/1page.docx", "2026-09-08"),
    ("openpyxl", "xlsx/1sheet-10rows.xlsx", "2026-09-08"),
    ("python-pptx", "pptx/1slide.pptx", "2026-09-08"),
    ("heif-enc (libheif 1.15.1, x265 3.5)", "heic/640x480.heic", "2026-10-07"),
    ("pypdf (as a writer)", "pdf/form-fields-1page.pdf", "2026-11-09"),
)


@pytest.mark.container
@pytest.mark.parametrize("path", PROVING_FIXTURES)
def test_proving_fixture_reproduces_byte_for_byte(path: str) -> None:
    """The run-twice test that turns each verified claim into evidence.

    Marked `container` because some of these need tools that only exist in the pinned
    image — `avifenc` above all, whose single-threaded invocation is the claim.
    """
    load_generators()
    catalog = Catalog.load()
    entry = catalog.by_path[path]
    workdir = Path(tempfile.mkdtemp())

    def resolve(dependency: str) -> bytes:
        """Published bytes for a fixture this one is built from, as the build supplies."""
        source = fixtures_dir() / dependency
        if not source.is_file():
            pytest.skip(f"run `loremfile build --only {dependency}` first")
        return source.read_bytes()

    def once() -> bytes:
        context = GeneratorContext(path=path, workdir=workdir)
        context._dependency = resolve
        with deterministic(context.seed):
            out = REGISTRY.get(entry.generator)(context, **entry.params)
        return out if isinstance(out, bytes) else out.read_bytes()

    assert once() == once()


def test_the_claims_table_is_present_and_populated() -> None:
    assert len(CLAIMS) >= 10, "CLAIMS lost rows"


def test_every_verified_claim_has_a_proving_test() -> None:
    """A verified claim without a run-twice test is just an assertion in prose."""
    missing = [
        f"{library} -> {path}"
        for library, path, verified in CLAIMS
        if "unverified" not in verified.lower() and path not in PROVING_FIXTURES
    ]
    assert not missing, (
        "CLAIMS marks these verified but no proving fixture is parametrised in "
        "PROVING_FIXTURES:\n  " + "\n  ".join(missing)
    )


def test_no_proving_fixture_is_orphaned() -> None:
    """The reverse direction: a test claiming to prove a row the table does not have."""
    paths = {path for _, path, _ in CLAIMS}
    orphans = [path for path in PROVING_FIXTURES if path not in paths]
    assert not orphans, f"not named in CLAIMS: {orphans}"


def test_unverified_claims_say_what_they_wait_for() -> None:
    """An unverified row has to say what it is waiting for, or it is never checked."""
    vague = [
        library
        for library, _, verified in CLAIMS
        if "unverified" in verified.lower() and not re.fullmatch(r"unverified, \S.*", verified)
    ]
    assert not vague, f"unverified without saying what it waits for: {vague}"


def test_unverified_claims_have_no_proving_test_yet() -> None:
    """Guards against quietly marking a row verified by adding it to the list only."""
    premature = [
        f"{library} -> {path}"
        for library, path, verified in CLAIMS
        if "unverified" in verified.lower() and path in PROVING_FIXTURES
    ]
    assert not premature, (
        "these are parametrised as proven but CLAIMS still says unverified; "
        "update it in the same pull request:\n  " + "\n  ".join(premature)
    )

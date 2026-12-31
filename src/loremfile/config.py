"""Single source of truth for hosts, limits and the fixed build clock.

Every module reads from here; nothing else hard-codes the host.
"""

from __future__ import annotations

from pathlib import Path
from typing import Final

from loremfile import __version__

OWNER: Final = "kumarprabhashanand"
SITE_HOST: Final = "loremfile.dev"
BASE_URL: Final = f"https://{SITE_HOST}/"
BUCKET: Final = "loremfile-public"

SOURCE_DATE_EPOCH: Final = 1577836800

MAX_FIXTURE_BYTES: Final = 100_000_000
MAX_TOTAL_BYTES: Final = 8_000_000_000
APPROX_TOLERANCE: Final = 0.05

FIXTURE_CACHE_CONTROL: Final = "public, max-age=31536000, immutable, no-transform"
SITE_CACHE_CONTROL: Final = "public, max-age=300, must-revalidate"
ASSET_CACHE_CONTROL: Final = "public, max-age=31536000, immutable"

BUILD_DIR: Final = "build"  # build/fixtures/<path>, build/site/<key>

LICENSE: Final = "CC0-1.0"
LICENSE_URL: Final = "https://creativecommons.org/publicdomain/zero/1.0/"
SOURCE_URL: Final = f"https://github.com/{OWNER}/loremfile"
SCHEMA_VERSION: Final = 1

CATALOG_VERSION: Final = "1.18.0"
SCHEMA_URL: Final = f"{BASE_URL}schema/manifest-v{SCHEMA_VERSION}.json"

#: IndexNow's key (docs/04 §12). **Public by design, never a secret.** IndexNow checks a
#: submission by fetching `{BASE_URL}{INDEXNOW_KEY}.txt`, which anyone can read; all the key
#: allows is telling search engines that URLs on this host changed. Moved into a secret, the
#: build could not emit the file and every submission would come back 403.
INDEXNOW_KEY: Final = "6f5cebccab35f5982434418d5d001e12"

VERIFY_USER_AGENT: Final = f"loremfile-verify/{__version__} (+{BASE_URL}status)"
PROBE_USER_AGENT: Final = f"loremfile-probe/{__version__} (+{BASE_URL}status)"
COMPAT_VERSION: Final = "1"
COMPAT_USER_AGENT: Final = f"loremfile-compat/{COMPAT_VERSION} (+{BASE_URL}status)"


def with_agent(headers: dict[str, str], agent: str) -> dict[str, str]:
    """`headers` carrying `agent` as the User-Agent, unless the caller chose one.

    The legal-pages checks send other agents' strings on purpose, to see them refused, and
    those must reach the edge as written.
    """
    if any(name.lower() == "user-agent" for name in headers):
        return headers
    return {"User-Agent": agent, **headers}


def repo_root() -> Path:
    """The repository root, derived from this file's location.

    ``src/loremfile/config.py`` → three parents up. Used by the catalog and manifest
    loaders so they work the same from any working directory.
    """
    return Path(__file__).resolve().parents[2]


def catalog_dir() -> Path:
    return repo_root() / "catalog"


def manifest_path() -> Path:
    return repo_root() / "manifest.json"


def sha256sums_path() -> Path:
    return repo_root() / "sha256sums.txt"


def formats_json_path() -> Path:
    return repo_root() / "formats.json"


def toolchain_digest() -> str:
    """The pinned image reference, read from tools/TOOLCHAIN_DIGEST."""
    return (repo_root() / "tools" / "TOOLCHAIN_DIGEST").read_text(encoding="utf-8").strip()

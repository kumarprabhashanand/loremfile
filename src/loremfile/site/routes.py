"""Where each site key is served, and with which headers (docs/02 §4, ADR-032).

`key_for` mirrors `infra/rulesets/http_request_transform.json`, so `site serve`,
`verify-live` and the purge reach the same key the edge does.
"""

from __future__ import annotations

from pathlib import Path
from typing import Final
from urllib.parse import urlsplit

from loremfile.config import (
    ASSET_CACHE_CONTROL,
    BASE_URL,
    INDEXNOW_KEY,
    OWNER,
    SITE_CACHE_CONTROL,
)

#: docs/03 §4.3, as the `site_pages_headers` rule sets it.
SITE_CSP: Final = (
    "default-src 'self'; img-src 'self' data:; style-src 'self'; script-src 'self'; "
    "frame-ancestors 'none'; base-uri 'none'; form-action 'none'"
)
#: RFC 8288, on every page and on the API catalog (whose HEAD must carry it, RFC 9727 §2).
#: Registered relation types only: `sitemap` is not one, and robots.txt names the sitemap.
LINK_HEADER: Final = '</llms.txt>; rel="describedby", </.well-known/api-catalog>; rel="api-catalog"'
LEGAL_ROBOTS: Final = "noindex, nofollow, nosnippet"
#: Both edge rules match these exact paths, so the values may live nowhere else (docs/15 M4.1).
LEGAL_KEYS: Final = ("legal/imprint", "legal/privacy")
FORMAT_INDEX_DIR: Final = "_formats"
MCP_INDEX_KEY: Final = "mcp-index.json"
#: Every other key a build could write a legal page's text to, as `site_files` returns it: a
#: `legal/privacy/index.html` file becomes `legal/privacy/index`, and the Markdown twin is
#: `twin_key`. Neither edge rule matches their paths (docs/13 §3b). `legal/privacy.html` is
#: absent because on disk it is the page itself, never a second key.
LEGAL_TWINS: Final = tuple(
    twin for key in LEGAL_KEYS for twin in (f"{key}/index", f"{FORMAT_INDEX_DIR}/{key}.md")
)
#: IndexNow's key file (docs/04 §12): at the root, holding the key and nothing else. A site
#: key like any other, so the upload publishes it and nothing ever deletes it.
INDEXNOW_KEY_FILE: Final = f"{INDEXNOW_KEY}.txt"
PROBE_PREFIX: Final = "/_probe/"
DAY_CACHE_CONTROL: Final = "public, max-age=86400"
DAY_CACHED: Final = frozenset(
    {
        "favicon.ico",
        "apple-touch-icon.png",
        "assets/og.png",
        "assets/mark.svg",
        ".well-known/security.txt",
    }
)
#: Files that exist to be *shown* — a tab icon, a home-screen icon, the social card and the
#: mark — so search engines and social platforms must be able to index them. They are the
#: only dotted paths the `files_noindex` header rule excludes (`08` §5.3); a test pins the
#: rule's paths to this set so the two cannot drift apart.
DISPLAY_ASSETS: Final = frozenset(
    {"favicon.ico", "apple-touch-icon.png", "assets/og.png", "assets/mark.svg"}
)
CONTENT_TYPES: Final = {
    "json": "application/json",
    "txt": "text/plain; charset=utf-8",
    "xml": "application/xml",
    "css": "text/css; charset=utf-8",
    "js": "text/javascript; charset=utf-8",
    "svg": "image/svg+xml",
    "png": "image/png",
    "ico": "image/x-icon",
    "md": "text/markdown; charset=utf-8",
}
#: RFC 9727's well-known name has no extension, and the only content type it may carry is a
#: Linkset — with the profile that marks it as an API catalog (§4.2).
API_CATALOG_KEY: Final = ".well-known/api-catalog"
API_CATALOG_TYPE: Final = (
    'application/linkset+json; profile="https://www.rfc-editor.org/info/rfc9727"'
)
AGENT_SKILLS_INDEX_KEY: Final = ".well-known/agent-skills/index.json"
#: The only external hosts a page may link to (docs/07 §4). The package registries and the
#: MCP Registry are where the clients and the server are published (/docs/mcp, the home page).
ALLOWED_HOSTS: Final = frozenset(
    {
        "creativecommons.org",
        "llmstxt.org",
        "developers.cloudflare.com",
        "pypi.org",
        "www.npmjs.com",
        "registry.modelcontextprotocol.io",
    }
)

INSTALL_LINKS: Final = frozenset(
    {
        ("cursor", "anysphere.cursor-deeplink", "/mcp/install"),
        ("https", "vscode.dev", "/redirect/mcp/install"),
    }
)


def allowed_external(url: str) -> bool:
    parts = urlsplit(url)
    if (parts.scheme, parts.netloc, parts.path) in INSTALL_LINKS:
        return True
    if parts.scheme != "https":
        return False
    if parts.netloc == "github.com":
        repository = f"/{OWNER}/loremfile"
        return parts.path == repository or parts.path.startswith(f"{repository}/")
    return parts.netloc in ALLOWED_HOSTS


def format_index_key(fmt: str) -> str:
    return f"{FORMAT_INDEX_DIR}/{fmt}.json"


def twin_key(page_key: str) -> str:
    """A page's Markdown twin, served at `/{page}/index.md` (docs/04 §5b).

    Under `_formats/` rather than beside the page: a key under a format's locked prefix could
    never change again, and a twin changes whenever its page's copy does.
    """
    return f"{FORMAT_INDEX_DIR}/{page_key}.md"


def is_page(key: str) -> bool:
    if key == API_CATALOG_KEY:
        return False
    return key == "index.html" or "." not in key.rsplit("/", 1)[-1]


def disk_path(key: str) -> str:
    """Where a key lives under `build/site/`.

    A page key is also a prefix (`docs` and `docs/faq`), and a filesystem cannot hold a file
    and a directory under one name, so every page but the root is stored as `{key}.html`.
    """
    return key if key == "index.html" or not is_page(key) else f"{key}.html"


def key_of(relative: str) -> str:
    return relative.removesuffix(".html") if relative != "index.html" else relative


def site_files(site_dir: Path) -> dict[str, Path]:
    """Key -> file for everything under a built site directory."""
    return {
        key_of(path.relative_to(site_dir).as_posix()): path
        for path in sorted(site_dir.rglob("*"))
        if path.is_file()
    }


def public_path(key: str) -> str:
    if key == "index.html":
        return "/"
    if key.startswith(f"{FORMAT_INDEX_DIR}/") and key.endswith((".json", ".md")):
        stem, suffix = key[len(FORMAT_INDEX_DIR) + 1 :].rsplit(".", 1)
        return f"/{stem}/index.{suffix}"
    return f"/{key}"


def absolute_url(key: str) -> str:
    return f"{BASE_URL}{public_path(key)[1:]}"


def key_for(path: str) -> str:
    """The key the edge serves for a request path: the four rewrites of docs/08 §5.2.

    The last one is `wildcard_replace(path, "/*/index.*", "/_formats/${1}.${2}")`: each `*` is
    lazy and the match ignores case, so it splits at the first "/index." after the leading slash.
    """
    if path == "/":
        return "index.html"
    if path.endswith("/") and path.startswith(PROBE_PREFIX):
        return f"{path[1:]}index.html"
    if path.endswith("/"):
        return path[1:-1]
    if path.endswith(("/index.json", "/index.md")) and not path.startswith(("/_", "/.well-known/")):
        split = path.lower().find("/index.", 1)
        return f"{FORMAT_INDEX_DIR}{path[:split]}.{path[split + len('/index.') :]}"
    return path[1:]


def content_type(key: str) -> str:
    if is_page(key):
        return "text/html; charset=utf-8"
    if key.startswith("schema/") and key.endswith(".json"):
        return "application/schema+json"
    if key == API_CATALOG_KEY:
        return API_CATALOG_TYPE
    suffix = key.rsplit(".", 1)[-1]
    if suffix not in CONTENT_TYPES:
        raise ValueError(f"{key}: no content type for .{suffix} (docs/09 §5)")
    return CONTENT_TYPES[suffix]


def cache_control(key: str) -> str:
    if key in DAY_CACHED:
        return DAY_CACHE_CONTROL
    if key.startswith(("assets/", "schema/")):
        return ASSET_CACHE_CONTROL
    return SITE_CACHE_CONTROL

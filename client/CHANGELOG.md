# Changelog

All notable changes to the `loremfile` client. The files it downloads have their own
versions, published at <https://loremfile.dev/changelog>: a catalog version says what is
on the service, this one says what the client does.

## [0.3.4] - 2026-12-19

- `get` hashes a file that is already in `--dest` before it skips it. A file that differs is
  reported as `changed` and `get` exits 1; `--force` replaces it.
- A redirect is followed only to the same scheme, host and port, and checked before it is
  followed.
- The manifest is read up to 16 MiB, and a download stops as soon as it passes the size the
  manifest gives.
- The check that a file lands inside `--dest` compares resolved paths.

## [0.3.3] - 2026-12-02

- The MCP server's instructions describe what the tools return.

## [0.3.2] - 2026-11-16

- All MCP tools declare `openWorldHint: true` and describe their network read of the published manifest.

## [0.3.1] - 2026-11-13

- `get --format`, `list` and the MCP `list_fixtures` leave out the `sample.{format}` aliases, which repeat another file's bytes, so a format no longer arrives twice. `--include-aliases` brings them back; a path named outright is always fetched.

## [0.3.0] - 2026-10-15

- A `loremfile` pytest fixture for files too big to commit: `loremfile("mp4/10mb.mp4")` returns the file as a verified local path. It is cached in `.pytest_cache`, so each file is downloaded once and a filled cache needs no network. pytest loads it wherever the client is installed, and it does nothing until a test asks for it. Still no dependencies.

## [0.2.0] - 2026-10-07

- `loremfile mcp`: an MCP server on stdio with three read-only tools, `list_fixtures`, `describe_fixture` and `verify_file`, the same as the npm package's. It returns URLs and metadata, never file bytes, and speaks protocol 2026-07-28 and 2025-11-25; `uvx loremfile mcp` runs it without an install.

## [0.1.1] - 2026-10-01

- `verify` hashes a file a megabyte at a time instead of reading all of it into memory.
- `LOREMFILE_BASE_URL` checks the parsed host, so `http://127.0.0.1:1@other.host/` is refused.

## [0.1.0] - 2026-09-28

- First release: `loremfile get`, `list` and `verify`, every download checked against the
  published SHA-256 before it is written.
- Standard library only, Python 3.11 to 3.14, on Linux, macOS and Windows.

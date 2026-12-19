An agent that writes tests often needs a real file to test with. loremfile runs as a Model
Context Protocol server, so the agent can ask for one.

It can find a fixture, read its URL and measured properties, and check a file it already has.
The server returns URLs and metadata. It never returns file bytes. The agent, or your test,
fetches the URL.

The local server talks over stdio. It reads the manifest once per process from loremfile.dev.
There is also a [remote server](#is-there-a-remote-server).

## How do I set it up?

With Node, the [npm package](https://www.npmjs.com/package/loremfile) runs the server:

```json
{ "mcpServers": { "loremfile": { "command": "npx", "args": ["-y", "loremfile", "mcp"] } } }
```

With Python, `uvx` runs the [PyPI package](https://pypi.org/project/loremfile/) without an
install:

```json
{ "mcpServers": { "loremfile": { "command": "uvx", "args": ["loremfile", "mcp"] } } }
```

To pin a release, run `npx -y loremfile@0.2.4 mcp` or `uvx loremfile==0.3.4 mcp`. In the
configs above, that is `"loremfile@0.2.4"` or `"loremfile==0.3.4"` in place of `"loremfile"`.

Both are the same server, tool for tool. The two packages ship one tool definition file. It
speaks protocol `2026-07-28` and `2025-11-25`, so clients of either era work.

## What can the agent ask for?

There are three tools. All three are read-only.

| Tool | Arguments | Returns |
|---|---|---|
| `list_fixtures` | `format`, `tag`, `max_bytes`, `limit`, `offset` | One page of published fixtures, each with `path`, `url`, `format`, `mime`, `bytes`, `tags` and `description`, plus `total` and `next_offset`. |
| `describe_fixture` | `path` | One fixture's manifest entry: `url`, `mime`, `bytes`, `sha256`, `size_class`, `tags`, `description`, `props` and `added_in`. |
| `verify_file` | `path`, `file` | Whether a local file is the published one: `ok`, `changed` or `missing`, with both hashes and sizes. The file is read to hash it and goes nowhere. |

## Is there a remote server?

Yes, at `https://mcp.loremfile.dev/mcp`. It speaks Streamable HTTP and needs no sign-in. In
Claude Code:

```sh
claude mcp add --transport http loremfile https://mcp.loremfile.dev/mcp
```

In Codex:

```sh
codex mcp add loremfile --url https://mcp.loremfile.dev/mcp
```

In the Claude app, on claude.ai or the desktop, open Customize, then Connectors. Click
**+ Add**, choose **Add custom connector**, paste the URL, click **Continue**, then **Add**.

It has `list_fixtures` and `describe_fixture`. `verify_file` reads a file on your machine, so
only the local server has it.

The remote server is best effort. It may be slow, limited or unavailable at any time. If your
tests must not depend on it, use the local server or fetch the file URLs directly: the files
do not go through it.

## Is it listed anywhere?

Yes. The server is listed in the
[MCP Registry](https://registry.modelcontextprotocol.io/v0/servers?search=io.github.kumarprabhashanand/loremfile)
as `io.github.kumarprabhashanand/loremfile`. The listing points at the npm and PyPI packages
above.

No agent? The same files are a URL away. See [getting started](/docs/getting-started).

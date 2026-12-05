from __future__ import annotations

import base64
import html
import json
import re
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from loremfile import config
from loremfile.site import build, routes

PANELS = {
    "connect-claude-code": "Claude Code",
    "connect-codex": "Codex",
    "connect-cursor": "Cursor",
    "connect-vscode": "VS Code",
    "connect-claude-app": "Claude app",
    "connect-other": "Any other agent",
}
COPIES = {
    "connect-claude-code": [build.CLAUDE_CODE_COMMAND, build.CHECK_PROMPT],
    "connect-codex": [build.CODEX_COMMAND, build.CHECK_PROMPT],
    "connect-cursor": [build.CHECK_PROMPT],
    "connect-vscode": [build.CHECK_PROMPT],
    "connect-claude-app": [build.REMOTE_MCP, build.CHECK_PROMPT],
    "connect-other": [build.SETUP_LINE, build.CHECK_PROMPT],
}
HOSTS = {"index.html": 3, "docs/mcp": 2}
PANEL = re.compile(r'<div class="connect-panel" id="([^"]+)">(.*?)</div>', re.S)
FENCE = re.compile(r"^```[a-z]*\n(.*?)\n```$", re.S | re.M)


def panels(page: str) -> dict[str, str]:
    return dict(PANEL.findall(page))


def attributes(text: str, name: str) -> list[str]:
    return [html.unescape(value) for value in re.findall(rf'{name}="([^"]*)"', text)]


def shown(text: str) -> list[str]:
    return [html.unescape(value) for value in re.findall(r"<code>(.*?)</code>", text, re.S)]


def remote_section() -> str:
    text = (config.repo_root() / "site" / "content" / "pages" / "mcp.md").read_text("utf-8")
    return text.split("## Is there a remote server?\n", 1)[1].split("\n## ", 1)[0]


def test_the_block_is_on_the_home_and_mcp_pages_only(pages: dict[str, str]) -> None:
    carrying = sorted(key for key, text in pages.items() if 'class="connect"' in text)
    assert carrying == sorted(HOSTS)
    for key in HOSTS:
        assert list(panels(pages[key])) == list(PANELS), key


def test_every_panel_has_its_own_heading_one_level_under_the_block(
    pages: dict[str, str],
) -> None:
    for key, level in HOSTS.items():
        page = pages[key]
        assert f'<h{level} id="connect-heading">Connect your agent</h{level}>' in page, key
        for panel, name in PANELS.items():
            heading = f'<h{level + 1} class="connect-name">{name}</h{level + 1}>'
            assert panels(page)[panel].lstrip().startswith(heading), (key, panel)


def test_the_block_sits_where_the_brief_puts_it(pages: dict[str, str]) -> None:
    home = pages["index.html"]
    agents = home.index('id="agents-heading"')
    llms = home.index('Read <a href="/llms.txt">')
    assert agents < home.index('class="connect"') < llms
    mcp = pages["docs/mcp"]
    assert mcp.index("<h1>") < mcp.index('class="connect"') < mcp.index('<div class="prose">')


def test_each_copy_button_copies_the_text_its_panel_shows(pages: dict[str, str]) -> None:
    for key in HOSTS:
        found = panels(pages[key])
        for panel, expected in COPIES.items():
            text = found[panel]
            copies = attributes(text, "data-copy")
            assert copies == expected, (key, panel)
            assert all(copy in shown(text) for copy in copies), (key, panel)
            labels = attributes(text, "data-label")
            assert len(labels) == len(copies), (key, panel)
            assert all(label and label not in copies for label in labels), (key, panel)
            assert "Then ask it:" in text, (key, panel)


def test_the_check_and_the_local_fallback_are_the_constants(pages: dict[str, str]) -> None:
    for key in HOSTS:
        page = pages[key]
        assert page.count('data-label="the check prompt"') == len(PANELS)
        for command in build.LOCAL_MCP_COMMANDS:
            assert f"<code>{command}</code>" in page, key
        assert "The remote server is best effort." in page


def test_the_manual_json_is_shown_under_each_install_link(pages: dict[str, str]) -> None:
    for key in HOSTS:
        found = panels(pages[key])
        assert build.CURSOR_JSON in shown(found["connect-cursor"])
        assert build.VSCODE_JSON in shown(found["connect-vscode"])
        assert json.loads(build.CURSOR_JSON) == {
            "mcpServers": {"loremfile": {"url": build.REMOTE_MCP}}
        }
        assert json.loads(build.VSCODE_JSON) == {
            "servers": {"loremfile": {"type": "http", "url": build.REMOTE_MCP}}
        }


def install_links(page: str) -> list[str]:
    return [html.unescape(href) for href in re.findall(r'<a class="install" href="([^"]+)"', page)]


def test_the_install_links_decode_to_the_remote_server(pages: dict[str, str]) -> None:
    for key in HOSTS:
        cursor, vscode = install_links(pages[key])
        parts = urlsplit(cursor)
        assert (parts.scheme, parts.netloc, parts.path) == (
            "cursor",
            "anysphere.cursor-deeplink",
            "/mcp/install",
        )
        query = parse_qs(parts.query, strict_parsing=True)
        assert query["name"] == ["loremfile"]
        assert json.loads(base64.b64decode(query["config"][0], validate=True)) == {
            "url": build.REMOTE_MCP
        }
        parts = urlsplit(vscode)
        assert (parts.scheme, parts.netloc, parts.path) == (
            "https",
            "vscode.dev",
            "/redirect/mcp/install",
        )
        query = parse_qs(parts.query, strict_parsing=True)
        assert query["name"] == ["loremfile"]
        assert json.loads(query["config"][0]) == {"type": "http", "url": build.REMOTE_MCP}
        assert all(routes.allowed_external(link) for link in (cursor, vscode))


def test_agent_setup_is_built_as_markdown_from_the_constants(site_keys: dict[str, Path]) -> None:
    assert build.AGENT_SETUP_KEY in site_keys
    assert routes.content_type(build.AGENT_SETUP_KEY) == "text/markdown; charset=utf-8"
    text = site_keys[build.AGENT_SETUP_KEY].read_text("utf-8")
    assert text.encode() == build.agent_setup()
    assert "\n## Run the command for the agent you are\n" in text
    for value in (
        build.CLAUDE_CODE_COMMAND,
        build.CODEX_COMMAND,
        build.CURSOR_JSON,
        build.VSCODE_JSON,
        build.REMOTE_MCP,
        *build.LOCAL_MCP_COMMANDS,
        build.CHECK_PROMPT,
    ):
        assert value in text, value
    url = urlsplit(build.SETUP_LINE.split()[1])
    assert routes.key_for(url.path) == build.AGENT_SETUP_KEY


def test_agent_setup_is_in_llms_txt_and_not_in_the_sitemap(site_keys: dict[str, Path]) -> None:
    url = routes.absolute_url(build.AGENT_SETUP_KEY)
    sitemap = site_keys["sitemap.xml"].read_text("utf-8")
    assert routes.absolute_url("docs/mcp") in sitemap, "control: the sitemap lists pages"
    assert build.AGENT_SETUP_KEY not in sitemap
    llms = site_keys["llms.txt"].read_text("utf-8")
    assert llms.count(url) == 1
    assert f"two of those tools: {build.REMOTE_MCP}\n" in llms


def test_the_mcp_page_documents_the_same_commands() -> None:
    text = (config.repo_root() / "site" / "content" / "pages" / "mcp.md").read_text("utf-8")
    assert len(FENCE.findall(text)) == 4, "control: the two local configs and two commands"
    section = remote_section()
    assert FENCE.findall(section) == [build.CLAUDE_CODE_COMMAND, build.CODEX_COMMAND]
    assert f"Yes, at `{build.REMOTE_MCP}`." in section

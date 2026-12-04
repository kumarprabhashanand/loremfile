"""The /compat pages (docs/07 §8): generated from the results, every figure traceable to them."""

from __future__ import annotations

import copy
import datetime as dt
import html as htmllib
import json
import re
import sys
from pathlib import Path

import pytest

from loremfile import config
from loremfile.site import build, compat, routes

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "compat"))

from harness import compare  # noqa: E402

WHEN = dt.datetime(2026, 9, 15, 12, 0, tzinfo=dt.UTC)
RESULTS = ROOT / "compat" / "results"
READERS = json.loads((ROOT / "compat" / "readers.yaml").read_text(encoding="utf-8"))
FORMATS = READERS["scope"]["formats"]
MAIN = re.compile(r"<main[^>]*>(.*?)</main>", re.S)
NUMBER = re.compile(r"\d+(?:[.,]\d+)*")


@pytest.fixture(scope="module")
def site(tmp_path_factory: pytest.TempPathFactory) -> Path:
    out = tmp_path_factory.mktemp("built") / "site"
    build.build(out, root=ROOT, committed=WHEN)
    return out


def text(site: Path, key: str) -> str:
    return (site / routes.disk_path(key)).read_text(encoding="utf-8")


def main_text(html: str) -> str:
    """The words of a page's own content, with no markup, no attributes and no site chrome."""
    found = MAIN.search(html)
    assert found, "control: the page has a main region"
    return htmllib.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", found.group(1))))


def results_text() -> str:
    return " ".join(p.read_text(encoding="utf-8") for p in sorted(RESULTS.glob("*.json")))


def tallies(fmt: str) -> set[str]:
    """Counts worked out here, from the files, by a route that shares nothing with the page."""
    document = json.loads((RESULTS / f"{fmt}.json").read_text(encoding="utf-8"))
    counts: dict[str, int] = {}
    versions: set[str] = set()
    for row in document["files"]:
        for per in row["cells"].values():
            versions |= set(per)
            if row["kind"] == "ordinary":
                for cell in per.values():
                    counts[cell["outcome"]] = counts.get(cell["outcome"], 0) + 1
    found = {str(n) for n in counts.values()} | {"0"}
    found |= {str(len(document["files"])), str(len(document["readers"])), str(len(versions))}
    found |= {str(len({r["runtime"] for r in document["readers"]}))}
    for row in document["files"]:
        found |= {str(len(row["cells"])), str(len({r.split("/", 1)[0] for r in row["cells"]}))}
    return found


def sizes(fmt: str) -> set[str]:
    document = json.loads((RESULTS / f"{fmt}.json").read_text(encoding="utf-8"))
    rows = [*document["files"], *document["skipped"]]
    return {n for row in rows for n in NUMBER.findall(build.sized(row["bytes"]))}


def config_text() -> str:
    """The owner-reviewed prose of readers.yaml and runtimes.yaml: reasons, rules and dates."""
    return " ".join(
        (ROOT / "compat" / name).read_text(encoding="utf-8")
        for name in ("readers.yaml", "runtimes.yaml")
    )


def allowed(fmt: str | None) -> set[str]:
    scope = READERS["scope"]
    figures = {str(scope["timeout_seconds"]), str(scope["max_bytes"] // 1_000_000)}
    figures |= {str(v) for v in scope["tolerance"].values()}
    pool = set(NUMBER.findall(results_text())) | set(NUMBER.findall(config_text())) | figures
    for name in [fmt] if fmt else FORMATS:
        pool |= tallies(name) | sizes(name)
    return pool


def unexplained(page: str, fmt: str | None) -> list[str]:
    ok = allowed(fmt)
    return sorted({n for n in NUMBER.findall(main_text(page)) if n not in ok})


def test_every_figure_on_a_compat_page_is_in_a_result_file_or_is_a_count_of_them(
    site: Path,
) -> None:
    pages = ["compat", *[f"compat/{fmt}" for fmt in FORMATS]]
    assert len(pages) == 13
    for key in pages:
        fmt = None if key == "compat" else key.split("/", 1)[1]
        assert unexplained(text(site, key), fmt) == [], key


def test_the_figure_check_fires_on_a_number_the_results_do_not_hold(site: Path) -> None:
    """Negative control, and the empty-set control: the pages hold many figures, and one that no
    result file holds is reported."""
    page = text(site, "compat/zip")
    assert len(NUMBER.findall(main_text(page))) > 20
    tampered = page.replace("<main", "<main data-x", 1).replace(
        "</main>", "<p>9876 cells</p></main>", 1
    )
    assert unexplained(tampered, "zip") == ["9876"]


def test_each_page_has_its_own_title_description_and_twin(site: Path) -> None:
    for key in ["compat", *[f"compat/{fmt}" for fmt in FORMATS]]:
        html = text(site, key)
        title = re.search(r"<title>(.*?)</title>", html).group(1)  # type: ignore[union-attr]
        description = re.search(r'name="description" content="(.*?)"', html).group(1)  # type: ignore[union-attr]
        assert len(title) <= build.TITLE_LIMIT, (key, title)
        assert build.DESCRIPTION_FLOOR <= len(description) <= build.DESCRIPTION_LIMIT, key
        twin = (site / routes.disk_path(routes.twin_key(key))).read_text(encoding="utf-8")
        assert twin.startswith("# How standard libraries read"), key
        assert f"<{config.BASE_URL}{key}>" in twin


def test_outcomes_are_words_in_the_page_and_no_colour_carries_them(site: Path) -> None:
    html = text(site, "compat/wav")
    assert "style=" not in html and "color" not in html.lower().replace("colorspace", "")
    body = main_text(html)
    assert "refuses with" in body and "unknown format" in body, "the error is as raised"
    assert "no-reader" in body, "Go has no wav reader, and the page says so"
    assert "3.11 to 3.11" not in body, "a single version is not shown as a range"


def test_a_page_names_the_ranges_where_versions_disagree(site: Path) -> None:
    body = main_text(text(site, "compat/wav"))
    assert re.search(r"3\.\d+ to 3\.\d+ ", body) or re.search(r"\b3\.1\d\b", body)
    results = json.loads((RESULTS / "wav.json").read_text(encoding="utf-8"))
    per = next(
        row["cells"]["python/wave"]
        for row in results["files"]
        if row["path"] == "wav/sine-440hz-3s-48k-24bit-stereo.wav"
    )
    assert len({json.dumps(c, sort_keys=True) for c in per.values()}) > 1, "control: they disagree"


def test_groups_are_consecutive_runs_of_one_behaviour() -> None:
    cell_a, cell_b = {"outcome": "refuses", "error": "x"}, {"outcome": "reads", "props": {}}
    per = {"python-3.11": cell_a, "python-3.12": cell_a, "python-3.13": cell_b}
    made = compat.groups(per, ["python-3.11", "python-3.12", "python-3.13"])
    assert [(g["label"], g["cell"]["outcome"]) for g in made] == [
        ("3.11 to 3.12", "refuses"),
        ("3.13", "reads"),
    ]
    interleaved = {"python-3.11": cell_a, "python-3.12": cell_b, "python-3.13": cell_a}
    assert len(compat.groups(interleaved, list(interleaved))) == 3


def test_an_edge_file_that_is_meant_to_fail_says_so_in_the_words_of_its_outcome(site: Path) -> None:
    body = main_text(text(site, "compat/zip"))
    assert "this file is meant to be refused" in body
    assert compat.edge_note({"edge_outcome": "must-fail"}, "refuses") == "expected"
    assert "notable" in compat.edge_note({"edge_outcome": "must-fail"}, "reads")
    assert compat.edge_note({"edge_outcome": "varies"}, "reads") == ""


def test_compat_is_reserved_and_a_missing_results_directory_stops_the_build(tmp_path: Path) -> None:
    assert "compat" in build.RESERVED
    with pytest.raises(compat.CompatError, match="compat/results"):
        compat.load(tmp_path)


def test_the_format_pages_link_their_compat_page_and_only_those(site: Path) -> None:
    assert 'href="/compat/zip"' in text(site, "zip")
    assert 'href="/compat/pdf"' not in text(site, "pdf"), "control: pdf is not in scope"
    twin = (site / routes.disk_path(routes.twin_key("zip"))).read_text(encoding="utf-8")
    assert f"<{config.BASE_URL}compat/zip>" in twin


def test_llms_txt_has_one_line_for_the_scoreboard_and_the_sitemap_lists_every_page(
    site: Path,
) -> None:
    llms = text(site, "llms.txt")
    assert len([ln for ln in llms.splitlines() if f"{config.BASE_URL}compat" in ln]) == 1
    sitemap = text(site, "sitemap.xml")
    for key in ["compat", *[f"compat/{fmt}" for fmt in FORMATS]]:
        assert f"<loc>{config.BASE_URL}{key}</loc>" in sitemap, key


def test_the_status_page_names_the_agent_the_compat_run_sends(site: Path) -> None:
    assert config.COMPAT_USER_AGENT in text(site, "status")


def test_the_named_exceptions_are_on_the_index_page_and_in_its_twin(site: Path) -> None:
    body = main_text(text(site, "compat"))
    twin = (site / routes.disk_path(routes.twin_key("compat"))).read_text(encoding="utf-8")
    for exception in READERS["scope"]["exceptions"]:
        assert exception["name"] in body and exception["name"] in twin
        assert exception["text"].split(".")[0] in body
    assert "Clark notation" in body and "root_namespace" in body


def test_the_tar_page_says_who_decompresses_and_shows_each_cell_in_its_own_state(
    site: Path,
) -> None:
    body = main_text(text(site, "compat/tar"))
    for part in ("python/tarfile is given the file as it is", "neither Go nor Ruby", "no xz"):
        assert part in body, part
    assert "archive/tar + compress/gzip" in body
    # The plain file is not given to the Go and Ruby gzip chains, the gzip file not to the plain
    # Go and Ruby readers: four cells.
    assert body.count("not given this file") == 4
    assert body.count("no-reader") >= 4, "the xz file has no Go or Ruby reader, in four columns"
    twin = (site / routes.disk_path(routes.twin_key("compat/tar"))).read_text(encoding="utf-8")
    assert "not given this file" in twin and "**no-reader**" in twin
    assert "no xz" not in main_text(text(site, "compat/zip")), "control: other pages do not say it"


def test_a_varies_file_that_no_reader_read_is_said_to_be_so_in_one_line(site: Path) -> None:
    """edge/json-bom.json is labelled varies, because RFC 8259 lets a parser ignore a BOM; every
    reader refusing it does not relabel it, the page says so (owner, 2026-11-14)."""
    results = json.loads((RESULTS / "json.json").read_text(encoding="utf-8"))
    row = next(r for r in results["files"] if r["path"] == "edge/json-bom.json")
    assert row["edge_outcome"] == "varies"
    outcomes = {c["outcome"] for per in row["cells"].values() for c in per.values()}
    assert outcomes == {"refuses"}, "control: nothing read it, so the line must be there"
    body = main_text(text(site, "compat/json"))
    assert body.count("read edge/json-bom.json. Its outcome, varies,") == 1
    assert "not what these readers did" in body
    assert "None of the" not in main_text(text(site, "compat/csv")), "control: csv files were read"
    note = compat.unread_notes(compat.load(ROOT), "json")
    assert len(note) == 1 and "edge/json-bom.json" in note[0]


def results_rows(fmt: str) -> list[dict[str, object]]:
    document = json.loads((RESULTS / f"{fmt}.json").read_text(encoding="utf-8"))
    rows: list[dict[str, object]] = document["files"]
    return rows


def readers_of(fmt: str) -> set[str]:
    return {r["id"] for r in READERS["readers"] if fmt in r["formats"]}


def test_a_format_page_names_the_exceptions_of_its_own_readers_and_no_others(site: Path) -> None:
    exceptions = READERS["scope"]["exceptions"]
    carrying = {
        fmt: [e for e in exceptions if set(e["applies"]) & readers_of(fmt)] for fmt in FORMATS
    }
    assert [e["name"] for e in carrying["csv"]] == ["CSV header"], "control: csv has one"
    assert not carrying["zip"], "control: some formats have none"
    for fmt, expected in carrying.items():
        body = main_text(text(site, f"compat/{fmt}"))
        twin = text(site, routes.twin_key(f"compat/{fmt}"))
        assert ("Named exceptions" in body) == bool(expected), fmt
        for exception in exceptions:
            present = exception in expected
            assert (f"{exception['name']} (" in body) == present, (fmt, exception["name"])
            assert (f"Named exception, {exception['name']} (" in twin) == present, fmt
            if present:
                assert exception["text"] in body, (fmt, exception["name"])


def test_the_csv_header_exception_names_every_csv_reader() -> None:
    exception = next(e for e in READERS["scope"]["exceptions"] if e["name"] == "CSV header")
    assert {"go/encoding/csv", "python/csv", "ruby/CSV"} <= readers_of("csv")
    assert readers_of("csv") <= set(exception["applies"])


def test_the_csv_page_shows_the_value_that_was_compared_beside_the_manifests(site: Path) -> None:
    body = main_text(text(site, "compat/csv"))
    headed = [
        r for r in results_rows("csv") if r["expect"].get("has_header") and r["expect"].get("rows")
    ]
    assert any(r["path"] == "csv/people-10.csv" for r in headed), "control: the case is there"
    for row in headed:
        assert f"compared as rows {row['expect']['rows'] + 1}" in body, row["path"]
    assert body.count("compared as") == len(headed)
    assert "compared as" not in main_text(text(site, "compat/wav")), "control: no other page"
    twin = text(site, routes.twin_key("compat/csv"))
    assert twin.count("(compared as rows ") == len(headed)


def test_the_compared_values_are_the_harnesss_own() -> None:
    checked = set()
    for fmt in FORMATS:
        for row in results_rows(fmt):
            expect = row["expect"]
            assert compat.compared_values(fmt, expect) == compare.comparable(fmt, expect)
            checked.add(row["path"])
    assert {"csv/people-10.csv", "wav/silence-5s.wav", "gz/multi-member-3.gz"} <= checked
    headed = {"rows": 10, "columns": 3, "has_header": True}
    assert compat.compared_values("csv", headed)["rows"] == 11
    assert compat.compared_values("csv", {**headed, "has_header": False})["rows"] == 10
    assert compat.compared_values("wav", {"duration_ms": 3000}) == {"duration_ms": 3000}


@pytest.mark.parametrize(
    ("path", "fmt", "anchor"),
    [
        ("gz/multi-member-3.gz", "gz", "multi-member-3"),
        ("gz/lorem-1mb.txt.gz", "gz", "lorem-1mb-txt"),
        ("tar/3-text-files.tar", "tar", "3-text-files"),
        ("tar/3-text-files.tar.gz", "tar", "3-text-files-tar-gz"),
        ("edge/zero-byte.csv", "csv", "zero-byte"),
        ("csv/Mixed Case.csv", "csv", "mixed-case"),
    ],
)
def test_a_row_anchor_is_the_file_name_without_the_formats_own_extension(
    path: str, fmt: str, anchor: str
) -> None:
    assert compat.row_anchor(path, fmt) == anchor


def test_every_file_row_has_an_anchor_that_is_unique_on_its_page(site: Path) -> None:
    for fmt in FORMATS:
        html = text(site, f"compat/{fmt}")
        found = re.findall(r'<tr id="([^"]+)">', html)
        assert found == [compat.row_anchor(r["path"], fmt) for r in results_rows(fmt)], fmt
        assert len(found) == len(set(found)) and not set(found) & compat.RESERVED_ANCHORS, fmt
        every_id = re.findall(r'\bid="([^"]+)"', html)
        assert len(every_id) == len(set(every_id)), (fmt, "an id is used twice on the page")
    assert 'id="multi-member-3"' in text(site, "compat/gz"), "the example in the brief"
    assert 'id="3-text-files-tar-gz"' in text(site, "compat/tar")


def test_two_rows_that_would_share_an_anchor_stop_the_build() -> None:
    results = copy.deepcopy(compat.load(ROOT))
    files = results.formats["gz"]["files"]
    files[1] = {**files[1], "path": "edge/" + files[0]["path"].split("/", 1)[1]}
    with pytest.raises(compat.CompatError, match="not unique"):
        compat.format_context(results, "gz", build.sized)


def test_the_reserved_anchors_hold_every_id_the_page_defines_itself() -> None:
    chrome = (ROOT / "site" / "templates" / "base.html").read_text(encoding="utf-8")
    page = (ROOT / "site" / "templates" / "compat_format.html").read_text(encoding="utf-8")
    literal = set(re.findall(r'\bid="([a-z-]+)"', chrome + page))
    assert {"main", "exceptions"} <= literal, "control: the ids were found"
    assert literal <= compat.RESERVED_ANCHORS

"""The composite action at `action/`, and the CI job that exercises it (README).

What is pinned here is what the action promises a caller: shell only, nothing fetched from
anywhere but loremfile.dev, every file checked against the manifest, and the same path guard
`deploy.yml` uses on its own input. The CI job is pinned too, because an action that is only
ever run from a tag is an action nobody tested before publishing it.
"""

from __future__ import annotations

import importlib.util
import json
import re
import sys
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[2]
ACTION = yaml.safe_load((ROOT / "action" / "action.yml").read_text(encoding="utf-8"))
CI = yaml.safe_load((ROOT / ".github" / "workflows" / "ci.yml").read_text(encoding="utf-8"))
SCRIPT = str(ACTION["runs"]["steps"][0]["run"])
JOB: dict[str, Any] = CI["jobs"]["action"]
STEPS: list[dict[str, Any]] = JOB["steps"]


def test_it_is_a_composite_action_running_bash_and_nothing_else() -> None:
    assert ACTION["runs"]["using"] == "composite"
    steps = ACTION["runs"]["steps"]
    assert len(steps) == 1, "control: the whole action is one step"
    assert steps[0]["shell"] == "bash"
    assert "uses" not in steps[0], "no third-party action"
    for banned in ("node", "npm", "npx", "python"):
        assert banned not in SCRIPT.lower(), f"the action must not reach for {banned}"


def test_it_talks_to_loremfile_and_to_loopback_only() -> None:
    hosts = set(re.findall(r"https?://[A-Za-z0-9.:]+", SCRIPT))
    assert hosts == {"https://loremfile.dev"}
    assert '[[ "$LOREMFILE_BASE_URL" =~ $loopback ]]' in SCRIPT
    assert 'echo "::error::LOREMFILE_BASE_URL accepts a loopback address only"' in SCRIPT


def test_the_base_url_override_is_exactly_a_loopback_address_and_a_port() -> None:
    found = re.search(r"^  loopback='([^']+)'$", SCRIPT, re.M)
    assert found, "the override's pattern moved; read the script again"
    assert found.group(1) == r"^http://(127\.0\.0\.1|localhost):[0-9]+/?$"
    loopback = re.compile(found.group(1))
    for accepted in ("http://127.0.0.1:8137", "http://localhost:8137/"):
        assert loopback.search(accepted), accepted
    for refused in (
        "http://127.0.0.1:1@example.com/",
        "http://localhost:80@example.com/",
        "http://127.0.0.1:8137/manifest",
        "http://127.0.0.1:8137.example.com/",
        "https://127.0.0.1:8137/",
        "http://127.0.0.1:/",
        "http://[::1]:8137/",
    ):
        assert not loopback.search(refused), refused


def test_verify_is_true_or_false_before_anything_is_fetched() -> None:
    check = SCRIPT.index('case "$VERIFY" in\n  true|false) ;;\n')
    assert "echo \"::error::verify accepts true or false, not '$VERIFY'\"; exit 1" in SCRIPT
    assert check < SCRIPT.index('get "$base/manifest.json"')
    assert 'if [ "$VERIFY" = "true" ]; then\n    got="$(digest "$part")"' in SCRIPT
    assert SCRIPT.count('"$VERIFY" != "false"') == 0


def test_the_last_line_says_the_files_were_checked_only_when_they_were() -> None:
    assert SCRIPT.rstrip().endswith(
        'if [ "$VERIFY" = "true" ]; then\n'
        '  echo "$count file(s) in $DEST, each checked against the manifest"\n'
        "else\n"
        '  echo "$count file(s) in $DEST, not checked against the manifest"\n'
        "fi"
    )


def test_the_inputs_and_outputs_are_the_documented_ones() -> None:
    assert set(ACTION["inputs"]) == {"paths", "formats", "dest", "verify", "catalog-version"}
    assert ACTION["inputs"]["dest"]["default"] == "loremfile-fixtures"
    assert ACTION["inputs"]["verify"]["default"] == "true"
    assert set(ACTION["outputs"]) == {"dir", "count"}


def test_the_path_guard_is_the_one_the_deploy_uses() -> None:
    deploy = yaml.safe_load((ROOT / ".github/workflows/deploy.yml").read_text(encoding="utf-8"))
    only = next(
        str(step["run"]) for step in deploy["jobs"]["deploy"]["steps"] if step.get("id") == "only"
    )
    guard = "*[!A-Za-z0-9._/-]*|*..*|/*)"
    assert guard in only, "control: the deploy's own guard still looks like this"
    assert guard in SCRIPT


def test_every_selected_path_meets_the_guard_before_anything_is_written() -> None:
    selected = 'while IFS="$(printf \'\\t\')" read -r path want size; do\n  guard "$path"\n'
    assert selected in SCRIPT
    assert SCRIPT.index(selected) < SCRIPT.index('mkdir -p "$DEST"')
    assert SCRIPT.index('for path in $PATHS; do\n  guard "$path"') < SCRIPT.index("get ")


def test_only_verified_bytes_are_moved_into_place() -> None:
    part = 'part="$(mktemp "$(dirname "$out")/.$(basename "$out").XXXXXX")"'
    assert part in SCRIPT, "a temporary name in the destination directory"
    assert SCRIPT.index(part) < SCRIPT.index('got="$(digest "$part")"')
    assert SCRIPT.index('got="$(digest "$part")"') < SCRIPT.index('mv -f "$part" "$out"')
    chmod = 'chmod "$(printf \'%o\' $((0666 & ~0$(umask))))" "$part"\n  mv -f "$part" "$out"'
    assert chmod in SCRIPT, "the file gets the mode the umask gives a new file"
    assert """trap 'rm -rf "$work"; if [ -n "$part" ]; then rm -f "$part"; fi' EXIT""" in SCRIPT
    assert '-o "$out"' in SCRIPT and SCRIPT.count('-o "$out"') == 1, "only inside get"
    assert 'local url="$1" out="$2" limit="$3" pause=2 status code' in SCRIPT


def test_the_manifest_and_each_fixture_are_capped() -> None:
    assert '--max-filesize "$((limit > 0 ? limit : 1))"' in SCRIPT
    assert 'if [ "$(wc -c < "$out" | tr -d \' \')" -gt "$limit" ]; then' in SCRIPT
    assert 'get "$base/manifest.json" "$work/manifest.json" 16777216\n' in SCRIPT
    assert 'get "$base/$path" "$part" "$size" || exit 1' in SCRIPT
    assert "[$e.path, $e.sha256, ($e.bytes | tostring)] | @tsv" in SCRIPT


def test_every_file_is_checked_and_a_mismatch_names_it() -> None:
    assert 'got="$(digest "$part")"' in SCRIPT
    assert 'echo "::error::$path: downloaded sha256 $got, the manifest says $want"' in SCRIPT
    assert "sha256sum" in SCRIPT and "shasum -a 256" in SCRIPT, "Linux and macOS"
    assert "Windows is not supported" in SCRIPT


def test_it_is_a_polite_client_of_our_own_rate_limit() -> None:
    assert "sleep 0.5" in SCRIPT, "a pause between files"
    assert "429)" in SCRIPT and "pause=$((pause * 2))" in SCRIPT, "backoff, not a tight retry"
    assert "rate limit" in str(ACTION["description"]).lower(), "and it says so"


# --- what the docs tell people to pin ----------------------------------------------------

DOCS = ("README.md", "site/content/pages/getting-started.md")


def test_the_documented_tag_is_outside_the_release_tag_pattern() -> None:
    pinned = {
        pin
        for doc in DOCS
        for pin in re.findall(
            r"uses: kumarprabhashanand/loremfile/action@(\S+)",
            (ROOT / doc).read_text(encoding="utf-8"),
        )
    }
    assert pinned == {"action-v1", "action-v1.1.0"}, "control: both documents pin the same"
    assert not any(pin.startswith("v") for pin in pinned)
    release = yaml.safe_load((ROOT / ".github/workflows/release.yml").read_text(encoding="utf-8"))
    assert release[True]["push"]["tags"] == ["v*"], "the pattern the tag must stay out of"


def test_each_action_doc_pins_a_release_beside_the_moving_tag() -> None:
    for doc in DOCS:
        text = (ROOT / doc).read_text(encoding="utf-8")
        moving = text.index("- uses: kumarprabhashanand/loremfile/action@action-v1\n")
        pinned = text.index("- uses: kumarprabhashanand/loremfile/action@action-v1.1.0\n")
        assert moving < pinned, doc
        assert "a full commit SHA" in " ".join(text.split()), doc


def test_each_action_doc_names_what_it_needs_and_where_it_does_not_run() -> None:
    for doc in DOCS:
        text = " ".join((ROOT / doc).read_text(encoding="utf-8").split())
        assert "needs `curl`, `jq` and `sha256sum` or `shasum`" in text, doc
        assert "does not run on Windows runners" in text, doc


def test_every_example_path_is_a_published_fixture() -> None:
    """An example that 404s teaches the reader a path that does not exist, and makes a real
    404 every time someone pastes it."""
    manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
    published = {e["path"] for e in manifest["fixtures"] if e.get("status", "active") == "active"}
    formats = {e["format"] for e in manifest["fixtures"]}

    shape = re.compile(r"[a-z0-9]+/[a-z0-9][a-z0-9._-]*\.[a-z0-9]+")
    sources = [str(ACTION["inputs"][name]["description"]) for name in ("paths", "formats")]
    for doc in DOCS:
        sources += re.findall(r"^\s*paths: (.+)$", (ROOT / doc).read_text(encoding="utf-8"), re.M)
    examples = {path for source in sources for path in shape.findall(source)}

    assert {"pdf/minimal.pdf", "edge/zero-byte.txt", "mp4/720p-5s.mp4"} <= examples, (
        "control: the examples were found in the action and both documents"
    )
    assert examples <= published, f"not published: {sorted(examples - published)}"
    assert "svg" in formats, "the README's `formats:` example"


# --- the CI jobs ------------------------------------------------------------------------


def test_ci_runs_the_published_tag_with_the_inputs_the_readme_prints() -> None:
    """The literal `uses: …@action-v1` cannot run here: this repository requires actions to
    be pinned to a full commit SHA, and a tag ref fails the whole workflow at startup. A path
    action is exempt, so the tag is checked out and executed — the bytes a user gets."""
    steps = CI["jobs"]["action-as-documented"]["steps"]
    checkout = next(s for s in steps if str(s.get("uses", "")).startswith("actions/checkout"))
    assert checkout["with"]["ref"] == "action-v1"
    assert checkout["with"]["path"] == "tagged"

    snippet = re.search(
        r"```yaml\n- uses: (\S+)\n  with:\n((?:    \S+: .+\n)+)```",
        (ROOT / "README.md").read_text(encoding="utf-8"),
    )
    assert snippet and snippet.group(1).endswith("@action-v1"), "control: the README pins the tag"
    printed = dict(
        line.strip().split(": ", 1) for line in snippet.group(2).splitlines() if line.strip()
    )
    ran = next(s for s in steps if s.get("id") == "pull")
    assert ran["uses"] == "./tagged/action", "the tag's own code, from disk"
    assert ran["with"] == printed, "CI must run the inputs the README prints"


# --- the CI job -------------------------------------------------------------------------


CHECKER = ROOT / "tests" / "action" / "check_action.py"
CHECKS = {
    "a_verified_run_writes_the_files_and_says_they_were_checked",
    "a_path_a_format_selects_is_held_to_the_shape_guard_before_anything_is_written",
    "a_mismatch_leaves_the_file_already_there_and_no_temporary_file",
    "a_failed_request_leaves_the_file_already_there_and_no_temporary_file",
    "a_fixture_is_capped_at_its_manifest_bytes",
    "the_manifest_is_capped_at_16_mib",
    "verify_takes_true_or_false_and_nothing_else",
    "the_last_line_says_the_files_were_checked_only_when_they_were",
    "the_base_url_is_a_loopback_address_with_a_port_and_nothing_else",
    "a_written_file_has_the_mode_the_umask_gives_a_new_file",
}


def test_ci_runs_the_checker_against_this_ref_on_both_runner_families() -> None:
    assert JOB["strategy"]["matrix"]["os"] == ["ubuntu-24.04", "macos-15"]
    step = next(s for s in STEPS if s.get("run") == "python3 tests/action/check_action.py")
    assert "continue-on-error" not in step
    names = re.findall(r"^@case\ndef (\w+)\(", CHECKER.read_text(encoding="utf-8"), re.M)
    assert set(names) == CHECKS and len(names) == len(CHECKS)


def test_the_checker_runs_exactly_the_action_s_script() -> None:
    spec = importlib.util.spec_from_file_location("check_action", CHECKER)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    try:
        spec.loader.exec_module(module)
        extracted = module.script(ROOT / "action" / "action.yml")
    finally:
        del sys.modules[spec.name]
    assert extracted.rstrip("\n") == SCRIPT.rstrip("\n")
    assert {case.__name__ for case in module.CASES} == CHECKS


def test_ci_runs_the_action_from_this_ref_on_both_runner_families() -> None:
    assert JOB["strategy"]["matrix"]["os"] == ["ubuntu-24.04", "macos-15"]
    used = [step["uses"] for step in STEPS if "uses" in step]
    assert used.count("./action") == 4, "the real pull plus the three failures"
    assert not any(u.startswith("kumarprabhashanand/loremfile") for u in used), "never a tag"


def test_ci_pulls_a_large_file_and_an_edge_case_and_checks_the_size() -> None:
    pull = next(step for step in STEPS if step.get("id") == "pull")
    paths = str(pull["with"]["paths"]).split()
    assert "mp4/10mb.mp4" in paths, "over 10 MB"
    assert any(path.startswith("edge/") for path in paths)
    assertion = next(step for step in STEPS if "files are there" in str(step.get("name", "")))
    assert "-gt 10000000" in str(assertion["run"])


def test_ci_proves_each_failure_fails_and_the_server_answered_first() -> None:
    """A refused connection would fail the hash step for the wrong reason, so the job asserts
    the loopback server answers before it points the action at it."""
    serve = next(step for step in STEPS if str(step.get("name", "")).startswith("Serve"))
    assert '"the test server never answered"; exit 1' in str(serve["run"])
    verdict = next(step for step in STEPS if "All three failed" in str(step.get("name", "")))
    for outcome in ("bad-path", "wrong-version", "bad-hash"):
        assert f"steps.{outcome}.outcome" in str(verdict["run"])
        assert next(step for step in STEPS if step.get("id") == outcome)["continue-on-error"]

# 12 — Testing and QA

## 1. Test pyramid

| Layer | Location | Runs | Purpose |
|---|---|---|---|
| Unit | `tests/unit/` | every PR (`lint-and-test`) | Generators deterministic, validators correct, catalog schema, manifest logic, uploader planning, zip normaliser, sizing helpers, CLI parsing |
| Integration | `tests/integration/` | every PR (`build-and-validate`) | Real generation in the toolchain image; validators on real outputs; manifest lock; site build; link check |
| Contract (live) | `tests/live/` + `verify-live` | after deploy (smoke), daily (daily), weekly and on demand (full) | Production behaves per `03-http-contract.md` |
| Infra audit | `infra audit` | after deploy, weekly | Cloudflare state equals desired state |
| Determinism audit | `build --all --audit` | monthly | Toolchain drift |

## 2. Unit tests (must exist before the milestone that builds the code under test is "done": M1 for catalog/manifest/utils, M2 for infra files, M3 for generators/validators, M4 for upload/site)

| Test | Asserts |
|---|---|
| `test_catalog.py` | Every YAML loads; names match grammar; unique; generator resolvable; params accepted by signature; `nominal_bytes` present for size classes; tags valid; `depends_on` acyclic and phase-consistent |
| `test_determinism.py` | For every P1 generator (parametrised, with small params for slow ones) two runs produce identical bytes; the parametrisation MUST include the paths whose libraries consume randomness or clocks internally — `pdf/a4-encrypted-1page.pdf`, `zip/aes256-password-loremfile.zip`, `avro/people-1000.avro`, `7z/3-text-files.7z`, `pem/self-signed-ed25519-cert.pem`, every docx/xlsx/pptx/epub — because Python-level patches of `os.urandom`/`random`/clocks do not reach C-level or OpenSSL RNGs and only the run-twice test proves determinism; a separate test greps generator modules for direct `random.`/`datetime.now` use |
| `test_zipnorm.py` | Normalising twice is idempotent; timestamps fixed; order sorted; EPUB `mimetype` first & stored; ZIP64 only when needed |
| `test_sizing.py` | Decimal/binary parsing of names; exact/boundary/approx classification; padding produces exact byte counts at word boundaries |
| `test_validators_negative.py` | Truncated/corrupted inputs fail the right validator; policy scan catches private keys, EICAR, `MZ`, ELF, external entities, `<script>` in SVG, PDF `/JavaScript`, `vbaProject.bin`, ratio > 1000 |
| `test_manifest.py` | JSON-Schema validation incl. tombstones; lock rule: changed hash/bytes/mime/props fails while description/tags/notes changes pass; removal without tombstone fails; `generated_at`/`toolchain_image` excluded from the lock; sorting/formatting stable; `sha256sums.txt` format; `formats.json`; totals cap |
| `test_upload_plan.py` (M4) | With a fake S3: new key → upload with right headers; same key same hash → skip; same key different hash → error; `--apply-removals` deletes only tombstoned keys; `probe --down` refuses keys outside `_probe/`; site keys content types; `--dry-run` writes nothing |
| `test_site_render.py` | Templates render with a small manifest; one H1; canonical; JSON-LD valid JSON; no external URLs beyond allow-list; no site key sits under a locked prefix (ADR-032); building twice from the same commit yields byte-identical output (integrity baseline); `mark.svg` is inlined, never referenced via `<object>`/`<iframe>` |
| `test_infra_files.py` | Rules JSON parse; refs unique; expressions contain no `matches` or `regex_replace` (Free plan); transform rule count ≤ 10; the two CORS files are equivalent |
| `test_cli.py` | Commands exit non-zero on failure; `--json` output schema |

## 3. Integration tests (`build-and-validate` job)

- `build --new`; run validators; `pytest tests/integration`; `manifest check`; build site; `tests/site/test_links.py` (every internal link resolves), `test_html.py` (parses, one H1, `lang`, title, description), `test_discovery.py` (llms.txt sections present, sitemap URLs exist, security.txt fields, robots).
- `tests/integration/test_policy_full.py`: policy scan over every generated file.
- `tests/integration/test_sizes.py`: sum of bytes ≤ 8 GB; every fixture ≤ 100 MB.

## 4. Live contract tests (`verify-live`)

**This table was written from estimates, and both kinds of number in it were wrong.** The times were an order of magnitude pessimistic; and the scope column describes more than `verify-live` does. So each mode now carries three things separately — what is specified, what is implemented, and what was measured — because **a time measured for a subset is not a time for the mode**, and a timeout sized against either the estimate or the subset is sized against nothing.

| Mode | Specified scope | Implemented | Measured at 228 fixtures (2026-09-22) |
|---|---|---|---|
| `smoke` | `/`, `/pdf`, `/pdf/`, `/manifest.json` count == local, one fixture per format (the smallest P1 fixture by bytes, ties by path order): HEAD status/length/type + header contract; OPTIONS preflight; Range on two files; `www` redirect | HEAD + the full header contract **by value**, one fixture per format (50); the live `/manifest.json` count and active entries against the checkout's; a CORS preflight for a ranged GET; `Range: bytes=0-99` on the smallest and the largest fixture over 100 bytes (the largest is above the multipart threshold); the `www` 301 keeping path and query, read without following it. With `--site-dir` (M4.1): `/`, a format page with and without its slash, and the legal pages | **84 s**, 288 checks, with `--site-dir` (home connection); **51 s**, 286 checks, in the deploy on GitHub runners. At 161 fixtures and without the site: 9 s, 50 checks |
| `daily` | smoke + HEAD every fixture + GET/hash of **today's rotating tenth** and of **every fixture from the newest release** + site-key hashes against the checkout rebuild + expiry checks (RDAP, TLS, security.txt) and a registry lookup for `loremfile.com` | HEAD + header contract on every fixture: the contract is checked on all 231, every day, without downloading any of them. The bodies rotate: a fixture's share comes from the sha256 of its path, so it is fixed for the fixture's life and every fixture is hashed within ten days, and everything the newest release published is hashed as well every day. **Sequential**; parallelism is still not implemented. **Implemented 2026-09-15:** RDAP domain expiry (under 45 days), TLS certificate expiry (under 14 days), `security.txt` `Expires` (under 30 days), and with `--site-dir` every site key hashed against the rebuild plus the page header branches | **88 s**, 268 checks, 0 failing, 30.4 MB downloaded at 231 fixtures (home connection, share 7 of 10, without `--site-dir`; measured 2026-09-28). A share is 16–34 files and 13–177 MB; the spread is the large media landing together, not the count. **The scheduled check on six days in seven** since this landed |
| `full` | daily + GET/hash of **every** fixture (≈ 0.6 GB at launch, ≈ 1.1 GB after P1b) | HEAD + header contract + GET/hash of every fixture, sequential; the RDAP and TLS expiry checks and smoke's count, preflight, Range and `www` checks run here too; `daily`'s unimplemented checks do not | **192 s**, 668 checks, 595 MB, with `--site-dir` (home connection; the two legal pages differ there by design, because a local build keeps their placeholders). **116 s**, 666 checks, 0 failing, on GitHub runners (154 s at 223 fixtures the day before). **The Monday health check** since 2026-09-28: `health.yml` picks the mode from the day of the week, so the full hash runs beside the weekly audit and `daily` covers the rest of the week. Unchanged by that move — the mode itself does exactly what it did |

**What moves `daily`'s number now.** Not the catalog's size: the share is a tenth of it, and a tenth of twice as many fixtures is still a tenth. What moves it is *which* fixtures land in today's share — one holding `zip/100mb.zip` and a 50 MB video reads 177 MB, one without them reads 13 MB. The check count grows with the catalog (one HEAD each) and the downloads do not, which is the point of the change. A release that publishes many large fixtures raises every day's floor until the next one, because the newest release is hashed daily.

**Re-measure the whole table, not one row,** when `daily`'s parallelism lands. The rotating share landed on 2026-09-28 and only `daily`'s row was re-measured, because only `daily`'s behaviour changed — `smoke` and `full` do exactly what they did, and a measurement nobody re-took is not re-dated. Record all three columns when the table is next re-measured. `health.yml` sizes its `verify-live` step timeout from the measured column, with the arithmetic in the workflow; when these numbers change, that timeout is checked against them in the same pull request. **The bound is 10 minutes for `full`**, plus 10 for the site-key retry: CI measured 116 s at 228 fixtures, about 5× under it. Revisit it if a CI run of `full` exceeds 5 minutes.

Header contract checked per fixture (REQ-03/04/05): `content-type`, `content-length`, `content-disposition`, `cache-control`, `accept-ranges`, `x-content-type-options`, `cross-origin-resource-policy`, `timing-allow-origin`, `x-robots-tag`, `access-control-allow-origin` (with `Origin`), CSP `sandbox` on markup fixtures and **absent** on PDFs/media. **Values, not just presence** (M4.4): the first three come from object metadata frozen by the bucket lock, so a presence-only check would confirm the header exists while the contract was broken permanently; site pages have site CSP and `x-frame-options`, and no `x-robots-tag` — **except `/legal/imprint` and `/legal/privacy`, which must carry `x-robots-tag: noindex, nofollow, nosnippet`** (ADR-028). Checked against the published pages when M4.1 first publishes them. Also: encoded-path probes, warm-cache CORS probe, site-key integrity against a fresh `site build` of the checked-out commit; a 429 from our own rate limit is retried after 10 s.

**What `verify-live` sends (2026-11-08).** `loremfile-verify/<version> (+https://loremfile.dev/status)`, set in `verify_live._open`, except on the legal-page checks that send another agent's string on purpose. It must contain no token of the legal-pages rule; see `08` §5.7.

## 5. Manual QA before launch (M5.3 checklist)

- [x] Open 10 fixtures in each browser of the matrix below (2026-09-17: PASS on all four — PDF inline, MP4 plays and seeks, MP3 plays, PNG/WebP/AVIF render, SVG renders, the embedded-PNG SVG shows its image, inline CSS styled; and `html/with-inline-js.html` executed nothing, Chrome logging the sandbox CSP refusal — **that log line is the rule working, not an error**) (PDF inline, MP4 plays with seeking, MP3 plays, PNG/WebP/AVIF render, SVG renders inert; `svg/with-embedded-png.svg` shows its embedded image; `html/with-inline-css.html` shows its styles; `html/with-inline-js.html` executes nothing).
- [x] `GET /html/basic%2Ehtml` carries the sandbox CSP (verified 2026-09-17).
- [x] (2026-09-17: PASS — the video played and the canvas drew untainted, "canvas OK") `<video src="https://loremfile.dev/mp4/720p-5s.mp4" crossorigin>` on a page at another origin plays; `fetch()` from another origin returns bytes; `<img crossorigin>` draws to canvas without taint. **Browser-only.** The headers underneath were verified 2026-09-17: a Range request returns 206 with `content-range`, `access-control-allow-origin: *`, `cross-origin-resource-policy: cross-origin` and `timing-allow-origin: *`; what remains is whether browsers behave as those headers promise.
- [ ] Upload-limit test: `10mib.bin` accepted and `10mib-plus-1.bin` rejected by a sample app with a 10 MiB limit.
- [x] `sha256sum -c` workflow from the docs works verbatim. **PASS (2026-09-17)** with `shasum -a 256 -c sha256sums.txt --ignore-missing`, 3/3 OK — which is why the docs and the site now give the macOS form beside the coreutils one.
- [x] Keyboard-only navigation of home and one format page; screen reader announces copy buttons; Lighthouse a11y ≥ 95. **PASS (2026-09-17):** keyboard navigation and VoiceOver announcements correct; **accessibility 100 on `/` and 100 on `/pdf/`**, against a bar of 95.
- [x] Mobile: no horizontal scroll on home/format/docs pages at 360 px width. **PASS (2026-09-17)** on both real devices, Android Chrome and iPhone Safari.
- [x] `curl -A ""`, `curl -A "python-requests/2.32"`, `curl -A "ClaudeBot/1.0"` and a plain `curl` all get 200 with no challenge (verified 2026-09-17).
- [x] REQ-27: run `health.yml` with `inject_failure=pdf/a4-3pages.pdf` → issue opened; run it again without → issue closed. **Drill 3, 2026-09-17** (`11` §7.11): run `35267683488` opened old issue #74 at 19:57:58, run `35268148973` closed it at 20:05:17, the two runs sequential.
- [x] Rate limit: 400 requests in 10 s from one IP → some 429s; after 10 s → 200 again. **Probe run `34941018789`:** 429 after 288 requests at 259/s, then normal service.
- [ ] Search Console: sitemap submitted; no manual actions.

**Browser matrix, and what it leaves untested.** Every browser item above is checked on **Chrome and Safari on desktop, Chrome on Android, and Safari on iOS** — the two engines that reach almost all of this audience, on both form factors.

**Firefox/Gecko is untested at launch.** This is a stated gap, not a passing row: no Gecko check has been run, so nothing here says the site or the fixtures behave correctly there, and no box above should be read as covering it. The risk is small but real and concentrated where engines actually differ — PDF rendering (Firefox uses its own pdf.js rather than a platform viewer), media playback and seeking, and SVG rendering. The header contract, hashes and byte correctness are engine-independent and are covered by `verify-live` for every published fixture, so what is untested is presentation, not delivery. Closing it is a post-launch item: run the same browser rows on Firefox and record the result here.

## 6. Definition of done (per fixture, per feature)

**Fixture**: catalog entry with description/tags/expect/size class; generator + validator; deterministic test; documented in `05`; a CHANGELOG bullet (`09` §7); CI green; deployed; appears on the format page and in `llms-full.txt`.

**Feature/infra change**: requirement or ADR referenced in the PR; desired-state file updated; `infra audit` green after deploy; runbook updated if operations change; docs updated.

## 7. Test data hygiene

Tests never hit production except `tests/live/`, which is opt-in via `LOREMFILE_LIVE=1` and is a thin pytest wrapper that runs `verify_live` modes and asserts on the JSON (one implementation, two entry points). Unit tests use a fake S3 (`moto` is **not** used to keep the toolchain small; a 60-line in-memory fake in `tests/fakes/s3.py` suffices) and a fake Cloudflare API (`responses` library).

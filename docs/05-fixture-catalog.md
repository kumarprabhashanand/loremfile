# 05 — Fixture Catalog v1

This document is the authoritative list of fixtures. It is transcribed into `catalog/*.yaml` (one file per format) and the YAML is what the pipeline reads; if the two ever disagree, fix the YAML and this document together in the same PR.

## 1. Global rules

1. **Synthetic only.** Text is Lorem Ipsum (public domain) or generated. People data uses fixed fictional name lists, `@example.com` / `@example.org` emails, US `555-01xx` and UK `+44 7700 900xxx` reserved phone ranges, fictional street addresses, real country codes, birth dates between 1950 and 2005. No real names of real people, no real addresses, no card numbers, no IBANs, no government IDs.
2. **Deterministic.** Every generator receives `ctx.seed = sha256("loremfile:" + path)` (the full fixture path, e.g. `bin/1mb.bin`), sees all clocks fixed at `2020-01-01T00:00:00Z` (`SOURCE_DATE_EPOCH=1577836800`), and never reads the environment or the network (`06` §4).
3. **Safe.** No scripts in PDFs; no external entity references in XML; no executables (no MZ/ELF/Mach-O magic); no EICAR string; no decompression ratios above 1000:1 in archives (`zip64-70000-empty-files.zip` has zero uncompressed payload and needs no exception); no private keys; no macros (`.xlsm`, `.docm` are excluded).
4. **Sizes.** ≤ 100,000,000 bytes per fixture. `bin/` and `txt/lorem-*` are exact; `-plus-1`/`-minus-1` are exact boundaries; other size-named fixtures are `approx` (±5 %).
5. **Every fixture has a one-line description** written for a reader deciding whether it fits, and `tags` from the controlled vocabulary.
6. **Phases.** Rows marked phase 1 total ≈ 416 files / ≈ 0.96 GB (§5). The **launch set (P1)** is the explicit list in §9 (228 files, **595,170,670 bytes measured** at M3.9, every family represented); the remaining phase-1 rows are **P1b**, added in batches right after launch (`15` M7). Phase 2 (P2) is the roadmap. Anything not in this document needs a catalog PR that also updates this document.
7. **Charsets.** Every text-like fixture's `mime` carries an explicit charset; the default appended by the catalog loader is `utf-8`. The only overrides are: `txt/utf16le-bom.txt`, `txt/utf16be-bom.txt` → `text/plain; charset=utf-16`; `txt/utf16be-no-bom.txt` → `text/plain; charset=utf-16be`; `txt/utf32le-bom.txt` → `text/plain; charset=utf-32`; `txt/latin1.txt` → `text/plain; charset=iso-8859-1`; `txt/windows-1252.txt` → `text/plain; charset=windows-1252`; `txt/shift-jis.txt` → `text/plain; charset=shift_jis`; `txt/gb2312.txt` → `text/plain; charset=gb2312`; `csv/people-10-latin1.csv` → `text/csv; charset=iso-8859-1`; `csv/people-10-utf16le.csv` → `text/csv; charset=utf-16`; `xml/utf16.xml` → `application/xml; charset=utf-16`; `xhtml` → `application/xhtml+xml; charset=utf-8`. Edge fixtures with `defect: invalid-encoding` keep the charset their name claims.
8. **Sizes for `-plus-1`/`-minus-1`** exist only in `bin/`. Sizing recipes for every size-named fixture are in §6.
9. **Labels are authored, not measured.** A fixture's `label` is a few words naming what sets it apart on its page, used in the page title (`{head}: {labels}`, cut at the last whole label within 60 characters) and description (`{n} {FORMAT} test files from {smallest} to {largest}: {labels}. Direct URLs, SHA-256 per file, CC0.`, within 155; a single file reads `of {size}` and takes the singular tail of the unlabelled shape, since 2026-11-08). **No number appears in a label unless a validator measures it**: "16-bit big-endian" qualifies, because the TIFF validator measures 16 bits per sample; "fast LZW" would not. A size ("10 MB") is the catalog's `nominal_bytes` for a file whose size class is `approx` or `exact`, which the size-class validator holds the published bytes to, and "exactly" only for `exact`; digits inside a name (ID3v2, H.264, ZIP64, UTF-8, A4, MP3, MPEG-4 Part 2) are not quantities. `tests/unit/test_labels.py` holds every number in a label against the manifest's props and those sizes. The description's count and sizes come from the manifest, never from a label. Labels are listed in catalog order, and page tables sort by path, so catalog order feeds nothing but the label list and is free to set: **most distinguishing first, judged per format, not a rule that the baseline goes last.** TIFF and OGG put their baseline last (`rgb-640x480.tiff`, `vorbis-30s.ogg`) so the variants reach the title. Arrow is the counter-example: it keeps `people-1000.arrow` first with `people-1000.arrows` beside it, because "IPC file" reads as a baseline but is half of the file-versus-stream contrast, and demoting it would cost a label and the contrast both. A format page uses this title only when every file it recommends has a label; **a superseded file never has one**, because titles and descriptions advertise what to use and the page names the replacement below the table (`jpg/cmyk-640x480.jpg`). Ogg and arrow use it, with the head `Sample {FORMAT} files`. **The formats with search demand** (twelve since 2026-10-22: mp3, mp4, parquet, docx, pptx, mkv, png, jpg, pdf, csv, zip, wav; sqlite, tiff, avi and eml since 2026-11-08) **lead their titles with what people type since 2026-11-13: `{Name} test files: free sample downloads, {smallest} to {largest}`**, the sizes the manifest's, at most sixty characters. One file reads singular (`AVI test file: free sample download, 1.7 MB`), and a title that would pass sixty loses its sizes before it loses a word. A demand title carries no label (its description keeps them), and `{Name}` is the label except where people type another word: **every demand title contains the format key**, ignoring case, so jpg's is `JPG test files: ...` although its name and label stay JPEG, which the prose and the description use, and sqlite's is `SQLite database test files: ...`, the word its queries carry (measured 2026-11-08). A test holds all of them to it. **Membership is a rule, and joining is not one line (owner, 2026-11-08).** The rule: a format with measured query demand and no guide joins; a guide is never removed because its format draws no queries, which `test_labels.py` holds by naming the original twelve. The measurements stay outside the repository (ADR-017), so the rule cannot be tested here, and what is tested is what a member needs. `DEMAND_FORMATS` in `site/build.py` drives: (1) the title, `demand_title`, with `TITLE_NAMES` for the two formats whose name people type differs (jpg and sqlite), which needs the sizes and no label; (2) the requirement that every recommended file has a `label`, which the description lists, held by `test_labels.py`, with each label at most 24 characters and any digit in it either measured or inside a name on that test's `NAMES` list (`MP3` and `MPEG-4 Part 2` joined it for avi); (3) the description band, 120 to 155 characters, which a single label cannot reach with the plural tail on one file, hence the singular tail above; (4) `GUIDES` in `test_site_content.py`, so `site/content/formats/{fmt}.md` follows the guide rule of `07` §5 and runs 120 to 250 words (a media format's prose is also read by `test_media_descriptions.py`, which holds "N Hz" to a measured tone and "N kHz" to the sample rate; that is the media family's rule, not the set's, and avi met it); (5) the counts those tests hold (16 members, 62 unlabelled formats) and the prose that repeats them (`07` §5, RISK-23); and (6) the page's date in `page-dates.json`. It changes no URL, no H1, no `Dataset.name` and no page outside the set. sqlite's name in `TITLE_NAMES` exists because of its queries, which are not kept in the repository (ADR-017). **A labelled format that is not yet a member differs from one in one way (tiff, 2026-11-08):** `GUIDES`, which holds the body to the guide rule while the lead sentence and file marker of a ranking page stay the leading-pages test's. Counting tiff, which was already labelled, the unlabelled formats fall by one for eml alone. **tiff lists its big-endian fixture first** (measured query demand), so that the description's labels open with the byte-order one; since 2026-11-13 that is the only place the order shows, because a demand title carries no label; `test_labels.py` holds the order, with the old order as the control. Reordering a catalog was checked on 2026-11-08 by rebuilding the whole site: only the `<title>`, the meta and `og:` descriptions and the Markdown twin's description moved. The page's table is sorted by path, and `manifest.json`, `sha256sums.txt` and `formats.json` are too, so `manifest check` is unaffected. Search data from Bing settled this before the 23 October Search Console reading, which still answers whether ogg and tiff were indexed. The other 62 formats keep the plain title, and since 2026-11-03 carry the same description without the labels (`{n} {FORMAT} test files from {smallest} to {largest}. Direct URLs, a SHA-256 for each and CC0, so curl and CI can fetch them with no signup and no keys.`; one file reads `{n} {FORMAT} test file of {size}.` and a singular tail), every number the manifest's. `{FORMAT}` is `label(fmt)`, the key in capitals unless `LABELS` says otherwise: `edge` reads `edge-case`, and `7z`, `mbox`, `Opus`, `WebM` and `WebP` keep the casing their own `seo_title` uses, which `tests/unit/test_labels.py` holds every label to.

## 2. Shared synthetic datasets

Generated by `datasets.py` from a fixed seed and word lists checked into `src/loremfile/data/wordlists/` (all synthetic, CC0: 200 first names and 200 family names spanning common Latin-script names from several cultures, 100 real city names with their real ISO-3166 alpha-2 country codes across 46 countries (the lists were written in M1.7; a city maps to exactly one country, which `tests/unit/test_datasets.py` asserts), 100 invented street names such as "Maple Court", 60 accented Latin-1 words for `bio`). Names are facts and combinations are random; at 100,000 rows some common name/city pairs will coincide with real people, but no row identifies anyone because email, phone, street, dates and biography are all invented (this is the reading of the content policy in `13` §5). Rows are generated sequentially from one RNG stream seeded with `sha256("loremfile:dataset:people")`, so **`people-10` is the first 10 rows of `people-1000`, which is the first 1000 rows of `people-100k`** (prefix property; cross-format tests rely on it). Each format generator serialises the same rows.

**people**: columns and value rules:

| Column | Type | Rule |
|---|---|---|
| `id` | int | 1…n |
| `first_name`, `last_name` | str | from the word lists |
| `email` | str | `{first}.{last}{id}@example.com` (lowercase, ASCII-folded); every 10th row uses `@example.org` |
| `phone` | str | US `+1-555-01{00–99}` for US rows, UK `+44 7700 900{000–999}` otherwise (reserved fiction ranges) |
| `street`, `city`, `country` | str | street = `{number 1–9999} {street name}`; city and country from the same list row |
| `birth_date` | date | uniform 1950-01-01 … 2005-12-31 |
| `signup_at` | datetime (UTC) | uniform 2015-01-01 … 2019-12-31, second precision, ISO 8601 `Z` |
| `balance` | decimal(12,2) | log-normal, median 250.00, 5 % negative |
| `is_active` | bool | 80 % true |
| `tags` | list[str] | 0–3 from 12 fixed tags |
| `bio` | str | 0–200 chars built from Lorem Ipsum words plus the accented Latin-1 word list; **every character is encodable in ISO-8859-1 and Windows-1252**, so the same rows serialise into every charset variant |

**orders** (seed `loremfile:dataset:orders`): `order_id` 1…n, `person_id` uniform over 1…1000, `amount` decimal(10,2) 1.00–2000.00, `currency` from {USD, EUR, GBP, JPY, INR, BRL}, `status` from {pending, paid, shipped, cancelled, refunded} weighted 10/50/30/5/5, `created_at` uniform 2019. Sizes: 100, 10k.

**products** (seed `loremfile:dataset:products`): `sku` `LF-{00001…}`, `name` two lorem words title-cased, `category` from 8 fixed values, `price` decimal(8,2), `stock` int 0–500, `attributes` nested object `{color, weight_g, dimensions_mm: {w,h,d}, tags: [...]}`. Size: 100.

## 3. Catalog by format

Column key: **Name** (path after the format), **P** phase, **Generator** (module.function in `src/loremfile/generators/`), **Params / notes**, **Expected props** (validator assertions), **≈Size**.

### 3.1 `pdf/`: `application/pdf`

| Name | P | Generator | Params / notes | Expected props | ≈Size |
|---|---|---|---|---|---|
| `a4-1page.pdf` | 1 | `pdf.basic` | A4 portrait, title + 5 lorem paragraphs, Helvetica core font | pages=1, 595.28×841.89 pt | 5 KB |
| `a4-3pages.pdf` | 1 | `pdf.basic` | page_numbers=true | pages=3 | 10 KB |
| `a4-10pages.pdf` | 1 | `pdf.basic` | | pages=10 | 30 KB |
| `a4-100pages.pdf` | 1 | `pdf.basic` | | pages=100 | 250 KB |
| `letter-1page.pdf` | 1 | `pdf.basic` | page_size=Letter | 612×792 pt | 5 KB |
| `a4-landscape-1page.pdf` | 1 | `pdf.basic` | orientation=landscape | 841.89×595.28 | 5 KB |
| `mixed-sizes-3pages.pdf` | 1 | `pdf.mixed_sizes` | A4, Letter, A5-landscape | pages=3 | 8 KB |
| `a4-with-images-2pages.pdf` | 1 | `pdf.with_images` | embeds `png/640x480.png` and `jpg/640x480.jpg` bytes | has_images=true | 120 KB |
| `a4-with-table-1page.pdf` | 1 | `pdf.with_table` | 10-row people table | pages=1 | 8 KB |
| `a4-with-links-1page.pdf` | 1 | `pdf.with_links` | internal link + external `https://loremfile.dev` | pages=1 | 6 KB |
| `a4-with-outline-5pages.pdf` | 1 | `pdf.with_outline` | bookmarks per page | has_outline=true, pages=5 | 15 KB |
| `a4-rotated-90-1page.pdf` | 1 | `pdf.rotated` | /Rotate 90 | pages=1 | 5 KB |
| `a4-encrypted-1page.pdf` | 1 | `pdf.encrypted` | AES-128, user password `loremfile`, owner password `loremfile-owner`; passwords in description | encrypted=true | 6 KB |
| `scanned-1page.pdf` | 2 | `pdf.image_only` | raster scan of synthetic text, no text layer (1.6.0) | images=1, text_characters=0, image_only=true | 107 KB |
| `blank-1page.pdf` | 1 | `pdf.blank` | no content stream text | pages=1 | 1 KB |
| `minimal.pdf` | 1 | `pdf.minimal` | hand-written smallest useful PDF (one page, "Hello") | pages=1 | < 1 KB |
| `a4-latin1-accents-1page.pdf` | 1 | `pdf.basic` | text with é à ü ñ ø (Latin-1 in core font) | pages=1 | 5 KB |
| `1mb.pdf` | 1 | `pdf.sized` | §6 recipe | size_class=approx | 1 MB |
| `10mb.pdf` | 1 | `pdf.sized` | | approx | 10 MB |
| `50mb.pdf` | 2 | `pdf.sized` | | approx | 50 MB |
| `a4-unicode-embedded-font-1page.pdf` | 2 | `pdf.unicode` | embeds `ttf/loremfile-sans` subset; Greek/Cyrillic text | | 30 KB |
| `pdfa-1b-1page.pdf` | 2 | `pdf.pdfa` | PDF/A-1b with XMP; validate with veraPDF (optional) | | 20 KB |
| `form-fields-1page.pdf` | 2 | `pdf.form` | AcroForm: four text fields and two checkboxes, three filled (published in 1.5.0) | | 5 KB |
| `1000pages.pdf` | 2 | `pdf.basic` | | pages=1000 | 2.5 MB |

**Published in 1.12.0**: the six phase-1 rows that were not in the launch set. `a4-100pages.pdf` is 105,489 bytes, not 250 KB. `a4-rotated-90-1page.pdf` is written by pypdf, because fpdf2 2.8.9 has no page rotation; its stored page box stays portrait and `page_rotations` is `[90]`. `mixed-sizes-3pages.pdf` writes A5 as 419.53 by 595.28 points, because fpdf2 warns whenever the name is used.

### 3.2 Images

`png/` (`image/png`)

| Name | P | Generator | Params / notes | Expected props | ≈Size |
|---|---|---|---|---|---|
| `1x1.png` | 1 | `image.testcard` | single white pixel | 1×1 RGB | 70 B |
| `100x100.png` | 1 | `image.testcard` | colour bars + dimension label | 100×100 RGB | 2 KB |
| `640x480.png` | 1 | `image.testcard` | | 640×480 | 15 KB |
| `1920x1080.png` | 1 | `image.testcard` | | 1920×1080 | 60 KB |
| `3840x2160.png` | 1 | `image.testcard` | | 3840×2160 | 200 KB |
| `transparent-256x256.png` | 1 | `image.testcard` | mode=RGBA, alpha gradient | mode=RGBA | 20 KB |
| `grayscale-512x512.png` | 1 | `image.testcard` | mode=L | mode=L | 20 KB |
| `indexed-8bit-256x256.png` | 1 | `image.testcard` | mode=P, 64-colour palette | mode=P | 5 KB |
| `16bit-256x256.png` | 1 | `image.testcard` | mode=I;16 gradient | mode=I;16 | 30 KB |
| `interlaced-512x512.png` | 1 | `image.png_interlaced` | Adam7, written by hand: Pillow's PNG writer cannot (1.13.0) | interlaced=true | 25 KB |
| `animated-apng-10frames-128x128.png` | 1 | `image.animated` | 10 frames, 100 ms | frames=10, animated=true | 15 KB |
| `1mb.png` | 1 | `image.noise_sized` | seeded noise, dimensions chosen to reach size | approx | 1 MB |
| `10mb.png` | 1 | `image.noise_sized` | | approx | 10 MB |
| `8000x8000-low-entropy.png` | 2 | `image.testcard` | 64 MP, solid gradient (compresses small); description warns decoders need ≈ 190 MB RAM | 8000×8000 | 300 KB |

`jpg/` (`image/jpeg`)

| Name | P | Generator | Params / notes | Expected props | ≈Size |
|---|---|---|---|---|---|
| `100x100.jpg`, `640x480.jpg`, `1920x1080.jpg`, `4000x3000.jpg` | 1 | `image.testcard` | quality=85, 4:2:0 | dims | 3 KB–800 KB |
| `progressive-1920x1080.jpg` | 1 | `image.testcard` | progressive=True | progressive=true | 150 KB |
| `grayscale-640x480.jpg` | 1 | `image.testcard` | mode=L | mode=L | 20 KB |
| `cmyk-640x480.jpg` | 1 | `image.testcard` | mode=CMYK | mode=CMYK | 30 KB |
| `cmyk-640x640.jpg` | 2 | `image.testcard` (1.8.0); supersedes `cmyk-640x480.jpg`, which was built 640x640 under a 640x480 name and stays served | mode=CMYK, 640x640 | mode=CMYK, width, height | 25 KB |
| `quality-10-640x480.jpg` | 1 | `image.testcard` | quality=10 (artifacts) | | 8 KB |
| `exif-orientation-1-640x480.jpg`, `-3-`, `-6-`, `-8-` | 1 | `image.exif_orientation` | pixels stored so that correct display requires the rotation; label text shows "UP" only when honoured, except `-6-`, which was turned the wrong way and displays upside down; `-8-` is `image.exif_rotated` | exif_orientation ∈ {1,3,6,8} | 25 KB each |
| `exif-orientation-6-640x480-v2.jpg` | 2 | `image.exif_rotated` (1.18.0); supersedes `exif-orientation-6-640x480.jpg`, which stays served | orientation=6, stored 480x640 | exif_orientation=6, width, height, display_width, display_height, mode | 16 KB |
| `exif-gps-640x480.jpg` | 1 | `image.exif_gps` | GPS 0°N 0°E (Null Island), DateTimeOriginal 2020-01-01 | | 25 KB |
| `1mb.jpg`, `10mb.jpg` | 1 | `image.noise_sized` | | approx | |

`gif/` (`image/gif`): `1x1.gif` (P1), `static-256x256.gif` (P1), `animated-10frames-256x256.gif` (P1, frames=10, loop=0), `transparent-256x256.gif` (P1), `1mb.gif` (P2).

`webp/` (`image/webp`): `lossy-640x480.webp` (P1), `lossless-640x480.webp` (P1), `alpha-256x256.webp` (P1), `animated-10frames-256x256.webp` (P1), `1mb.webp` (P2).

`avif/` (`image/avif`, generated via `avifenc` from the PNG test card): `640x480.avif` (P1), `alpha-256x256.avif` (P1), `1920x1080.avif` (P2).

`svg/` (`image/svg+xml`, hand-written templates, **no `<script>`, no external refs**): `simple-shapes.svg` (P1: rect/circle/path, width/height attrs 200×200), `text-and-gradient.svg` (P1), `viewbox-responsive.svg` (P1: viewBox only, no width/height), `icons-24x24.svg` (P1), `with-embedded-png.svg` (P1: data-URI PNG), `large-2000x2000.svg` (P2), `1mb.svg` (P2: many paths).

`bmp/` (`image/bmp`): `24bit-256x256.bmp` (P1), `8bit-256x256.bmp` (P2).
`tiff/` (`image/tiff`): `rgb-640x480.tiff` (P1), `lzw-640x480.tiff` (P1, compression=tiff_lzw) and `multipage-3pages.tiff` (P1, frames=3), the last two phase-1 rows published early, in 1.9.0; also from 1.9.0 and outside phase 1, `16bit-gray-big-endian-640x480.tiff` (byte_order=MM, 16 bits per sample) and `cmyk-640x480.tiff` (mode=CMYK). **Their phase was restored on 2026-11-12**: the 1.9.0 rewrite of this line dropped the `(P1)` from the first two, which made §3.2 parse to 46 rows against the 48 of §5 and read as though two planned rows had never existed.
`ico/` (`image/x-icon`): `favicon-16-32-48.ico` (P1, sizes=[16,32,48]), `256x256.ico` (P2).
`heic/` (`image/heic`): `640x480.heic`, P2, published in 1.5.0. The toolchain gained `libheif-examples` for it (`heif-enc` with x265, `heif-convert` with libde265).

**Published in 1.13.0**: the other phase-1 rows of this section, 18 files. Where the build differs from the plan: `interlaced-512x512.png` is not written by `image.testcard`, because Pillow's PNG writer hard-codes the interlace flag to 0 and ignores the option (the option used to be accepted and the file came out plain; `image.testcard` now refuses it), so `image.png_interlaced` writes the Adam7 passes itself and Pillow's decoder reads them back to the plain test card; `16bit-256x256.png` is a diagonal ramp over the whole 16-bit range, because the ramp the generator used to write for that mode held only 8 bits of information, every sample below 256; `transparent-256x256.gif` is half transparent, since GIF transparency is on or off; `icons-24x24.svg` is a sprite of six icons, 144 by 24, each icon 24 by 24; `quality-10-640x480.jpg` and `lossless-640x480.webp` have their declared quality checked against the bytes and report no key for it, because published rows declare theirs. The `≈Size` figures remain estimates; the manifest holds the bytes.

### 3.3 Video

Common generation: `ffmpeg -f lavfi -i testsrc2=size=WxH:rate=FPS -f lavfi -i sine=frequency=440:sample_rate=48000 -t DUR`, `-map_metadata -1 -fflags +bitexact -flags:v +bitexact -flags:a +bitexact -threads 1`, video `libx264 -preset medium -crf 23 -pix_fmt yuv420p -x264-params threads=1`, audio `aac -b:a 128k`, `-movflags +faststart` for mp4/mov. Sized variants follow the recipe in §6.

`mp4/` (`video/mp4`)

| Name | P | Notes | Expected props | ≈Size |
|---|---|---|---|---|
| `360p-5s.mp4` | 1 | 640×360 30 fps | duration 5000 ms ± 100, vcodec=h264, acodec=aac | 300 KB |
| `720p-5s.mp4` | 1 | 1280×720 | | 700 KB |
| `non-faststart-720p-5s.mp4` | 2 | same resolution, duration and codecs as `720p-5s.mp4`, moov after mdat at file end (1.6.0) | faststart=false, moov_at_end=true | 2 MB |
| `720p-30s.mp4` | 1 | | | 4 MB |
| `1080p-10s.mp4` | 1 | 1920×1080 | | 3 MB |
| `1080p-60s.mp4` | 1 | | | 15 MB |
| `4k-5s.mp4` | 1 | 3840×2160 | | 8 MB |
| `vertical-1080x1920-5s.mp4` | 1 | | width=1080,height=1920 | 2 MB |
| `square-720x720-5s.mp4` | 1 | | | 800 KB |
| `no-audio-720p-5s.mp4` | 1 | `-an` | audio_streams=0 | 600 KB |
| `60fps-720p-5s.mp4` | 1 | rate=60 | fps=60 | 1.2 MB |
| `h264-baseline-720p-5s.mp4` | 1 | `-profile:v baseline -level 3.0` | | 800 KB |
| `rotated-90-metadata-720p-5s.mp4` | 1 | display-matrix rotation tag | rotation=90 | 700 KB |
| `1mb.mp4`, `10mb.mp4`, `50mb.mp4` | 1 | sized (§6: 1280×720 30 fps; durations 10 s / 60 s / 120 s) | approx | |
| `100mb.mp4` | 2 | | | 100 MB |
| `hevc-720p-5s.mp4`, `av1-720p-5s.mp4` | 2 | libx265 / libsvtav1 | | |

`webm/` (`video/webm`): `720p-5s-vp9.webm` (P1, libvpx-vp9 `-row-mt 0 -threads 1`, opus audio), `1080p-10s-vp9.webm` (P1), `720p-5s-vp8.webm` (P1, libvpx + vorbis), `alpha-vp9-512x512-5s.webm` (P1, yuva420p transparent).
`mkv/` (`video/x-matroska`): `720p-5s.mkv` (P1), and published in 1.10.0: `multi-audio-2-tracks-720p-5s.mkv` (P1; two AAC tracks, `track_tone_hz` 440 and 880) and `with-subtitles-720p-5s.mkv` (P1; embedded SRT, `scodec` subrip), **whose `(P1)` that rewrite dropped** (the 1.1.0 text had both, which is how §5 reaches 32; restored on 2026-11-13, as tiff's were), and, outside the plan, `with-chapters-720p-5s.mkv` (`chapters` 3; five seconds because the ten-second encode first proposed drifted on CI's AMD EPYC runner, the x264 case of `06` §4, while every five-second one reproduced). `vp9-opus-720p-5s.mkv` (VP9 and Opus in general Matroska; outside the plan) followed in 1.11.0, alone, because it is `expected_drift` (`11` §7.9b).
`mov/` (`video/quicktime`): `720p-5s.mov` (P1), `prores-720p-2s.mov` (P2).
`avi/` (`video/x-msvideo`): `640x480-5s.avi` (P1, mpeg4 + mp3).
`ogv/` (`video/ogg`): `720p-5s.ogv` (P1, theora + vorbis).
`ts/` (`video/mp2t`): `720p-5s.ts` (P1).
`hls/` (`application/vnd.apple.mpegurl` for `.m3u8`, `video/mp2t` for `.ts`): `720p-10s/index.m3u8` + `seg-000.ts`…`seg-004.ts` (P1, 2-second segments, relative URIs, `#EXT-X-ENDLIST`), `multi-bitrate/master.m3u8` with 360p/720p variants (P2; published in 1.7.0: the master names `../360p-10s/index.m3u8`, a new 360p rendition with its own five segments, and the existing `../720p-10s/index.m3u8`, each with BANDWIDTH, RESOLUTION and CODECS measured from its segments).

**Published in 1.14.0**: the other phase-1 rows of this section, 9 files (6 mp4 and 3 webm); the other 23 were published before. Where the build differs from the plan: `rotated-90-metadata-720p-5s.mp4` is the `720p-5s.mp4` encode with one field changed, the video track's display matrix, which the generator writes itself because ffmpeg 5.1 cannot (`rotation` 90 is the clockwise turn, stored frame still 1280×720); `alpha-vp9-512x512-5s.webm` draws a horizontal alpha ramp, and its decoded alpha spans 0 to 254 (VP9 is lossy) where the plan said only "transparent"; `1080p-60s.mp4` is 46.9 MB, `720p-30s.mp4` 11.8 MB and `4k-5s.mp4` 14.2 MB, about three times the sizes estimated above, because `testsrc2` is detailed motion. The `≈Size` figures remain estimates; the manifest holds the bytes.

### 3.4 Audio

Sources: `sine` 440 Hz; `stereo-lr` (L 440 Hz, R 880 Hz); `sweep` 20 Hz→20 kHz; `silence`; `noise-white` (`anoisesrc` seeded); `chirp-beeps` (1 beep per second, for sync tests).

`mp3/` (`audio/mpeg`): `sine-440hz-3s.mp3`, `sine-440hz-30s.mp3`, `stereo-lr-5s.mp3`, `sweep-20-20khz-10s.mp3`, `silence-5s.mp3`, `noise-white-5s.mp3`, `128kbps-30s.mp3`, `320kbps-30s.mp3`, `vbr-v2-30s.mp3`, `mono-22khz-64kbps-30s.mp3`, `with-id3v2-tags-3s.mp3` (tags via mutagen: title "Loremfile Test Tone", artist "loremfile.dev", album, year 2020, cover = `png/100x100.png`), `1mb.mp3`, `10mb.mp3`, all P1 (libmp3lame, `-write_xing 1`, bitexact). `100mb.mp3` P2.
`wav/` (`audio/wav`): `sine-440hz-3s-44k-16bit-stereo.wav`, `sine-440hz-3s-48k-24bit-stereo.wav` (published in 1.7.0, behind the 68-byte extensible header 24-bit writers produce), `sine-440hz-3s-8k-8bit-mono.wav`, `sine-440hz-3s-96k-32bit-float.wav`, `silence-5s.wav` (44.1 kHz 16-bit stereo), `10mb.wav`, `100mb.wav` (44.1 kHz 16-bit stereo sine 440 Hz; sized exactly, see §6), all P1. **Published in 1.10.0** besides the 8 kHz and 96 kHz rows, which were still planned then and are published in 1.16.0 (the 1.10.0 files are outside the plan, and they leave the sample-rate coverage those two give missing: all four are 44.1 kHz), one difference each from the 44.1 kHz 16-bit stereo file: `sine-440hz-3s-44k-16bit-mono.wav`, `sine-440hz-3s-44k-8bit-stereo.wav` (unsigned `pcm_u8`), `sine-440hz-3s-44k-32bit-float-stereo.wav` (format tag 3 with a `fact` chunk, `header_bytes` 58; ffmpeg's own float output is extensible, which the 24-bit file already covers, so the generator rewrites the header) and `with-list-chunk-3s.wav` (a LIST/INFO chunk before `data`, `header_bytes` 94, `info_tags`).
`flac/` (`audio/flac`): `sine-440hz-30s.flac`, `24bit-96k-10s.flac` (P1; 24-bit samples declared as 24 raw bits, 96 kHz stereo, `bit_depth` 24: published for FLAC only where it is not 16, so no earlier entry changed).
**Published in 1.16.0**, the 11 audio rows that were still unbuilt: mp3 `sweep-20-20khz-10s`, `noise-white-5s`, `128kbps-30s`, `320kbps-30s`, `vbr-v2-30s` and `mono-22khz-64kbps-30s`; wav `sine-440hz-3s-8k-8bit-mono`, `sine-440hz-3s-96k-32bit-float` (stereo, format tag 3, `header_bytes` 58), `silence-5s` and `100mb` (exactly 100,000,000 bytes, `wav_sized`); flac `24bit-96k-10s`. The sweep rises linearly from 20 Hz to 20 kHz across the file (`aevalsrc`, one closed-form phase) and the noise is `anoisesrc` with seed 1 and amplitude 0.5, so neither holds a tone and neither publishes `tone_hz`. **`128kbps-30s` and `320kbps-30s` are the sweep and not the sine the paragraph above defaults to**: a 440 Hz sine at 128 kbps for thirty seconds is `sine-440hz-30s.mp3` byte for byte, so the sine would have published the same bytes twice. The two wav rows that 1.10.0 did not replace are kept (owner, 2026-11-14): 8 kHz 8-bit mono and 96 kHz 32-bit float are the sample-rate coverage nothing else gives, and they are where readers disagree, so the four props the standard-library scoreboard (`07` §8) compares, `channels`, `sample_rate`, `bit_depth` and `duration_ms`, are held for all four new wav rows to what the file's own header says, read without ffprobe (`tests/unit/test_catalog_1_16.py`).
`ogg/` (`audio/ogg`): `vorbis-30s.ogg` P1; from 1.9.0 `flac-10s.ogg` (FLAC in Ogg), `vorbis-mono-22k-10s.ogg` (22,050 Hz, one channel), `vorbis-cover-art-10s.ogg` (four comments and the published `jpg/640x480.jpg` as cover, header over several pages) and `chained-2-streams-10s.ogg` (chains=2, measured from the pages). `opus/` (`audio/opus`): `30s.opus` P1; `cbr-32k-30s.opus` (1.7.0, constant 32 kbps). `m4a/` (`audio/mp4`): `aac-30s.m4a` P1; `aac-64k-44k-30s.m4a` (1.7.0, 64 kbps at 44.1 kHz). `aac/` (`audio/aac`): `adts-30s.aac` P1. `aiff/` (`audio/aiff`): `3s.aiff` P1. All of these use the `sine` source at 48 kHz stereo (aiff: 44.1 kHz 16-bit) unless the name says otherwise. `wma`: excluded (no free encoder in toolchain).

### 3.5 Office documents

`docx/` (`application/vnd.openxmlformats-officedocument.wordprocessingml.document`, python-docx, zip normalised): `1page.docx`, `10pages.docx`, `with-images.docx` (2 PNG), `with-table.docx`, `with-headers-footers.docx`, `with-headings-and-toc.docx` (TOC field, updates on open), `with-comments.docx`, `unicode-multilingual.docx`, `1mb.docx`, `10mb.docx` (P1). `with-tracked-changes.docx` (published in 1.6.0: one insertion, one deletion and one anchored comment), `anchored-image-with-alt-text.docx` (published in 1.7.0: one JPEG floating in a `wp:anchor`, with alt text), `with-footnotes.docx`, `50mb.docx` (P2).
`xlsx/` (`…spreadsheetml.sheet`, openpyxl): `1sheet-10rows.xlsx`, `1sheet-1000rows.xlsx`, `1sheet-100k-rows.xlsx`, `3sheets.xlsx`, `3sheets-with-formulas.xlsx` (published in 1.5.0: a summary sheet whose formulas read the other two, one of them through a quoted sheet name), `with-formulas.xlsx` (SUM/AVERAGE/IF/VLOOKUP, cached values written), `with-types-and-formats.xlsx` (dates, times, booleans, percentages, currency, scientific, text-that-looks-numeric), `with-merged-cells.xlsx`, `with-frozen-header-and-autofilter.xlsx`, `with-chart.xlsx`, `with-images.xlsx`, `unicode-strings.xlsx`, `1mb.xlsx`, `10mb.xlsx` (P1). `with-data-validation.xlsx`, `with-hyperlinks.xlsx`, `1m-rows.xlsx` (≈ 60 MB), P2.
`pptx/` (`…presentationml.presentation`, python-pptx): `1slide.pptx`, `10slides.pptx`, `with-images.pptx`, `with-notes.pptx`, `with-table-and-chart.pptx`, `1mb.pptx`, `10mb.pptx` (P1). **Published in 1.10.0**, one difference each: `aspect-4-3-5slides.pptx` (planned as `4x3-5slides.pptx`, renamed because `NxM` in a name always means pixels), `with-table.pptx` (`tables` 1), `with-chart.pptx` (`charts` 1; its embedded workbook's dates are pinned, see `06` §4) and `with-hidden-slide.pptx` (`hidden_slides` 1).
`rtf/` (`application/rtf`, hand-written): `simple.rtf`, `with-table-and-formatting.rtf` (P1).
`odt/`, `ods/`, `odp/` (odfpy), P2. `xls/` (BIFF via xlwt), `doc/`, `ppt/`: P2 if a maintained writer exists, else excluded.
`epub/` (`application/epub+zip`): `epub3-3chapters.epub`, `epub2-3chapters.epub`, `with-images.epub` (P1); `with-toc-nav-and-css.epub` P2.

**Published in 1.12.0**: the other phase-1 rows of this section, 19 files. Where the build differs from the plan above: `xlsx/1sheet-100k-rows.xlsx` is named for its 100,000 records, so its sheet measures 100,001 rows with the header (`tests/unit/test_path_claims.py` pins that reading); `xlsx/3sheets.xlsx` holds three different blocks of ten records, not one block three times; `docx/10pages.docx` takes its pages from forced page breaks, because a .docx stores no page count, and reports them as `min_pages`; `pptx/with-table-and-chart.pptx` is three slides, one with a table and one with a chart, now that `with-table.pptx` and `with-chart.pptx` exist apart; `epub/epub2-3chapters.epub` is EPUB 2.0.1, with an NCX and no navigation document. The `≈Size` figures remain estimates; the manifest holds the bytes.

### 3.6 Text

`txt/` (`text/plain; charset=utf-8` unless noted)

| Name | P | Notes | Expected props |
|---|---|---|---|
| `lorem-1kb.txt`, `lorem-10kb.txt`, `lorem-100kb.txt`, `lorem-1mb.txt`, `lorem-10mb.txt` | 1 | exact bytes (decimal), LF, lorem paragraphs, cut at a word boundary then padded with spaces before the final `\n` (the padding may be long, e.g. up to ~80 trailing spaces; no width limit) | size_class=exact |
| `lorem-1mib.txt`, `lorem-10mib.txt` | 1 | exact binary sizes | exact |
| `lf.txt`, `crlf.txt`, `cr.txt`, `mixed-line-endings.txt` | 1 | 100 lines | line_ending |
| `utf8-bom.txt` | 1 | | bom=true |
| `utf16le-bom.txt`, `utf16be-bom.txt` (`text/plain; charset=utf-16`), `utf32le-bom.txt` (`charset=utf-32`) | 1 | | encoding |
| `utf16be-no-bom.txt` (`charset=utf-16be`) | 2 | ASCII code units, no byte-order marker (1.6.0) | bom=false, byte_order=be |
| `latin1.txt` (`charset=iso-8859-1`), `windows-1252.txt` (`charset=windows-1252`), `shift-jis.txt` (`charset=shift_jis`), `gb2312.txt` (`charset=gb2312`) | 1 | native-script lorem | encoding |
| `utf8-multilingual.txt` | 1 | Latin, Greek, Cyrillic, Arabic, Hebrew, Devanagari, Thai, CJK, Hangul, emoji incl. ZWJ sequences and skin tones, combining marks, bidi controls, NBSP, ZWSP | encoding=utf-8 |
| `emoji-only.txt`, `whitespace-only.txt`, `single-line-no-trailing-newline.txt`, `very-long-line-1mb.txt` (one line), `10k-lines.txt`, `tabs-and-spaces.txt`, `control-characters.txt` (C0 except NUL, LF, CR, TAB; edge_case=true), `nul-bytes.txt` (contains `\0`, edge_case=true) | 1 | | |
| `100mb.txt` | 2 | exact | |

`md/` (`text/markdown; charset=utf-8`): `readme-style.md`, `all-elements.md` (headings, emphasis, lists, nested lists, tables, code fences with languages, blockquotes, links, images pointing to `png/640x480.png`, footnotes, HTML block), `frontmatter-yaml.md`, `1mb.md` (P1). `long-with-toc-and-footnotes.md` (P2, 1.7.0): a contents list linking every section by anchor, and numbered footnotes.
`html/` (`text/html; charset=utf-8`): `basic.html`, `all-elements.html` (semantic sections, forms without action, tables, `<video>`/`<audio>`/`<img>` pointing at fixtures), `with-inline-css.html`, `with-inline-js.html` (only `console.log`; sandboxed by CSP), `utf8-multilingual.html`, `rtl-arabic.html`, `email-newsletter-table-layout.html`, `xhtml-strict.xhtml` (`application/xhtml+xml`), `1mb.html` (P1).
`css/` (`text/css`): `basic.css`, `1mb.css` (P1). `js/` (`text/javascript`): `hello-console.js` (P1). `json`-adjacent web: `webmanifest/site.webmanifest` (`application/manifest+json`) P1.
`srt/` (`application/x-subrip`): `3-cues.srt`, `utf8-multilingual.srt`, `1000-cues.srt` (P1). `vtt/` (`text/vtt`): `3-cues.vtt`, `with-styles-and-regions.vtt` (P1).
`log/` (`text/plain`): `nginx-access-1000-lines.log`, `apache-error-100-lines.log`, `json-lines-app-1000.log`, `syslog-rfc5424-100-lines.log`, `10mb.log` (P1).
`ipynb/` (`application/x-ipynb+json`): `simple-with-outputs.ipynb` P1. `har/` (`application/json`): `simple-3-requests.har` P1.

### 3.7 Data

`csv/` (`text/csv; charset=utf-8`): `people-10.csv`, `people-1000.csv`, `people-100k.csv`, `orders-10k.csv`, `people-10-semicolon.csv`, `people-10-crlf.csv`, `people-10-no-header.csv`, `people-10-quoted-newlines.csv`, `people-10-utf8-bom.csv`, `people-10-latin1.csv` (`charset=iso-8859-1`), `people-10-utf16le.csv` (`charset=utf-16`), `wide-1000-columns-10-rows.csv`, `header-only.csv`, `1mb.csv`, `10mb.csv`, `50mb.csv` (P1). `people-10-quoted-commas.csv` was added in 1.3.0 from launch feedback and is outside the plan. `100mb.csv`, `people-1m.csv.gz` (under `gz/`), P2.
`tsv/` (`text/tab-separated-values`): `people-1000.tsv` P1.
`json/` (`application/json`): `people-10.json`, `people-1000.json`, `people-100k.json`, `products-100.json`, `object-nested-5-levels.json`, `nested-100-levels.json`, `all-types.json` (null/bool/int/float/exponent/2^63/negative zero/unicode escapes/surrogate pairs/empty containers), `unicode-escaped.json`, `pretty-printed.json`, `minified.json`, `empty-object.json`, `empty-array.json`, `top-level-string.json`, `large-numbers.json` (integers beyond 2^53), `1mb.json`, `10mb.json` (P1). `100mb.json` P2.
`ndjson/` (`application/x-ndjson`): `people-1000.ndjson`, `people-100k.ndjson` (P1).
`xml/` (`application/xml; charset=utf-8`): `people-10.xml`, `people-1000.xml`, `with-namespaces.xml`, `with-cdata-and-comments.xml`, `with-internal-dtd.xml` (internal subset only, no external entities), `utf16.xml`, `rss2-feed.xml` (`application/rss+xml`), `atom-feed.xml` (`application/atom+xml`), `sitemap-sample.xml`, `soap-envelope.xml`, `1mb.xml` (P1).
`yaml/` (`application/yaml`): `people-10.yaml`, `config-all-types.yaml` (anchors, aliases, multi-document, block scalars, dates), `1mb.yaml` (P1). `toml/` (`application/toml`): `config.toml`, `all-types.toml` (P1). `ini/` (`text/plain`): `config.ini` P1.
`parquet/` (`application/vnd.apache.parquet`, pyarrow): `people-1000.parquet` (snappy), `people-100k.parquet` (snappy), **published in 1.10.0:** `people-1000-gzip.parquet` (P1) and `nested-types.parquet` (P1; structs and a map, held to `column_types`), both in the 1.1.0 plan and unmarked by that rewrite (restored on 2026-11-13, so the parquet row count is 7 again), and, outside the plan, `people-1000-zstd.parquet` and `people-1000-10-row-groups.parquet` (`row_groups` 10); planned: `people-100k-zstd.parquet`, `people-100k-uncompressed.parquet`, `all-arrow-types.parquet` (int8…int64, uint8…uint64, float32, float64, bool, string, large_string, binary, date32, date64, time64[us], timestamp[us, UTC], timestamp[ns] naive, duration[ms], decimal128(18,4), list<int32>, struct<a:int32,b:string>, map<string,int32>; no float16), P1. `orders-1m.parquet` P2.
`avro/` (`application/avro`, fastavro): `people-1000.avro`, `people-100k.avro` (P1).
`arrow/` (`application/vnd.apache.arrow.file`): `people-1000.arrow` P1; from 1.9.0 `people-1000-zstd.arrow` (compression=zstd), `people-1000.arrows` (the IPC stream format, `application/vnd.apache.arrow.stream`), `people-1000-10-batches.arrow` (row_groups=10) and `all-types.arrow` (nine column types, nulls in each).
`sqlite/` (`application/vnd.sqlite3`): `people-1000.sqlite`, `people-100k.sqlite`, `multi-table-with-fk-indexes-views.sqlite` (people, orders, products; FK; 2 indexes; 1 view; 1 trigger), `fts5-people.sqlite`, `empty-schema-only.sqlite`, `1mb.sqlite`, `10mb.sqlite` (P1).
`sql/` (`application/sql`): `people-1000-inserts-portable.sql`, `schema-and-data-postgres.sql`, `schema-and-data-mysql.sql`, `schema-and-data-sqlite.sql` (P1).
`geojson/` (`application/geo+json`): `points-100.geojson`, `polygons-10.geojson`, `feature-collection-mixed.geojson`, `1mb.geojson` (P1). `gpx/` (`application/gpx+xml`): `track-100-points.gpx`, `waypoints-10.gpx` (P1). `kml/` (`application/vnd.google-earth.kml+xml`): `placemarks-10.kml` P1; `kmz/` (`application/vnd.google-earth.kmz`): `placemarks-10.kmz` P1.

### 3.8 Archives

`zip/` (`application/zip`): `3-text-files.zip`, `nested-directories.zip`, `100-files.zip`, `1000-files.zip`, `empty.zip` (22 bytes), `stored-uncompressed.zip`, `unicode-filenames.zip` (UTF-8 flag bit 11), `with-empty-directories.zip`, `mixed-fixtures.zip` (pdf, png, csv, json), `with-archive-comment.zip`, `aes256-password-loremfile.zip` (pyzipper, password `loremfile`), `zip64-70000-empty-files.zip` (1.6.0: 70,000 empty members force ZIP64 entry counts; 7,420,098 bytes measured, zero uncompressed payload), `1mb.zip`, `10mb.zip`, `100mb.zip` (incompressible payload), P1.
`tar/`: `3-text-files.tar` (`application/x-tar`), `3-text-files.tar.gz` (`application/gzip`), `3-text-files.tar.bz2` (`application/x-bzip2`), `3-text-files.tar.xz` (`application/x-xz`), `3-text-files.tar.zst` (`application/zstd`), `nested-directories.tar`, `with-symlinks.tar` (relative symlinks only), `long-names-pax.tar`, `1000-files.tar`, `10mb.tar.gz` (P1).
`gz/` (`application/gzip`): `lorem-1mb.txt.gz`, `noise-1mb.bin.gz`, `multi-member-3.gz` (three concatenated members), P1. `bz2/`, `xz/`, `zst/`: `lorem-1mb.txt.{bz2,xz,zst}` (P1).
`7z/` (`application/x-7z-compressed`, py7zr): `3-text-files.7z`, `lzma2-1mb.7z` (P1).
`rar/`: excluded (proprietary compressor).

### 3.9 Fonts

Family "Loremfile Sans", generated with fontTools: ASCII printable glyphs drawn as boxes/bars of varying advance widths (so text renders as visible blocks), `head.created = head.modified = 2020-01-01`, OS/2 and name tables filled, license string "CC0-1.0".
`ttf/loremfile-sans.ttf` (`font/ttf`), `otf/loremfile-sans.otf` (`font/otf`, CFF), `woff/loremfile-sans.woff` (`font/woff`), `woff2/loremfile-sans.woff2` (`font/woff2`), P1. `ttf/loremfile-sans-variable.ttf` (weight axis), P2.

### 3.10 Raw bytes: `bin/` (`application/octet-stream`)

| Name | P | Pattern | Bytes |
|---|---|---|---|
| `1-byte.bin` | 1 | `0x00` | 1 |
| `1kb.bin`, `10kb.bin`, `100kb.bin`, `1mb.bin`, `10mb.bin`, `50mb.bin`, `100mb.bin` | 1 | `hashlib.shake_256(ctx.seed).digest(n)`, the standard seed (`sha256("loremfile:" + path)`) | 10^3 … 10^8 exact |
| `1kib.bin`, `1mib.bin`, `10mib.bin` | 1 | same | 2^10, 2^20, 10·2^20 |
| `1mb-minus-1.bin`, `1mb-plus-1.bin`, `10mb-minus-1.bin`, `10mb-plus-1.bin`, `1mib-minus-1.bin`, `1mib-plus-1.bin`, `10mib-minus-1.bin`, `10mib-plus-1.bin` | 1 | same | nominal ∓ 1 |
| `zeros-1mb.bin`, `zeros-10mb.bin` | 1 | all `0x00` | exact |
| `ones-1mb.bin` | 1 | all `0xFF` | exact |
| `incrementing-1mb.bin` | 1 | `0x00..0xFF` repeating | exact |
| `100mib.bin`, `100mb-plus-1.bin`, `100mib-plus-1.bin` | 2 | | (exceeds REQ-23's 100,000,000-byte cap; needs the cap revisited; see Q-22) |

Total P1 `bin/` = **230,715,033 bytes** (23 rows), **measured** from the built fixtures in
M3.1, not estimated.

> **Why `100mib.bin` is phase 2 (resolved 2026-09-07).** At 104,857,600 bytes it exceeds
> REQ-23's cap of 100,000,000 bytes per fixture, which `05` §1 rule 4 and `13` §5 restate
> and which `06` §3 says `allow_large` may not override in P1. The row was listed as
> phase 1 by oversight: its `-plus-1` variant was already deferred. It is deferred
> rather than excepted: **nothing gets an exception at launch.** Whether the cap itself
> should become 104,857,600 so the top-end boundary pairs become possible is Q-22, to be
> answered from operational data at the month-6 retrospective (`15` M6.4), not now.
>
> `catalog/bin.yaml` does not carry the row at all. The catalog is what `loremfile build`
> reads, and `--all` selects every active fixture regardless of phase, so a phase-2 row
> over the cap would fail validation on every full build. The row returns to the catalog
> only if Q-22 raises the cap.

### 3.11 Calendar, contacts, mail

`ics/` (`text/calendar; charset=utf-8`): `single-event.ics`, `all-day-event.ics`, `recurring-weekly-rrule.ics`, `with-vtimezone.ics`, `100-events.ics` (P1).
`vcf/` (`text/vcard; charset=utf-8`): `vcard3-single-v2.vcf`, `vcard4-single-v2.vcf`, `vcard3-single.vcf` and `vcard4-single.vcf` (withdrawn in 1.17.0), `with-photo.vcf` (base64 `png/100x100.png`), `100-contacts.vcf` (P1).
`eml/` (`message/rfc822`): `plain-text.eml`, `multipart-html-and-text.eml`, `with-attachments.eml` (pdf + png), `with-inline-cid-image.eml`, `utf8-encoded-subject-and-names.eml` (P1). Fixed `Date: Wed, 01 Jan 2020 00:00:00 +0000`, fixed `Message-ID` and MIME boundaries.
`mbox/` (`application/mbox`): `3-messages.mbox` P1.

### 3.12 Certificates and misc binary

`pem/` (`application/x-pem-file`): `self-signed-ed25519-cert.pem` (Ed25519 key derived from a fixed public seed, so the key is publicly derivable and the description says so; `CN=fixture.example`, never a real host; certificate is deterministic; **the private key is never written to a fixture**), `csr-ed25519.pem` (P1). `der/`: `self-signed-ed25519-cert.der` (`application/pkix-cert`) P1. RSA/ECDSA variants: P2 only if deterministic signing is available.
`wasm/` (`application/wasm`): `minimal-add.wasm` (exports `add(i32,i32)`), hand-assembled bytes, P1.
`bin`-like documents: `pcap/` (`application/vnd.tcpdump.pcap`): `3-packets.pcap` (synthetic Ethernet/IP/UDP with example addresses), P2.

### 3.13 Edge cases: `edge/` (Content-Type = what the extension claims; `X-Robots-Tag: noindex`; `edge_case: true`)

| Name | P | Defect | Source |
|---|---|---|---|
| `zero-byte.pdf`, `zero-byte.txt`, `zero-byte.json`, `zero-byte.png`, `zero-byte.zip`, `zero-byte.csv`, `zero-byte.mp4` | 1 | zero-byte | |
| `pdf-truncated-60pct.pdf` | 1 | truncated | `pdf/a4-3pages.pdf` |
| `jpg-truncated-50pct.jpg` ← `jpg/640x480.jpg`; `png-truncated-50pct.png` ← `png/640x480.png`; `mp4-truncated-50pct.mp4` ← `mp4/720p-5s.mp4`; `mp3-truncated-50pct.mp3` ← `mp3/sine-440hz-3s.mp3`; `zip-truncated-50pct.zip` ← `zip/3-text-files.zip`; `docx-truncated-50pct.docx` ← `docx/1page.docx`; `parquet-truncated-50pct.parquet` ← `parquet/people-1000.parquet`; `gz-truncated-50pct.gz` ← `gz/lorem-1mb.txt.gz` | 1 | truncated (first 50 % of bytes, rounded down) | `depends_on` as listed |
| `png-with-pdf-extension.pdf` ← `png/100x100.png`; `pdf-with-png-extension.png` ← `pdf/a4-1page.pdf`; `html-with-jpg-extension.jpg` ← `html/basic.html`; `exe-header-with-txt-extension.txt` (the two bytes `MZ` + `txt/lorem-1kb.txt` bytes; not an executable; `policy_exceptions: [mz-prefix]`; `defect: magic-prefix`, `magic: "MZ"`) | 1 | mismatched-extension / magic-prefix | `depends_on` as listed |
| `json-trailing-comma.json`, `json-single-quotes.json`, `json-comments.json` | 1 | invalid-syntax | |
| `json-nan-infinity.json`, `json-duplicate-keys.json` | 1 | nonstandard (parses in lenient parsers, not per RFC 8259) | |
| `json-bom.json` (valid JSON preceded by a UTF-8 BOM) | 1 | bom | |
| `csv-ragged-rows.csv`, `csv-unbalanced-quotes.csv`, `csv-mixed-delimiters.csv` | 1 | invalid-syntax | |
| `xml-unclosed-tag.xml`, `xml-wrong-encoding-declaration.xml` | 1 | invalid-syntax | |
| `html-unclosed-tags.html` | 1 | invalid-syntax | |
| `html-deeply-nested-10000-divs.html` | 1 | stress | |
| `utf8-invalid-bytes.txt`, `utf8-overlong-encoding.txt`, `utf16-missing-bom.txt` | 1 | invalid-encoding | |
| `yaml-billion-laughs-safe-10-levels.yaml` (bounded, expands to < 1 MB) | 1 | stress | |
| `zip-directory-traversal-name.zip` (entry named `../evil.txt` containing lorem; extractors must sanitise; description explains) | 1 | hostile-name | |
| `pdf-no-eof-marker.pdf`, `pdf-xref-offset-wrong.pdf` | 2 | invalid-syntax | |
| `svg-with-script.svg` | | **excluded** (see policy §5) | |

Every published row also carries `compare_with` (the valid fixture of the same announced
type) and `outcome` (`must-fail`, `may-recover` or `varies`) in its `edge` block, and its
manifest entry carries a measured `damage` sentence: `04-manifest-and-discovery.md` §1.3.1.

`pdf-zip-polyglot.pdf` and `gif-zip-polyglot.gif` (`defect: polyglot`, valid as two formats at once, `also_valid_as: zip`) were added in 1.4.0. The catalog marks them phase 1, but they are outside the plan and not among the 38 of §5; their table row was moved here on 2026-11-13 so that this table's phase-1 rows are the plan's.

**The polyglots carry a caveat, not a warning about the files themselves.** Both are inert
(a page of text and a 4x4 image, each with one text entry in the archive half), but the
*shape* is the shape malware delivery uses, so scanners, mail gateways and corporate
proxies sometimes refuse a polyglot on sight, and some strip the trailing archive on the
way through. A download that arrives short or not at all is that, not a broken fixture:
`sha256sums.txt` distinguishes the two. The caveat is stated in each fixture's
`description` and on the `/edge` page, because the person who needs it is the one fetching
the file, not the one reading this document.

## 4. Tag vocabulary (`catalog/_tags.yaml`)

`document`, `image`, `video`, `audio`, `data`, `archive`, `font`, `text`, `binary`, `mail`, `calendar`, `geo`, `web`, `multi-page`, `animated`, `transparent`, `sized`, `boundary`, `encoding`, `unicode`, `large`, `stress`, `invalid`, `truncated`, `mismatched`, `encrypted`, `polyglot`, `dataset-people`, `dataset-orders`, `dataset-products`, `codec-h264`, `codec-vp9`, `codec-aac`, `codec-opus`, `codec-mp3`.

## 5. Phase 1 totals (row counts from §3; bytes are estimates until M3.9 records actuals)

| Family | Formats | P1 files | ≈ Bytes |
|---|---|---|---|
| documents | pdf, docx, xlsx, pptx, rtf, epub | 54 | 60 MB |
| images | png, jpg, gif, webp, avif, svg, bmp, tiff, ico | 48 | 25 MB |
| video | mp4, webm, mkv, mov, avi, ogv, ts, hls | 32 | 110 MB |
| audio | mp3, wav, flac, ogg, opus, m4a, aac, aiff | 27 | 130 MB |
| text | txt, md, log, ini, srt, vtt | 43 | 25 MB |
| web | html, css, js, webmanifest, ipynb, har | 15 | 3 MB |
| data | csv, tsv, json, ndjson, xml, yaml, toml, parquet, avro, arrow, sqlite, sql, geojson, gpx, kml, kmz | 80 | 200 MB |
| archives | zip, tar, gz, bz2, xz, zst, 7z | 33 | 135 MB |
| fonts | ttf, otf, woff, woff2 | 4 | < 1 MB |
| binary | bin, wasm | 24 | 231 MB (`bin/` **measured**: 230,715,033) |
| calendar-mail | ics, vcf, eml, mbox | 15 | < 1 MB |
| certificates | pem, der | 3 | < 1 MB |
| edge | edge | 38 | 30 MB |
| **Total** | | **416** | **≈ 0.96 GB** |

**Measured, the launch set only (M3.9, 2026-09-16).** The table above counts all 416
phase-1 rows and stays an estimate until P1b is built; these are the 223 launch fixtures
that `manifest.json` held then, from the manifest's own `bytes` (the 5 rows withheld until
1.2.0 are not counted).

| Family | Files | Bytes |
|---|---|---|
| binary | 24 | 230,715,074 |
| archives | 17 | 110,890,486 |
| data | 32 | 59,678,726 |
| documents | 28 | 34,558,037 |
| video | 17 | 27,452,934 |
| audio | 14 | 24,232,973 |
| text | 23 | 23,948,605 |
| images | 27 | 13,623,370 |
| edge | 19 | 1,002,742 |
| fonts | 4 | 12,804 |
| web | 9 | 11,040 |
| calendar-mail | 7 | 10,068 |
| certificates | 2 | 901 |
| **Total** | **223** | **526,137,760** (0.53 GB) |

The launch set comes in an order of magnitude under the 8 GB budget, so the deferral
fallback below is not needed for launch.

**Measured, documents P1b (1.12.0).** The 25 rows add 25,892,827 bytes, from the manifest: pdf 121,623 (6 files), docx 193,946 (5), xlsx 15,251,016 (7), pptx 10,309,326 (4), rtf 3,118 (1) and epub 13,798 (2). Two files are most of it: `xlsx/1sheet-100k-rows.xlsx` (15,189,863) and `pptx/10mb.pptx` (10,200,536).

**Measured, images P1b (1.13.0).** §3.2 lists 48 phase-1 image rows, as the table above counts, once `tiff/lzw-640x480.tiff` and `tiff/multipage-3pages.tiff` are read as the phase-1 rows they were specified as: both were published early in 1.9.0, and that release's rewrite of the tiff line dropped their `(P1)`, so §3.2 parsed to 46 until the marking was restored above. **The table's 48 and the total of 416 were right, and stand.** Thirty of the 48 were published before this change: the 27 launch images, `jpg/exif-orientation-8-640x480.jpg` (1.6.0) and those two tiffs, leaving the 18 built here. The 34 image-format entries then in the manifest also held `jpg/cmyk-640x640.jpg` and `heic/640x480.heic` (phase 2) and the two 1.9.0 tiffs that are outside phase 1. The 18 rows add 10,147,946 bytes, from the manifest: png 10,060,040 (5 files), jpg 67,592 (5), gif 8,647 (2), webp 6,824 (2), avif 1,719 (1) and svg 3,124 (3), of which `png/10mb.png` (10,015,195) is nearly all. **A family's remainder is counted from §3, never by subtracting the manifest from this table**: documents came to 25 rather than 17 that way, and images to 18 rather than 14, because published phase-2 rows and rows added outside the plan are not members of the number being subtracted from.

**Measured, video P1b (1.14.0).** §3.3 lists 32 phase-1 video rows, as the table counts, once `mkv/multi-audio-2-tracks-720p-5s.mkv` and `mkv/with-subtitles-720p-5s.mkv` are read as the phase-1 rows they were specified as: both were published early, in 1.10.0, and that release's rewrite of the mkv line dropped their `(P1)`, so §3.3 parsed to 30 until the marking was restored above. **The table's 32 and the total of 416 were right, and stand.** Twenty-three of the 32 were published before this change (the 21 launch rows and those two), leaving the 9 built here. They add 81,352,148 bytes, from the manifest: mp4 78,764,877 (6 files) and webm 2,587,271 (3), of which `mp4/1080p-60s.mp4` (46,926,750) is more than half. The 33 video-format entries then in the manifest also held ten files that are not among the 32: `mp4/non-faststart-720p-5s.mp4` and the seven `hls/360p-10s/` and `hls/multi-bitrate/` files (phase 2), and `mkv/with-chapters-720p-5s.mkv` and `mkv/vp9-opus-720p-5s.mkv` (phase 1 in the catalog, outside the plan). 33 published against 32 planned read as finished and over target; the remainder was 9.

**Measured, audio P1b (1.16.0).** §3.4 lists 27 phase-1 audio rows, as the table counts. **The table's 27 and the total of 416 were right, and stand.** Sixteen of the 27 were published before this change, leaving the 11 built here. They add 106,623,873 bytes, from the manifest: wav 103,210,146 (4 files), mp3 2,346,383 (6) and flac 1,067,344 (1), of which `wav/100mb.wav` (100,000,000) is nearly all. The 37 audio-format entries then in the manifest also held ten files that are not among the 27: four wav (1.10.0), four ogg (1.9.0), `opus/cbr-32k-30s.opus` and `m4a/aac-64k-44k-30s.m4a` (1.7.0). With this batch every one of the 27 is published.

**The plan index, `catalog/_plan.yaml`.** The 416 rows are listed there, one `{format, name}` each, in §3's order, written by reading §3 section by section; `tests/unit/test_plan.py` reproduces every family total above and the 416 from it, and holds it against the catalog. **What is left to build is that list minus `catalog/*.yaml`**, never this table minus the manifest, and not a parse of §3: three counts made those ways were wrong (17 for 25 documents, 14 for 18 images, 134 for a remainder that was 177 before the documents and images). The catalog marks every row added since launch phase 1, so 25 catalog rows have phase 1 and are not among the 416; the test names each with the release the manifest says added it: `csv/people-10-quoted-commas` (1.3.0), the two polyglots (1.4.0), four ogg, two tiff and four arrow (1.9.0), four wav, two parquet, four pptx and `mkv/with-chapters-720p-5s` (1.10.0), and `mkv/vp9-opus-720p-5s` (1.11.0). One plan row is not what §3 reads as: `wav/sine-440hz-3s-48k-24bit-stereo.wav` is catalogued, and frozen in the manifest, as phase 2. `wav/sine-440hz-3s-8k-8bit-mono.wav` and `wav/sine-440hz-3s-96k-32bit-float.wav` stay in the plan and in §5's audio 27: 1.10.0 added four neighbours, not replacements, and nothing records a decision to drop them.

Many fixtures are cheap variants; the byte budget (≤ 8 GB) and the generation time budget (≤ 25 min in CI, see `06`) are the binding constraints, not the file count. If CI time is exceeded, defer `4k-5s.mp4`, `1080p-60s.mp4`, `100mb.zip`, `100mb.wav` and the 100k-row family to P2; the implementation plan lists this fallback. M3.9 replaces the estimates above with measured values.

## 6. Sizing recipes (every size-named fixture)

`util/sizing.py` provides `fit(target, tolerance, make, n0, n_min, n_max, max_iter=12)`: `make(n)` builds the file from one monotone integer parameter `n`; `fit` starts at `n0`, scales `n` proportionally to `target / len(make(n))` (secant step, then bisection once bracketed) and stops when `|len - target| ≤ tolerance × target`. If it cannot converge in `max_iter` it fails the build with the closest attempt: a fixture is never published outside its size class. `tolerance` is 0.05 for `approx`. Exact classes do not use `fit`; they compute the size arithmetically.

| Fixtures | Class | Content | Parameter `n` / arithmetic |
|---|---|---|---|
| `bin/*` | exact / boundary | SHAKE-256 stream, zeros, ones, incrementing | byte count directly |
| `txt/lorem-*`, `txt/very-long-line-1mb.txt`, `txt/100mb.txt`, `md/1mb.md`, `html/1mb.html`, `css/1mb.css`, `log/10mb.log` | **exact** | lorem text / repeated log lines | cut at the last word (md/txt), last line (log), or before the closing tag (html: padding goes inside a trailing `<!-- -->` comment; css: inside a trailing `/* */` comment), then pad with spaces to `target − 1` and end with `\n` |
| `wav/10mb.wav`, `wav/100mb.wav` | **exact** | 44.1 kHz 16-bit stereo sine | frames = (target − 44) // 4; data chunk = frames × 4; header 44 bytes; `target − 44` must be divisible by 4 (10,000,000 and 100,000,000 both are) |
| `mp3/1mb.mp3`, `mp3/10mb.mp3`, `mp3/100mb.mp3` | approx | sine 440 Hz, 44.1 kHz stereo, CBR 128 kbps, no Xing/ID3 | duration_s = target × 8 / 128000 × 0.995; verify, then one `fit` step on duration if outside tolerance |
| `mp4/1mb.mp4`, `10mb.mp4`, `50mb.mp4`, `100mb.mp4` | approx | testsrc2 1280×720 30 fps + sine, H.264 + AAC 128 kbps | fixed durations 10 s / 60 s / 120 s / 240 s; video bitrate = target × 8 / duration − 128000 with `-b:v -minrate -maxrate` equal and `-bufsize` 2× (two-pass); `fit` corrects the remainder. **Corrected in M3.6**: this formula carried a × 0.97 discount for muxer overhead. Measured overhead is far smaller, and the discount landed `1mb.mp4` 4.85 % under target, inside tolerance but one encoder change from failing the build (10 MB was 2.06 % under, 50 MB 2.76 %). The seed is now undiscounted |
| `pdf/1mb.pdf`, `10mb.pdf`, `50mb.pdf` | approx | A4 pages, each embedding one seeded-noise 512×512 JPEG (quality 90, ≈ 250 KB, incompressible) plus a caption | `n` = pages |
| `png/1mb.png`, `png/10mb.png`, `jpg/1mb.jpg`, `jpg/10mb.jpg` | approx | seeded RGB noise (incompressible) | `n` = side length of a square image (PNG level 6; JPEG quality 95, 4:4:4) |
| `gif/1mb.gif`, `webp/1mb.webp` (P2) | approx | noise frames | `n` = frames |
| `docx/1mb.docx`, `10mb.docx`, `50mb.docx`; `xlsx/1mb.xlsx`, `10mb.xlsx`; `pptx/1mb.pptx`, `10mb.pptx` | approx | one lorem paragraph/row/slide per embedded seeded-noise 256×256 PNG (≈ 190 KB, incompressible) | `n` = images |
| `csv/1mb.csv`, `10mb.csv`, `50mb.csv`, `100mb.csv`; `json/1mb.json`, `10mb.json`, `100mb.json`; `ndjson`, `xml/1mb.xml`, `yaml/1mb.yaml`, `geojson/1mb.geojson`, `sqlite/1mb.sqlite`, `10mb.sqlite`, `xlsx/1sheet-100k-rows.xlsx` (count-named, not size-named) | approx | `people` rows (prefix property holds: the first k rows) | `n` = rows |
| `zip/1mb.zip`, `10mb.zip`, `100mb.zip`; `tar/10mb.tar.gz`; `7z/lzma2-1mb.7z`; `gz/noise-1mb.bin.gz` | approx | one entry `payload.bin` of seeded noise (incompressible), zip `stored` for `zip/`, deflate-6 for tar.gz, LZMA2 for 7z | `n` = payload bytes (first attempt: target − container overhead) |
| `svg/1mb.svg` (P2) | approx | repeated `<path>` elements | `n` = paths |
| `pdf/1000pages.pdf`, `zip/1000-files.zip`, `txt/10k-lines.txt`, … | free | count-named; size not claimed | |

## 7. Text corpora (`util/lorem.py`)

- Latin: the standard "Lorem ipsum dolor sit amet…" passage (public domain) extended by a fixed 400-word derived vocabulary; paragraphs are built by the seeded RNG.
- Every other script is **pseudo-text generated per script** from fixed character inventories (no third-party sentences are copied): Greek, Cyrillic, Armenian, Georgian, Hebrew and Arabic (letters + spaces, RTL), Devanagari, Bengali, Tamil, Thai (syllable templates), Japanese (hiragana/katakana + a list of 300 common kanji), Chinese (a list of 500 common characters encodable in GB2312), Korean (Hangul syllables composed from jamo). Character inventories live in `src/loremfile/data/scripts/*.txt`. The Shift-JIS and GB2312 fixtures use only characters encodable in those charsets (the validator's strict encode check enforces it).
- Emoji: the sequences in `src/loremfile/data/emoji.txt` (a fixed subset of Unicode's emoji-test data: singletons, keycaps, flags, skin tones, ZWJ families).

## 8. Site lists derived from the catalog

- **Popular (home page, fixed order):** `pdf/a4-3pages.pdf`, `png/640x480.png`, `jpg/1920x1080.jpg`, `mp4/720p-5s.mp4`, `mp3/sine-440hz-30s.mp3`, `csv/people-1000.csv`, `json/people-1000.json`, `docx/1page.docx`, `xlsx/1sheet-1000rows.xlsx`, `bin/10mib-plus-1.bin`.
- **Related formats** come from each `catalog/{format}.yaml`'s `related` list (`06` §3); defaults for the launch: pdf ↔ docx, epub, edge; png ↔ jpg, webp, avif, gif, svg; mp4 ↔ webm, mkv, hls, mp3; mp3 ↔ wav, flac, ogg, opus; csv ↔ tsv, json, parquet, sqlite, xlsx; json ↔ ndjson, yaml, toml, xml; zip ↔ tar, 7z, gz; bin ↔ txt, edge; every edge case links back to its intended format.
- **Families** (`family` field) drive the home-page grid and `llms.txt` sections; the mapping is the first two columns of §5.
- **The file a format's page starts with (2026-11-13).** Each format page opens with a "Start here" block holding one file: the format's file in the Popular list where it has one, **whatever its size**; otherwise the smallest ordinary file; and a media file chosen as the smallest is under 2 MB, or under 4 MB when it is the format's only ordinary file. That is the whole order, and it is why `bin/sample.bin` is 10.5 MB (it is Popular) while `ogv` (3.8 MB) has a default because its one ordinary file is media under 4 MB; a media format with several files, none under 2 MB, has none. Ordinary means active, current, not an edge case, and **never a file marked `expected_drift`**, whose bytes only the CI reference fleet reproduces: the most-copied URL on the site must not have that property. `hls` and `edge` have none (neither is one file), and `opus` has none today, because both its files are `expected_drift`. Five formats override the smallest where it is a case and not a baseline, each for the reason in its row. `src/loremfile/site/defaults.py` computes the table below, and `tests/unit/test_site_start_here.py` holds the two to each other.

  **Each of those files is also served at `/{format}/sample.{format}` (catalogue 1.15.0).** A new permanent path with the same bytes: `catalog/_aliases.yaml` holds one row per format, the loader makes each into a catalog row (`alias.copy`, phase 2, the original's `expect`, MIME type and `contains_text`), and the manifest entry says what it is by its `generator` (`alias.copy`) and its original by `generator_params.of`, with no field of its own: the published schema cannot gain one (`04` §1.4). A test asserts equal SHA-256 for every alias, and another that **no alias names an `expected_drift` file** (11 carry it, and none can: their bytes only the CI reference fleet reproduces, and `sample.{format}` is the most-copied URL on the site). `sample` is reserved: `RESERVED` in `site/build.py` keeps it from being a format, and no other fixture may be named `sample.*`. An alias is not a second file: counts exclude it, and the Start here block, the home page's example and the social card name it. A path in `_aliases.yaml` is permanent, so a row changes only by a decision, never because the rule above would now pick another file. `llms.txt` and `/docs/naming` say it in one line. `hls`, `edge` and `opus` have none, as above, and `vcf` lost its alias in 1.17.0 when that path was withdrawn, so it keeps a Start here file without one; `ogv` and `ts` joined in 1.16.0, when the default rule let a media format's only file through up to 4 MB.

| Format | Default | Basis |
|---|---|---|
| `7z` | `7z/3-text-files.7z` | smallest |
| `aac` | `aac/adts-30s.aac` | smallest |
| `aiff` | `aiff/3s.aiff` | smallest |
| `arrow` | `arrow/all-types.arrow` | smallest |
| `avi` | `avi/640x480-5s.avi` | smallest |
| `avif` | `avif/640x480.avif` | smallest |
| `avro` | `avro/people-1000.avro` | smallest |
| `bin` | `bin/10mib-plus-1.bin` | popular |
| `bmp` | `bmp/24bit-256x256.bmp` | smallest |
| `bz2` | `bz2/lorem-1mb.txt.bz2` | smallest |
| `css` | `css/basic.css` | smallest |
| `csv` | `csv/people-1000.csv` | popular |
| `der` | `der/self-signed-ed25519-cert.der` | smallest |
| `docx` | `docx/1page.docx` | popular |
| `eml` | `eml/plain-text.eml` | smallest |
| `epub` | `epub/epub3-3chapters.epub` | smallest |
| `flac` | `flac/sine-440hz-30s.flac` | smallest |
| `geojson` | `geojson/points-100.geojson` | smallest |
| `gif` | `gif/static-256x256.gif` | the smallest, `gif/1x1.gif`, is one pixel |
| `gpx` | `gpx/track-100-points.gpx` | smallest |
| `gz` | `gz/lorem-1mb.txt.gz` | the smallest, `gz/multi-member-3.gz`, is three streams joined end to end |
| `har` | `har/simple-3-requests.har` | smallest |
| `heic` | `heic/640x480.heic` | smallest |
| `html` | `html/with-inline-css.html` | smallest |
| `ico` | `ico/favicon-16-32-48.ico` | smallest |
| `ics` | `ics/recurring-weekly-rrule.ics` | smallest |
| `ini` | `ini/config.ini` | smallest |
| `ipynb` | `ipynb/simple-with-outputs.ipynb` | smallest |
| `jpg` | `jpg/1920x1080.jpg` | popular |
| `js` | `js/hello-console.js` | smallest |
| `json` | `json/people-1000.json` | popular |
| `kml` | `kml/placemarks-10.kml` | smallest |
| `kmz` | `kmz/placemarks-10.kmz` | smallest |
| `log` | `log/nginx-access-1000-lines.log` | smallest |
| `m4a` | `m4a/aac-64k-44k-30s.m4a` | smallest |
| `mbox` | `mbox/3-messages.mbox` | smallest |
| `md` | `md/all-elements.md` | smallest |
| `mkv` | `mkv/720p-5s.mkv` | smallest |
| `mov` | `mov/720p-5s.mov` | smallest |
| `mp3` | `mp3/sine-440hz-30s.mp3` | popular |
| `mp4` | `mp4/720p-5s.mp4` | popular |
| `ndjson` | `ndjson/people-1000.ndjson` | smallest |
| `ogg` | `ogg/vorbis-mono-22k-10s.ogg` | smallest |
| `ogv` | `ogv/720p-5s.ogv` | smallest |
| `otf` | `otf/loremfile-sans.otf` | smallest |
| `parquet` | `parquet/nested-types.parquet` | smallest |
| `pdf` | `pdf/a4-3pages.pdf` | popular |
| `pem` | `pem/self-signed-ed25519-cert.pem` | smallest |
| `png` | `png/640x480.png` | popular |
| `pptx` | `pptx/1slide.pptx` | smallest |
| `rtf` | `rtf/simple.rtf` | smallest |
| `sql` | `sql/people-1000-inserts-portable.sql` | smallest |
| `sqlite` | `sqlite/multi-table-with-fk-indexes-views.sqlite` | smallest |
| `srt` | `srt/3-cues.srt` | smallest |
| `svg` | `svg/viewbox-responsive.svg` | smallest |
| `tar` | `tar/3-text-files.tar` | the smallest is the gzipped copy of the same archive |
| `tiff` | `tiff/lzw-640x480.tiff` | smallest |
| `toml` | `toml/config.toml` | smallest |
| `ts` | `ts/720p-5s.ts` | smallest |
| `tsv` | `tsv/people-1000.tsv` | smallest |
| `ttf` | `ttf/loremfile-sans.ttf` | smallest |
| `txt` | `txt/lorem-1kb.txt` | smallest |
| `vcf` | `vcf/vcard4-single-v2.vcf` | smallest |
| `vtt` | `vtt/3-cues.vtt` | smallest |
| `wasm` | `wasm/minimal-add.wasm` | smallest |
| `wav` | `wav/sine-440hz-3s-44k-16bit-mono.wav` | the smallest, `wav/sine-440hz-3s-8k-8bit-mono.wav`, is 8 kHz telephone quality |
| `webm` | `webm/720p-5s-vp8.webm` | smallest |
| `webmanifest` | `webmanifest/site.webmanifest` | smallest |
| `webp` | `webp/lossless-640x480.webp` | smallest |
| `woff` | `woff/loremfile-sans.woff` | smallest |
| `woff2` | `woff2/loremfile-sans.woff2` | smallest |
| `xlsx` | `xlsx/1sheet-1000rows.xlsx` | popular |
| `xml` | `xml/with-namespaces.xml` | smallest |
| `xz` | `xz/lorem-1mb.txt.xz` | smallest |
| `yaml` | `yaml/config-all-types.yaml` | smallest |
| `zip` | `zip/3-text-files.zip` | the smallest, `zip/empty.zip`, has no entries |
| `zst` | `zst/lorem-1mb.txt.zst` | smallest |


## 9. Launch set (P1): the fixtures that must exist on launch day

Everything else marked phase 1 in §3 (188 files) is P1b. Chosen for search demand, boundary testing and at least one representative per family: **228 files, 595,163,271 bytes**, all in `manifest.json` since catalog 1.2.0 (223 files and 526,137,760 bytes in 1.1.0).

P1b stays **188**: `100mib.bin` moved out of phase 1 entirely, so it left both the phase-1 total (417 → 416) and the launch set (229 → 228), and 416 − 228 = 188. Deferring a launch row to phase 2 does not add it to P1b.

**Where the 228 stands.** The launch set is a historical number (what had to exist on launch day), and it is held fixed. What moves is which bucket a fixture is in, and what the catalog adds afterwards.

| Bucket | Count | |
|---|---|---|
| Published in `manifest.json` | 228 | live entries, uploaded by `deploy.yml`. The five `expected_drift` rows (`mp4/1080p-10s`, `mp4/10mb`, `mp4/50mb`, `opus/30s`, `webm/720p-5s-vp9`) entered in 1.2.0 through the carry-forward path (`11` §7.9b), not through a rebuild |
| Catalogued, **awaiting publication** | 0 | |
| Still to catalogue | 0 | M3.7 and M3.8 catalogued all 62: archives, fonts, mail, calendar, cert, wasm, web, and the edge cases |
| **Launch set (ADR-024)** | **228** | |
| Added after launch | 118 | `csv/people-10-quoted-commas` (1.3.0), from launch feedback; `edge/pdf-zip-polyglot` and `edge/gif-zip-polyglot` (1.4.0); `csv/people-10-crlf`, `heic/640x480`, `pdf/form-fields-1page` and `xlsx/3sheets-with-formulas` (1.5.0). The six-file 1.6.0 batch adds `jpg/exif-orientation-8-640x480`, `mp4/non-faststart-720p-5s`, `zip/zip64-70000-empty-files`, `pdf/scanned-1page`, `docx/with-tracked-changes` and `txt/utf16be-no-bom`. The 1.7.0 batch adds `m4a/aac-64k-44k-30s`, `opus/cbr-32k-30s`, `wav/sine-440hz-3s-48k-24bit-stereo`, `md/long-with-toc-and-footnotes`, `docx/anchored-image-with-alt-text`, and seven HLS files: the playlist and five segments of `hls/360p-10s/` and `hls/multi-bitrate/master`. 1.8.0 adds `jpg/cmyk-640x640`, which supersedes `jpg/cmyk-640x480`. 1.9.0 adds four variants each to three single-fixture pages: `ogg/flac-10s`, `ogg/vorbis-mono-22k-10s`, `ogg/vorbis-cover-art-10s`, `ogg/chained-2-streams-10s`, `tiff/lzw-640x480`, `tiff/multipage-3pages`, `tiff/16bit-gray-big-endian-640x480`, `tiff/cmyk-640x480`, `arrow/people-1000-zstd`, `arrow/people-1000` (the `.arrows` stream), `arrow/people-1000-10-batches` and `arrow/all-types`. 1.10.0 adds four files each to wav, parquet and pptx and three to mkv: `wav/sine-440hz-3s-44k-32bit-float-stereo`, `wav/with-list-chunk-3s`, `wav/sine-440hz-3s-44k-8bit-stereo`, `wav/sine-440hz-3s-44k-16bit-mono`, `mkv/multi-audio-2-tracks-720p-5s`, `mkv/with-subtitles-720p-5s`, `mkv/with-chapters-720p-5s`, `parquet/nested-types`, `parquet/people-1000-zstd`, `parquet/people-1000-gzip`, `parquet/people-1000-10-row-groups`, `pptx/with-chart`, `pptx/with-table`, `pptx/with-hidden-slide`, `pptx/aspect-4-3-5slides`. 1.11.0 adds `mkv/vp9-opus-720p-5s`, alone because it is `expected_drift`. 1.12.0 adds the 25 phase-1 document rows that were not in the launch set: `pdf/a4-100pages`, `pdf/mixed-sizes-3pages`, `pdf/a4-with-links-1page`, `pdf/a4-with-outline-5pages`, `pdf/a4-rotated-90-1page`, `pdf/a4-latin1-accents-1page`, `docx/10pages`, `docx/with-headers-footers`, `docx/with-headings-and-toc`, `docx/with-comments`, `docx/unicode-multilingual`, `xlsx/1sheet-100k-rows`, `xlsx/3sheets`, `xlsx/unicode-strings`, `xlsx/with-chart`, `xlsx/with-frozen-header-and-autofilter`, `xlsx/with-images`, `xlsx/with-merged-cells`, `pptx/10mb`, `pptx/with-images`, `pptx/with-notes`, `pptx/with-table-and-chart`, `rtf/with-table-and-formatting`, `epub/epub2-3chapters` and `epub/with-images`. 1.13.0 adds the 18 phase-1 image rows that were not in the launch set: `png/3840x2160`, `png/indexed-8bit-256x256`, `png/16bit-256x256`, `png/interlaced-512x512`, `png/10mb`, `jpg/grayscale-640x480`, `jpg/quality-10-640x480`, `jpg/exif-orientation-1-640x480`, `jpg/exif-orientation-3-640x480`, `jpg/exif-gps-640x480`, `gif/static-256x256`, `gif/transparent-256x256`, `webp/lossless-640x480`, `webp/animated-10frames-256x256`, `avif/alpha-256x256`, `svg/text-and-gradient`, `svg/viewbox-responsive` and `svg/icons-24x24`. 1.14.0 adds the 9 phase-1 video rows that were not in the launch set: `mp4/720p-30s`, `mp4/1080p-60s`, `mp4/4k-5s`, `mp4/square-720x720-5s`, `mp4/60fps-720p-5s`, `mp4/rotated-90-metadata-720p-5s`, `webm/1080p-10s-vp9`, `webm/720p-5s-vp8` and `webm/alpha-vp9-512x512-5s`. 1.16.0 adds the 11 phase-1 audio rows that were not in the launch set: `mp3/sweep-20-20khz-10s`, `mp3/noise-white-5s`, `mp3/128kbps-30s`, `mp3/320kbps-30s`, `mp3/vbr-v2-30s`, `mp3/mono-22khz-64kbps-30s`, `wav/sine-440hz-3s-8k-8bit-mono`, `wav/sine-440hz-3s-96k-32bit-float`, `wav/silence-5s`, `wav/100mb`, `flac/24bit-96k-10s`. 1.18.0 adds `jpg/exif-orientation-6-640x480-v2`, which supersedes `jpg/exif-orientation-6-640x480`. Each one is listed here, so the catalog can grow without the launch number drifting |

`tests/unit/test_deploy_path.py` asserts this arithmetic, with the outstanding rows as a named constant, now zero, so the next fixture added outside this list has to change the list itself. It is the one figure that cannot be derived from the repository, so it is checked rather than remembered: fixtures added without accounting for the launch scope become a failing build instead of a slow drift away from 228.

| Family | Launch fixtures |
|---|---|
| pdf | `a4-1page`, `a4-3pages`, `a4-10pages`, `letter-1page`, `a4-landscape-1page`, `a4-with-images-2pages`, `a4-with-table-1page`, `a4-encrypted-1page`, `blank-1page`, `minimal`, `1mb`, `10mb` |
| png | `1x1`, `100x100`, `640x480`, `1920x1080`, `transparent-256x256`, `grayscale-512x512`, `animated-apng-10frames-128x128`, `1mb` |
| jpg | `100x100`, `640x480`, `1920x1080`, `4000x3000`, `progressive-1920x1080`, `cmyk-640x480`, `exif-orientation-6-640x480`, `1mb`, `10mb` |
| gif, webp, avif, svg, bmp, tiff, ico | `gif/1x1`, `gif/animated-10frames-256x256`, `webp/lossy-640x480`, `webp/alpha-256x256`, `avif/640x480`, `svg/simple-shapes`, `svg/with-embedded-png`, `bmp/24bit-256x256`, `tiff/rgb-640x480`, `ico/favicon-16-32-48` |
| mp4 | `360p-5s`, `720p-5s`, `1080p-10s`, `vertical-1080x1920-5s`, `no-audio-720p-5s`, `h264-baseline-720p-5s`, `1mb`, `10mb`, `50mb` |
| webm, mkv, mov, avi, ogv, ts, hls | `webm/720p-5s-vp9`, `mkv/720p-5s`, `mov/720p-5s`, `avi/640x480-5s`, `ogv/720p-5s`, `ts/720p-5s`, `hls/720p-10s/*` |
| mp3 | `sine-440hz-3s`, `sine-440hz-30s`, `stereo-lr-5s`, `silence-5s`, `with-id3v2-tags-3s`, `1mb`, `10mb` |
| wav, flac, ogg, opus, m4a, aac, aiff | `wav/sine-440hz-3s-44k-16bit-stereo`, `wav/10mb`, `flac/sine-440hz-30s`, `ogg/vorbis-30s`, `opus/30s`, `m4a/aac-30s`, `aac/adts-30s`, `aiff/3s` |
| docx, xlsx, pptx, rtf, epub | `docx/1page`, `docx/with-images`, `docx/with-table`, `docx/1mb`, `docx/10mb`, `xlsx/1sheet-10rows`, `xlsx/1sheet-1000rows`, `xlsx/with-formulas`, `xlsx/with-types-and-formats`, `xlsx/1mb`, `xlsx/10mb`, `pptx/1slide`, `pptx/10slides`, `pptx/1mb`, `rtf/simple`, `epub/epub3-3chapters` |
| txt | `lorem-1kb`, `lorem-100kb`, `lorem-1mb`, `lorem-10mb`, `lorem-1mib`, `lorem-10mib`, `lf`, `crlf`, `utf8-bom`, `utf16le-bom`, `latin1`, `windows-1252`, `shift-jis`, `utf8-multilingual`, `emoji-only`, `very-long-line-1mb` |
| md, html, css, js, webmanifest, srt, vtt, log, ipynb, har, ini | `md/readme-style`, `md/all-elements`, `html/basic`, `html/all-elements`, `html/with-inline-css`, `html/with-inline-js`, `css/basic`, `js/hello-console`, `webmanifest/site.webmanifest`, `srt/3-cues`, `vtt/3-cues`, `log/nginx-access-1000-lines`, `log/json-lines-app-1000`, `ipynb/simple-with-outputs`, `har/simple-3-requests`, `ini/config` |
| csv, tsv, json, ndjson | `csv/people-10`, `csv/people-1000`, `csv/people-100k`, `csv/people-10-semicolon`, `csv/people-10-quoted-newlines`, `csv/people-10-quoted-commas`, `csv/people-10-utf8-bom`, `csv/1mb`, `csv/10mb`, `tsv/people-1000`, `json/people-10`, `json/people-1000`, `json/all-types`, `json/nested-100-levels`, `json/1mb`, `json/10mb`, `ndjson/people-1000` |
| xml, yaml, toml, parquet, avro, arrow, sqlite, sql, geojson, gpx, kml, kmz | `xml/people-10`, `xml/with-namespaces`, `xml/rss2-feed`, `yaml/config-all-types`, `toml/config`, `parquet/people-1000`, `parquet/people-100k`, `avro/people-1000`, `arrow/people-1000`, `sqlite/people-1000`, `sqlite/multi-table-with-fk-indexes-views`, `sql/people-1000-inserts-portable`, `geojson/points-100`, `gpx/track-100-points`, `kml/placemarks-10`, `kmz/placemarks-10` |
| zip, tar, gz, bz2, xz, zst, 7z | `zip/3-text-files`, `zip/nested-directories`, `zip/empty`, `zip/mixed-fixtures`, `zip/aes256-password-loremfile`, `zip/1mb`, `zip/10mb`, `zip/100mb`, `tar/3-text-files.tar`, `tar/3-text-files.tar.gz`, `tar/3-text-files.tar.xz`, `gz/lorem-1mb.txt.gz`, `gz/multi-member-3`, `bz2/lorem-1mb.txt.bz2`, `xz/lorem-1mb.txt.xz`, `zst/lorem-1mb.txt.zst`, `7z/3-text-files` |
| ttf, otf, woff, woff2 | all four `loremfile-sans` files |
| bin | all 23 P1 rows of §3.10 |
| ics, vcf, eml, mbox, pem, der, wasm | `ics/single-event`, `ics/recurring-weekly-rrule`, `vcf/vcard3-single`, `vcf/vcard4-single`, `eml/plain-text`, `eml/with-attachments`, `mbox/3-messages`, `pem/self-signed-ed25519-cert`, `der/self-signed-ed25519-cert`, `wasm/minimal-add` |
| edge | all seven `zero-byte.*`, `pdf-truncated-60pct`, `jpg-truncated-50pct`, `mp4-truncated-50pct`, `zip-truncated-50pct`, `png-with-pdf-extension`, `pdf-with-png-extension`, `json-trailing-comma`, `json-bom`, `csv-ragged-rows`, `xml-unclosed-tag`, `utf8-invalid-bytes`, `zip-directory-traversal-name` |

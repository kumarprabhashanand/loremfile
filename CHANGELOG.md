# Changelog

## [Unreleased]

## [1.18.0] - 2026-12-24

- `jpg/exif-orientation-6-640x480-v2.jpg` replaces `jpg/exif-orientation-6-640x480.jpg`, which has
  displayed upside down in viewers that honour its EXIF tag since it was published. The old URL
  keeps serving the same bytes, and its entry now carries `supersededBy` and `deprecated`.
- The GitHub Action holds every path it selects to its path guard, moves a file into place only
  once its hash matches, caps the manifest at 16 MiB and each file at its manifest size, and
  accepts only `true` or `false` for `verify`.
- The home page and `/docs/mcp` show how to connect Claude Code, Codex, Cursor, VS Code, the
  Claude app or any other agent to the MCP server, and `/agent-setup.md` has the same steps as
  text.

## [1.17.1] - 2026-12-02

- `edge/zero-byte.csv` is labelled `varies`, not `must-fail`: an empty CSV has no record to
  lose, so a reader that returns zero rows is not wrong. Its `damage` sentence says only what
  the bytes lack. No file's bytes changed.
- Each `/compat/{format}` page names the exceptions that apply to its readers, shows the value
  it compared where that is not the manifest's own, and gives every file row an anchor, for
  example `/compat/gz#multi-member-3`.
- Search matches whole words, puts a format's files first, labels edge cases, shows the total
  with a way to see every match, and retries after a failed load. Page dates were corrected.
- Per-format JSON indexes include sample alias metadata for direct lookups.
- MCP listings accept common extension synonyms and include SHA-256. Both discovery tools
  show the CC0 licence, and `describe_fixture` explains invalid paths.
- The Terms of Use clarify liability, hotlinking, and how the terms apply to the MCP endpoint.
- The privacy notice covers the MCP endpoint, and `/docs/mcp` and `llms.txt` list the remote
  MCP server.

## [1.17.0] - 2026-11-26

- Replaced two vCard paths with `-v2` URLs and withdrew the three previous paths under our
  content policy. vCard no longer has a `sample.vcf` alias, like hls, edge and opus.
- The licence page says what the CC0 dedication covers and what THIRD_PARTY.md records.

## [1.16.0] - 2026-11-14

- Eleven more audio files. MP3: a 20 Hz to 20 kHz sweep, white noise, the sweep at a constant
  128 kbps and at 320 kbps, variable bitrate, and mono at 22.05 kHz. WAV: 8 kHz 8-bit mono, 96 kHz
  32-bit float, five seconds of silence and exactly 100 MB. FLAC: 24-bit at 96 kHz. The FLAC file
  has a new prop, `bit_depth`, which FLAC files publish only where it is not 16.
- `/ogv/sample.ogv` and `/ts/sample.ts`: the two formats whose only file is over 2 MB now have a
  start-here file and a name to guess. Only `hls`, `edge` and `opus` have none.
- `/compat`: what the standard libraries of Python, Go, Node.js, Java and Ruby do with our zip, tar, gz, wav, jpg, png, gif, json, csv, xml, pem and der files, per reader and runtime version, against the manifest's measured properties.

## [1.15.1] - 2026-11-13

- `schema/manifest-v1.json` is back to its published bytes. 1.15.0 had added `aliasOf` to it,
  and a client holding the published copy rejects that field. Manifest entries no longer carry
  `aliasOf`: a `sample.{format}` alias is an entry whose `generator` is `alias.copy`, and its
  original is `generator_params.of`. No URL and no file's bytes changed.
- A `/replacements` page lists sample-file URLs elsewhere that fail for a plain client today,
  what was seen and the nearest file here.

## [1.15.0] - 2026-11-13

- A URL you can guess: `/{format}/sample.{format}`, for example `/pdf/sample.pdf`, serves the
  same bytes as the file each format page starts with. Every format has one except `hls`,
  `edge`, `ogv`, `ts` and `opus`. These are new paths with new manifest entries that name the
  original in `aliasOf`; the site's counts leave them out.
- Every format page opens with a "Start here" block: one file's URL, a Copy button, a Download
  link and, where a browser draws or plays the format, a preview. Each file in the table has a
  Download link too.

## [1.14.0] - 2026-11-13

- Nine more video files. MP4: 30 seconds of 720p, a minute of 1080p, 4K, square, 60 fps, and
  a clip whose metadata asks players to turn it 90 degrees. WebM: 1080p VP9, VP8 with Vorbis,
  and VP9 with an alpha channel.
- Two new manifest props, each only on the files that have it: `rotation` on the turned MP4,
  and `alpha`, `alpha_min` and `alpha_max` on the WebM with alpha.

## [1.13.0] - 2026-11-12

- Eighteen more image files. PNG: 4K, indexed colour, 16-bit, interlaced, 10 MB. JPEG:
  greyscale, quality 10, EXIF orientations 1 and 3, an EXIF GPS position. GIF: still and
  transparent. WebP: lossless and animated. AVIF: with alpha. SVG: text and gradients,
  viewBox only, an icon sprite.

## [1.12.0] - 2026-11-12

- Twenty-five more document files. PDF: 100 pages, mixed page sizes, links, bookmarks, a
  rotated page, accented letters. DOCX: ten pages, headers and footers, a table of contents,
  comments, multilingual text. XLSX: 100,000 rows, three sheets, a filter, merged cells, a
  chart, images, Unicode. PPTX: images, notes, a table and a chart, 10 MB. RTF: a table and
  formatting. EPUB: version 2, images.
- Every format page and testing guide has a Markdown copy at its URL plus `/index.md`, for
  example `/pdf/index.md`, linked from the page and described in `llms.txt`. The pages'
  structured data now gives each file's size and SHA-256.
- Twelve format pages (mp3, mp4, parquet, docx, pptx, mkv, png, jpg, pdf, csv, zip, wav)
  have titles and descriptions that name what sets their files apart, for example
  `Sample MP3 test files: L/R channels, ID3v2 tags`.
- The sqlite, tiff, avi and eml pages are selection guides too, and their titles and
  descriptions name what sets their files apart, for example `Sample SQLite database files for
  testing: foreign key`. The status page now says which agent the site's own checks send.
- Every page's meta description is now 120 to 155 characters. The other 65 format pages
  describe their file count and size range (a single file reads `1 SQL test file`), and
  `edge` reads `21 edge-case test files`.
- The privacy notice names the authority responsible for loremfile.dev beside the reader's
  own, and states that the pages load no third-party resource.
- Release archives: this one is a full snapshot, all 307 files and 0.65 GB, so a mirror needs
  it alone. The 1.9.1, 1.10.0 and 1.11.0 files reached the site but were never tagged, and
  1.10.0's snapshot is taken here instead.

## [1.11.0] - 2026-10-22

- `mkv/vp9-opus-720p-5s.mkv`: VP9 video with Opus audio in general Matroska, the codecs of
  `webm/720p-5s-vp9.webm` in the container that also holds H.264. Published from the bytes CI
  built, because VP9 and Opus encoders do not reproduce across processors.

## [1.10.0] - 2026-10-22

- Four new files each on three pages that held two or three, and three on a fourth. `wav/`:
  mono, 8-bit (which WAV stores unsigned), 32-bit float behind format tag 3, and a LIST/INFO
  chunk that moves the samples to byte 94. `mkv/`: two audio tracks (440 Hz and 880 Hz), an
  SRT subtitle track, and three chapters. `parquet/`: zstd, gzip, ten row groups, and nested
  types (structs and a map). `pptx/`: 4:3 slides, a native table, a native chart, and a
  hidden slide.
- New measured props, existing bytes unchanged: `info_tags` for WAV; `track_tone_hz`,
  `scodec` and `chapters` for video, only where present; `column_types` for every Parquet
  file; `tables`, `charts` and `hidden_slides` for every PPTX file.

## [1.9.1] - 2026-10-16

- Every file with audio now records the tone it carries, measured per channel from the
  decoded audio as `tone_hz`: 440 Hz on 45 files, 440 Hz left and 880 Hz right on
  `mp3/stereo-lr-5s.mp3`, and nothing on the silent `mp3/silence-5s.mp3`. The chained Ogg
  file records each chain's tone. The files are unchanged.

## [1.9.0] - 2026-10-16

- Four new files each on three pages that held one. `ogg/`: FLAC in Ogg, mono 22.05 kHz
  Vorbis, Vorbis with four comments and a cover that spans several header pages, and two
  chained streams. `tiff/`: LZW, three pages, 16-bit big-endian grayscale, CMYK. `arrow/`:
  zstd-compressed buffers, the IPC stream format (`people-1000.arrows`, served as
  `application/vnd.apache.arrow.stream`), ten record batches, and nested and logical types.
- New measured props, existing bytes unchanged: TIFF compression, byte order and bits per
  sample; Ogg chains, header pages, comments and cover; Arrow IPC format, buffer
  compression, column types and null counts.

## [1.8.0] - 2026-10-11

- Format titles without em dashes: all 79 that carried one, each of which reaches its page's
  `<title>`, `og:title` and `Dataset.name`. 14 format descriptions and 17 fixture descriptions
  follow, reworded with the same meaning. The files are unchanged.
- `jpg/cmyk-640x640.jpg` replaces `jpg/cmyk-640x480.jpg`, which has measured 640x640 since it
  was published under a 640x480 name. The old URL keeps serving the same bytes, and its entry
  now carries `supersededBy` and `deprecated`.

## [1.7.0] - 2026-10-11

- `m4a/aac-64k-44k-30s.m4a`: AAC at 64 kbps and 44.1 kHz, beside the 128 kbps, 48 kHz file.
- `opus/cbr-32k-30s.opus`: Opus at a constant 32 kbps.
- `wav/sine-440hz-3s-48k-24bit-stereo.wav`: 24-bit PCM behind the 68-byte extensible header.
- `md/long-with-toc-and-footnotes.md`: a long document whose contents links and footnotes all resolve.
- `docx/anchored-image-with-alt-text.docx`: one JPEG floating in an anchor, with alt text.
- `hls/multi-bitrate/master.m3u8`: a master playlist over a new 360p rendition in `hls/360p-10s/`
  and the existing 720p one, its BANDWIDTH, RESOLUTION and CODECS measured from the segments.
- New measured props, existing bytes unchanged: `bitrate_kbps` from the audio packets and
  `bit_depth` for PCM on every audio file, the WAV header's format and size, the video
  profile and H.264 level, inline and anchored images and alt text on every DOCX, and
  headings, anchor links and footnotes on Markdown.
- Four audio descriptions now say what was measured: `opus/30s.opus` averages 114 kbps, not
  the 96 it was encoded for; `aac/adts-30s.aac` is 130.6 kbps with its frame headers;
  `ogg/vorbis-30s.ogg` no longer names an encoder quality; and the 3-second MP3's extra
  24 ms is one 1152-sample frame.

## [1.6.1] - 2026-10-11

- `contains_text` in the manifest: three to five strings each text-bearing PDF, DOCX, PPTX,
  XLSX, EPUB, HTML and Markdown file is known to contain, so a parser test can check what it
  read, not only that it read something. Compare by containment. The files are unchanged.

## [1.6.0] - 2026-10-08

- `jpg/exif-orientation-8-640x480.jpg`: an EXIF rotation case for viewers that ignore orientation tags.
- `mp4/non-faststart-720p-5s.mp4`: metadata at the end, so sequential playback waits for the download.
- `zip/zip64-70000-empty-files.zip`: 70,000 empty members force ZIP64 central-directory handling.
- `pdf/scanned-1page.pdf`: readable raster text with no text layer, so extraction returns an empty string.
- `docx/with-tracked-changes.docx`: an insertion, a deletion and one comment for revision-aware extraction.
- `txt/utf16be-no-bom.txt`: UTF-16 big-endian text without a byte-order marker for encoding detection tests.

## [1.5.0] - 2026-10-07

- `heic/640x480.heic`: the colour-bar test card as HEIC, the format iPhones capture photos in,
  for testing upload forms and converters. A new format.
- `csv/people-10-crlf.csv`: the ten people rows with every record ending in CR LF.
- `pdf/form-fields-1page.pdf`: a fillable form of four text fields and two checkboxes, half of
  them filled.
- `xlsx/3sheets-with-formulas.xlsx`: three sheets, with summary formulas that read the other
  two through a quoted sheet name, results cached.
- New manifest props on these entries: the HEIC container's brands and primary item,
  `form_fields` and `filled_fields` for a PDF form, and `cross_sheet_formulas` for workbooks.

## [1.4.0] - 2026-09-28

- Two polyglots: `edge/pdf-zip-polyglot.pdf` and `edge/gif-zip-polyglot.gif` are each valid
  as two formats at once, for testing what your type detection does when the bytes do not
  decide. Scanners and proxies sometimes refuse polyglots — the `/edge` page says so.

## [1.3.1] - 2026-09-28

- Three of the broken files describe their damage in terms of their own bytes rather than
  one parser's error message. The files are unchanged.

## [1.3.0] - 2026-09-24

- `csv/people-10-quoted-commas.csv`: ten people rows with a comma inside a
  quoted field, for parsers that split on commas.
- The 19 broken files now say what is wrong with them, in manifest.json and on the site: one
  sentence about the damage, a valid file of the same type to compare against, and whether a
  reader must fail, may recover, or may do either.

## [1.2.0] - 2026-09-22

- 5 more media files: H.264 MP4 at 1080p for 10 seconds, at 10 MB and at 50 MB, a 30-second Opus
  file and a 720p VP9 WebM.

## [1.1.0] - 2026-09-16

First public release.

- 223 sample files in 77 formats — documents, images, audio, video, office files, data,
  archives, fonts and text — all CC0.
- 19 files broken on purpose (truncated, empty, malformed) for testing error handling.
- A SHA-256 for every file in manifest.json and sha256sums.txt, and a full archive on the
  GitHub release for mirroring.
- A website with a page per format, search, and llms.txt for AI agents.

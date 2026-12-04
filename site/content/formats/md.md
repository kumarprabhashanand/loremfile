This is a Markdown test file that uses every common element, free to hotlink or download.

<!-- file: md/all-elements.md -->

`md/all-elements.md` has headings, bold and italic text, nested lists, a table, code blocks, a
quote, a link, an image, a footnote and a raw HTML block. Every Markdown renderer handles some of
these a little differently, so this file shows you where yours differs.

`md/readme-style.md` looks like the README at the top of most code repositories, and it is exactly
4,096 bytes. That is a common buffer size, so the file lands right on a boundary where off-by-one
mistakes show up in code that reads text in chunks.

`md/long-with-toc-and-footnotes.md` is a long document with a table of contents that links to
every heading, and numbered footnotes at the end. Every link and footnote works, so if a renderer
or converter drops one, you will see it.

Use them to test Markdown previews, editors, static site generators, search indexers and upload
forms that accept `.md` files. They are UTF-8 with plain line endings and served as
`text/markdown`, so they also show how a client handles that type when it does not recognise it.
Related formats: [text files](/txt).

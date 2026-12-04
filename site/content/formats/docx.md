This is a Lorem Ipsum DOCX file: a Word document with a heading and placeholder paragraphs in
Word's default styles.

<!-- file: docx/1page.docx -->

`docx/with-tracked-changes.docx` has one deleted word, one inserted word and one comment. A tool
that reads the XML without care returns the deleted word as if it were still there, and only
accepting the changes leaves the right text.

`docx/with-images.docx` places its pictures in line with the text, while
`docx/anchored-image-with-alt-text.docx` floats its picture and gives it alt text, which a
converter or accessibility checker that looks only for inline pictures misses.
`docx/with-table.docx` has a real Word table, for extractors that flatten tables into plain text
or drop them.

`docx/1page.docx` does not store its own page count, so "one page" is what Word shows when it
renders it, and checking pages in a .docx needs a renderer. `docx/1mb.docx` and `docx/10mb.docx`
are real documents with embedded pictures, sized for upload limits.

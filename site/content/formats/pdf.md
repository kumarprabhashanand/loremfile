`pdf/a4-1page.pdf` is a plain one-page PDF of text, the one to try first. `pdf/a4-3pages.pdf` and
`pdf/a4-10pages.pdf` are the same kind with more pages, for page counting.

Then the ones that catch real bugs. `pdf/scanned-1page.pdf` is a picture of a page with no text
in it, so text extraction returns nothing and you need OCR. `pdf/form-fields-1page.pdf` has
fillable form fields, some already filled in, for form tools. `pdf/a4-encrypted-1page.pdf` is
password protected, and the password is loremfile, published so your test can open it.

`pdf/a4-landscape-1page.pdf` is landscape and `pdf/letter-1page.pdf` is US Letter, so a renderer
that assumes A4 portrait crops both. `pdf/blank-1page.pdf` is a valid empty page, and
`pdf/minimal.pdf` is the smallest valid PDF here, for parsers that should not crash on the bare
minimum. `pdf/1mb.pdf` and `pdf/10mb.pdf` are real documents, sized for upload limits.

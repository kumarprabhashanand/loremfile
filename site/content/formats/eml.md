`eml/plain-text.eml` is the email every parser must read: one plain text part, encoded the way
real mail is, with Windows line endings. A parser that splits lines on a plain newline leaves a
stray character on each line, and one that skips quoted-printable decoding shows an `=` wherever
a line was wrapped. Real mail is messy in small ways like these, and a parser that only handles
the clean case breaks as soon as it meets a real inbox.

`eml/with-attachments.eml` has a text part and two attachments, a PDF and a PNG. A parser that
treats the message as one body finds only the text, and one that skips base64 decoding writes
files that nothing opens. The attachments are the exact bytes of `pdf/minimal.pdf` and
`png/100x100.png`, which are published too, so you can check what your extractor writes against
them.

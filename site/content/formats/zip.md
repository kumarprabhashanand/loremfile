`zip/3-text-files.zip` is the plain baseline: a small archive of text files that every unzip tool
should handle.

The rest are the cases that break real code. `zip/empty.zip` is a valid archive with nothing in
it, which many readers refuse even though it is correct. `zip/zip64-70000-empty-files.zip` has
more entries than the classic ZIP format can count, so it needs ZIP64, and a reader that cuts the
count short loses entries without any error. `zip/aes256-password-loremfile.zip` is encrypted and
opens with the password loremfile, published so your test can pass.
`zip/nested-directories.zip` has folders inside folders, for extractors that must create them.
`zip/mixed-fixtures.zip` holds a mix of our other files.

`zip/1mb.zip`, `zip/10mb.zip` and `zip/100mb.zip` each hold a single file of random noise, so the
archive is as big as what is inside it, for upload limits and extractors that stream. In our
tests, the standard libraries of Go, Java and Python read every file we tested here the same way.

`csv/people-10.csv` is the plain one: a header and ten rows of made-up people, separated by
commas. Every CSV reader should get this right.

The others each change one thing that trips up hand-written parsers.
`csv/people-10-utf8-bom.csv` starts with an invisible byte-order mark, which a reader that does
not strip it glues to the first column name. `csv/people-10-semicolon.csv` uses semicolons, the
way many European spreadsheets export. `csv/people-10-crlf.csv` ends its lines Windows style, so a
reader that splits on a plain newline leaves a stray character on the last column.
`csv/people-10-quoted-newlines.csv` has line breaks inside quoted fields, so a reader that splits
by lines gets the row count wrong. `csv/people-10-quoted-commas.csv` has commas inside quoted
fields, which breaks splitting on commas.

`csv/people-1000.csv` and `csv/people-100k.csv` are bigger versions of the same data, and
`csv/1mb.csv` and `csv/10mb.csv` are cut to size for upload limits. In our tests, the standard
libraries of Go, Python and Ruby read every file we tested here the same way.

`sqlite/people-1000.sqlite` is the simple one: a single `people` table of 1,000 rows, with no
index, view or trigger. It uses the classic journal mode, so there is no extra `-wal` file to
carry around.

`sqlite/multi-table-with-fk-indexes-views.sqlite` is for tools that inspect a database's
structure. Besides its tables it has a foreign key, indexes, a view and a trigger, and a tool that
lists only tables shows none of them.

That file has a few traps worth knowing. Its foreign key is declared but not enforced, because
SQLite only checks foreign keys on a connection that has run `PRAGMA foreign_keys = ON`. Its
trigger writes one audit row for each order you insert, so one insert should leave exactly one
audit row. One of its indexes is created by SQLite itself and has no SQL text, so a tool that
reads the SQL of every index gets NULL. And in `sqlite/people-1000.sqlite`, dates are stored as
text and true or false as integers, because SQLite has no date or boolean type.

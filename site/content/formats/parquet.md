`parquet/people-1000.parquet` is the plain one: 1,000 rows in 14 columns of made-up people,
compressed with snappy, the default most tools write.

The same rows come in other shapes, because Parquet readers tend to fail quietly.
`parquet/people-1000-zstd.parquet` and `parquet/people-1000-gzip.parquet` use other compression,
and a reader built without zstd reads the header of the zstd file fine and then fails on the
data. `parquet/people-1000-10-row-groups.parquet` splits the rows into 10 row groups, so a reader
that only reads the first group returns a tenth of the data and raises nothing.
`parquet/nested-types.parquet` puts the same people into nested columns with structs, a map and a
list, which a loader that flattens everything has nowhere to put.

`parquet/people-100k.parquet` has 100,000 rows, for reads that should stream instead of loading
the whole file. Its rows match `csv/people-100k.csv`, so you can check that a pipeline gives the
same result from either.

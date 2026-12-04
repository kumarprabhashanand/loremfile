This is a sample TIFF file: an uncompressed RGB test card, free to hotlink or download.

<!-- file: tiff/rgb-640x480.tiff -->

`tiff/rgb-640x480.tiff` is the baseline every reader must handle: 8-bit RGB, uncompressed, in a
single strip, stored little-endian. TIFF has many options and most readers support only some of
them, so the others each change one thing.

`tiff/16bit-gray-big-endian-640x480.tiff` is stored big-endian, so a reader that assumes the usual
little-endian order fails to open it or reads its pixels byte-swapped. `tiff/lzw-640x480.tiff` is
compressed with LZW and split into many strips, so a decoder built without LZW, or a reader that
expects one strip, fails on it. `tiff/multipage-3pages.tiff` holds several pages in a single TIFF, so a
reader that stops after the first page shows only one of them. `tiff/cmyk-640x480.tiff` uses CMYK colour, so an
RGB-only converter gets the colours wrong.

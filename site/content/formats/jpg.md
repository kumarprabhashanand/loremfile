`jpg/640x480.jpg` is a small RGB test card, a normal JPEG every decoder should open.
`jpg/100x100.jpg` is the same card, smaller.

`jpg/exif-orientation-6-640x480-v2.jpg` and `jpg/exif-orientation-8-640x480.jpg` are stored sideways
with a tag that says how to turn them. A viewer that reads the tag shows them upright, and one
that ignores it shows them on their side, a very common photo bug.

`jpg/cmyk-640x640.jpg` uses CMYK colour instead of RGB. A pipeline that assumes RGB gets the
colours wrong or refuses it, and in our tests Go's standard library refuses it, and so does the
oldest Java we test. `jpg/progressive-1920x1080.jpg` loads in passes, where `jpg/1920x1080.jpg` is
the usual baseline kind, so a decoder that only supports baseline fails on the first.

`jpg/4000x3000.jpg` is a large, photo-sized image for thumbnailers that must scale down.
`jpg/1mb.jpg` and `jpg/10mb.jpg` are random noise that JPEG cannot shrink much, for upload
limits.

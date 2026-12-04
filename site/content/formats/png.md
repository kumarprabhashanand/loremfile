`png/640x480.png` is a plain RGB test card with its own size printed on it, so a resize or colour
bug shows up in the output image itself. `png/100x100.png` and `png/1920x1080.png` are the same
card at other sizes.

The rest each test one thing that often goes wrong. `png/transparent-256x256.png` has a soft
transparency ramp, so a pipeline that drops transparency or puts the image on black shows it
wrong. `png/grayscale-512x512.png` has a single grey channel, for code that assumes colour.
`png/1x1.png` is a single pixel, the smallest valid PNG, for uploads and placeholders.
`png/1mb.png` is random noise that PNG cannot compress, for upload limits that need a real image of
a known size.

`png/animated-apng-10frames-128x128.png` is an animated PNG. A decoder that does not know APNG
shows only the first frame, which is itself a valid PNG, and in our tests Java's built-in image
reader does exactly that in every version.

This is a sample WAV file: uncompressed PCM audio in the CD format, free to hotlink or
download.

<!-- file: wav/sine-440hz-3s-44k-16bit-stereo.wav -->

`wav/sine-440hz-3s-44k-16bit-stereo.wav` has the classic layout, with the sound data starting at
byte 44. Many hand-written readers assume that layout and skip a fixed number of bytes, and they
break on the other files here.

`wav/sine-440hz-3s-48k-24bit-stereo.wav`, `wav/sine-440hz-3s-44k-32bit-float-stereo.wav` and
`wav/with-list-chunk-3s.wav` all put extra information before the sound, so a reader has to walk
the file's chunks instead of counting bytes. The float file also stores its sound as decimals
instead of whole numbers, and in our tests older versions of Python's wave module refuse it and
the oldest Java gets its length wrong. `wav/sine-440hz-3s-44k-8bit-stereo.wav` stores 8-bit
samples, where silence sits in the middle of the range, so a reader that gets the sign wrong
turns silence into a loud noise.

`wav/sine-440hz-3s-44k-16bit-mono.wav` is the classic file in one channel, for code that assumes
two. `wav/10mb.wav` is exactly 10,000,000 bytes, and its 56,689 ms follow from that size, for
upload limits that must be hit to the byte.

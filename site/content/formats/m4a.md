This is a sample M4A file: AAC audio in an MP4 container, free to hotlink or download.

<!-- file: m4a/aac-30s.m4a -->

M4A is what Apple devices record and many streaming services deliver. Unlike a raw AAC stream,
the container keeps an index of the audio, so a player can seek and show the length before it
reads the whole file.

`m4a/aac-30s.m4a` is a sine tone, and the same kind of tone is in the other audio formats here, so
you can compare how one pipeline handles different containers and codecs.

`m4a/aac-64k-44k-30s.m4a` is the same kind of file at half the bitrate and at 44.1 kHz, for code
that must handle more than one sample rate or works out the length from the bitrate.

Use them to test players and seeking, tag readers, transcoders and upload forms that accept M4A.
They also check type handling: they are served as `audio/mp4`, and code that expects
`audio/x-m4a`, or looks only at the file extension, may reject them. Related formats:
[AAC](/aac) for the same codec without a container, and [MP3](/mp3).

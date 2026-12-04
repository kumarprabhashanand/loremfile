`mp3/sine-440hz-3s.mp3` is the one to start with: a 440 Hz tone, 128 kbps stereo, the kind of
MP3 almost every player handles. `mp3/sine-440hz-3s.mp3` measures 3,024 ms, not exactly three
seconds, because MP3 pads the end to fill whole frames, so a test that expects exactly three
seconds fails on a perfectly normal file.

If your code handles that one, try the awkward ones. `mp3/stereo-lr-5s.mp3` plays 440 Hz on the
left and 880 Hz on the right, so you can hear when a pipeline swaps or mixes the channels.
`mp3/silence-5s.mp3` is a valid file with no sound at all, for code that mistakes silence for a
broken decode. `mp3/with-id3v2-tags-3s.mp3` has tags and a small cover picture, and some tools
report that picture as a video stream, so an upload check that refuses audio with video ends up
refusing an ordinary tagged MP3.

`mp3/sine-440hz-30s.mp3` runs 30,024 ms, long enough to test seeking. `mp3/1mb.mp3` and
`mp3/10mb.mp3` are the same steady stream at a fixed bitrate, sized for upload limits and for
players that should stream instead of loading everything.

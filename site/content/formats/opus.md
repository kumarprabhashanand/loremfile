This is a sample Opus file: stereo Opus audio in an Ogg container, free to hotlink or
download.

<!-- file: opus/30s.opus -->

Opus is the free audio codec that browsers, video calls and voice apps use. A `.opus` file is
Opus inside an Ogg container. `opus/30s.opus` is a sine tone, and you will find the same kind of
tone in the other audio formats here, so you can compare one pipeline across codecs.

One catch is built into the format: Opus decoders always output 48 kHz, and tools report 48 kHz
whatever rate the source had. Code that expects the original rate back, or assumes 44.1 kHz, gets
this file wrong in a way a quick listen will not show.

`opus/cbr-32k-30s.opus` is encoded at a fixed 32 kbps. Opus normally varies its rate, and on a
pure tone it goes high: `opus/30s.opus` averages 114 kbps. A fixed rate is the one to test for
code that limits or budgets by bitrate.

Use them to test browser playback, transcoders, waveform views and audio uploads. They also check
that your code reads the codec from the stream, because an Ogg file can hold Opus, Vorbis or
FLAC. Related formats: [Ogg Vorbis](/ogg), [MP3](/mp3) and [M4A](/m4a).

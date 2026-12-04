`mkv/720p-5s.mkv` uses the same video and audio codecs as `mp4/720p-5s.mp4`, so the container is
the only difference. If a player or upload check handles the MP4 but fails on the MKV, the problem
is Matroska, not the codec. `mkv/vp9-opus-720p-5s.mkv` turns that around: it uses VP9 and Opus,
the codecs usually found in WebM, for tools that tie VP9 to the .webm extension or Matroska to
H.264.

`mkv/multi-audio-2-tracks-720p-5s.mkv` has two audio tracks, one at 440 Hz and one at 880 Hz, so a
player or converter that only ever takes the first track is caught by the tone you hear.
`mkv/with-subtitles-720p-5s.mkv` adds a subtitle track, which a remux that drops text tracks
loses. `mkv/with-chapters-720p-5s.mkv` adds chapters, for seek menus that need something to show.

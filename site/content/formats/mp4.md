`mp4/720p-5s.mp4` is a normal MP4: H.264 video and AAC audio at 1280x720, the way most encoders
write it. Start there.

The others each break one common assumption. `mp4/non-faststart-720p-5s.mp4` is the same video
with its index moved to the end of the file, so a player that streams it shows nothing until the
whole file has arrived, and nothing reports an error. `mp4/no-audio-720p-5s.mp4` has no sound
track at all, for code that expects every video to have one. `mp4/vertical-1080x1920-5s.mp4` is
1080x1920, taller than wide, for players and thumbnails that assume landscape.
`mp4/h264-baseline-720p-5s.mp4` uses the simpler Baseline profile that older devices need.

`mp4/360p-5s.mp4`, `mp4/720p-5s.mp4` and `mp4/1080p-10s.mp4` are the same content at different
sizes, for players that switch quality. `mp4/1mb.mp4`, `mp4/10mb.mp4` and `mp4/50mb.mp4` are real
videos at a fixed bitrate, sized for upload limits and progress bars.

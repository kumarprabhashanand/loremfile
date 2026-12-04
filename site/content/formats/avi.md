`avi/640x480-5s.avi` is for code that assumes every video is H.264. It uses the older MPEG-4 Part
2 codec, where `mp4/720p-5s.mp4` uses H.264, so if a decoder or thumbnailer handles the MP4 but
fails here, the problem is the codec, not the container.

`avi/640x480-5s.avi` keeps its index at the end of the file, so a reader that wants to seek has to
reach the end first, and a download that stops early has no index at all. It also has padding
chunks and an extra header chunk that a parser has to skip instead of rejecting. One of its video
chunks is empty, a frame slot with no data, so a reader that takes an empty chunk for the end of
the stream stops after one frame.

At 640x480 and 30 frames per second, `avi/640x480-5s.avi` runs 5.04 seconds in 1,734,596 bytes.

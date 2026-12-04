This is a sample HLS stream you can play straight from its URL: a VOD playlist and the segments
it lists.

<!-- file: hls/720p-10s/index.m3u8 -->

HLS, Apple's HTTP Live Streaming, sends video as a playlist of short segments that the player
fetches one by one, so you cannot test it with a single file. `hls/720p-10s/index.m3u8` lists its
segments with relative links and ends with an `#EXT-X-ENDLIST` tag, so it plays as a finished
video, not a live one. The segments sit next to it, from `hls/720p-10s/seg-000.ts` to
`hls/720p-10s/seg-004.ts`. Because the links are relative, the stream also works from any copy
that keeps the same layout, including a local mirror.

`hls/multi-bitrate/master.m3u8` offers two qualities, the 720p stream above and a 360p one in
`hls/360p-10s/`. Its bandwidth and resolution values come from the segments themselves, so a
player choosing a quality chooses on real numbers.

Point a player such as hls.js, Safari or ExoPlayer at the playlist URL to test playback, seeking
and segment loading. Every segment is served with open CORS, so a player on another site can load
it. Related formats: [TS](/ts) and [MP4](/mp4).

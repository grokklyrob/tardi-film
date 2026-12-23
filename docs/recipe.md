# Editing a TARDI recipe

A recipe is UTF-8 JSON. All media paths start at the recipe directory. Use relative paths with forward slashes, keep files under that directory and use distinct filenames. Copy [Halation](../examples/halation/film.json) and its score to try a four-shot edit. This smaller example takes music and two videos in the same directory.

```json
{
  "version": 1,
  "width": 720,
  "height": 1280,
  "fps": 24,
  "music": "cue.wav",
  "hits": [12, 36],
  "shots": [
    {"frame": 0, "video": "wide.mp4", "look": "plate"},
    {"frame": 24, "video": "close.mp4", "in": 0.5, "look": "thread",
     "anchor": [[0, 0.68, 0.47], [12, 0.71, 0.5], [36, 0.6, 0.49]],
     "size": 0.54, "gain": 1.3, "mix": 0.85, "color": "#fbe6a0"}
  ]
}
```

## Clocks

The first audio stream in **music** supplies both the analysis and the soundtrack. TARDI decodes it as 48 kHz stereo and rounds the total picture count to the nearest frame. Width and height are even integers from 64 to 4096. The frame rate is an integer from 1 to 60. Use a short, continuous music file. Audio analysis runs in memory. The original sound of the video is ignored.

Shots begin on strictly increasing absolute frame numbers, starting at zero. Each ends just before the next cut or at the end of the music. In the example the first shot plays for one second. On film frame 36 the second shot reaches local frame 12, exactly one second into close.mp4. Its effect center is 71% across and 50% down the output.

## Shot controls

| Field | Meaning | Default |
| --- | --- | --- |
| frame | First frame of shot, zero based | Required |
| video | Local clip, centered and scaled to fill the frame | Procedural sunset |
| in | Seconds from first video presentation, 0–86400 | 0 |
| tail | `error` if picture ends early, or `hold` to repeat its last frame | error |
| look | `plate` for a clean view, `iris` for folded foil, `orbit` for rings, `thread` for a vertical braid | iris |
| anchor | Increasing [local frame, x, y] keys. Begin at 0. Coordinates from top left, range −2 to 3 | [[0, 0.5, 0.5]] |
| size | 0.05–5, relative to the shorter canvas dimension | 1 |
| gain | Audio response, 0–3. Zero preserves the slow underlying motion | 1 |
| mix | Effect opacity, 0–1 | 1 |
| color | Six-digit hexadecimal tint | #ffca82 |

The shader clock continues through cuts. Anchor positions interpolate linearly and hold after the last key. Track the desired center in the **cropped output**, not the source camera coordinates. For a deliberate offscreen section, cut to a plate or move the anchor out of view. Use square-pixel footage. Frames are sampled at presentation times without synthesizing in-between images.

## Music and material

```sh
uv run tardi drive examples/halation/score.wav -o levels.csv --fps 24 --hits 0 24 48
```

This writes a new CSV with eight rows per frame, time in samples and seconds, frame index, substep and four control signals. The offline filter tracks low energy at 30–85 Hz, mids at 370–2,400 Hz and high attacks at 3,600–11,500 Hz. Each band is normalized across the cue. Optional **hits** are absolute film frames. A marked hit adds a fast kick envelope with a slower release. The shader uses the stronger of that envelope and the measured low band. The three materials share one [source](../tardi/halation.glsl). Rebuild the browser copy after changing the source.

## Export and review

```sh
uv run tardi render work/bloom/film.json -o work/bloom/v02.mp4 --crf 16
uv run tardi verify work/bloom/v02.mp4
uv run tardi compare work/bloom/v01.mp4 work/bloom/v02.mp4 --frames 0 24 -o work/bloom/pair.mp4
```

Lower CRF means higher picture quality and generally larger files. The renderer writes H.264 4:2:0 SDR with BT.709 tags and AAC stereo, then verifies before exposing the final file. Existing outputs are protected. Use a new path for every revision.

The verifier decodes the entire movie, checks constant picture timestamps, audio continuity, duration alignment and requested geometry during rendering. Use it for this toolkit's exports. It cannot detect a mistimed lyric or drifting visual anchor. Compare requires two matched TARDI exports. The frame interval includes the start and excludes the stop. Left is before, right is after, with one re-encoded copy of the first soundtrack. Omit the interval to compare the entire cut.

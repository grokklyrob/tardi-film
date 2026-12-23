# TARDI

**Direct a short film with your coding agent.** Give it a track and a shot. Cut on a breath, bend a strip of light on the kick, or keyframe a glass orbit across the frame. The edit lives in a small JSON file you can read and change.

![Three moments from Halation. A folded iris, winding thread and glass orbit suspended over a red sun.](docs/cover.jpg)

*Halation* · 8 seconds · 4 shots · 1 original score. All three materials above come from the [editable shader](tardi/halation.glsl). The demo runs locally without a model account.

## Start here

**Starting with an idea?** Open an empty folder in your coding agent and [copy the starting prompt](START_HERE.md#start-from-an-empty-folder). You can begin before you have images, footage or music.

**Remix the demo** · Open the checkout in your coding agent. Paste this request.

> Read START_HERE.md and the bundled TARDI film skill. Render Halation locally. Make a second cut with the thread on the first beat, compare the opening two seconds with the original and verify both exports. Keep the examples intact and use no paid services.

**With a browser** · Download or clone the whole repo. Open [web/index.html](web/index.html) **from disk** in a WebGL 2 browser. Press Play, swap the music or picture, choose a material and click to place it. Save a still or a recipe. The playground opens on one editable look. The command below renders the full four-shot example.

**With a terminal** · Install [uv](https://docs.astral.sh/uv/getting-started/installation/) and run from the checkout.

```sh
git clone https://github.com/grokklyrob/tardi-film.git
cd tardi-film
uv run tardi demo
```

The last command sets up Python and the dependencies, renders [the edit](examples/halation/film.json), decodes it for verification and writes **work/halation.mp4**. Repeat runs get a new filename. Expect 192 pictures at 24 fps, 540 × 960, and 384,000 stereo samples per channel. GPU and encoder differences can change the bytes.

## Make your own cut

```sh
uv run tardi new work/bloom --music song.wav --video take.mp4 --look thread
uv run tardi render work/bloom/film.json -o work/bloom/v01.mp4
uv run tardi verify work/bloom/v01.mp4
```

Substitute paths to your files. The music sets the length. Use a clip at least as long as your music, add shots, or choose an explicit final-frame hold. Omit `--video` to use the procedural sunset. The default canvas is 720 × 1280 portrait. Change it in the recipe for another format.

| Task | Guide |
| --- | --- |
| Bring a brief to Codex, Claude Code, Cursor or another agent | [Start here](START_HERE.md) |
| Edit footage, timing, color, audio response and anchors | [Recipe and CLI](docs/recipe.md) |
| Direct a performance or design a custom GLSL effect | [Direction](.agents/skills/tardi-film/references/direction.md) · [Shader techniques](.agents/skills/tardi-film/references/shader.md) |
| Request optional AI video with your own provider account | [fal and Replicate](docs/providers.md) |
| Extend the toolkit | [Development and tests](CONTRIBUTING.md) |

## Runtime and limits

- **Browser** needs WebGL 2 and support for your media formats. Use an H.264 MP4 and a PCM WAV for a simple interchange. No server is needed. The preview uses approximate analysis for imported music. Inspect the rendered cut for final timing.
- **Renderer** uses Python 3.11–3.14, ModernGL, NumPy, SciPy and PyAV with H.264 and AAC encoders. The checkout selects Python 3.13. Initial installation downloads dependencies. With an existing compatible virtual environment, `python -m pip install -e .` also installs the `tardi` command.
- **Graphics** needs desktop OpenGL 3.3. Run `uv run tardi doctor`. For headless Ubuntu, install `libegl1 libegl-mesa0 libgl1-mesa-dri` and try `LIBGL_ALWAYS_SOFTWARE=1 uv run tardi doctor`. On Windows use a current vendor GPU driver. Use a local disk supporting hard links for exports. On machines without desktop GL, try the browser playground.
- **Scope** is short SDR edits with hard cuts, manual anchor keys and a single music master. Use your own tracker for automatic landmark data. This release contains an original example and production techniques developed during *Soft Fault*. The private film, its performers and its source media stay separate.

## Ownership

[MIT](LICENSE) covers this repository's original code, guides and Halation example, including the score. The score is synthesized by [scripts/score.py](scripts/score.py). The cover uses three frames from that demo. Bring media you have permission to use. Your footage and third-party services have their own terms. See [privacy and reporting](SECURITY.md).

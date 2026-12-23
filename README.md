# TARDI

**Make a short music film.** Bring a track or create one from scratch. Work with a coding agent to choreograph the footage, cut to the music and composite audio-reactive GLSL shaders into the shot.

![Four frames from Soft Fault. A translucent gold earring opens, a red fan rises, gold threads feel a swelling cheek, and optical fibers rush toward the lens.](docs/soft-fault.jpg)

*Soft Fault* · 35.2 seconds · The film that inspired TARDI. On the opening clicks, Vela’s eyes shift. On a low kick, the pendant grows legs. When her cheek swells, 32 gold threads reach out to feel it. [Film credits](#soft-fault-credits)

## Choose a starting prompt

| [Bring a song](#bring-a-song) | [Create a song](#create-a-song) |
| --- | --- |
| Start with a recording. Map its sounds to gestures, camera moves, cuts and shader reactions. | Start with an idea. Develop the visuals and music together, compare mixes and choose a master. |

Open an empty folder in Codex, Claude Code, Cursor or another coding agent with terminal access. Copy **one** of the prompts below into the chat.

<a id="start-with-your-song"></a>

## Bring a song

Drop your track into the folder or give the agent a local path. You can start without footage.

```text
Help me direct an original short music film around my song. I may
have no images or footage yet. I want the performance, camera, cuts
and composited GLSL shaders to respond to the music together.

Clone https://github.com/grokklyrob/tardi-film.git into toolkit/
if it isn't already here. Read its AGENTS.md, START_HERE.md and
.agents/skills/tardi-film/SKILL.md, including the direction and shader
guides. Run toolkit commands from that checkout. Keep my film in a
separate folder beside it.

Start by asking for my track and any idea I have in mind. If I'm
unsure, study the song and pitch three distinct treatments. Choose
the duration and framing with me. Give the film its own visual
language. Avoid generic AI imagery and conventional music visualizers.

1. Map the music. Run uv run tardi drive to measure bass, mids and
   treble. Listen for individual hits, syncopation, vocal inflections,
   breaths, texture changes and silence. Flag cues you can't verify.

2. Build a cue sheet with time, frame, sound, action in the shot and
   shader response. A glance might anticipate a click while a ripple
   arrives just after it. Decide where stillness has more impact.

3. Direct the footage. Plan lighting, gestures, camera movement and
   cuts around those cues. Use my footage or help me write Midjourney
   prompts and image-to-video directions for the shots we need.

4. Design a custom audio-reactive GLSL shader that behaves like a
   living participant. Choose a mathematical form that fits the idea.
   Show how it attaches to the subject, reacts to motion, catches
   light and changes shape as the song evolves. Composite it into
   the moving shot with convincing contact and depth.

5. Test one short passage with the real song. Show the clean shot
   and composite side by side in sync. Wait for my feedback before
   building the full cut. Verify the final picture, sound and timing.

Keep decisions in CURRENT.md and the next test in ROADMAP.md. Save
numbered recipes and renders so we can return to any approved cut.
Ask before uploading my material, spending money or publishing.
```

## Create a song

No song, images or footage required. Start with a feeling, a line of dialogue or a movement you can picture. Suno is optional. Your agent can prepare prompts for you to use separately or help you build a score locally.

```text
Help me direct an original short music film from scratch. I don't
have a song yet. Let's develop the sound and imagery together so
each can influence the other.

Clone https://github.com/grokklyrob/tardi-film.git into toolkit/
if it isn't already here. Read its AGENTS.md, START_HERE.md and
.agents/skills/tardi-film/SKILL.md, including the direction and shader
guides. Run toolkit commands from that checkout. Keep my film in a
separate folder beside it.

Start by asking what I want the audience to feel, see or hear.
Wait for my answer before generating anything. If I'm unsure, pitch
three treatments, each with an opening image, a signature sound and
a physical reaction. Choose the duration and framing with me.

1. Write a short musical brief. Describe the pulse, textures, voice,
   dynamic contrasts and silences. Pair each key sound with a visual
   event. What could a whisper move that a kick drum couldn't?

2. Write original lyrics if they fit, a detailed Suno style prompt
   and a list of sounds to avoid. If a Suno connector is available,
   offer to use it. Otherwise give me copy-ready prompts or propose
   a local instrumental sketch. Compare takes against the film idea.

3. Preserve the chosen recording. Explore custom sound design with
   Python or C++ where useful. Try synthesized percussion, bass,
   spatial effects or a recurring texture. Let me hear numbered
   mixes against the original at matched loudness. Wait for my
   approval of the master before locking the choreography.

4. Use uv run tardi drive on the master. Map hits, breaths, lyrics,
   changes in texture and silence to times and frames. Flag uncertain
   cues. Plan the performance, camera and cuts alongside the shader.
   Help me write Midjourney and image-to-video prompts as needed.

5. Design a custom audio-reactive GLSL shader as a second performer.
   Choose a mathematical form, attach it to the moving scene and
   let the music change its shape, light and behavior. Show a short
   clean shot and its composite side by side with the approved song.
   Wait for feedback before expanding to the full film.

Keep decisions in CURRENT.md and the next test in ROADMAP.md. Save
numbered mixes, recipes and renders. Verify the final picture and
audio sync. Ask before uploading my material, spending money or
publishing.
```

## Give each sound a job

| Cue | Direct the picture | Animate the shader |
| --- | --- | --- |
| Low kick | Cut on the instant a shoulder drops | Compress the form, then let it rebound |
| Clicks | Shift the eyes before the head turns | Send a ripple from the attachment to the tip |
| Whisper | Hold the close-up through a breath | Let a seam widen as the voice rises |
| Silence | Let the performer stop | Let the last few strands settle one by one |

TARDI measures three frequency bands eight times per frame. You and your agent mark individual hits, choose takes, time cuts and keyframe the effect over the subject. The renderer follows one continuous soundtrack through every cut.

The included **Iris, Thread and Orbit** shaders are starting points. *Soft Fault* used custom tracking, masks and shader code for the ear attachment, cheek contact and optical finale. The [shader guide](.agents/skills/tardi-film/references/shader.md) explains how to build those interactions.

## Try it without footage

*Halation* is an eight-second example with four shots, three materials and an original score. [Watch the demo](https://github.com/grokklyrob/tardi-film/releases/download/v0.1.0/Halation.mp4) or [download the standalone playground](https://github.com/grokklyrob/tardi-film/releases/download/v0.1.0/TARDI-Playground-v0.1.0.zip). Both work without a model account.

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
- **Scope** is short SDR edits with hard cuts, manual anchor keys and a single music master. Use your own tracker for automatic landmark data. This release contains an original example and production techniques developed during *Soft Fault*. The full film and its production assets are separate.

## Soft Fault credits

These credits describe the making of *Soft Fault*. The [Halation demo](examples/halation/film.json) runs locally without any of the film’s generation services.

- **Creative inspiration** · [Ingi Erlingsson (@ingi_erlingsson)](https://x.com/ingi_erlingsson) and [VisualFrisson](https://github.com/VisualFrisson). VisualFrisson’s work informed the timing of the cheek transformation and the overlap between gestures. The film uses no footage or audio from that reference.
- **Portrait and performance** · [Midjourney](https://www.midjourney.com/) supplied Vela’s starting portrait. [Pika H3 Flex](https://dev.pika.art/models/pika/pika-h3-flex/reference-to-video) supplied most of the moving footage. One [HappyWan](https://fal.ai/models/alibaba/happy-wan/reference-to-video) take via fal formed the base of the six-second fabric transformation and cheek sequence. [Meta Muse Video 2](https://fal.ai/models/meta/muse-video-2/reference-to-video) via fal supplied the final four seconds, including the finger snap.
- **Music** · The score, *Vigil*, began with a [Suno](https://suno.com/) take. Custom Python and C++ processing added percussion, bass and a synthesized choir.
- **Effects and editing** · Custom Python, C++, [OpenCV](https://github.com/opencv/opencv) and GLSL handled facial deformation, tracking, lighting and audio-reactive compositing. [FFmpeg](https://ffmpeg.org/) handled encoding and media checks. [OpenAI Codex](https://openai.com/codex/) and [Claude Opus 5.6](https://www.anthropic.com/claude/opus) assisted development in [T3 Code](https://t3.codes/).

**Research and experiments** · Thanks to SYSTMS for [ComfyUI-SYSTMS-Pose](https://github.com/systms-ai/ComfyUI-SYSTMS-Pose). We tested its facial motion and lip-sync tools, then compared motion guides using [ComfyUI](https://github.com/Comfy-Org/ComfyUI) and [Wan 2.1 VACE](https://github.com/ali-vilab/VACE). The finished film used a custom pressure model for the fingertip contact. The local Wan test renders stayed out of the final cut.

## Ownership

[MIT](LICENSE) covers this repository's original code, guides and Halation example, including the score. The score is synthesized by [scripts/score.py](scripts/score.py). The four *Soft Fault* stills are shown for reference and are excluded from the MIT license. Bring media you have permission to use. Your footage and third-party services have their own terms. See [privacy and reporting](SECURITY.md).

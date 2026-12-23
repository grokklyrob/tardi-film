# From a prompt to a film

Use a coding agent that can read files and run terminal commands. Choose the prompt that fits what you have.

- [Bring a song](README.md#bring-a-song) to plan a film around an existing track.
- [Create a song](README.md#create-a-song) to develop the score and visuals together.
- [Bring footage and music](#direct-your-own-film) to go straight to a motion test.

## Start from an empty folder

Open a new, empty folder in your coding agent. Copy the entire block into the chat. The first session is for developing the idea. You can substitute another image tool for Midjourney.

```text
We're making an original experimental music video from scratch.
I have no images, footage or music yet.

Clone https://github.com/grokklyrob/tardi-film.git into toolkit/ inside
this folder. Read toolkit/AGENTS.md and toolkit/START_HERE.md. Follow
toolkit/.agents/skills/tardi-film/SKILL.md and read direction.md and
shader.md in its references/ folder. This is a new film. Skip the demo.

Keep my project in the current folder, alongside toolkit/. Create
CURRENT.md for decisions and approved versions and ROADMAP.md for
the plan and next test. Run TARDI commands from toolkit/ using paths
to my project. Keep all production files outside the toolkit checkout.

Work with me in stages, one creative decision at a time.

1. Concept — Explore the central idea, emotional tension, an unexpected
   physical transformation and the final image.
2. Art direction — Write Midjourney prompts for casting, wardrobe,
   lighting, environments and composition. I'll generate the images
   myself and bring them back for review.
3. Music — Develop the sound, lyrics if appropriate and generation
   prompts. Choose a master track and map its cues to visible actions.
4. Cinematography — Build a shot list and image-to-video prompts.
   Direct gaze, subtle gestures and continuous motion across cuts.
5. Shaders — Design an original audio-reactive GLSL effect as a second
   performer. Decide where it attaches, how it responds to the music
   and how it changes over time. Test one difficult beat in motion.
6. Production — Assemble coverage, refine the edit and compare short
   revisions against the approved cut with the same soundtrack.
7. Delivery — Make and verify a master, social and email copies.
   Check framing, detail, timing and file sizes for each.

Give this film its own identity. Use TARDI's examples for technique.
Preserve approved checkpoints, keep the notes current and track costs.
Ask before uploading my material, spending money or publishing anything.

After setup, ask me about my idea and wait for my answer. Don't generate
assets or commit to a visual or musical direction yet.
```

## Try the demo instead

For a hands-on test with the included music, open the cloned repository and run the following steps from its root. No provider account is needed.

1. Run `uv run tardi doctor`, then `uv run tardi demo`. Keep the printed output path. If the check fails see [runtime notes](README.md#runtime-and-limits).
2. Ask the agent to make a new folder under work/ and copy examples/halation/film.json and score.wav into it. Change only the first shot's look from iris to thread. Leave the other three shots intact.
3. Render your edit. Here is a complete comparison assuming the first demo filename and a folder named work/test.

```sh
uv run tardi render work/test/film.json -o work/test/edit.mp4
uv run tardi compare work/halation.mp4 work/test/edit.mp4 --frames 0 48 -o work/test/pair.mp4
```

Watch the left and right versions. Does the silhouette catch the low hit or does only the glint change? Compare at playback speed before judging freeze frames. The comparison carries one soundtrack.

## Direct your own film

> Read the TARDI skill in this checkout. My footage is at [path] and my music is at [path]. The first visible action is [gesture]. I want [material or response] to answer [sound]. Propose a short test, then create a private working project, render and verify the test, and show me the result. Leave the input files intact and keep everything local.

Start with a short excerpt. If the concept needs original coverage, choose which actions require performance and which can be rendered. Write the timing down. Get approval for the creative direction before committing to an expensive production run. The [provider guide](docs/providers.md) covers optional jobs.

## Bring a browser study into the edit

1. Open web/index.html locally. Choose your own media with the plus buttons. Click the picture to place the center. Scrub to another frame and shift-click to set a second key. Additional clicks adjust the path. Center removes the keys. Use Bypass to judge the plate.
2. Save the recipe into a new folder under work/. Copy the selected media there with the same basenames. If using the built-in soundtrack, copy examples/halation/score.wav too. The generated sunset needs no input file. Keep the JSON and the media together.
3. Render the saved file with `uv run tardi render work/test/film.json -o work/test/v01.mp4`, adjusting paths as needed. The browser saves a **single** 1080 × 1920 shot with a final hold for short clips. Add cuts in [the recipe](docs/recipe.md). Keep a copy of the last approved edit.

## What to hand back

Give the maker the movie and recipe paths, duration, resolution, frame rate, source and version changes, and any unresolved sync or visual issues. Distinguish automated checks from watching the film. Keep work/ local and backed up separately. Never publish a person's assets, run an unapproved job or assume access to another creator's production history.

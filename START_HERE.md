# From a prompt to a film

Use a local checkout with a coding agent that can run terminal commands and read files. A chat window with just a GitHub URL can discuss the code. To produce a file, the agent needs a machine with the dependencies and your media. Read [the project skill](.agents/skills/tardi-film/SKILL.md) and work at the repository root.

## First session, no account needed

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

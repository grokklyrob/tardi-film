# Working on TARDI

Keep the first example reproducible without a provider. Use original material and test with throwaway clips. Explain the visible change or bug, the platforms you tried and the verification performed. Keep private footage and paid calls out of the test suite.

## Check a change

Run from a clean checkout with uv and an OpenGL 3.3 context.

```sh
uv sync --locked
uv run tardi doctor
uv run python -m unittest discover -s tests -v
uv run python scripts/bundle.py --check
uv run tardi demo
uv run tardi verify work/halation.mp4
```

The optional browser test needs local Google Chrome. It exercises imports, playback, keyframing, downloads and an MP4 render from the saved recipe. Run it after the demo.

```sh
uv run --with playwright python scripts/check_web.py
```

## Where to edit

- **Look** · Change tardi/halation.glsl. Keep it valid for both desktop GLSL 330 and WebGL 2. Use the same top-left coordinate convention. Update tardi/gpu.py, web/index.html and docs/recipe.md when adding a material.
- **Music** · scripts/score.py synthesizes the bundled WAV. tardi/audio.py computes controls. After an intentional shader or score change, run `uv run python scripts/bundle.py` and commit web/bundle.js with the source change.
- **Rendering** · tardi/project.py validates inputs, tardi/render.py walks the cut and tardi/media.py handles presentation times and verified output.
- **Agent direction** · Keep entry points short. Put artistic methods in .agents/skills/tardi-film/references/ and technical behavior in docs/.
- **Formatting** · Use Ruff format for Python. Avoid new dependencies unless there is a tested need.

## Before a release

Check a fresh clone, the demo, preview and workflow guides. Inspect the staged files and commit history for secrets, private footage and personal paths. Confirm the license and media provenance. Verify visibility and publishing permissions separately before any public release.

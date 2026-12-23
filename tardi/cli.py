"""TARDI · Direct a shot around a sound."""

import argparse
import json
import sys
from contextlib import closing
from http.client import HTTPException
from pathlib import Path

import av
import moderngl

from . import audio, gpu, media, project, providers, render


def arguments():
    parser = argparse.ArgumentParser(prog="tardi", description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("doctor", help="check the GPU, shader and codecs")
    p = sub.add_parser("new", help="start an edit with copies of your files")
    p.add_argument("folder", type=Path)
    p.add_argument("--music", type=Path, required=True)
    p.add_argument("--video", type=Path)
    p.add_argument("--look", choices=gpu.LOOKS, default="iris")
    for name, help_text in [
        ("demo", "render Halation from the repo root"),
        ("render", "export and verify a film recipe"),
    ]:
        p = sub.add_parser(name, help=help_text)
        if name == "render":
            p.add_argument("recipe", type=Path)
        p.add_argument("-o", "--output", type=Path, required=name == "render")
        p.add_argument(
            "--crf", type=int, default=16, help="H.264 quality, 0–51 (lower is better)"
        )
    p = sub.add_parser(
        "verify", help="check every picture and audio timestamp in a TARDI MP4"
    )
    p.add_argument("movie", type=Path)
    p = sub.add_parser(
        "compare", help="A/B render a frame interval with the first movie's audio"
    )
    p.add_argument("before", type=Path)
    p.add_argument("after", type=Path)
    p.add_argument("-o", "--output", type=Path, required=True)
    p.add_argument(
        "--frames", nargs=2, type=int, metavar=("FIRST", "STOP"), default=[0, None]
    )
    p = sub.add_parser(
        "drive", help="analyze music into eight control samples per picture"
    )
    p.add_argument("music", type=Path)
    p.add_argument("-o", "--output", type=Path, required=True)
    p.add_argument("--fps", type=int, default=24)
    p.add_argument("--hits", nargs="+", type=int, default=[])
    p = sub.add_parser("take", help="preview a provider request without sending it")
    p.add_argument("spec", type=Path)
    p.add_argument(
        "--submit",
        type=Path,
        metavar="NEW.receipt.json",
        help="send one billable request with an exclusive local receipt",
    )
    p = sub.add_parser("status", help="read an existing provider job once")
    p.add_argument("receipt", type=Path)
    return parser.parse_args()


def execute(a):
    if a.action == "doctor":
        with closing(gpu.Renderer(128, 128)) as g:
            g.draw(0.0, (0.5, 0.5, 0.5), {}, (0.5, 0.5))
            return dict(
                graphics=g.ctx.info["GL_RENDERER"],
                gl=g.ctx.info["GL_VERSION"],
                encoders=[av.Codec(k, "w").name for k in ["libx264", "aac"]],
            )
    if a.action == "new":
        return {"recipe": str(project.create(a.folder, a.music, a.video, a.look))}
    if a.action in ("demo", "render"):
        project.require(0 <= a.crf <= 51, "CRF must be 0–51")
        recipe = Path("examples/halation/film.json") if a.action == "demo" else a.recipe
        if not a.output:
            a.output = Path("work/halation.mp4")
            n = 1
            while a.output.exists():
                n += 1
                a.output = Path(f"work/halation-{n}.mp4")
        return dict(output=str(a.output), **render.render(recipe, a.output, a.crf))
    if a.action == "verify":
        return media.inspect(a.movie)
    if a.action == "compare":
        return dict(
            output=str(a.output),
            **render.compare(a.before, a.after, a.output, *a.frames),
        )
    if a.action == "drive":
        project.require(1 <= a.fps <= 60, "Use 1–60 fps")
        audio.write_csv(a.music, a.output, a.fps, a.hits)
    if a.action == "take":
        return providers.submit(a.spec, a.submit)
    if a.action == "status":
        return providers.status(a.receipt)


def main():
    args = arguments()
    try:
        result = execute(args)
        if result is not None:
            print(json.dumps(result, indent=2))
    except (
        ValueError,
        TypeError,
        KeyError,
        OSError,
        RuntimeError,
        HTTPException,
        av.FFmpegError,
        moderngl.Error,
    ) as exc:
        print(f"tardi: {exc}", file=sys.stderr)
        return 1
    return 0

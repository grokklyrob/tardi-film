from contextlib import closing
from fractions import Fraction

import numpy as np

from . import audio, project
from .gpu import Renderer
from .media import Plate, encode, inspect
from .project import require


def render(path, output, crf=16):
    spec = project.read(path)
    w, h, fps = spec["width"], spec["height"], spec["fps"]
    pcm = audio.load(project.local(path.parent, spec["music"]))
    count = audio.nearest(Fraction(len(pcm) * fps, audio.RATE))
    require(
        count > 0 and spec["shots"][-1]["frame"] < count,
        "Every shot must start within the song",
    )
    _, levels = audio.drive(pcm, fps, spec.get("hits", []))
    cuts = spec["shots"]
    ends = [s["frame"] for s in cuts[1:]] + [count]

    def frames(gpu):
        for shot, end in zip(cuts, ends):
            plate = (
                Plate(project.local(path.parent, shot["video"]))
                if "video" in shot
                else None
            )
            try:
                for i in range(shot["frame"], end):
                    offset = i - shot["frame"]
                    rgb = (
                        plate.at(
                            shot.get("in", 0.0) + offset / fps,
                            shot.get("tail") == "hold",
                        )
                        if plate
                        else None
                    )
                    band = levels[i * audio.STEPS : (i + 1) * audio.STEPS].mean(axis=0)
                    band[0] = max(band[0], band[3])
                    yield gpu.draw(
                        i / fps, band[:3], shot, project.position(shot, offset), rgb
                    )
            finally:
                if plate:
                    plate.close()

    with closing(Renderer(w, h)) as renderer, closing(frames(renderer)) as images:
        return encode(output, w, h, fps, pcm, images, crf)


def compare(before, after, output, start, stop):
    a, b = inspect(before), inspect(after)
    require(
        all(a[k] == b[k] for k in ("fps", "width", "height", "frames")),
        "Use two matched edits",
    )
    fps = a["fps"]
    stop = a["frames"] if stop is None else stop
    require(0 <= start < stop <= a["frames"], "Check frame range")
    pcm = audio.load(before)[: a["audio_samples"]]
    first = audio.nearest(Fraction(start * audio.RATE, fps))
    last = audio.nearest(Fraction(stop * audio.RATE, fps))
    with closing(Plate(before)) as l, closing(Plate(after)) as r:
        images = (np.hstack((l.at(i / fps), r.at(i / fps))) for i in range(start, stop))
        return encode(output, 2 * a["width"], a["height"], fps, pcm[first:last], images)

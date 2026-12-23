"""Portable recipe format. Paths are local and relative to film.json."""

import json
import re
import shutil
from pathlib import Path

from .gpu import LOOKS


def require(ok, message):
    if not ok:
        raise ValueError(message)


def integer(n, lo, hi):
    return type(n) is int and lo <= n <= hi


def number(n, lo, hi):
    return type(n) in (int, float) and lo <= n <= hi


def local(folder, name):
    require(
        isinstance(name, str)
        and name
        and not Path(name).is_absolute()
        and ":" not in name
        and ".." not in Path(name).parts
        and "\\" not in name,
        f"Use a local filename inside the project: {name!r}",
    )
    path = (folder / name).resolve()
    require(
        path.is_relative_to(folder.resolve()) and path.is_file(),
        f"Missing or external file: {name}",
    )
    return path


def check_keys(obj, allowed):
    require(isinstance(obj, dict), "Expected a JSON object")
    extra = obj.keys() - set(allowed.split())
    require(not extra, f"Unknown fields: {sorted(extra)}")


def read(path):
    spec = json.loads(path.read_text(encoding="utf-8"))
    check_keys(spec, "version width height fps music shots hits")
    require(integer(spec.get("version"), 1, 1), "Expected recipe version 1")
    for key in ("width", "height"):
        n = spec.get(key)
        require(integer(n, 64, 4096) and n % 2 == 0, f"{key} must be even, 64–4096")
    require(integer(spec.get("fps"), 1, 60), "fps must be an integer from 1 to 60")
    local(path.parent, spec.get("music"))
    require(
        isinstance(spec.get("hits", []), list)
        and all(integer(n, 0, 10**8) for n in spec.get("hits", [])),
        "hits must be a list of zero-based frame numbers",
    )
    shots = spec.get("shots")
    require(isinstance(shots, list) and shots, "Include at least one shot")
    last = -1
    for shot in shots:
        check_keys(shot, "frame video in tail look color size gain mix anchor")
        frame = shot.get("frame")
        require(
            integer(frame, last + 1, 10**8) and (last >= 0 or frame == 0),
            "Shots must start at 0 and increase in frame order",
        )
        last = frame
        if "video" in shot:
            local(path.parent, shot["video"])
        require(
            shot.get("tail", "error") in ("error", "hold"), "tail must be error or hold"
        )
        require(shot.get("look", "iris") in LOOKS, f"Choose one of {LOOKS}")
        color = shot.get("color", "#ffca82")
        require(
            isinstance(color, str) and re.fullmatch(r"#[0-9a-fA-F]{6}", color),
            "Use #rrggbb",
        )
        for field, low, high in [
            ("in", 0, 86400),
            ("size", 0.05, 5),
            ("gain", 0, 3),
            ("mix", 0, 1),
        ]:
            if field in shot:
                require(number(shot[field], low, high), f"{field} must be {low}–{high}")
        keys = shot.get("anchor", [[0, 0.5, 0.5]])
        require(isinstance(keys, list) and keys, "anchor needs [frame, x, y] keys")
        prev = -1
        for key in keys:
            require(
                isinstance(key, list)
                and len(key) == 3
                and integer(key[0], prev + 1, 10**8)
                and (prev >= 0 or key[0] == 0)
                and all(number(v, -2, 3) for v in key[1:]),
                "Use increasing [local frame, x, y] anchor keys starting at frame 0",
            )
            prev = key[0]
    return spec


def position(shot, frame):
    keys = shot.get("anchor", [[0, 0.5, 0.5]])
    for (a, x, y), (b, u, v) in zip(keys, keys[1:]):
        if frame < b:
            f = (frame - a) / (b - a)
            return (x + f * (u - x), y + f * (v - y))
    return tuple(keys[-1][1:])


def create(folder, music, video, look):
    for path in [music, video]:
        if path is not None:
            require(path.is_file(), f"Missing file: {path}")
    folder.mkdir(parents=True, exist_ok=False)
    (folder / ".gitignore").write_text(
        "*\n!.gitignore\n!film.json\n!CURRENT.md\n!ROADMAP.md\n"
    )
    (folder / "CURRENT.md").write_text(
        "# Current cut\n\nNo takes have been approved yet.\n"
    )
    (folder / "ROADMAP.md").write_text(
        "# Plan\n\nTest the central gesture on the strongest cue.\n"
    )
    song = "music" + music.suffix.lower()
    shutil.copyfile(music, folder / song)
    shot = dict(
        frame=0, look=look, size=0.86, gain=1, color="#ffca82", anchor=[[0, 0.5, 0.5]]
    )
    if video:
        shot["video"] = "take" + video.suffix.lower()
        shutil.copyfile(video, folder / shot["video"])
    spec = dict(version=1, width=720, height=1280, fps=24, music=song, shots=[shot])
    path = folder / "film.json"
    path.write_text(json.dumps(spec, indent=2) + "\n")
    return path

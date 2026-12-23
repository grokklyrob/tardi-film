"""Decode by presentation time and mux stereo AAC with constant-rate H.264."""

from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory

import av
import numpy as np

from .audio import RATE, nearest
from .project import require


class Plate:
    """Keep just the last applicable image and the next presentation in memory."""

    def __init__(self, path):
        self.src = av.open(str(path), options={"protocol_whitelist": "file"})
        if not self.src.streams.video:
            self.src.close()
            raise ValueError(f"No picture stream in {path.name}")
        self.stream = self.src.streams.video[0]
        self.frames = self.src.decode(video=0)
        self.upcoming = next(self.frames, None)
        if self.upcoming is None:
            self.src.close()
            raise ValueError(f"Empty picture stream in {path.name}")
        self.zero = self.upcoming.time or 0
        self.time = 0
        self.image = None
        self.index = 0

    def at(self, t, hold=False):
        while self.upcoming is not None and self.time <= t + 1e-7:
            current = self.upcoming
            self.image = current.to_ndarray(format="rgb24")
            turns = int(round(getattr(current, "rotation", 0) / 90))
            if turns:
                self.image = np.ascontiguousarray(np.rot90(self.image, turns))
            self.index += 1
            self.upcoming = next(self.frames, None)
            if self.upcoming is not None:
                require(
                    self.upcoming.time is not None,
                    "Need presentation timestamps on input video",
                )
                self.time = self.upcoming.time - self.zero
            else:
                duration = getattr(current, "duration", None)
                step = (
                    float(duration * current.time_base)
                    if duration and current.time_base
                    else 1 / float(self.stream.average_rate or 24)
                )
                self.time += step
        if self.upcoming is None and t + 1e-7 >= self.time and not hold:
            raise ValueError(
                f'Shot exhausted at {t:.3f}s. Shorten it or set "tail": "hold" explicitly.'
            )
        return self.image

    def close(self):
        self.src.close()


def inspect(path, expected=None):
    """Walk every frame and check the audio and picture clocks after encoding."""
    with av.open(str(path), options={"protocol_whitelist": "file"}) as movie:
        require(
            len(movie.streams.video) == len(movie.streams.audio) == 1,
            "Expected one video and one audio stream",
        )
        v, a = movie.streams.video[0], movie.streams.audio[0]
        fps = v.average_rate
        require(
            fps and fps.denominator == 1 and fps > 0, "Expected integer constant fps"
        )
        n = 0
        samples = 0
        for f in movie.decode():
            if isinstance(f, av.VideoFrame):
                require(
                    f.pts is not None and f.pts * f.time_base == n / fps,
                    f"Bad video timestamp at {n}",
                )
                n += 1
            else:
                require(
                    f.sample_rate == RATE and len(f.layout.channels) == 2,
                    "Expected 48 kHz stereo",
                )
                require(
                    f.pts is not None
                    and f.pts * f.time_base == Fraction(samples, RATE),
                    f"Bad audio timestamp at sample {samples}",
                )
                samples += f.samples
        require(
            a.duration is not None and a.start_time == 0 and n > 0 and samples > 0,
            "Missing audio or picture",
        )
        length = nearest(a.duration * a.time_base * RATE)
        require(
            abs(samples - length) < 1024, "Audio decode length disagrees with container"
        )
        require(
            abs(n / fps - Fraction(length, RATE))
            <= Fraction(1, 2) / fps + Fraction(1, 1000),
            "Picture and sound durations disagree",
        )
        if expected:
            w, h, rate, count, size = expected
            require(
                (v.codec_context.width, v.codec_context.height, fps, n)
                == (w, h, rate, count)
                and abs(size - length) <= 48,
                "Export differs from requested geometry or clock",
            )
        return dict(
            width=v.codec_context.width,
            height=v.codec_context.height,
            fps=fps.numerator,
            frames=n,
            audio_samples=length,
            seconds=round(length / RATE, 6),
            bytes=path.stat().st_size,
        )


def encode(path, w, h, fps, pcm, images, crf=16):
    require(
        path.suffix.lower() == ".mp4" and not path.exists(),
        "Choose a new .mp4 output path",
    )
    path.parent.mkdir(exist_ok=True, parents=True)
    count = nearest(Fraction(len(pcm) * fps, RATE))
    with TemporaryDirectory(dir=path.parent) as tmp:
        dest = Path(tmp) / "render.mp4"
        with av.open(
            str(dest),
            "w",
            options={"movflags": "+faststart", "movie_timescale": str(RATE)},
        ) as movie:
            v = movie.add_stream("libx264", rate=fps)
            v.codec_context.width, v.codec_context.height, v.codec_context.pix_fmt = (
                w,
                h,
                "yuv420p",
            )
            v.codec_context.options = {
                "crf": str(crf),
                "preset": "medium",
                "g": str(2 * fps),
                "threads": "4",
            }
            v.codec_context.colorspace = 1
            v.codec_context.color_primaries = 1
            v.codec_context.color_trc = 1
            a = movie.add_stream("aac", rate=RATE)
            a.codec_context.layout = "stereo"
            a.codec_context.bit_rate = 256000
            j = 0
            for i in range(count):
                frame = av.VideoFrame.from_ndarray(next(images), format="rgb24")
                frame = frame.reformat(format="yuv420p", dst_colorspace="ITU709")
                frame.pts, frame.time_base = i, Fraction(1, fps)
                movie.mux(v.encode(frame))
                limit = (
                    min(len(pcm), (i + 1) * RATE // fps) if i < count - 1 else len(pcm)
                )
                while j < limit:
                    stop = min(j + 1024, len(pcm))
                    audio = av.AudioFrame.from_ndarray(
                        pcm[j:stop].reshape(1, -1), format="s16", layout="stereo"
                    )
                    audio.pts, audio.sample_rate, audio.time_base = (
                        j,
                        RATE,
                        Fraction(1, RATE),
                    )
                    movie.mux(a.encode(audio))
                    j = stop
            movie.mux(v.encode(None))
            movie.mux(a.encode(None))
        result = inspect(dest, (w, h, fps, count, len(pcm)))
        # Publish only a verified file. An existing destination always wins a race.
        path.hardlink_to(dest)
    return result

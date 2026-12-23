"""The music is the clock. All edit and analysis boundaries are absolute."""

import csv
from fractions import Fraction

import av
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.signal import butter, sosfiltfilt

RATE = 48000
STEPS = 8


def nearest(value):
    return int(value + Fraction(1, 2))


def load(path):
    resampler = av.AudioResampler(format="s16", layout="stereo", rate=RATE)
    samples = []
    with av.open(str(path), options={"protocol_whitelist": "file"}) as src:
        if not src.streams.audio:
            raise ValueError("Music input has no audio stream")
        for frame in src.decode(audio=0):
            frame.pts = None
            samples.extend(
                a.to_ndarray().reshape(-1, 2) for a in resampler.resample(frame)
            )
        samples.extend(a.to_ndarray().reshape(-1, 2) for a in resampler.resample(None))
    if not samples or sum(map(len, samples)) < RATE // 10:
        raise ValueError("Use a soundtrack of at least 0.1 seconds")
    return np.concatenate(samples)


def drive(pcm, fps, hits=()):
    """Return the start sample and normalized controls for every subframe."""
    hz = fps * STEPS
    n = (len(pcm) * hz + RATE - 1) // RATE
    edges = (np.arange(n + 1) * RATE + hz // 2) // hz
    edges = np.unique(np.minimum(edges, len(pcm)))
    n = len(edges) - 1
    x = pcm.astype(np.float32) / 32768
    bands = []
    for lo, hi in [(30, 85), (370, 2400), (3600, 11500)]:
        filt = butter(3, [lo, hi], fs=RATE, btype="bandpass", output="sos")
        # Sum channel energies to retain out-of-phase material.
        energy = (sosfiltfilt(filt, x, axis=0) ** 2).mean(axis=1)
        rms = np.sqrt(np.add.reduceat(energy, edges[:-1]) / np.diff(edges))
        fast = gaussian_filter1d(rms, 0.014 * hz)
        slow = gaussian_filter1d(rms, 0.073 * hz)
        level = 0.48 * fast + 0.88 * np.maximum(0, fast - 0.8 * slow)
        bands.append(np.clip(level / max(0.002, np.percentile(level, 96)), 0, 1.24))
    kick = np.zeros(n)
    for frame in sorted(set(hits)):
        start = frame * STEPS
        if not 0 <= start < n:
            raise ValueError(f"Hit {frame} outside the soundtrack")
        end = min(start + hz, n)
        age = np.arange(end - start) / hz * 24 + 0.45
        kick[start:end] += (1 - np.exp(-age / 0.48)) * np.exp(
            -np.maximum(age - 1, 0) / 3.25
        )
    return edges[:-1], np.column_stack([*bands, kick])


def write_csv(music, output, fps, hits):
    edges, levels = drive(load(music), fps, hits)
    with output.open("x", newline="") as f:
        w = csv.writer(f)
        w.writerow(
            ["sample", "seconds", "picture", "substep", "bass", "mid", "treble", "kick"]
        )
        for i, (e, values) in enumerate(zip(edges, levels)):
            w.writerow(
                [
                    e,
                    f"{e / RATE:.9f}",
                    *divmod(i, STEPS),
                    *map(lambda v: f"{v:.7f}", values),
                ]
            )
    print(f"{len(edges)} control rows → {output}")

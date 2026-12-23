"""Rebuild Halation's eight-second cue from oscillators and noise."""

import wave
from pathlib import Path

import numpy as np
from scipy.signal import butter, sosfilt

SR = 48000
TAU = 2 * np.pi


def write(path):
    rng = np.random.default_rng(714)
    bus = np.zeros((8 * SR, 2))
    t = np.arange(2 * SR) / SR

    def place(beat, wavelet, pan=0.0):
        i = int(beat * SR / 2)
        idx = np.arange(i, i + len(wavelet)) % len(bus)
        bus[idx] += wavelet[:, None] * np.sqrt([1 - pan, 1 + pan])

    for bar, root in enumerate([110, 130.813, 97.999, 82.407]):
        b = bar * 4
        for ratio, pan in [(1, -0.5), (1.5, 0.55), (2.25, -0.15)]:
            f = root * ratio
            swell = np.sin(np.pi * t / 2) ** 2
            pad = np.sin(TAU * f * t + 0.45 * np.sin(TAU * (f + 0.35) * t))
            place(b, 0.10 * pad * swell, pan)
        for k in [0, 1.5, 2.75] if bar % 2 == 0 else [0, 0.75, 2, 3.5]:
            phase = TAU * (root * 0.5 * t + 2.3 * (1 - np.exp(-68 * t)))
            place(b + k, 0.8 * np.sin(phase) * np.exp(-7 * t))
        for k, ratio in zip([0.25, 1, 1.75, 3, 3.25], [6, 4, 3, 8, 6]):
            f = root * ratio
            chime = np.sin(
                TAU * f * t + 2.1 * np.exp(-26 * t) * np.sin(TAU * f * 2.01 * t)
            )
            place(
                b + k,
                0.14 * chime * (1 - np.exp(-750 * t)) * np.exp(-8 * t),
                rng.uniform(-0.8, 0.8),
            )
        for k in [0, 0.5, 1.5, 2, 2.375, 2.5, 3.5, 3.75]:
            noise = sosfilt(
                butter(2, 5500, btype="highpass", fs=SR, output="sos"),
                rng.normal(size=t.size),
            )
            place(
                b + k,
                0.083 * noise * np.exp(-t * (26 if k == 2 else 112)),
                rng.uniform(-0.65, 0.65),
            )
    dry = bus.copy()
    for i in range(1, 6):
        bus += (0.4**i) * np.roll(dry[:, ::-1], int(0.375 * SR * i), axis=0)
    pcm = (np.tanh(bus * 1.34) * 29500).astype("<i2")
    with wave.open(str(path), "wb") as wav:
        wav.setparams((2, 2, SR, 0, "NONE", ""))
        wav.writeframes(pcm.tobytes())


if __name__ == "__main__":
    write(Path(__file__).resolve().parents[1] / "examples/halation/score.wav")

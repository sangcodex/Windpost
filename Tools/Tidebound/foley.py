"""Bake the three menu transients with uv run --no-project Tools/Tidebound/foley.py."""
from __future__ import annotations

import math
import random
import struct
import wave
from pathlib import Path

_RATE = 32_000
_AUDIO = Path(__file__).resolve().parents[2] / "Assets/Resources/Audio"


def _strike(samples: list[float], start: float, modes: list[tuple[int, float, float]]) -> None:
    """Excite the inharmonic modes of a hard surface from a single contact."""
    offset = round(_RATE * start)
    for hz, gain, decay in modes:
        step = math.tau * hz
        for i in range(offset, len(samples)):
            age = (i - offset) / _RATE
            samples[i] += gain * math.exp(-age / decay) * math.sin(step * age)


def _brush(samples: list[float], rng: random.Random, start: float, length: float,
           center: float, gain: float, attack: float) -> None:
    """Pass friction noise through a broad resonator with an asymmetric envelope."""
    offset = round(_RATE * start)
    angle = math.tau * center / _RATE
    radius = math.exp(-angle * 0.38)
    weight = 2 * radius * math.cos(angle)
    a = b = prior = 0.0
    count = round(length * _RATE)
    for i in range(min(count, len(samples) - offset)):
        noise = rng.uniform(-1, 1)
        value = (noise - prior) * (1 - radius) + weight * a - radius * radius * b
        prior, a, b = noise, value, a
        t = i / count
        ramp = t / attack if t < attack else (1 - t) / (1 - attack)
        samples[offset + i] += gain * value * math.sin(math.pi * ramp / 2) ** 2


def _shell() -> list[float]:
    # The light detent has little sustain so rapid focus changes stay legible.
    samples = [0.0] * round(_RATE * 0.092)
    _strike(samples, 0, [(772, 0.47, 0.006), (1_847, 0.38, 0.011), (3_206, 0.23, 0.004)])
    _strike(samples, 0.009, [(1_327, 0.14, 0.012), (2_869, 0.076, 0.008)])
    _brush(samples, random.Random(17), 0, 0.024, 2_460, 0.66, 0.07)
    return samples


def _vellum() -> list[float]:
    samples = [0.0] * round(_RATE * 0.284)
    rng = random.Random(51)
    _brush(samples, rng, 0, 0.058, 3_400, 0.37, 0.16)
    _brush(samples, rng, 0.018, 0.184, 1_717, 0.41, 0.61)
    _brush(samples, rng, 0.052, 0.172, 612, 1.32, 0.58)
    for _ in range(18):
        _brush(samples, rng, rng.uniform(0.02, 0.18), rng.uniform(0.005, 0.019),
               rng.uniform(1_260, 4_600), rng.uniform(0.08, 0.33), 0.18)
    _brush(samples, rng, 0.168, 0.108, 938, 0.59, 0.075)
    _strike(samples, 0.173, [(177, 0.17, 0.013), (376, 0.09, 0.008)])
    return samples


def _seal() -> list[float]:
    samples = [0.0] * round(_RATE * 0.376)
    rng = random.Random(73)
    _brush(samples, rng, 0, 0.113, 1_619, 0.38, 0.28)
    _strike(samples, 0.027, [(137, 0.64, 0.026), (364, 0.46, 0.013), (775, 0.21, 0.006)])
    _brush(samples, rng, 0.026, 0.049, 2_113, 0.57, 0.04)
    _strike(samples, 0.036, [(913, 0.175, 0.051), (2_087, 0.102, 0.037), (3_521, 0.059, 0.021)])
    _brush(samples, rng, 0.039, 0.247, 833, 0.25, 0.11)
    return samples


def _write(name: str, samples: list[float], *, peak_db: float) -> None:
    # Remove DC before the edge taper. Both end samples must be silent.
    mean = math.fsum(samples) / len(samples)
    for i, sample in enumerate(samples):
        fade = min(1, i / 12, (len(samples) - 1 - i) / (_RATE * 0.009))
        samples[i] = (sample - mean) * fade
    scale = 32_767 * 10 ** (peak_db / 20) / max(map(abs, samples))
    pcm = struct.pack(f"<{len(samples)}h", *(round(s * scale) for s in samples))
    with wave.open(str(_AUDIO / f"{name}.wav"), "wb") as output:
        output.setparams((1, 2, _RATE, 0, "NONE", "PCM"))
        output.writeframes(pcm)


if __name__ == "__main__":
    _write("shell", _shell(), peak_db=-15.5)
    _write("vellum", _vellum(), peak_db=-22.0)
    _write("seal", _seal(), peak_db=-12.0)

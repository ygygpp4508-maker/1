"""Original synthesized sound effects for the gem video (numpy only) -> <engine>/assets/sfx.

usage: python make_gem_sfx.py <engine_root>
s_gem_0..2 (a tear lands as a gem: glassy clink), s_gem_big (big gem), s_magic (rainbow gem: shimmer swell),
s_sob (soft muffled sob, synthesized breath noise)
"""
import os
import sys
import wave

import numpy as np

SR = 48000
rs = np.random.RandomState(11)


def save(p, x, peak=0.6):
    x = x / np.abs(x).max() * peak
    w = wave.open(p, "wb")
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((x * 32767).astype(np.int16).tobytes())
    w.close()


def clink(f, d=0.7, bright=1.0):
    t = np.arange(int(d * SR)) / SR
    parts = [(1.0, 1.0, 7), (2.76, 0.5 * bright, 11), (5.40, 0.28 * bright, 16), (8.93, 0.12 * bright, 22)]
    x = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * k) for r, a, k in parts)
    tick = rs.randn(len(t)) * np.exp(-t * 400) * 0.25
    return (x + tick) * np.minimum(1, t / 0.001)


def main():
    out = os.path.join(sys.argv[1], "assets", "sfx")
    for k, f in enumerate([2100, 2380, 2650]):
        x = clink(f)
        x[int(0.09 * SR):] += 0.35 * clink(f * 1.06, 0.7 - 0.09)[: len(x) - int(0.09 * SR)]   # small bounce
        save(os.path.join(out, "s_gem_%d.wav" % k), x, 0.5)
    save(os.path.join(out, "s_gem_big.wav"), clink(1250, 1.4, 1.3) + 0.5 * clink(1870, 1.4), 0.6)
    d = 2.6
    t = np.arange(int(d * SR)) / SR
    env = np.minimum(1, t / 1.2) * np.exp(-np.maximum(0, t - 1.4) * 2.2)
    notes = [1046.5, 1318.5, 1568.0, 2093.0, 2637.0, 3136.0]
    x = np.zeros_like(t)
    for k, f in enumerate(notes):
        s = int(k * 0.11 * SR)
        tt = t[: len(t) - s]
        x[s:] += np.sin(2 * np.pi * f * tt) * np.exp(-tt * 2.5) * 0.5
    x += sum(np.sin(2 * np.pi * f * t * (1 + 0.002 * np.sin(2 * np.pi * 5 * t))) for f in (523.25, 659.25, 783.99)) * env * 0.35
    save(os.path.join(out, "s_magic.wav"), x, 0.55)


if __name__ == "__main__":
    main()

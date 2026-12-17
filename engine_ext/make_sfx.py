"""Original synthesized sound effects (numpy only, no samples) -> <engine>/assets/sfx.

usage: python make_sfx.py <engine_root>
boing_0..2 (nose grows), s_riser, s_riser_burst, s_riser_fear, s_tick, s_shutter, s_bell
"""
import os
import sys
import wave

import numpy as np

SR = 48000
rs = np.random.RandomState(3)


def save(p, x, peak=0.6):
    x = x / np.abs(x).max() * peak
    w = wave.open(p, "wb")
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((x * 32767).astype(np.int16).tobytes())
    w.close()


def boing(f0, f1, d):
    t = np.arange(int(d * SR)) / SR
    f = f0 + (f1 - f0) * (1 - np.exp(-t * 9))
    vib = 1 + 0.06 * np.sin(2 * np.pi * 14 * t) * np.exp(-t * 4)
    ph = 2 * np.cumsum(np.pi * f * vib) / SR
    return (np.sin(ph) + 0.3 * np.sin(2 * ph) + 0.12 * np.sin(3 * ph)) * np.minimum(1, t / 0.004) * np.exp(-t * 5)


def riser(d, f0, f1, hit=False):
    t = np.arange(int(d * SR)) / SR
    u = t / d
    f = f0 * (f1 / f0) ** (u ** 1.5)
    ph = 2 * np.pi * np.cumsum(f) / SR
    n = np.convolve(rs.randn(len(t)), np.ones(6) / 6, "same")
    x = (0.5 * np.sin(ph) + 0.3 * np.sin(1.5 * ph) + 0.4 * n * u) * u ** 2
    if hit:
        th = np.arange(int(0.5 * SR)) / SR
        x = np.concatenate([x, (rs.randn(len(th)) * 0.6 + np.sin(2 * np.pi * 60 * th)) * np.exp(-th * 8)])
    return x


def main():
    out = os.path.join(sys.argv[1], "assets", "sfx")
    for k, (f0, f1, d) in enumerate([(180, 520, 0.42), (200, 600, 0.38), (160, 480, 0.46)]):
        save(os.path.join(out, "boing_%d.wav" % k), boing(f0, f1, d), 0.55)
    save(os.path.join(out, "s_riser.wav"), riser(1.84, 200, 1400))
    save(os.path.join(out, "s_riser_burst.wav"), riser(1.8, 150, 1600, True))
    save(os.path.join(out, "s_riser_fear.wav"), riser(7.15, 90, 600))
    t = np.arange(int(0.05 * SR)) / SR
    tick = np.sin(2 * np.pi * 2500 * t) * np.exp(-t * 120)
    gap = np.zeros(int(0.45 * SR))
    save(os.path.join(out, "s_tick.wav"), np.concatenate([tick, gap, tick * 0.7, gap]))
    t = np.arange(int(0.18 * SR)) / SR
    sh = rs.randn(len(t)) * np.exp(-t * 40)
    k = int(0.07 * SR)
    sh[k:] += rs.randn(len(t) - k) * np.exp(-t[:len(t) - k] * 50)
    save(os.path.join(out, "s_shutter.wav"), sh)
    t = np.arange(int(0.9 * SR)) / SR
    save(os.path.join(out, "s_bell.wav"),
         sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * k) for f, a, k in [(1320, 1, 5), (2640, .4, 8), (3960, .2, 11)]))


if __name__ == "__main__":
    main()

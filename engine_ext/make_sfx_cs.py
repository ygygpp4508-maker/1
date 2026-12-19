"""11편 효과음 (numpy 로 직접 합성, 샘플 없음 -> 상업용 OK) -> <engine>/assets/sfx

s_bell(자정 큰 종 댕), s_rumble(돌벽이 끌리며 움직이는 소리), s_collapse(돌바닥 무너짐), s_quill(깃펜 사각),
s_magicdoor(문이 생기는 반짝 + 낮은 울림)
    python make_sfx_cs.py <engine_root>
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_sfx import SR, save  # noqa: E402

rs = np.random.RandomState(11)


def t_(d):
    return np.arange(int(d * SR)) / SR


def lp(x, k):
    return np.convolve(x, np.ones(k) / k, "same")


def bell(d=5.0):
    t = t_(d)
    x = np.zeros_like(t)
    for f, a, dec in ((110, 1.0, 0.6), (220, 0.7, 0.8), (264, 0.5, 1.0), (330, 0.35, 1.2), (440, 0.25, 1.6), (587, 0.15, 2.2)):
        x += a * np.sin(2 * np.pi * f * t + rs.uniform(0, 6)) * np.exp(-t * dec)
    hit = lp(rs.randn(len(t)), 4) * np.exp(-t * 40) * 0.6
    return x * (1 + 0.15 * np.sin(2 * np.pi * 3.5 * t)) + hit


def rumble(d=3.0):
    t = t_(d)
    n = lp(rs.randn(len(t)), 80)
    g = lp(rs.randn(len(t)), 12) * (0.5 + 0.5 * np.sin(2 * np.pi * 7 * t) ** 2)
    env = np.minimum(1, t / 0.3) * np.minimum(1, (d - t) / 0.5)
    return (n * 3.0 + g * 0.8) * env


def collapse(d=2.6):
    t = t_(d)
    x = lp(rs.randn(len(t)), 40) * np.exp(-t * 1.5) * 3
    for _ in range(30):
        s = int(rs.uniform(0, 1.6) * SR)
        tt = t[: len(t) - s]
        x[s:] += lp(rs.randn(len(tt)), 6) * np.exp(-tt * 30) * rs.uniform(0.3, 1.0)
    return x


def quill(d=1.2):
    t = t_(d)
    n = rs.randn(len(t))
    hi = n - lp(n, 3)
    env = np.abs(np.sin(2 * np.pi * 3 * t)) * np.minimum(1, (d - t) / 0.2)
    return hi * env * 0.6


def magicdoor(d=2.4):
    t = t_(d)
    x = np.zeros_like(t)
    for k, f in enumerate((1318, 1760, 2093, 2637)):
        s = int(k * 0.09 * SR)
        tt = t[: len(t) - s]
        x[s:] += np.sin(2 * np.pi * f * tt) * np.exp(-tt * 2.5) * 0.7 ** k
    x += np.sin(2 * np.pi * 82 * t) * np.exp(-t * 1.2) * 0.8
    return x


if __name__ == "__main__":
    eng = sys.argv[1]
    for name, fn in (("s_bell", bell), ("s_rumble", rumble), ("s_collapse", collapse), ("s_quill", quill),
                     ("s_magicdoor", magicdoor)):
        save(os.path.join(eng, "assets", "sfx", name + ".wav"), fn())
        print("sfx", name)

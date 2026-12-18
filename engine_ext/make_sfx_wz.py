"""10편 효과음 (numpy 로 직접 합성, 샘플 없음 -> 상업용 OK) -> <engine>/assets/sfx

s_chime(마법 반짝 종소리), s_spell(주문 휙), s_boom(쿵 폭발), s_shatter(유리/수정 깨짐), s_drone(낮은 웅웅),
s_dark(어둠이 쏟아지는 소리), s_riser(상승음), s_crack(나무 껍질 갈라짐), s_ice(얼음 깨짐), s_bloom(금빛 피어남)
    python make_sfx_wz.py <engine_root>
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_sfx import SR, save  # noqa: E402

rs = np.random.RandomState(10)


def t_(d):
    return np.arange(int(d * SR)) / SR


def lp(x, k):
    return np.convolve(x, np.ones(k) / k, "same")


def chime(d=2.2):
    t = t_(d)
    x = np.zeros_like(t)
    for k, f in enumerate((1568, 2093, 2637, 3136, 2349)):
        s = int(k * 0.07 * SR)
        tt = t[: len(t) - s]
        x[s:] += np.sin(2 * np.pi * f * tt) * np.exp(-tt * 3.0) * (0.8 ** k)
    return x


def spell(d=0.9):
    t = t_(d)
    n = rs.randn(len(t))
    hi = n - lp(n, 4)
    f = 300 + 1800 * (t / d)
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.3
    return (hi * 0.7 + tone) * np.sin(np.pi * t / d) ** 2


def boom(d=2.4):
    t = t_(d)
    f = 30 + 70 * np.exp(-t * 6)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.2)
    n = lp(rs.randn(len(t)), 30) * np.exp(-t * 4) * 0.8
    return x + n


def shatter(d=1.6):
    t = t_(d)
    x = np.zeros_like(t)
    for _ in range(40):
        s = int(rs.uniform(0, 0.5) * SR)
        f = rs.uniform(2500, 7000)
        tt = t[: len(t) - s]
        x[s:] += np.sin(2 * np.pi * f * tt) * np.exp(-tt * rs.uniform(8, 25)) * rs.uniform(0.2, 1)
    n = rs.randn(len(t))
    return x + (n - lp(n, 3)) * np.exp(-t * 9) * 0.8


def drone(d=8.0):
    t = t_(d)
    x = sum(a * np.sin(2 * np.pi * f * t + rs.uniform(0, 6)) for f, a in ((41, 1), (61.5, 0.6), (82.3, 0.35), (123, 0.15)))
    x *= 0.6 + 0.4 * np.sin(2 * np.pi * 0.2 * t)
    return x * np.minimum(1, t / 1.5) * np.minimum(1, (d - t) / 1.5)


def dark(d=3.0):
    t = t_(d)
    n = lp(rs.randn(len(t)), 60)
    f = 90 - 50 * (t / d)
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.5
    return (n * 2 + tone) * np.sin(np.pi * t / d) ** 1.5


def riser(d=2.5):
    t = t_(d)
    f = 200 * 2 ** (2.5 * t / d)
    x = sum(a * np.sin(k * 2 * np.pi * np.cumsum(f) / SR) for k, a in ((1, 1), (2, 0.4), (3, 0.2)))
    n = rs.randn(len(t))
    return (x * 0.5 + (n - lp(n, 8)) * 0.3) * (t / d) ** 2


def crack(d=1.2):
    t = t_(d)
    x = np.zeros_like(t)
    for _ in range(14):
        s = int(rs.uniform(0, 0.9) * SR)
        k = int(0.02 * SR)
        e = min(k, len(t) - s)
        x[s:s + e] += rs.randn(e) * np.exp(-np.arange(e) / (0.004 * SR))
    return lp(x, 3)


def ice(d=1.4):
    t = t_(d)
    x = shatter(d) * 0.6
    x += np.sin(2 * np.pi * 900 * t) * np.exp(-t * 6) * 0.4
    return x


def bloom(d=3.0):
    t = t_(d)
    x = np.zeros_like(t)
    for f, a in ((523, 1), (659, 0.8), (784, 0.7), (1047, 0.5), (1319, 0.35)):
        x += a * np.sin(2 * np.pi * f * t) * (1 - np.exp(-t * 2))
    return x * np.exp(-np.maximum(0, t - 1.2) * 1.5)


def main():
    out = os.path.join(sys.argv[1], "assets", "sfx")
    for name, fn, pk in (("s_chime", chime, 0.45), ("s_spell", spell, 0.55), ("s_boom", boom, 0.85),
                         ("s_shatter", shatter, 0.6), ("s_drone", drone, 0.5), ("s_dark", dark, 0.7),
                         ("s_riser", riser, 0.5), ("s_crack", crack, 0.6), ("s_ice", ice, 0.6), ("s_bloom", bloom, 0.45)):
        save(os.path.join(out, name + ".wav"), fn(), pk)
    print("wz sfx ok")


if __name__ == "__main__":
    main()

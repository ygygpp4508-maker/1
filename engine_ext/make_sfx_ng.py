"""9편 효과음 (numpy 로 직접 합성, 샘플 없음 -> 상업용 OK) -> <engine>/assets/sfx

s_gong(자정 종 '덩'), s_door_scratch(문 긁는 소리), s_slide_door(미닫이 드르륵), s_bolt(빗장), s_rattle(문 쾅쾅),
s_heart(심장 박동), s_drone(낮은 웅웅), s_drip(물방울), s_rooster(먼 닭 울음), s_chalk(분필 긋기), s_fogwhoosh(안개 쏟아짐)
    python make_sfx_ng.py <engine_root>
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_sfx import SR, save  # noqa: E402

rs = np.random.RandomState(9)


def t_(d):
    return np.arange(int(d * SR)) / SR


def lp(x, k):
    return np.convolve(x, np.ones(k) / k, "same")


def gong(d=6.0):
    t = t_(d)
    x = np.zeros_like(t)
    for f, a, dec in ((58, 1.0, 0.5), (116.5, 0.6, 0.7), (174, 0.35, 0.9), (233, 0.25, 1.2), (291, 0.18, 1.5), (402, 0.1, 2.2),
                      (61.2, 0.5, 0.45)):
        x += a * np.sin(2 * np.pi * f * t + rs.uniform(0, 6)) * np.exp(-t * dec)
    x *= 1 + 0.25 * np.sin(2 * np.pi * 1.6 * t)                    # 맥놀이 (웅- 웅-)
    hit = lp(rs.randn(len(t)), 30) * np.exp(-t * 30) * 0.8
    return (x + hit) * np.minimum(1, t / 0.006)


def scratch(d=2.2):
    t = t_(d)
    n = rs.randn(len(t))
    hp = n - lp(n, 12)
    env = np.zeros_like(t)
    for s in (0.0, 0.55, 1.2, 1.7):
        e = np.exp(-((t - s - 0.18) / 0.14) ** 2)
        env += e
    grain = (np.sin(2 * np.pi * 37 * t) > 0.2).astype(float) * 0.6 + 0.4
    return hp * env * grain


def slide_door(d=1.1):
    t = t_(d)
    clicks = np.zeros_like(t)
    rate = 26
    for k in range(int(d * rate)):
        i = int((k / rate + rs.uniform(0, 0.01)) * SR)
        if i < len(t):
            L = min(len(t) - i, 300)
            clicks[i:i + L] += rs.randn(L) * np.exp(-np.arange(L) / 40)
    rumble = lp(rs.randn(len(t)), 60) * 3
    env = np.minimum(1, t / 0.05) * np.minimum(1, (d - t) / 0.15)
    return (lp(clicks, 4) + rumble) * env


def bolt(d=0.6):
    t = t_(d)
    slide = lp(rs.randn(len(t)), 8) * np.exp(-((t - 0.18) / 0.12) ** 2)
    knock = np.sin(2 * np.pi * 180 * t) * np.exp(-np.maximum(0, t - 0.36) * 40) * (t > 0.36)
    return slide + knock * 1.5


def rattle(d=1.6):
    t = t_(d)
    x = np.zeros_like(t)
    for s in (0.0, 0.22, 0.5, 0.7, 1.05, 1.25):
        i = int(s * SR)
        L = int(0.25 * SR)
        tt = np.arange(min(L, len(t) - i)) / SR
        x[i:i + len(tt)] += (np.sin(2 * np.pi * 95 * tt) + 0.6 * lp(rs.randn(len(tt)), 6)) * np.exp(-tt * 18)
    return x


def heart(d=1.6):
    t = t_(d)
    x = np.zeros_like(t)
    for s in (0.05, 0.3, 0.85, 1.1):
        tt = t - s
        m = tt > 0
        x[m] += np.sin(2 * np.pi * 48 * tt[m]) * np.exp(-tt[m] * 22) * (1.0 if s in (0.05, 0.85) else 0.7)
    return x


def drone(d=8.0):
    t = t_(d)
    x = sum(a * np.sin(2 * np.pi * f * t + rs.uniform(0, 6)) for f, a in ((41, 1), (61.5, 0.6), (82.3, 0.35), (123, 0.15)))
    x *= 0.6 + 0.4 * np.sin(2 * np.pi * 0.2 * t)
    return x * np.minimum(1, t / 1.5) * np.minimum(1, (d - t) / 1.5)


def drip(d=0.5):
    t = t_(d)
    f = 900 + 1400 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 14)


def rooster(d=2.0):
    """먼 데서 우는 닭 (꼬끼오-): 세 마디 음높이 곡선 + 거친 배음, 멀리서 들리게 저역/고역 깎음."""
    t = t_(d)
    pitch = np.interp(t, [0, 0.15, 0.35, 0.5, 0.7, 1.4, 1.8, 2.0], [520, 600, 640, 560, 760, 700, 520, 400])
    ph = 2 * np.pi * np.cumsum(pitch) / SR
    x = sum(a * np.sin(k * ph) for k, a in ((1, 1), (2, 0.6), (3, 0.4), (4, 0.25), (5, 0.12)))
    env = np.interp(t, [0, 0.05, 0.3, 0.33, 0.45, 0.48, 1.5, 1.95], [0, 1, 0.9, 0.3, 0.9, 1, 0.8, 0])
    x = x * env * (1 + 0.15 * rs.randn(len(t)))
    return lp(x, 5) - lp(x, 80)


def chalk(d=0.7):
    t = t_(d)
    n = rs.randn(len(t))
    return (n - lp(n, 6)) * np.exp(-((t - 0.3) / 0.2) ** 2) * (0.6 + 0.4 * np.sin(2 * np.pi * 23 * t))


def fogwhoosh(d=2.5):
    t = t_(d)
    n = lp(rs.randn(len(t)), 40)
    return n * np.sin(np.pi * t / d) ** 2 * (1 + 0.3 * np.sin(2 * np.pi * 3 * t))


def main():
    out = os.path.join(sys.argv[1], "assets", "sfx")
    for name, fn, pk in (("s_gong", gong, 0.8), ("s_door_scratch", scratch, 0.5), ("s_slide_door", slide_door, 0.6),
                         ("s_bolt", bolt, 0.6), ("s_rattle", rattle, 0.75), ("s_heart", heart, 0.8), ("s_drone", drone, 0.5),
                         ("s_drip", drip, 0.4), ("s_rooster", rooster, 0.35), ("s_chalk", chalk, 0.4),
                         ("s_fogwhoosh", fogwhoosh, 0.6)):
        save(os.path.join(out, name + ".wav"), fn(), pk)
    print("ng sfx ok")


if __name__ == "__main__":
    main()

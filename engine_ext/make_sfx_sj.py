"""4편 산지기 효과음 (numpy 로 직접 합성, 샘플 없음, 상업용 안전) -> <engine>/assets/sfx.

s_rumble (땅울림), s_thud (거대한 발걸음/충돌), s_crack (바위 금 가는 소리), s_drip (물방울), s_chime (따뜻한 종),
s_coin (호박석/금화 짤랑), s_thunder (천둥), s_rain (빗소리 4초)
usage: python make_sfx_sj.py <engine_root>
"""
import os
import sys
import wave

import numpy as np

SR = 48000
rs = np.random.RandomState(4)


def save(p, x, peak=0.7):
    x = x / (np.abs(x).max() + 1e-9) * peak
    w = wave.open(p, "wb")
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((x * 32767).astype(np.int16).tobytes())
    w.close()


def lowpass(x, a):
    y = np.zeros_like(x)
    s = 0.0
    for i in range(len(x)):
        s += a * (x[i] - s)
        y[i] = s
    return y


def env(n, att, dec):
    t = np.arange(n) / SR
    return np.minimum(1.0, t / max(att, 1e-4)) * np.exp(-t / dec)


def rumble(d=2.4):
    n = int(d * SR)
    x = lowpass(lowpass(rs.randn(n), 0.004), 0.01) * 60
    t = np.arange(n) / SR
    x += 0.4 * np.sin(2 * np.pi * 38 * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 3 * t))
    return x * np.minimum(1, t / 0.3) * np.minimum(1, (d - t) / 0.8)


def thud(d=1.4):
    n = int(d * SR)
    t = np.arange(n) / SR
    f = 55 * np.exp(-t * 3) + 28
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.005, 0.35)
    x += lowpass(rs.randn(n), 0.03) * 6 * env(n, 0.002, 0.12)
    return x


def crack(d=0.7):
    n = int(d * SR)
    x = np.zeros(n)
    for k in range(9):
        p = int(rs.uniform(0, 0.35) * SR)
        m = int(0.03 * SR)
        x[p:p + m] += rs.randn(m) * np.exp(-np.arange(m) / (0.006 * SR)) * rs.uniform(0.4, 1.0)
    return x + lowpass(rs.randn(n), 0.05) * 3 * env(n, 0.002, 0.2)


def drip():
    n = int(0.5 * SR)
    t = np.arange(n) / SR
    f = 900 + 1300 * np.exp(-t * 40)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.06)


def chime(f0=660):
    n = int(2.4 * SR)
    t = np.arange(n) / SR
    x = sum(a * np.sin(2 * np.pi * f0 * r * t) * np.exp(-t * k) for r, a, k in ((1, 1, 1.6), (2.0, 0.4, 2.4), (3.01, 0.25, 3.2), (4.2, 0.12, 4)))
    x2 = sum(a * np.sin(2 * np.pi * f0 * 1.5 * r * t) * np.exp(-t * k) for r, a, k in ((1, 0.7, 1.8), (2.0, 0.3, 2.6)))
    x2 = np.concatenate([np.zeros(int(0.18 * SR)), x2])[:n]
    return x + x2


def coin():
    n = int(1.2 * SR)
    x = np.zeros(n)
    for k in range(10):
        p = int(rs.uniform(0, 0.7) * SR)
        f = rs.uniform(2200, 4200)
        m = int(0.25 * SR)
        t = np.arange(m) / SR
        x[p:p + m] += (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 2.7 * t)) * np.exp(-t * 18) * rs.uniform(0.3, 1)
    return x


def thunder(d=3.0):
    n = int(d * SR)
    t = np.arange(n) / SR
    x = lowpass(rs.randn(n), 0.02) * 8 * env(n, 0.01, 0.9)
    x += lowpass(rs.randn(n), 0.15) * 2 * env(n, 0.002, 0.15)
    return x


def rain(d=4.0):
    n = int(d * SR)
    x = rs.randn(n) - lowpass(rs.randn(n), 0.2)
    x = lowpass(x, 0.5) * 0.6
    for k in range(400):
        p = int(rs.uniform(0, d - 0.02) * SR)
        m = int(0.01 * SR)
        x[p:p + m] += rs.randn(m) * np.exp(-np.arange(m) / (0.002 * SR)) * rs.uniform(0.2, 0.8)
    return x


def main():
    out = os.path.join(sys.argv[1], "assets", "sfx")
    os.makedirs(out, exist_ok=True)
    for name, x in (("s_rumble", rumble()), ("s_thud", thud()), ("s_crack", crack()), ("s_drip", drip()), ("s_chime", chime()),
                    ("s_coin", coin()), ("s_thunder", thunder()), ("s_rain", rain())):
        save(os.path.join(out, name + ".wav"), x)
        print("sfx", name)


if __name__ == "__main__":
    main()

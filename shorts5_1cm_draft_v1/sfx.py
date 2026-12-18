# 직접 합성한 효과음 (numpy). 외부 음원 사용 안 함
import numpy as np

SR = 44100
rng = np.random.default_rng(5)


def env(n, a=0.005, r=0.3):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / max(r, 1e-4))
    return e


def lowpass(x, k):
    # simple one-pole lowpass, k in 0..1 (smaller = darker)
    y = np.zeros_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc += k * (x[i] - acc)
        y[i] = acc
    return y


def lp_fast(x, win):
    c = np.ones(win) / win
    return np.convolve(x, c, mode="same")


def noise(sec):
    return rng.standard_normal(int(sec * SR))


def thunder(sec=3.0):
    n = noise(sec)
    crack = lp_fast(n, 3) * env(len(n), 0.002, 0.12)
    rumble = lp_fast(lp_fast(n, 60), 40) * 6 * env(len(n), 0.05, 1.0)
    return norm(crack * 0.7 + rumble)


def zap(sec=0.35):
    t = np.arange(int(sec * SR)) / SR
    f = 900 + 600 * np.sin(2 * np.pi * 37 * t)
    s = np.sign(np.sin(2 * np.pi * np.cumsum(f) / SR)) * 0.4 + noise(sec)[: len(t)] * 0.3
    return norm(lp_fast(s, 2) * env(len(t), 0.002, 0.12))


def whistle(sec=0.9):
    t = np.arange(int(sec * SR)) / SR
    f = 2900 + 120 * np.sign(np.sin(2 * np.pi * 28 * t))
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) + noise(sec)[: len(t)] * 0.08
    e = np.minimum(1, t / 0.02) * np.minimum(1, (sec - t) / 0.08)
    return norm(s * e) * 0.6


def chime(sec=1.6, base=880):
    t = np.arange(int(sec * SR)) / SR
    s = sum(np.sin(2 * np.pi * base * m * t) * np.exp(-t * (2 + m)) / m for m in (1, 1.5, 2, 3))
    s2 = np.sin(2 * np.pi * base * 1.26 * t) * np.exp(-((t - 0.12).clip(0)) * 3) * (t > 0.12)
    return norm(s + 0.6 * s2) * 0.7


def pop(sec=0.18, f0=600):
    t = np.arange(int(sec * SR)) / SR
    f = f0 * (1 + 2.5 * np.exp(-t * 40))
    return norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(t), 0.002, 0.05)) * 0.6


def boom(sec=2.2):
    t = np.arange(int(sec * SR)) / SR
    f = 55 * (1 + 1.5 * np.exp(-t * 8))
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(t), 0.003, 0.7)
    s += lp_fast(noise(sec), 30)[: len(t)] * 3 * env(len(t), 0.002, 0.25)
    return norm(s)


def whoosh(sec=1.6, up=True):
    n = noise(sec)
    t = np.arange(len(n)) / SR
    out = np.zeros_like(n)
    seg = 2048
    for i in range(0, len(n), seg):
        p = i / len(n)
        w = int(2 + (40 * (1 - p) if up else 40 * p))
        out[i:i + seg] = lp_fast(n[max(0, i - 64):i + seg + 64], w)[64 if i else 0:][:len(out[i:i + seg])]
    e = np.sin(np.pi * t / sec) ** 2
    return norm(out * e)


def thud(sec=1.2):
    t = np.arange(int(sec * SR)) / SR
    f = 70 * (1 + 3 * np.exp(-t * 25))
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(t), 0.001, 0.25)
    s += lp_fast(noise(sec), 8)[: len(t)] * env(len(t), 0.001, 0.06)
    return norm(s)


def metal(sec=1.5):
    t = np.arange(int(sec * SR)) / SR
    s = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, d in ((310, 3), (523, 4), (777, 5), (1190, 7)))
    s += noise(sec)[: len(t)] * env(len(t), 0.001, 0.03)
    return norm(s) * 0.7


def rain(sec=10):
    n = noise(sec)
    s = lp_fast(n, 4) - lp_fast(n, 40)
    drops = np.zeros_like(s)
    idx = rng.integers(0, len(s) - 400, int(sec * 40))
    for i in idx:
        drops[i:i + 300] += np.sin(np.arange(300) * 0.6) * np.exp(-np.arange(300) / 60) * rng.uniform(0.1, 0.4)
    return norm(s * 0.6 + drops * 0.4) * 0.5


def bubble(sec=1.2):
    out = np.zeros(int(sec * SR))
    for k in range(8):
        st = int(rng.uniform(0, sec - 0.15) * SR)
        out[st:st + int(0.12 * SR)] += pop(0.12, rng.uniform(500, 1100))[: int(0.12 * SR)]
    return norm(out) * 0.6


def hum(sec=3.0, f=48):
    t = np.arange(int(sec * SR)) / SR
    s = np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 2.01 * t) + 0.3 * np.sin(2 * np.pi * f * 3.02 * t)
    e = np.minimum(1, t / 0.4) * np.minimum(1, (sec - t) / 0.6)
    return norm(s * e) * 0.8


def norm(x):
    m = np.abs(x).max()
    return (x / m * 0.9) if m > 0 else x

# -*- coding: utf-8 -*-
"""오리지널 배경음악 + 효과음 신디사이저 (numpy 만 사용, 100% 자체 제작 → 상업적 이용 자유)."""
import numpy as np

SR = 44100
rng = np.random.default_rng(7)


def midi(n):
    return 440.0 * 2 ** ((n - 69) / 12)


def env_adsr(n, a=0.01, d=0.1, s=0.6, r=0.2):
    t = np.arange(n) / SR
    tot = n / SR
    e = np.ones(n) * s
    e[t < a] = t[t < a] / a
    m = (t >= a) & (t < a + d)
    e[m] = 1 - (1 - s) * (t[m] - a) / d
    rel = t > tot - r
    e[rel] *= np.clip((tot - t[rel]) / r, 0, 1)
    return e


def tone(freq, dur, harm=((1, 1.0),), decay=3.0, detune=0.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    y = np.zeros(n)
    for k, amp in harm:
        y += amp * np.sin(2 * np.pi * freq * k * t * (1 + detune))
    return y * np.exp(-decay * t)


def pluck(freq, dur=0.6):
    y = tone(freq, dur, ((1, 1), (2, 0.45), (3, 0.25), (4, 0.12), (6, 0.05)), decay=6.5)
    n = len(y)
    y[: int(0.003 * SR)] *= np.linspace(0, 1, int(0.003 * SR))
    return y * 0.9


def piano(freq, dur=1.6):
    y = tone(freq, dur, ((1, 1), (2, 0.5), (3, 0.18), (4, 0.1), (5, 0.04)), decay=2.6)
    y += 0.3 * tone(freq, dur, ((1, 1),), decay=2.6, detune=0.0015)
    a = int(0.004 * SR)
    y[:a] *= np.linspace(0, 1, a)
    return y * 0.7


def pad(freqs, dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    y = np.zeros(n)
    for f in freqs:
        for det in (-0.004, 0.0, 0.004):
            for k, amp in ((1, 1), (2, 0.35), (3, 0.15), (4, 0.07)):
                y += amp * np.sin(2 * np.pi * f * k * (1 + det) * t + rng.uniform(0, 6))
    y *= env_adsr(n, a=min(0.6, dur / 3), d=0.3, s=0.85, r=min(0.6, dur / 3))
    return y / (len(freqs) * 3)


def bass(freq, dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    y = np.sin(2 * np.pi * freq * t) + 0.25 * np.sin(4 * np.pi * freq * t)
    return y * env_adsr(n, 0.005, 0.15, 0.7, 0.08)


def kick():
    n = int(0.35 * SR)
    t = np.arange(n) / SR
    f = 45 + 85 * np.exp(-t * 30)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t * 9)


def hat():
    n = int(0.06 * SR)
    x = rng.standard_normal(n)
    x = np.diff(np.concatenate([[0], x]))  # crude highpass
    return x * np.exp(-np.arange(n) / SR * 70) * 0.25


def clap():
    n = int(0.18 * SR)
    x = rng.standard_normal(n)
    x = x - np.convolve(x, np.ones(8) / 8, "same")
    e = np.exp(-np.arange(n) / SR * 22)
    return x * e * 0.5


def reverb(y, secs=1.8, wet=0.25):
    n = int(secs * SR)
    ir = rng.standard_normal(n) * np.exp(-np.arange(n) / SR * (6.9 / secs))
    ir = np.convolve(ir, np.ones(30) / 30, "same")  # 어둡게
    ir /= np.sqrt((ir ** 2).sum())
    L = len(y) + n
    N = 1 << (L - 1).bit_length()
    w = np.fft.irfft(np.fft.rfft(y, N) * np.fft.rfft(ir, N), N)[: len(y)]
    return y * (1 - wet) + w * wet * 3


def add(buf, x, t, gain=1.0):
    i = int(t * SR)
    if i >= len(buf):
        return
    j = min(len(buf), i + len(x))
    buf[i:j] += x[: j - i] * gain


# 코드 (A minor 계열)
CH = {
    "Am": [57, 60, 64], "F": [53, 57, 60], "C": [48, 52, 55], "G": [55, 59, 62],
    "Em": [52, 55, 59], "Dm": [50, 53, 57], "Cadd9": [48, 52, 55, 62],
}
ROOT = {"Am": 45, "F": 41, "C": 36, "G": 43, "Em": 40, "Dm": 38, "Cadd9": 36}


def music(total, sections, bpm=96):
    """sections: [(start_time, kind)], kind in intro/light/soft/climax/outro"""
    beat = 60 / bpm
    bar = beat * 4
    mel = np.zeros(int((total + 3) * SR))
    drum = np.zeros_like(mel)
    pads = np.zeros_like(mel)
    prog = {
        "intro": ["Am", "F", "C", "G"],
        "light": ["Am", "F", "C", "G"],
        "soft": ["F", "G", "Em", "Am"],
        "climax": ["F", "G", "Am", "Am"],
        "outro": ["F", "G", "C", "Cadd9"],
    }
    # 훅 멜로디 (8분음표 단위, 자체 작곡)
    hook = [76, 74, 72, 74, 76, 79, 76, 74, 72, 71, 72, 74, 72, 69, 67, 69]
    t = 0.0
    bi = 0
    sec_bounds = sections + [(total + 3, "end")]
    for si in range(len(sections)):
        s0, kind = sec_bounds[si]
        s1 = sec_bounds[si + 1][0]
        t = s0
        bi = 0
        while t < s1 - 0.05:
            ch = prog[kind][bi % 4]
            notes = CH[ch]
            bar_len = min(bar, s1 - t)
            if kind in ("intro", "light", "climax"):
                for k in range(8):  # 8분음표 아르페지오
                    tt = t + k * beat / 2
                    if tt >= s1:
                        break
                    n = notes[[0, 1, 2, 1, 2, 0, 1, 2][k] % len(notes)] + 12
                    add(mel, pluck(midi(n), 0.5), tt, 0.16 if kind != "climax" else 0.13)
                for k in range(4):
                    tt = t + k * beat
                    if tt >= s1:
                        break
                    add(mel, bass(midi(ROOT[ch]), beat * 0.9), tt, 0.22)
                    if k in (0, 2):
                        add(drum, kick(), tt, 0.5 if kind != "intro" else 0.35)
                    if k in (1, 3):
                        add(drum, clap(), tt, 0.18 if kind == "climax" else 0.1)
                    add(drum, hat(), tt + beat / 2, 0.5)
                if kind == "intro" or (kind == "light" and bi % 8 < 2):
                    for k in range(2):
                        hn = hook[(bi * 2 + k) % len(hook)]
                        add(mel, piano(midi(hn), beat * 2), t + k * beat * 2, 0.16)
                if kind == "climax":
                    add(pads, pad([midi(n) for n in notes], bar_len), t, 0.5)
            elif kind == "soft":
                add(pads, pad([midi(n) for n in notes], bar_len), t, 0.45)
                for k, idx in enumerate([0, 1, 2, 1]):
                    tt = t + k * beat
                    if tt < s1:
                        add(mel, piano(midi(notes[idx] + 12), 1.6), tt, 0.13)
                add(mel, bass(midi(ROOT[ch]), bar_len * 0.95), t, 0.12)
            elif kind == "outro":
                add(pads, pad([midi(n) for n in notes], bar_len), t, 0.4)
                for k, idx in enumerate([0, 1, 2, 3 % len(notes), 2, 1]):
                    tt = t + k * beat * 2 / 3
                    if tt < s1:
                        add(mel, piano(midi(notes[idx % len(notes)] + 12), 1.8), tt, 0.12)
                add(mel, bass(midi(ROOT[ch]), bar_len * 0.95), t, 0.12)
            t += bar
            bi += 1
    y = reverb(mel + pads, 1.6, 0.28) + drum * 0.8
    y = y[: int(total * SR)]
    # 끝부분 페이드아웃
    fo = int(2.5 * SR)
    y[-fo:] *= np.linspace(1, 0, fo)
    y /= np.abs(y).max() + 1e-9
    return y


# ---------------- 효과음 ----------------
def sfx(kind):
    if kind in ("shrink", "grow"):
        d = 0.55
        n = int(d * SR)
        t = np.arange(n) / SR
        f0, f1 = (950, 260) if kind == "shrink" else (260, 1100)
        f = f0 + (f1 - f0) * (t / d) ** 0.8
        f *= 1 + 0.05 * np.sin(2 * np.pi * 18 * t)
        ph = 2 * np.pi * np.cumsum(f) / SR
        y = (np.sin(ph) + 0.3 * np.sin(2 * ph)) * env_adsr(n, 0.01, 0.1, 0.8, 0.15)
        return y * 0.45
    if kind == "pop":
        n = int(0.12 * SR)
        t = np.arange(n) / SR
        ph = 2 * np.pi * np.cumsum(500 + 900 * t / 0.12) / SR
        return np.sin(ph) * np.exp(-t * 30) * 0.5
    if kind == "whoosh":
        n = int(0.45 * SR)
        x = rng.standard_normal(n)
        x = np.convolve(x, np.ones(12) / 12, "same")
        e = np.sin(np.linspace(0, np.pi, n)) ** 2
        return x * e * 0.35
    if kind == "page":
        n = int(0.4 * SR)
        x = rng.standard_normal(n)
        x = x - np.convolve(x, np.ones(5) / 5, "same")
        e = np.exp(-((np.arange(n) / SR - 0.12) ** 2) / 0.004)
        return x * e * 0.4
    if kind == "sparkle":
        y = np.zeros(int(0.8 * SR))
        for i, n in enumerate([84, 88, 91, 96]):
            add(y, tone(midi(n), 0.5, ((1, 1), (2, 0.2)), decay=7), i * 0.07, 0.18)
        return y
    if kind == "impact":
        k = kick()
        return np.concatenate([k * 0.9, np.zeros(1000)])
    if kind == "heart":
        y = np.zeros(int(1.2 * SR))
        for i, n in enumerate([72, 76, 79, 84]):
            add(y, piano(midi(n), 1.0), i * 0.09, 0.25)
        return y
    return np.zeros(10)

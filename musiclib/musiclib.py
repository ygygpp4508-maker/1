# -*- coding: utf-8 -*-
"""분위기별 배경음악 라이브러리 (numpy 합성, 100% 자체 작곡 -> 상업적 이용 자유, 저작권 걱정 없음).

7가지 분위기
  emotional 감동   느린 피아노 아르페지오 + 현악 패드, 큰 멜로디
  calm      잔잔   부드러운 패드 + 띄엄띄엄 피아노
  upbeat    신나는 빠른 드럼, 베이스, 플럭 멜로디 (장조)
  action    액션   빠른 8분 베이스, 톰 드럼, 스타카토 현악 (단조)
  mystery   미스터리 오르골 벨 + 낮은 드론, 반음 진행
  comic     코믹   통통 튀는 튜바 베이스, 피치카토, 우드블록
  sad       슬픔   느린 단조 피아노 + 첼로

사용
  track(mood, seconds)                 -> 한 분위기 곡 (numpy, 44.1 kHz mono, -1..1)
  score(total, [(t0, mood), ...])      -> 장면마다 분위기가 바뀌는 배경음악 (1.2초 크로스페이드)
  python musiclib.py <out_dir> [sec]   -> 7곡 미리듣기 mp3
"""
import os
import subprocess
import sys

import numpy as np

SR = 44100
MOODS = ["emotional", "calm", "upbeat", "action", "mystery", "comic", "sad"]
KO = {"emotional": "감동", "calm": "잔잔", "upbeat": "신나는", "action": "액션", "mystery": "미스터리",
      "comic": "코믹", "sad": "슬픔"}


def midi(n):
    return 440.0 * 2 ** ((n - 69) / 12)


def _t(d):
    return np.arange(int(d * SR)) / SR


def env(n, a=0.01, r=0.1):
    e = np.ones(n)
    na, nr = max(1, int(a * SR)), max(1, int(r * SR))
    e[:na] = np.linspace(0, 1, min(na, n))[: min(na, n)] if n >= na else np.linspace(0, 1, n)
    if n > nr:
        e[-nr:] *= np.linspace(1, 0, nr)
    return e


def piano(f, d=1.6, decay=2.6):
    t = _t(d)
    y = sum(a * np.sin(2 * np.pi * f * k * t) for k, a in ((1, 1), (2, .5), (3, .18), (4, .1), (5, .04)))
    y = y + 0.3 * np.sin(2 * np.pi * f * 1.0015 * t)
    return y * np.exp(-decay * t) * env(len(t), 0.004, 0.05) * 0.6


def pluck(f, d=0.5, decay=6.5):
    t = _t(d)
    y = sum(a * np.sin(2 * np.pi * f * k * t) for k, a in ((1, 1), (2, .45), (3, .25), (4, .12)))
    return y * np.exp(-decay * t) * env(len(t), 0.003, 0.03) * 0.8


def bell(f, d=1.4):
    t = _t(d)
    y = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t * k) for r, a, k in ((1, 1, 3), (2.76, .4, 6), (5.4, .2, 9)))
    return y * env(len(t), 0.002, 0.05) * 0.5


def pad(freqs, d, a=0.6, bright=1.0, seed=0):
    rr = np.random.default_rng(seed)
    t = _t(d)
    y = np.zeros(len(t))
    for f in freqs:
        for det in (-0.004, 0.0, 0.004):
            for k, amp in ((1, 1), (2, .35 * bright), (3, .15 * bright), (4, .07 * bright)):
                y += amp * np.sin(2 * np.pi * f * k * (1 + det) * t + rr.uniform(0, 6))
    return y * env(len(t), min(a, d / 3), min(0.6, d / 3)) / (len(freqs) * 3)


def strings(f, d, a=0.25):
    """bowed string: band-limited saw with slow vibrato."""
    t = _t(d)
    vib = 1 + 0.004 * np.sin(2 * np.pi * 5.2 * t)
    ph = 2 * np.pi * np.cumsum(f * vib) / SR
    y = sum(np.sin(k * ph) / k for k in range(1, 9))
    return y * env(len(t), min(a, d / 2), min(0.25, d / 3)) * 0.35


def bass(f, d, a=0.005, r=0.08):
    t = _t(d)
    return (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(4 * np.pi * f * t)) * env(len(t), a, r)


def tuba(f, d):
    t = _t(d)
    y = np.sin(2 * np.pi * f * t) + 0.5 * np.sin(4 * np.pi * f * t) + 0.25 * np.sin(6 * np.pi * f * t)
    return y * np.exp(-t * 6) * env(len(t), 0.01, 0.04)


def kick(g=1.0):
    t = _t(0.35)
    return np.sin(2 * np.pi * np.cumsum(45 + 85 * np.exp(-t * 30)) / SR) * np.exp(-t * 9) * g


def noise(d, seed):
    return np.random.default_rng(seed).standard_normal(int(d * SR))


def hat(seed=1):
    x = noise(0.06, seed)
    x = np.diff(np.concatenate([[0], x]))
    return x * np.exp(-_t(0.06) * 70) * 0.25


def clap(seed=2):
    x = noise(0.18, seed)
    x = x - np.convolve(x, np.ones(8) / 8, "same")
    return x * np.exp(-_t(0.18) * 22) * 0.5


def tom(f=110):
    t = _t(0.4)
    return np.sin(2 * np.pi * np.cumsum(f * (1 + 0.6 * np.exp(-t * 20))) / SR) * np.exp(-t * 8)


def woodblock(f=900):
    t = _t(0.08)
    return np.sin(2 * np.pi * f * t) * np.exp(-t * 60)


def reverb(y, secs=1.8, wet=0.25, seed=5):
    n = int(secs * SR)
    ir = noise(secs, seed)[:n] * np.exp(-np.arange(n) / SR * (6.9 / secs))
    ir = np.convolve(ir, np.ones(30) / 30, "same")
    ir /= np.sqrt((ir ** 2).sum())
    L = len(y) + n
    N = 1 << (L - 1).bit_length()
    w = np.fft.irfft(np.fft.rfft(y, N) * np.fft.rfft(ir, N), N)[: len(y)]
    return y * (1 - wet) + w * wet * 3


def add(buf, x, t, g=1.0):
    i = int(t * SR)
    if i >= len(buf) or i < 0:
        return
    j = min(len(buf), i + len(x))
    buf[i:j] += x[: j - i] * g


# chords as midi notes (root position, middle register) and bass roots
def chord(name):
    roots = {"C": 48, "C#": 49, "Db": 49, "D": 50, "Eb": 51, "E": 52, "F": 53, "F#": 54, "G": 55, "Ab": 56,
             "A": 57, "Bb": 58, "B": 59}
    q = name[1:] if len(name) > 1 and name[1] in "#b" else ""
    r = roots[name[0] + (name[1] if q and name[1] in "#b" else "")]
    rest = name[1 + (1 if q else 0):]
    third = 3 if rest.startswith("m") and not rest.startswith("maj") else 4
    notes = [r, r + third, r + 7]
    if "maj7" in rest:
        notes.append(r + 11)
    elif "7" in rest:
        notes.append(r + 10)
    if "add9" in rest:
        notes.append(r + 14)
    while notes[0] > 52:
        notes = [n - 12 for n in notes]
    return notes, notes[0] - 12


SPEC = {
    "emotional": dict(bpm=72, prog=["F", "G", "Em", "Am", "F", "G", "C", "C"],
                      mel=[72, 74, 76, 79, 77, 76, 74, 72, 74, 76, 74, 72, 71, 72, 67, 0]),
    "calm": dict(bpm=66, prog=["Cmaj7", "Fmaj7", "Am7", "Gadd9"], mel=[79, 0, 76, 0, 74, 0, 72, 0]),
    "upbeat": dict(bpm=118, prog=["D", "A", "Bm", "G"],
                   mel=[74, 76, 78, 81, 78, 76, 74, 76, 78, 78, 76, 74, 73, 74, 76, 0]),
    "action": dict(bpm=140, prog=["Dm", "Bb", "C", "Am"], mel=[74, 0, 74, 77, 76, 0, 72, 74]),
    "mystery": dict(bpm=80, prog=["Am", "Fm", "Am", "E"], mel=[81, 76, 80, 76, 81, 77, 76, 72]),
    "comic": dict(bpm=110, prog=["C", "G7", "C", "F", "C", "G7", "C", "C"],
                  mel=[72, 76, 79, 76, 77, 74, 71, 74, 72, 76, 79, 84, 79, 0, 72, 0]),
    "sad": dict(bpm=64, prog=["Am", "Em", "F", "C", "Dm", "Am", "E", "E"],
                mel=[76, 0, 74, 72, 71, 0, 72, 74, 72, 0, 69, 0, 68, 0, 0, 0]),
}


def track(mood, seconds, seed=0):
    sp = SPEC[mood]
    beat = 60 / sp["bpm"]
    bar = beat * 4
    n = int((seconds + 4) * SR)
    mel, harm, drum = np.zeros(n), np.zeros(n), np.zeros(n)
    nb = int(np.ceil(seconds / bar)) + 1
    m = sp["mel"]
    for b in range(nb):
        t = b * bar
        notes, root = chord(sp["prog"][b % len(sp["prog"])])
        F = [midi(x) for x in notes]
        if mood == "emotional":
            add(harm, pad(F, bar + 0.4, 0.8, seed=b), t, 0.5)
            for k in range(8):
                add(mel, piano(midi(notes[[0, 1, 2, 1, 2, 3 % len(notes), 2, 1][k] % len(notes)] + 12), 1.4), t + k * beat / 2, 0.13)
            add(harm, strings(midi(root + 12), bar), t, 0.22)
            if b >= 2:                                    # melody enters after two bars
                for k in range(2):
                    x = m[(b * 2 + k) % len(m)]
                    if x:
                        add(mel, piano(midi(x), beat * 2.2, 1.6), t + k * beat * 2, 0.22)
                        add(harm, strings(midi(x), beat * 2), t + k * beat * 2, 0.06)
            add(harm, bass(midi(root), bar * 0.95, 0.05, 0.3), t, 0.18)
        elif mood == "calm":
            add(harm, pad(F, bar + 0.6, 1.0, 0.6, seed=b), t, 0.55)
            for k, idx in enumerate([0, 2, 1, 3]):
                if (b + k) % 2 == 0:
                    add(mel, piano(midi(notes[idx % len(notes)] + 12), 2.0, 1.8), t + k * beat, 0.11)
            x = m[b % len(m)]
            if x:
                add(mel, bell(midi(x), 2.0), t + beat * 0.5, 0.08)
            add(harm, bass(midi(root), bar * 0.95, 0.2, 0.4), t, 0.1)
        elif mood == "upbeat":
            for k in range(8):
                add(mel, pluck(midi(notes[[0, 1, 2, 1, 2, 0, 1, 2][k]] + 12)), t + k * beat / 2, 0.12)
            for k in range(4):
                add(harm, bass(midi(root), beat * 0.45), t + k * beat, 0.25)
                add(harm, bass(midi(root + 12), beat * 0.4), t + k * beat + beat / 2, 0.12)
                add(drum, kick(), t + k * beat, 0.55)
                if k % 2:
                    add(drum, clap(b * 4 + k), t + k * beat, 0.22)
                add(drum, hat(b * 8 + k), t + k * beat + beat / 2, 0.6)
                add(drum, hat(b * 8 + k + 4), t + k * beat, 0.3)
            for k in range(4):
                x = m[(b * 4 + k) % len(m)]
                if x and b % 4 >= 2:
                    add(mel, pluck(midi(x), 0.4, 5), t + k * beat, 0.2)
                    add(mel, bell(midi(x + 12), 0.6), t + k * beat, 0.04)
        elif mood == "action":
            for k in range(8):
                add(harm, bass(midi(root), beat * 0.4, 0.003, 0.03), t + k * beat / 2, 0.28)
                add(mel, strings(midi(notes[k % 3] + 12), beat * 0.3, 0.01), t + k * beat / 2, 0.12)
            for k in range(4):
                add(drum, kick(), t + k * beat, 0.6)
                add(drum, tom(95 if k % 2 else 130), t + k * beat + beat * 0.5, 0.35 if k == 3 else 0.18)
                if k % 2:
                    add(drum, clap(b * 4 + k), t + k * beat, 0.3)
                add(drum, hat(b * 8 + k), t + k * beat + beat / 2, 0.5)
            if b % 2:
                for k in range(8):
                    x = m[k]
                    if x:
                        add(harm, strings(midi(x), beat * 0.45, 0.02), t + k * beat / 2, 0.1)
            add(harm, pad(F, bar, 0.1, 1.2, seed=b), t, 0.18)
        elif mood == "mystery":
            add(harm, pad([midi(notes[0] - 12), midi(notes[0] - 5)], bar + 0.5, 1.2, 0.4, seed=b), t, 0.5)
            for k in range(8):
                x = m[(b * 8 + k) % len(m)]
                add(mel, bell(midi(x), 1.2), t + k * beat / 2, 0.07 if k % 2 else 0.1)
            add(mel, pluck(midi(notes[1] + 12), 0.8, 3), t + beat * 3, 0.06)
            add(drum, tom(70), t, 0.12)
        elif mood == "comic":
            for k in range(4):
                add(harm, tuba(midi(root if k % 2 == 0 else root + 7), beat * 0.6), t + k * beat, 0.32)
                add(mel, pluck(midi(notes[1 + k % 2] + 12), 0.25, 12), t + k * beat + beat / 2, 0.13)
                add(drum, woodblock(1000 if k % 2 else 760), t + k * beat + beat * (0.5 if k % 2 else 0.0), 0.25)
            for k in range(2):
                x = m[(b * 2 + k) % len(m)]
                if x:
                    add(mel, pluck(midi(x), 0.35, 9), t + k * beat * 2, 0.2)
                    add(mel, pluck(midi(x), 0.3, 9), t + k * beat * 2 + beat * 0.75, 0.12)
        elif mood == "sad":
            add(harm, pad(F, bar + 0.6, 1.2, 0.5, seed=b), t, 0.42)
            for k, idx in enumerate([0, 1, 2, 1]):
                add(mel, piano(midi(notes[idx] + 12), 2.2, 1.6), t + k * beat, 0.11)
            x = m[(b * 2) % len(m)]
            if x and b >= 1:
                add(mel, piano(midi(x), beat * 2.5, 1.2), t, 0.2)
            x2 = m[(b * 2 + 1) % len(m)]
            if x2 and b >= 1:
                add(mel, piano(midi(x2), beat * 2.5, 1.2), t + beat * 2, 0.18)
            add(harm, strings(midi(root), bar, 0.6), t, 0.2)
    y = reverb(mel + harm, 2.2 if mood in ("emotional", "sad", "calm", "mystery") else 1.3,
               0.32 if mood in ("emotional", "sad", "calm", "mystery") else 0.18, seed=seed + 5) + drum * 0.8
    y = y[: int(seconds * SR)]
    return y / (np.abs(y).max() + 1e-9)


def score(total, cues, xfade=1.2, outro=2.5):
    """cues: [(start_s, mood)] -> one bed; each section is its own track, crossfaded at the cue."""
    out = np.zeros(int(total * SR))
    cues = sorted(cues) + [(total, None)]
    for (t0, mood), (t1, _) in zip(cues, cues[1:]):
        a = max(0.0, t0 - xfade / 2)
        d = min(total, t1 + xfade / 2) - a
        y = track(mood, d, seed=int(t0))
        n = len(y)
        e = np.ones(n)
        nf = int(xfade * SR)
        if a > 0:
            e[:nf] = np.linspace(0, 1, nf)
        if t1 < total:
            e[-nf:] *= np.linspace(1, 0, nf)
        add(out, y * e, a)
    fo = int(outro * SR)
    out[-fo:] *= np.linspace(1, 0, fo)
    return out / (np.abs(out).max() + 1e-9)


def main():
    out = sys.argv[1]
    sec = float(sys.argv[2]) if len(sys.argv) > 2 else 40
    os.makedirs(out, exist_ok=True)
    import soundfile as sf
    for i, m in enumerate(MOODS):
        y = track(m, sec)
        fo = int(2.0 * SR)
        y[-fo:] *= np.linspace(1, 0, fo)
        w = os.path.join(out, "_tmp.wav")
        sf.write(w, (y * 0.8).astype(np.float32), SR)
        p = os.path.join(out, "%d_%s_%s.mp3" % (i + 1, KO[m], m))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", w, "-b:a", "192k", p], check=True)
        os.remove(w)
        print(p, flush=True)


if __name__ == "__main__":
    main()

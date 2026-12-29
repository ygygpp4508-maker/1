# -*- coding: utf-8 -*-
"""2차: 줄마다 이전 음성/새 음성 중 받아쓰기(자모 단위, 연음 고려)가 더 정확한 것을 고르고,
그래도 0.95 아래인 줄은 최대 40번 다시 만들어 가장 또박또박한 것을 쓴다. 장면 길이는 그대로.
usage: python revoice2.py <model_dir> <voice_dir> <old_voice_dir> [speed]"""
import difflib, json, os, re, subprocess, sys, tempfile
import numpy as np, soundfile as sf, sherpa_onnx
from story import LINES
import tts as T

SAY = {
}


def jamo(s):
    out = []
    for c in s:
        o = ord(c) - 0xAC00
        if 0 <= o < 11172:
            l, v, t = o // 588, (o % 588) // 28, o % 28
            if l != 11:                       # 초성 ㅇ 무시(연음)
                out.append(chr(0x1100 + l))
            out.append(chr(0x1161 + v))
            if t:
                out.append(chr(0x11A7 + t))
    return out


def norm(s):
    for a, b in (("9999","구천구백구십구"),("9998","구천구백구십팔"),("9000","구천"),("5000","오천"),("12시","열두시"),("1000년","천년"),("4칸","네칸"),("10년", "십년"), ("새벽3시", "새벽세시"), ("3시", "세시"), ("8개", "여덟개"), ("100일", "백일"), ("10분", "십분"), ("15개", "열다섯개"), ("11개", "열한개"), ("10개", "열개"), ("9개", "아홉개"), ("8개", "여덟개"), ("7개", "일곱개"), ("16명", "열여섯명"), ("8명", "여덟명"), ("7명", "일곱명"), ("3명", "세명"), ("1명", "한명")):
        s = s.replace(a, b)
    s = re.sub(r"(\d+)", lambda m: m.group(1), s)
    return T._hangul(s)


def hear(x, sr):
    T.asr_score(x[:sr], sr, "a")
    s = T._ASR[0].create_stream(); s.accept_waveform(sr, x); T._ASR[0].decode_stream(s)
    return s.result.text


def score(x, sr, ref):
    a, b = jamo(norm(hear(x, sr))), jamo(norm(ref))
    return difflib.SequenceMatcher(None, a, b, autojunk=False).ratio() * min(1.0, len(a) / max(1, len(b)) + 0.1)


def fit(x, sr, old):
    r = len(x) / sr / old
    with tempfile.TemporaryDirectory() as t:
        sf.write(t + "/a.wav", x, sr)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", t + "/a.wav", "-af", "atempo=%.5f" % r, t + "/b.wav"], check=True)
        y, _ = sf.read(t + "/b.wav", dtype="float32")
    n = int(round(old * sr))
    y = np.pad(y, (0, max(0, n - len(y))))[:n]
    return y / (np.abs(y).max() + 1e-6) * 0.9


def main():
    model, vd, od = sys.argv[1], sys.argv[2], sys.argv[3]
    speed = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
    meta = json.load(open(os.path.join(od, "meta.json")))
    eng = None
    rep = {}
    for i, ln in enumerate(LINES):
        ref = ln["tts"]; old = meta[i]["dur"]
        cands = []
        for d in (od, vd):
            x, sr = sf.read(os.path.join(d, "line_%02d.wav" % i), dtype="float32")
            cands.append((score(x, sr, ref), x, d))
        best = max(cands, key=lambda c: c[0])
        force = {int(k) for k in os.environ.get("FORCE", "").split(",") if k}
        if os.environ.get("FORCE") and i not in force:
            continue
        if best[0] < 0.95 or i in force:
            if i in force:
                best = (0.0, best[1], best[2])
            eng = eng or T.make_tts(model)
            g = sherpa_onnx.GenerationConfig()
            g.sid = T.VOICE[ln["spk"]]; g.num_steps = 24; g.extra = {"lang": "ko"}
            for k in range(int(os.environ.get("TRIES", "40"))):
                g.speed = speed * T.SPEED.get(ln["spk"], 1.0) * (1.0, 0.95, 0.9, 0.86)[k % 4]
                a = eng.generate(SAY.get(i, ref), g)
                x = np.asarray(a.samples, dtype=np.float32); sr = a.sample_rate
                x = x / (np.abs(x).max() + 1e-6)
                idx = np.where(np.abs(x) > 0.006)[0]
                x = x[max(0, idx[0] - 1600): idx[-1] + int(0.18 * sr)]
                r = len(x) / sr / old
                if not (0.85 <= r <= 1.2):
                    continue
                y = fit(x, sr, old)
                sc = score(y, sr, ref)
                if sc > best[0]:
                    best = (sc, y, "gen")
                if best[0] >= 0.975:
                    break
        sc, x, src = best
        sf.write(os.path.join(vd, "line_%02d.wav" % i), x, 44100 if len(x) else 44100)
        rep[i] = (round(sc, 3), src[-6:])
        print(i, "%.3f" % sc, src, hear(x, 44100), flush=True)
    json.dump(rep, open(os.path.join(vd, "revoice2_report.json"), "w"), ensure_ascii=False)


if __name__ == "__main__":
    main()

# -*- coding: utf-8 -*-
"""내레이션 또박또박 다시 만들기: 장면 길이는 그대로 두고 (이미 렌더한 화면과 맞도록) 줄마다
num_steps 를 올려 여러 번 만든 뒤 ASR 받아쓰기가 대본과 가장 잘 맞는 것을 고르고, 원래 길이에 정확히 맞춘다.
usage: python revoice.py <model_dir> <voice_dir> [speed]"""
import json, os, subprocess, sys, tempfile
import numpy as np, soundfile as sf, sherpa_onnx
from story import LINES
import tts as T

model, vd = sys.argv[1], sys.argv[2]
speed = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
only = {int(k) for k in os.environ.get("ONLY", "").split(",") if k}
eng = T.make_tts(model)
meta = json.load(open(os.path.join(vd, "meta.json")))
rep = []
for i, ln in enumerate(LINES):
    if only and i not in only:
        continue
    old = meta[i]["dur"]
    g = sherpa_onnx.GenerationConfig()
    g.sid = T.VOICE[ln["spk"]]; g.num_steps = 24; g.extra = {"lang": "ko"}
    best = None
    for k in range(24):
        g.speed = speed * T.SPEED.get(ln["spk"], 1.0) * (1.0, 0.95, 0.9)[k % 3]
        a = eng.generate(ln["tts"], g)
        x = np.asarray(a.samples, dtype=np.float32); sr = a.sample_rate
        x = x / (np.abs(x).max() + 1e-6)
        idx = np.where(np.abs(x) > 0.006)[0]
        x = x[max(0, idx[0] - 1600): idx[-1] + int(0.18 * sr)]
        d = len(x) / sr; r = d / old
        if not (0.9 <= r <= 1.12):        # 원래 길이에서 크게 벗어나면 늘이고 줄이는 게 티 나서 제외
            continue
        sc = T.asr_score(x, sr, ln["tts"])
        sc -= 0.02 * abs(r - 1)            # 같은 점수면 원래 길이에 가까운 것
        if best is None or sc > best[0]:
            best = (sc, x, r)
        if best[0] > 0.985 and k >= 2:
            break
    if best is None:
        print(i, "skip (no fit)", flush=True); rep.append((i, None)); continue
    sc, x, r = best
    with tempfile.TemporaryDirectory() as t:
        sf.write(t + "/a.wav", x, sr)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", t + "/a.wav", "-af", "atempo=%.5f" % r,
                        t + "/b.wav"], check=True)
        y, _ = sf.read(t + "/b.wav", dtype="float32")
    n = int(round(old * sr))
    y = np.pad(y, (0, max(0, n - len(y))))[:n]
    y = y / (np.abs(y).max() + 1e-6) * 0.9
    sf.write(os.path.join(vd, "line_%02d.wav" % i), y, sr)
    old_sc = T.asr_score(y, sr, ln["tts"])
    print(i, "asr %.2f tempo %.3f" % (old_sc, r), ln["tts"], flush=True)
    rep.append((i, round(old_sc, 3)))
json.dump(rep, open(os.path.join(vd, "revoice_report.json"), "w"))

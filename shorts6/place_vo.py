# -*- coding: utf-8 -*-
"""tts_fit.py 로 다시 녹음한 줄들을 렌더된 영상의 원래 자리(subs.json t0)에 놓아 audio/vo.wav 와 subs.json 을 새로 씀.
usage: python place_vo.py <clip_dir> <voice_dir>"""
import json, os, sys
import numpy as np
import soundfile as sf
from story import LINES
from build_clip import GAIN, SR, TOTAL

clip, vdir = sys.argv[1], sys.argv[2]
meta = json.load(open(os.path.join(clip, "subs.json"), encoding="utf8"))
vo = np.zeros(int(TOTAL * SR), np.float32)
for s in meta["subs"]:
    i = s["i"]
    x, sr = sf.read(os.path.join(vdir, "line_%02d.wav" % i), dtype="float32")
    if x.ndim > 1:
        x = x.mean(1)
    if sr != SR:
        n = int(len(x) * SR / sr)
        x = np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x).astype(np.float32)
    g = sum(GAIN.get(t, 0.0) for t in LINES[i]["tag"].split())
    x = x * 10 ** (g / 20)
    a = int(s["t0"] * SR)
    vo[a:a + len(x)] += x[: len(vo) - a]
    s["t1"] = round(s["t0"] + len(x) / SR, 3)
    s["text"] = LINES[i].get("cap", LINES[i]["tts"])
sf.write(os.path.join(clip, "audio", "vo.wav"), vo, SR, subtype="PCM_16")
json.dump(meta, open(os.path.join(clip, "subs.json"), "w"), ensure_ascii=False, indent=1)
print("placed", len(meta["subs"]), "lines")

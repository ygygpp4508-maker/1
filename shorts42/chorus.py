# -*- coding: utf-8 -*-
"""기계 속 아이들 합창 줄: 목소리 셋을 같은 길이로 맞춰 겹침 (가운데 목소리를 크게). usage: chorus.py <model> <out> 35,37,40"""
import sys, os, numpy as np, soundfile as sf, sherpa_onnx
from story import LINES
import tts as T, revoice2 as R, voice42 as V
model, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); eng = T.make_tts(model)
for i in map(int, sys.argv[3].split(",")):
    parts = []
    for sid, r in ((4, 1.12), (6, 1.20), (3, 1.06)):
        best = None
        for k in range(8):
            g = sherpa_onnx.GenerationConfig(); g.sid = sid; g.num_steps = 24; g.extra = {"lang": "ko"}; g.speed = 1.05 / r
            a = eng.generate(LINES[i - 1]["tts"], g); sr = a.sample_rate
            y = V.shape(V.up(np.asarray(a.samples, np.float32), r), sr); sc = R.score(y, sr, LINES[i - 1]["tts"])
            if best is None or sc > best[0]: best = (sc, y)
            if sc >= 0.97: break
        parts.append(best)
    n0 = len(parts[0][1]); mix = np.zeros(n0 + sr // 2, np.float32)
    for (sc, y), g, d in zip(parts, (1.0, 0.42, 0.42), (0, 0.018, 0.03)):
        if abs(len(y) / n0 - 1) > 0.02: y = R.fit(y, sr, n0 / sr)
        s = int(d * sr); mix[s:s + len(y)] += g * y
    y = V.shape(mix, sr); sf.write("%s/line_%02d.wav" % (out, i), y, sr)
    print(i, [round(p[0], 2) for p in parts], "합친 점수 %.3f" % R.score(y, sr, LINES[i - 1]["tts"]), R.hear(y, sr), round(len(y) / sr, 2), flush=True)

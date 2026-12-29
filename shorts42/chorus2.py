# -*- coding: utf-8 -*-
"""기계 속 아이들 합창: 같은 녹음을 높낮이만 바꿔 겹쳐서 글자가 또렷하게. usage: chorus2.py <in> <out> 35,37,40"""
import sys, os, numpy as np, soundfile as sf
from story import LINES
import revoice2 as R, voice42 as V
a, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True)
for i in map(int, sys.argv[3].split(",")):
    x, sr = sf.read("%s/line_%02d.wav" % (a, i), dtype="float32"); n = len(x); m = x.copy()
    for r, g, d in ((1.13, 0.38, 0.012), (0.90, 0.34, 0.02)):
        y = R.fit(V.up(x, r), sr, n / sr); s = int(d * sr); m[s:] += g * y[:n - s]
    y = V.shape(m, sr); sf.write("%s/line_%02d.wav" % (out, i), y, sr)
    print(i, "합친 점수 %.3f" % R.score(y, sr, LINES[i - 1]["tts"]), R.hear(y, sr), round(len(y) / sr, 2), flush=True)

# -*- coding: utf-8 -*-
"""큰 숫자가 든 줄: 토막마다 따로 또박또박 녹음해 이어 붙임. usage: python numbers.py <model> <out_dir>"""
import sys
import numpy as np, soundfile as sf, sherpa_onnx
import voice37 as V, tts as T, revoice2 as R
eng = T.make_tts(sys.argv[1])
JOB = {8: ("narr", ["나는 촛불을, 딱 하나 켰다.", "그러자,", "구천 구백, 구십 구."]),
       13: ("narr", ["촛불 하나를 켜면,", "구천 구백, 구십 구.", "또 켜면,", "구천 구백, 구십 팔."]),
       36: ("pr", ["잠깐.", "영 다음에, 어떻게,", "구천 구백, 구십 구가, 나오지?"])}
GAP = {8: [0.26, 0.10], 13: [0.12, 0.26, 0.12], 36: [0.26, 0.10]}
WANT = ("구천구백구십구", "구천구백구십팔")


def gen(spk, text, tries=30):
    g = sherpa_onnx.GenerationConfig(); g.sid = T.VOICE[spk]; g.num_steps = 24; g.extra = {"lang": "ko"}
    u = V.UP.get(spk, 1.0); best = None
    for k in range(tries):
        g.speed = V.SPEED * (1.0, 0.96)[k % 2] / u
        a = eng.generate(text, g); sr = a.sample_rate
        x = np.asarray(a.samples, dtype=np.float32)
        y = V.shape(V.up(x, u) if u != 1 else x, sr)
        sc = R.score(y, sr, text)
        if best is None or sc > best[0]:
            best = (sc, y, sr, R.hear(y, sr))
        if sc >= 0.985:
            break
    print(text, round(best[0], 2), best[3], round(len(best[1]) / best[2], 2), flush=True)
    return best[1], best[2]


for n in ([int(k) for k in sys.argv[3].split(",")] if len(sys.argv) > 3 else JOB):
    spk, ps = JOB[n]
    out = []
    for i, p in enumerate(ps):
        y, sr = gen(spk, p)
        out.append(y[: len(y) - int((V.TAIL - GAP[n][i]) * sr)] if i < len(ps) - 1 else y)
    y = np.concatenate(out); sf.write("%s/line_%02d.wav" % (sys.argv[2], n), y, sr)
    print(n, round(len(y) / sr, 2), R.hear(y, sr), flush=True)

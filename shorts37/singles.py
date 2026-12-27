# -*- coding: utf-8 -*-
"""영을 하나씩 또박또박: "앞말" + 따로 녹음한 "영" 여러 개를 이어 붙임 (한 번에 읽히면 뒤의 영이 뭉개짐).
usage: python singles.py <model> <out_dir>"""
import sys
import numpy as np, soundfile as sf, sherpa_onnx
import voice37 as V, tts as T, revoice2 as R
eng = T.make_tts(sys.argv[1])


def gen(text, ref, tries=14):
    g = sherpa_onnx.GenerationConfig(); g.sid = T.VOICE["narr"]; g.num_steps = 24; g.extra = {"lang": "ko"}
    g.speed = V.SPEED / V.UP["narr"]; best = None
    for _ in range(tries):
        a = eng.generate(text, g); sr = a.sample_rate
        y = V.shape(V.up(np.asarray(a.samples, dtype=np.float32), V.UP["narr"]), sr)
        sc = R.score(y, sr, ref)
        if best is None or sc > best[0]:
            best = (sc, y, sr, R.hear(y, sr))
        if sc >= 0.99:
            break
    print(text, round(best[0], 2), best[3], round(len(best[1]) / best[2], 2), flush=True)
    return best[1], best[2]


def cut(y, sr, tail):
    return y[: len(y) - int((V.TAIL - tail) * sr)]


zeros = [gen("영.", "영") for _ in range(4)]
for n, pre, ref, k in ((6, "그리고, 내 차례.", "그리고 내 차례", 4), (47, "나는, 손을 얹었다.", "나는 손을 얹었다", 5)):
    p, sr = gen(pre, ref)
    out = [cut(p, sr, 0.22)] + [cut(zeros[i % 4][0] * (0.95 - 0.02 * i), sr, 0.02) for i in range(k - 1)] + [zeros[(k - 1) % 4][0]]
    y = np.concatenate(out); sf.write("%s/line_%02d.wav" % (sys.argv[2], n), y, sr)
    print(n, round(len(y) / sr, 2), R.hear(y, sr))

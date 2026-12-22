# -*- coding: utf-8 -*-
"""26편 채이 목소리(내레이션 + 대사)를 18살쯤으로 다시 녹음.
밝은 여자 목소리(sid 1)를 조금 천천히 만든 뒤 재표본화로 음높이와 울림을 함께 YOUNG 배 올림 (잡음 없이 어려짐).
줄마다 먼저 녹음의 길이에 맞는 빠르기를 골라, 말 속도와 장면 시간은 그대로 둔다.
usage: python voice26_young.py <model_dir> <old_dir> <out_dir> [lines comma]"""
import json
import os
import sys

import numpy as np
import sherpa_onnx
import soundfile as sf

import revoice2 as R
import tts as T
from story import LINES
from voice26 import FADE, SAY, TAIL, shape  # noqa: F401

SID, YOUNG = 1, float(os.environ.get("YOUNG", "1.06"))


def up(x, r):
    """x 를 r 배 빨리 되감기 (창 씌운 sinc 보간): 음높이와 울림이 r 배, 길이는 1/r."""
    n = int(len(x) / r)
    t = np.arange(n) * r
    k = np.floor(t).astype(int)
    y = np.zeros(n)
    p = np.pad(x.astype(np.float64), 32)
    fc = 1.0 / r
    for j in range(-15, 17):
        d = t - (k + j)
        y += p[np.clip(k + j + 32, 0, len(p) - 1)] * fc * np.sinc(fc * d) * np.cos(np.pi * d / 34) ** 2
    return y.astype(np.float32)


def main():
    model, old, out = sys.argv[1:4]
    todo = [int(k) for k in sys.argv[4].split(",")] if len(sys.argv) > 4 else [i for i, ln in enumerate(LINES, 1) if ln["spk"] in ("narr", "chae")]
    os.makedirs(out, exist_ok=True)
    eng = T.make_tts(model)
    rep = {}
    for i in todo:
        ln = LINES[i - 1]
        text = SAY.get(i, ln["tts"]).replace("!", "")
        want = sf.info(os.path.join(old, "line_%02d.wav" % i)).duration
        g = sherpa_onnx.GenerationConfig()
        g.sid, g.num_steps, g.extra = SID, 24, {"lang": "ko"}
        sp, best = 1.08, None
        for k in range(int(os.environ.get("TRIES", "12"))):
            g.speed = sp / YOUNG
            a = eng.generate(text, g)
            y = shape(up(np.asarray(a.samples, dtype=np.float32), YOUNG), a.sample_rate)
            sr, d = a.sample_rate, len(y) / a.sample_rate
            sc = R.score(y, sr, ln["tts"]) - 0.25 * max(0.0, abs(d - want) - 0.08)
            z = len(y) - int((TAIL + 0.10) * sr)
            sc -= 0.6 * max(0.0, float(np.sqrt(np.mean(y[z:z + int(0.09 * sr)] ** 2))) - 0.04)
            if best is None or sc > best[0]:
                best = (sc, y, sr, sp)
            if sc >= 0.975:
                break
            sp = float(np.clip(sp * (1 + 0.8 * ((d - 0.45) / (want - 0.45) - 1)), 0.95, 1.18))
        sc, y, sr, sp = best
        sf.write(os.path.join(out, "line_%02d.wav" % i), y, sr)
        rep[i] = dict(score=round(sc, 3), dur=round(len(y) / sr, 2), old=round(want, 2), speed=round(sp, 2), heard=R.hear(y, sr))
        print(i, rep[i], flush=True)
    json.dump(rep, open(os.path.join(out, "young%s.json" % os.environ.get("PART", "")), "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()

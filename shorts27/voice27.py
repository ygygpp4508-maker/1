# -*- coding: utf-8 -*-
"""27편 녹음: Supertonic 3 (OpenRAIL-M, 상업 이용 가능), 말 빠르기 1.1배.
어린 인물은 조금 느리게 만든 뒤 음높이와 울림을 함께 올려(up) 나이를 맞춘다. 최종 말 빠르기는 1.1배 그대로.
줄마다 여러 번 만들어 받아쓰기(자모) 점수가 가장 높은 것을 고른다. 읽기 문장엔 느낌표 없음(자막은 그대로).
usage: python voice27.py <model_dir> <out_dir> [lines comma]   (환경변수 TRIES, PART)"""
import json
import os
import sys

import numpy as np
import sherpa_onnx
import soundfile as sf

import revoice2 as R
import tts as T
from story import LINES

# 목소리 번호(5~9 남자, 0~4 여자), 어려지는 배율
CAST = {"narr": (6, 1.07), "doha": (6, 1.07), "dad": (8, 1.0), "hanui": (3, 1.08), "friend": (7, 1.05), "bom": (1, 1.16)}
SPEED, TAIL, FADE = 1.1, 0.35, 0.18
SAY = {          # 읽기 전용 문장 후보 (씹히는 줄 고칠 때 번갈아 써 봄, 자막은 그대로)
    4: ["나는 도하. 오늘 아침까지만 해도, 열세 살이었다.", "나는, 도하, 오늘 아침까지만 해도, 열세 살이었다."],
    20: ["안 돼. 안 돼. 에, 에, 에취.", "안 돼, 안 돼. 에. 에. 에취."],
    23: ["서른여덟 살. 스물다섯 번이나, 재, 채기를, 한 거였다.", "서른여덟 살. 스물다섯 번이나, 재채 기를 한 거였다."],
    44: ["나는, 다시, 열세 살이었다.", "나는 다시, 열, 세 살이었다."],
    46: ["시험도, 이제는, 반가웠다. 숙제는, 아주 조금만.", "시험도 이제는, 반, 가웠다. 숙제는, 아주 조금만."],
}


def up(x, r):
    """x 를 r 배 빨리 되감기 (창 씌운 sinc 보간): 음높이와 울림이 r 배, 길이는 1/r."""
    if r == 1.0:
        return x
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


def shape(x, sr):
    """앞 무음 정리, 말끝 뒤 0.35초 여유와 부드러운 페이드 (말 자체는 자르지 않음)."""
    x = x / (np.abs(x).max() + 1e-6)
    idx = np.where(np.abs(x) > 0.004)[0]
    y = x[max(0, idx[0] - int(0.04 * sr)):idx[-1] + int(0.06 * sr)]
    y = np.concatenate([y, np.zeros(int(TAIL * sr), np.float32)])
    f, a = int(FADE * sr), len(y) - int(TAIL * sr) - int(0.06 * sr)
    y[a:a + f] *= np.cos(np.linspace(0, np.pi / 2, f)) ** 2
    y[a + f:] = 0.0
    return y / (np.abs(y).max() + 1e-6) * 0.9


def main():
    model, out = sys.argv[1], sys.argv[2]
    todo = [int(k) for k in sys.argv[3].split(",")] if len(sys.argv) > 3 else range(1, len(LINES) + 1)
    os.makedirs(out, exist_ok=True)
    eng, rep = T.make_tts(model), {}
    for i in todo:
        ln = LINES[i - 1]
        sid, young = CAST[ln["spk"]]
        g = sherpa_onnx.GenerationConfig()
        g.sid, g.num_steps, g.extra = sid, 24, {"lang": "ko"}
        say, best = SAY.get(i, [ln["tts"]]), None
        for k in range(int(os.environ.get("TRIES", "8"))):
            g.speed = SPEED / young * (1.0, 0.97, 1.0, 0.95)[k % 4]
            a = eng.generate(say[k % len(say)], g)
            sr = a.sample_rate
            y = shape(up(np.asarray(a.samples, dtype=np.float32), young), sr)
            sc = R.score(y, sr, ln["tts"]) - 0.02 * (k % 2)
            z = len(y) - int((TAIL + 0.10) * sr)          # 말끝이 갑자기 끊긴 소리면 점수를 깎음
            sc -= 0.6 * max(0.0, float(np.sqrt(np.mean(y[z:z + int(0.09 * sr)] ** 2))) - 0.04)
            if best is None or sc > best[0]:
                best = (sc, y, sr)
            if sc >= 0.97:
                break
        sc, y, sr = best
        sf.write(os.path.join(out, "line_%02d.wav" % i), y, sr)
        rep[i] = dict(score=round(sc, 3), dur=round(len(y) / sr, 2), heard=R.hear(y, sr))
        print(i, rep[i], flush=True)
    json.dump(rep, open(os.path.join(out, "report%s.json" % os.environ.get("PART", "")), "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()

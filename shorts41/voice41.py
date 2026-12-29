# -*- coding: utf-8 -*-
"""41편 내레이션: Supertonic 3 (OpenRAIL-M, 상업 이용 가능), 말 빠르기 1.1배 (12편부터 규칙).
줄마다 여러 번 만들어 받아쓰기(자모 단위) 점수가 가장 높은 것을 고르고(씹힘 방지), 앞 무음 정리,
말끝 뒤 0.35초 여유 + 부드러운 페이드 (뒤를 잘라 맞추지 않음). 읽기 문장엔 느낌표 없음 (자막은 그대로).
usage: python voice41.py <model_dir> <out_dir> [lines comma]"""
import json, os, sys
import numpy as np, soundfile as sf, sherpa_onnx
from story import LINES
import tts as T
import revoice2 as R

T.VOICE.update({"narr": int(os.environ.get("NARR", "0")), "hs": int(os.environ.get("NARR", "0")), "dr": 8, "mj": 9, "vl": 2, "hk": 3})
UP = {"hk": 1.16, "mj": 0.95}          # 일곱 살 한설, 시장
SPEEDF = {}
SPEED = 1.1
TAIL, FADE = 0.35, 0.18
SAY = {
    4: "요즘은, 자고 일어나면. 발이, 꽁꽁 언다.",
    5: "그날도, 잠옷 바람으로. 발을, 녹이고 있었다.",
    7: "지난밤, 박물관에서. 마을의 보물, 유리 새가 깨졌다.",
    8: "금빛 심장을 품고. 해가 뜨면, 노래하는, 새다.",
    18: "그, 그럼. 이 발자국은요?",
    19: "발자국은, 누가, 닦다 만 것처럼. 반만, 남아 있었다.",
    20: "아저씨 발보다, 훨씬 작은. 토끼 모양이었다.",
    30: "내 잠옷에는. 별 단추가, 하나, 모자랐다.",
    31: "범인은, 바로. 나였다.",
    32: "탐정님은, 밤마다. 자면서, 걸어 다니세요.",
    36: "그때, 꼬마 하나가. 내 앞을, 막아섰죠.",
    39: "이번에는. 제, 차례예요.",
    41: "유리 새를 깬 사람은. 저예요.",
    42: "잘됐군. 그럼, 사건 끝.",
    48: "창문으로. 첫 햇살이, 들어왔다.",
    51: "진짜, 범인은. 그렇게, 잡혔다.",
    54: "탐정님. 어젯밤엔, 눈사람을, 만들고 가셨어요.",
}          # 읽기 전용 문장 (씹히는 줄 고칠 때, 자막은 그대로)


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


def shape(x, sr):
    x = x / (np.abs(x).max() + 1e-6)
    idx = np.where(np.abs(x) > 0.004)[0]
    s0 = max(0, idx[0] - int(0.04 * sr))
    end = idx[-1] + int(0.06 * sr)
    y = x[s0:end]
    y = np.concatenate([y, np.zeros(int(TAIL * sr), np.float32)])
    f = int(FADE * sr)
    tailstart = len(y) - int(TAIL * sr) - int(0.06 * sr)
    w = np.ones(len(y), np.float32)
    w[tailstart:tailstart + f] = np.cos(np.linspace(0, np.pi / 2, f)) ** 2
    w[tailstart + f:] = 0.0
    # 페이드는 마지막 소리 뒤 아주 작은 잔향에만 걸리도록 (말 자체는 건드리지 않음)
    y[tailstart:] *= w[tailstart:]
    return y / (np.abs(y).max() + 1e-6) * 0.9


def main():
    model, out = sys.argv[1], sys.argv[2]
    todo = [int(k) for k in sys.argv[3].split(",")] if len(sys.argv) > 3 else list(range(1, len(LINES) + 1))
    os.makedirs(out, exist_ok=True)
    eng = T.make_tts(model)
    rep = {}
    for i in todo:
        ln = LINES[i - 1]          # 줄 번호는 1부터
        text = SAY.get(i, ln["tts"]).replace("!", "").replace("CCTV", "씨씨티비")
        g = sherpa_onnx.GenerationConfig()
        g.sid = T.VOICE[ln["spk"]]; g.num_steps = 24; g.extra = {"lang": "ko"}
        best = None
        for k in range(int(os.environ.get("TRIES", "10"))):
            g.speed = SPEED * SPEEDF.get(ln["spk"], 1.0) * (1.0, 0.97, 1.0, 0.95)[k % 4] / UP.get(ln["spk"], 1.0)
            a = eng.generate(text, g)
            x = np.asarray(a.samples, dtype=np.float32); sr = a.sample_rate
            if ln["spk"] in UP:
                x = up(x, UP[ln["spk"]])
            y = shape(x, sr)
            sc = R.score(y, sr, ln["tts"]) - 0.02 * (k % 4 in (1, 3))
            z = len(y) - int((TAIL + 0.10) * sr)          # 말끝이 갑자기 끊긴 소리면 점수를 깎음
            sc -= 0.6 * max(0.0, float(np.sqrt(np.mean(y[z:z + int(0.09 * sr)] ** 2))) - 0.04)
            if best is None or sc > best[0]:
                best = (sc, y, sr)
            if best[0] >= 0.97:
                break
        sc, y, sr = best
        sf.write(os.path.join(out, "line_%02d.wav" % i), y, sr)
        rep[i] = dict(score=round(sc, 3), dur=round(len(y) / sr, 2), heard=R.hear(y, sr))
        print(i, "%.3f" % sc, rep[i]["dur"], rep[i]["heard"], flush=True)
    p = os.path.join(out, "report%s.json" % os.environ.get("PART", ""))
    old = json.load(open(p)) if os.path.exists(p) else {}
    old.update({str(k): v for k, v in rep.items()})
    json.dump(old, open(p, "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()

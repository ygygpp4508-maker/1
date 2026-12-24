# -*- coding: utf-8 -*-
"""19편 내레이션: Supertonic 3 (OpenRAIL-M, 상업 이용 가능), 말 빠르기 1.1배 (12편부터 규칙).
줄마다 여러 번 만들어 받아쓰기(자모 단위) 점수가 가장 높은 것을 고르고(씹힘 방지), 앞 무음 정리,
말끝 뒤 0.35초 여유 + 부드러운 페이드 (뒤를 잘라 맞추지 않음). 읽기 문장엔 느낌표 없음 (자막은 그대로).
usage: python voice15.py <model_dir> <out_dir> [lines comma]"""
import json, os, sys
import numpy as np, soundfile as sf, sherpa_onnx
from story import LINES
import tts as T
import revoice2 as R

T.VOICE.update({"narr": 7, "siu": 7, "leon": 5, "mia": 2, "bor": 8, "master": 9})
SPEEDF = {"master": 0.9, "bor": 0.97}
SPEED = 1.1
TAIL, FADE = 0.35, 0.18
SAY = {          # 읽기 전용 문장 (씹히는 줄 고칠 때, 자막은 그대로)
    1: "그리고 나는, 구백 구십구 번, 죽었다.",
    7: "일 층, 세 번째 돌을 밟으면, 창이 솟는다. 열두 번 찔리고, 외웠다.",
    9: "그렇게 구백 구십구 번, 나는 탑 전체를, 머릿속에 그렸다.",
    11: "레온의 길드가, 강철 골렘에게, 갇힌 거다.",
    16: "정확히 삼 초 뒤, 바닥에서, 불기둥이 치솟았다.",
    19: "골렘의 약점은, 등 뒤 푸른 돌. 주먹을 내려친 뒤, 딱 이 초만 열린다.",
    21: "레온의 검이, 푸른 돌을 깨뜨렸다. 골렘이, 무너졌다.",
    27: "구백 구십구. 딱 한 번이, 모자랐다.",
}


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
    todo = [int(k) for k in sys.argv[3].split(",")] if len(sys.argv) > 3 else list(range(len(LINES)))
    os.makedirs(out, exist_ok=True)
    eng = T.make_tts(model)
    rep = {}
    for i in todo:
        ln = LINES[i]
        text = SAY.get(i, ln["tts"]).replace("!", "").replace("CCTV", "씨씨티비")
        g = sherpa_onnx.GenerationConfig()
        g.sid = T.VOICE[ln["spk"]]; g.num_steps = 24; g.extra = {"lang": "ko"}
        best = None
        for k in range(int(os.environ.get("TRIES", "10"))):
            g.speed = SPEED * SPEEDF.get(ln["spk"], 1.0) * (1.0, 0.97, 1.0, 0.95)[k % 4]
            a = eng.generate(text, g)
            x = np.asarray(a.samples, dtype=np.float32); sr = a.sample_rate
            y = shape(x, sr)
            sc = R.score(y, sr, ln["tts"].replace("CCTV", "씨씨티비")) - 0.02 * (k % 4 in (1, 3))
            if best is None or sc > best[0]:
                best = (sc, y, sr)
            if best[0] >= 0.97:
                break
        sc, y, sr = best
        sf.write(os.path.join(out, "line_%02d.wav" % i), y, sr)
        rep[i] = dict(score=round(sc, 3), dur=round(len(y) / sr, 2), heard=R.hear(y, sr))
        print(i, "%.3f" % sc, rep[i]["dur"], rep[i]["heard"], flush=True)
    p = os.path.join(out, "report.json")
    old = json.load(open(p)) if os.path.exists(p) else {}
    old.update({str(k): v for k, v in rep.items()})
    json.dump(old, open(p, "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()

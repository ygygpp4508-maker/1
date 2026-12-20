# -*- coding: utf-8 -*-
"""16편 내레이션: Supertonic 3 (OpenRAIL-M, 상업 이용 가능), 말 빠르기 1.1배 (12편부터 규칙).
줄마다 여러 번 만들어 받아쓰기(자모 단위) 점수가 가장 높은 것을 고르고(씹힘 방지), 앞 무음 정리,
말끝 뒤 0.35초 여유 + 부드러운 페이드 (뒤를 잘라 맞추지 않음). 읽기 문장엔 느낌표 없음 (자막은 그대로).
usage: python voice15.py <model_dir> <out_dir> [lines comma]"""
import json, os, sys
import numpy as np, soundfile as sf, sherpa_onnx
from story import LINES
import tts as T
import revoice2 as R

T.VOICE.update({"narr": 7, "cat": 7, "danbi": 2, "ducheol": 8, "yahon": 9, "guard": 5})
SPEEDF = {"cat": 0.96, "ducheol": 0.96, "yahon": 0.9, "danbi": 1.0}
SPEED = 1.1
TAIL, FADE = 0.35, 0.18
SAY = {1: "백 년 전엔, 마왕을 봉인한 검사, 천휘였다.",
       17: "내 검이... 내 검이, 전부, 부러져?",
       22: "단비야. 벽에 걸린, 네 검을 들어라.",
       23: "호떠가. 너, 말을 해?",
       24: "설명은 나중에. 왼발, 반 걸음. 숨을, 내쉬며. 아래에서, 위로.",
       27: "저, 저 부지깽이가, 방패를, 베었어?",
       31: "호떠가.",
       32: "저주받은, 이 몸으로는, 검 한 자루조차, 들 수 없었다.",
       36: "달을 가르는 검. 하늘 끝까지, 한 번에, 베어 올려라.",
       40: "은빛, 초승달이, 하늘로 솟구쳐, 마왕을, 봉인석 속으로, 다시 가뒀다.",
       43: "호떠가. 아니, 천휘 님. 이제, 가는 거야?",
       45: "가긴, 어딜 가. 나는 호떡이다. 이 대장간의 고양이."}   # 읽기 전용 문장 (씹히는 줄 고칠 때)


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
        text = SAY.get(i, ln["tts"]).replace("!", "").replace("NPC", "엔피씨")
        g = sherpa_onnx.GenerationConfig()
        g.sid = T.VOICE[ln["spk"]]; g.num_steps = 24; g.extra = {"lang": "ko"}
        best = None
        for k in range(int(os.environ.get("TRIES", "10"))):
            g.speed = SPEED * SPEEDF.get(ln["spk"], 1.0) * (1.0, 0.97, 1.0, 0.95)[k % 4]
            a = eng.generate(text, g)
            x = np.asarray(a.samples, dtype=np.float32); sr = a.sample_rate
            y = shape(x, sr)
            sc = R.score(y, sr, ln["tts"].replace("NPC", "엔피씨")) - 0.02 * (k % 4 in (1, 3))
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

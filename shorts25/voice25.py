# -*- coding: utf-8 -*-
"""25편 내레이션: Supertonic 3 (OpenRAIL-M, 상업 이용 가능), 말 빠르기 1.1배 (12편부터 규칙).
줄마다 여러 번 만들어 받아쓰기(자모 단위) 점수가 가장 높은 것을 고르고(씹힘 방지), 앞 무음 정리,
말끝 뒤 0.35초 여유 + 부드러운 페이드 (뒤를 잘라 맞추지 않음). 읽기 문장엔 느낌표 없음 (자막은 그대로).
usage: python voice25.py <model_dir> <out_dir> [lines comma]"""
import json, os, sys
import numpy as np, soundfile as sf, sherpa_onnx
from story import LINES
import tts as T
import revoice2 as R

T.VOICE.update({"narr": 5, "eun": 5, "soi": 2, "mayor": 9, "kid": 3})
PITCH = {"kid": 1.16}      # 꼬마: 음높이만 올림 (길이는 그대로)
SPEEDF = {}
SPEED = 1.1
TAIL, FADE = 0.35, 0.18
SAY = {          # 읽기 전용 문장 (씹히는 줄 고칠 때, 자막은 그대로)
    3: "나는 신문 배달부, 은찬. 일주일 전부터, 내일 신문이 하루 먼저 온다.",
    5: "소나기가 온다던 날에는, 나만 우산을 썼다.",
    11: "저녁 여섯 시. 축제, 광장의, 시계탑이, 무너진다고?",
    14: "그러자 신문 글자가, 스르륵, 바뀌었다.",
    18: "하하하. 저, 시계탑은, 백 년 동안, 끄떡없었단다.",
    27: "다섯 시 정각. 철, 퍽.",
    35: "찰칵. 소이가, 찍은 내 모습은, 신문 속 그 사진이었다.",
    30: "그때, 시계탑 꼭대기에서, 우는 소리가 들렸다.",
    43: "그제야, 알았다. 신문을 보낸 건, 전부, 나였다.",
    46: "나는 단추를 눌렀다. 오늘의 마지막 배달. 받는 사람은, 어제에, 나.",
    37: "눈을 떠 보니, 시계탑 밑, 지하 인쇄소였다.",
}


def pitch(x, sr, r):
    import subprocess
    p = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-", "-af",
                        "asetrate=%d,aresample=%d,atempo=%.4f" % (int(sr * r), sr, 1 / r), "-f", "f32le", "-"],
                       input=np.asarray(x, np.float32).tobytes(), capture_output=True, check=True)
    return np.frombuffer(p.stdout, np.float32).copy()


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
            g.speed = SPEED * SPEEDF.get(ln["spk"], 1.0) * (1.0, 0.97, 1.0, 0.95)[k % 4]
            a = eng.generate(text, g)
            x = np.asarray(a.samples, dtype=np.float32); sr = a.sample_rate
            if ln["spk"] in PITCH:
                x = pitch(x, sr, PITCH[ln["spk"]])
            y = shape(x, sr)
            sc = R.score(y, sr, ln["tts"].replace("CCTV", "씨씨티비")) - 0.02 * (k % 4 in (1, 3))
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

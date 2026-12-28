# -*- coding: utf-8 -*-
"""씹힌 낱말 고치기: 낱말이 받아쓰기에 그대로 들릴 때까지 다시 만들고, 다음 줄 시작 전까지 들어가는 것만 씀 (장면 시각은 t0.json 에 고정).
usage: python fixword.py <model> <old_dir> <out_dir> <줄> <시도>   (줄마다 문장 후보와 꼭 들려야 할 낱말은 WANT)"""
import json, re, sys, os
import numpy as np, soundfile as sf, sherpa_onnx
import tts as T, revoice2 as R, voice40 as V
from story import LINES
DD = "딸(깍|깎|깍)"
WANT = {
    4: (["그런데 금고는, 텅 비어 있었다. 그리고, 콰앙.", "그런데 금고는, 텅 비어 있었다. 그리고. 쾅.", "그런데 금고는, 텅 비어 있었다. 그리고 쾅."], ["그리고(쾅|꽝|콰앙|콰)", "텅비어있었다"]),
    11: (["덩치가 돌리면, 쌍둥이가 끌어내고. 딸깍.", "덩치가 돌리면, 쌍둥이가 끌어내고, 딸깍.", "덩치가 돌리면, 쌍둥이가 끌어내고. 딸깍"], [DD, "쌍둥이가끌어내고"]),
    12: (["쌍둥이가 돌리면. 콧수염이 끌어냈다. 딸깍.", "쌍둥이가 돌리면, 콧수염이 끌어냈다, 딸깍.", "쌍둥이가 돌리면, 콧수염이 끌어냈다. 딸깍"], [DD, "쌍둥이가돌리면", "콧수염이끌어냈다"]),
    15: (["백 번째 도둑. 막내, 콩이.", "백 번째, 도둑. 막내, 콩이.", "백번째 도둑, 막내 콩이."], ["백번째도둑막내콩이"]),
    18: (["새벽이 되자. 모두, 지쳐서 쓰러졌다.", "새벽이 되자, 모두 지쳐서, 쓰러졌다.", "새벽이 되자. 모두 지쳐서 쓰러졌다."], ["새벽이되자모두지쳐서쓰러졌다"]),
    47: (["그때였다. 딸깍.", "그때였다, 딸깍.", "그때였다. 딸깍"], [DD, "그때였다"]),
    48: (["늦어서 죄송해요. 찐빵, 배깨를, 사느라고요.", "늦어서 죄송해요. 찐빵. 백 깨를 사느라고요.", "늦어서 죄송해요. 찐빵을, 백 개. 사느라고요."], ["찐빵(을|)백개를?사느라(고|구)요", "늦어서죄송해요"]),
    50: (["도둑, 아흔 여덟 명이. 찐빵을 물고, 엉엉 울었다.", "도둑 아흔여덟 명이, 찐빵을 물고. 엉엉 울었다.", "도둑들 아흔 여덟 명이. 찐빵을 물고, 엉엉 울었다."], ["아흔여덟명이찐빵을물고엉엉울었다", "도둑"]),
    57: (["자물쇠를 따려다가. 그냥, 밀어 봤다.", "자물쇠를 따려다가. 그냥, 밀어봤다."], ["자물쇠를따려다가그냥(밀어|미러)봤다"]),
}
model, old, out, i, tries = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
os.makedirs(out, exist_ok=True)
pin = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "t0.json")))
ln = LINES[i - 1]
room = (pin[i][0] if i < len(pin) else 165.0) - pin[i - 1][0] - 0.02
eng = T.make_tts(model); best = None
texts, need = WANT[i]
for k in range(tries):
    g = sherpa_onnx.GenerationConfig(); g.sid = T.VOICE[ln["spk"]]; g.num_steps = 24; g.extra = {"lang": "ko"}
    r = V.UP.get(ln["spk"], 1.0); g.speed = V.SPEED * (1.0, 0.98, 1.02)[k % 3] / r
    a = eng.generate(texts[k % len(texts)], g); x = np.asarray(a.samples, dtype=np.float32)
    if ln["spk"] in V.UP:
        x = V.up(x, r)
    y = V.shape(x, a.sample_rate); d = len(y) / a.sample_rate
    h = R.hear(y, a.sample_rate); hh = T._hangul(h)
    ok = sum(bool(re.search(n, hh)) for n in need); sc = ok / len(need) * 2 + R.score(y, a.sample_rate, ln["tts"]) - (5 if d > room else 0)
    if best is None or sc > best[0]:
        best = (sc, y, a.sample_rate, h, round(d, 2), texts[k % len(texts)], ok == len(need))
    if best[-1] and best[0] > 2.93:
        break
sf.write(os.path.join(out, "line_%02d.wav" % i), best[1], best[2])
print(i, "통과" if best[-1] else "못함", round(best[0], 3), best[4], "자리", round(room, 2), "|", best[3], "|", best[5], flush=True)

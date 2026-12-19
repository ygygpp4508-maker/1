import sys, re, json, numpy as np, soundfile as sf, sherpa_onnx
sys.path.insert(0, '/home/user/repo/shorts7')
import tts
from story import LINES
T = tts.make_tts('/tmp/tts/sherpa-onnx-supertonic-3-tts-int8-2026-05-11')
REQ = {3: [], 10: [], 16: [["긁어", "글거", "긁", "그러"], ["쓴"]], 22: [["뒤집자", "집자", "뒤집 자"]], 25: [["님이", "니미", "님 이"]],
       35: [], 40: [["항아리"]], 42: []}
ALT = {25: ["하지만 광장에서, 시계지기 님이 우리를 막아섰다."], 22: ["숙제 시간 끝! 다시, 뒤집자!"], 16: ["오래전 누군가, 손톱으로, 긁어 쓴 글씨였다."]}
def tx(x, sr):
    y = np.concatenate([np.zeros(sr//4, np.float32), x, np.zeros(sr//2, np.float32)])
    s = tts._ASR[0].create_stream(); s.accept_waveform(sr, y); tts._ASR[0].decode_stream(s); return s.result.text
def cut_filler(x, sr):
    # 끝에 붙인 "음." 앞의 조용한 틈(>=90ms)을 찾아 거기서 자름
    e = np.abs(x); w = int(0.01 * sr)
    env = np.convolve(e, np.ones(w) / w, 'same')
    quiet = env < 0.01 * env.max()
    n = len(x); best = None; k = n - 1
    run = 0
    for j in range(n - 1, int(n * 0.5), -1):
        if quiet[j]:
            run += 1
        else:
            if run >= int(0.09 * sr):
                best = j + 1; break
            run = 0
    if best is None:
        return None
    y = x[:best + int(0.12 * sr)]
    return y
def ok(t, text, req):
    h = re.sub(r'[^가-힣]', '', text); th = re.sub(r'[^가-힣]', '', t)
    endok = th.endswith(h[-1]) or th.endswith(h[-2:])
    t2 = t.replace(' ', '')
    return endok and all(any(k.replace(' ', '') in t2 for k in g) for g in req)
for i in [int(a) for a in sys.argv[1:]]:
    L = LINES[i]; best = None
    for sp in (1.5, 1.4):
        for base in [L['tts']] + ALT.get(i, []):
            for filler in (" 음.", " 네.", ""):
                g = sherpa_onnx.GenerationConfig(); g.sid = tts.VOICE[L['spk']]; g.num_steps = 12; g.extra = {"lang": "ko"}
                g.speed = sp * tts.SPEED.get(L['spk'], 1.0)
                for a in range(3):
                    r = T.generate(base + filler, g); sr = r.sample_rate
                    x = np.asarray(r.samples, np.float32); x = x / (np.abs(x).max() + 1e-6)
                    idx = np.where(np.abs(x) > 0.006)[0]; x = x[max(0, idx[0] - 1600): idx[-1] + int(0.1 * sr)]
                    if filler:
                        y = cut_filler(x, sr)
                        if y is None: continue
                        x = y
                    sc = tts.asr_score(x, sr, L['tts']); t = tx(x, sr)
                    key = (ok(t, L['tts'], REQ[i]), sc)
                    if best is None or key > best[0]:
                        best = (key, x, sr, t, filler, sp)
                    if key[0] and sc >= 0.9: break
                if best and best[0][0] and best[0][1] >= 0.9: break
            if best and best[0][0] and best[0][1] >= 0.9: break
        if best and best[0][0] and best[0][1] >= 0.9: break
    x = best[1] / (np.abs(best[1]).max() + 1e-6) * 0.9
    sf.write('/tmp/vo7c/line_%02d.wav' % i, x, best[2])
    print(i, best[0], repr(best[4]), best[5], round(len(x) / best[2], 2), best[3], flush=True)

import sys, re, numpy as np, soundfile as sf, sherpa_onnx
sys.path.insert(0, '/home/user/repo/shorts7'); sys.path.insert(0, '/tmp')
import tts
from story import LINES
exec(open('/tmp/regen5.py').read().split("for i in [int(a)")[0].split("T = tts.make_tts")[0])
T = tts.make_tts('/tmp/tts/sherpa-onnx-supertonic-3-tts-int8-2026-05-11')
src = open('/tmp/regen5.py').read()
exec(src[src.index('def tx'):src.index('for i in [int(a)')])
L = LINES[22]; best = None
for sp in (1.4, 1.3, 1.5):
    for base in ["숙제 시간 끝! 다시 뒤집자!", "숙제 시간 끝! 다시 뒤집자아!", "숙제 시간 끝! 다시, 뒤집짜!"]:
        for filler in ("  하하하.", "  좋아.", "  자, 간다."):
            g = sherpa_onnx.GenerationConfig(); g.sid = tts.VOICE['giant']; g.num_steps = 12; g.extra = {"lang": "ko"}
            g.speed = sp * tts.SPEED['giant']
            for a in range(2):
                r = T.generate(base + filler, g); sr = r.sample_rate
                x = np.asarray(r.samples, np.float32); x = x / (np.abs(x).max() + 1e-6)
                idx = np.where(np.abs(x) > 0.006)[0]; x = x[max(0, idx[0] - 1600): idx[-1] + int(0.1 * sr)]
                y = cut_filler(x, sr)
                if y is None: continue
                tts.asr_score(y, sr, "a"); t = tx(y, sr); t2 = t.replace(' ', '')
                good = ('뒤집자' in t2 or '뒤집짜' in t2 or '집자' in t2) and not any(w in t2 for w in ('하하', '좋아', '간다'))
                sc = tts.asr_score(y, sr, L['tts'])
                if best is None or (good, sc) > best[0]:
                    best = ((good, sc), y, sr, t)
                if good and sc > 0.9: break
            if best and best[0][0] and best[0][1] > 0.9: break
        if best and best[0][0] and best[0][1] > 0.9: break
    if best and best[0][0] and best[0][1] > 0.9: break
print(best[0], best[3], len(best[1]) / best[2])
if best[0][0]:
    sf.write('/tmp/vo7c/line_22.wav', best[1] / (np.abs(best[1]).max() + 1e-6) * 0.9, best[2])

import sys, re, numpy as np, soundfile as sf, sherpa_onnx
sys.path.insert(0, '/home/user/repo/shorts7'); sys.path.insert(0, '/tmp')
import tts
from tail import tailr
src = open('/tmp/regen5.py').read()
T = tts.make_tts('/tmp/tts/sherpa-onnx-supertonic-3-tts-int8-2026-05-11')
exec(src[src.index('def tx'):src.index('for i in [int(a)')])
ref = "이 녀석들을 금고에 가둬라!"; best = None
for sp in (1.3, 1.2, 1.4):
    for base in ["이 녀석들을 금고에 가둬라.", "이 녀석들을, 금고에 가두어라.", "이 녀석들을 금고에 가둬라!", "이녀석들을 금고에, 가둬라."]:
        for filler in (" 음.", ""):
            g = sherpa_onnx.GenerationConfig(); g.sid = tts.VOICE['keeper']; g.num_steps = 12; g.extra = {"lang": "ko"}
            g.speed = sp * tts.SPEED['keeper']
            for a in range(2):
                r = T.generate(base + filler, g); sr = r.sample_rate
                x = np.asarray(r.samples, np.float32); x = x / (np.abs(x).max() + 1e-6)
                idx = np.where(np.abs(x) > 0.006)[0]; x = x[max(0, idx[0] - 1600): idx[-1] + int(0.15 * sr)]
                if filler:
                    y = cut_filler(x, sr)
                    if y is None: continue
                    x = y
                sc = tts.asr_score(x, sr, ref); ta, tb = tailr(x, sr); t = tx(x, sr); t2 = t.replace(' ', '')
                good = any(k in t2 for k in ('가둬라', '가두어라', '가뒤라', '가뒈라')) and not any(k in t2 for k in ('어서', '음'))
                sc = tts.asr_score(x, sr, ref)
                good = good and re.sub(r"[^가-힣]", "", t).endswith("라")
                key = (good, ta < 0.09 and tb < 0.2, sc)
                if best is None or key > best[0]: best = (key, x, sr, t, base + filler, sp)
            if best[0][0] and best[0][1] and best[0][2] >= 0.85: break
        if best[0][0] and best[0][1] and best[0][2] >= 0.85: break
    if best[0][0] and best[0][1] and best[0][2] >= 0.85: break
x = best[1] / (np.abs(best[1]).max() + 1e-6) * 0.9; sr = best[2]
f = int(0.03 * sr); x[-f:] *= np.cos(np.linspace(0, np.pi / 2, f)) ** 2
sf.write('/tmp/vo7d/line_29.wav', x, sr)
print(best[0], best[3], best[4], best[5], len(x) / sr)

import sys, re, numpy as np, soundfile as sf, sherpa_onnx
sys.path.insert(0, '/home/user/repo/shorts7'); sys.path.insert(0, '/tmp')
import tts
from story import LINES
from tail import tailr
src = open('/tmp/regen5.py').read()
T = tts.make_tts('/tmp/tts/sherpa-onnx-supertonic-3-tts-int8-2026-05-11')
exec(src[src.index('def tx'):src.index('for i in [int(a)')])
REQ = {16: [["긁어", "글거", "긁", "그러"], ["쓴"]], 22: [["뒤집자", "집자", "뒤집 자", "뒤집짜"]], 40: [["항아리"]]}
def variants(t):
    v = [t]
    core = t.rstrip('!?.')
    end = t[-1] if t[-1] in '!?.' else ''
    v.append(core + ('?' if end == '?' else '.'))
    v.append(re.sub(r'[,.!]', ' ', core).strip() + ('?' if end == '?' else '.'))
    return list(dict.fromkeys(v))
for i in [int(a) for a in sys.argv[1:]]:
    L = LINES[i]; best = None
    for sp in (1.4, 1.3):
        for base in variants(L['tts']):
            for filler in (" 음.", " 네.", ""):
                g = sherpa_onnx.GenerationConfig(); g.sid = tts.VOICE[L['spk']]; g.num_steps = 12; g.extra = {"lang": "ko"}
                g.speed = sp * tts.SPEED.get(L['spk'], 1.0)
                for a in range(2):
                    r = T.generate(base + filler, g); sr = r.sample_rate
                    x = np.asarray(r.samples, np.float32); x = x / (np.abs(x).max() + 1e-6)
                    idx = np.where(np.abs(x) > 0.006)[0]; x = x[max(0, idx[0] - 1600): idx[-1] + int(0.15 * sr)]
                    if filler:
                        y = cut_filler(x, sr)
                        if y is None: continue
                        x = y
                    ta, tb = tailr(x, sr)
                    sc = tts.asr_score(x, sr, L['tts']); t = tx(x, sr)
                    smooth = ta < 0.09 and tb < 0.2
                    key = (ok(t, L['tts'], REQ.get(i, [])), smooth, sc)
                    if best is None or key > best[0]:
                        best = (key, x, sr, t, base + filler, sp, ta, tb)
                    if key[0] and smooth and sc >= 0.9: break
                if best[0][0] and best[0][1] and best[0][2] >= 0.9: break
            if best[0][0] and best[0][1] and best[0][2] >= 0.9: break
        if best[0][0] and best[0][1] and best[0][2] >= 0.9: break
    x = best[1] / (np.abs(best[1]).max() + 1e-6) * 0.9; sr = best[2]
    f = int(0.03 * sr); x[-f:] *= np.cos(np.linspace(0, np.pi / 2, f)) ** 2
    sf.write('/tmp/vo7d/line_%02d.wav' % i, x, sr)
    print(i, best[0], repr(best[4]), best[5], round(len(x) / sr, 2), round(best[6], 2), round(best[7], 2), best[3], flush=True)

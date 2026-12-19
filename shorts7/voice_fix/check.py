import sys, re, json, numpy as np, soundfile as sf
sys.path.insert(0, '/home/user/repo/shorts7')
import tts
from story import LINES
def tx(f):
    x, sr = sf.read(f, dtype='float32'); x = np.concatenate([np.zeros(sr//4, np.float32), x, np.zeros(sr//2, np.float32)])
    tts.asr_score(x, sr, 'a'); s = tts._ASR[0].create_stream(); s.accept_waveform(sr, x); tts._ASR[0].decode_stream(s); return s.result.text
res = {}
for i, L in enumerate(LINES):
    h = re.sub(r'[^가-힣]', '', L['tts'])
    out = {}
    for tag, f in (('new', '/tmp/vo7c/line_%02d.wav' % i), ('old', '/tmp/vo7/line_%02d.wav' % i)):
        t = tx(f); th = re.sub(r'[^가-힣]', '', t)
        endok = th.endswith(h[-1]) or th.endswith(h[-2:])
        out[tag] = (round(tts._score(t, L['tts']) if hasattr(tts, '_score') else 0, 2), endok, t)
    res[i] = out
    print(i, 'new', out['new'][1], out['new'][2], '| old', out['old'][1], out['old'][2], flush=True)

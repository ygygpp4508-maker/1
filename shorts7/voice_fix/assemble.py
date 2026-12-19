import json, subprocess, numpy as np, soundfile as sf, sys, os
sys.path.insert(0, '/home/user/repo/shorts7')
from story import LINES
import importlib.util
C = '/home/user/eng/bounce/clips/hourglass_world'
SR = 48000
GAIN = {"whispers": -3.0, "softly": -1.5, "shouting": 2.0, "intense": 1.0}
S = json.load(open(C + '/subs.json')); subs = S['subs']
vo = np.zeros(int(165 * SR), np.float32)
for k, s in enumerate(subs):
    i = s['i']; src = '/tmp/vo7c/line_%02d.wav' % i
    nxt = subs[k + 1]['t0'] if k + 1 < len(subs) else 163.0
    slot = nxt - s['t0'] - 0.1
    x, sr = sf.read(src, dtype='float32')
    d = len(x) / sr
    if d > slot:
        f = d / slot
        tmp = '/tmp/st_%02d.wav' % i
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-filter:a', 'atempo=%.4f' % f, tmp], check=True)
        x, sr = sf.read(tmp, dtype='float32')
        print('stretch', i, round(f, 3))
    if sr != SR:
        n = int(len(x) * SR / sr)
        x = np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x).astype(np.float32)
    g = sum(GAIN.get(t, 0.0) for t in LINES[i]['tag'].split())
    x = x * 10 ** (g / 20)
    a = int(s['t0'] * SR)
    vo[a:a + len(x)] += x[: len(vo) - a]
    s['t1'] = round(s['t0'] + len(x) / SR, 3)
sf.write(C + '/audio/vo.wav', vo, SR, subtype='PCM_16')
json.dump(S, open(C + '/subs.json', 'w'), ensure_ascii=False, indent=1)
print('ok')

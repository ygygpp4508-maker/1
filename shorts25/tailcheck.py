"""말끝 점검: 마지막 말소리에서 끝까지의 감쇠와 여유. usage: python tailcheck.py <voice_dir>"""
import glob, sys
import numpy as np, soundfile as sf
bad = []
for f in sorted(glob.glob(sys.argv[1] + "/line_*.wav")):
    x, sr = sf.read(f); x = x / np.abs(x).max()
    w = int(.01 * sr); r = np.array([np.sqrt(np.mean(x[i:i + w] ** 2)) for i in range(0, len(x) - w, w)])
    last = np.where(r > .03)[0][-1]                       # 말소리의 끝
    room = (len(r) - last) * .01
    drop = r[max(0, last - 8):last + 1].max()             # 끝나기 직전 80ms 최고
    jump = r[last] - r[min(len(r) - 1, last + 1)]          # 갑자기 끊기면 큼
    if room < .3 or jump > .08: bad.append((f[-6:-4], round(room, 2), round(float(jump), 3), round(float(drop), 2)))
print("bad", bad)

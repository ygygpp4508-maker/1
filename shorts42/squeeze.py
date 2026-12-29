"""줄 안쪽의 긴 쉼만 줄임 (말소리와 끝 여유는 건드리지 않음). usage: squeeze.py <in> <out> [max_pause=0.24]"""
import sys, glob, os, numpy as np, soundfile as sf
a, b = sys.argv[1:3]; M = float(sys.argv[3]) if len(sys.argv) > 3 else 0.24
KEEP = {33: 0.5, 29: 0.4, 30: 0.4}
os.makedirs(b, exist_ok=True); t0 = t1 = 0
for f in sorted(glob.glob(a + "/line_*.wav")):
    x, sr = sf.read(f, dtype="float32"); n = int(f[-6:-4]); m = KEEP.get(n, M)
    h = int(0.01 * sr); e = np.array([np.abs(x[i:i + h]).max() for i in range(0, len(x), h)]); q = e < 0.012
    last = np.where(~q)[0][-1]; out = []; i = 0; pos = 0
    while i < last:
        if q[i]:
            j = i
            while q[j]: j += 1
            if (j - i) * 0.01 > m and i > 0:
                k = int(m * sr / 2); c = i * h + k; d = j * h - k; w = int(0.01 * sr)
                seg = x[pos:c].copy(); seg[-w:] *= np.linspace(1, 0, w); out.append(seg); pos = d
                x[d:d + w] *= np.linspace(0, 1, w)
            i = j
        else: i += 1
    out.append(x[pos:]); y = np.concatenate(out); sf.write(b + "/" + os.path.basename(f), y, sr, subtype="PCM_16"); t0 += len(x) / sr; t1 += len(y) / sr
print("합계 %.1f -> %.1f 초" % (t0, t1))

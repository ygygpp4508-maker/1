# -*- coding: utf-8 -*-
"""줄 끝 점검: 끝 0.35초 여유와 마지막 말소리 뒤 잦아듦, 튐 여부. usage: check_ends.py <voice_dir>"""
import glob
import sys

import numpy as np
import soundfile as sf

from story import LINES

bad = 0
for i, p in enumerate(sorted(glob.glob(sys.argv[1] + "/line_[0-9][0-9].wav"))):
    x, sr = sf.read(p, dtype="float32")
    x = x if x.ndim == 1 else x.mean(1)
    n = int(0.01 * sr)
    r = 20 * np.log10(np.sqrt(np.mean(x[: len(x) // n * n].reshape(-1, n) ** 2, 1)) + 1e-7)
    last = np.nonzero(r > r.max() - 35)[0][-1]                    # 마지막 말소리
    slack = (len(r) - 1 - last) * 0.01
    tail = float(np.abs(x[-int(0.02 * sr):]).max())
    drop = float(r[max(0, last - 12): last + 1].max() - r[min(len(r) - 1, last + 6)])
    ok = slack >= 0.25 and tail < 0.003
    bad += not ok
    bang = "!" in LINES[i].get("cap", LINES[i]["tts"])
    if not ok or bang:
        print("%02d %s slack %.2f tail %.4f drop %.0f dB %s" % (i + 1, "OK " if ok else "BAD", slack, tail, drop, "느낌표 줄" if bang else ""))
print("lines", i + 1, "bad", bad)

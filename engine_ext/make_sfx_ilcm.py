"""5편 효과음 (numpy 직접 합성, 샘플 없음, 상업용 안전) -> <engine>/assets/sfx/il_*.wav.
v1 의 sfx.py 합성기를 그대로 씀. usage: python make_sfx_ilcm.py <engine_root> <sfx_py_dir>"""
import os
import sys
import wave

import numpy as np

sys.path.insert(0, sys.argv[2])
import sfx as X  # noqa: E402

SR = getattr(X, "SR", 48000)


def save(p, x, peak=0.75):
    x = np.asarray(x, np.float64)
    if x.ndim > 1:
        x = x.mean(1)
    x = x / (np.abs(x).max() + 1e-9) * peak
    w = wave.open(p, "wb")
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((x * 32767).astype(np.int16).tobytes())
    w.close()


out = os.path.join(sys.argv[1], "assets", "sfx")
for name, fn in dict(il_thunder=X.thunder, il_zap=X.zap, il_whistle=X.whistle, il_chime=X.chime, il_pop=X.pop,
                     il_boom=X.boom, il_whoosh=X.whoosh, il_thud=X.thud, il_metal=X.metal, il_rain=X.rain,
                     il_bubble=X.bubble, il_hum=X.hum).items():
    save(os.path.join(out, name + ".wav"), fn())
    print(name)

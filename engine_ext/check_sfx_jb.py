"""21편 효과음 점검: 길이, 피크, 실효 크기, 앞뒤 끝 크기, 반복 이음매, 갑자기 툭 끊기는 곳, 휴대폰 스피커로 들리는 비율(250Hz 이상)
    python check_sfx_jb.py <sfx 폴더>
"""
import os
import sys
import wave

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_sfx_jb import ITEMS, LOOPS  # noqa: E402

bad = 0
for name, *_ in ITEMS:
    w = wave.open(os.path.join(sys.argv[1], name + ".wav"))
    sr = w.getframerate()
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32767
    P = np.abs(np.fft.rfft(x)) ** 2
    f = np.fft.rfftfreq(len(x), 1 / sr)
    phone = P[f > 250].sum() / P.sum()
    dc = abs(x.mean())
    loop = name in LOOPS
    seam = abs(x[0] - x[-1])
    # 끊김: 5ms 구간 크기가 바로 다음 구간에서 30dB 넘게 떨어지는 곳 (반복용은 원형으로)
    y = np.concatenate([x, x[:sr // 5]]) if loop else np.concatenate([x, np.zeros(sr // 50)])
    n = sr // 200
    r = np.sqrt((y[:len(y) // n * n].reshape(-1, n) ** 2).mean(1)) + 1e-5
    cut = [round(i * 0.005, 3) for i in np.where((r[:-1] > 0.02) & (r[1:] < r[:-1] * 0.03))[0]]
    step = np.abs(np.diff(x)).max()
    ok = (seam < max(0.01, step) if loop else max(np.abs(x[:2]).max(), np.abs(x[-48:]).max()) < 0.02) \
        and not cut and dc < 0.001 and sr == 48000 and np.abs(x).max() < 0.7
    bad += not ok
    print(f"{name:17s} {len(x)/sr:4.2f}s 피크{np.abs(x).max():.2f} 실효{np.sqrt((x**2).mean()):.3f} 앞{np.abs(x[:2]).max():.3f} "
          f"뒤{np.abs(x[-48:]).max():.4f} 이음{seam:.4f} 끊김{cut} 250Hz이상{phone*100:3.0f}% {'반복 ' if loop else ''}{'OK' if ok else '확인필요'}")
print("문제", bad)

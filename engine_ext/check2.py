"""36편 효과음 점검: 길이·피크·앞뒤 끝·딸깍(급격한 튐)·휴대폰 대역 비율. python check.py <sfx 폴더> <make_sfx_fk2.py 폴더>"""
import os
import sys
import wave

import numpy as np

sys.path.insert(0, sys.argv[2])
from make_sfx_fk2 import ITEMS  # noqa: E402

bad = 0
print("이름 길이 피크 RMS(dB) 앞끝 뒤끝 끝50ms(dB) 최대위치(초) 300Hz이상(%) 문제")
for name, _, pk, d, *_ in ITEMS:
    w = wave.open(os.path.join(sys.argv[1], name + ".wav"))
    fmt = (w.getframerate(), w.getnchannels(), w.getsampwidth())
    x = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768
    P = np.abs(np.fft.rfft(x)) ** 2
    f = np.fft.rfftfreq(len(x), 1 / 48000)
    phone = 100 * P[f > 300].sum() / P.sum()
    peak = np.abs(x).max()
    last = 20 * np.log10(np.sqrt((x[-2400:] ** 2).mean()) / peak + 1e-6)
    # 딸깍: 조용한 주변에 비해 혼자 튀는 표본 간 2차 차분
    dd = np.abs(np.diff(x, 2))
    loc = np.sqrt(np.convolve(dd ** 2, np.ones(960) / 960, "same")) + 2e-4
    clk = (dd / loc).max()
    e = []
    if fmt != (48000, 1, 2): e.append("형식")
    if abs(len(x) / 48000 - d) > 0.01: e.append("길이")
    if abs(peak - pk) > 0.01 or not 0.39 <= peak <= 0.66: e.append("피크")
    if abs(x[0]) > 0.002 or abs(x[-1]) > 0.002: e.append("끝")
    if last > -28: e.append("꼬리큼")
    if phone < 8: e.append("저음뿐")
    if clk > 14: e.append("딸깍의심")
    bad += len(e)
    print(f"{name:16s} {len(x)/48000:.2f} {peak:.2f} {20*np.log10(x.std()):6.1f} {x[0]:.4f} {x[-1]:.4f} {last:6.1f} "
          f"{np.abs(x).argmax()/48000:.2f} {phone:5.1f} clk{clk:.1f} {' '.join(e)}")
print("문제", bad, "건")

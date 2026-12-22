# -*- coding: utf-8 -*-
"""26편 눈물방울 자리: teary 얼굴의 눈물 두 방울을 두 눈 가운데 바로 밑으로 옮김 (모양·색·표정은 그대로).
usage: python fix_tears.py <engine_root>   (원본 teary 그림에서 다시 만들므로 여러 번 돌려도 됨)"""
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage as nd

d = os.path.join(sys.argv[1], "assets", "generated", "faces")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_faces_cv import MAP  # noqa: E402

im = Image.open(os.path.join(d, MAP["teary"] + ".png")).convert("RGBA")
a = np.asarray(im).astype(int)
r, g, b, al = (a[..., k] for k in range(4))
blue = (al > 8) & (b > r + 40)
lab, n = nd.label(nd.binary_dilation(blue, iterations=2))
white = (al > 200) & (r > 240) & (g > 240) & (b > 240)
wl, wn = nd.label(white)
eyes = sorted(sorted(((wl == k).sum(), k) for k in range(1, wn + 1))[-2:], key=lambda t: np.nonzero(wl == t[1])[1].mean())
out = np.asarray(im).copy()
parts = []
for k in range(1, n + 1):
    m = (lab == k) & blue
    if m.sum() < 200:
        continue
    ys, xs = np.nonzero(m)
    parts.append((xs.min(), xs.max(), ys.min(), ys.max(), m))
parts.sort(key=lambda p: p[0])
assert len(parts) == 2 and len(eyes) == 2, (len(parts), len(eyes))
for (_, _, _, _, m) in parts:
    out[m] = 0
for (x0, x1, y0, y1, m), (_, e) in zip(parts, eyes):
    ex = np.nonzero(wl == e)[1]
    dx = int(round((ex.min() + ex.max()) / 2 - (x0 + x1) / 2))
    col = (al > 128)[:, int((ex.min() + ex.max()) // 2)]            # 눈 가운데 세로줄에서 눈 테두리 아래 끝
    yb = np.nonzero(wl == e)[0].max()
    while col[yb]:
        yb += 1
    dy = yb - 3 - y0
    ys, xs = np.nonzero(m)
    out[ys + dy, xs + dx] = np.asarray(im)[ys, xs]
    print("tear dx %d dy %d" % (dx, dy))
im2 = Image.fromarray(out)
for who in ("chae", "roun", "teach", "extra"):
    im2.save(os.path.join(d, "gp_%s_teary.png" % who))

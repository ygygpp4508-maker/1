# -*- coding: utf-8 -*-
"""28편 쪽지 그림 (pk_tex/*.png) 만들기: 누런 종이 얼룩·접은 자국 + 굵은 붓글씨. 전부 직접 그림, 글꼴은 Nanum Pen Script (OFL).
렌더할 때는 필요 없음 (필요: pillow, numpy).    python make_pk_tex.py <글꼴 폴더> <pk_tex 폴더>"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FD, OUT = sys.argv[1:3]
W, H = 1600, 1200
INK = (52, 30, 24)


def soft(seed, n):
    r = np.random.default_rng(seed)
    im = Image.fromarray((r.random((n * 3 // 4 + 2, n + 2)) * 255).astype("uint8")).resize((W, H), Image.BICUBIC)
    return np.asarray(im, dtype="float32")[..., None] / 255


def paper(seed):
    a, b = np.array((244, 219, 160), "float32"), np.array((226, 191, 122), "float32")
    t = 0.65 * soft(seed, 5) + 0.35 * soft(seed + 1, 13)
    im = a + (b - a) * np.clip((t - 0.3) / 0.45, 0, 1)
    y, x = np.mgrid[0:H, 0:W].astype("float32")
    d = np.minimum(np.minimum(x, W - x), np.minimum(y, H - y))[..., None]                  # 가장자리는 짙게 바램
    e = np.clip(1 - (d + 60 * (soft(seed + 2, 11) - 0.5)) / 130, 0, 1) ** 1.6
    im = im * (1 - e) + np.array((190, 140, 74), "float32") * e
    for p, L in ((x, W), (y, H)):                                                          # 십자로 접은 자국 (넓고 부드럽게)
        q = np.exp(-((p - L / 2) / 16) ** 2)[..., None] * 0.22
        im = im * (1 - q) + np.array((168, 122, 66), "float32") * q
    return Image.fromarray(im.clip(0, 255).astype("uint8"))


def write(im, lines):
    """lines = [(글, 글자 크기, 획 굵기, 가운데 y, 최대 폭)]"""
    ss = 2
    m = Image.new("L", (W * ss, H * ss), 0)
    d = ImageDraw.Draw(m)
    for body, size, sw, cy, mw in lines:
        f = ImageFont.truetype(os.path.join(FD, "NanumPenScript-Regular.ttf"), size * ss)
        x0, y0, x1, y1 = d.textbbox((0, 0), body, font=f, stroke_width=sw * ss)
        assert (x1 - x0) / ss <= mw, (body, (x1 - x0) / ss)
        d.text((W * ss / 2 - (x0 + x1) / 2, cy * ss - (y0 + y1) / 2), body, font=f, fill=255, stroke_width=sw * ss)
        print(body, "폭", (x1 - x0) // ss, "높이", (y1 - y0) // ss, "/", W, H)
    m = m.resize((W, H), Image.LANCZOS)
    im.paste(Image.new("RGB", (W, H), INK), (0, 0), m)
    return im


os.makedirs(OUT, exist_ok=True)
front = write(paper(3), [("뒤를 봐", 655, 5, 590, 1300)])
back = write(paper(9), [("돌아봐 줘서,", 355, 4, 390, 1300), ("고맙다", 500, 5, 820, 1300)])
plain = paper(15)
for n, im in (("note_front", front), ("note_back", back), ("note_plain", plain)):
    im.save(os.path.join(OUT, n + ".png"))
    im.resize((640, 480), Image.LANCZOS).save(os.path.join(OUT, n + "_s.png"))

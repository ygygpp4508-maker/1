# -*- coding: utf-8 -*-
"""11편 텍스처 (PIL 로 직접 그림): 성 지도 5종, 초상화, 문 너머 눈 골목.
    python castle_tex.py <engine_root> [out_dir=/tmp/cs_tex]
"""
import math
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFilter

ENG = sys.argv[1] if len(sys.argv) > 1 else "/home/user/eng"
OUT = sys.argv[2] if len(sys.argv) > 2 else "/tmp/cs_tex"
FACES = os.path.join(ENG, "assets", "generated", "faces")
os.makedirs(OUT, exist_ok=True)
INK = (58, 38, 26)
GOLD = (196, 150, 52)
RED = (150, 40, 36)


def parchment(w, h, seed=1):
    rnd = random.Random(seed)
    im = Image.new("RGB", (w, h), (226, 204, 160))
    px = im.load()
    noise = Image.effect_noise((w // 8, h // 8), 30).resize((w, h), Image.BICUBIC)
    nz = noise.load()
    for y in range(h):
        for x in range(w):
            n = (nz[x, y] - 128) * 0.22
            ex = min(x, y, w - 1 - x, h - 1 - y) / (0.12 * min(w, h))
            dark = 0 if ex > 1 else (1 - ex) ** 2 * 70
            r, g, b = px[x, y]
            px[x, y] = (int(r + n - dark), int(g + n - dark * 1.1), int(b + n - dark * 1.3))
    d = ImageDraw.Draw(im)
    for _ in range(14):                                                   # 얼룩
        x, y, r = rnd.uniform(0, w), rnd.uniform(0, h), rnd.uniform(20, 90)
        d.ellipse((x - r, y - r, x + r, y + r), outline=(196, 170, 120), width=2)
    return im


def key(d, cx, cy, s, col=INK, fill=GOLD):
    w = max(3, int(s * 0.09))
    d.ellipse((cx - s * 0.5, cy - s * 0.32, cx - s * 0.05, cy + s * 0.13), outline=col, width=w, fill=fill)
    d.ellipse((cx - s * 0.36, cy - s * 0.18, cx - s * 0.19, cy - s * 0.01), fill=(226, 204, 160), outline=col, width=w // 2)
    d.line((cx - s * 0.05, cy - s * 0.1, cx + s * 0.5, cy - s * 0.1), fill=col, width=w)
    d.line((cx + s * 0.32, cy - s * 0.1, cx + s * 0.32, cy + s * 0.12), fill=col, width=w)
    d.line((cx + s * 0.46, cy - s * 0.1, cx + s * 0.46, cy + s * 0.18), fill=col, width=w)


def clock(d, cx, cy, s, col=INK, fill=(235, 220, 180)):
    w = max(3, int(s * 0.08))
    d.ellipse((cx - s * 0.42, cy - s * 0.42, cx + s * 0.42, cy + s * 0.42), outline=col, width=w, fill=fill)
    for k in range(12):
        a = 2 * math.pi * k / 12
        d.line((cx + math.cos(a) * s * 0.3, cy + math.sin(a) * s * 0.3, cx + math.cos(a) * s * 0.37,
                cy + math.sin(a) * s * 0.37), fill=col, width=max(2, w // 2))
    d.line((cx, cy, cx, cy - s * 0.3), fill=col, width=w)
    d.line((cx, cy, cx - s * 0.06, cy - s * 0.22), fill=RED, width=w)


def candle(d, cx, cy, s, col=INK):
    w = max(3, int(s * 0.08))
    d.rectangle((cx - s * 0.13, cy - s * 0.1, cx + s * 0.13, cy + s * 0.42), outline=col, width=w, fill=(240, 228, 200))
    d.ellipse((cx - s * 0.3, cy + s * 0.36, cx + s * 0.3, cy + s * 0.5), outline=col, width=w, fill=GOLD)
    d.polygon([(cx, cy - s * 0.48), (cx - s * 0.11, cy - s * 0.22), (cx, cy - s * 0.14), (cx + s * 0.11, cy - s * 0.22)],
              fill=(236, 140, 40), outline=col)


def house(d, cx, cy, s, col=INK, fill=(236, 196, 120), wobble=0.0, seed=0):
    rnd = random.Random(seed)
    j = lambda v: v + rnd.uniform(-wobble, wobble) * s                   # noqa: E731  (아이가 그린 듯 삐뚤게)
    w = max(3, int(s * 0.08))
    d.polygon([(j(cx - s * 0.36), j(cy - s * 0.02)), (j(cx + s * 0.36), j(cy - s * 0.02)), (j(cx + s * 0.36), j(cy + s * 0.42)),
               (j(cx - s * 0.36), j(cy + s * 0.42))], fill=fill, outline=col)
    d.line((cx - s * 0.36, cy - s * 0.02, cx + s * 0.36, cy - s * 0.02), fill=col, width=w)
    d.polygon([(j(cx - s * 0.48), j(cy + 0.0)), (j(cx), j(cy - s * 0.45)), (j(cx + s * 0.48), j(cy + 0.0))], fill=RED, outline=col)
    d.rectangle((cx - s * 0.08, cy + s * 0.16, cx + s * 0.08, cy + s * 0.42), fill=(120, 72, 40), outline=col)
    d.rectangle((cx + s * 0.14, cy + s * 0.06, cx + s * 0.3, cy + s * 0.2), fill=(255, 214, 110), outline=col)
    d.line((cx + s * 0.22, cy - s * 0.26, cx + s * 0.22, cy - s * 0.42), fill=col, width=w)


COLS, ROWS = 6, 4


def plan(d, w, h, seed, cell_fn=None):
    """성 평면도: 6x4 방 + 이어진 복도 (seed 마다 복도 배치가 달라짐 = 밤마다 다시 그려짐)."""
    rnd = random.Random(seed)
    mx, my = w * 0.08, h * 0.12
    cw, ch = (w - 2 * mx) / COLS, (h - 2 * my - h * 0.04) / ROWS
    lw = max(4, int(w * 0.004))
    cells = {}
    for r in range(ROWS):
        for c in range(COLS):
            x0, y0 = mx + c * cw + cw * 0.14, my + h * 0.04 + r * ch + ch * 0.14
            x1, y1 = x0 + cw * 0.72, y0 + ch * 0.72
            d.rectangle((x0, y0, x1, y1), outline=INK, width=lw)
            cells[(c, r)] = ((x0 + x1) / 2, (y0 + y1) / 2, min(x1 - x0, y1 - y0))
    for r in range(ROWS):                                                 # 복도 (방 사이를 랜덤하게 잇는 두 줄 선)
        for c in range(COLS):
            x, y, s = cells[(c, r)]
            if c + 1 < COLS and rnd.random() < 0.62:
                x2 = cells[(c + 1, r)][0]
                for dy in (-s * 0.12, s * 0.12):
                    d.line((x + s / 2, y + dy, x2 - s / 2, y + dy), fill=INK, width=lw - 1)
            if r + 1 < ROWS and rnd.random() < 0.55:
                y2 = cells[(c, r + 1)][1]
                for dx in (-s * 0.12, s * 0.12):
                    d.line((x + dx, y + s / 2, x + dx, y2 - s / 2), fill=INK, width=lw - 1)
    for _ in range(5):                                                    # 계단 표시
        x, y, s = cells[(rnd.randrange(COLS), rnd.randrange(ROWS))]
        for k in range(5):
            d.line((x - s * 0.42 + k * s * 0.06, y + s * 0.42, x - s * 0.42 + k * s * 0.06, y + s * 0.3), fill=INK, width=2)
    return cells


def compass(d, cx, cy, s):
    d.ellipse((cx - s, cy - s, cx + s, cy + s), outline=INK, width=4)
    d.polygon([(cx, cy - s * 1.3), (cx - s * 0.25, cy), (cx, cy + s * 1.3), (cx + s * 0.25, cy)], fill=INK)
    d.polygon([(cx - s * 1.3, cy), (cx, cy - s * 0.25), (cx + s * 1.3, cy), (cx, cy + s * 0.25)], outline=INK)


def make_map(name, seed, icons, extra=None):
    w, h = 1800, 1200
    im = parchment(w, h, seed)
    d = ImageDraw.Draw(im)
    d.rectangle((w * 0.03, h * 0.04, w * 0.97, h * 0.96), outline=INK, width=8)
    d.rectangle((w * 0.045, h * 0.06, w * 0.955, h * 0.94), outline=INK, width=3)
    cells = plan(d, w, h, seed)
    compass(d, w * 0.9, h * 0.13, 34)
    for kind, c, r, *a in icons:
        x, y, s = cells[(c, r)]
        s *= 1.0
        if kind == "key":
            key(d, x, y, s)
        elif kind == "clock":
            clock(d, x, y, s)
        elif kind == "candle":
            candle(d, x, y, s)
        elif kind == "house":
            house(d, x, y, s, wobble=a[0] if a else 0.0, seed=c * 7 + r)
        elif kind == "ghost_key":                                         # 옮겨 가기 전 자리 (지워진 흔적)
            key(d, x, y, s, col=(170, 140, 100), fill=(214, 190, 146))
        elif kind == "door":
            d.rectangle((x - s * 0.18, y - s * 0.3, x + s * 0.18, y + s * 0.4), fill=(120, 72, 40), outline=INK, width=4)
            d.ellipse((x + s * 0.06, y + s * 0.02, x + s * 0.12, y + s * 0.08), fill=GOLD)
        elif kind == "path":                                              # 점선 길 (집으로)
            c2, r2 = a[0], a[1]
            x2, y2, _ = cells[(c2, r2)]
            n = 14
            for k in range(n):
                if k % 2 == 0:
                    t0, t1 = k / n, (k + 1) / n
                    d.line((x + (x2 - x) * t0, y + (y2 - y) * t0, x + (x2 - x) * t1, y + (y2 - y) * t1), fill=RED, width=6)
    if extra:
        extra(d, cells)
    im = im.filter(ImageFilter.GaussianBlur(0.6))
    im.save(os.path.join(OUT, name + ".png"))
    return im


A = [("key", 1, 0), ("clock", 4, 1), ("candle", 2, 3)]
make_map("map_a", 11, A)
make_map("map_b", 23, [("ghost_key", 1, 0), ("key", 3, 2), ("clock", 4, 1), ("candle", 2, 3)])
make_map("map_c", 37, [("key", 3, 2), ("clock", 0, 1), ("candle", 2, 3), ("house", 5, 3)])
make_map("map_d", 41, [("house", 5, 3), ("house", 0, 3), ("house", 5, 0), ("house", 3, 0), ("path", 2, 1, 5, 3),
                       ("path", 2, 1, 0, 3), ("path", 2, 1, 5, 0), ("path", 2, 1, 3, 0)])
make_map("map_e", 53, [("house", 5, 3), ("house", 0, 3), ("house", 5, 0), ("house", 3, 0), ("house", 1, 3, 0.06),
                       ("door", 2, 1), ("door", 3, 1)])


# ------------------------------------------------------------------ 초상화 (옛날 아이들, 낡은 겨울 외투)
def portrait(name, coat, hair, skin, face="neutral", bg=(46, 58, 44), long_hair=False):
    w, h = 600, 760
    im = Image.new("RGB", (w, h), bg)
    d = ImageDraw.Draw(im)
    for k in range(h):                                                    # 어두운 바탕 그라데이션
        f = k / h
        d.line((0, k, w, k), fill=tuple(int(c * (1.15 - 0.5 * f)) for c in bg))
    cx = w // 2
    d.rounded_rectangle((cx - 230, 500, cx + 230, h + 40), 60, fill=coat)            # 몸 (외투)
    d.polygon([(cx - 80, 500), (cx, 600), (cx + 80, 500)], fill=tuple(min(255, c + 40) for c in coat))
    for y in (590, 650, 710):
        d.ellipse((cx - 10, y - 10, cx + 10, y + 10), fill=(200, 170, 110))
    if long_hair:
        d.rounded_rectangle((cx - 190, 140, cx + 190, 560), 90, fill=hair)
    d.rounded_rectangle((cx - 165, 150, cx + 165, 480), 70, fill=skin)               # 머리
    f = Image.open(os.path.join(FACES, face + ".png")).convert("RGBA").resize((330, 330), Image.LANCZOS)
    im.paste(f, (cx - 165, 150), f)
    d.pieslice((cx - 180, 100, cx + 180, 330), 180, 360, fill=hair)                  # 머리카락
    d.rectangle((cx - 180, 210, cx - 150, 330), fill=hair)
    d.rectangle((cx + 150, 210, cx + 180, 330), fill=hair)
    im = im.filter(ImageFilter.GaussianBlur(1.2))
    nz = Image.effect_noise((w, h), 18).convert("RGB")                               # 유화 같은 결
    im = Image.blend(im, nz, 0.06)
    im.save(os.path.join(OUT, name + ".png"))


OLD = [("pt_keeper", (106, 80, 56), (58, 42, 28), (238, 210, 182), False),
       ("pt_old0", (90, 74, 58), (42, 28, 20), (242, 201, 160), False),
       ("pt_old1", (74, 74, 90), (58, 36, 24), (245, 208, 174), True),
       ("pt_old2", (106, 58, 48), (30, 22, 18), (232, 180, 138), False),
       ("pt_old3", (62, 78, 58), (74, 46, 28), (247, 215, 184), True)]
for n, coat, hair, skin, lh in OLD:
    portrait(n, coat, hair, skin, "neutral", long_hair=lh)
    portrait(n + "_look", coat, hair, skin, "sus", long_hair=lh)


# ------------------------------------------------------------------ 문 너머: 눈 쌓인 골목과 불 켜진 창문
def alley(name, seed=3, door_col=(150, 40, 36)):
    rnd = random.Random(seed)
    w, h = 800, 1200
    im = Image.new("RGB", (w, h), (40, 50, 90))
    d = ImageDraw.Draw(im)
    for k in range(h):
        f = k / h
        d.line((0, k, w, k), fill=(int(30 + 40 * f), int(38 + 50 * f), int(80 + 60 * f)))
    for _ in range(4):                                                    # 양옆 집
        pass
    for side in (-1, 1):
        x0 = 0 if side < 0 else w * 0.62
        d.rectangle((x0, h * 0.22, x0 + w * 0.38, h), fill=(150, 120, 96) if side < 0 else (126, 104, 90))
        d.polygon([(x0 - 20, h * 0.24), (x0 + w * 0.19, h * 0.08), (x0 + w * 0.38 + 20, h * 0.24)], fill=(70, 50, 60))
        d.polygon([(x0 - 20, h * 0.24), (x0 + w * 0.19, h * 0.1), (x0 + w * 0.38 + 20, h * 0.24)], outline=(240, 244, 250))
        for j in range(3):
            yy = h * (0.32 + j * 0.2)
            wx = x0 + w * 0.1
            d.rectangle((wx, yy, wx + w * 0.16, yy + h * 0.1), fill=(255, 206, 110), outline=(70, 50, 40), width=6)
            d.line((wx + w * 0.08, yy, wx + w * 0.08, yy + h * 0.1), fill=(70, 50, 40), width=4)
    d.polygon([(w * 0.38, h * 0.7), (w * 0.62, h * 0.7), (w * 0.9, h), (w * 0.1, h)], fill=(236, 240, 248))   # 눈 길
    d.rectangle((w * 0.42, h * 0.48, w * 0.58, h * 0.7), fill=door_col)                                     # 끝의 대문
    d.rectangle((w * 0.4, h * 0.46, w * 0.6, h * 0.49), fill=(240, 244, 250))
    d.ellipse((w * 0.54, h * 0.58, w * 0.56, h * 0.6), fill=(220, 180, 80))
    d.rectangle((w * 0.47, h * 0.38, w * 0.53, h * 0.45), fill=(255, 210, 120))                              # 창문 불빛
    for _ in range(260):                                                  # 눈송이
        x, y, r = rnd.uniform(0, w), rnd.uniform(0, h), rnd.uniform(1.5, 4)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(250, 252, 255))
    im = im.filter(ImageFilter.GaussianBlur(1.4))
    im.save(os.path.join(OUT, name + ".png"))


alley("alley_taeo", 3, (150, 40, 36))
alley("alley_b", 5, (40, 80, 130))
print("tex ->", OUT, sorted(os.listdir(OUT)))

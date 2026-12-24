# -*- coding: utf-8 -*-
"""23편 문 안쪽 '다른 세상' 그림 8장 (전부 직접 그림, 상업용 OK). 굵고 단순한 도형만, 가는 선·잔점 없음.

    python make_dr_worlds.py <outdir>      -> <outdir>/<world>.png (1400x2048)
문(폭이 좁음)은 가운데 약 69% 만 쓰고 옷장은 거의 다 쓴다: 중요한 것은 가운데에.
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 1400, 2048
S = 2


def rgb(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def grad(stops, h=H, w=W):
    """세로 그라데이션. stops = [(0..1, 색)]"""
    y = np.linspace(0, 1, h * S)
    a = np.stack([np.interp(y, [s[0] for s in stops], [rgb(s[1])[i] for s in stops]) for i in range(3)], 1)
    return Image.fromarray(np.repeat(a[:, None].round().astype(np.uint8), w * S, 1))


class P:
    def __init__(self, stops):
        self.im = grad(stops)
        self.d = ImageDraw.Draw(self.im)

    def poly(self, pts, c):
        self.d.polygon([(x * S, y * S) for x, y in pts], fill=rgb(c))

    def el(self, x, y, rx, c, ry=None):
        ry = ry or rx
        self.d.ellipse([(x - rx) * S, (y - ry) * S, (x + rx) * S, (y + ry) * S], fill=rgb(c))

    def rr(self, x0, y0, x1, y1, r, c):
        self.d.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], r * S, fill=rgb(c))

    def line(self, pts, w, c):
        self.d.line([(x * S, y * S) for x, y in pts], fill=rgb(c), width=int(w * S), joint="curve")
        for x, y in (pts[0], pts[-1]):
            self.el(x, y, w / 2, c)

    def hill(self, f, stops):
        """y = f(x) 아래를 세로 그라데이션으로 채움."""
        m = Image.new("L", self.im.size, 0)
        xs = np.arange(0, W + 1, 4)
        ImageDraw.Draw(m).polygon([(x * S, f(x) * S) for x in xs] + [(W * S, H * S), (0, H * S)], fill=255)
        self.im.paste(grad(stops), (0, 0), m)

    def glow(self, x, y, r, c, a):
        """부드러운 둥근 빛 (1/8 크기로 계산)."""
        w, h = W // 4, H // 4
        gy, gx = np.mgrid[0:h, 0:w] * 4.0
        t = np.clip(1 - np.hypot(gx - x, gy - y) / r, 0, 1)
        m = Image.fromarray((255 * a * t * t * (3 - 2 * t)).astype(np.uint8)).resize(self.im.size, Image.BICUBIC)
        self.im.paste(Image.new("RGB", self.im.size, rgb(c)), (0, 0), m)

    def cloud(self, x, y, s, c="#ffffff", sh="#d3e6f8"):
        L = ((-1.5, 0.12, 0.55), (-0.75, -0.3, 0.8), (0.2, -0.55, 1.0), (1.05, -0.12, 0.75), (1.7, 0.2, 0.48))
        for dy, col in ((0.16, sh), (0, c)):
            for a, b, r in L:
                self.el(x + a * s, y + (b + dy) * s, r * s, col)
            self.rr(x - 2.0 * s, y - 0.1 * s + dy * s, x + 2.15 * s, y + (0.68 + dy) * s, 0.36 * s, col)

    def save(self, path):
        self.im.resize((W, H), Image.LANCZOS).save(path)


def ice():
    p = P([(0, "#58b4f0"), (0.62, "#d6f1ff"), (1, "#eefaff")])
    p.glow(980, 330, 620, "#ffffff", 0.75)
    p.el(980, 330, 105, "#fffdf0")
    p.poly([(60, 1260), (300, 760), (420, 860), (560, 640), (760, 1000), (900, 1260)], "#8fd0f2")
    p.poly([(560, 640), (760, 1000), (900, 1260), (610, 1260), (640, 920)], "#5fb0e2")
    p.poly([(300, 760), (420, 860), (400, 1260), (240, 1260)], "#b9e6fa")
    p.poly([(820, 1270), (1010, 850), (1130, 960), (1330, 1270)], "#a9dcf6")
    p.poly([(1010, 850), (1130, 960), (1330, 1270), (1050, 1270)], "#74bfe9")
    p.hill(lambda x: 1215 + 34 * math.sin(x / 210 + 0.6), [(0.55, "#ffffff"), (0.75, "#d5edfb"), (1, "#c4e4f8")])
    p.hill(lambda x: 1440 - 60 * math.sin(x / 330 + 0.2), [(0.65, "#aadcf6"), (0.8, "#8fcdf0"), (1, "#8fcdf0")])
    p.hill(lambda x: 1530 + 70 * math.sin(x / 300 + 2.2), [(0.7, "#ffffff"), (0.85, "#eef8ff"), (1, "#cfe8f9")])
    return p


def desert():
    p = P([(0, "#3fb0ea"), (0.45, "#a9e0f4"), (0.62, "#ffeebf"), (1, "#ffe0a0")])
    p.glow(430, 420, 560, "#fff6cf", 0.9)
    p.el(430, 420, 130, "#fff3b0")
    p.hill(lambda x: 1190 - 110 * math.sin(x / 260 + 0.4), [(0.5, "#f6cd84"), (0.7, "#eab765"), (1, "#eab765")])
    p.hill(lambda x: 1330 + 100 * math.sin(x / 290 + 0.9), [(0.55, "#f3bb66"), (0.8, "#e09c48"), (1, "#e09c48")])

    def cactus(x, y, s, c="#3f9d5c", l="#6cc47e"):
        p.line([(x, y), (x, y - 420 * s)], 120 * s, c)
        p.line([(x, y - 150 * s), (x - 150 * s, y - 150 * s), (x - 150 * s, y - 290 * s)], 78 * s, c)
        p.line([(x, y - 215 * s), (x + 150 * s, y - 215 * s), (x + 150 * s, y - 370 * s)], 78 * s, c)
        p.line([(x - 22 * s, y - 60 * s), (x - 22 * s, y - 410 * s)], 26 * s, l)
        p.el(x, y - 490 * s, 44 * s, "#ff7f9e")
    cactus(900, 1500, 1.15)
    cactus(400, 1420, 0.62)
    p.hill(lambda x: 1500 - 85 * math.sin(x / 350 + 2.4), [(0.65, "#ffd68a"), (0.85, "#f0b860"), (1, "#e6a850")])
    p.el(560, 1720, 120, "#c98a52", 78)
    p.el(540, 1698, 92, "#dca36a", 50)
    return p


def sea():
    p = P([(0, "#4bb6f2"), (0.5, "#c8efff"), (1, "#c8efff")])
    p.cloud(480, 400, 130)
    p.hill(lambda x: 960, [(0.45, "#2f8fd8"), (0.62, "#35a9e0"), (0.75, "#5cd0e6"), (1, "#5cd0e6")])
    p.poly([(760, 975), (860, 880), (1110, 860), (1230, 975)], "#5a9c6a")          # 등대 언덕
    p.poly([(905, 880), (935, 520), (1025, 520), (1055, 880)], "#ffffff")
    p.poly([(918, 730), (928, 610), (1032, 610), (1042, 730)], "#ef5b52")
    p.rr(910, 480, 1050, 525, 14, "#ef5b52")
    p.rr(938, 405, 1022, 482, 10, "#ffe68a")
    p.poly([(915, 410), (980, 330), (1045, 410)], "#ef5b52")
    w = lambda y, a, q, f: (lambda x: y + a * math.sin(x / q + f))
    for y, a, q, f, c in ((1130, 22, 95, 0.0, "#58bdea"), (1270, 30, 120, 1.4, "#7fd8f0")):
        p.hill(w(y, a, q, f), [(0, "#ffffff"), (1, "#ffffff")])
        p.hill(w(y + 34, a, q, f + 0.12), [(0, c), (1, c)])
    p.hill(w(1470, 36, 190, 0.5), [(0, "#ffffff"), (1, "#ffffff")])
    p.hill(w(1535, 34, 190, 0.7), [(0.7, "#eccb8c"), (0.78, "#ffe3a8"), (1, "#f6cf8a")])
    return p


def cloud():
    p = P([(0, "#5aa9f0"), (0.55, "#bfe4ff"), (1, "#e9f6ff")])
    for i, c in enumerate(("#ff8b8b", "#ffc46b", "#fff08a", "#8fe0a0", "#8db8ff")):       # 굵은 무지개
        p.el(620, 1330, 700 - i * 62, c)
    m = Image.new("L", p.im.size, 0)
    ImageDraw.Draw(m).ellipse([(620 - 390) * S, (1330 - 390) * S, (620 + 390) * S, (1330 + 390) * S], fill=255)
    p.im.paste(grad([(0, "#5aa9f0"), (0.55, "#bfe4ff"), (1, "#e9f6ff")]), (0, 0), m)
    p.poly([(790, 1330), (840, 850), (980, 850), (1030, 1330)], "#ffffff")                # 풍차
    p.poly([(930, 850), (980, 850), (1030, 1330), (935, 1330)], "#dfe9f6")
    p.poly([(815, 860), (910, 730), (1005, 860)], "#f2857a")
    for a in (28, 118, 208, 298):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        q = lambda u, v: (910 + u * c - v * s, 845 + u * s + v * c)
        p.poly([q(30, -14), q(330, -14), q(330, 66), q(90, 66)], "#fffaf0")
        p.poly([q(30, -14), q(330, -14), q(330, 12), q(30, 12)], "#d9a066")
    p.el(910, 845, 40, "#d9a066")
    for x, y, z, c in ((330, 1330, 175, "#c3ddf6"), (1060, 1400, 185, "#c3ddf6"), (640, 1560, 200, "#d6e9fa"), (120, 1690, 200, "#e4f1fc"),
                       (1190, 1720, 210, "#e4f1fc"), (660, 1880, 250, "#f8fcff")):                      # 뒤는 옅은 파랑, 앞은 하양
        p.cloud(x, y, z, c, c)
        p.rr(x - 1.75 * z, y + 0.3 * z, x + 1.8 * z, H + 200, 60, c)
    return p


def home():
    p = P([(0, "#f6d9a4"), (0.6, "#ffeac2"), (1, "#ffeac2")])
    p.glow(700, 620, 900, "#fff6dc", 0.9)
    p.hill(lambda x: 1370, [(0.66, "#c98a50"), (1, "#e0a566")])
    p.rr(0, 1335, W, 1385, 0, "#fff7e6")
    p.rr(400, 330, 1000, 960, 30, "#ffffff")                                            # 창
    p.im.paste(grad([(0.1, "#8fd4fa"), (0.45, "#e4f7ff")]).crop((445 * S, 375 * S, 955 * S, 915 * S)), (445 * S, 375 * S))
    p.el(585, 860, 135, "#8fd08a", 90)
    p.el(820, 850, 130, "#74bd78", 115)
    p.rr(300, 936, 1100, 1010, 0, "#ffeac2")
    p.rr(400, 915, 1000, 975, 20, "#ffffff")
    p.rr(676, 350, 724, 940, 0, "#ffffff")
    p.poly([(330, 290), (520, 290), (470, 640), (330, 1010)], "#ff9f7a")
    p.poly([(1070, 290), (880, 290), (930, 640), (1070, 1010)], "#ff9f7a")
    p.rr(300, 262, 1100, 312, 24, "#b87840")
    p.el(700, 1800, 560, "#f7e3c0", 150)                                                # 깔개
    p.el(700, 1800, 440, "#f29a7a", 108)
    p.rr(300, 1130, 940, 1500, 90, "#5fb0a5")                                            # 소파
    p.rr(240, 1290, 1000, 1600, 80, "#74c6ba")
    p.rr(210, 1240, 350, 1620, 65, "#5fb0a5")
    p.rr(890, 1240, 1030, 1620, 65, "#5fb0a5")
    p.rr(400, 1190, 580, 1360, 50, "#ffd66b")
    p.rr(1118, 1000, 1142, 1580, 10, "#b87840")                                          # 스탠드
    p.glow(1130, 930, 330, "#fff2b8", 0.85)
    p.poly([(1070, 850), (1190, 850), (1240, 1020), (1020, 1020)], "#ffe08a")
    p.el(1130, 1590, 90, "#b87840", 26)
    return p


def bath():
    p = P([(0, "#8fe0cd"), (0.7, "#b4efe0"), (1, "#b4efe0")])
    T = 280
    for j in range(6):
        for i in range(6):
            x, y = i * T - 140, j * T - 60
            p.rr(x + 11, y + 11, x + T - 11, y + T - 11, 26, ("#a9ecdb", "#9be5d2")[(i + j) % 2])
    p.hill(lambda x: 1500, [(0.73, "#f2fbf8"), (1, "#d8efe9")])
    p.rr(0, 1470, W, 1515, 0, "#ffffff")
    p.el(700, 560, 260, "#ffffff", 320)                                                  # 거울
    p.el(700, 560, 212, "#cfeefc", 272)
    p.poly([(590, 700), (760, 400), (820, 420), (640, 760)], "#eefaff")
    p.line([(1010, 1210), (1010, 1040), (900, 1040), (900, 1090)], 46, "#f3c14e")        # 수도꼭지
    for x, y, r in ((420, 1210, 105), (560, 1165, 130), (720, 1190, 115), (860, 1215, 90)):
        p.el(x, y, r, "#ffffff")
    for x, y, r in ((450, 1235, 75), (610, 1210, 90), (780, 1230, 70)):
        p.el(x, y, r, "#e4f5ff")
    p.rr(290, 1240, 1110, 1660, 190, "#ffffff")                                          # 욕조
    p.rr(330, 1500, 1070, 1660, 80, "#e3eef2")
    p.rr(240, 1220, 1160, 1310, 45, "#ffffff")
    p.rr(290, 1300, 1110, 1330, 15, "#d5e5ea")
    for x in (430, 970):
        p.el(x, 1690, 52, "#f3c14e", 58)
    p.el(700, 1880, 420, "#ffb0c2", 95)
    p.el(700, 1880, 320, "#ffcbd7", 66)
    return p


def storm():
    p = P([(0, "#12264f"), (0.55, "#2f5a93"), (1, "#3f70a8")])
    p.glow(700, 1080, 760, "#8fc0ea", 0.75)
    for i, (y, a, c) in enumerate(((330, 90, "#1d3a6b"), (640, 80, "#2a4f86"), (930, 70, "#4675ad"))):       # 굵은 바람 띠
        xs = np.linspace(-60, W + 60, 80)
        top = [(x, y + a * math.sin(x / 260 + i * 1.9) + 0.18 * x) for x in xs]
        th = [75 * (0.55 + 0.45 * math.sin(x / 420 + i)) for x in xs]
        p.poly(top + [(x, yy + t) for (x, yy), t in list(zip(top, th))[::-1]], c)
    p.poly([(120, 1420), (420, 1010), (560, 1130), (800, 1420)], "#234877")
    p.poly([(720, 1420), (1010, 1090), (1330, 1420)], "#2b5386")
    p.hill(lambda x: 1370 + 45 * math.sin(x / 230 + 0.4), [(0.65, "#a9cdec"), (0.85, "#7fabd6"), (1, "#7fabd6")])
    p.hill(lambda x: 1600 - 60 * math.sin(x / 330 + 1.2), [(0.75, "#dcedfb"), (1, "#a5c9e8")])
    r = np.random.RandomState(4)
    pts = []
    while len(pts) < 46:                                                                 # 굵은 눈송이 (비스듬히 늘어짐)
        x, y, s = r.uniform(30, W - 30), r.uniform(40, H - 60), r.uniform(14, 34)
        if all(math.hypot(x - a, y - b) > 120 for a, b in pts):
            pts.append((x, y))
            p.line([(x - s * 0.9, y - s * 0.45), (x + s * 0.9, y + s * 0.45)], s * 1.5, "#eef7ff")
    return p


def light():
    p = P([(0, "#ffe9a6"), (1, "#ffe39a")])
    h, w = H // 4, W // 4
    gy, gx = np.mgrid[0:h, 0:w] * 4.0
    dx, dy = gx - W / 2, (gy - H * 0.52) * 0.72
    rr = np.hypot(dx, dy)
    ray = 0.5 + 0.5 * np.cos(np.arctan2(dy, dx) * 12)
    t = np.clip(1 - rr / 1050, 0, 1)
    m = np.clip(t * t * (3 - 2 * t) * 1.25 + 0.30 * ray * np.clip(rr / 420, 0, 1), 0, 1)
    m = Image.fromarray((255 * m).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3)).resize(p.im.size, Image.BICUBIC)
    p.im.paste(Image.new("RGB", p.im.size, rgb("#fffdf2")), (0, 0), m)
    return p


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for f in (ice, desert, sea, cloud, home, bath, storm, light):
        f().save(os.path.join(out, f.__name__ + ".png"))
        print(f.__name__)

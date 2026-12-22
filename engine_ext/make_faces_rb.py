# -*- coding: utf-8 -*-
"""표정 리빌딩 세트 rb_ (27편부터). 코르소 지시(2026-12-23): 22편 15초 "우리나라 1위 헌터" 백도진의 웃는 얼굴
(kg_proud: 가는 반달눈, 짧은 둥근 눈썹, 빗금 볼터치, 작은 사다리꼴 입)을 기준 그림체로 모든 표정을 새로 그림.
전부 코드로 직접 그린 오리지널이라 상업용으로 안전함. 앞편 표정 파일은 건드리지 않음.

    python make_faces_rb.py <engine_root>                      -> faces/rb_<표정>.png, rb_<표정>_t.png, rb_<표정>_b.png
    python make_faces_rb.py <engine_root> sz:jaechae,extra     -> 위 + faces/sz_jaechae_<표정>[_t|_b].png 도 복사
_t = 같은 표정으로 말하는 입 (기본 얼굴과 번갈아 쓰면 말하는 것처럼 보임), _b = 눈 깜빡임.
"""
import math
import os
import shutil
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageChops, ImageDraw

S = 3
N = 1024 * S
CX, LX, RX, EY, MY = 512, 347, 677, 470, 690      # 얼굴 가운데, 두 눈, 눈 높이, 입 가운데 높이
INK = (26, 23, 26, 255)
WHITE = (255, 255, 255, 255)
MOUTH = (74, 18, 32, 255)
TONGUE = (238, 108, 128, 255)
BLUSH = (240, 112, 124, 150)
HATCH = (214, 74, 90, 255)
TEAR = (124, 196, 250, 255)
TEAR_EDGE = (58, 132, 216, 255)
RED = (222, 48, 52, 255)
LW = 23


def bez(p0, p1, p2, n=60):
    u = np.linspace(0, 1, n)[:, None]
    p0, p1, p2 = map(np.array, (p0, p1, p2))
    return (1 - u) ** 2 * p0 + 2 * u * (1 - u) * p1 + u ** 2 * p2


def ell(cx, cy, rx, ry, a0=0, a1=360, n=140):
    a = np.radians(np.linspace(a0, a1, n))
    return np.stack([cx + rx * np.cos(a), cy + ry * np.sin(a)], 1)


def round_poly(pts, r):
    """꼭짓점을 반지름 r 만큼 둥글린 닫힌 도형."""
    pts, out = [np.array(p, float) for p in pts], []
    for i, p in enumerate(pts):
        a, b = pts[i - 1] - p, pts[(i + 1) % len(pts)] - p
        a, b = a / np.hypot(*a), b / np.hypot(*b)
        out.append(bez(p + a * r, p, p + b * r, 14))
    return np.concatenate(out)


class Face:
    def __init__(self):
        self.im = Image.new("RGBA", (N, N), (0, 0, 0, 0))

    # ------------------------------------------------------------ 기본 도구
    def mask(self, pts):
        m = Image.new("L", (N, N), 0)
        ImageDraw.Draw(m).polygon([(float(x) * S, float(y) * S) for x, y in pts], fill=255)
        return m

    def fill(self, pts, col, clip=None):
        m = self.mask(pts)
        if clip is not None:
            m = ImageChops.multiply(m, clip)
        lay = Image.new("RGBA", (N, N), col[:3] + (0,))
        lay.putalpha(m.point(lambda v: v * col[3] // 255))
        self.im.alpha_composite(lay)
        return m

    def stroke(self, pts, w=LW, col=INK, taper=0.0, clip=None):
        """둥근 끝의 매끄러운 선. taper: 양 끝을 가늘게 하는 정도 (0~1)."""
        pts = np.asarray(pts, float)
        seg = np.hypot(*np.diff(pts, axis=0).T)
        s = np.concatenate([[0], np.cumsum(seg)])
        k = max(2, int(s[-1] / 1.2))
        q = np.linspace(0, s[-1], k)
        x, y = np.interp(q, s, pts[:, 0]), np.interp(q, s, pts[:, 1])
        r = w / 2 * (1 - taper * np.abs(2 * q / s[-1] - 1) ** 2.4)
        m = Image.new("L", (N, N), 0)
        d = ImageDraw.Draw(m)
        for a, b, c in zip(x * S, y * S, r * S):
            d.ellipse((a - c, b - c, a + c, b + c), fill=255)
        if clip is not None:
            m = ImageChops.multiply(m, clip)
        self.im.paste(Image.new("RGBA", (N, N), col), (0, 0), m)

    def outline(self, pts, w=LW, col=INK):
        self.stroke(np.concatenate([pts, pts[:2]]), w, col)

    # ------------------------------------------------------------ 눈
    def arc(self, x, y=EY, w=96, h=46, up=True, lw=LW):
        """기준 표정의 반달눈. up=False 는 살포시 감은 눈."""
        s = -1 if up else 1
        self.stroke(bez((x - w, y - s * h / 2), (x, y + s * h * 1.5), (x + w, y - s * h / 2)), lw + 2, taper=0.28)

    def eye(self, x, y=EY, w=84, h=80, look=(0, 0), iris=1.0, lid=0.0, tilt=0.0, low=0.0, wet=False, star=False):
        """뜬 눈: 반달눈과 같은 윗선 + 흰자 + 큰 눈동자 + 반짝임.
        lid 윗눈꺼풀이 내려온 정도, tilt 안쪽이 내려감(+, 화남)/올라감(-, 슬픔) px, low 아랫눈꺼풀이 올라온 정도."""
        side = 1 if x < CX else -1                                     # 안쪽 방향
        top, bot = y - h + 2 * h * lid, y + h * (1 - 1.1 * low)
        dy = tilt * side
        crown = (h * 0.62) * (1 - 0.85 * min(1, lid * 1.6))            # 윗선의 둥근 정도
        ua = bez((x - w, y - h * 0.12 + (top - y + h) * 0.72 - dy), (x - w * 0.86, top - crown * 0.28 - dy * 0.6), (x, top - crown * 0.28), 30)
        ub = bez((x, top - crown * 0.28), (x + w * 0.86, top - crown * 0.28 + dy * 0.6), (x + w, y - h * 0.12 + (top - y + h) * 0.72 + dy), 30)
        up = np.concatenate([ua, ub[1:]])
        lo = np.concatenate([bez(up[-1], (x + w * 0.92, bot), (x, bot), 30), bez((x, bot), (x - w * 0.92, bot), up[0], 30)])
        shape = np.concatenate([up, lo])
        m = self.fill(shape, WHITE)
        ix, iy = x + look[0], y + 4 + look[1]
        rx, ry = 41 * iris, 54 * iris
        self.fill(ell(ix, iy, rx, ry), INK, m)
        if star:
            self.sparkle(ix, iy - ry * 0.06, 40 * iris, m)
        elif iris > 0.55:
            self.fill(ell(ix + rx * 0.30, iy - ry * 0.40, 13 * iris, 16 * iris), WHITE, m)
            self.fill(ell(ix - rx * 0.34, iy + ry * 0.42, 7 * iris, 8 * iris), WHITE, m)
        if wet:                                                        # 눈물 고임
            self.fill(ell(x, bot + 3, w * 0.74, 21), TEAR, m)
        n = len(lo)
        self.stroke(lo[int(n * 0.10):int(n * 0.90)], 13, taper=0.45)
        self.stroke(up, LW + 3, taper=0.22)

    def eyes(self, **k):
        self.eye(LX, **k)
        self.eye(RX, **k)

    def arcs(self, **k):
        self.arc(LX, **k)
        self.arc(RX, **k)

    def squint(self, w=72, h=46, y=EY):
        for x, s in ((LX, 1), (RX, -1)):
            self.stroke(np.concatenate([bez((x - s * w, y - h), (x, y - h * 0.62), (x + s * w * 0.72, y)),
                                        bez((x + s * w * 0.72, y), (x, y + h * 0.62), (x - s * w, y + h))]), LW + 2)

    # ------------------------------------------------------------ 눈썹 (안쪽 끝, 바깥 끝 높이)
    def brow(self, x, inn, out, w=64, bow=20, lw=LW):
        inn, out = (v if v > 312 else 312 - (312 - v) * 0.62 for v in (inn, out))   # 앞머리에 가리지 않게 너무 높지 않게
        s = 1 if x < CX else -1
        a, b = (x - s * w, out), (x + s * w, inn)
        self.stroke(bez(a, (x, (inn + out) / 2 - 2 * bow), b), lw, taper=0.3)

    def brows(self, inn=305, out=325, **k):
        self.brow(LX, inn, out, **k)
        self.brow(RX, inn, out, **k)

    # ------------------------------------------------------------ 입
    def mouth(self, top=125, bot=82, h=100, y=MY, sag=6, teeth=0.24, low_teeth=0, tongue=True, r=11, cx=CX):
        """기준 표정의 작은 사다리꼴 입 (모서리만 곱게 둥글림)."""
        t, b = y - h / 2, y + h / 2
        p = round_poly([(cx - top, t), (cx, t + sag), (cx + top, t), (cx + bot, b), (cx, b + sag), (cx - bot, b)], r)
        self.inside(p, cx, t, b, max(top, bot), min(top, bot) if h < 130 else bot, teeth, low_teeth, tongue)

    def inside(self, p, cx, t, b, w, wb, teeth, low_teeth, tongue):
        m = self.fill(p, MOUTH)
        h = b - t
        if tongue:
            self.fill(ell(cx, b + h * 0.10, wb * 0.72, h * 0.42), TONGUE, m)
        if teeth:
            self.fill([(cx - w - 9, t - 20), (cx + w + 9, t - 20), (cx + w + 9, t + h * teeth + 9), (cx - w - 9, t + h * teeth + 9)], WHITE, m)
        if low_teeth:
            self.fill([(cx - w, b - h * low_teeth), (cx + w, b - h * low_teeth), (cx + w, b + 20), (cx - w, b + 20)], WHITE, m)
        self.outline(p)

    def omouth(self, rx=36, ry=44, y=MY, tongue=False):
        p = ell(CX, y, rx, ry)
        m = self.fill(p, MOUTH)
        if tongue:
            self.fill(ell(CX, y + ry * 0.95, rx * 0.8, ry * 0.55), TONGUE, m)
        self.outline(p, LW - 2)

    def smile(self, w=74, h=34, y=MY - 12, cx=CX):
        self.stroke(bez((cx - w, y), (cx, y + 2 * h), (cx + w, y)), taper=0.2)

    def frown(self, w=58, h=26, y=MY + 14):
        self.stroke(bez((CX - w, y), (CX, y - 2 * h), (CX + w, y)), taper=0.2)

    def wavy(self, w=74, a=13, n=2.5, y=MY):
        x = np.linspace(-w, w, 90)
        self.stroke(np.stack([CX + x, y + a * np.sin(x / w * math.pi * n)], 1), LW - 1)

    def grit(self, w=104, h=74, y=MY, cols=5, bend=0):
        p = round_poly([(CX - w, y - h / 2 + bend), (CX, y - h / 2), (CX + w, y - h / 2 + bend), (CX + w, y + h / 2 + bend),
                        (CX, y + h / 2), (CX - w, y + h / 2 + bend)], 20)
        m = self.fill(p, WHITE)
        self.stroke([(CX - w, y + bend), (CX, y), (CX + w, y + bend)], 10, clip=m)
        for i in range(1, cols):
            x = CX - w + 2 * w * i / cols
            self.stroke([(x, y - h), (x, y + h)], 10, clip=m)
        self.outline(p)

    # ------------------------------------------------------------ 볼·눈물·효과
    def blush(self, y=606, a=1.0, hatch=True):
        for x in (LX - 40, RX + 40):
            self.fill(ell(x, y, 80, 33), BLUSH[:3] + (int(BLUSH[3] * a),))
            if hatch:
                for k in (-38, 0, 38):
                    self.stroke([(x + k - 12, y + 14), (x + k + 12, y - 14)], 7, HATCH)

    def drop(self, x, y, r=25):
        """물방울: (x, y) 는 뾰족한 위 끝."""
        c = y + r * 2.05
        p = np.concatenate([bez((x, y), (x + r * 0.25, y + r * 0.75), (x + r * 0.9, c - r * 0.42), 20), ell(x, c, r, r, -25, 205, 60),
                            bez((x - r * 0.9, c - r * 0.42), (x - r * 0.25, y + r * 0.75), (x, y), 20)])
        self.fill(p, TEAR)
        self.outline(p, 7, TEAR_EDGE)
        self.stroke(ell(x, c, r * 0.52, r * 0.52, 110, 180, 20), 6, WHITE)

    def stream(self, x, y, h, w=23):
        """눈 바로 밑에서 볼을 타고 흐르는 눈물 줄기 (아래로 갈수록 조금 넓고 끝이 둥긂)."""
        p = np.concatenate([[(x - w * 0.8, y)], bez((x - w * 0.8, y), (x - w * 0.7, y + h * 0.6), (x - w * 1.15, y + h), 20),
                            ell(x, y + h, w * 1.15, w * 1.15, 180, 0, 40), bez((x + w * 1.15, y + h), (x + w * 0.7, y + h * 0.6), (x + w * 0.8, y), 20)])
        self.fill(p, TEAR)
        self.outline(p, 7, TEAR_EDGE)
        self.stroke([(x - w * 0.25, y + h * 0.25), (x - w * 0.35, y + h * 0.75)], 7, WHITE)

    def sweat(self, x=822, y=326, r=28):
        self.drop(x, y, r)

    def vein(self, x=838, y=372, r=34):
        for a in (0, 90, 180, 270):
            c = (x + r * 1.75 * math.cos(math.radians(a + 45)), y + r * 1.75 * math.sin(math.radians(a + 45)))
            self.stroke(ell(c[0], c[1], r * 0.85, r * 0.85, a + 180, a + 270, 24), 13, RED, taper=0.25)

    def sparkle(self, x, y, r, clip=None):
        q = []
        for i in range(4):
            a, b = math.radians(90 * i - 90), math.radians(90 * i)
            q.append(bez((x + r * math.cos(a), y + r * math.sin(a)), (x, y), (x + r * math.cos(b), y + r * math.sin(b)), 14))
        self.fill(np.concatenate(q), WHITE, clip)

    def done(self):
        return self.im.resize((1024, 1024), Image.LANCZOS)


# ---------------------------------------------------------------- 표정: 이름 -> (한글, 눈썹·볼, 눈, 입, 말하는 입, 감은 눈)
def _shut(f):
    f.arcs(up=False, y=EY + 22, h=36)


E = {}


def add(name, ko, brow, eyes, mouth, talk=None, blink=_shut, over=None):
    E[name] = dict(ko=ko, brow=brow, eyes=eyes, mouth=mouth, talk=talk, blink=blink, over=over)


def seq(*fs):
    return lambda f: [g(f) for g in fs]


TALK = lambda f: f.mouth(84, 58, 74)                       # noqa: E731
SADTALK = lambda f: f.mouth(56, 84, 72, sag=-8, teeth=0)   # noqa: E731

# 기쁨
add("proud", "뿌듯", seq(lambda f: f.brows(300, 318, w=58), lambda f: f.blush()), lambda f: f.arcs(), lambda f: f.mouth(),
    lambda f: f.mouth(92, 66, 66), None)                                                        # 기준 표정
add("smile", "미소", seq(lambda f: f.brows(300, 318), lambda f: f.blush(a=0.8)), lambda f: f.eyes(), lambda f: f.smile(), TALK)
add("laugh", "폭소", seq(lambda f: f.brows(278, 300, bow=24), lambda f: f.blush()), lambda f: f.arcs(h=56), lambda f: f.mouth(136, 88, 140, y=MY + 14, teeth=0.2),
    lambda f: f.mouth(112, 78, 84), None)
add("cheer", "환호", seq(lambda f: f.brows(270, 296, bow=24), lambda f: f.blush()), lambda f: f.eyes(iris=1.14, star=False), lambda f: f.mouth(122, 80, 124, y=MY + 10, teeth=0.2), TALK)
add("excited", "반짝반짝", seq(lambda f: f.brows(272, 296, bow=24), lambda f: f.blush()), lambda f: f.eyes(iris=1.2, h=86, star=True), lambda f: f.mouth(100, 66, 92), TALK)
add("relief", "안도", seq(lambda f: f.brows(292, 322), lambda f: f.blush(a=0.8)), lambda f: f.arcs(up=False, y=EY + 6, h=46), lambda f: f.smile(58, 26), TALK, None)
add("wink", "윙크", seq(lambda f: f.brows(300, 318), lambda f: f.blush()), seq(lambda f: f.eye(LX), lambda f: f.arc(RX)), lambda f: f.mouth(92, 62, 78), lambda f: f.mouth(70, 50, 58), lambda f: f.arcs())
add("smug", "의기양양", seq(lambda f: f.brow(LX, 330, 316, bow=8), lambda f: f.brow(RX, 290, 306, bow=22)), lambda f: f.eyes(lid=0.34, look=(18, 6)),
    lambda f: f.stroke(np.concatenate([bez((430, 694), (500, 716), (560, 694)), bez((560, 694), (592, 682), (604, 656))]), taper=0.2), lambda f: f.mouth(78, 52, 56, cx=CX + 24, tongue=False))
# 보통
add("neutral", "평온", lambda f: f.brows(312, 322, bow=12), lambda f: f.eyes(), lambda f: f.smile(40, 8, y=MY), TALK)
add("talk", "말하기", lambda f: f.brows(304, 318, bow=16), lambda f: f.eyes(), TALK, lambda f: f.mouth(60, 46, 42, teeth=0, tongue=False))
add("whisper", "속삭임", lambda f: f.brows(300, 322, bow=14), lambda f: f.eyes(lid=0.12, look=(14, 0)), lambda f: f.omouth(24, 26), lambda f: f.omouth(16, 16))
add("sleep", "잠", lambda f: f.brows(316, 330, bow=12), _shut, lambda f: f.omouth(20, 22, y=MY + 4), None, None)
add("cold", "냉정", lambda f: f.brows(340, 326, bow=3), lambda f: f.eyes(lid=0.36, low=0.12, iris=0.9), lambda f: f.stroke([(472, MY), (552, MY)]), lambda f: f.mouth(56, 42, 40, teeth=0, tongue=False))
add("suspicious", "의심", seq(lambda f: f.brow(LX, 346, 326, bow=4), lambda f: f.brow(RX, 300, 312, bow=18)), lambda f: f.eyes(lid=0.36, low=0.14, look=(-24, 2), iris=0.9),
    lambda f: f.stroke(bez((460, 700), (520, 680), (566, 690)), taper=0.2), lambda f: f.mouth(54, 42, 42, teeth=0, tongue=False))
# 놀람·무서움
add("awe", "우와", seq(lambda f: f.brows(262, 284, bow=24), lambda f: f.blush(a=0.8)), lambda f: f.eyes(h=92, w=88, iris=1.1), lambda f: f.omouth(44, 52, tongue=True), lambda f: f.omouth(32, 34))
add("shock", "충격", lambda f: f.brows(258, 286, bow=20), lambda f: f.eyes(h=94, w=88, iris=0.42), lambda f: f.mouth(56, 74, 108, y=MY + 12, sag=-6, teeth=0), lambda f: f.omouth(30, 34),)
add("fear", "공포", lambda f: f.brows(268, 326, bow=8), lambda f: f.eyes(h=88, iris=0.5, tilt=-10), lambda f: f.wavy(88, 14, 2.5), lambda f: f.grit(84, 60, cols=4, bend=6),
    over=lambda f: f.sweat())
add("scream", "비명", lambda f: f.brows(250, 300, bow=16), lambda f: f.eyes(h=96, w=90, iris=0.4), lambda f: f.mouth(84, 112, 176, y=MY + 34, sag=-8, teeth=0.13), lambda f: f.mouth(72, 92, 116, y=MY + 12, sag=-8, teeth=0.16),
    lambda f: f.squint(), over=lambda f: f.sweat(826, 318, 31))
add("worried", "걱정", lambda f: f.brows(278, 330, bow=8), lambda f: f.eyes(tilt=-10, look=(-10, 4)), lambda f: f.wavy(62, 12, 1.5), SADTALK, over=lambda f: f.sweat())
add("flustered", "당황", seq(lambda f: f.brows(272, 318, bow=10), lambda f: f.blush()), lambda f: f.eyes(h=88, iris=0.62, look=(16, 0)), lambda f: f.wavy(80, 14, 2.5), lambda f: f.mouth(92, 82, 62, teeth=0), over=lambda f: f.sweat())
add("shy", "부끄러움", seq(lambda f: f.brows(282, 322, bow=10), lambda f: f.blush(a=1.35)), lambda f: f.eyes(lid=0.14, look=(26, 14)), lambda f: f.wavy(46, 10, 1.5), lambda f: f.mouth(52, 40, 44, teeth=0))
# 슬픔
add("calm_sad", "슬픔", lambda f: f.brows(280, 330, bow=8), lambda f: f.eyes(lid=0.16, tilt=-14, look=(0, 16)), lambda f: f.frown(), SADTALK)
add("teary", "울먹", seq(lambda f: f.brows(274, 330, bow=8), lambda f: f.blush(a=0.7, hatch=False)), lambda f: f.eyes(tilt=-12, iris=1.12, wet=True), lambda f: f.wavy(58, 12, 1.5), SADTALK,
    over=lambda f: [f.drop(x, EY + 84, 21) for x in (LX, RX)])
add("cry", "엉엉", seq(lambda f: f.brows(268, 328, bow=8), lambda f: f.blush(a=0.8, hatch=False)), lambda f: [f.stream(x, EY + 18, 178) for x in (LX, RX)] + [f.arcs(up=False, y=EY, h=44)],
    lambda f: f.mouth(74, 104, 112, y=MY + 12, sag=-12, teeth=0.16), lambda f: f.mouth(60, 84, 74, sag=-10, teeth=0), None)
add("tearsmile", "울며 웃음", seq(lambda f: f.brows(276, 322, bow=12), lambda f: f.blush()), lambda f: f.arcs(), lambda f: f.mouth(104, 72, 84), TALK, None,
    over=lambda f: [f.drop(x, EY + 34, 23) for x in (LX, RX)])
# 화남·힘줌
add("determined", "결의", lambda f: f.brows(352, 304, bow=4, w=70, lw=LW + 4), lambda f: f.eyes(lid=0.2, tilt=16), lambda f: f.stroke(bez((458, MY + 2), (512, MY - 8), (566, MY - 6)), taper=0.15), lambda f: f.mouth(80, 62, 60, tongue=False))
add("angry", "화남", lambda f: f.brows(362, 296, bow=2, w=74, lw=LW + 5), lambda f: f.eyes(lid=0.2, tilt=22, iris=0.86), lambda f: f.frown(66, 22), lambda f: f.mouth(76, 96, 80, sag=-8, tongue=False), over=lambda f: f.vein())
add("rage", "격노", lambda f: f.brows(368, 282, bow=0, w=80, lw=LW + 7), lambda f: f.eyes(lid=0.18, tilt=26, iris=0.56), lambda f: f.mouth(98, 122, 138, y=MY + 18, sag=-8, teeth=0.18, low_teeth=0.24), lambda f: f.grit(104, 76, bend=8), over=lambda f: f.vein(840, 368, 40))
add("sulky", "뾰로통", seq(lambda f: f.brows(342, 308, bow=6), lambda f: f.blush()), lambda f: f.eyes(lid=0.24, tilt=8, look=(-24, 2)), lambda f: f.frown(34, 20), lambda f: f.omouth(24, 24))
add("grit", "이 악물기", lambda f: f.brows(356, 300, bow=2, w=70, lw=LW + 3), lambda f: f.squint(), lambda f: f.grit(), lambda f: f.grit(88, 60, cols=4), None, over=lambda f: f.sweat(822, 326, 26))
add("pain", "아픔", lambda f: f.brows(284, 334, bow=6), lambda f: f.squint(), lambda f: f.mouth(74, 98, 84, sag=-10, teeth=0.22), lambda f: f.grit(84, 60, cols=4, bend=6), None,
    over=lambda f: [f.drop(LX - 74, EY + 56, 17), f.drop(RX + 74, EY + 56, 17)])
add("dizzy", "어질어질", lambda f: f.brows(286, 326, bow=8), lambda f: [f.stroke([(x + a * 3.05 * math.cos(a * 0.72), EY + a * 3.05 * math.sin(a * 0.72)) for a in np.linspace(1, 24, 160)], LW - 7) for x in (LX, RX)],
    lambda f: f.wavy(78, 14, 2.5), lambda f: f.omouth(30, 30), None)

# 앞편 장면 코드에서 쓰던 이름
ALIAS = {"happy": "smile", "joy": "laugh", "sad": "calm_sad", "ashamed": "calm_sad", "furious": "rage"}


def talk(who, face, t0, t1, seed=0):
    """장면 do 목록에 더할 표정 이벤트: t0~t1 초 동안 말하는 입 + 가끔 깜빡임, 끝나면 기본 얼굴로 돌아옴.
    face 는 person 까지 붙인 이름 (예: "sz_jaechae_worried"). 말하는 사람의 대사 구간에만 쓰기."""
    import random
    r, out, t, op = random.Random("%s%s%s" % (who, t0, seed)), [], t0, True
    blink = t0 + r.uniform(1.2, 2.2)
    while t < t1 - 0.08:
        v = "_t" if op else ""
        if not op and t > blink:
            v, blink = "_b", t + r.uniform(1.8, 3.2)
        out.append(dict(who=who, do="face", face=face + v, at=round(t, 3)))
        t += r.choice((3, 4, 5)) / 24 if op else r.choice((2, 3, 3)) / 24
        op = not op
    return out + [dict(who=who, do="face", face=face, at=round(t1, 3))]


def draw(name, var=""):
    e, f = E[name], Face()
    e["brow"](f)
    (e["blink"] if var == "b" and e["blink"] else e["eyes"])(f)
    (e["talk"] if var == "t" and e["talk"] else e["mouth"])(f)
    if e["over"]:
        e["over"](f)
    return f.done()


def _save(a):
    d, n, v = a
    draw(n, v).save(os.path.join(d, "rb_%s%s.png" % (n, "_" + v if v else "")))


def main():
    d = os.path.join(sys.argv[1], "assets", "generated", "faces")
    os.makedirs(d, exist_ok=True)
    only = os.environ.get("RB_VAR")
    with Pool(min(4, os.cpu_count())) as p:
        p.map(_save, [(d, n, v) for n in E for v in ([only.strip("-")] if only else ("", "t", "b"))], chunksize=1)
    n = 0
    for spec in sys.argv[2:]:
        pre, who = spec.split(":")
        for w in who.split(","):
            for k, src in [(k, k) for k in E] + list(ALIAS.items()):
                for v in ("", "_t", "_b"):
                    shutil.copyfile("%s/rb_%s%s.png" % (d, src, v), "%s/%s_%s_%s%s.png" % (d, pre, w, k, v))
                    n += 1
    print("rb faces:", len(E), "x3 | copies:", n, "->", d)


if __name__ == "__main__":
    main()

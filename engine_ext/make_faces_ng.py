# -*- coding: utf-8 -*-
"""9편 현실감 있는 표정 라이브러리 (코드로 직접 그림, 상업용 안전).

코르소 요청 (9편부터): 표정을 더 현실감 있게. -> 만화 동그라미 눈 대신
  아몬드형 눈(흰자 + 그라데이션 홍채 + 동공 + 반사광 2개), 두꺼운 윗눈꺼풀 선 + 쌍꺼풀 주름, 아래 속눈썹 선,
  결이 있는 눈썹(가는 털 획), 코 그림자와 콧볼, 윗입술/아랫입술 색, 볼 홍조, 눈 밑 그늘, 주름(나이).
<engine>/assets/generated/faces/ng_<이름>.png (1024x1024, 투명) 로 저장. 4배로 그려 줄여서 가장자리가 매끈함.

    python make_faces_ng.py <engine_root> [sheet.jpg]
"""
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

S = 4
N = 1024 * S
LX, RX, EY = 352, 672, 488          # 눈 중심 (1024 기준)


def P(*v):
    return [int(round(a * S)) for a in v]


def rgba(h, a=255):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (a,)


def bez(p0, p1, p2, n=40):
    out = []
    for i in range(n + 1):
        t = i / n
        out.append(((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
                    (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]))
    return out


class Face:
    def __init__(self, spec):
        self.sp = spec
        self.im = Image.new("RGBA", (N, N), (0, 0, 0, 0))
        self.ink = rgba(spec.get("ink", "#2a1c18"))
        self.iris = spec.get("iris", "#4a2e1c")
        self.brow_c = rgba(spec.get("brow", "#2a1c16"))
        self.lip = spec.get("lip", "#c4706a")
        self.rng = random.Random(spec.get("seed", 1))

    def layer(self):
        return Image.new("RGBA", (N, N), (0, 0, 0, 0))

    def comp(self, lay, blur=0):
        if blur:
            lay = lay.filter(ImageFilter.GaussianBlur(blur * S))
        self.im.alpha_composite(lay)

    # ------------------------------------------------------------ 눈
    def eye(self, cx, cy, side, open_=1.0, look=(0, 0), wide=0.0, lid_tilt=0.0, low_lift=0.0, pupil=1.0, wet=False,
            squint=0.0):
        """side: 1 = 화면 왼쪽 눈, -1 = 오른쪽. open_: 0 감음 ~ 1 보통 ~ 1.3 크게. wide: 흰자가 위아래로 보임.
        lid_tilt: + 면 바깥쪽이 처짐(슬픔). squint: 아래 눈꺼풀이 올라감 (웃음/의심)."""
        w, h = 112, 50 * open_ + 18 * wide
        inner = cx + side * w * 0.95       # 코 쪽 끝
        outer = cx - side * w * 1.0
        ty = cy - h * 0.95 - 6
        top = bez((outer, cy + 4 + lid_tilt * 18), (cx - side * w * 0.15, ty - h * 0.55), (inner, cy + 6))
        by = cy + h * 0.85 - squint * 36 - low_lift * 20
        bot = bez((inner, cy + 6), (cx - side * w * 0.05, by + h * 0.35), (outer, cy + 4 + lid_tilt * 18))
        poly = top + bot
        if open_ < 0.12:                                    # 감은 눈: 아래로 휜 속눈썹 선
            lay = self.layer()
            d = ImageDraw.Draw(lay)
            line = bez((outer, cy + 8), (cx, cy + 34), (inner, cy + 10))
            d.line([tuple(P(*p)) for p in line], fill=self.ink, width=10 * S, joint="curve")
            for k in range(4):
                u = 0.12 + k * 0.1
                x, y = line[int(u * 40)]
                d.line(P(x, y, x - side * 18, y + 18), fill=self.ink, width=4 * S)
            self.comp(lay)
            return
        mask = Image.new("L", (N, N), 0)
        ImageDraw.Draw(mask).polygon([tuple(P(*p)) for p in poly], fill=255)
        # 흰자 (살짝 회색 그라데이션, 위가 그늘)
        white = Image.new("RGBA", (N, N), rgba("#f4f0ec"))
        sh = self.layer()
        ImageDraw.Draw(sh).ellipse(P(cx - w * 1.2, ty - h * 0.9, cx + w * 1.2, cy + h * 0.1), fill=rgba("#b8a8a4", 150))
        white.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14 * S)))
        if wet:
            rim = self.layer()
            ImageDraw.Draw(rim).ellipse(P(cx - w, by - 18, cx + w, by + 22), fill=rgba("#e89a9a", 140))
            white.alpha_composite(rim.filter(ImageFilter.GaussianBlur(8 * S)))
        # 홍채 (그라데이션 + 방사 무늬 + 테두리) + 동공 + 반사광
        ix, iy = cx + look[0] * 40, cy + look[1] * 22 + 2
        ir = 46 if wide < 0.5 else 40
        ir = ir * (0.9 if open_ < 0.7 else 1.0)
        iris = self.layer()
        di = ImageDraw.Draw(iris)
        base = rgba(self.iris)
        for k in range(12):
            r = ir * (1 - k / 12)
            f = 0.55 + 0.6 * k / 12
            col = tuple(min(255, int(c * f)) for c in base[:3]) + (255,)
            di.ellipse(P(ix - r, iy - r, ix + r, iy + r), fill=col)
        for k in range(36):                                  # 방사 무늬
            a = 2 * math.pi * k / 36 + self.rng.uniform(-0.05, 0.05)
            r0, r1 = ir * 0.4, ir * 0.92
            c = tuple(min(255, int(v * self.rng.uniform(0.7, 1.4))) for v in base[:3]) + (120,)
            di.line(P(ix + r0 * math.cos(a), iy + r0 * math.sin(a), ix + r1 * math.cos(a), iy + r1 * math.sin(a)), fill=c,
                    width=3 * S)
        di.ellipse(P(ix - ir, iy - ir, ix + ir, iy + ir), outline=rgba("#1a1210", 230), width=5 * S)
        pr = ir * 0.42 * pupil
        di.ellipse(P(ix - pr, iy - pr, ix + pr, iy + pr), fill=rgba("#0c0808"))
        # 윗눈꺼풀이 드리우는 그림자 (홍채 위쪽)
        shd = self.layer()
        ImageDraw.Draw(shd).ellipse(P(cx - w * 1.3, ty - h, cx + w * 1.3, cy - h * 0.25), fill=rgba("#000000", 110))
        iris.alpha_composite(shd.filter(ImageFilter.GaussianBlur(10 * S)))
        hl = self.layer()
        dh = ImageDraw.Draw(hl)
        dh.ellipse(P(ix - ir * 0.55, iy - ir * 0.62, ix - ir * 0.15, iy - ir * 0.22), fill=(255, 255, 255, 240))
        dh.ellipse(P(ix + ir * 0.3, iy + ir * 0.28, ix + ir * 0.5, iy + ir * 0.48), fill=(255, 255, 255, 170))
        iris.alpha_composite(hl)
        white.alpha_composite(iris)
        eye = self.layer()
        eye.paste(white, (0, 0), mask)
        self.comp(eye)
        lay = self.layer()
        d = ImageDraw.Draw(lay)
        # 윗눈꺼풀 선 (가운데가 두껍게, 바깥 끝은 살짝 빠져나간 속눈썹)
        pts = [tuple(P(*p)) for p in top]
        for i in range(len(pts) - 1):
            u = i / (len(pts) - 1)
            wd = int((6 + 9 * math.sin(math.pi * min(1, u * 1.2))) * S)
            d.line([pts[i], pts[i + 1]], fill=self.ink, width=max(S * 3, wd))
        ox, oy = top[0]
        d.line(P(ox, oy, ox - side * 20, oy - 10), fill=self.ink, width=7 * S)
        for k in range(3):                                   # 바깥 속눈썹 몇 가닥
            x, y = top[2 + k * 3]
            d.line(P(x, y, x - side * 16, y - 14 - k * 2), fill=self.ink, width=4 * S)
        # 아래 눈꺼풀: 가는 선 (바깥쪽 반만)
        bp = [tuple(P(*p)) for p in bot[18:]]
        d.line(bp, fill=self.ink[:3] + (150,), width=4 * S, joint="curve")
        # 쌍꺼풀 주름
        crease = bez((outer + side * 14, cy - h * 0.5 + lid_tilt * 10), (cx - side * w * 0.1, ty - h * 0.95 - 10),
                     (inner - side * 18, cy - h * 0.55))
        d.line([tuple(P(*p)) for p in crease], fill=self.ink[:3] + (90,), width=4 * S, joint="curve")
        self.comp(lay, 0.6)
        # 눈 밑 그늘
        if self.sp.get("tired") or wet:
            u = self.layer()
            ImageDraw.Draw(u).ellipse(P(cx - w * 0.9, by + 10, cx + w * 0.8, by + 42), fill=rgba("#8a5a5a", 60))
            self.comp(u, 8)

    def eyes(self, **kw):
        self.eye(LX, EY, 1, **{k: (v[0] if isinstance(v, list) else v) for k, v in kw.items()})
        self.eye(RX, EY, -1, **{k: (v[1] if isinstance(v, list) else v) for k, v in kw.items()})

    # ------------------------------------------------------------ 눈썹 (털 획)
    def brow(self, cx, cy, side, raise_=0.0, inner_up=0.0, inner_down=0.0, thick=1.0):
        w = 150
        inner = (cx + side * w * 0.55, cy - raise_ * 26 - inner_up * 34 + inner_down * 30)
        outer = (cx - side * w * 0.6, cy - raise_ * 26 + 14 + inner_up * 8 - inner_down * 10)
        mid = (cx - side * w * 0.1, cy - raise_ * 30 - 22 + inner_down * 8)
        path = bez(inner, mid, outer, 60)
        lay = self.layer()
        d = ImageDraw.Draw(lay)
        # 바탕 (부드러운 덩어리, 안쪽이 두껍고 끝이 가늘게)
        for i in range(len(path) - 1):
            u = i / (len(path) - 1)
            wd = (20 - 13 * u) * thick
            d.line([tuple(P(*path[i])), tuple(P(*path[i + 1]))], fill=self.brow_c[:3] + (150,), width=int(wd * S))
        self.comp(lay, 2.5)
        lay = self.layer()
        d = ImageDraw.Draw(lay)
        for k in range(70):                                  # 털 획: 안쪽은 위로 서고 바깥은 눕는다
            u = self.rng.uniform(0, 1)
            i = int(u * (len(path) - 1))
            x, y = path[i]
            wd = (20 - 13 * u) * thick
            y += self.rng.uniform(-wd / 2, wd / 2)
            ang = math.radians(-70 + 55 * u) if side == 1 else math.radians(-110 - 55 * u)
            L = self.rng.uniform(10, 18)
            d.line(P(x, y, x + math.cos(ang) * L, y + math.sin(ang) * L), fill=self.brow_c[:3] + (200,), width=3 * S)
        self.comp(lay, 0.4)

    def brows(self, y=372, **kw):
        self.brow(LX + 8, y, 1, **{k: (v[0] if isinstance(v, list) else v) for k, v in kw.items()})
        self.brow(RX - 8, y, -1, **{k: (v[1] if isinstance(v, list) else v) for k, v in kw.items()})

    # ------------------------------------------------------------ 코, 볼, 주름
    def nose(self):
        lay = self.layer()
        d = ImageDraw.Draw(lay)
        d.line([tuple(P(*p)) for p in bez((524, 470), (548, 560), (540, 612))], fill=rgba("#8a5040", 70), width=12 * S)
        self.comp(lay, 7)
        lay = self.layer()
        d = ImageDraw.Draw(lay)
        for sx in (-1, 1):                                   # 콧볼 + 콧구멍
            d.arc(P(512 + sx * 36 - 22, 600, 512 + sx * 36 + 22, 640), 200 if sx < 0 else 270, 300 if sx < 0 else 340,
                  fill=rgba("#7a4436", 160), width=5 * S)
            d.ellipse(P(512 + sx * 22 - 9, 624, 512 + sx * 22 + 9, 636), fill=rgba("#5a2e26", 140))
        d.line([tuple(P(*p)) for p in bez((490, 634), (512, 644), (534, 634))], fill=rgba("#7a4436", 90), width=4 * S)
        self.comp(lay, 1.2)
        hl = self.layer()
        ImageDraw.Draw(hl).ellipse(P(500, 540, 520, 600), fill=(255, 245, 235, 60))
        self.comp(hl, 5)

    def cheeks(self, a=60, col="#e08080"):
        lay = self.layer()
        d = ImageDraw.Draw(lay)
        for x in (LX - 30, RX + 30):
            d.ellipse(P(x - 80, 560, x + 80, 650), fill=rgba(col, a))
        self.comp(lay, 26)

    def wrinkles(self, n=1.0):
        lay = self.layer()
        d = ImageDraw.Draw(lay)
        c = rgba("#7a4a3a", int(110 * n))
        for k in range(3):                                   # 이마
            y = 262 + k * 22
            d.line([tuple(P(*p)) for p in bez((380, y + 6), (512, y - 6), (644, y + 6))], fill=c, width=4 * S)
        for x, s in ((LX - 120, 1), (RX + 120, -1)):         # 눈가 잔주름
            for k in range(3):
                d.line(P(x, EY - 10 + k * 16, x - s * 26, EY - 20 + k * 22), fill=c, width=3 * S)
        for x, s in ((452, 1), (572, -1)):                   # 팔자 주름
            d.line([tuple(P(*p)) for p in bez((x + s * 8, 640), (x - s * 26, 690), (x - s * 14, 740))], fill=c, width=5 * S)
        self.comp(lay, 1.0)

    # ------------------------------------------------------------ 입
    def mouth(self, kind="neutral", open_=0.0, smile=0.0, w=1.0):
        cx, cy = 512, 728
        mw = 84 * w
        lay = self.layer()
        d = ImageDraw.Draw(lay)
        lip = rgba(self.lip)
        dark = rgba("#4a1c1e")
        lc = (cx - mw, cy - smile * 18 + (14 if kind == "sad" else 0))
        rc = (cx + mw, cy - smile * 18 + (14 if kind == "sad" else 0))
        if open_ > 0.05:
            oh = 70 * open_
            top = bez(lc, (cx, cy - 26 - oh * 0.25), rc)
            bot = bez(rc, (cx, cy + oh * 1.4), lc)
            d.polygon([tuple(P(*p)) for p in top + bot], fill=dark)
            if open_ > 0.3:                                   # 윗니
                tt = bez((cx - mw * 0.7, cy - 12 - oh * 0.1), (cx, cy - 20 - oh * 0.2), (cx + mw * 0.7, cy - 12 - oh * 0.1))
                tb = bez((cx + mw * 0.65, cy - 2), (cx, cy + 6), (cx - mw * 0.65, cy - 2))
                d.polygon([tuple(P(*p)) for p in tt + tb], fill=rgba("#efe8e0"))
                d.ellipse(P(cx - mw * 0.5, cy + oh * 0.55, cx + mw * 0.5, cy + oh * 1.15), fill=rgba("#b85a5e"))   # 혀
            # 입술 (위 얇게, 아래 도톰)
            d.line([tuple(P(*p)) for p in top], fill=lip, width=9 * S, joint="curve")
            d.line([tuple(P(*p)) for p in bot], fill=lip, width=12 * S, joint="curve")
        else:
            # 다문 입: 아랫입술 색 덩어리 + 윗입술 + 가운데 선
            low = bez((cx - mw * 0.8, cy + 2), (cx, cy + 34 - smile * 8), (cx + mw * 0.8, cy + 2))
            d.polygon([tuple(P(*p)) for p in low], fill=lip)
            up = bez(lc, (cx, cy - 24), rc)
            d.polygon([tuple(P(*p)) for p in up + [(cx + mw * 0.5, cy), (cx - mw * 0.5, cy)]], fill=tuple(int(c * 0.86) for c in lip[:3]) + (255,))
            mid = bez(lc, (cx, cy + 6 + smile * 10 - (10 if kind == "sad" else 0)), rc)
            d.line([tuple(P(*p)) for p in mid], fill=dark, width=6 * S, joint="curve")
            for p in (lc, rc):
                d.ellipse(P(p[0] - 5, p[1] - 5, p[0] + 5, p[1] + 5), fill=dark)
        self.comp(lay, 0.7)
        hl = self.layer()
        ImageDraw.Draw(hl).ellipse(P(cx - 28, cy + 12, cx + 20, cy + 22), fill=(255, 240, 240, 70 if open_ < 0.05 else 0))
        self.comp(hl, 3)

    def tears(self, n=1.0):
        lay = self.layer()
        d = ImageDraw.Draw(lay)
        for x, s in ((LX + 30, 1), (RX - 30, -1)):
            pts = bez((x, EY + 40), (x - s * 8, EY + 130), (x - s * 2, EY + 90 + 160 * n))
            d.line([tuple(P(*p)) for p in pts], fill=(200, 225, 255, 170), width=10 * S, joint="curve")
            d.line([tuple(P(p[0] - 3, p[1])) for p in pts], fill=(255, 255, 255, 150), width=3 * S, joint="curve")
        self.comp(lay, 0.6)

    def sweat(self):
        lay = self.layer()
        d = ImageDraw.Draw(lay)
        d.ellipse(P(772, 300, 798, 346), fill=(210, 230, 255, 150))
        d.ellipse(P(778, 306, 786, 318), fill=(255, 255, 255, 200))
        self.comp(lay, 0.6)

    def save(self, path):
        self.im.resize((1024, 1024), Image.LANCZOS).save(path)


# ------------------------------------------------------------------ 표정 (사람마다 spec 으로 색/나이)
def X_neutral(f):
    f.brows(); f.eyes(); f.nose(); f.cheeks(35); f.mouth()


def X_calm_sad(f):
    f.brows(inner_up=0.6); f.eyes(open_=0.85, lid_tilt=0.5, look=(0, 0.2)); f.nose(); f.cheeks(30); f.mouth("sad")


def X_fear(f):
    f.brows(raise_=0.8, inner_up=0.9); f.eyes(open_=1.15, wide=0.7, pupil=0.75); f.nose(); f.cheeks(18); f.mouth(open_=0.25, w=0.8)
    f.sweat()


def X_terror(f):
    f.brows(raise_=1.2, inner_up=1.2); f.eyes(open_=1.25, wide=1.0, pupil=0.6); f.nose(); f.cheeks(10); f.mouth(open_=0.95, w=0.85)


def X_scream(f):
    f.brows(raise_=1.1, inner_up=1.3); f.eyes(open_=1.2, wide=0.9, pupil=0.6, squint=0.1); f.nose(); f.mouth(open_=1.3, w=1.05)


def X_cry(f):
    f.brows(inner_up=1.2); f.eyes(open_=0.75, lid_tilt=0.8, wet=True, look=(0, 0.25)); f.nose(); f.cheeks(80, "#e06a6a")
    f.mouth("sad", open_=0.18, w=0.9); f.tears(1.0)


def X_teary(f):
    f.brows(inner_up=1.0); f.eyes(open_=0.95, lid_tilt=0.5, wet=True); f.nose(); f.cheeks(70, "#e07070"); f.mouth("sad")
    f.tears(0.45)


def X_shock(f):
    f.brows(raise_=1.1); f.eyes(open_=1.2, wide=0.8, pupil=0.7); f.nose(); f.cheeks(20); f.mouth(open_=0.45, w=0.7)


def X_worried(f):
    f.brows(inner_up=0.9, raise_=0.2); f.eyes(open_=0.95, lid_tilt=0.3, look=(0.4, 0)); f.nose(); f.cheeks(30)
    f.mouth("sad", w=0.85)


def X_hush(f):            # 이 악물고 숨죽임 (결심 + 공포)
    f.brows(inner_down=0.6, raise_=0.1); f.eyes(open_=1.0, wide=0.3, pupil=0.8); f.nose(); f.cheeks(20); f.mouth(w=0.8)


def X_listen(f):          # 귀 기울임 (곁눈)
    f.brows(raise_=0.4, inner_up=0.4); f.eyes(open_=1.0, look=(-0.7, 0)); f.nose(); f.cheeks(30); f.mouth(w=0.85)


def X_smile(f):           # 부드러운 미소
    f.brows(raise_=0.2); f.eyes(open_=0.8, squint=0.35); f.nose(); f.cheeks(70); f.mouth(smile=1.0)


def X_creepy(f):          # 깜빡이지 않는 눈 + 입꼬리만 올린 미소 (가짜일지 모르는 엄마)
    f.brows(raise_=0.15); f.eyes(open_=1.1, wide=0.45, pupil=1.35, look=(0, 0)); f.nose(); f.cheeks(12); f.mouth(smile=1.4, w=1.1)


def X_whisper(f):         # 속삭임 (입을 조금 벌리고, 눈은 그대로)
    f.brows(raise_=0.1); f.eyes(open_=1.05, wide=0.35, pupil=1.3); f.nose(); f.cheeks(12); f.mouth(open_=0.2, smile=0.6, w=0.8)


def X_sleep(f):
    f.brows(); f.eyes(open_=0.0); f.nose(); f.cheeks(40); f.mouth()


def X_eyes_closed_tight(f):
    f.brows(inner_down=0.5, inner_up=0.4); f.eyes(open_=0.0); f.nose(); f.cheeks(50); f.mouth("sad", w=0.8)


def X_longing(f):         # 그리움 (할아버지: 젖은 눈 + 떨리는 미소)
    f.brows(inner_up=1.0); f.eyes(open_=0.85, lid_tilt=0.6, wet=True); f.nose(); f.cheeks(50); f.mouth(smile=0.4); f.tears(0.3)


def X_blank(f):           # 넋 나간 얼굴
    f.brows(); f.eyes(open_=0.95, pupil=0.85, look=(0, 0.1)); f.nose(); f.cheeks(15); f.mouth(open_=0.08, w=0.8)


EXPR = {k[2:]: v for k, v in globals().items() if k.startswith("X_")}

# 사람마다 홍채/눈썹/입술 색, 나이 (주름)
PEOPLE = {
    "sy": dict(iris="#5a3820", brow="#2a1a14", lip="#c86e6a", seed=3),                     # 서연
    "dy": dict(iris="#4a2e1a", brow="#3a2618", lip="#d07a72", seed=5),                     # 도윤
    "mom": dict(iris="#3e2a1c", brow="#241612", lip="#b8605e", seed=7, tired=True),         # 엄마
    "gp": dict(iris="#3a2a20", brow="#8a8278", lip="#a8665e", seed=9, old=True, tired=True),  # 할아버지
    "vil": dict(iris="#3e2c20", brow="#2a2018", lip="#a8645c", seed=11),                    # 마을 사람
}


def main():
    eng = sys.argv[1]
    out = os.path.join(eng, "assets", "generated", "faces")
    os.makedirs(out, exist_ok=True)
    names = []
    for who, spec in PEOPLE.items():
        for k, fn in EXPR.items():
            f = Face(spec)
            if spec.get("old"):
                f.wrinkles()
            fn(f)
            nm = "ng_%s_%s" % (who, k)
            f.save(os.path.join(out, nm + ".png"))
            names.append(nm)
    print("faces", len(names))
    if len(sys.argv) > 2:
        sheet(out, sys.argv[2], [n for n in names if n.startswith("ng_sy_")] + ["ng_mom_creepy", "ng_mom_whisper", "ng_gp_longing",
                                                                                 "ng_dy_fear"])


def sheet(d, path, names):
    cols = 6
    rows = (len(names) + cols - 1) // cols
    sh = Image.new("RGB", (cols * 260, rows * 260), (230, 230, 230))
    for i, n in enumerate(names):
        tile = Image.new("RGBA", (256, 256), (242, 206, 172, 255))
        im = Image.open(os.path.join(d, n + ".png")).resize((256, 256), Image.LANCZOS)
        tile.alpha_composite(im)
        sh.paste(tile.convert("RGB"), ((i % cols) * 260, (i // cols) * 260))
    sh.save(path, quality=90)


if __name__ == "__main__":
    main()

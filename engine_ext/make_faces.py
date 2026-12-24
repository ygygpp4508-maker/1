# -*- coding: utf-8 -*-
"""오리지널 표정 라이브러리 (코드로 직접 그림, 상업용 안전).

엔진 얼굴(assets/generated/faces)과 같은 만화 스타일(굵은 검정 선, 흰 눈)로 새 표정을 그려
<engine>/assets/generated/faces/kg_<이름>.png (1024x1024, 투명 배경) 로 저장한다. 어떤 영상에서도
a.face(t, "kg_battlecry") 처럼 쓸 수 있다.

    python make_faces.py <engine_root> [sheet.jpg]
"""
import math
import os
import sys

from PIL import Image, ImageDraw

S = 4                    # 4배로 그린 뒤 줄여서 선을 매끄럽게
N = 1024 * S
INK = (22, 22, 22, 255)
WHITE = (255, 255, 255, 255)
TEAR = (110, 180, 245, 255)
TEAR_EDGE = (50, 120, 210, 255)
RED = (225, 40, 40, 255)
BLUSH = (240, 120, 130, 150)
MOUTH = (70, 18, 28, 255)
TONGUE = (235, 110, 130, 255)
LW = 22 * S              # 기본 선 굵기

LX, RX, EY = 335, 665, 470          # 눈 위치 (1024 기준)


def P(*v):
    return [int(round(a * S)) for a in v]


class Face:
    def __init__(self):
        self.im = Image.new("RGBA", (N, N), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)

    # ---------------------------------------------------------------- 눈
    def eye(self, cx, cy, rx=118, ry=105, pupil=30, px=0, py=0, lid=None, lid_angle=0.0, low=None):
        """흰 타원 눈 + 검은 동공. lid: 윗눈꺼풀이 덮는 높이(0~1), lid_angle: 눈꺼풀 기울기(도)."""
        box = P(cx - rx, cy - ry, cx + rx, cy + ry)
        eye = Image.new("RGBA", (N, N), (0, 0, 0, 0))
        e = ImageDraw.Draw(eye)
        e.ellipse(box, fill=WHITE, outline=INK, width=LW)
        if pupil:
            e.ellipse(P(cx + px - pupil, cy + py - pupil, cx + px + pupil, cy + py + pupil), fill=INK)
        mask = Image.new("L", (N, N), 0)
        m = ImageDraw.Draw(mask)
        m.ellipse(box, fill=255)
        cut = Image.new("L", (N, N), 0)
        c = ImageDraw.Draw(cut)
        if lid:
            yl = cy - ry + 2 * ry * lid
            t = math.tan(math.radians(lid_angle)) * rx
            c.polygon(P(cx - rx - 40, cy - ry - 60, cx + rx + 40, cy - ry - 60, cx + rx + 40, yl + t, cx - rx - 40, yl - t),
                      fill=255)
        if low:
            yl = cy + ry - 2 * ry * low
            c.rectangle(P(cx - rx - 40, yl, cx + rx + 40, cy + ry + 60), fill=255)
        keep = Image.composite(Image.new("L", (N, N), 0), mask, cut)
        out = Image.new("RGBA", (N, N), (0, 0, 0, 0))
        out.paste(eye, (0, 0), keep)
        self.im.alpha_composite(out)
        if lid:
            yl = cy - ry + 2 * ry * lid
            t = math.tan(math.radians(lid_angle)) * rx
            self._clip_line(cx, cy, rx, ry, (cx - rx - 10, yl - t), (cx + rx + 10, yl + t))
        if low:
            yl = cy + ry - 2 * ry * low
            self._clip_line(cx, cy, rx, ry, (cx - rx - 10, yl), (cx + rx + 10, yl))

    def _clip_line(self, cx, cy, rx, ry, a, b):
        """타원 안쪽 부분만 선을 긋는다 (눈꺼풀 선)."""
        pts = []
        for i in range(201):
            u = i / 200
            x, y = a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                pts.append((x, y))
        if len(pts) > 1:
            self.d.line([tuple(P(*p)) for p in (pts[0], pts[-1])], fill=INK, width=LW)

    def arc_eye(self, cx, cy, w=100, h=55, up=True):
        """^^ 처럼 웃는 눈 (up=True) 또는 감은 눈."""
        if up:
            self.d.arc(P(cx - w, cy - h, cx + w, cy + h * 1.6), 200, 340, fill=INK, width=LW)
        else:
            self.d.arc(P(cx - w, cy - h * 1.6, cx + w, cy + h), 20, 160, fill=INK, width=LW)

    def squint(self, cx, cy, left=True, w=80, h=55):
        """> < 눈."""
        s = 1 if left else -1
        self.d.line(P(cx - s * w, cy - h, cx + s * w * 0.6, cy, cx - s * w, cy + h), fill=INK, width=LW, joint="curve")

    # ---------------------------------------------------------------- 눈썹
    def brow(self, cx, cy, ang=0.0, w=120, lift=0, side=1, curve=0):
        """ang>0: 안쪽이 내려감(화남). side: 왼눈 1, 오른눈 -1."""
        dy = math.tan(math.radians(ang)) * w / 2
        x0, x1 = cx - w / 2, cx + w / 2
        inner_left = side == 1
        y0 = cy - lift + (-dy if inner_left else dy)
        y1 = cy - lift + (dy if inner_left else -dy)
        if curve:
            pts = [(x0 + (x1 - x0) * u, y0 + (y1 - y0) * u - curve * math.sin(math.pi * u)) for u in
                   [i / 20 for i in range(21)]]
            self.d.line([tuple(P(*p)) for p in pts], fill=INK, width=LW + 4 * S, joint="curve")
        else:
            self.d.line(P(x0, y0, x1, y1), fill=INK, width=LW + 4 * S)

    def brows(self, ang, y=300, lift=0, w=130, curve=0, only=None):
        if only != "r":
            self.brow(LX, y, ang, w, lift, 1, curve)
        if only != "l":
            self.brow(RX, y, ang, w, lift, -1, curve)

    # ---------------------------------------------------------------- 입
    def line_mouth(self, x0, y0, x1, y1, w=None):
        self.d.line(P(x0, y0, x1, y1), fill=INK, width=w or LW)

    def curve_mouth(self, cx, cy, w, h, smile=True):
        if smile:
            self.d.arc(P(cx - w, cy - h, cx + w, cy + h), 20, 160, fill=INK, width=LW)
        else:
            self.d.arc(P(cx - w, cy, cx + w, cy + 2 * h), 200, 340, fill=INK, width=LW)

    def open_mouth(self, pts, teeth_top=False, teeth_bot=False, tongue=True):
        pp = [tuple(P(*p)) for p in pts]
        self.d.polygon(pp, fill=MOUTH)
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
        clip = Image.new("L", (N, N), 0)
        ImageDraw.Draw(clip).polygon(pp, fill=255)
        layer = Image.new("RGBA", (N, N), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        if tongue:
            ld.ellipse(P((x0 + x1) / 2 - (x1 - x0) * 0.32, y1 - (y1 - y0) * 0.38, (x0 + x1) / 2 + (x1 - x0) * 0.32,
                         y1 + (y1 - y0) * 0.3), fill=TONGUE)
        if teeth_top:
            ld.rectangle(P(x0, y0, x1, y0 + (y1 - y0) * 0.28), fill=WHITE)
        if teeth_bot:
            ld.rectangle(P(x0, y1 - (y1 - y0) * 0.22, x1, y1), fill=WHITE)
        self.im.paste(layer, (0, 0), Image.composite(layer.getchannel("A"), Image.new("L", (N, N), 0), clip))
        self.d.polygon(pp, outline=INK, width=LW)

    def teeth(self, x0, y0, x1, y1, cols=6):
        self.d.rounded_rectangle(P(x0, y0, x1, y1), radius=18 * S, fill=WHITE, outline=INK, width=LW)
        ym = (y0 + y1) / 2
        self.d.line(P(x0 + 10, ym, x1 - 10, ym), fill=INK, width=LW // 2)
        for i in range(1, cols):
            x = x0 + (x1 - x0) * i / cols
            self.d.line(P(x, y0 + 6, x, y1 - 6), fill=INK, width=LW // 2)

    # ---------------------------------------------------------------- 효과
    def tear(self, x, y, h=230, w=36):
        self.d.rounded_rectangle(P(x - w / 2, y, x + w / 2, y + h), radius=w * S / 2, fill=TEAR, outline=TEAR_EDGE,
                                 width=6 * S)

    def drop(self, x, y, r=28):
        self.d.polygon(P(x, y - r * 1.8, x - r * 0.85, y - r * 0.2, x + r * 0.85, y - r * 0.2), fill=TEAR)
        self.d.ellipse(P(x - r, y - r, x + r, y + r), fill=TEAR)

    def blush(self, y=610):
        for cx in (LX - 40, RX + 40):
            self.d.ellipse(P(cx - 80, y - 32, cx + 80, y + 32), fill=BLUSH)
            for k in (-40, 0, 40):
                self.d.line(P(cx + k - 14, y + 16, cx + k + 14, y - 16), fill=(220, 80, 90, 255), width=6 * S)

    def vein(self, x=800, y=210, r=46):
        for a0 in (0, 90, 180, 270):
            self.d.arc(P(x - r, y - r, x + r, y + r), a0 + 15, a0 + 75, fill=RED, width=12 * S)

    def gloom(self, n=5):
        for i in range(n):
            x = 250 + i * 130
            self.d.line(P(x, 120, x, 260 - (i % 2) * 40), fill=(90, 90, 170, 200), width=10 * S)

    def sparkle(self, x, y, r=30):
        self.d.polygon(P(x, y - r, x + r * 0.3, y - r * 0.3, x + r, y, x + r * 0.3, y + r * 0.3, x, y + r,
                         x - r * 0.3, y + r * 0.3, x - r, y, x - r * 0.3, y - r * 0.3), fill=WHITE)

    def done(self):
        return self.im.resize((1024, 1024), Image.LANCZOS)


# ------------------------------------------------------------------ 표정들 (이름: (한글, 그리는 함수))
def f_determined(f):          # 결의
    f.brows(18, y=318)
    f.eye(LX, EY, lid=0.32, lid_angle=-14, px=6, pupil=32)
    f.eye(RX, EY, lid=0.32, lid_angle=14, px=-6, pupil=32)
    f.line_mouth(445, 720, 590, 712)


def f_battlecry(f):           # 함성
    f.brows(26, y=318, w=140)
    f.eye(LX, EY - 10, ry=95, lid=0.3, lid_angle=-18, pupil=26)
    f.eye(RX, EY - 10, ry=95, lid=0.3, lid_angle=18, pupil=26)
    f.open_mouth([(380, 640), (650, 640), (610, 880), (420, 880)], teeth_top=True)
    f.vein()


def f_smirk(f):               # 비웃음 (악역)
    f.brow(LX, 330, 14, 130, 0, 1)
    f.brow(RX, 300, -10, 130, 20, -1, curve=12)
    f.eye(LX, EY, lid=0.45, lid_angle=-6, px=28, py=8, pupil=30)
    f.eye(RX, EY, lid=0.3, lid_angle=4, px=28, py=8, pupil=30)
    pts = [(420, 735), (500, 742), (580, 728), (650, 680)]
    f.d.line([tuple(P(*p)) for p in pts], fill=INK, width=LW, joint="curve")
    f.d.polygon(P(600, 724, 628, 708, 618, 770), fill=WHITE, outline=INK, width=8 * S)   # 송곳니


def f_cold(f):                # 냉정
    f.brows(6, y=330, w=120)
    f.eye(LX, EY, lid=0.5, low=0.12, pupil=22)
    f.eye(RX, EY, lid=0.5, low=0.12, pupil=22)
    f.line_mouth(480, 730, 560, 730)


def f_tearsmile(f):           # 울면서 웃음
    f.brows(-16, y=320, w=120)
    f.arc_eye(LX, EY, up=True)
    f.arc_eye(RX, EY, up=True)
    f.tear(LX + 30, EY + 40, h=180)
    f.tear(RX - 30, EY + 40, h=200)
    f.curve_mouth(512, 660, 90, 70, smile=True)


def f_grit(f):                # 이 악물기 (힘줌/아픔)
    f.brows(22, y=330, w=130)
    f.squint(LX, EY, True)
    f.squint(RX, EY, False)
    f.teeth(390, 650, 640, 760, cols=7)
    f.drop(860, 330)
    f.drop(150, 420, 22)


def f_rage(f):                # 격노
    f.brows(32, y=330, w=150)
    f.eye(LX, EY, ry=100, lid=0.22, lid_angle=-22, pupil=14)
    f.eye(RX, EY, ry=100, lid=0.22, lid_angle=22, pupil=14)
    f.open_mouth([(360, 650), (670, 650), (640, 830), (390, 830)], teeth_top=True, teeth_bot=True, tongue=False)
    f.vein(800, 200)
    f.vein(220, 230, 36)


def f_stunned(f):             # 충격으로 굳음 (얼굴 반전 순간)
    f.brows(-6, y=270, w=110, curve=30)
    f.eye(LX, EY, rx=135, ry=125, pupil=12)
    f.eye(RX, EY, rx=135, ry=125, pupil=12)
    f.d.ellipse(P(485, 720, 540, 790), fill=MOUTH, outline=INK, width=LW)
    f.gloom()


def f_proud(f):               # 뿌듯
    f.brows(-8, y=300, w=120, curve=20)
    f.arc_eye(LX, EY, up=True)
    f.arc_eye(RX, EY, up=True)
    f.open_mouth([(390, 640), (640, 640), (600, 740), (430, 740)], teeth_top=True)
    f.blush()


def f_fear(f):                # 공포
    f.brows(-22, y=300, w=120)
    f.eye(LX, EY, rx=125, ry=115, pupil=16, py=-10)
    f.eye(RX, EY, rx=125, ry=115, pupil=16, py=-10)
    pts = [(400, 730), (440, 705), (480, 735), (520, 705), (560, 735), (600, 705), (640, 730)]
    f.d.line([tuple(P(*p)) for p in pts], fill=INK, width=LW, joint="curve")
    f.drop(860, 320)
    f.drop(890, 470, 22)
    f.gloom(4)


def f_regret(f):              # 미안함/후회 (아빠)
    f.brows(-20, y=320, w=120)
    f.eye(LX, EY + 10, lid=0.45, px=-6, py=40, pupil=28)
    f.eye(RX, EY + 10, lid=0.45, px=-6, py=40, pupil=28)
    f.curve_mouth(512, 720, 70, 34, smile=False)
    f.tear(LX + 60, EY + 80, h=120, w=30)


def f_cheer(f):               # 환호 (군중)
    f.brows(-6, y=280, w=110, curve=26)
    f.eye(LX, EY, rx=115, ry=115, pupil=40, py=-6)
    f.eye(RX, EY, rx=115, ry=115, pupil=40, py=-6)
    f.sparkle(LX + 14, EY - 22, 16)
    f.sparkle(RX + 14, EY - 22, 16)
    f.open_mouth([(380, 650), (650, 650), (600, 820), (430, 820)], teeth_top=True)


def f_sneer(f):               # 손가락질/경멸 (군중)
    f.brows(20, y=320, w=130)
    f.eye(LX, EY, lid=0.4, lid_angle=-8, px=-50, pupil=28)
    f.eye(RX, EY, lid=0.4, lid_angle=8, px=-50, pupil=28)
    f.open_mouth([(420, 700), (600, 680), (580, 760), (440, 770)], tongue=False)


def f_wink(f):                # 윙크
    f.brows(-4, y=300, w=120)
    f.eye(LX, EY, pupil=34)
    f.arc_eye(RX, EY, up=False)
    f.curve_mouth(512, 640, 110, 90, smile=True)


def f_sob_angry(f):           # 울면서 분노
    f.brows(24, y=320, w=140)
    f.eye(LX, EY, lid=0.3, lid_angle=-18, pupil=26)
    f.eye(RX, EY, lid=0.3, lid_angle=18, pupil=26)
    f.tear(LX + 20, EY + 70, h=260)
    f.tear(RX - 20, EY + 70, h=260)
    f.teeth(420, 680, 610, 770, cols=6)


def f_worry_soft(f):          # 걱정 (엄마/마을 사람)
    f.brows(-18, y=310, w=120, curve=8)
    f.eye(LX, EY, pupil=30, py=6)
    f.eye(RX, EY, pupil=30, py=6)
    pts = [(450, 735), (480, 720), (512, 732), (545, 720), (575, 735)]
    f.d.line([tuple(P(*p)) for p in pts], fill=INK, width=LW, joint="curve")


FACES = {
    "kg_determined": ("결의", f_determined),
    "kg_battlecry": ("함성", f_battlecry),
    "kg_smirk": ("비웃음", f_smirk),
    "kg_cold": ("냉정", f_cold),
    "kg_tearsmile": ("울며 웃음", f_tearsmile),
    "kg_grit": ("이 악물기", f_grit),
    "kg_rage": ("격노", f_rage),
    "kg_stunned": ("충격", f_stunned),
    "kg_proud": ("뿌듯", f_proud),
    "kg_fear": ("공포", f_fear),
    "kg_regret": ("미안함", f_regret),
    "kg_cheer": ("환호", f_cheer),
    "kg_sneer": ("경멸", f_sneer),
    "kg_wink": ("윙크", f_wink),
    "kg_sobangry": ("울며 분노", f_sob_angry),
    "kg_worry": ("걱정", f_worry_soft),
}


def main():
    eng = sys.argv[1]
    out = os.path.join(eng, "assets", "generated", "faces")
    for name, (_, fn) in FACES.items():
        f = Face()
        fn(f)
        f.done().save(os.path.join(out, name + ".png"))
        print("face", name)
    if len(sys.argv) > 2:
        sheet(out, sys.argv[2])


def sheet(face_dir, path, font=None):
    from PIL import ImageFont
    names = list(FACES)
    cols = 8
    t = 240
    rows = (len(names) + cols - 1) // cols
    im = Image.new("RGB", (cols * t, rows * (t + 50)), (236, 236, 236))
    d = ImageDraw.Draw(im)
    fnt = ImageFont.truetype(font, 30) if font else None
    for i, n in enumerate(names):
        x, y = (i % cols) * t, (i // cols) * (t + 50)
        d.rectangle([x + 10, y + 10, x + t - 10, y + t - 10], fill=(242, 201, 160))
        fc = Image.open(os.path.join(face_dir, n + ".png")).resize((t - 20, t - 20), Image.LANCZOS)
        im.paste(fc, (x + 10, y + 10), fc)
        d.text((x + t / 2, y + t + 20), FACES[n][0], fill=(30, 30, 30), anchor="mm", font=fnt)
    im.save(path, quality=92)


if __name__ == "__main__":
    main()

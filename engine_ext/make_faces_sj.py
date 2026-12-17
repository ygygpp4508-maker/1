# -*- coding: utf-8 -*-
"""4편 주인공 소녀(sjg_) / 엄마(sjm_) 전용 얼굴 (코드로 직접 그림, 상업용 안전).

make_faces.py 와 같은 만화 선 스타일에, 소녀는 갈색 큰 눈동자 + 반짝이는 하이라이트 + 속눈썹 3가닥 + 볼터치,
엄마는 가늘고 차분한 눈 + 속눈썹 2가닥으로 그린다. -> <engine>/assets/generated/faces/sjg_*.png, sjm_*.png

    python make_faces_sj.py <engine_root> [sheet.jpg]
"""
import math
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_faces as MF  # noqa: E402
from make_faces import P, INK, WHITE, LX, RX, EY, LW, MOUTH  # noqa: E402

IRIS = (120, 72, 38, 255)
IRIS_M = (70, 44, 30, 255)
SOFT_BLUSH = (245, 140, 150, 120)


class SJFace(MF.Face):
    def __init__(self, girl=True):
        super().__init__()
        self.girl = girl

    def eye(self, cx, cy, rx=118, ry=105, pupil=30, px=0, py=0, lid=None, lid_angle=0.0, low=None):
        if not self.girl:
            ry = ry * 0.86
        big = pupil >= 20
        # 흰자 + 테두리는 원래대로, 눈동자 대신 아래에서 갈색 홍채를 그림
        super().eye(cx, cy, rx, ry, 0, px, py, lid, lid_angle, low)
        if big:
            r = pupil * (1.9 if self.girl else 1.55)
            layer = Image.new("RGBA", self.im.size, (0, 0, 0, 0))
            d = ImageDraw.Draw(layer)
            d.ellipse(P(cx + px - r, cy + py - r * 1.08, cx + px + r, cy + py + r * 1.08), fill=IRIS if self.girl else IRIS_M)
            d.ellipse(P(cx + px - r * 0.55, cy + py - r * 0.6, cx + px + r * 0.55, cy + py + r * 0.6), fill=INK)
            d.ellipse(P(cx + px - r * 0.62, cy + py - r * 0.75, cx + px - r * 0.12, cy + py - r * 0.2), fill=WHITE)   # 큰 하이라이트
            d.ellipse(P(cx + px + r * 0.25, cy + py + r * 0.25, cx + px + r * 0.5, cy + py + r * 0.5), fill=WHITE)   # 작은 하이라이트
            mask = Image.new("L", self.im.size, 0)
            ImageDraw.Draw(mask).ellipse(P(cx - rx + 14, cy - ry + 14, cx + rx - 14, cy + ry - 14), fill=255)
            if lid:      # 눈꺼풀 아래만
                yl = cy - ry + 2 * ry * lid
                t = math.tan(math.radians(lid_angle)) * rx
                ImageDraw.Draw(mask).polygon(P(cx - rx - 40, cy - ry - 60, cx + rx + 40, cy - ry - 60, cx + rx + 40,
                                               yl + t + 8, cx - rx - 40, yl - t + 8), fill=0)
            if low:
                yl = cy + ry - 2 * ry * low
                ImageDraw.Draw(mask).rectangle(P(cx - rx - 40, yl - 8, cx + rx + 40, cy + ry + 60), fill=0)
            self.im.paste(layer, (0, 0), Image.composite(layer.getchannel("A"), Image.new("L", self.im.size, 0), mask))
        elif pupil:
            self.d.ellipse(P(cx + px - pupil, cy + py - pupil, cx + px + pupil, cy + py + pupil), fill=INK)
        self.lashes(cx, cy, rx, ry, lid, lid_angle)

    def lashes(self, cx, cy, rx, ry, lid=None, lid_angle=0.0):
        outer = -1 if cx < 512 else 1
        n = 3 if self.girl else 2
        top = cy - ry if not lid else cy - ry + 2 * ry * lid - outer * math.tan(math.radians(lid_angle)) * rx * 0.75
        for k in range(n):
            a = math.radians(-35 + k * 22)
            x0 = cx + outer * rx * (0.62 + 0.13 * k)
            y0 = top + ry * (0.18 + 0.28 * k) * (0.5 if lid else 1.0)
            L = 58 if self.girl else 46
            x1 = x0 + outer * L * math.cos(a)
            y1 = y0 + L * math.sin(a) - 22
            self.d.line(P(x0, y0, x1, y1), fill=INK, width=int(LW * 0.8))

    def arc_eye(self, cx, cy, w=100, h=55, up=True):
        super().arc_eye(cx, cy, w, h, up)
        outer = -1 if cx < 512 else 1
        y = cy - h * 0.2 if up else cy + h * 0.6
        self.d.line(P(cx + outer * w * 0.92, y, cx + outer * (w + 48), y - 40), fill=INK, width=int(LW * 0.8))

    def cheeks(self):
        if self.girl:
            for cx in (LX - 50, RX + 50):
                self.d.ellipse(P(cx - 78, 600 - 30, cx + 78, 600 + 30), fill=SOFT_BLUSH)

    def small_smile(self, w=55, y=690):
        self.d.arc(P(512 - w, y - 45, 512 + w, y + 25), 25, 155, fill=INK, width=LW)


def g_neutral(f):
    f.cheeks()
    f.eye(LX, EY, pupil=32)
    f.eye(RX, EY, pupil=32)
    f.small_smile(40, 700)


def g_happy(f):
    f.cheeks()
    f.brows(-6, y=300, w=100, curve=18)
    f.eye(LX, EY, pupil=34)
    f.eye(RX, EY, pupil=34)
    f.small_smile(70, 680)


def g_joy(f):
    f.cheeks()
    f.brows(-6, y=290, w=100, curve=22)
    f.arc_eye(LX, EY, up=True)
    f.arc_eye(RX, EY, up=True)
    f.open_mouth([(430, 650), (595, 650), (560, 750), (465, 750)])


def g_worry(f):
    f.cheeks()
    f.brows(-20, y=315, w=110, curve=6)
    f.eye(LX, EY, pupil=30, py=8)
    f.eye(RX, EY, pupil=30, py=8)
    pts = [(462, 735), (487, 722), (512, 732), (537, 722), (562, 735)]
    f.d.line([tuple(P(*p)) for p in pts], fill=INK, width=LW, joint="curve")


def g_fear(f):
    f.cheeks()
    f.brows(-24, y=295, w=110)
    f.eye(LX, EY, rx=125, ry=118, pupil=22, py=-6)
    f.eye(RX, EY, rx=125, ry=118, pupil=22, py=-6)
    f.d.ellipse(P(488, 715, 536, 775), fill=MOUTH, outline=INK, width=LW)
    f.drop(860, 330)


def g_stunned(f):
    f.cheeks()
    f.brows(-6, y=265, w=100, curve=30)
    f.eye(LX, EY, rx=132, ry=124, pupil=20)
    f.eye(RX, EY, rx=132, ry=124, pupil=20)
    f.d.ellipse(P(482, 715, 542, 795), fill=MOUTH, outline=INK, width=LW)


def g_determined(f):
    f.cheeks()
    f.brows(16, y=322, w=110)
    f.eye(LX, EY, lid=0.28, lid_angle=-12, pupil=32)
    f.eye(RX, EY, lid=0.28, lid_angle=12, pupil=32)
    f.line_mouth(460, 720, 570, 712)


def g_scream(f):           # "엄마! 안 돼!"
    f.cheeks()
    f.brows(-22, y=300, w=115)
    f.eye(LX, EY - 6, rx=122, ry=112, pupil=24)
    f.eye(RX, EY - 6, rx=122, ry=112, pupil=24)
    f.tear(LX + 40, EY + 70, h=110, w=28)
    f.tear(RX - 40, EY + 70, h=110, w=28)
    f.open_mouth([(405, 650), (620, 650), (590, 840), (435, 840)], teeth_top=True)


def g_sob(f):
    f.cheeks()
    f.brows(-22, y=320, w=115)
    f.squint(LX, EY, True)
    f.squint(RX, EY, False)
    f.tear(LX + 10, EY + 50, h=240)
    f.tear(RX - 10, EY + 50, h=240)
    f.open_mouth([(430, 690), (595, 690), (575, 790), (450, 790)], tongue=False)


def g_tearsmile(f):
    f.cheeks()
    f.brows(-16, y=312, w=105)
    f.arc_eye(LX, EY, up=True)
    f.arc_eye(RX, EY, up=True)
    f.tear(LX + 30, EY + 40, h=170, w=30)
    f.tear(RX - 30, EY + 40, h=190, w=30)
    f.small_smile(70, 680)


def g_sus(f):              # 의심 (도시락 세 개?)
    f.cheeks()
    f.brow(LX, 330, 10, 110, 0, 1)
    f.brow(RX, 290, -10, 110, 20, -1, curve=12)
    f.eye(LX, EY, lid=0.35, pupil=30, px=10)
    f.eye(RX, EY, pupil=30, px=10)
    f.line_mouth(470, 725, 560, 718)


def g_amazed(f):           # 숨은 마을을 보고 감탄
    f.cheeks()
    f.brows(-6, y=270, w=100, curve=28)
    f.eye(LX, EY, rx=126, ry=120, pupil=36, py=-8)
    f.eye(RX, EY, rx=126, ry=120, pupil=36, py=-8)
    f.sparkle(LX + 30, EY - 30, 26)
    f.sparkle(RX + 30, EY - 30, 26)
    f.open_mouth([(455, 690), (570, 690), (555, 780), (470, 780)])


GIRL = {"neutral": g_neutral, "happy": g_happy, "joy": g_joy, "worry": g_worry, "fear": g_fear, "stunned": g_stunned,
        "determined": g_determined, "scream": g_scream, "sob": g_sob, "tearsmile": g_tearsmile, "sus": g_sus,
        "amazed": g_amazed}
MOM = {"neutral": g_neutral, "happy": g_happy, "worry": g_worry, "determined": g_determined, "tearsmile": g_tearsmile,
       "stunned": g_stunned, "joy": g_joy}


def main():
    eng = sys.argv[1]
    out = os.path.join(eng, "assets", "generated", "faces")
    names = []
    for prefix, table, girl in (("sjg_", GIRL, True), ("sjm_", MOM, False)):
        for k, fn in table.items():
            f = SJFace(girl)
            fn(f)
            f.done().save(os.path.join(out, prefix + k + ".png"))
            names.append(prefix + k)
    print("faces", len(names))
    if len(sys.argv) > 2:
        t = 220
        cols = 7
        rows = (len(names) + cols - 1) // cols
        im = Image.new("RGB", (cols * t, rows * t), (236, 236, 236))
        for i, n in enumerate(names):
            x, y = (i % cols) * t, (i // cols) * t
            ImageDraw.Draw(im).rectangle([x + 8, y + 8, x + t - 8, y + t - 8],
                                         fill=(247, 214, 182) if n.startswith("sjg") else (242, 205, 170))
            fc = Image.open(os.path.join(out, n + ".png")).resize((t - 16, t - 16), Image.LANCZOS)
            im.paste(fc, (x + 8, y + 8), fc)
        im.save(sys.argv[2], quality=90)


if __name__ == "__main__":
    main()

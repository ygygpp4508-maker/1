# -*- coding: utf-8 -*-
"""5편 전용 표정: 각성한 하준의 보랏빛 링 눈 (il_glow), 차분한 각성 (il_calm). make_faces.Face 로 그림.
usage: python ilcm_faces.py <engine_root>"""
import os
import sys

from PIL import ImageDraw

import make_faces as F

PURPLE, LIGHT = (150, 80, 255, 255), (225, 200, 255, 255)


def _ring_eyes(f, lid=0.28):
    for cx, ang in ((F.LX, -10), (F.RX, 10)):
        f.eye(cx, F.EY, lid=lid, lid_angle=ang, pupil=0)
        f.d.ellipse(F.P(cx - 62, F.EY - 40, cx + 62, F.EY + 84), fill=PURPLE)
        f.d.ellipse(F.P(cx - 36, F.EY - 14, cx + 36, F.EY + 58), fill=LIGHT)
        f.d.ellipse(F.P(cx - 16, F.EY + 6, cx + 16, F.EY + 38), fill=(255, 255, 255, 255))


def f_glow(f):
    f.brows(16, y=318)
    _ring_eyes(f)
    f.line_mouth(450, 720, 585, 714)


def f_calm(f):
    f.brows(4, y=310)
    _ring_eyes(f, lid=0.38)
    f.curve_mouth(515, 715, 120, 26, smile=True)


FACES = {"il_glow": ("보랏빛 각성", f_glow), "il_calm": ("담담한 각성", f_calm)}


def main():
    out = os.path.join(sys.argv[1], "assets", "generated", "faces")
    for name, (_, fn) in FACES.items():
        f = F.Face()
        fn(f)
        im = f.done()
        im.save(os.path.join(out, name + ".png"))
        print("face", name)


if __name__ == "__main__":
    main()

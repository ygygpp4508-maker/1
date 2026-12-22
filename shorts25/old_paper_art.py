# -*- coding: utf-8 -*-
"""지난주 신문 1면 (소나기 예보) 그림: 오늘 1면을 미리 보여 주지 않으려고 따로 씀. usage: python old_paper_art.py <nw_paper_art> <font.ttf>"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

ART, FONT = sys.argv[1], sys.argv[2]
W, H, K = 9.0, 14.4, 240
INK, PAPER, BAR, BAR2 = "#23252b", "#efe8d6", "#b9b2a0", "#c6bfac"
im = Image.new("RGB", (int(W * K), int(H * K)), PAPER)
d = ImageDraw.Draw(im)


def box(x0, z0, x1, z1, c, r=0.0):
    d.rounded_rectangle([x0 * K, (H - z1) * K, x1 * K, (H - z0) * K], r * K, fill=c)


def fit(body, x0, x1, z0, z1):
    f = ImageFont.truetype(FONT, 400)
    a = f.getbbox(body)
    g = Image.new("L", (a[2] - a[0], a[3] - a[1]), 0)
    ImageDraw.Draw(g).text((-a[0], -a[1]), body, font=f, fill=255)
    g = g.resize((int((x1 - x0) * K), int((z1 - z0) * K)), Image.LANCZOS)
    im.paste(Image.new("RGB", g.size, INK), (int(x0 * K), int((H - z1) * K)), g)


def bars(x0, x1, z0, z1):
    z, i = z1, 0
    while z - 0.17 >= z0:
        box(x0, z - 0.17, x1 if i % 4 != 3 else x0 + (x1 - x0) * 0.65, z, (BAR, BAR2)[i % 2], 0.08)
        z -= 0.36
        i += 1


fit("새벽일보", 2.7, 6.3, 13.15, 14.1)
box(0.35, 12.9, 8.65, 12.98, INK)
fit("오후 세 시", 0.4, 8.6, 11.5, 12.7)
fit("소나기 온다", 0.4, 8.6, 10.0, 11.2)
# 우산 그림 (직접 그림)
box(0.35, 5.2, 8.65, 9.6, INK, 0.1)
box(0.45, 5.3, 8.55, 9.5, "#aebccd", 0.08)
for k in range(9):
    x = 0.9 + k * 0.9
    z = 8.9 - (k * 7 % 5) * 0.55
    d.line([x * K, (H - z) * K, (x - 0.15) * K, (H - z + 0.6) * K], fill="#5f7f9f", width=int(0.1 * K))
cx, cz = 4.5, 7.2
d.pieslice([(cx - 2.1) * K, (H - cz - 1.8) * K, (cx + 2.1) * K, (H - cz + 1.8) * K], 180, 360, fill="#e2b23c", outline=INK, width=int(0.08 * K))
d.line([cx * K, (H - cz) * K, cx * K, (H - 5.7) * K], fill=INK, width=int(0.12 * K))
bars(0.35, 4.2, 0.5, 4.8)
bars(4.8, 8.65, 0.5, 4.8)
im.resize((720, 1152), Image.LANCZOS).save(os.path.join(ART, "nw_hand_old.png"))

# -*- coding: utf-8 -*-
"""25편 신문 그림과 글자 윤곽선을 만든다 (전부 직접 그림, 글꼴 Black Han Sans = OFL).
    python make_nw_paper_art.py <fonts_dir> <engine_ext_dir>     # fonttools, shapely, pillow 필요. 렌더할 때는 필요 없음
출력: nw_paper_letters.json, nw_paper_art/*.png"""
import json
import os
import random
import sys

from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont
from shapely.geometry import LineString, Polygon
from shapely.ops import polygonize, unary_union

import nw_paper_layout as L

FD, OUT = sys.argv[1:3]
FONT = os.path.join(FD, "BlackHanSans-Regular.ttf")
ART = os.path.join(OUT, "nw_paper_art")
os.makedirs(ART, exist_ok=True)
PAPER, INK, BAR, BAR2, TORN = "#efe8d6", "#23252b", "#a9a69c", "#bbb7ab", "#fffdf6"
SS = 2                                                     # 두 배로 그려 줄임


# ---------------------------------------------------------------- 글자 윤곽선
def winding(c, pt):
    x, y, w = pt.x, pt.y, 0
    for (x0, y0), (x1, y1) in zip(c, c[1:] + c[:1]):
        if (y0 <= y) != (y1 <= y) and (x1 - x0) * (y - y0) / (y1 - y0) + x0 > x:
            w += 1 if y1 > y0 else -1
    return w


def glyph(font, ch, n=6):
    gs = font.getGlyphSet()
    g = gs[font.getBestCmap()[ord(ch)]]
    pen = DecomposingRecordingPen(gs)
    g.draw(pen)
    cs, cur = [], []
    for op, a in pen.value:
        if op == "moveTo":
            cur = [a[0]]
        elif op == "lineTo":
            cur.append(a[0])
        elif op == "qCurveTo":
            p0 = cur[-1]
            for i in range(len(a) - 1):
                c, e = a[i], a[-1] if i == len(a) - 2 else tuple((a[i][m] + a[i + 1][m]) / 2 for m in (0, 1))
                cur += [tuple((1 - t) ** 2 * p0[m] + 2 * t * (1 - t) * c[m] + t * t * e[m] for m in (0, 1)) for t in [j / n for j in range(1, n + 1)]]
                p0 = e
        elif op == "curveTo":
            p0, (b, c, d) = cur[-1], a
            cur += [tuple((1 - t) ** 3 * p0[m] + 3 * t * (1 - t) ** 2 * b[m] + 3 * t * t * (1 - t) * c[m] + t ** 3 * d[m] for m in (0, 1)) for t in [j / n for j in range(1, n + 1)]]
        else:
            cs.append(cur)
    lines = unary_union([LineString(c + [c[0]]) for c in cs])
    em = font["head"].unitsPerEm
    u = unary_union([f for f in polygonize(lines) if sum(winding(c, f.representative_point()) for c in cs)])
    q = em * 0.006
    u = u.buffer(-q).buffer(2 * q).buffer(-q).simplify(em * 0.0015)
    loops = []
    for p in (u.geoms if hasattr(u, "geoms") else [u]):
        loops += [list(p.exterior.coords)[:-1]] + [list(h.coords)[:-1] for h in p.interiors if Polygon(h).area > em * em * 1e-4]
    return dict(b=[round(v / em, 4) for v in u.bounds], loops=[[[round(x / em, 4), round(y / em, 4)] for x, y in l] for l in loops])


font = TTFont(FONT)
chars = sorted(set("도시를구하고사라진소년아무도구하지못했다지하에서무사히발견5시정각,시장님머리에비둘기똥"))
json.dump({c: glyph(font, c) for c in chars}, open(os.path.join(OUT, "nw_paper_letters.json"), "w"), ensure_ascii=False)


# ---------------------------------------------------------------- 지면
class Page:
    def __init__(s, w, h, px=L.PX, bg=PAPER):
        s.w, s.h, s.k = w, h, px * SS
        s.im = Image.new("RGB", (round(w * s.k), round(h * s.k)), bg)
        s.d = ImageDraw.Draw(s.im)

    def p(s, x, z):
        return x * s.k, (s.h - z) * s.k

    def rect(s, x0, z0, x1, z1, c, r=0.0):
        a, b = s.p(x0, z1), s.p(x1, z0)
        s.d.rounded_rectangle([a[0], a[1], b[0] - 1, b[1] - 1], r * s.k, fill=c)

    def bars(s, x0, z0, x1, z1, seed, t=0.17, gap=0.36):
        r = random.Random(seed)
        z, i = z1 - t, 0
        while z >= z0 - 1e-6:
            e = x1 if r.random() < 0.72 else x0 + (x1 - x0) * r.uniform(0.5, 0.8)
            s.rect(x0, z, e, z + t, (BAR, BAR2)[i % 2], t / 2)
            z -= gap
            i += 1

    def text(s, body, x0, z0, x1, z1, c=INK, space=0.32, gap=0.05):
        """nw_paper._title 과 같은 배치: 글자마다 높이를 맞추고 폭 x0..x1 에 꽉 채움."""
        G = json.load(open(os.path.join(OUT, "nw_paper_letters.json")))
        for ch, ox, sx, oz, sz in L_layout(G, body, x0, x1, z0, z1, space, gap):
            m = Image.new("L", s.im.size, 0) if False else None
            polys = [Polygon(l) for l in G[ch]["loops"]]
            solid = None
            for q in sorted(polys, key=lambda q: -q.area):
                solid = q if solid is None else solid.symmetric_difference(q)
            for g in (solid.geoms if hasattr(solid, "geoms") else [solid]):
                f = lambda P: [s.p(ox + x * sx, oz + y * sz) for x, y in P]
                # 구멍 있는 글자는 마스크로 칠함
                xs = f(g.exterior.coords)
                bx = [int(min(a for a, _ in xs)) - 2, int(min(b for _, b in xs)) - 2, int(max(a for a, _ in xs)) + 3, int(max(b for _, b in xs)) + 3]
                m = Image.new("L", (bx[2] - bx[0], bx[3] - bx[1]), 0)
                md = ImageDraw.Draw(m)
                md.polygon([(a - bx[0], b - bx[1]) for a, b in xs], fill=255)
                for h in g.interiors:
                    md.polygon([(a - bx[0], b - bx[1]) for a, b in f(h.coords)], fill=0)
                s.im.paste(Image.new("RGB", m.size, c), bx[:2], m)

    def save(s, name, scale=1.0):
        s.im.resize((round(s.im.width / SS * scale), round(s.im.height / SS * scale)), Image.LANCZOS).save(os.path.join(ART, name))


from nw_paper_layout import W, H  # noqa: E402


def L_layout(G, body, x0, x1, z0, z1, space=0.32, gap=0.05):
    from nw_paper_text import layout
    return layout(G, body, x0, x1, z0, z1, space, gap)


def front(titles):
    g = Page(W, H)
    g.text("새벽일보", 2.6, L.MAST[0], 6.4, L.MAST[1]) if False else None
    f = ImageFont.truetype(FONT, int(1.18 * g.k))
    x, y = g.p(W / 2, sum(L.MAST) / 2)
    g.d.text((x, y), "새벽일보", font=f, fill=INK, anchor="mm")
    for a in (0.35, 6.95):                                # 제호 양옆 네모 (글씨 없음)
        g.rect(a, 13.2, a + 1.7, 14.05, "#d8d0ba", 0.1)
        g.rect(a + 0.25, 13.72, a + 1.45, 13.88, BAR, 0.08)
        g.rect(a + 0.25, 13.37, a + 1.1, 13.53, BAR, 0.08)
    g.rect(0.35, 12.9, 8.65, 12.98, INK)
    g.bars(5.45, 6.3, 8.65, 9.9, 3)
    g.bars(0.35, 5.0, 8.65, 6.05, 4)
    # 찢길 자리 아래: 두 번째 기사
    g.bars(0.35, 0.45, 4.1, 3.6, 6)
    if titles:
        g.text("도시를 구하고", 0.4, *(L.TITLE[0][0], 8.6, L.TITLE[0][1]))
        g.text("사라진 소년", 0.4, L.TITLE[1][0], 8.6, L.TITLE[1][1])
        g.text("지하에서 무사히 발견", 0.4, L.TITLE2[0][0], 8.6, L.TITLE2[0][1])
    return g


def pigeon(g, cx, cz, s):
    """직접 그린 통통한 비둘기 (신문 그림 느낌의 회색 세 톤)."""
    def el(x, z, rx, rz, c):
        a, b = g.p(cx + (x - rx) * s, cz + (z + rz) * s), g.p(cx + (x + rx) * s, cz + (z - rz) * s)
        g.d.ellipse([a[0], a[1], b[0], b[1]], fill=c)

    def po(P, c):
        g.d.polygon([g.p(cx + x * s, cz + z * s) for x, z in P], fill=c)
    o = 0.07
    for grow, on in ((o, True), (0, False)):
        c = (lambda q: INK if on else q)
        po([(0.75 - grow, 0.1 + grow), (1.75 + grow, 0.42 + grow), (1.8 + grow, 0.05 - grow), (0.8, -0.45 - grow)], c("#6d7079"))
        el(0.1, -0.05, 1.05 + grow, 0.82 + grow, c("#a3a6ad"))
        el(-0.72, 0.72, 0.52 + grow, 0.5 + grow, c("#7f828b"))
        po([(-1.12, 0.86 + grow), (-1.62 - grow * 1.5, 0.62), (-1.1, 0.52 - grow)], c("#d9a441"))
    el(-0.52, 0.28, 0.42, 0.2, "#8f929a")
    el(0.38, 0.02, 0.66, 0.42, INK)
    el(0.38, 0.04, 0.59, 0.35, "#7f828b")
    el(-0.86, 0.82, 0.15, 0.15, "#ffffff")
    el(-0.9, 0.82, 0.08, 0.08, INK)
    for x in (-0.12, 0.3):
        po([(x - 0.05, -0.8), (x + 0.05, -0.8), (x + 0.05, -1.22), (x - 0.05, -1.22)], INK)
        po([(x - 0.3, -1.3), (x + 0.12, -1.3), (x + 0.05, -1.18), (x - 0.05, -1.16)], INK)


def torn(g, side):
    """찢긴 선을 따라 하얀 종이 속살 띠."""
    T = L.tear()
    r = random.Random(7)
    band = [(x, z + side * (0.13 + r.uniform(0, 0.12))) for x, z in T]
    g.d.polygon([g.p(x, z) for x, z in T] + [g.p(x, z) for x, z in band[::-1]], fill=TORN)


base = front(False)
base.save("nw_page.png")
a = front(False)
torn(a, 1)
torn(a, -1)
a.save("nw_page_torn.png")
h = front(True)
h.save("nw_hand_base.png", 0.4)

# 구석 기사 확대: 옆 기사 조각은 굵은 줄로만
c = Page(L.CW, L.CH)
c.rect(0.45, 0.45, 8.55, 9.72, INK, 0.12)
c.rect(0.55, 0.55, 8.45, 9.62, "#f7f1e1", 0.08)
c.bars(0.95, 0.95, 3.7, 5.2, 11, 0.2, 0.44)
pigeon(c, 6.05, 3.0, 1.2)
c.save("nw_corner.png")

# 전단 (폭 1.5, 높이 2.0 을 6 x 8 칸에 그림)
f = Page(6.0, 8.0, 90, "#fffaf0")
f.rect(0.2, 0.2, 5.8, 7.8, "#e2b23c", 0.15)
f.rect(0.4, 0.4, 5.6, 7.6, "#fffaf0", 0.1)
f.text("5시 정각", 0.75, 6.1, 5.25, 7.25)
f.text("비둘기 똥", 0.75, 4.75, 5.25, 5.85, "#c4352f")
pigeon(f, 2.95, 2.75, 1.2)
f.rect(0.9, 0.7, 5.1, 0.95, BAR, 0.12)
f.save("nw_flyer.png")


# ---------------------------------------------------------------- 임시 사진 (25편 스레드가 진짜 장면으로 바꿈)
def photo(name, kind):
    g = Page(4.0, 3.0, 256, "#c9c4b4")
    g.rect(0, 0, 4, 1.0, "#98948a")
    for x, w, z in ((0.0, 0.7, 2.0), (0.75, 0.55, 1.7), (2.7, 0.6, 1.8), (3.35, 0.65, 2.1)):
        g.rect(x, 0.95, x + w, z, "#7e7b74")
    if kind != "photo2":
        g.rect(1.65, 0.95, 2.35, 2.75, "#6b6862")
        x, y = g.p(2.0, 2.35)
        g.d.ellipse([x - 0.26 * g.k, y - 0.26 * g.k, x + 0.26 * g.k, y + 0.26 * g.k], fill="#efe8d6")
        g.rect(1.98, 2.35, 2.03, 2.56, INK)
        g.rect(1.98, 2.15, 2.03, 2.36, INK)
    if kind != "empty":
        cs = (2.0,) if kind == "photo" else (1.55, 2.5)
        for q, cx in enumerate(cs):
            s = 1.0 if q == 0 else 0.7
            g.rect(cx - 0.42 * s, 0.0, cx + 0.42 * s, 0.95 * s, "#4c4f57", 0.05)
            g.rect(cx - 0.3 * s, 0.92 * s, cx + 0.3 * s, 1.55 * s, "#e9dcc6", 0.1)
            g.rect(cx - 0.36 * s, 1.35 * s, cx + 0.36 * s, 1.75 * s, "#35383f", 0.14)
            for e in (-0.13, 0.13):
                g.rect(cx + e * s - 0.035, 1.14 * s, cx + e * s + 0.035, 1.27 * s, INK, 0.03)
            g.rect(cx - 0.1 * s, 1.0 * s, cx + 0.1 * s, 1.05 * s, INK, 0.02)
    g.save(name)


photo("nw_photo.png", "photo")
photo("nw_photo_empty.png", "empty")
photo("nw_photo2.png", "photo2")
L.bake_hands(ART)
print("art ok", os.listdir(ART))

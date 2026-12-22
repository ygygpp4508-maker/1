# -*- coding: utf-8 -*-
"""새긴 글씨 윤곽선을 미리 깨끗하게 만들어 mu_raft_letters.json 에 저장 (겹친 획은 합치고 모서리를 둥글게).
글꼴: Black Han Sans, Nanum Pen Script (둘 다 OFL). 필요: fonttools, shapely. 렌더할 때는 필요 없음.
    python make_mu_letters.py <fonts_dir> <out.json>"""
import json, math, os, random, sys
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont
from shapely.affinity import rotate, scale, translate
from shapely.geometry import LineString, Polygon
from shapely.ops import polygonize, unary_union
FD, OUT = sys.argv[1:3]


def glyph(font, ch, n=8):
    gs = font.getGlyphSet()
    pen = DecomposingRecordingPen(gs)
    gs[font.getBestCmap()[ord(ch)]].draw(pen)
    cs, cur = [], []
    for op, a in pen.value:
        if op == "moveTo":
            cur = [a[0]]
        elif op == "lineTo":
            cur.append(a[0])
        elif op == "qCurveTo":
            pts = list(a)
            if pts[-1] is None:
                raise ValueError("off-curve start")
            p0 = cur[-1]
            for i in range(len(pts) - 1):
                c = pts[i]
                e = pts[-1] if i == len(pts) - 2 else ((pts[i][0] + pts[i + 1][0]) / 2, (pts[i][1] + pts[i + 1][1]) / 2)
                cur += [tuple((1 - t) ** 2 * p0[m] + 2 * t * (1 - t) * c[m] + t * t * e[m] for m in (0, 1)) for t in [j / n for j in range(1, n + 1)]]
                p0 = e
        elif op == "curveTo":
            p0, (b, c, d) = cur[-1], a
            cur += [tuple((1 - t) ** 3 * p0[m] + 3 * t * (1 - t) ** 2 * b[m] + 3 * t * t * (1 - t) * c[m] + t ** 3 * d[m] for m in (0, 1)) for t in [j / n for j in range(1, n + 1)]]
        elif op in ("closePath", "endPath"):
            cs.append(cur)
    # 감김 수(nonzero) 규칙: 모든 윤곽선으로 면을 나누고, 감김 수가 0 이 아닌 면만 채움
    lines = unary_union([LineString(c + [c[0]]) for c in cs])
    return unary_union([f for f in polygonize(lines) if sum(winding(c, f.representative_point()) for c in cs)])


def winding(c, pt):
    x, y, w = pt.x, pt.y, 0
    for (x0, y0), (x1, y1) in zip(c, c[1:] + c[:1]):
        if (y0 <= y) != (y1 <= y):
            s = (x1 - x0) * (y - y0) / (y1 - y0) + x0
            if s > x:
                w += 1 if y1 > y0 else -1
    return w


def line(body, fn, width, cz, bold, jitter, seed, gap, space, tall):
    font = TTFont(os.path.join(FD, fn))
    em = font["head"].unitsPerEm
    r, x, out = random.Random(seed), 0.0, []
    for ch in body:
        if ch == " ":
            x += space
            continue
        g = scale(glyph(font, ch), 1 / em, 1 / em, origin=(0, 0))
        g = rotate(g, r.uniform(-jitter, jitter), origin="centroid")
        x0, _, x1, _ = g.bounds
        out.append(translate(g, x - x0, r.uniform(-0.012, 0.012) * jitter))
        x += x1 - x0 + gap
    u = unary_union(out)
    x0, z0, x1, z1 = u.bounds
    s = width / (x1 - x0)
    u = translate(scale(u, s, s * tall, origin=(0, 0)), 0, 0)
    x0, z0, x1, z1 = u.bounds
    u = translate(u, -(x0 + x1) / 2, cz - (z0 + z1) / 2)
    u = u.buffer(bold, 6)
    q = 0.012                                                   # 뾰족한 모서리·좁은 틈 정리 (깎은 테두리가 꼬이지 않게)
    u = u.buffer(-q, 6).buffer(2 * q, 6).buffer(-q, 6).simplify(0.004)
    L = []
    for p in (u.geoms if hasattr(u, "geoms") else [u]):
        if p.area < 0.004:
            continue
        L += [list(p.exterior.coords)[:-1]] + [list(h.coords)[:-1] for h in p.interiors if Polygon(h).area > 0.004]
    print(body, "loops", len(L), "bounds", [round(v, 2) for v in u.bounds])
    return [[[round(-a, 4), round(b, 4)] for a, b in l] for l in L]      # +y 에서 바르게 읽히게 x 뒤집음


json.dump({"line1": line("강두를 구해 주세요", "BlackHanSans-Regular.ttf", 7.2, 4.25, -0.014, 0, 1, 0.09, 0.34, 1.4),
           "line2": line("서준이를 구해 주세요", "NanumPenScript-Regular.ttf", 7.2, 1.8, 0.03, 4, 5, 0.07, 0.24, 1.15)}, open(OUT, "w"))

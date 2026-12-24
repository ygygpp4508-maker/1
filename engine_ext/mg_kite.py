# -*- coding: utf-8 -*-
"""32편 "1분 뒤가 보이는 안경" 세트E 공용 부품 + 룩 (engine_ext, 2026-12). 전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음).

완전 오리지널. 실제 학교·급식실의 디자인을 따르지 않음. 글씨·로고 없음.
render/ 에 복사해서 setlib/mg_cafe.py, mg_lost.py 가 import 한다. import 되면 LOOKS 에 룩을 등록한다 (24~31편 부품 재사용).

룩: mg_cafe_day (밝은 한낮 급식실) / mg_lost_day (복도 구석, 창 햇살 한 줄기)
반짝임 방지: 타일은 재질 안에서만 색을 바꿈, 붙는 부품은 0.06 이상 띄우거나 파묻음, 반투명 재질·가는 선 없음.
"""
import math

import gp_kitc as K
import pk_kita as P
import sets as S
from dr_kitb import _Door as Shape

M, glow, ball, cyl, loft, oval, rbox = K.M, K.glow, K.ball, K.cyl, K.loft, K.oval, K.rbox
SB, Batch, Nodes, capsule, cached, steam = K.SB, K.Batch, K.Nodes, K.capsule, K.cached, P.steam
CREAM, MOSS, MOSS_D, WOOD, WOOD_D = "#f3e9d6", "#4e7a5a", "#3b5f46", "#c98f58", "#9a6638"
_DOF = ((18.0, 0.0), (10.0, 2.5), (5.5, 5.0))
_SKY = dict(sky=[(0.0, "#f4f6ea"), (0.08, "#cfeaf6"), (0.3, "#86c8f2"), (0.8, "#4f9ee4")], clouds=[(0.5, "#e6eff6"), (0.75, "#ffffff")])

S.LOOKS["mg_cafe_day"] = dict(
    exposure=0.06, sat=1.08, contrast=0.05, lift=(0.004, 0.002, 0.0), bloom=0.26, bloom_threshold=0.94, bloom_size=0.5, haze=None, dof=_DOF,
    sun=dict(energy=2.3, elev=42.0, az=-72.0, color="#fff0d0", angle=2.0), ambient=dict(color="#dcdfe8", strength=0.7), **_SKY)
S.LOOKS["mg_lost_day"] = dict(
    exposure=0.08, sat=1.08, contrast=0.06, lift=(0.004, 0.002, 0.004), bloom=0.32, bloom_threshold=0.92, bloom_size=0.55, haze=None, dof=_DOF,
    sun=dict(energy=4.4, elev=31.0, az=-66.0, color="#ffe2b0", angle=1.5), ambient=dict(color="#cdd2e2", strength=0.56), **_SKY)


def wood(name="mg_e_wood", c=WOOD, rough=0.55):
    return M(name, c, rough)


def shape_ob(name, sh, loc, yaw=0.0):
    import bpy
    ob = S._link(bpy.data.objects.new(name, sh.done(name)))
    ob.location, ob.rotation_euler = loc, (0.0, 0.0, math.radians(yaw))
    return ob


def arc(cx, cz, r, a0, a1, n):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), cz + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]


def pot(G, x, y, z, r, h, body, rim, inside):
    """넓은 솥: 둥근 배, 굵은 테, 손잡이 둘, 안에는 국."""
    loft(G, [oval(x, y, z + h * t, r * q, r * q, 44) for q, t in ((0.72, 0.0), (0.9, 0.06), (1.0, 0.24), (1.02, 0.6), (1.0, 0.92))], body, True, False)
    loft(G, [oval(x, y, z + h * t, r * q, r * q, 44) for q, t in ((0.98, 0.88), (1.09, 0.9), (1.1, 0.98), (1.04, 1.02), (0.93, 1.0), (0.92, 0.86))], rim, False, False)
    loft(G, [oval(x, y, z + h * t, r * q, r * q, 44) for q, t in ((0.94, 0.72), (0.94, 0.86), (0.5, 0.88), (0.02, 0.88))], inside, True, True)
    for s in (-1, 1):
        capsule(G, (x + s * r * 0.98, y - 0.28, z + h * 0.66), (x + s * (r + 0.26), y - 0.28, z + h * 0.7), 0.075, rim, 14)
        capsule(G, (x + s * r * 0.98, y + 0.28, z + h * 0.66), (x + s * (r + 0.26), y + 0.28, z + h * 0.7), 0.075, rim, 14)
        capsule(G, (x + s * (r + 0.26), y - 0.28, z + h * 0.7), (x + s * (r + 0.26), y + 0.28, z + h * 0.7), 0.085, rim, 16)


def bowl(G, x, y, z, r, m, food=None):
    loft(G, [oval(x, y, z + r * t, r * q, r * q, 28) for q, t in ((0.5, 0.0), (0.62, 0.04), (0.92, 0.4), (1.0, 0.7), (0.92, 0.7), (0.84, 0.46))], m, True, True)
    if food:
        ball(G, (x, y, z + r * 0.56), r * 0.8, r * 0.8, r * 0.36, food, 24, 12)


def tray(x, y, z, yaw, k):
    """식탁 위 급식판: 판 + 그릇 둘 + 컵."""
    c = ("#f2ead8", "#b9d4c0", "#f3d9a2")[k % 3]
    rbox("mg_e_tray", (x, y, z + 0.08), (1.7, 1.24, 0.12), M("mg_e_tray%d" % (k % 3), c, 0.5), bevel=0.05, yaw=yaw)
    a = math.radians(yaw)
    q = lambda u, v: (x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a))      # noqa: E731
    G = SB("mg_e_tr")
    white = M("mg_e_white", "#fffaf0", 0.45)
    bowl(G, *q(-0.42, -0.16), z + 0.12, 0.34, white, M("mg_e_rice", "#fffdf4", 0.9, spec=0.05))
    bowl(G, *q(0.36, -0.18), z + 0.12, 0.32, white, M("mg_e_soup%d" % (k % 2), ("#e8a24a", "#8cb868")[k % 2], 0.4))
    px, py = q(0.42, 0.36)
    loft(G, [oval(px, py, z + 0.12 + h, r, r, 24) for r, h in ((0.15, 0.0), (0.19, 0.42), (0.14, 0.42), (0.13, 0.3))], M("mg_e_cup%d" % (k % 2), ("#e8663c", "#5f9bc4")[k % 2], 0.5), True, True)
    G.build()


def bench_table(x, y, L, k0):
    """긴 식탁(윗면 2.6) + 양쪽 긴 의자(앉는 면 1.0). y 방향으로 길이 L."""
    leg = M("mg_e_leg", MOSS, 0.5)
    rbox("mg_e_tt", (x, y, 2.48), (2.3, L, 0.24), wood("mg_e_top", "#e3b478", 0.45), bevel=0.09)
    B = Batch("mg_e_tl")
    for s in (-1, 1):
        yy = y + s * (L / 2 - 0.7)
        B.box((x, yy, 1.24), (0.42, 0.34, 2.36), leg)
        B.box((x, yy, 0.12), (1.9, 0.5, 0.26), leg)
        B.box((x, yy, 2.28), (1.9, 0.42, 0.22), leg)
        for sx in (-1, 1):
            B.box((x + sx * 1.86, yy, 0.44), (0.5, 0.3, 0.9), leg)
    B.box((x, y, 1.5), (0.2, L - 1.5, 0.3), leg)
    K.bev(B.build(), 0.05) if hasattr(K, "bev") else K.K.bev(B.build(), 0.05)
    for sx in (-1, 1):
        rbox("mg_e_bn", (x + sx * 1.86, y, 0.91), (0.92, L - 0.2, 0.18), wood("mg_e_bench", "#d59c60", 0.5), bevel=0.07)
    n = 3
    for i in range(n):
        yy = y - L / 2 + L * (i + 0.5) / n
        tray(x + (0.24 if (i + k0) % 2 else -0.24), yy, 2.6, 90.0 + (6 if i % 2 else -5), k0 + i)


def pendant(G, x, y, ztop, z, col, r=0.9):
    """둥근 갓 전등."""
    dk = M("mg_e_moss_d", MOSS_D, 0.55)
    cyl(G, (x, y, z + 0.7), (0, 0, 1), 0.075, ztop - z - 0.6, dk, sides=16)
    loft(G, [oval(x, y, z + r * h, r * q, r * q, 40) for q, h in ((1.0, 0.0), (1.05, 0.08), (0.86, 0.48), (0.4, 0.82), (0.12, 0.92))], col, False, True)
    loft(G, [oval(x, y, z + r * h, r * q, r * q, 40) for q, h in ((0.02, -0.2), (0.4, -0.16), (0.76, -0.02), (0.9, 0.1), (0.72, 0.3), (0.05, 0.4))], glow("#fff0cc", 1.6))


def umbrella(G, p0, p1, col, r=0.24):
    """접은 우산: 꼭지 p0 (아래) -> 손잡이 p1 (위, 굽은 갈고리)."""
    from mathutils import Vector
    a, b = Vector(p0), Vector(p1)
    d = (b - a).normalized()
    u = d.cross(Vector((0, 1, 0))).normalized()
    v = d.cross(u)
    L = (b - a).length

    def ring(t, q):
        out = []
        for k in range(40):
            an = 2 * math.pi * k / 40
            w = q * (1 + 0.13 * math.cos(5 * an + 3 * t))                               # 굵은 주름 다섯
            out.append(tuple(a + d * L * t + (u * math.cos(an) + v * math.sin(an)) * w))
        return out
    loft(G, [ring(t, r * q) for t, q in ((0.04, 0.16), (0.12, 0.45), (0.3, 0.82), (0.5, 1.0), (0.62, 0.98), (0.7, 0.72), (0.73, 0.4))], col)
    band = M("mg_e_amber", "#d98a2b", 0.5)
    loft(G, [ring(t, r * q) for t, q in ((0.52, 1.02), (0.53, 1.14), (0.57, 1.14), (0.58, 1.02))], band, False, False)
    capsule(G, tuple(a), tuple(a + d * L * 0.12), 0.05, band, 14)
    w = M("mg_e_wood_d", WOOD_D, 0.5)
    capsule(G, tuple(a + d * L * 0.68), tuple(b), 0.065, w, 16)
    pts = [b + u * (0.2 - 0.2 * math.cos(t)) + d * 0.2 * math.sin(t) for t in [math.pi * i / 8 for i in range(9)]] + [b + u * 0.4 - d * 0.16]
    for p, q in zip(pts, pts[1:]):
        capsule(G, tuple(p), tuple(q), 0.075, w, 16)


def beanie(G, x, y, z, r, col, rim, pom):
    """털모자: 굵은 골이 있는 둥근 모자, 접은 단, 방울."""
    def ring(q, h):
        return [(x + r * q * (1 + 0.035 * math.cos(12 * a)) * math.cos(a), y + r * q * (1 + 0.035 * math.cos(12 * a)) * math.sin(a), z + r * h) for a in [2 * math.pi * k / 96 for k in range(96)]]
    loft(G, [ring(q, h) for q, h in ((0.96, 0.05), (1.0, 0.4), (0.94, 0.75), (0.76, 1.08), (0.48, 1.28), (0.15, 1.36), (0.02, 1.37))], col)
    loft(G, [ring(q, h) for q, h in ((1.0, 0.02), (1.12, 0.06), (1.16, 0.2), (1.12, 0.36), (0.98, 0.4))], rim, True, True)
    ball(G, (x, y, z + r * 1.5), r * 0.36, r * 0.36, r * 0.34, pom, 28, 15)


def glove(G, x, y, z, s, col, cuff, lean=0.0):
    """손가락을 편 채 위로 솟은 장갑 한 짝 (앞에서 보면 손바닥 면)."""
    q = lambda u, h: (x + s * (u + lean * h), y, z + s * h)                                                # noqa: E731
    loft(G, [oval(q(0, h)[0], y, z + s * h, s * w, s * d, 32, 2.6) for w, d, h in ((0.3, 0.17, 0.0), (0.33, 0.19, 0.05), (0.33, 0.19, 0.42), (0.3, 0.17, 0.46))], cuff)
    loft(G, [oval(q(0, h)[0], y, z + s * h, s * w, s * d, 32, 2.8) for w, d, h in ((0.24, 0.13, 0.4), (0.34, 0.17, 0.56), (0.42, 0.18, 0.86), (0.4, 0.17, 1.12), (0.3, 0.12, 1.24))], col)
    for u, h in ((-0.3, 1.52), (-0.1, 1.66), (0.11, 1.62), (0.31, 1.44)):
        capsule(G, q(u * 0.92, 1.0), q(u * 1.12, h), 0.115 * s, col, 20)
    capsule(G, q(-0.26, 0.72), q(-0.64, 1.1), 0.125 * s, col, 20)


def finish():
    """둥근 모서리의 각진 면을 매끈하게 (가까이 찍어도 띠가 보이지 않게). 세트 build 맨 끝에서 부른다."""
    import bpy
    for ob in bpy.data.objects:
        if ob.type != "MESH" or not ob.name.startswith("mg_"):
            continue
        for md in ob.modifiers:
            if md.type == "BEVEL":
                md.harden_normals = True
                for p in ob.data.polygons:
                    p.use_smooth = True

# -*- coding: utf-8 -*-
"""35편 "접속을 끊을 수 없는 게임" 세트B(네온 골목과 국숫집) 공용 부품 + 룩 (engine_ext, 2026-12).
전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음). 완전 오리지널, 글씨·상표 없음 (간판은 그림만).
render/ 에 복사해서 setlib/lg_alley 가 import 한다. import 되면 LOOKS 에 룩을 등록한다 (33편 sv_kita 부품 재사용).

룩: lg_al_night(젖은 네온 밤) lg_al_red(모든 화면이 빨간 경보) lg_al_off(네온이 꺼지고 달과 별만)
반짝임 방지: 부품은 0.04 이상 띄우거나 파묻음, 창은 큼직하고 적게, 반투명 재질·가는 선 없음. 바닥 무늬는 재질 안의 색만.
"""
import math

import bpy
from mathutils import Vector

import gp_kitc as K
import sets as S
import sv_kita as A

M, glow, ball, loft, oval, rbox = K.M, K.glow, K.ball, K.loft, K.oval, K.rbox
SB, Nodes, capsule, ss, Shape, rope = K.SB, K.Nodes, K.capsule, K.ss, A.Shape, A.rope
ramp01, drive = A.ramp01, A.drive
_DOF = ((18.0, 0.0), (10.0, 2.5), (5.5, 5.0))
TAU = 2 * math.pi

S.LOOKS["lg_al_night"] = dict(
    exposure=0.34, sat=1.1, contrast=0.06, lift=(0.0, 0.002, 0.012),
    bloom=0.34, bloom_threshold=0.95, bloom_size=0.5,
    haze=dict(color="#5a46a8", start=42.0, scale=150.0, max=0.68), dof=_DOF,
    sun=dict(energy=1.1, elev=52.0, az=-34.0, color="#d2d6ff", angle=6.0),
    ambient=dict(color="#8288d4", strength=0.85), lg="night", night=True, no_stars=True,
    sky=[(0.0, "#9a56b8"), (0.12, "#5c44a8"), (0.38, "#2a2c74"), (1.0, "#141844")],
    clouds=[(0.5, "#3c3684"), (0.75, "#5c489c")])
S.LOOKS["lg_al_red"] = dict(
    exposure=0.32, sat=1.08, contrast=0.07, lift=(0.006, 0.0, 0.004),
    bloom=0.32, bloom_threshold=0.95, bloom_size=0.5,
    haze=dict(color="#7c2448", start=42.0, scale=150.0, max=0.7), dof=_DOF,
    sun=dict(energy=1.1, elev=52.0, az=-34.0, color="#ffd8d2", angle=6.0),
    ambient=dict(color="#a86c8c", strength=0.85), lg="red", night=True, no_stars=True,
    sky=[(0.0, "#c03c50"), (0.12, "#8a2a50"), (0.38, "#481c48"), (1.0, "#22102c")],
    clouds=[(0.5, "#5c2048"), (0.75, "#8a3050")])
S.LOOKS["lg_al_off"] = dict(
    exposure=0.3, sat=1.05, contrast=0.05, lift=(0.0, 0.003, 0.014),
    bloom=0.34, bloom_threshold=0.9, bloom_size=0.6,
    haze=dict(color="#3c4c94", start=45.0, scale=170.0, max=0.72), dof=_DOF,
    sun=dict(energy=1.8, elev=48.0, az=-34.0, color="#dbe4ff", angle=3.0),
    ambient=dict(color="#6474bc", strength=0.62), lg="off", night=True, no_stars=True,
    sky=[(0.0, "#5468ac"), (0.12, "#3a4a94"), (0.38, "#202c6c"), (1.0, "#101844")],
    clouds=[(0.5, "#2c3a80"), (0.8, "#44549a")])

CY, MG, LM, AM, VI, RD = "#2fdcf0", "#ff4fb8", "#b6ff3c", "#ffb84a", "#9a7bff", "#ff3b4e"
MODE = ["night"]


def P(name, color, rough=0.85, spec=0.12):
    return M("lg_" + name, color, rough, spec=spec)


def neon(col, e=1.5):
    """네온 재질: 밤은 제 색, 경보는 빨강, 꺼짐은 어두운 유리관."""
    if MODE[0] == "off":
        return P("neon_off", "#5a6494", 0.5, 0.3)
    if MODE[0] == "red":
        return glow(RD if col in (CY, MG, VI) else "#ff6a5c", e)
    return glow(col, e)


def screen(col, e=0.8):
    """넓은 화면·창 (네온보다 어둡게)."""
    if MODE[0] == "off":
        return P("scr_off", "#2c3664", 0.45, 0.3)
    if MODE[0] == "red":
        return glow("#b81c34", e)
    return glow(col, e)


def link(sh, name, loc=(0, 0, 0), yaw=0.0):
    ob = S._link(bpy.data.objects.new(name, sh.done(name)))
    ob.location, ob.rotation_euler = loc, (0, 0, yaw)
    return ob


def rect(x0, x1, z0, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


def rrect(cx, cz, w, h, r, n=5):
    """모서리가 둥근 네모 (x, z), 반시계."""
    q = []
    for k, (sx, sz) in enumerate(((1, -1), (1, 1), (-1, 1), (-1, -1))):
        for i in range(n + 1):
            a = -math.pi / 2 + math.pi / 2 * (k + i / n)
            q.append((cx + sx * (w / 2 - r) + r * math.cos(a), cz + sz * (h / 2 - r) + r * math.sin(a)))
    return q


def disc(cx, cz, rx, rz=None, n=32, a0=0.0, a1=TAU):
    rz = rx if rz is None else rz
    full = abs(a1 - a0 - TAU) < 1e-6
    return [(cx + rx * math.cos(a0 + (a1 - a0) * k / n), cz + rz * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n if full else n + 1)]


def star(cx, cz, r, q=0.5):
    return [(cx + r * (1 if k % 2 == 0 else q) * math.sin(TAU * k / 10) * -1, cz + r * (1 if k % 2 == 0 else q) * math.cos(TAU * k / 10)) for k in range(10)]


# ------------------------------------------------------------------ 네온 그림 (관으로 그린 선)
def _pics(kind):
    """[(점들, 닫힘, 색 번호)], 크기 -1..1."""
    if kind == "bowl":
        w = lambda k: [(-0.62 + 0.31 * k + 0.09 * math.sin(3.2 * t), 0.02 + 0.62 * t) for t in (i / 10 for i in range(11))]     # noqa: E731
        return [([(-0.95, 0.0), (0.95, 0.0)] + disc(0, 0.0, 0.95, 0.8, 18, 0, -math.pi)[1:-1], True, 0), ([(-0.36, -0.86), (0.36, -0.86)], False, 0),
                (w(0.5), False, 1), (w(1.6), False, 1), (w(2.7), False, 1), ([(0.42, 0.1), (0.98, 0.95)], False, 2), ([(0.68, 0.1), (1.24, 0.82)], False, 2)]
    if kind == "star":
        return [(star(0, 0, 1.0), True, 0)]
    if kind == "fish":
        body = [(0.75 * math.cos(a) - 0.2, 0.52 * math.sin(a)) for a in (0.42 + (TAU - 0.84) * k / 24 for k in range(25))]
        return [(body + [(0.98, -0.5), (0.86, 0.0), (0.98, 0.5)], True, 0), ([(-0.5, 0.14), (-0.49, 0.15)], False, 1), ([(-0.12, -0.24), (0.02, 0.0), (-0.12, 0.24)], False, 1)]
    if kind == "moon":
        return [(disc(0, 0, 0.95, None, 22, 0.75, TAU - 0.75) + disc(0.62, 0, 0.7, None, 14, TAU - 1.22, 1.22)[1:-1] if False else
                 disc(0, 0, 0.95, None, 22, 0.8, TAU - 0.8) + [(0.66 - 0.72 * math.cos(b), 0.68 * math.sin(b)) for b in (-1.2 + 2.4 * k / 12 for k in range(1, 12))], True, 0), (star(0.62, 0.05, 0.3), True, 1)]
    if kind == "cat":
        return [([(-0.8, 0.95), (-0.32, 0.6), (0.32, 0.6), (0.8, 0.95)] + disc(0, -0.05, 0.92, 0.75, 20, 0.45, -math.pi - 0.45), True, 0),
                ([(-0.38, 0.12), (-0.37, -0.06)], False, 1), ([(0.38, 0.12), (0.37, -0.06)], False, 1), ([(-0.22, -0.3), (-0.1, -0.4), (0.0, -0.3), (0.1, -0.4), (0.22, -0.3)], False, 1)]
    if kind == "planet":
        return [(disc(0, 0, 0.6), True, 0), ([(1.12 * math.cos(a) * 0.95 - 0.3 * 0.3 * math.sin(a), 0.38 * math.cos(a) + 0.24 * math.sin(a)) for a in (math.pi * 0.78 + math.pi * 1.44 * k / 20 for k in range(21))], False, 1)]
    raise ValueError(kind)


def sign(x, y, z, s, kind, cols, r=0.1, back=True, frame=None, w=1.0):
    """앞(+y)을 보는 네온 간판. s = 그림 반폭."""
    B = SB("lg_sign")
    for pts, closed, c in _pics(kind):
        q = [(x - a * s, y, z + b * s) for a, b in pts]                  # +y 에서 보면 +x 가 왼쪽이라 뒤집어 그림
        m = neon(cols[c % len(cols)])
        if closed:
            q = q + q[:1]
        rope(B, q, r, m, 10)
        for p in q:
            ball(B, p, r * 1.02, r * 1.02, r * 1.02, m, 12, 8)
    if back:
        sh = Shape()
        W, H = 2.75 * s * w, 2.5 * s
        sh.prism(rrect(x, z, W, H, 0.3 * s), y - 0.62, y - 0.3, P("panel", "#2b2f58", 0.6, 0.25), 0.06)
        link(sh, "lg_signb")
        if frame:
            q = [(a, y - 0.24, b) for a, b in rrect(x, z, W - 0.34, H - 0.34, 0.26 * s)]
            rope(B, q + q[:1], r * 0.85, neon(frame), 10)
    B.build(shadows=False)


# ------------------------------------------------------------------ 전광판과 건물
def billboard(x, y, z, w, h, pic, back=1):
    """거대한 전광판 (글자 없음). 경보 룩에서는 셋 다 큰 느낌표. back=-1 이면 반대쪽(-y)을 봄."""
    sh = Shape()
    f = lambda a, b: (y + a, y + b) if back > 0 else (y - b, y - a)                       # noqa: E731
    d = lambda pts, a, b, m, bv=0.0: sh.prism([(x + (p if back > 0 else -p), z + q) for p, q in pts][::1 if back > 0 else -1], *f(a, b), m, bv)     # noqa: E731
    d(rrect(0, 0, w + 1.1, h + 1.1, 0.9), -1.2, 0.0, P("bbf", "#343a6e", 0.6, 0.25), 0.12)
    d(rrect(0, 0, w, h, 0.6), -0.4, 0.14, screen({"star": "#4a2aa0", "fish": "#0f6f9c", "smile": "#c23a86"}[pic], 0.75))
    u = h / 2
    if MODE[0] == "red":
        t = glow("#ffd9cf", 1.15)
        d([(-0.17 * u, -0.18 * u), (0.17 * u, -0.18 * u), (0.27 * u, 0.72 * u), (0.12 * u, 0.8 * u), (-0.12 * u, 0.8 * u), (-0.27 * u, 0.72 * u)], 0.0, 0.5, t, 0.05)
        d(disc(0, -0.55 * u, 0.2 * u), 0.0, 0.5, t, 0.05)
    elif pic == "star":
        d(star(0, 0.02 * u, 0.74 * u, 0.52), 0.0, 0.5, neon(AM, 1.15), 0.05)
        for a, b, c in ((-0.98, 0.5, 0.17), (1.0, -0.48, 0.2), (0.95, 0.56, 0.12)):
            d(star(a * u, b * u, c * u, 0.5), 0.0, 0.5, neon(CY, 1.1), 0.0)
    elif pic == "fish":
        d([(0.78 * u * math.cos(a) - 0.12 * u, 0.44 * u * math.sin(a)) for a in (TAU * k / 30 for k in range(30))], 0.0, 0.5, neon(AM, 1.1), 0.05)
        d([(0.52 * u, 0.0), (1.08 * u, -0.42 * u), (0.94 * u, 0.0), (1.08 * u, 0.42 * u)], 0.0, 0.42, neon(AM, 1.1), 0.04)
        d(disc(-0.5 * u, 0.1 * u, 0.085 * u), 0.1, 0.62, P("bbeye", "#26306b", 0.5), 0.0)
        for a, b, c in ((-1.0, 0.45, 0.12), (-0.86, 0.72, 0.08)):
            d(disc(a * u, b * u, c * u), 0.0, 0.5, neon(CY, 1.1), 0.0)
    else:
        d(disc(0, 0, 0.7 * u), 0.0, 0.5, neon(LM, 1.0), 0.05)
        for s in (-1, 1):
            d(disc(s * 0.25 * u, 0.16 * u, 0.09 * u, 0.13 * u), 0.1, 0.62, P("bbeye", "#26306b", 0.5), 0.0)
        d(disc(0, -0.1 * u, 0.38 * u, 0.36 * u, 16, math.pi, TAU), 0.1, 0.62, P("bbeye", "#26306b", 0.5), 0.0)
    e = [(px, y + 0.12 * back, pz) for px, pz in rrect(x, z, w + 0.55, h + 0.55, 0.75)]
    B = SB("lg_bbn")
    rope(B, e + e[:1], 0.17, neon(CY if pic != "fish" else MG), 10)
    B.build(shadows=False)
    link(sh, "lg_bb")


WALLS = ("#4a529a", "#5e509c", "#3e5e9c", "#644c90")


def tower(sh, x, y, w, d, h, k, z0=-6.0, front=1):
    """먼 네온 빌딩: 둥근 어깨, 큼직한 빛 띠와 창 몇 개. front: 창이 보이는 쪽 (+1 이면 +y)."""
    m = P("tw%d" % (k % 4), WALLS[k % 4], 0.8, 0.15)
    r = min(1.6, w * 0.22)
    sh.prism([(x - w / 2, z0), (x + w / 2, z0)] + [(x + w / 2 - r + r * math.cos(a), h - r + r * math.sin(a)) for a in (math.pi / 2 * i / 5 for i in range(6))]
             + [(x - w / 2 + r - r * math.sin(a), h - r + r * math.cos(a)) for a in (math.pi / 2 * i / 5 for i in range(6))], y - d / 2, y + d / 2, m, 0.0)
    f = lambda a, b: (y + d / 2 + a, y + d / 2 + b) if front > 0 else (y - d / 2 - b, y - d / 2 - a)      # noqa: E731
    c = (CY, MG, VI, AM)[k % 4]
    if k % 3 == 0:                                                                        # 세로 빛 띠
        for s in (-1, 1):
            sh.prism(rrect(x + s * w * 0.3, h * 0.56, 0.75, h * 0.6, 0.35), *f(-0.3, 0.25), neon(c, 1.1), 0.0)
    elif k % 3 == 1:                                                                      # 큼직한 가로 창
        n = max(2, int(h / 9.0))
        for i in range(n):
            if (i * 5 + k) % 4 != 1:
                sh.prism(rrect(x, h - 4.5 - i * 6.4, w * 0.62, 2.2, 0.5), *f(-0.3, 0.25), screen("#ffc97a" if k % 2 else "#58c8e8", 0.85), 0.0)
    else:                                                                                 # 어깨 띠 둘
        for z in (h - 3.4, h - 6.0):
            sh.prism(rect(x - w / 2 - 0.25, x + w / 2 + 0.25, z, z + 0.95), y - d / 2 - 0.25, y + d / 2 + 0.25, neon(c, 1.1), 0.0)
    if k % 4 == 2:                                                                        # 안테나
        sh.prism(rect(x - 0.35, x + 0.35, h - 0.3, h + 6.0), y - 0.35, y + 0.35, m, 0.0)
        sh.prism(disc(x, h + 6.4, 0.75, None, 16), y - 0.6, y + 0.6, neon(MG, 1.3), 0.15)


def side(sh, s, xw, y0, y1, h, k):
    """골목 옆 건물. s=+1 화면 왼쪽(벽면이 -x 를 봄). 큼직한 창과 층 띠, 1층 가게 셔터."""
    m = P("sd%d" % (k % 4), ("#5f68ac", "#7462ac", "#5474ac", "#7a609e")[k % 4], 0.85, 0.12)
    X = lambda a, b: sorted((s * a, s * b))                                                # noqa: E731
    a, b = X(xw, xw + 9.0)
    sh.prism(rect(a, b, -1.0, h), y0, y1, m, 0.0)
    a, b = X(xw - 0.45, xw + 9.0)
    sh.prism(rect(a, b, h - 0.2, h + 0.7), y0 - 0.2, y1 + 0.2, P("sdc", "#6a68a8", 0.85), 0.12)
    a, b = X(xw - 0.3, xw + 1.0)
    sh.prism(rect(a, b, 6.3, 6.9), y0 + 0.08, y1 - 0.08, P("sdc", "#6a68a8", 0.85), 0.08)
    n = max(1, int((y1 - y0) / 5.2))
    p = (y1 - y0) / n
    for i in range(n):
        yc = y0 + (i + 0.5) * p
        a, b = X(xw - 0.16, xw + 0.5)                                                       # 1층: 둥근 셔터 문
        sh.prism(rect(a, b, -0.5, 5.2), yc - 1.75, yc + 1.75, P("shut%d" % ((i + k) % 2), ("#5f6cae", "#7a5ca0")[(i + k) % 2], 0.7, 0.2), 0.06)
        a, b = X(xw - 0.3, xw + 0.5)
        for z in (1.6, 3.2):
            sh.prism(rect(a, b, z, z + 0.28), yc - 1.7, yc + 1.7, P("shutb", "#4a5494", 0.7, 0.2), 0.05)
        for j in range(int((h - 7.6) / 4.4)):
            z = 8.0 + 4.4 * j
            a, b = X(xw - 0.24, xw + 0.5)
            sh.prism(rect(a, b, z, z + 2.7), yc - 1.35, yc + 1.35, P("wfr", "#2c3260", 0.7, 0.2), 0.08)
            a, b = X(xw - 0.34, xw + 0.5)
            lit = (i * 3 + j * 2 + k) % 5
            mm = screen(("#ffc97a", "#ffc97a", "#58c8e8")[lit], 0.95) if lit < 3 else P("wdk", "#3c4684", 0.4, 0.35)
            sh.prism(rect(a, b, z + 0.28, z + 2.42), yc - 1.07, yc + 1.07, mm, 0.05)


def awning(sh, s, xw, yc, w, c1, c2):
    """옆 가게 차양 (굵은 줄 네 폭)."""
    for i in range(4):
        y0 = yc - w / 2 + w * i / 4
        q = [(xw + 0.1, 6.15), (xw + 0.1, 5.85), (xw - 1.5, 5.2), (xw - 1.55, 4.85), (xw - 1.68, 4.85), (xw - 1.68, 5.35)]
        q = [(s * a, b) for a, b in q]
        sh.prism(q if s < 0 else q[::-1], y0, y0 + w / 4, P("aw_" + (c1, c2)[i % 2][1:], (c1, c2)[i % 2], 0.85), 0.0)


# ------------------------------------------------------------------ 국숫집
def noodle_shop():
    """붉은 천막 국숫집. 주인 자리 (-3.0,-1.0), 계산대 y -0.42..0.42 윗면 z 2.55."""
    off = MODE[0] == "off"
    wd, wd2 = P("nwood", "#a8643c", 0.75, 0.15), P("nwood2", "#7c4630", 0.8, 0.12)
    red, crm = P("ncloth", "#e0463c", 0.85, 0.08), P("ncream", "#ffe6c0", 0.85, 0.08)
    sh = Shape()
    x0, x1 = -6.35, -1.15
    sh.prism(rect(x0 + 0.1, x1 - 0.1, 0.0, 2.35), -0.36, 0.3, wd2, 0.05)                      # 계산대
    sh.prism(rect(x0 - 0.05, x1 + 0.05, 2.25, 2.55), -0.46, 0.48, wd, 0.08)
    for i in range(4):
        a = x0 + 0.38 + i * 1.2
        sh.prism(rect(a, a + 0.96, 0.35, 1.95), 0.1, 0.4, (red, crm)[i % 2], 0.06)
    for x in (x0 + 0.05, x1 - 0.05):                                                        # 기둥
        for y in (-4.3, 0.1):
            sh.prism(rect(x - 0.17, x + 0.17, 0.0, 6.5), y - 0.17, y + 0.17, wd, 0.05)
    sh.prism(rect(x0, x1, 0.0, 6.6), -4.75, -4.4, P("nback", "#c88858", 0.9, 0.05), 0.0)       # 뒷벽과 선반
    for s_, x in ((1, x0), (-1, x1)):
        sh.prism(rect(x - 0.09, x + 0.09, 0.0, 6.4), -4.5, -0.75, P("nside", "#b87850", 0.9, 0.05), 0.0)
    for z in (3.55, 5.05):
        sh.prism(rect(x0 + 0.2, x1 - 0.2, z, z + 0.18), -4.45, -3.6, wd2, 0.05)
    n = 6                                                                                    # 천막: 굵은 줄무늬, 앞자락은 둥근 물결
    w = (x1 - x0 + 0.9) / n
    link(sh, "lg_shop")
    B, G = SB("lg_shopb"), SB("lg_shopg")
    for i in range(n):
        a, m = x0 - 0.45 + w * i, (red, crm)[i % 2]
        sh = Shape()                                                                         # 옆모습을 x 방향으로 뽑아 90도 돌림
        q = [(1.35, 6.05), (1.35, 6.25), (-1.2, 7.35), (-4.95, 7.35), (-4.95, 7.05), (-1.25, 7.05)]
        sh.prism([(p, z) for p, z in q][::-1], -w / 2, w / 2, m, 0.0)
        link(sh, "lg_tent", (a + w / 2, 0, 0), math.pi / 2)
        sh = Shape()
        sh.prism([(a + 0.0, 6.2), (a, 5.75)] + [(a + w / 2 - w / 2 * math.cos(math.pi * k / 10), 5.75 - 0.3 * math.sin(math.pi * k / 10)) for k in range(1, 10)] + [(a + w, 5.75), (a + w, 6.2)], 1.3, 1.42, m, 0.0)
        link(sh, "lg_tentf")
    # 선반의 그릇, 병
    cols = ("#ffe6c0", "#5cb8c8", "#ffd23f", "#e87a8c")
    for j, z in enumerate((3.73, 5.23)):
        for i in range(5):
            x = -5.6 + i * 1.02 + 0.1 * j
            if (i + j) % 3 == 2:
                loft(B, [oval(x, -4.0, z + h, r, r, 20) for h, r in ((0, 0.2), (0.45, 0.24), (0.6, 0.12), (0.8, 0.11))], P("bt%d" % (i % 4), cols[(i + 1) % 4], 0.6, 0.25))
            else:
                for t in range(2):
                    loft(B, [oval(x, -4.0, z + 0.24 * t + h, r, r, 24) for h, r in ((0, 0.18), (0.08, 0.2), (0.3, 0.38), (0.34, 0.36))], P("bt%d" % (i % 4), cols[i % 4], 0.6, 0.25))
    # 솥 (계산대 왼쪽 끝), 김
    px, py = -5.35, -0.02
    st = P("pot", "#8f9ac0", 0.4, 0.45)
    loft(B, [oval(px, py, 2.5 + h, r, r, 32) for h, r in ((0, 0.42), (0.08, 0.5), (0.85, 0.54), (0.95, 0.6), (1.03, 0.58), (1.0, 0.48), (0.8, 0.47))], st)
    ball(B, (px, py, 3.28), 0.47, 0.47, 0.1, P("soup", "#f0b45c", 0.5, 0.25), 28, 12)
    for s_ in (-1, 1):
        capsule(B, (px + s_ * 0.6, py - 0.14, 3.2), (px + s_ * 0.6, py + 0.14, 3.2), 0.07, st, 12)
    sm = P("steam", "#f4f0fa", 0.95, 0.02)
    for k in range(5):
        F = SB("lg_steam%d" % k)
        ball(F, (0, 0, 0), 0.3, 0.26, 0.28, sm, 24, 14)
        ball(F, (0.17, 0.02, 0.12), 0.2, 0.18, 0.2, sm, 20, 12)
        for o in F.build(shadows=False):
            ph = "((frame/48+%.2f)%%1)" % (k / 5)
            o.location = (px, py, 3.4)
            drive(o, "location", "%.2f+2.0*%s" % (3.42, ph), 2)
            drive(o, "location", "%.2f+0.16*sin(%s*6.283+%d)" % (px, ph, k), 0)
            for ax in range(3):
                drive(o, "scale", "0.04+0.96*sin(3.1416*%s)" % ph, ax)
    # 계산대 위 그릇 둘과 젓가락 통
    for x in (-1.75,):
        loft(B, [oval(x, 0.02, 2.55 + h, r, r, 28) for h, r in ((0, 0.2), (0.07, 0.22), (0.36, 0.42), (0.42, 0.43), (0.41, 0.36), (0.3, 0.33))], P("bowlr", "#d8443c", 0.5, 0.3))
        ball(B, (x, 0.02, 2.87), 0.34, 0.34, 0.08, P("soup", "#f0b45c", 0.5, 0.25), 24, 12)
        ball(B, (x + 0.1, 0.1, 2.95), 0.13, 0.13, 0.06, P("egg", "#fff4e0", 0.7), 18, 10)
    loft(B, [oval(-4.35, 0.12, 2.55 + h, r, r, 22) for h, r in ((0, 0.16), (0.42, 0.18), (0.42, 0.13))], P("bt1", cols[1], 0.6, 0.25))
    for a, b in ((-0.05, 0.02), (0.06, 0.03), (0.0, -0.05)):
        capsule(B, (-4.35 + a * 0.5, 0.12 + b * 0.5, 2.6), (-4.35 + a * 2, 0.12 + b * 2, 3.3), 0.04, wd, 10)
    for x in (-5.35, -4.05, -1.95):                                                          # 둥근 의자
        loft(B, [oval(x, 1.25, h, r, r, 28) for h, r in ((0, 0.34), (0.08, 0.36), (0.14, 0.14), (1.2, 0.12), (1.25, 0.3))], P("stl", "#5c6498", 0.5, 0.35))
        loft(B, [oval(x, 1.25, h, r, r, 32) for h, r in ((1.2, 0.42), (1.26, 0.5), (1.44, 0.5), (1.52, 0.42), (1.54, 0.1))], red)
    for x in (-6.45, -1.05):                                                                 # 붉은 종이등
        z, y = 4.95, 1.05
        lm = P("lan_off", "#a84a44", 0.8) if off else glow(RD if MODE[0] == "red" else "#ff6a48", 1.05)
        loft(G, [oval(x, y, z + 0.5 * q, 0.44 * r, 0.44 * r, 28) for q, r in ((-1, 0.5), (-0.8, 0.8), (-0.4, 0.98), (0, 1.03), (0.4, 0.98), (0.8, 0.8), (1, 0.5))], lm)
        for q in (-0.55, 0.55):
            loft(B, [oval(x, y, z + q + h, 0.25, 0.25, 22) for h in (-0.09, 0.09)], wd2)
        capsule(B, (x, y, z + 0.6), (x, y, 6.15), 0.06, wd2, 10)
    B.build()
    G.build(shadows=False)


def machine_claw(x, y):
    """뽑기 기계 (유리 없이 뚫린 틀): 폭 2.5 깊이 2.2 높이 6.4, 앞 +y."""
    sh = Shape()
    bd, bd2, dk = P("clw", "#d84a9c", 0.5, 0.3), P("clw2", "#ffd6ea", 0.55, 0.25), P("clwd", "#3c2a64", 0.7)
    r = lambda a, b, c, d: rect(x + a, x + b, c, d)                                          # noqa: E731
    sh.prism(r(-1.25, 1.25, 0.0, 2.1), y - 1.1, y + 1.1, bd, 0.12)
    sh.prism(r(-1.3, 1.3, 5.3, 6.4), y - 1.15, y + 1.15, bd, 0.16)
    sh.prism(r(-1.1, 1.1, 2.0, 5.4), y - 1.08, y - 0.9, screen("#6a3ac0", 0.7), 0.0)
    for a in (-1.12, 1.12):
        for b in (-0.96, 0.96):
            sh.prism(r(a - 0.12, a + 0.12, 2.0, 5.4), y + b - 0.12, y + b + 0.12, bd2, 0.04)
    sh.prism(rrect(x + 0.45, 1.2, 1.1, 0.9, 0.2), y + 1.0, y + 1.2, dk, 0.04)                 # 꺼내는 구멍
    sh.prism(rect(x - 1.05, x - 0.25, 1.55, 1.75), y + 1.0, y + 1.5, bd2, 0.05)                # 조종판
    sh.prism(star(x, 5.86, 0.42), y + 1.05, y + 1.28, neon(AM, 1.2), 0.0)
    for s in (-1, 1):
        sh.prism(disc(x + s * 0.85, 5.86, 0.17), y + 1.05, y + 1.26, neon(CY, 1.2), 0.0)
    link(sh, "lg_claw_m")
    B = SB("lg_clawb")
    ball(B, (x - 0.82, y + 1.36, 2.12), 0.13, 0.13, 0.13, P("knob", "#ffd23f", 0.4, 0.4), 18, 11)
    capsule(B, (x - 0.82, y + 1.36, 1.7), (x - 0.82, y + 1.36, 2.05), 0.05, dk, 10)
    cs = ("#ffd23f", "#6cd0e8", "#b6ea58", "#ff9ac0", "#c8a8ff", "#ffb070")
    spots = [(-0.72, -0.35, 2.4), (0.0, -0.4, 2.42), (0.72, -0.3, 2.4), (-0.4, 0.35, 2.36), (0.38, 0.4, 2.38), (-0.35, -0.2, 3.0), (0.42, -0.15, 3.02)]
    for i, (a, b, c) in enumerate(spots):                                                     # 귀 달린 동글 인형
        m = P("plush%d" % (i % 6), cs[i % 6], 0.95, 0.04)
        ball(B, (x + a, y + b, c), 0.38, 0.35, 0.36, m, 22, 14)
        for s in (-1, 1):
            ball(B, (x + a + s * 0.23, y + b, c + 0.3), 0.13, 0.1, 0.14, m, 14, 9)
            ball(B, (x + a + s * 0.13, y + b + 0.32, c + 0.05), 0.045, 0.04, 0.06, dk, 12, 8)
    st = P("pot", "#8f9ac0", 0.4, 0.45)
    capsule(B, (x + 0.2, y, 4.5), (x + 0.2, y, 5.4), 0.07, st, 12)
    ball(B, (x + 0.2, y, 4.45), 0.2, 0.2, 0.15, st, 20, 12)
    for k in range(3):
        a = TAU * k / 3 + 0.5
        rope(B, [(x + 0.2 + 0.12 * math.cos(a), y + 0.12 * math.sin(a), 4.42), (x + 0.2 + 0.38 * math.cos(a), y + 0.38 * math.sin(a), 4.15), (x + 0.2 + 0.2 * math.cos(a), y + 0.2 * math.sin(a), 3.86)], 0.055, st, 10)
    B.build()


def machine_vend(x, y):
    """자판기: 폭 2.1 깊이 1.7 높이 5.6. 큼직한 캔 여섯 개."""
    sh = Shape()
    bd = P("vnd", "#2c8cb4", 0.5, 0.3)
    sh.prism(rect(x - 1.05, x + 1.05, 0.0, 5.6), y - 0.85, y + 0.85, bd, 0.14)
    sh.prism(rrect(x + 0.12, 3.75, 1.55, 2.6, 0.18), y + 0.7, y + 0.93, screen("#cfeef8", 0.75), 0.0)
    for z in (2.62, 3.85):
        sh.prism(rect(x - 0.6, x + 0.84, z - 0.12, z), y + 0.8, y + 1.12, P("vndw", "#e4f2fa", 0.5, 0.25), 0.03)
    sh.prism(rrect(x, 0.95, 1.4, 0.7, 0.16), y + 0.75, y + 0.94, P("vndd", "#1c3a64", 0.7), 0.03)
    for i, z in enumerate((3.2, 2.75, 2.3)):
        sh.prism(disc(x - 0.86, z, 0.1, None, 18), y + 0.75, y + 0.98, neon((LM, MG, AM)[i], 1.2), 0.0)
    sh.prism(rrect(x, 5.33, 1.5, 0.26, 0.12), y + 0.75, y + 0.96, neon(CY, 1.2), 0.0)
    link(sh, "lg_vend")
    B = SB("lg_vendb")
    for j, z in enumerate((2.62, 3.85)):
        for i in range(3):
            c = ("#ff6a5c", "#ffd23f", "#7ad65c", "#b48cff", "#ff8ac0", "#ff9a4a")[(i + 3 * j)]
            q = x - 0.36 + 0.48 * i
            loft(B, [oval(q, y + 1.0, z + h, r, r * 0.8, 22) for h, r in ((0, 0.14), (0.05, 0.17), (0.72, 0.17), (0.8, 0.13))], P("can%d" % (i + 3 * j), c, 0.5, 0.3))
    B.build()


def crate(x, y, z, s, yaw, col):
    """둥근 모서리 상자 (굵은 띠 한 줄)."""
    rbox("lg_crate", (x, y, z + s / 2), (s, s, s), P("crt_" + col[1:], col, 0.8, 0.12), bevel=0.1, yaw=yaw)
    rbox("lg_crateb", (x, y, z + s / 2), (s + 0.1, s + 0.1, s * 0.24), P("crtb", "#ffe2a4", 0.8, 0.12), bevel=0.05, yaw=yaw)


def garland(y, z, x0=-7.2, x1=7.2, n=7, sag=1.3, cols=(AM, CY, MG)):
    """골목을 가로지르는 굵은 줄과 동글 전구."""
    B, G = SB("lg_gar"), SB("lg_garl")
    f = lambda t: (x0 + (x1 - x0) * t, y, z - sag * 4 * t * (1 - t))                            # noqa: E731
    rope(B, [f(k / 24) for k in range(25)], 0.075, P("cord", "#2c2f58", 0.8), 10)
    for i in range(n):
        x, yy, zz = f((i + 0.5) / n)
        ball(B, (x, yy, zz - 0.14), 0.13, 0.13, 0.16, P("cord", "#2c2f58", 0.8), 14, 9)
        ball(G, (x, yy, zz - 0.45), 0.27, 0.27, 0.3, neon(cols[i % len(cols)], 1.25), 22, 13)
    B.build(shadows=False)
    G.build(shadows=False)

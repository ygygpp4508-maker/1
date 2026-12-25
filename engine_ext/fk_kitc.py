# -*- coding: utf-8 -*-
"""36편 "밤마다 한 명이 가짜로 바뀌는 대피소" 세트C(대피소 바깥·봄에 파낸 자리·봄 마을) 공용 부품 + 룩 (engine_ext, 2026-12).
전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음). 완전 오리지널, 글씨·로고 없음.

render/ 에 복사해서 setlib/fk_out·fk_dig·fk_vill 이 import 한다. import 되면 LOOKS 에 룩을 등록한다. (31편 kw_kita 필요)
룩: fk_out_storm fk_out_night / fk_dig_spring / fk_vill_day fk_vill_morn
움직임(눈발·연기·빨래)은 프레임 식 드라이버라 어느 프레임부터 렌더해도 이어진다 (48프레임 반복).
반짝임 방지: 붙는 부품은 0.06 이상 띄우거나 파묻음. 가는 선·작은 점·반투명 재질 없음 (눈발과 연기도 불투명, 크기로 나타나고 사라짐).
"""
import math

import bpy

import kw_kita as W
import sets as S

K, D = W.K, W.D
M, glow, SB, Batch, drive = K.M, K.glow, K.SB, K.Batch, K.drive

_DOF = ((18.0, 0.0), (10.0, 2.5), (5.5, 5.0))
S.LOOKS["fk_out_storm"] = dict(
    exposure=0.16, sat=1.02, contrast=0.05, lift=(0.0, 0.003, 0.01),
    bloom=0.3, bloom_threshold=0.92, bloom_size=0.55,
    haze=dict(color="#8799b2", start=24.0, scale=62.0, max=0.9), dof=_DOF,
    sun=dict(energy=1.25, elev=48.0, az=34.0, color="#dfe8f8", angle=10.0),
    ambient=dict(color="#a3b1c8", strength=0.84), fk="storm", no_stars=True, lights=1.0,
    sky=[(-0.2, "#8a9cb5"), (0.0, "#8799b2"), (0.15, "#7489a6"), (0.45, "#5c718f"), (1.0, "#495c79")],
    clouds=[(0.35, "#667b99"), (0.65, "#8497b0")])
S.LOOKS["fk_out_night"] = dict(
    exposure=0.2, sat=1.0, contrast=0.05, lift=(0.0, 0.003, 0.014),
    bloom=0.42, bloom_threshold=0.86, bloom_size=0.6,
    haze=dict(color="#34486f", start=30.0, scale=100.0, max=0.85), dof=_DOF,
    sun=dict(energy=1.55, elev=46.0, az=36.0, color="#cfdcff", angle=5.0),
    ambient=dict(color="#7488b8", strength=0.62), fk="night", night=True, no_stars=True, lights=1.0,
    sky=[(-0.2, "#3a4f78"), (0.0, "#364a72"), (0.12, "#283a60"), (0.4, "#1a2848"), (1.0, "#101a34")],
    clouds=[(0.5, "#2c3d62"), (0.8, "#42567e")])
S.LOOKS["fk_dig_spring"] = dict(
    exposure=0.04, sat=1.08, contrast=0.04, lift=(0.004, 0.003, 0.002),
    bloom=0.22, bloom_threshold=0.95, bloom_size=0.5,
    haze=dict(color="#cfe8f6", start=60.0, scale=240.0, max=0.62), dof=_DOF,
    sun=dict(energy=2.4, elev=29.0, az=30.0, color="#fff0d2", angle=3.0),
    ambient=dict(color="#bcd0ee", strength=0.74), fk="spring",
    sky=[(-0.2, "#e4f4fa"), (0.0, "#dcf1fa"), (0.1, "#b4dff7"), (0.35, "#74bdf0"), (1.0, "#4796e0")],
    clouds=[(0.6, "#dcedf8"), (0.85, "#f4fafd")])
S.LOOKS["fk_vill_day"] = dict(
    exposure=0.02, sat=1.1, contrast=0.05, lift=(0.004, 0.002, 0.0),
    bloom=0.22, bloom_threshold=0.95, bloom_size=0.5,
    haze=dict(color="#d2eaf4", start=65.0, scale=260.0, max=0.6), dof=_DOF,
    sun=dict(energy=2.6, elev=44.0, az=38.0, color="#fff0d2", angle=2.5),
    ambient=dict(color="#b8ceee", strength=0.7), fk="day",
    sky=[(-0.2, "#e6f5fa"), (0.0, "#def2fa"), (0.1, "#b2dff7"), (0.35, "#70baf0"), (1.0, "#4292e0")],
    clouds=[(0.6, "#dcedf8"), (0.85, "#f4fafd")])
S.LOOKS["fk_vill_morn"] = dict(
    exposure=0.06, sat=1.0, contrast=0.04, lift=(0.002, 0.004, 0.01),
    bloom=0.28, bloom_threshold=0.92, bloom_size=0.55,
    haze=dict(color="#d4dcea", start=34.0, scale=120.0, max=0.78), dof=_DOF,
    sun=dict(energy=1.8, elev=27.0, az=50.0, color="#ffe6c4", angle=5.0),
    ambient=dict(color="#aebfe2", strength=0.8), fk="morn",
    sky=[(-0.2, "#f2e8e0"), (0.0, "#f4e8dc"), (0.1, "#e2e2ea"), (0.35, "#b4cbe8"), (1.0, "#86abd8")],
    clouds=[(0.6, "#ece2e4"), (0.85, "#fbf2ea")])


# ------------------------------------------------------------------ 재질
def noise(n, scale, detail=0.5):
    nz = n.nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = scale, detail
    n.nt.links.new(n.pos, nz.inputs["Vector"])
    return nz.outputs["Fac"]


def slope_mat(name, rock, snow, lo=0.5, hi=0.68):
    """가파른 면은 바위색, 누운 면은 눈색."""
    def mk(nm):
        n = K.Nodes(nm, 0.92, 0.06)
        g, s = n.nt.nodes.new("ShaderNodeNewGeometry"), n.nt.nodes.new("ShaderNodeSeparateXYZ")
        n.nt.links.new(g.outputs["Normal"], s.inputs[0])
        return n.done(n.mix(D.ramp01(n, s.outputs["Z"], lo, hi), rock, snow))
    return K.cached(name, mk)


def leaf_mat(name, low, top):
    """잎·꽃 덩어리: 위를 보는 면은 밝고 아래는 짙게."""
    def mk(nm):
        n = K.Nodes(nm, 0.9, 0.08)
        g, s = n.nt.nodes.new("ShaderNodeNewGeometry"), n.nt.nodes.new("ShaderNodeSeparateXYZ")
        n.nt.links.new(g.outputs["Normal"], s.inputs[0])
        return n.done(n.mix(D.ramp01(n, s.outputs["Z"], -0.75, 0.8), low, top))
    return K.cached(name, mk)


# ------------------------------------------------------------------ 땅과 산
def mountain(name, cx, cy, R, h, seed, m, folds=7, step=9.0):
    """각진 면의 산. 봉우리에서 능선이 퍼져 내려옴."""
    def f(x, y):
        dx, dy = x - cx, (y - cy) * 1.25
        d, a = math.hypot(dx, dy) / R, math.atan2(dy, dx)
        w = 0.5 + 0.5 * math.cos(folds * a + 2.2 * d * math.sin(seed + a) + seed)
        return -8.0 + h * max(0.0, 1.0 - d) ** 1.25 * (1 - 0.34 * w * min(1.0, 2.6 * d))
    nx, ny = int(R / step), int(R * 0.8 / step)
    j = lambda i, k, q: 0.36 * step * math.sin(12.9898 * i + 78.233 * k + 37.7 * q + seed)    # noqa: E731
    P = {}
    for k in range(-ny, ny + 1):
        for i in range(-nx, nx + 1):
            x, y = cx + step * (i + (0.5 if k % 2 else 0.0)), cy + step * k
            if (i, k) != (0, 0):
                x, y = x + j(i, k, 1), y + j(i, k, 2)
            P[i, k] = (x, y, f(x, y))
    ids = {q: n for n, q in enumerate(P)}
    fs = []
    for k in range(-ny, ny):
        for i in range(-nx, nx):
            a, b, c, d = ids[i, k], ids[i + 1, k], ids[i + 1, k + 1], ids[i, k + 1]
            fs += [(a, b, c), (a, c, d)] if k % 2 else [(a, b, d), (b, c, d)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(list(P.values()), [], fs)
    me.materials.append(m)
    return S._link(bpy.data.objects.new(name, me))


def ring_of_mountains(name, m, far=1.0):
    """둘레의 산 (앞뒤 모두, 반대 샷용)."""
    for i, (x, y, R, h, s, f) in enumerate(((4, -200, 125, 72, 0.7, 7), (88, -175, 85, 46, 2.1, 6), (-84, -170, 82, 42, 3.4, 6),
                                            (-10, 215, 120, 60, 4.6, 7), (98, 190, 88, 44, 5.2, 6), (-98, 195, 90, 46, 1.4, 6))):
        mountain("%s%d" % (name, i), x * far, y * far, R, h, s, m, f)


# ------------------------------------------------------------------ 나무와 꽃
def fir(B, G, x, y, z, s, wood, leaf, snow, rng, full=True):
    """통통한 전나무 (층층 고깔). snow 를 주면 층마다 두툼한 눈. B = 나무, G = 눈 Batch."""
    K.cyl(B, (x, y, z - 0.4), (0, 0, 1), 0.42 * s, 2.2 * s, wood, sides=16)
    n = 4
    for i in range(n):
        r, z0, h = (2.7 - 0.55 * i) * s, z + (1.3 + 1.75 * i) * s, (3.0 - 0.2 * i) * s
        W.lathe(B, x, y, [(r * 0.55, z0 + 0.12 * s), (r, z0), (r * 0.96, z0 + 0.3 * s), (r * 0.5, z0 + 0.5 * h), (0.06, z0 + h)], leaf, 22)
        if snow and (full or i % 2):
            a, b = r * 0.8, z0 + 0.62 * s
            W.lathe(G, x, y, [(a * 0.8, b - 0.06 * s), (a, b), (a * 0.94, b + 0.24 * s), (r * 0.46, z0 + 0.52 * h + 0.24 * s), (0.14 * s, z0 + h + 0.1 * s), (0.03, z0 + h + 0.14 * s)], snow, 22)


def round_tree(name, x, y, z, s, wood, leaves, rng):
    """둥근 꽃나무: 굵은 줄기 + 뭉실한 덩어리."""
    B = SB(name)
    W.tube(B, [(x, y, z - 0.4), (x + 0.16 * s, y, z + 1.6 * s), (x - 0.14 * s, y, z + 3.2 * s), (x, y, z + 5.2 * s)], 0.42 * s, wood, 18, 5)
    W.lathe(B, x, y, W.curve([(0.86 * s, z - 0.3), (0.6 * s, z + 0.22 * s), (0.44 * s, z + 0.8 * s), (0.34 * s, z + 1.2 * s)], 4), wood, 22)
    a0 = rng.uniform(0, 6.28)
    for i in range(3):
        a = a0 + i * 2.09
        K.capsule(B, (x, y, z + (2.6 + 0.3 * i) * s), (x + 1.8 * s * math.cos(a), y + 1.8 * s * math.sin(a), z + 4.8 * s), 0.2 * s, wood, 12)
    B.build()
    G = SB(name + "_l")
    pts = [(0.0, 0.0, 6.2, 2.1)]
    for n, d, h, r in ((6, 1.9, 5.1, 1.35), (5, 1.35, 7.0, 1.3)):
        b = rng.uniform(0, 6.28)
        for i in range(n):
            a = b + 2 * math.pi * i / n + rng.uniform(-0.2, 0.2)
            pts.append((d * math.cos(a), d * math.sin(a), h + rng.uniform(-0.3, 0.3), r * rng.uniform(0.9, 1.12)))
    for i, (dx, dy, h, r) in enumerate(pts):
        K.ball(G, (x + dx * s, y + dy * s, z + h * s), r * s, r * s, r * 0.86 * s, leaves[i % len(leaves)], 28, 15)
    G.build()


def flower(B, x, y, z, s, stem, petal, heart, rng):
    """노란 꽃 한 송이: 굵은 줄기, 잎 두 장, 꽃잎 다섯 (앞 위를 봄)."""
    a = rng.uniform(-0.25, 0.25)
    h = rng.uniform(0.75, 1.1) * s
    top = (x + a * 0.5 * s, y + 0.1 * s, z + h)
    K.capsule(B, (x, y, z - 0.15), top, 0.07 * s, stem, 10)
    for k in (-1, 1):
        K.ball(B, (x + k * 0.24 * s, y, z + 0.2 * s), 0.27 * s, 0.12 * s, 0.09 * s, stem, 14, 8)
    for k in range(5):
        q = 2 * math.pi * k / 5 + a
        u, v = 0.23 * s * math.cos(q), 0.23 * s * math.sin(q)
        K.ball(B, (top[0] + u, top[1] + 0.06 * s - 0.35 * v, top[2] + v * 0.94), 0.19 * s, 0.11 * s, 0.19 * s, petal, 16, 9)
    K.ball(B, (top[0], top[1] + 0.15 * s, top[2] + 0.02 * s), 0.13 * s, 0.1 * s, 0.13 * s, heart, 14, 8)


def sprout(B, x, y, z, s, m, rng):
    """새싹: 통통한 떡잎 두 장."""
    h = rng.uniform(0.22, 0.32) * s
    K.capsule(B, (x, y, z - 0.12), (x, y, z + h), 0.055 * s, m, 10)
    for k in (-1, 1):
        for q, e in ((0.12, 0.02), (0.24, 0.07), (0.34, 0.14)):                             # 끝으로 갈수록 살짝 들린 잎
            r = 0.15 * s * (1.0 - 0.9 * abs(q - 0.22))
            K.ball(B, (x + k * q * s, y + 0.02 * s, z + h + e * s), r, r * 0.85, 0.06 * s, m, 16, 9)


# ------------------------------------------------------------------ 대피소
DOME = (0.0, -9.0, 8.0, 0.94)                                                              # 가운데 x, y, 반지름, 위아래 비율


def dome_pt(az, el, r=None, kz=None):
    """돔 겉면의 점과 바깥 방향. az 0 = +y (카메라 쪽), + 는 +x 쪽 (도)."""
    cx, cy, R, k = DOME
    r, k = r or R, kz or k
    a, e = math.radians(az), math.radians(el)
    d = (math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e))
    q = math.sqrt(d[0] ** 2 + d[1] ** 2 + (d[2] / k) ** 2)
    return (cx + r * d[0], cy + r * d[1], r * k * d[2]), (d[0] / q, d[1] / q, d[2] / k / q)


def shelter(lit=True):
    """반쯤 묻힌 둥근 콘크리트 대피소: 둥근 창 둘, 두꺼운 철문, 굴뚝, 두툼한 눈 모자."""
    con, con2 = M("fk_c_con", "#8d98a6", 0.9, spec=0.12), M("fk_c_con2", "#717d8d", 0.88, spec=0.14)
    iron, snow = M("fk_c_iron", "#4f5a68", 0.5, spec=0.45), M("fk_c_cap", "#e4ebf5", 0.92, spec=0.08)
    gl = glow("#ffcc62", 2.0) if lit else M("fk_c_win", "#9fb4c8", 0.4)
    ring = lambda el, r: [dome_pt(360.0 * i / 64, el, r)[0] for i in range(64)][::-1]        # noqa: E731
    B = SB("fk_c_dome")
    K.loft(B, [ring(e, 8.0) for e in (-16, -6, 4, 14, 24, 34, 44, 54, 64, 74, 82, 89)], con)
    B.build()
    B = SB("fk_c_rib")                                                                     # 굵은 갈비 띠
    for az in (-62, 62):
        rows = []
        for e in range(-10, 60, 5):
            (p, n) = dome_pt(az, e, 8.0)
            t = (math.cos(math.radians(az)), -math.sin(math.radians(az)), 0.0)
            rows.append([tuple(p[k] + t[k] * u + n[k] * v for k in range(3)) for u, v in ((-0.5, -0.3), (0.5, -0.3), (0.5, 0.2), (0.36, 0.32), (-0.36, 0.32), (-0.5, 0.2))])
        K.loft(B, rows, con2)
    K.smooth(B.build(), 35)
    # 눈 모자 (물결치는 두툼한 가장자리)
    edge = lambda i: 47.0 + 5.0 * math.sin(2 * math.pi * i / 64 * 5 + 0.6) + 3.0 * math.sin(2 * math.pi * i / 64 * 3 + 2.0)      # noqa: E731
    rows = []
    for t, r in ((0.0, 7.8), (-0.02, 8.16), (0.02, 8.4), (0.1, 8.55), (0.28, 8.62), (0.5, 8.64), (0.72, 8.64), (0.9, 8.64), (0.985, 8.64)):
        rows.append([dome_pt(360.0 * i / 64, edge(i) + (89.0 - edge(i)) * t, r)[0] for i in range(64)][::-1])
    B = SB("fk_c_domesnow")
    K.loft(B, rows, snow)
    B.build()
    B = Batch("fk_c_win")
    for az in (-37, 37):                                                                   # 둥근 창
        p, n = dome_pt(az, 27, 8.0)
        at = lambda q: tuple(p[k] + n[k] * q for k in range(3))                              # noqa: E731
        K.cyl(B, at(-0.5), n, 1.32, 0.86, con2, sides=48)
        K.cyl(B, at(-0.4), n, 1.12, 0.92, iron, sides=48)
        K.cyl(B, at(-0.3), n, 0.92, 0.9, gl, sides=48)
        if lit:
            q = at(1.6)
            K.light(q, "#ffc860", 60.0, 0.5)
    K.smooth(B.build(), 40)
    # 문간: 둥근 콘크리트 굴 + 철문
    a = [(2.5 * math.cos(math.pi * i / 28), 3.2 + 2.5 * math.sin(math.pi * i / 28)) for i in range(29)]
    out = [(2.5, -0.4)] + a + [(-2.5, -0.4)]
    B = Batch("fk_c_porch")
    K.loft(B, [[(x, y, z) for x, z in out][::-1] for y in (-3.6, 0.2)], con2)
    K.bev(B.build(), 0.1)
    d = [(1.8, 0.1)] + [(1.8 * math.cos(math.pi * i / 28), 3.2 + 1.8 * math.sin(math.pi * i / 28)) for i in range(29)] + [(-1.8, 0.1)]
    B = Batch("fk_c_door")
    K.loft(B, [[(x, y, z) for x, z in d][::-1] for y in (-0.6, 0.36)], iron)
    for z in (1.4, 3.7):
        B.box((0.0, 0.36, z), (2.9, 0.34, 0.42), con2)
    K.bev(B.build(), 0.07)
    B = SB("fk_c_wheel")                                                                   # 둥근 문손잡이
    W.torus(B, (0.0, 0.8, 2.55), 0.5, 0.11, M("fk_c_brass", "#c99a4e", 0.4, spec=0.5), "y", 36, 12)
    for q in (0.5, 2.6, 4.7):
        K.capsule(B, (0.0, 0.74, 2.55), (0.48 * math.cos(q), 0.78, 2.55 + 0.48 * math.sin(q)), 0.08, M("fk_c_brass", "#c99a4e", 0.4, spec=0.5), 12)
    K.cyl(B, (0.0, 0.2, 2.55), (0, 1, 0), 0.17, 0.66, iron, sides=18)
    B.build()
    B = SB("fk_c_porchsnow")
    rows = []
    for i in range(25):                                                                    # 문간 위 눈
        t = math.radians(18 + 144 * i / 24)
        e = math.sin(math.pi * i / 24) ** 0.5
        c, s = math.cos(t), math.sin(t)
        rows.append([(c * r, y, 3.2 + s * r) for r, y in ((2.4, -3.4), (2.4, 0.34 * e), (2.4 + 0.3 * e, 0.42 * e), (2.4 + 0.56 * e, 0.1), (2.4 + 0.6 * e, -1.5), (2.4 + 0.5 * e, -3.4))])
    K.loft(B, rows, snow)
    B.build()
    B = Batch("fk_c_chim")
    W.lathe(B, -3.6, -10.4, [(0.6, 5.0), (0.6, 9.2), (0.86, 9.25), (0.86, 9.6), (0.5, 9.62), (0.42, 9.2)], iron, 32)
    W.lathe(B, -3.6, -10.4, [(0.7, 7.3), (1.1, 7.3), (1.02, 7.8), (0.64, 7.95)], snow, 32)
    K.smooth(B.build(), 40)


def ruin():
    """무너진 대피소의 남은 벽: 돔 뒤쪽 반이 들쭉날쭉하게 남음 (두께 0.8)."""
    con, con2 = M("fk_c_con", "#a3acb6", 0.9, spec=0.12), M("fk_c_con2", "#87929f", 0.88, spec=0.14)
    hs = (1.6, 2.4, 2.2, 3.6, 4.3, 4.1, 5.2, 4.6, 3.2, 3.5, 4.8, 5.6, 5.3, 4.0, 4.4, 3.0, 2.0, 2.3, 1.4)
    B = Batch("fk_c_ruin")
    rows = []
    for i, h in enumerate(hs):
        az = 68.0 + 224.0 * i / (len(hs) - 1)
        for hh in ((h,) if i in (0, len(hs) - 1) else (hs[i - 1] * 0.35 + h * 0.65, h)):
            a = math.radians(az - (3.0 if hh != h else 0.0))
            q = lambda r, z: (r * math.sqrt(1 - (z / 7.6) ** 2) * math.sin(a), -9.0 + r * math.sqrt(1 - (z / 7.6) ** 2) * math.cos(a), z)     # noqa: E731
            rows.append([q(8.0, 0) [:2] + (-0.4,), q(8.0, hh * 0.5), q(8.0, hh), q(7.2, hh - 0.12), q(7.2, hh * 0.5), q(7.2, 0)[:2] + (-0.4,)])
    K.loft(B, rows, con)
    K.bev(B.build(), 0.07)
    return con, con2


# ------------------------------------------------------------------ 움직이는 눈과 연기
def frac(o):
    return "((frame/48+%.4f)-floor(frame/48+%.4f))" % (o, o)


def snowfall(n, y0, y1, rng, storm=True):
    """굵은 눈발 (불투명, 양 끝에서 크기 0). storm: 화면 왼쪽(+x)에서 오른쪽으로 몰아침."""
    m = M("fk_c_flake", "#f4f8ff", 0.9, spec=0.05)
    m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = S.hexcol("#dfe8f8")
    m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.25
    for i in range(n):
        y = y0 + (y1 - y0) * ((i * 0.618034) % 1.0)
        w = 5.0 + (18.0 - y) * 0.36                                                        # 멀수록 넓게
        B = SB("fk_c_fl%d" % i)
        r = rng.uniform(0.1, 0.17)
        if storm:
            K.ball(B, (0, 0, 0), r * 2.4, r * 0.8, r * 0.8, m, 18, 10)
        else:
            K.ball(B, (0, 0, 0), r, r, r, m, 16, 10)
            K.ball(B, (r * 0.8, 0, -r * 0.5), r * 0.66, r * 0.66, r * 0.66, m, 12, 8)
        f = frac((i * 0.7548777) % 1.0)
        L, dz = (rng.uniform(13, 17), rng.uniform(2.6, 4.4)) if storm else (rng.uniform(1.0, 2.2), rng.uniform(4.5, 6.5))
        x0 = -w + 2 * w * ((i * 0.5698403 + 0.13) % 1.0) + L / 2
        z0 = rng.uniform(1.0, 9.0 + (18.0 - y) * 0.32) + dz / 2
        for o in B.build(shadows=False):
            if storm:
                o.rotation_euler = (0.0, -math.atan2(dz, L), 0.0)
            o.location = (x0, y, z0)
            drive(o, "location", "%.3f-%.3f*%s" % (x0, L, f), 0)
            drive(o, "location", "%.3f-%.3f*%s+%.3f*sin(2*pi*%s+%.2f)" % (z0, dz, f, 0.3 if storm else 0.12, f, i * 1.3), 2)
            for k in range(3):
                drive(o, "scale", "sin(pi*%s)+0.0001" % f, k)


def smoke(x, y, z, r, col, n=5, h=4.0, side=-3.0):
    """굴뚝 연기: 둥근 덩어리가 커지며 바람에 밀려 오름 (48프레임 반복)."""
    m = M("fk_c_smoke", col, 0.95, spec=0.02)
    for i in range(n):
        B = SB("fk_c_smk%d" % i)
        K.ball(B, (0, 0, 0), 1.0, 1.0, 0.86, m, 24, 14)
        K.ball(B, (0.75, 0.1, -0.25), 0.64, 0.6, 0.54, m, 20, 12)
        K.ball(B, (-0.68, 0.1, -0.28), 0.58, 0.56, 0.48, m, 20, 12)
        f = frac(i / n)
        for o in B.build(shadows=False):
            o.location = (x, y, z)
            for k in range(3):
                drive(o, "scale", "%.3f*sin(pi*%s)*(0.6+0.7*%s)+0.0001" % (r, f, f), k)
            drive(o, "location", "%.3f+%.3f*%s" % (z, h, f), 2)
            drive(o, "location", "%.3f+%.3f*%s*%s" % (x, side, f, f), 0)


# ------------------------------------------------------------------ 마을
def place(obs, x, y, z, yaw):
    for o in obs:
        o.location, o.rotation_euler = (x, y, z), (0.0, 0.0, math.radians(yaw))


def cottage(name, x, y, z, yaw, w, d, h, wall, roof, door, s=1.0):
    """작은 집: 도톰한 처마 지붕, 둥근 문, 창 둘, 굴뚝. 앞은 +y (yaw 로 돌림)."""
    wl, rf = M("fk_c_w" + wall[1:], wall, 0.9, spec=0.08), M("fk_c_r" + roof[1:], roof, 0.75, spec=0.18)
    dr, fr = M("fk_c_d" + door[1:], door, 0.65, spec=0.2), M("fk_c_wfr", "#fff8ea", 0.65, spec=0.2)
    gl, st = M("fk_c_wgl", "#8fc4de", 0.35, spec=0.4), M("fk_c_stone", "#b8b2a6", 0.92, spec=0.08)
    f, p = d / 2, h + w * 0.42
    B = Batch(name)
    K.loft(B, [[(a, yy, b) for a, b in ((-w / 2, -0.8), (w / 2, -0.8), (w / 2, h), (0.0, p), (-w / 2, h))][::-1] for yy in (-f, f)], wl)
    B.box((0, 0, 0.05), (w + 0.5, d + 0.5, 1.1), st)
    B.box((w * 0.27, -d * 0.16, p), (1.1, 1.1, 2.6), st)
    obs = K.bev(B.build(), 0.06)
    B = Batch(name + "r")
    t, e = 0.5, 0.9
    k = (p - h) / (w / 2)
    P = [(-w / 2 - e, h - e * k + 0.06), (0.0, p + 0.06), (w / 2 + e, h - e * k + 0.06), (w / 2 + e, h - e * k + t + 0.06), (0.0, p + t + 0.16), (-w / 2 - e, h - e * k + t + 0.06)]
    K.loft(B, [[(a, yy, b) for a, b in P][::-1] for yy in (-f - 0.8, f + 0.8)], rf)
    obs += K.bev(B.build(), 0.14)
    B = Batch(name + "d")
    ar = lambda r, z1, z0: [(r, z0)] + [(r * math.cos(math.pi * i / 20), z1 + r * math.sin(math.pi * i / 20)) for i in range(21)] + [(-r, z0)]     # noqa: E731
    for q, m, o in ((ar(1.45, 3.0, 0.3), fr, 0.32), (ar(1.12, 3.0, 0.62), dr, 0.46)):
        K.loft(B, [[(a, yy, b) for a, b in q][::-1] for yy in (f - 0.3, f + o)], m)
    if w > 7.5:
        for sx in (-1, 1):
            cx = sx * (w / 2 - 1.5)
            B.box((cx, f + 0.04, 3.1), (1.9, 0.6, 1.9), fr)
            B.box((cx, f + 0.12, 3.1), (1.4, 0.6, 1.4), gl)
            B.box((cx, f + 0.2, 3.1), (0.2, 0.62, 1.5), fr)
            B.box((cx, f + 0.26, 2.0), (2.2, 0.9, 0.34), fr)
    K.cyl(B, (0.0, f - 0.3, h + (p - h) * 0.42), (0, 1, 0), 0.74, 0.66, fr, sides=36)
    K.cyl(B, (0.0, f - 0.3, h + (p - h) * 0.42), (0, 1, 0), 0.5, 0.76, gl, sides=36)
    obs += K.bev(B.build(), 0.04)
    place(obs, x, y, z, yaw)

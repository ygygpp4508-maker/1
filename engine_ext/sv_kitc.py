# -*- coding: utf-8 -*-
"""33편 "눈사람의 여름휴가" 세트C(노을 바다·냉동 트럭 안) 공용 부품 + 룩 (engine_ext, 2026-12).
전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음). 완전 오리지널, 글씨·로고 없음.
render/ 에 복사해서 setlib/sv_beach·sv_truck 이 import 한다. import 되면 LOOKS 에 룩을 등록한다 (24~26편 부품 재사용).

룩: sv_beach_sun(해가 막 지는 주황·분홍) sv_beach_dusk(보랏빛, 남은 노을) sv_beach_day(맑은 낮) sv_truck_in(시원한 하늘빛)
노을 룩은 해가 바다 쪽(-y)에 있어 그림자가 카메라 쪽으로 길게 눕고, 얼굴은 그림자 없는 앞 채움 빛으로 밝힌다.
반짝임 방지: 물거품은 물 재질 안의 색. 물결은 큰 덩어리만. 반투명 재질·가는 선 없음.
"""
import math

import bpy

import gp_kitc as K
import mu_kita as D
import sets as S

M, glow, ball, cyl, loft, oval, rbox = K.M, K.glow, K.ball, K.cyl, K.loft, K.oval, K.rbox
SB, Batch, Nodes, capsule, ss, drive = K.SB, K.Batch, K.Nodes, K.capsule, K.ss, D.drive
ramp01, sky_glow = D.ramp01, D.sky_glow
_DOF = ((18.0, 0.0), (10.0, 2.5), (5.5, 5.0))
_NOSUN = dict(energy=0.0, elev=60.0, az=-30.0, color="#ffffff", angle=1.0, shadow=False)

S.LOOKS["sv_beach_sun"] = dict(
    exposure=0.06, sat=1.08, contrast=0.05, lift=(0.006, 0.002, 0.004),
    bloom=0.42, bloom_threshold=0.9, bloom_size=0.65,
    haze=dict(color="#ffb48a", start=90.0, scale=300.0, max=0.72), dof=_DOF,
    sun=dict(energy=2.3, elev=25.0, az=171.0, color="#ffc48c", angle=2.5),
    ambient=dict(color="#c4a8dc", strength=0.74), sea="sun", no_stars=True,
    sky=[(0.0, "#ffd98c"), (0.05, "#ffbb74"), (0.15, "#ff9478"), (0.32, "#ee7c98"), (0.6, "#ae72b8"), (1.0, "#6a5cac")],
    clouds=[(0.5, "#f08c88"), (0.75, "#ffc6a2")])
S.LOOKS["sv_beach_dusk"] = dict(
    exposure=0.16, sat=1.1, contrast=0.05, lift=(0.006, 0.003, 0.012),
    bloom=0.42, bloom_threshold=0.88, bloom_size=0.62,
    haze=dict(color="#e08ca4", start=90.0, scale=300.0, max=0.7), dof=_DOF,
    sun=dict(energy=1.3, elev=24.0, az=171.0, color="#ff9e9c", angle=4.0),
    ambient=dict(color="#8c84d0", strength=0.8), sea="dusk", no_stars=True,
    sky=[(0.0, "#ffa888"), (0.05, "#f28a92"), (0.15, "#bc70ac"), (0.34, "#7c5cb2"), (0.62, "#4c4a9c"), (1.0, "#30367c")],
    clouds=[(0.5, "#7c5cac"), (0.75, "#c480b0")])
S.LOOKS["sv_beach_day"] = dict(
    exposure=0.0, sat=1.1, contrast=0.05, lift=(0.0, 0.0, 0.0),
    bloom=0.24, bloom_threshold=0.95, bloom_size=0.5,
    haze=dict(color="#d0eef6", start=90.0, scale=330.0, max=0.72), dof=_DOF,
    sun=dict(energy=2.9, elev=52.0, az=36.0, color="#fff2da", angle=2.0),
    ambient=dict(color="#b4d0f2", strength=0.72), sea="day",
    sky=[(0.0, "#dcf4fa"), (0.07, "#aee2f8"), (0.28, "#5cb6f2"), (0.8, "#2e86e0")],
    clouds=[(0.5, "#dcebf4"), (0.75, "#ffffff")])
S.LOOKS["sv_truck_in"] = dict(
    exposure=0.04, sat=1.1, contrast=0.05, lift=(0.0, 0.003, 0.008),
    bloom=0.3, bloom_threshold=0.93, bloom_size=0.55, haze=None, dof=_DOF, sun=dict(_NOSUN),
    ambient=dict(color="#b0d2f4", strength=0.66), lights=1.0,
    sky=[(0.0, "#cfe8f6"), (0.3, "#a4d0f0"), (1.0, "#78b0e4")],
    clouds=[(0.5, "#cfe8f6"), (0.75, "#e4f4fc")])

SEA = {   # 먼 바다, 가운데, 얕은 물, 물가, 거품, 빛길
    "sun": ("#8a64aa", "#cc7ea2", "#f4a894", "#ffd0ae", "#fff4e6", "#ffe2a0"),
    "dusk": ("#4c4c98", "#7466b6", "#a688cc", "#d4b0dc", "#f8eaf8", "#ffb8a0"),
    "day": ("#1f86cc", "#1fb0c8", "#62dccc", "#a8f0de", "#ffffff", None)}
LEVEL = -0.16                                                     # 물 면 평균 높이 (물가 선 y -6)


# ------------------------------------------------------------------ 바다
def slope(y):
    """물가 모래 비탈 (y -4 부터 바다 쪽으로 천천히 낮아짐)."""
    t = max(0.0, -4.0 - y)
    return -0.12 * t * t / (t + 1.0) - 6.0 * ss((-18.0 - y) / 26.0)


def wob(x):
    return 0.42 * math.sin(x * 0.21 + 0.8) + 0.16 * math.sin(x * 0.47)


def sea(mode, shoal):
    """불투명한 바다 한 장 (48프레임 반복). 큰 물마루가 해변으로 밀려오고, 물가에서는 물 전체가 천천히 올라왔다 물러남."""
    xs = K.steps((-900, -300, 150), (-300, -80, 20), (-80, 80, 1.6), (80, 300, 20), (300, 900, 150))
    ys = K.steps((-1500, -500, 200), (-500, -160, 20), (-160, -60, 2.0), (-60, -16, 0.8), (-16, -3.6, 0.4))
    c = SEA[mode]
    n = Nodes("sv_water_" + mode, 0.7, 0.03)
    r = lambda v, a, b: ramp01(n, v, a, b)                                                # noqa: E731
    col = n.mix(r(n.y, -130.0, -40.0), c[0], c[1])
    col = n.mix(r(n.y, -36.0, -12.0), col, c[2])
    if c[5]:                                                                              # 해에서 앞으로 이어지는 빛길 (x 0)
        w = n.math("DIVIDE", n.math("ABSOLUTE", n.x), n.math("MULTIPLY", n.math("SUBTRACT", 30.0, n.y), 0.1))
        f = n.math("MULTIPLY", r(w, 1.0, 0.15), r(n.y, -8.0, -34.0))
        lit = n.math("ADD", 0.4, n.math("MULTIPLY", r(n.z, LEVEL - 0.2, LEVEL + 0.4), 0.6))
        f = n.math("MULTIPLY", f, lit)
        col = n.mix(n.math("MULTIPLY", f, 0.9), col, c[5])
        n.b.inputs["Emission Color"].default_value = S.hexcol(c[5])
        n.nt.links.new(n.math("MULTIPLY", f, 0.5), n.b.inputs["Emission Strength"])
    crest = n.math("MULTIPLY", r(n.z, LEVEL + 0.34, LEVEL + 0.46), r(n.y, -70.0, -48.0))   # 가까운 물마루만 거품
    col = n.mix(crest, col, c[4])
    depth = n.math("SUBTRACT", n.z, D.attr(n, "sv_ground"))
    col = n.mix(r(depth, 0.5, 0.16), col, c[3])
    back = n.math("MULTIPLY", r(depth, 0.2, 0.23), r(depth, 0.33, 0.29))                 # 뒤따르는 거품 띠
    col = n.mix(n.math("MULTIPLY", back, 0.75), col, c[4])
    col = n.mix(r(depth, 0.125, 0.095), col, c[4])                                         # 물가 거품 띠
    rest = lambda x, y: LEVEL - 0.6 * ss((y + 4.5) / 0.9)                                 # noqa: E731
    ob = K.grid_mesh("sv_sea", xs, ys, rest, n.done(col))
    base = [tuple(v.co) for v in ob.data.vertices]
    at = ob.data.attributes.new("sv_ground", "FLOAT", "POINT")
    at.data.foreach_set("value", [shoal(x, y) if y > -70 and abs(x) < 80 else (slope(y) if y > -70 else -7.0) for x, y, _ in base])

    def env(x, y):
        return (1 - ss((-y - 80.0) / 80.0)) * (1 - 0.0 * x)

    def sy(y):                                                                            # 물가에서는 위상이 거의 같아 한 번에 밀려옴
        return y if y < -14.0 else -14.0 + 0.3 * (y + 14.0)

    def amp(x, y):
        t = ss((-y - 9.0) / 13.0)
        return 0.125 * (1 - t) + t * (0.44 + 0.13 * math.sin(x * 0.17 + y * 0.08) + 0.06 * math.sin(x * 0.31 - y * 0.12 + 1.0))
    main = lambda x, y: 2 * math.pi * sy(y) / 14.0 + 0.7 * math.sin(x * 0.075 + 0.4) + 0.3 * math.sin(x * 0.17 + 2.0)       # noqa: E731
    waves = ((1, amp, main), (2, lambda x, y: 0.26 * amp(x, y) * ss((-y - 11.0) / 8.0), lambda x, y: 2 * main(x, y)))
    ob.shape_key_add(name="Basis")
    for i, (h, a, ph) in enumerate(waves):
        for fn in ("cos", "sin"):
            sk = ob.shape_key_add(name="%s%d" % (fn, i))
            sk.slider_min = -1.0
            g = getattr(math, fn)
            co = []
            for (x, y, z) in base:
                e = env(x, y) if y < -4.2 else 0.0
                co += [x, y, z + (e * a(x, y) * g(ph(x, y)) if e > 0 else 0.0)]
            sk.data.foreach_set("co", co)
            drive(sk, "value", "%s(frame*2*pi*%d/48)" % (fn, h))
    return ob


# ------------------------------------------------------------------ 하늘
def cloud_mat(name, lo, hi):
    """아래 lo 에서 위 hi 로 부드럽게 바뀌는 스스로 밝은 구름 (안개 안 먹음)."""
    def mk(nm):
        n = Nodes(nm, 1.0, 0.0)
        geo = n.nt.nodes.new("ShaderNodeNewGeometry")
        sp = n.nt.nodes.new("ShaderNodeSeparateXYZ")
        n.nt.links.new(geo.outputs["Normal"], sp.inputs[0])
        col = n.mix(ramp01(n, sp.outputs["Z"], -0.75, 0.75), lo, hi)
        n.b.inputs["Base Color"].default_value = (0, 0, 0, 1)
        n.nt.links.new(col, n.b.inputs["Emission Color"])
        n.b.inputs["Emission Strength"].default_value = 1.0
        return D.no_haze(n.m)
    return K.cached(name, mk)


def cloud(B, x, y, z, s, m, rng, n=6, flat=1.0):
    """옆으로 긴 뭉게구름."""
    for k in range(n):
        t = 2.0 * k / (n - 1) - 1.0
        r = s * (0.95 - 0.5 * abs(t) ** 1.4) * rng.uniform(0.88, 1.1)
        ball(B, (x + t * s * 2.3, y + 0.2 * s * (k % 2), z + 0.3 * r), r * 1.25, r * 0.8, r * 0.8 * flat, m, 32, 18)


# ------------------------------------------------------------------ 바닷가 물건
def grass(B, x, y, z, s, rng, m):
    """모래 언덕의 굵은 풀 포기: 바깥으로 휘는 통통한 잎 7장 (가는 잎 없음)."""
    a0 = rng.uniform(0, 6.28)
    for k in range(7):
        a, L = a0 + 2 * math.pi * k / 7, s * rng.uniform(0.8, 1.2)
        out = 0.35 + 0.35 * (k % 2)
        rings = []
        for t, q in ((0.0, 0.7), (0.3, 1.0), (0.6, 0.8), (0.85, 0.45), (1.0, 0.1)):
            u = (0.1 + out * t * t) * L
            cx, cy, cz = x + math.cos(a) * u, y + math.sin(a) * u, z - 0.15 + 1.25 * L * t
            ring = []
            for j in range(12):
                e, f = math.cos(2 * math.pi * j / 12) * 0.15 * L * q, math.sin(2 * math.pi * j / 12) * 0.08 * L * max(q, 0.4)
                ring.append((cx - math.sin(a) * e - math.cos(a) * f, cy + math.cos(a) * e - math.sin(a) * f, cz + 0.3 * f))
            rings.append(ring)
        loft(B, rings, m)


def lighthouse(x, y, z, s, lit):
    """멀리 보이는 등대: 크림색 탑에 굵은 산호색 띠 둘, 둥근 지붕."""
    B = SB("sv_light")
    cream, coral = M("sv_lh_c", "#fff4e2", 0.8, spec=0.08), M("sv_lh_r", "#ee7a68", 0.8, spec=0.08)
    rad = lambda h: (3.0 - 1.15 * h / 22.0) * s                                            # noqa: E731
    cuts = (-1.0, 5.0, 9.0, 14.0, 18.0, 22.0)
    for i in range(5):
        loft(B, [oval(x, y, z + h * s, rad(h), rad(h), 36) for h in (cuts[i], (cuts[i] + cuts[i + 1]) / 2, cuts[i + 1])], (cream, coral)[i % 2])
    loft(B, [oval(x, y, z + h * s, r * s, r * s, 36) for r, h in ((1.7, 21.9), (2.7, 22.3), (2.7, 23.1), (1.6, 23.3))], coral)
    cyl(B, (x, y, z + 23.2 * s), (0, 0, 1), 1.35 * s, 2.6 * s, sky_glow("sv_lh_lamp%d" % lit, "#ffe9a8" if lit else "#fff6dc", 2.6 if lit else 1.0), sides=30)
    loft(B, [oval(x, y, z + h * s, r * s, r * s, 36) for r, h in ((1.4, 25.7), (2.1, 25.8), (2.0, 26.3), (1.3, 27.4), (0.4, 28.1), (0.05, 28.2))], coral)
    ball(B, (x, y, z + 28.5 * s), 0.5 * s, 0.5 * s, 0.5 * s, cream, 22, 13)
    B.build()


def shell(B, x, y, z, r, m, yaw=0.0):
    """모래에 반쯤 묻힌 큰 소라 대신 통통한 부채 조개 (골 5개)."""
    for k in range(5):
        a = yaw + math.radians(-56 + 28 * k)
        ball(B, (x + math.sin(a) * r * 0.5, y + math.cos(a) * r * 0.5, z + 0.1 * r), r * 0.26, r * 0.26, r * 0.22, m, 18, 11)
        ball(B, (x + math.sin(a) * r * 0.2, y + math.cos(a) * r * 0.2, z + 0.1 * r), r * 0.2, r * 0.2, r * 0.2, m, 18, 11)


def starfish(B, x, y, z, r, m, yaw=0.0):
    for k in range(5):
        a = yaw + 2 * math.pi * k / 5
        capsule(B, (x, y, z + 0.1 * r), (x + math.cos(a) * r, y + math.sin(a) * r, z + 0.04 * r), 0.24 * r, m, 16)


# ------------------------------------------------------------------ 냉동 트럭 물건
TUBS = (("#f48fb0", "#ffd9e4"), ("#7fd0c0", "#dcf6ee"), ("#f7c55c", "#fff0c8"), ("#a88ad8", "#e8dcf8"), ("#f08a6c", "#ffe0d0"), ("#7ab4ea", "#dcecfc"))


def tub(B, x, y, z, s, k, side=1):
    """아이스크림 통: 둥근 통 + 도톰한 뚜껑 + 앞면에 아이스크림 덩이 모양 (side: 앞면 x 방향, 0 이면 +y)."""
    c, lid = TUBS[k % 6]
    a, b = M("sv_tub" + c[1:], c, 0.7, spec=0.15), M("sv_lid" + lid[1:], lid, 0.75, spec=0.12)
    loft(B, [oval(x, y, z + h * s, r * s, r * s, 32) for r, h in ((0.5, 0.0), (0.56, 0.06), (0.64, 1.02), (0.6, 1.08))], a)
    loft(B, [oval(x, y, z + h * s, r * s, r * s, 32) for r, h in ((0.62, 1.0), (0.72, 1.03), (0.72, 1.24), (0.62, 1.32), (0.05, 1.33))], b)
    dx, dy = (side, 0.0) if side else (0.0, 1.0)
    ball(B, (x + dx * 0.54 * s, y + dy * 0.54 * s, z + 0.55 * s), (0.14 if dx else 0.28) * s, (0.14 if dy else 0.28) * s, 0.27 * s, b, 22, 13)


def cone_box(B, name, x, y, z, s, k):
    """와플콘이 꽂힌 상자."""
    c, lid = TUBS[(k + 2) % 6]
    rbox(name, (x, y, z + 0.36 * s), (1.2 * s, 1.36 * s, 0.72 * s), M("sv_cb" + lid[1:], lid, 0.8, spec=0.1), bevel=0.08 * s)
    w, rim = M("sv_waffle", "#e8aa5c", 0.85, spec=0.08), M("sv_waffle2", "#f4c47c", 0.85, spec=0.08)
    for q in (-0.38, 0.0, 0.38):
        loft(B, [oval(x, y + q * s, z + h * s, r * s, r * s, 26) for r, h in ((0.12, 0.5), (0.24, 1.2), (0.27, 1.36), (0.18, 1.37), (0.05, 1.2))], w)
        loft(B, [oval(x, y + q * s * 1.0, z + h * s, r * s, r * s, 26) for r, h in ((0.2, 1.14), (0.31, 1.17), (0.32, 1.33), (0.24, 1.42), (0.14, 1.4))], rim)


def frost(B, p0, p1, r, rng, m, sag=0.0):
    """p0 에서 p1 까지 이어지는 도톰한 서리 덩어리 (서로 파묻힘)."""
    L = math.dist(p0, p1)
    n = max(2, int(L / (r * 1.15)))
    for k in range(n + 1):
        t = k / n
        q = r * rng.uniform(0.72, 1.18)
        ball(B, [p0[i] * (1 - t) + p1[i] * t for i in range(2)] + [p0[2] * (1 - t) + p1[2] * t - sag * q], q * 1.15, q * 1.15, q * 0.8, m, 22, 13)


def icicle(B, x, y, z, L, r, m):
    loft(B, [oval(x, y, z - h * L, r * q, r * q, 20) for h, q in ((-0.12, 0.8), (0.0, 1.0), (0.3, 0.74), (0.65, 0.42), (0.92, 0.18), (1.0, 0.04))], m)

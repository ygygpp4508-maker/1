# -*- coding: utf-8 -*-
"""29편 "으르렁산의 전설의 열매" 세트B(들판·집) 공용 부품 + 룩 (engine_ext, 2026-12). 전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음).

완전 오리지널. 실제 만화·게임·영화의 장소를 따르지 않음. 글씨·로고 없음.
render/ 에 복사해서 setlib/yg_field·yg_home 이 import 한다. import 되면 LOOKS 에 룩을 등록한다 (24~28편 부품 재사용).

룩: yg_field_dusk(붉고 긴장된 해 질 녘) yg_field_night(별 많은 푸른 달밤) yg_field_morning(맑은 아침) yg_field_run(새벽)
    yg_home_dim(푸르스름한 저녁, 화덕 꺼짐) yg_home_warm(등불과 화덕)
반짝임 방지: 바닥 무늬는 재질 안에서 색만 바꿈. 붙는 부품은 0.04 이상 띄우거나 파묻음. 반투명 재질·가는 풀잎 없음.
"""
import math

import gp_kitc as K
import mu_kita as D
import pk_kita as P
import sets as S

M, glow, ball, cyl, loft, oval, rbox = K.M, K.glow, K.ball, K.cyl, K.loft, K.oval, K.rbox
SB, Batch, Nodes, capsule = K.SB, K.Batch, K.Nodes, K.capsule
ss, ramp01, sky_glow, no_haze = K.ss, D.ramp01, D.sky_glow, D.no_haze
_DOF = ((18.0, 0.0), (10.0, 2.5), (5.5, 5.0))

S.LOOKS["yg_field_dusk"] = dict(
    exposure=0.14, sat=1.08, contrast=0.07, lift=(0.008, 0.001, 0.002),
    bloom=0.36, bloom_threshold=0.9, bloom_size=0.6,
    haze=dict(color="#e8866a", start=60.0, scale=210.0, max=0.74), dof=_DOF,
    sun=dict(energy=2.6, elev=30.0, az=52.0, color="#ffc298", angle=2.5),
    ambient=dict(color="#b490c0", strength=0.72), yg="dusk",
    sky=[(0.0, "#ffbe72"), (0.07, "#fb8c56"), (0.2, "#dd5a54"), (0.45, "#963f70"), (1.0, "#432f6c")],
    clouds=[(0.5, "#b84a5e"), (0.75, "#ff9e72")])
S.LOOKS["yg_field_night"] = dict(
    exposure=0.36, sat=1.12, contrast=0.06, lift=(0.0, 0.003, 0.014),
    bloom=0.44, bloom_threshold=0.86, bloom_size=0.62,
    haze=dict(color="#4568b4", start=60.0, scale=230.0, max=0.76), dof=_DOF,
    sun=dict(energy=2.0, elev=46.0, az=-34.0, color="#dbe4ff", angle=3.0),
    ambient=dict(color="#6c84cc", strength=0.78), yg="night", night=True, no_stars=True,
    sky=[(-0.2, "#5478c4"), (0.0, "#4c70bc"), (0.12, "#30509c"), (0.38, "#1a306c"), (1.0, "#0c1744")],
    clouds=[(0.5, "#2a468c"), (0.75, "#3c5ca6")])
S.LOOKS["yg_field_morning"] = dict(
    exposure=0.04, sat=1.1, contrast=0.05, lift=(0.004, 0.002, 0.0),
    bloom=0.26, bloom_threshold=0.94, bloom_size=0.5,
    haze=dict(color="#dcf0f4", start=75.0, scale=290.0, max=0.7), dof=_DOF,
    sun=dict(energy=3.0, elev=46.0, az=38.0, color="#fff0d0", angle=2.0),
    ambient=dict(color="#b8d0f0", strength=0.7), yg="morning",
    sky=[(0.0, "#fdf3dc"), (0.06, "#d2eef8"), (0.26, "#78c4f4"), (0.8, "#3a92e4")],
    clouds=[(0.5, "#e4eef6"), (0.75, "#ffffff")])
S.LOOKS["yg_field_run"] = dict(
    exposure=0.12, sat=1.08, contrast=0.05, lift=(0.006, 0.002, 0.006),
    bloom=0.36, bloom_threshold=0.9, bloom_size=0.6,
    haze=dict(color="#fbc6c0", start=65.0, scale=250.0, max=0.72), dof=_DOF,
    sun=dict(energy=2.5, elev=32.0, az=46.0, color="#ffdfc0", angle=2.5),
    ambient=dict(color="#b8b2e6", strength=0.76), yg="run",
    sky=[(0.0, "#ffe6ae"), (0.06, "#ffc4a0"), (0.18, "#f4a0b8"), (0.42, "#a494dc"), (1.0, "#5478c8")],
    clouds=[(0.5, "#f0a4b4"), (0.75, "#ffe4cc")])
S.LOOKS["yg_home_dim"] = dict(
    exposure=0.2, sat=1.02, contrast=0.05, lift=(0.0, 0.003, 0.010),
    bloom=0.26, bloom_threshold=0.92, bloom_size=0.55, haze=None, dof=_DOF,
    sun=dict(energy=0.0, elev=40.0, az=150.0, color="#c4d4ff", angle=3.0),
    ambient=dict(color="#93a8d8", strength=0.72), yg="dim",
    sky=[(0.0, "#a6b4dc"), (0.1, "#7f94cc"), (0.4, "#566db0"), (1.0, "#374a88")],
    clouds=[(0.5, "#7486bc"), (0.75, "#a3b1da")])
S.LOOKS["yg_home_warm"] = dict(
    exposure=0.2, sat=1.08, contrast=0.05, lift=(0.008, 0.003, 0.0),
    bloom=0.34, bloom_threshold=0.9, bloom_size=0.55, haze=None, dof=_DOF,
    sun=dict(energy=0.0, elev=40.0, az=150.0, color="#ffffff", angle=3.0),
    ambient=dict(color="#dcbfa8", strength=0.64), yg="warm",
    sky=[(0.0, "#ffd0a4"), (0.1, "#f0a4a4"), (0.4, "#8c80c4"), (1.0, "#4c5ca4")],
    clouds=[(0.5, "#e09cac"), (0.75, "#ffd8bc")])


# ------------------------------------------------------------------ 하늘
def heaven(mode, rng, moon=(-190.0, 400.0, 46.0)):
    """해·달·별 (안개를 먹지 않음). 별은 굵은 5각 별, 뒤쪽 하늘에 더 많이."""
    G = SB("yg_heaven")
    if mode == "dusk":
        ball(G, (62.0, -900.0, 176.0), 58.0, 4.0, 58.0, sky_glow("yg_sun_d", "#ffdc8c", 1.45), 64, 32)
    elif mode == "run":
        ball(G, (44.0, -900.0, 168.0), 52.0, 4.0, 52.0, sky_glow("yg_sun_r", "#fff4cc", 1.45), 64, 32)
    elif mode == "night":
        mx, mz, mr = moon
        ball(G, (mx, -900.0, mz), mr, 6.0, mr, sky_glow("yg_moon", "#fff6d4", 1.05), 64, 32)
        for dx, dz, q in ((-14, 12, 10), (14, -5, 12), (-6, -20, 7)):
            ball(G, (mx + dx, -892.0, mz + dz), q, 1.0, q, sky_glow("yg_moon2", "#eadfb0", 1.0), 32, 16)
        st = [sky_glow("yg_star%d" % i, c, e) for i, (c, e) in enumerate((("#fff4c8", 1.6), ("#ffffff", 1.5), ("#cfe0ff", 1.4)))]
        pts, tries = [], 0
        while len(pts) < 210 and tries < 9000:
            tries += 1
            near = len(pts) < 130
            a = -math.pi / 2 + (rng.uniform(-0.6, 0.6) if near else rng.uniform(-math.pi, math.pi))
            e = math.radians(rng.uniform(8, 50) if near else rng.uniform(9, 64))
            p = (900 * math.cos(e) * math.cos(a), 900 * math.cos(e) * math.sin(a), 900 * math.sin(e))
            if math.dist(p, (mx, -900, mz)) < 150 or any(math.dist(p, q) < 54 for q in pts):
                continue
            pts.append(p)
            D.C.star(G, p, rng.choice((5.0, 6.0, 7.5, 10.5)), st[len(pts) % 3], rot=rng.uniform(-0.3, 0.3))
    G.build(shadows=False)


# ------------------------------------------------------------------ 들판 부품
def path_x(y):
    """오솔길 가운데 x: 괴물 자리 앞에서 카메라 쪽으로 완만하게 휘어짐."""
    return 1.5 * math.sin((y + 6.0) * 0.12)


def meadow(name):
    """풀밭 한 장: 아주 큰 얼룩 + 가운데 흙길 (경계가 부드러운 색 바뀜, 겹친 판 없음)."""
    n = Nodes(name, 0.95, 0.06)
    col = n.blotch("#86bf5c", "#74b054", 0.075)
    col = n.mix(ramp01(n, n.z, 1.0, 7.0), col, n.blotch("#9bcc68", "#82bc5a", 0.03))
    cx = n.math("MULTIPLY", n.math("SINE", n.math("MULTIPLY", n.math("ADD", n.y, 6.0), 0.12)), 1.5)
    d = n.math("ABSOLUTE", n.math("SUBTRACT", n.x, cx))
    d = n.math("ADD", d, n.math("MULTIPLY", n.math("SINE", n.math("MULTIPLY", n.y, 0.8)), 0.16))
    ends = n.math("MULTIPLY", ramp01(n, n.y, -58.0, -44.0), ramp01(n, n.y, 170.0, 120.0))
    col = n.mix(n.math("MULTIPLY", ramp01(n, d, 2.25, 1.95), ends), col, "#a5bd62")
    col = n.mix(n.math("MULTIPLY", ramp01(n, d, 1.9, 1.6), ends), col, n.blotch("#e2c08a", "#d8b27a", 0.12))
    return n.done(col)


def broccoli(B, x, y, z, s, rng, far=0):
    """브로콜리를 닮은 둥근 나무: 굵은 연두 줄기 두 갈래 + 둥근 송이."""
    st = M("yg_br_stem%d" % far, ("#b6d084", "#9cc08c", "#5f8a94")[far], 0.85, spec=0.12)
    cols = (("#5ea84e", "#6fb858", "#529a4a"), ("#5a9f64", "#69ad6e", "#4f935e"), ("#3d7078", "#487d84", "#36666f"))[far]
    m = M("yg_br_%d_%d" % (far, rng.randint(0, 2)), cols[rng.randint(0, 2)], 0.95, spec=0.06)
    loft(B, [oval(x, y, z + h * s, r * s, r * s, 24) for r, h in ((1.05, -0.4), (0.8, 0.5), (0.66, 1.6), (0.72, 2.6), (0.9, 3.4))], st)
    for q in (-1, 1):
        capsule(B, (x + q * 0.3 * s, y, z + 2.2 * s), (x + q * 1.7 * s, y, z + 4.0 * s), 0.42 * s, st, 18)
    a0 = rng.uniform(0, 6.28)
    ball(B, (x, y, z + 5.5 * s), 2.3 * s, 2.2 * s, 1.9 * s, m, 30, 16)
    for k in range(7):
        a = a0 + 2 * math.pi * k / 7
        r = rng.uniform(1.15, 1.45) * s
        ball(B, (x + 2.05 * s * math.cos(a), y + 1.95 * s * math.sin(a), z + (4.75 + 0.35 * (k % 2)) * s), r, r, r * 0.92, m, 24, 13)
    for k in range(4):
        a = a0 + 0.5 + math.pi / 2 * k
        r = rng.uniform(1.0, 1.2) * s
        ball(B, (x + 1.15 * s * math.cos(a), y + 1.1 * s * math.sin(a), z + 6.7 * s), r, r, r * 0.9, m, 24, 13)


def tuft(B, x, y, z, s, rng, m):
    """굵은 풀 포기: 통통한 잎 5장 (가는 잎 없음)."""
    a0 = rng.uniform(0, 6.28)
    for k in range(5):
        a, L = a0 + 2 * math.pi * k / 5, s * rng.uniform(0.85, 1.15)
        rings = []
        for t, q in ((0.0, 0.6), (0.3, 1.0), (0.6, 0.85), (0.85, 0.5), (1.0, 0.12)):
            c = (x + math.cos(a) * (0.12 + 0.6 * t * t) * L, y + math.sin(a) * (0.12 + 0.6 * t * t) * L, z - 0.1 + 1.15 * L * t)
            ring = []
            for j in range(12):
                e, f = math.cos(2 * math.pi * j / 12) * 0.2 * L * q, math.sin(2 * math.pi * j / 12) * 0.09 * L * max(q, 0.4)
                ring.append((c[0] - math.sin(a) * e - math.cos(a) * f, c[1] + math.cos(a) * e - math.sin(a) * f, c[2] + 0.3 * f))
            rings.append(ring)
        loft(B, rings, m)


def bloom(B, x, y, z, s, col, rng):
    """큰 들꽃: 굵은 줄기 + 둥근 꽃잎 5장 (카메라 쪽 +y 로 살짝 기울임)."""
    g, h = M("yg_fl_stem", "#6cae52", 0.85, spec=0.1), rng.uniform(0.9, 1.3) * s
    capsule(B, (x, y, z - 0.1), (x, y + 0.06, z + h), 0.085 * s, g, 14)
    pm, cm = M("yg_fl_" + col[1:], col, 0.8, spec=0.1), M("yg_fl_mid", "#ffd45c", 0.8, spec=0.1)
    for k in range(5):
        a = 2 * math.pi * k / 5 + 0.3
        ball(B, (x + 0.3 * s * math.cos(a), y + 0.1 * s - 0.08 * s * math.sin(a), z + h + 0.29 * s * math.sin(a)), 0.25 * s, 0.13 * s, 0.25 * s, pm, 20, 11)
    ball(B, (x, y + 0.2 * s, z + h), 0.19 * s, 0.13 * s, 0.19 * s, cm, 20, 11)


def button_shroom(B, x, y, z, s, col):
    """통통한 버섯."""
    loft(B, [oval(x, y, z + h * s, r * s, r * s, 28) for r, h in ((0.4, -0.1), (0.46, 0.1), (0.36, 0.5), (0.36, 0.95))], M("yg_sh_stem", "#f6ead2", 0.85, spec=0.1))
    loft(B, [oval(x, y, z + h * s, r * s, r * s, 36) for r, h in ((0.3, 0.78), (0.86, 0.72), (0.98, 0.84), (0.92, 1.12), (0.66, 1.42), (0.3, 1.58), (0.03, 1.62))], M("yg_sh_" + col[1:], col, 0.75, spec=0.15))


def loaf(name, cx, cy, rx, ry, h, crust, cream, cuts=3):
    """멀리 있는 빵 덩이 같은 산: 둥근 식빵 모양 + 위쪽 크림빛 (재질 안에서 나눔) + 칼집 같은 완만한 골."""
    n = Nodes("yg_loaf_" + name, 0.95, 0.05)
    col = n.blotch(crust[0], crust[1], 0.02)
    wob = n.math("MULTIPLY", n.math("SINE", n.math("MULTIPLY", n.x, 0.16)), h * 0.05)
    col = n.mix(ramp01(n, n.math("ADD", n.z, wob), h * 0.68, h * 0.74), col, cream)

    def f(x, y):
        u, v = (x - cx) / rx, (y - cy) / ry
        d = (abs(u) ** 2.6 + abs(v) ** 2.4) ** (1 / 2.5)
        if d >= 1.0:
            return -2.0 - 3.0 * (d - 1.0)
        z = (h + 2.0) * (1 - d ** 2.6) ** 0.62 - 2.0
        return z - 0.07 * h * ss(z / (0.4 * h)) * (0.5 + 0.5 * math.cos(math.pi * (2 * cuts) * u + 1.2 * v)) ** 2
    N = 72
    xs = [cx + rx * math.sin(math.pi / 2 * (2 * i / N - 1)) * 1.02 for i in range(N + 1)]
    ys = [cy + ry * math.sin(math.pi / 2 * (2 * i / 40 - 1)) * 1.02 for i in range(41)]
    ob = K.grid_mesh("yg_loaf_" + name, xs, ys, f, n.done(col))
    ob.visible_shadow = False


# ------------------------------------------------------------------ 집 부품
def wood(kind="mid"):
    c = {"mid": "#a9713f", "dark": "#7d5133", "light": "#d6a468", "top": "#e0b176"}[kind]
    return M("yg_wood_" + kind, c, 0.6, spec=0.22)


def bowl(B, x, y, z, s, col, inner="#fff4de"):
    """두툼한 그릇 (불투명, 안쪽 색 다름)."""
    m, mi = M("yg_bw_" + col[1:], col, 0.5), M("yg_bwi_" + inner[1:], inner, 0.6)
    loft(B, [oval(x, y, z + h * s, r * s, r * s, 32) for r, h in ((0.34, 0.0), (0.4, 0.06), (0.62, 0.32), (0.74, 0.62), (0.72, 0.7), (0.64, 0.7))], m, True, False)
    loft(B, [oval(x, y, z + h * s, r * s, r * s, 32) for r, h in ((0.64, 0.7), (0.58, 0.5), (0.36, 0.24), (0.04, 0.2))], mi, False, True)


def chair(x, y, yaw, seat=0.8, cushion=None):
    """등받이 의자. yaw 0 = +y 를 봄, 90 = -x 를 봄. 앉는 면 seat (방석이 있으면 방석 윗면이 cushion 높이)."""
    a = math.radians(yaw)

    def at(u, v):
        return x + u * math.cos(a) - v * math.sin(a), y + u * math.sin(a) + v * math.cos(a)

    def bx(u, v, z, su, sv, sz, m, b):
        px, py = at(u, v)
        rbox("yg_chair", (px, py, z), (su, sv, sz), m, bevel=b, yaw=yaw)
    d, t = wood("dark"), wood("light")
    for s in (-1, 1):
        for q in (-1, 1):
            bx(s * 0.62, q * 0.52, seat * 0.5 - 0.04, 0.24, 0.24, seat - 0.02, d, 0.05)
        bx(s * 0.62, -0.74, seat + 0.86, 0.24, 0.22, 2.0, d, 0.06)
    bx(0, 0, seat - 0.09, 1.66, 1.42, 0.18, t, 0.07)
    for z, h in ((seat + 0.72, 0.34), (seat + 1.52, 0.52)):
        bx(0, -0.72, z, 1.12, 0.14, h, t, 0.05)
    if cushion:
        c = cushion - seat
        bx(0, 0.04, seat + c / 2 - 0.02, 1.4, 1.2, c + 0.04, M("yg_cush", "#f0a08c", 0.95, spec=0.05), min(0.14, c * 0.45))


def home_floor(name):
    """넓은 나무 마루 + 식탁 밑 둥근 깔개 (재질 안에서만 나눔)."""
    def mk(nm):
        n = Nodes(nm, 0.6, 0.22)
        i = n.math("FLOOR", n.math("DIVIDE", n.x, 1.7))
        a = n.math("GREATER_THAN", n.math("FLOORED_MODULO", i, 2.0), 0.5)
        b = n.math("GREATER_THAN", n.math("FLOORED_MODULO", i, 3.0), 1.5)
        col = n.mix(b, n.mix(a, "#a87650", "#9f6d48"), "#b1805a")
        dx, dy = n.x, n.math("SUBTRACT", n.y, 5.0)
        r = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", dx, dx), n.math("MULTIPLY", n.math("MULTIPLY", dy, dy), 1.7)))
        for rad, c in ((5.9, "#f3e2c2"), (5.4, "#b86a5a"), (4.3, "#f3e2c2"), (3.8, "#cf8f78")):
            col = n.mix(n.math("LESS_THAN", r, rad), col, c)
        return n.done(col)
    return K.cached(name, mk)

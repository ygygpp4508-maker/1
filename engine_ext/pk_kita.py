# -*- coding: utf-8 -*-
"""28편 "해적왕의 보물 상자" 세트A(배) 공용 부품 + 룩 (engine_ext, 2026-12). 전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음).

완전 오리지널. 실제 게임·애니·영화의 배·깃발·장소를 따르지 않음. 글씨 없음. 깃발은 직접 그린 파도와 별.
render/ 에 복사해서 setlib/pk_deck·pk_galley·pk_isle 이 import 한다. import 되면 LOOKS 에 룩을 등록한다.

룩: pk_deck_sunset(주황 노을) pk_deck_morning(맑은 아침) pk_deck_storm(폭풍 밤) pk_deck_legend(별 많은 남보라 밤) pk_galley_warm pk_isle_day
움직임(바다·깃발·불꽃·김)은 프레임 식 드라이버라 어느 프레임부터 렌더해도 이어진다 (48프레임 반복).
반짝임 방지: 붙는 부품은 0.04 이상 띄우거나 파묻음. 가는 선·작은 점·반투명 재질 없음.
"""
import math

import bpy
from mathutils import Vector

import mu_kita as D
import mu_kitc as K
import sets as S

_DOF = ((18.0, 0.0), (10.0, 2.5), (5.5, 5.0))
M, glow, SB, Batch, ball, cyl, loft, oval, rbox = K.M, K.glow, K.SB, K.Batch, K.ball, K.cyl, K.loft, K.oval, K.rbox
drive, ss, ramp01, sky_glow = K.drive, K.ss, D.ramp01, D.sky_glow

S.LOOKS["pk_deck_sunset"] = dict(
    exposure=0.12, sat=1.08, contrast=0.05, lift=(0.006, 0.002, 0.0),
    bloom=0.4, bloom_threshold=0.88, bloom_size=0.6,
    haze=dict(color="#ffb878", start=70.0, scale=280.0, max=0.7), dof=_DOF,
    sun=dict(energy=2.5, elev=30.0, az=50.0, color="#ffd0a0", angle=2.5),
    ambient=dict(color="#b8a0d0", strength=0.75), pk="sunset",
    sky=[(0.0, "#ffd684"), (0.07, "#ffae62"), (0.22, "#f57e62"), (0.5, "#b8609a"), (1.0, "#5a4694")],
    clouds=[(0.5, "#ee8a74"), (0.75, "#ffd09c")])
S.LOOKS["pk_deck_morning"] = dict(
    exposure=0.04, sat=1.1, contrast=0.05, lift=(0.004, 0.002, 0.0),
    bloom=0.26, bloom_threshold=0.93, bloom_size=0.5,
    haze=dict(color="#dcecf2", start=80.0, scale=280.0, max=0.72), dof=_DOF,
    sun=dict(energy=2.9, elev=42.0, az=40.0, color="#ffeccb", angle=2.0),
    ambient=dict(color="#b6caee", strength=0.7), pk="morning",
    sky=[(0.0, "#fdf0dc"), (0.07, "#d0eaf6"), (0.28, "#7cc2f2"), (0.8, "#3f92e2")],
    clouds=[(0.5, "#e6eef4"), (0.75, "#ffffff")])
S.LOOKS["pk_deck_storm"] = dict(
    exposure=0.36, sat=1.08, contrast=0.07, lift=(0.0, 0.004, 0.014),
    bloom=0.4, bloom_threshold=0.86, bloom_size=0.6,
    haze=dict(color="#33527c", start=45.0, scale=170.0, max=0.82), dof=_DOF,
    sun=dict(energy=2.0, elev=46.0, az=34.0, color="#cfe0ff", angle=4.0),
    ambient=dict(color="#6482bc", strength=0.74), pk="storm", night=True, no_stars=True, lights=1.0,
    sky=[(-0.2, "#35547e"), (0.0, "#33527c"), (0.1, "#294467"), (0.35, "#1b2f52"), (1.0, "#111d3a")],
    clouds=[(0.3, "#2a4168"), (0.56, "#5f7ba6")])
S.LOOKS["pk_deck_legend"] = dict(
    exposure=0.34, sat=1.12, contrast=0.06, lift=(0.004, 0.0, 0.016),
    bloom=0.46, bloom_threshold=0.86, bloom_size=0.62,
    haze=dict(color="#6a58b4", start=70.0, scale=260.0, max=0.78), dof=_DOF,
    sun=dict(energy=1.8, elev=44.0, az=32.0, color="#dcd8ff", angle=3.0),
    ambient=dict(color="#7470c4", strength=0.78), pk="legend", night=True, no_stars=True, lights=1.0,
    sky=[(-0.2, "#8a6cc8"), (0.0, "#7c62c0"), (0.12, "#5348a4"), (0.38, "#2c2a78"), (1.0, "#141544")],
    clouds=[(0.5, "#463c94"), (0.75, "#6a58b8")])
S.LOOKS["pk_galley_warm"] = dict(
    exposure=0.3, sat=1.08, contrast=0.05, lift=(0.008, 0.003, 0.0),
    bloom=0.36, bloom_threshold=0.9, bloom_size=0.55, haze=None, dof=_DOF,
    sun=dict(energy=0.0, elev=60.0, az=-30.0, color="#ffffff", angle=1.0, shadow=False),
    ambient=dict(color="#d4bcb8", strength=0.6), lights=1.0, pk="galley",
    sky=[(0.0, "#ffd9a0"), (0.1, "#ffb882"), (0.4, "#e08a86"), (1.0, "#8464a0")],
    clouds=[(0.5, "#f2a48c"), (0.75, "#ffdcb4")])
S.LOOKS["pk_isle_day"] = dict(
    exposure=0.0, sat=1.1, contrast=0.06, lift=(0.0, 0.0, 0.0),
    bloom=0.24, bloom_threshold=0.95, bloom_size=0.5,
    haze=dict(color="#d0eef4", start=90.0, scale=340.0, max=0.7), dof=_DOF,
    sun=dict(energy=3.0, elev=50.0, az=38.0, color="#fff3dc", angle=2.0),
    ambient=dict(color="#b0cef0", strength=0.7), pk="isle",
    sky=[(0.0, "#dcf4f8"), (0.07, "#aee2f6"), (0.28, "#58b2f0"), (0.8, "#2a80de")],
    clouds=[(0.5, "#dcebf4"), (0.75, "#ffffff")])


def wood(name="pk_wood", kind="mid"):
    c = {"mid": "#a8713f", "dark": "#7c4f2e", "light": "#c99258", "red": "#a4503a"}[kind]
    return M("%s_%s" % (name, kind), c, 0.62, spec=0.25)


# ------------------------------------------------------------------ 바다
def sea(name, level, cols, amp, foam, ship=None, near_amp=1.0, glint=None, isle=None, fade_x=85.0):
    """바다 한 장, 48프레임 반복. cols (먼 색, 가까운 색, 물마루, 거품). ship=(x 반폭, y0, y1): 배 둘레에서 파도를 낮춤.
    near_amp: 배(또는 앞 무대) 둘레의 파도 높이 배수. glint=(방향, 색, 세기) 해·달 빛길. isle(x, y) -> 0..1 물가 거품."""
    xs = K.steps((-1200, -300, 150), (-300, -110, 19), (-110, 110, 2.0), (110, 300, 19), (300, 1200, 150))
    ys = K.steps((-1800, -500, 200), (-500, -190, 20), (-190, 60, 1.7), (60, 300, 24), (300, 1200, 150))
    n = K.Nodes(name, 0.36, 0.4)
    r = lambda v, a, b: ramp01(n, v, a, b)                                                # noqa: E731
    col = n.mix(r(n.y, -240.0, -30.0), cols[0], cols[1])
    col = n.mix(r(n.z, level - 0.2 * amp, level + 1.25 * amp), col, cols[2])
    if glint:
        gx, gc, gk = glint
        off = n.math("ABSOLUTE", n.math("ADD", n.x, n.math("MULTIPLY", n.math("SUBTRACT", n.y, 18.0), gx / 100.0)))
        w = n.math("DIVIDE", off, n.math("MULTIPLY", n.math("SUBTRACT", 24.0, n.y), 0.085))
        f = n.math("MULTIPLY", r(w, 1.0, 0.1), r(n.y, -14.0, -40.0))
        f = n.math("MULTIPLY", f, n.math("ADD", 0.45, n.math("MULTIPLY", r(n.z, level - 0.3 * amp, level + 0.6 * amp), 0.55)))
        col = n.mix(n.math("MULTIPLY", f, gk), col, gc)
    near = n.math("MULTIPLY", r(n.y, -165.0, -110.0), r(n.math("ABSOLUTE", n.x), 100.0, 70.0))
    col = n.mix(n.math("MULTIPLY", r(n.z, level + foam[0] * amp, level + foam[1] * amp), near), col, cols[3])
    if isle:                                                                               # 앞 잔물결: 낮은 물결 따라 움직이는 밝은 띠
        f = n.math("MULTIPLY", r(n.z, level + 0.03, level + 0.13), r(n.y, -70.0, -20.0))
        col = n.mix(n.math("MULTIPLY", f, 0.5), col, cols[2])
        col = n.mix(D.attr(n, "pk_shore"), col, cols[3])
    ob = K.grid_mesh(name, xs, ys, lambda x, y: level, n.done(col))
    base = [tuple(v.co) for v in ob.data.vertices]
    if isle:
        at = ob.data.attributes.new("pk_shore", "FLOAT", "POINT")
        at.data.foreach_set("value", [isle(x, y) if abs(x) < 90 and -170 < y < 60 else 0.0 for x, y, _ in base])

    def env(x, y):
        e = (1 - ss((-y - 110.0) / 75.0)) * (1 - ss((abs(x) - (fade_x - 15.0)) / 38.0)) * (1 - ss((y - 45.0) / 14.0))
        if ship:
            d = math.hypot(max(0.0, abs(x) - ship[0]), max(0.0, ship[1] - y, y - ship[2]))
            e *= near_amp + (1 - near_amp) * ss(d / 26.0)
        return e
    main = lambda x, y: 2 * math.pi * y / 21.0 + 1.5 * math.sin(x * 0.055 + 0.4) + 0.5 * math.sin(x * 0.12 + 2.0)      # noqa: E731
    big = lambda x, y: 0.72 + 0.34 * math.sin(x * 0.13 + y * 0.07) + 0.18 * math.sin(x * 0.23 - y * 0.11 + 1.0)          # noqa: E731
    waves = ((1, big, main), (2, lambda x, y: 0.26 * big(x, y), lambda x, y: 2 * main(x, y)),
             (1, lambda x, y: 0.22, lambda x, y: 0.26 * y + 0.24 * x))
    ob.shape_key_add(name="Basis")
    E = [env(x, y) for x, y, _ in base]
    for i, (h, a, ph) in enumerate(waves):
        for fn in ("cos", "sin"):
            sk = ob.shape_key_add(name="%s%d" % (fn, i))
            sk.slider_min = -1.0
            g = getattr(math, fn)
            co = []
            for (x, y, z), e in zip(base, E):
                co += [x, y, z + (amp * e * a(x, y) * g(ph(x, y)) if e > 0 else 0.0)]
            sk.data.foreach_set("co", co)
            drive(sk, "value", "%s(frame*2*pi*%d/48)" % (fn, h))
    return ob


def port(B, x, y, z, r, axis, n, rim):
    """노을빛이 비치는 둥근 배 창: 굵은 테 + 불투명 유리 (위 살구색, 아래 바다색 띠)."""
    d = (n, 0.0, 0.0) if axis == "x" else (0.0, n, 0.0)
    cyl(B, (x - d[0] * 0.2, y - d[1] * 0.2, z), d, r + 0.26, 0.42, rim, sides=40)
    cyl(B, (x - d[0] * 0.12, y - d[1] * 0.12, z), d, r, 0.42, glow("#ffb67c", 0.95), sides=40)
    vs, fs = B.parts.setdefault(glow("#8a78b8", 0.8), ([], []))                              # 바다: 유리 앞 0.05
    o, a0 = len(vs), math.asin(-0.25)
    pts = [(r * 0.97 * math.cos(a), r * 0.97 * math.sin(a)) for a in (math.pi - a0 + (math.pi + 2 * a0) * k / 24 for k in range(25))]
    e = 0.35
    for u, w in pts:
        vs.append((x + d[0] * e, y + u, z + w) if axis == "x" else (x + u, y + d[1] * e, z + w))
    fs.append(tuple(o + k for k in range(25)))


# ------------------------------------------------------------------ 하늘 물체
def heaven(mode, rng, moon=(-62.0, 202.0, 54.0), sun_x=120.0, stars=150):
    G = SB("pk_heaven")
    if mode == "sunset":
        ball(G, (sun_x, -900.0, 62.0), 60.0, 4.0, 60.0, sky_glow("pk_sun_s", "#ffe9a0", 1.5), 64, 32)
    elif mode == "legend":
        mx, mz, mr = moon
        ball(G, (mx, -900.0, mz), mr, 6.0, mr, sky_glow("pk_moon", "#fff2c4", 1.0), 64, 32)
        for (dx, dz, q) in ((-20, 16, 13), (18, -6, 16), (-8, -26, 9)):
            ball(G, (mx + dx, -892.0, mz + dz), q, 1.0, q, sky_glow("pk_moon2", "#f0dca6", 0.96), 32, 16)
        st = [sky_glow("pk_star%d" % i, c, e) for i, (c, e) in enumerate((("#fff2c0", 1.6), ("#ffffff", 1.5), ("#cfd8ff", 1.4)))]
        pts = []
        tries = 0
        while len(pts) < stars and tries < 6000:                                    # 뒤쪽(-y) 하늘에 더 많이
            tries += 1
            a = -math.pi / 2 + (rng.uniform(-0.5, 0.5) if len(pts) < 90 else rng.uniform(-math.pi, math.pi))
            e = math.radians(rng.uniform(8, 44) if len(pts) < 90 else rng.uniform(9, 62))
            p = (900 * math.cos(e) * math.cos(a), 900 * math.cos(e) * math.sin(a), 900 * math.sin(e))
            if math.dist(p, (mx, -900, mz)) < 88 or any(math.dist(p, q) < 58 for q in pts):
                continue
            pts.append(p)
            D.C.star(G, p, rng.choice((5.0, 6.0, 7.5, 11.0)), st[len(pts) % 3], rot=rng.uniform(-0.3, 0.3))
    G.build(shadows=False)


# ------------------------------------------------------------------ 배 부품
def lathe(B, x, y, prof, m, seg=24):
    """(반지름, z) 옆모습을 돌린 덩어리."""
    loft(B, [oval(x, y, z, r, r, seg) for r, z in prof], m)


def curve(prof, sub=5):
    """옆모습 점들을 매끈하게 이어 촘촘하게 (Catmull-Rom)."""
    P, out = [prof[0]] + list(prof) + [prof[-1]], []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1:i + 3]
        for k in range(sub):
            t = k / sub
            out.append(tuple(max(0.02 if j == 0 else -99.0, 0.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3)) for j in (0, 1)))
    return out + [prof[-1]]


def tube(B, pts, r, m, seg=14, sub=8):
    """점들을 매끈하게(Catmull-Rom) 잇는 굵은 밧줄."""
    P = [Vector(p) for p in pts]
    P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]
    path = []
    for i in range(1, len(P) - 2):
        for k in range(sub):
            t = k / sub
            a, b, c, d = P[i - 1], P[i], P[i + 1], P[i + 2]
            path.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    path.append(P[-2])
    rings, u = [], None
    for i, p in enumerate(path):
        d = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        if u is None:
            u = d.cross(Vector((0, 1, 0)) if abs(d.y) < 0.9 else Vector((1, 0, 0))).normalized()
        else:
            u = (u - d * u.dot(d)).normalized()
        v = d.cross(u)
        rings.append([tuple(p + (u * math.cos(2 * math.pi * q / seg) + v * math.sin(2 * math.pi * q / seg)) * r) for q in range(seg)])
    loft(B, rings, m)


def torus(B, c, R, r, m, axis="z", seg=36, rg=12):
    """매끈한 고리. axis: 구멍이 뚫린 방향."""
    vs, fs = B.parts.setdefault(m, ([], []))
    o = len(vs)
    for i in range(seg):
        a = 2 * math.pi * i / seg
        for k in range(rg):
            b = 2 * math.pi * k / rg
            u, v, w = (R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b)
            vs.append({"z": (c[0] + u, c[1] + v, c[2] + w), "y": (c[0] + u, c[1] - w, c[2] + v), "x": (c[0] + w, c[1] + u, c[2] + v)}[axis])
    for i in range(seg):
        for k in range(rg):
            a, b = o + i * rg, o + ((i + 1) % seg) * rg
            fs.append((a + k, b + k, b + (k + 1) % rg, a + (k + 1) % rg))


def barrel(B, x, y, z, r, h, seg=28, w=None, band=None):
    """배가 불룩한 나무 통 + 굵은 쇠테 2줄 (쇠테는 통에 파묻힘)."""
    w, band = w or wood("pk_barrel", "mid"), band or M("pk_iron", "#4c5260", 0.45, spec=0.5)
    f = lambda t: r * (0.84 + 0.16 * math.sin(math.pi * t))                                 # noqa: E731
    pr = [(f(0) * 0.96, z)] + [(f(t / 10), z + 0.04 + (h - 0.08) * t / 10) for t in range(11)] + [(f(1) * 0.9, z + h)]
    pr += [(f(1) * 0.86, z + h - 0.12)]
    lathe(B, x, y, pr, w, seg)
    for t0, t1 in ((0.16, 0.27), (0.73, 0.84)):
        lathe(B, x, y, [(f(t0) - 0.05, z + h * t0), (f(t0) + 0.06, z + h * t0 + 0.03), (f(t1) + 0.06, z + h * t1 - 0.03), (f(t1) - 0.05, z + h * t1)], band, seg)


def crate(name, x, y, z, s, yaw=0.0):
    """나무 상자: 몸통 + 굵은 모서리 틀."""
    rbox(name, (x, y, z + s / 2), (s, s, s), wood("pk_crate", "light"), bevel=0.05, yaw=yaw)
    B = Batch(name + "f")
    c, sn = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    q, w = s / 2 - 0.08, 0.3 * s / 1.8 + 0.06
    m = wood("pk_crate", "mid")
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.box((x + (sx * q) * c - (sy * q) * sn, y + (sx * q) * sn + (sy * q) * c, z + s / 2), (w, w, s + 0.1), m, yaw)
        for zz in (z + 0.12, z + s - 0.12):
            B.box((x - (sx * q) * sn, y + (sx * q) * c, zz), (s - 0.1, w - 0.05, w), m, yaw)
            B.box((x + (sx * q) * c, y + (sx * q) * sn, zz), (w - 0.05, s - 0.1, w), m, yaw)
    K.bev(B.build(), 0.03)


def lantern(B, x, y, z, s=1.0, on=True, col="#ffd68a", e=3.6):
    """매달린 둥근 등불 (z = 고리 끝). 쇠 뚜껑·바닥·굵은 살 4개 + 불투명한 빛 덩어리."""
    iron = M("pk_iron", "#4c5260", 0.45, spec=0.5)
    g = glow(col, e) if on else M("pk_lampoff", "#fff0cc", 0.4)
    torus(B, (x, y, z - 0.12 * s), 0.13 * s, 0.05 * s, iron, "y", 20, 8)
    lathe(B, x, y, [(0.08 * s, z - 0.22 * s), (0.16 * s, z - 0.3 * s), (0.44 * s, z - 0.52 * s), (0.46 * s, z - 0.62 * s), (0.3 * s, z - 0.66 * s)], iron, 20)
    lathe(B, x, y, [(0.2 * s, z - 0.6 * s), (0.31 * s, z - 0.72 * s), (0.36 * s, z - 0.98 * s), (0.31 * s, z - 1.24 * s), (0.2 * s, z - 1.36 * s)], g, 20)
    lathe(B, x, y, [(0.3 * s, z - 1.3 * s), (0.44 * s, z - 1.34 * s), (0.44 * s, z - 1.46 * s), (0.28 * s, z - 1.54 * s)], iron, 20)
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        cyl(B, (x + 0.39 * s * math.cos(a), y + 0.39 * s * math.sin(a), z - 1.4 * s), (0, 0, 1), 0.05 * s, 0.86 * s, iron, sides=10)


def furled(name, x0, x1, y, z, r, cloth, rope, n=6):
    """가로대에 말아 묶은 돛: 묶인 곳은 잘록하고 사이는 불룩한 천 덩어리 + 굵은 밧줄 고리."""
    B = SB(name)
    rings, m = [], n * 16
    for i in range(m + 1):
        t = i / m
        q0 = min(1.0, min(t, 1 - t) * n / 0.42)
        edge = max(0.1, math.sqrt(max(0.0, 1 - (1 - q0) ** 2)))                              # 양 끝은 둥글게
        k = (0.72 + 0.28 * abs(math.sin(math.pi * n * t)) ** 0.7 if 0.5 / n < t < 1 - 0.5 / n else 1.0) * edge
        x = x0 + (x1 - x0) * t
        ring = []
        for q in range(22):
            a = 2 * math.pi * q / 22
            f = 1 + 0.045 * math.cos(5 * a + 1.3 * math.sin(7 * t))                         # 굵은 주름
            ring.append((x, y + r * 0.92 * k * f * math.cos(a), z + r * k * f * math.sin(a) - 0.18 * r * k))
        rings.append(ring)
    loft(B, rings, cloth)
    for i in range(1, n):
        t = i / n
        torus(B, (x0 + (x1 - x0) * t, y, z - 0.12 * r), r * 0.74, 0.11, rope, "x", 26, 10)
    B.build()


def flag_image():
    """직접 그린 깃발 그림: 남색 바탕 + 크림색 굵은 파도 두 줄 + 별 하나. (부드러운 가장자리, 1200x800)"""
    im = bpy.data.images.get("pk_flag_img")
    if im:
        return im
    import numpy as np
    W, H, q = 1200, 800, 2
    yy, xx = np.mgrid[0:H * q, 0:W * q].astype(np.float32) / q
    a = np.zeros((H * q, W * q), np.float32)
    for y0, th in ((250, 34), (130, 34)):                                                       # 아래(0)에서 위로
        a = np.maximum(a, (np.abs(yy - y0 - 38 * np.sin(xx / 1200 * 2 * np.pi * 3)) < th) & (xx > 130) & (xx < 1070))
    cx, cy, R, r = 600.0, 535.0, 190.0, 84.0
    pts = [(cx + (R if k % 2 == 0 else r) * math.sin(math.pi * k / 5), cy + (R if k % 2 == 0 else r) * math.cos(math.pi * k / 5)) for k in range(10)]
    ins = np.zeros_like(a, bool)
    for i in range(10):
        (x1, y1), (x2, y2) = pts[i], pts[(i + 1) % 10]
        c = (y1 > yy) != (y2 > yy)
        ins ^= c & (xx < (x2 - x1) * (yy - y1) / ((y2 - y1) if y2 != y1 else 1e-6) + x1)
    a = np.maximum(a, ins).reshape(H, q, W, q).mean((1, 3))
    c0, c1 = np.array([0x27, 0x35, 0x6e]) / 255.0, np.array([0xff, 0xe9, 0xb8]) / 255.0
    px = np.ones((H, W, 4), np.float32)
    px[..., :3] = c0 + (c1 - c0) * a[..., None]
    im = bpy.data.images.new("pk_flag_img", W, H)
    im.pixels.foreach_set(px.ravel())
    im.pack()
    return im


def flag(name, x, y, z, w, h, sway=1.0, turns=2):
    """깃대(x, y)에서 -x(화면 오른쪽)로 펄럭이는 깃발. z = 깃발 아래쪽. 깃대 쪽은 고정, 끝으로 갈수록 크게 출렁임 (48프레임 반복)."""
    nx, nz = 36, 14
    me = bpy.data.meshes.new(name)
    P = [(x - w * i / nx, y, z + h * j / nz) for j in range(nz + 1) for i in range(nx + 1)]
    me.from_pydata(P, [], [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(nz) for i in range(nx)])
    uv = me.uv_layers.new(name="uv")
    for lp in me.loops:
        i, j = lp.vertex_index % (nx + 1), lp.vertex_index // (nx + 1)
        uv.data[lp.index].uv = (i / nx, j / nz)
    m = bpy.data.materials.get("pk_flag")
    if m is None:
        m = S.mat("pk_flag", "#27356e", 0.85, spec=0.1)
        t = m.node_tree.nodes.new("ShaderNodeTexImage")
        t.image, t.extension = flag_image(), "EXTEND"
        m.node_tree.links.new(t.outputs["Color"], m.node_tree.nodes["Principled BSDF"].inputs["Base Color"])
    me.materials.append(m)
    for p in me.polygons:
        p.use_smooth = True
    ob = S._link(bpy.data.objects.new(name, me))
    ob.shape_key_add(name="Basis")
    for fn in ("cos", "sin"):
        sk = ob.shape_key_add(name=fn)
        sk.slider_min = -1.0
        g = getattr(math, fn)
        co = []
        for j in range(nz + 1):
            for i in range(nx + 1):
                t = i / nx
                ph = 2 * math.pi * 1.15 * t + 0.5 * j / nz
                a = sway * w * 0.075 * t ** 0.8
                co += [x - w * t, y + a * g(ph), z + h * j / nz + 0.35 * a * g(ph + 0.9) - 0.10 * w * t * t]
        sk.data.foreach_set("co", co)
        drive(sk, "value", "%s(frame*2*pi*%d/48)" % (fn, turns))
    md = ob.modifiers.new("th", "SOLIDIFY")
    md.thickness = 0.05
    ob.visible_shadow = False                                                             # 얇은 천에 제 그림자가 자글거리지 않게
    return ob


def wheel(name, x, y, z, R):
    """배 키: 굵은 테 + 살 8개 + 둥근 손잡이. +y 를 봄. 받침대 포함 (z = 가운데 높이, 바닥 z0 은 부르는 쪽)."""
    w, d, br = wood("pk_wheel", "red"), wood("pk_wheel", "dark"), M("pk_brass", "#d8aa48", 0.35, spec=0.6)
    B = SB(name)
    torus(B, (x, y, z), R, 0.17, w, "y", 56, 14)
    for k in range(8):
        a = math.pi * k / 4 + math.pi / 8
        u = Vector((math.cos(a), 0, math.sin(a)))
        c = Vector((x, y, z))
        K.capsule(B, tuple(c + u * 0.2), tuple(c + u * (R + 0.62)), 0.1, d, 16)
        ball(B, tuple(c + u * (R + 0.62)), 0.17, 0.17, 0.17, br, 16, 10)
    cyl(B, (x, y - 0.24, z), (0, 1, 0), 0.42, 0.5, w, sides=32)
    ball(B, (x, y + 0.26, z), 0.24, 0.16, 0.24, br, 20, 12)
    obs = B.build()
    for o in obs:
        o.modifiers.new("es", "EDGE_SPLIT").split_angle = math.radians(40)


def steam(x, y, z, r, n=5, h=3.2):
    """솥 위의 김: 불투명한 둥근 흰 덩어리들이 커졌다 작아지며 천천히 오름 (48프레임 반복, 양 끝에서 크기 0)."""
    m = M("pk_steam", "#fff6ea", 0.95, spec=0.02)
    for i in range(n):
        B = SB("pk_steam%d" % i)
        ball(B, (0, 0, 0), 1.0, 1.0, 0.86, m, 24, 14)
        ball(B, (0.72, 0.1, -0.28), 0.62, 0.6, 0.52, m, 20, 12)
        ball(B, (-0.66, 0.1, -0.3), 0.58, 0.56, 0.48, m, 20, 12)
        for o in B.build(shadows=False):
            f = "((frame/48+%.4f)-floor(frame/48+%.4f))" % (i / n, i / n)
            for k in range(3):
                drive(o, "scale", "%.3f*sin(pi*%s)+0.0001" % (r, f), k)
            o.location = (x, y, z)
            drive(o, "location", "%.3f+%.3f*%s" % (z, h, f), 2)
            drive(o, "location", "%.3f+0.35*sin(2*pi*%s+%.2f)" % (x + 0.5 * r * math.sin(2.4 * i), f, 1.7 * i), 0)


def fire(x, y, z, s, m0="#ff8a2c", m1="#ffd35a"):
    """화덕 속 불꽃: 불투명한 물방울 모양 혀 5개가 늘었다 줄었다 함 (48프레임 반복)."""
    for i, (dx, q, c, e) in enumerate(((-0.62, 0.72, m0, 2.4), (0.0, 1.0, m0, 2.4), (0.6, 0.78, m0, 2.4), (-0.28, 0.56, m1, 3.2), (0.3, 0.6, m1, 3.2))):
        B = SB("pk_fire%d" % i)
        lathe(B, 0, 0, curve([(0.05, 0.0), (0.34, 0.12), (0.42, 0.38), (0.33, 0.74), (0.17, 1.1), (0.03, 1.45)]), glow(c, e), 32)
        for o in B.build(shadows=False):
            o.location = (x + dx * s, y + (0.32 * s if i > 2 else 0.0), z)
            o.scale = (q * s, q * s * 0.7, q * s)
            drive(o, "scale", "%.3f*(1+0.16*sin(frame*2*pi*%d/48+%.2f)+0.08*sin(frame*2*pi*%d/48+%.2f))" % (q * s, 3 + i % 2, i * 1.9, 5, i * 0.8), 2)

# -*- coding: utf-8 -*-
"""30편 "드래곤을 중고로 샀어요" 세트A 공용 부품 + 룩 (engine_ext, 2026-12). 전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음).

완전 오리지널. 실제 장소·게임·애니의 디자인을 따르지 않음. 글씨·로고 없음. 29편 엔진(yg_kita, yg_kitb) 위에 얹음.
render/ 에 복사해서 setlib/ud_yard.py, ud_market.py 가 import 한다. import 되면 LOOKS 에 룩을 등록한다.

룩: ud_yard_day(기본) ud_yard_sun(노을) ud_yard_night(달과 등불) ud_market_dusk(안개 낀 해 질 녘)
반투명 재질·가는 선·작은 점 없음. 바닥 무늬는 재질 안의 색만.
"""
import math
import random

import bpy
from mathutils import Vector

import sets as S
import yg_kita as Y
import yg_kitb as YB

M, glow, ball, cyl, loft, oval, SB, Batch, Nodes = Y.M, Y.glow, Y.ball, Y.cyl, Y.loft, Y.oval, Y.SB, Y.Batch, Y.Nodes
Shape, ss, drive, grid_mesh, steps, front_fill, cached = Y.Shape, Y.ss, Y.drive, Y.grid_mesh, Y.steps, Y.front_fill, Y.cached
ramp01, sky_glow, no_haze, Stamp, tuft, bob = Y.ramp01, Y.sky_glow, Y.no_haze, Y.Stamp, Y.tuft, Y.bob
cloud_mat, cloud, ridge, heaven, noise01, KC = Y.cloud_mat, Y.cloud, Y.ridge, YB.heaven, Y.U.noise01, Y.K
_DOF = ((18.0, 0.0), (10.0, 2.5), (5.5, 5.0))
TAU = 2 * math.pi

S.LOOKS["ud_yard_day"] = dict(
    exposure=0.03, sat=1.08, contrast=0.05, lift=(0.0, 0.0, 0.0),
    bloom=0.24, bloom_threshold=0.95, bloom_size=0.5,
    haze=dict(color="#d8eefa", start=60.0, scale=290.0, max=0.70), dof=_DOF,
    sun=dict(energy=2.9, elev=47.0, az=36.0, color="#fff1d4", angle=2.0),
    ambient=dict(color="#bcd0f0", strength=0.74), yard="day",
    sky=[(0.0, "#f2faf8"), (0.07, "#c4eafa"), (0.28, "#78c6f6"), (0.8, "#3e94e6")],
    clouds=[(0.62, "#e6f0f8"), (0.85, "#ffffff")])
S.LOOKS["ud_yard_sun"] = dict(
    exposure=0.12, sat=1.08, contrast=0.05, lift=(0.008, 0.002, 0.003),
    bloom=0.38, bloom_threshold=0.88, bloom_size=0.6,
    haze=dict(color="#ffc49c", start=60.0, scale=250.0, max=0.70), dof=_DOF,
    sun=dict(energy=2.5, elev=30.0, az=50.0, color="#ffd6a0", angle=2.5),
    ambient=dict(color="#c8b0d2", strength=0.80), yard="sun",
    sky=[(0.0, "#ffe496"), (0.07, "#ffc688"), (0.2, "#fc9e90"), (0.44, "#d07eb0"), (1.0, "#785eac")],
    clouds=[(0.62, "#f6a49c"), (0.85, "#ffdeb0")])
S.LOOKS["ud_yard_night"] = dict(
    exposure=0.40, sat=1.10, contrast=0.06, lift=(0.0, 0.003, 0.014),
    bloom=0.42, bloom_threshold=0.86, bloom_size=0.6,
    haze=dict(color="#4c70ba", start=60.0, scale=230.0, max=0.74), dof=_DOF,
    sun=dict(energy=1.9, elev=46.0, az=-34.0, color="#dbe4ff", angle=3.0),
    ambient=dict(color="#7288cc", strength=0.80), yard="night", night=True, no_stars=True,
    sky=[(-0.2, "#5c80c8"), (0.0, "#5478c2"), (0.12, "#36569f"), (0.38, "#1f3672"), (1.0, "#101a4a")],
    clouds=[(0.5, "#2c488e"), (0.75, "#3e5ea8")])
S.LOOKS["ud_market_dusk"] = dict(
    exposure=0.24, sat=1.08, contrast=0.05, lift=(0.008, 0.003, 0.010),
    bloom=0.42, bloom_threshold=0.86, bloom_size=0.62,
    haze=dict(color="#c096ae", start=26.0, scale=46.0, max=0.80), dof=_DOF,
    sun=dict(energy=1.7, elev=42.0, az=40.0, color="#ffd0ac", angle=4.0),
    ambient=dict(color="#a08cc0", strength=0.78), no_stars=True,
    sky=[(0.0, "#d8a0a8"), (0.12, "#c890ac"), (0.4, "#9474a8"), (1.0, "#5c4e8c")],
    clouds=[(0.6, "#b486a8"), (0.85, "#d8a4b0")])


def P(name, color, rough=0.85, spec=0.12):
    return M("ud_" + name, color, rough, spec=spec)


def lamp(loc, color, energy, r=0.6, shadow=False):
    L = KC.light(loc, color, energy, r)
    L.data.use_shadow = shadow
    return L


def rnd(cx, cy, z, r, n=32, p=(0.0, 0.0), wob=0.0):
    """살짝 울퉁불퉁한 둥근 고리."""
    return [(cx + r * (1 + wob * (math.sin(3 * a + p[0]) + 0.6 * math.sin(5 * a + p[1]))) * math.cos(a),
             cy + r * (1 + wob * (math.sin(3 * a + p[0]) + 0.6 * math.sin(5 * a + p[1]))) * math.sin(a), z) for a in (TAU * j / n for j in range(n))]


def disc(B, c, n, r, t, m, seg=28, soft=0.25):
    """n 을 보는 도톰한 둥근 판 (뒷면 중심 c, 두께 t, 앞 모서리 둥글림)."""
    n = Vector(n).normalized()
    u = Vector((0, 0, 1)).cross(n).normalized() if abs(n.z) < 0.9 else Vector((1, 0, 0))
    v, c = n.cross(u), Vector(c)
    k = min(t, r) * soft
    loft(B, [[tuple(c + n * h + (u * math.cos(a) + v * math.sin(a)) * q) for a in (TAU * j / seg for j in range(seg))]
             for q, h in ((r, 0.0), (r, t - k), (r - 0.3 * k, t - 0.3 * k), (r - k, t))], m)


def hoop(B, c, n, R, r, m, seg=32, k=10):
    """n 을 보는 굵은 고리 (토러스)."""
    n = Vector(n).normalized()
    u = Vector((0, 0, 1)).cross(n).normalized() if abs(n.z) < 0.9 else Vector((1, 0, 0))
    v, c = n.cross(u), Vector(c)
    vs, fs = B.parts.setdefault(m, ([], []))
    o = len(vs)
    for i in range(seg):
        d = u * math.cos(TAU * i / seg) + v * math.sin(TAU * i / seg)
        vs.extend(tuple(c + d * (R + r * math.cos(TAU * j / k)) + n * (r * math.sin(TAU * j / k))) for j in range(k))
    fs.extend((o + i * k + j, o + (i + 1) % seg * k + j, o + (i + 1) % seg * k + (j + 1) % k, o + i * k + (j + 1) % k) for i in range(seg) for j in range(k))


def rope(B, pts, r, m, k=8):
    """점들을 잇는 굵은 줄."""
    rings = []
    for i, p in enumerate(pts):
        d = (Vector(pts[min(len(pts) - 1, i + 1)]) - Vector(pts[max(0, i - 1)])).normalized()
        s = Vector((0, 0, 1)).cross(d)
        s = s.normalized() if s.length > 0.01 else Vector((1, 0, 0))
        t = d.cross(s)
        rings.append([tuple(Vector(p) + (s * math.cos(a) + t * math.sin(a)) * r) for a in (TAU * j / k for j in range(k))])
    loft(B, rings, m)


# ------------------------------------------------------------------ 나무·꽃
def puff_tree(seed, cols, tag):
    """솜사탕처럼 둥근 나무 (높이 약 11): 굽은 줄기 + 크고 작은 잎 덩이."""
    def fn(B):
        rng = random.Random(seed)
        bark = P("bark", "#94694a", 0.9)
        pts = [(0.0, 0.0, -0.5), (0.15, 0.0, 1.2), (0.05, 0.05, 2.8), (-0.15, 0.1, 4.4), (0.0, 0.1, 6.0)]
        loft(B, [oval(x, y, z, r, r, 18) for (x, y, z), r in zip(pts, (0.95, 0.66, 0.56, 0.5, 0.4))], bark)
        cyl(B, (0.0, 0.05, 3.2), (0.8, 0.1, 0.9), 0.3, 2.6, bark, sides=12, r1=0.2)
        cyl(B, (-0.1, 0.05, 3.6), (-0.8, 0.0, 0.9), 0.28, 2.4, bark, sides=12, r1=0.2)
        ms = [P("leaf%s%d" % (tag, i), c, 0.95, 0.04) for i, c in enumerate(cols)]
        cl = [(0, 0, 7.8, 2.7, 0), (2.3, 0.2, 6.3, 1.9, 1), (-2.3, 0.1, 6.6, 2.0, 2), (0.3, 1.8, 6.2, 1.75, 1), (-0.2, -1.8, 6.5, 1.8, 0), (1.2, 0.5, 9.2, 1.7, 2), (-1.1, 0.2, 9.5, 1.55, 1)]
        for x, y, z, r, k in cl:
            q = rng.uniform(0.94, 1.06) * r
            ball(B, (x, y, z), q, q, q * 0.9, ms[k], 30, 16)
    return fn


LEAF, SUNNY = ("#5cb85a", "#6cc464", "#50aa56"), ("#8cca50", "#9ed65c", "#7cbc48")


def blooms(col, seed):
    """풀 한 포기 + 동글 꽃 셋 (폭 약 1.6)."""
    def fn(B):
        rng = random.Random(seed)
        tuft(B, 0, -0.1, 0.75, rng, P("grass%d" % (seed % 2), ("#6cba4c", "#7cc656")[seed % 2]), 7)
        st, pm, ym = P("stem", "#5ca848"), P("petal_" + col.strip("#"), col, 0.8), P("pollen", "#ffcf4a")
        for k in range(3):
            a, h, r = 2.1 * k + seed, rng.uniform(0.75, 1.15), rng.uniform(0.27, 0.34)
            x, y = 0.5 * math.cos(a), 0.42 * math.sin(a)
            cyl(B, (x, y, -0.05), (0.02, 0.10, 1.0), 0.07, h, st, sides=10)
            c, n = Vector((x, y + 0.1 * h, h)), Vector((0, 0.75, 0.66))
            u, v = Vector((1, 0, 0)), Vector((0, -0.66, 0.75))
            for j in range(5):
                q = c + (u * math.cos(TAU * j / 5 + 0.3) + v * math.sin(TAU * j / 5 + 0.3)) * r * 0.72
                ball(B, tuple(q), r * 0.52, r * 0.42, r * 0.5, pm, 16, 9)
            ball(B, tuple(c + n * r * 0.34), r * 0.42, r * 0.36, r * 0.4, ym, 16, 9)
    return fn


# ------------------------------------------------------------------ 동글 집, 풍차, 뜬 섬
def dome_roof(B, x, y, z, R, h, m, edge):
    """버섯처럼 둥근 지붕: 도톰한 처마 + 세 겹."""
    loft(B, [oval(x, y, z + a * h, R * q, R * q, 44) for a, q in ((-0.10, 0.78), (-0.12, 0.96), (-0.06, 1.03), (0.02, 1.0), (0.05, 0.94))], edge)
    prof = []
    for z0, z1, r0, r1 in ((0.03, 0.40, 0.97, 0.83), (0.37, 0.72, 0.89, 0.60), (0.69, 1.0, 0.66, 0.03)):
        for t in (0.0, 0.12, 0.35, 0.6, 0.85, 1.0) if r1 > 0.1 else (0.0, 0.12, 0.35, 0.6, 0.8, 0.93, 1.0):
            q = r0 + (r1 - r0) * (t ** 1.7 if r1 > 0.1 else 1 - math.sqrt(max(0.0, 1 - t * t)))
            prof.append((z0 + (z1 - z0) * t - (0.02 if t == 0 else 0), q * (0.97 if t == 0 else 1.0)))
    loft(B, [oval(x, y, z + a * h, R * q, R * q, 44) for a, q in prof], m)


def mini_house(roof, wall, seed, lit):
    """먼 섬에 놓는 작은 동글 집 (폭 약 4, 높이 약 5)."""
    def fn(B):
        w, e = P("mw_" + wall.strip("#"), wall), P("mroof_" + roof.strip("#"), roof, 0.8)
        loft(B, [oval(0, 0, z, r, r, 28) for z, r in ((-0.6, 1.6), (0.0, 1.62), (1.5, 1.55), (2.6, 1.45))], w)
        loft(B, [oval(0, 0, z, r, r, 32) for z, r in ((2.35, 1.5), (2.3, 2.1), (2.55, 2.2), (3.2, 1.95), (4.0, 1.35), (4.5, 0.7), (4.7, 0.06))], e)
        disc(B, (0, 1.42, 0.85), (0, 1, 0), 0.62, 0.3, P("mdoor", "#9a6a48"))
        g = glow("#ffd98a", 1.1) if lit else P("mglass", "#8cc4e4", 0.3, 0.4)
        for a in (0.75, -0.75):
            n = (math.sin(a), math.cos(a), 0)
            disc(B, (n[0] * 1.38, n[1] * 1.38, 1.65), n, 0.36, 0.26, g)
    return fn


def windmill(x, y, z, s, yaw, cap, lit, ph=0.0, turns=1):
    """풍차 (높이 약 9.5, 날개 폭 약 9): 날개는 48프레임에 반 바퀴 (네 날개라 이어짐)."""
    B = SB("ud_mill")
    w, c, wd = P("millw", "#f6ead2"), P("mcap_" + cap.strip("#"), cap, 0.8), P("millwood", "#a5754e")
    loft(B, [oval(0, 0, q, r, r, 32) for q, r in ((-0.8, 2.0), (0.0, 1.95), (3.0, 1.6), (6.4, 1.3))], w)
    loft(B, [oval(0, 0, q, r, r, 32) for q, r in ((6.2, 1.35), (6.1, 1.6), (6.35, 1.72), (7.1, 1.5), (7.8, 0.95), (8.15, 0.06))], c)
    disc(B, (0, 1.75, 1.1), (0, 1, 0), 0.75, 0.35, wd)
    disc(B, (0, 1.32, 4.1), (0, 1, 0), 0.45, 0.32, glow("#ffd98a", 1.1) if lit else P("mglass", "#8cc4e4", 0.3, 0.4))
    cyl(B, (0, 1.0, 6.55), (0, 1, 0), 0.3, 1.5, wd, sides=16)
    root = S._link(bpy.data.objects.new("ud_millroot", None))
    root.location, root.scale, root.rotation_euler = (x, y, z), (s, s, s), (0, 0, yaw)
    for o in B.build():
        o.parent = root
    sh = Shape()
    sail, arm = P("sail", "#fdf6e6"), wd
    for k in range(4):
        a = TAU * k / 4
        xf = lambda v, a=a: (v.x * math.cos(a) + v.z * math.sin(a), v.y, -v.x * math.sin(a) + v.z * math.cos(a))      # noqa: E731
        sh.prism([(-0.13, 0.2), (0.13, 0.2), (0.13, 4.5), (-0.13, 4.5)], -0.13, 0.13, arm, 0.05, xf)
        sh.prism([(0.02, 1.1), (1.15, 1.3), (1.25, 4.1), (0.02, 4.35)], 0.17, 0.32, sail, 0.05, xf)
    sh.sphere((0, 0.1, 0), 0.45, c)
    ob = S._link(bpy.data.objects.new("ud_sails", sh.done("ud_sails")))
    ob.parent, ob.location = root, (0, 2.3, 6.55)
    drive(ob, "rotation_euler", "%.4f+frame*pi*%d/48" % (ph, turns), 1)
    return root


def island(x, y, z, r, seed, lit, houses=2, mill=None, trees=2, drift=True):
    """하늘에 뜬 언덕 섬: 둥근 풀밭 위, 아래로 뾰족한 바위. 집·나무·풍차를 얹음."""
    rng = random.Random(seed)
    B, p = SB("ud_isle%d" % seed), (rng.uniform(0, 6), rng.uniform(0, 6))
    n = Nodes("ud_islerock", 0.95, 0.05)
    rock = cached("ud_islerock_m", lambda nm: n.done(n.mix(ramp01(n, n.math("SINE", n.math("ADD", n.math("MULTIPLY", n.z, 1.1), n.math("MULTIPLY", noise01(n, 0.12), 5.0))), -0.3, 0.5), "#b48a6c", "#9c745c")))
    grass = P("islegrass", "#86c85c", 0.95, 0.04)
    q = r * 0.95
    loft(B, [rnd(0, 0, h * r, k * r, 40, (p[0] + 2 * h, p[1] + 3 * h), w) for h, k, w in ((-1.15, 0.05, 0.0), (-1.0, 0.16, 0.10), (-0.8, 0.30, 0.10), (-0.58, 0.40, 0.09), (-0.42, 0.62, 0.08), (-0.24, 0.72, 0.07), (-0.12, 0.90, 0.05), (0.0, 0.93, 0.045))], rock)
    loft(B, [rnd(0, 0, h * r, k * r, 40, p, 0.045) for h, k in ((-0.09, 0.86), (-0.10, 0.96), (-0.04, 1.02), (0.02, 0.98), (0.07, 0.80), (0.115, 0.52), (0.135, 0.25), (0.14, 0.01))], grass)
    obs = B.build()
    top = lambda u, v: 0.14 * r * (1 - 0.62 * (math.hypot(u, v) / r) ** 2) - 0.05 * r                        # noqa: E731
    root = S._link(bpy.data.objects.new("ud_isleroot%d" % seed, None))
    root.location = (x, y, z)
    sp = [(0.45, 0.35), (-0.5, 0.3), (0.05, 0.62), (-0.15, -0.2), (0.6, -0.15)]
    rng.shuffle(sp)
    roofs = ("#f0a848", "#5cb0b0", "#a48cd0", "#e8c050")
    if mill:
        obs.append(windmill(0.05 * r if houses else 0, -0.1 * r, 0.10 * r, mill, 0.15 * (1 if x < 0 else -1), roofs[seed % 4], lit, seed * 0.7))
    s = 0.17 * r / 1.6
    for k in range(houses):
        u, v = sp[k][0] * r, sp[k][1] * r
        G = SB("ud_mh%d_%d" % (seed, k))
        mini_house(roofs[(seed + k + 1) % 4], ("#f8ecd4", "#f2e2d8")[k % 2], k, lit)(G)
        for o in G.build():
            o.location, o.scale, o.rotation_euler = (u, v, top(u, v)), (s, s, s), (0, 0, rng.uniform(-0.4, 0.4))
            obs.append(o)
    G = SB("ud_mt%d" % seed)
    for k in range(trees):
        u, v = sp[-1 - k][0] * r, sp[-1 - k][1] * r
        h, e = top(u, v), 0.11 * r
        cyl(G, (u, v, h - 0.2), (0, 0, 1), e * 0.25, e * 1.6, P("bark", "#94694a", 0.9), sides=12)
        for dx, dz, w in ((0, 2.1, 1.0), (-0.75, 1.6, 0.7), (0.75, 1.65, 0.72)):
            ball(G, (u + dx * e, v, h + dz * e), w * e, w * e, w * e * 0.9, P("leafA%d" % (k % 3), LEAF[k % 3], 0.95, 0.04), 22, 12)
    obs += G.build()
    for o in obs:
        o.parent = root
    if drift:
        drive(root, "location", "%.3f+%.3f*sin(frame*2*pi/48+%.2f)" % (z, 0.012 * r, seed), 2)
    return root


# ------------------------------------------------------------------ 울타리, 등
def fence(B, pts, m, h=1.45, step=2.1):
    """낮은 나무 울타리: 굵은 둥근 말뚝 + 가로대 둘. pts 꺾은선 (x, y)."""
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0)
        n = max(1, round(L / step))
        for i in range(n + 1):
            x, y = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n
            loft(B, [oval(x, y, z, r, r, 16) for z, r in ((-0.3, 0.24), (h - 0.2, 0.24), (h - 0.05, 0.20), (h + 0.04, 0.05))], m)
        d = ((x1 - x0) / L, (y1 - y0) / L, 0.0)
        for z in (0.5, 1.02):
            cyl(B, (x0, y0, z), d, 0.13, L, m, sides=12)


def lamp_post(x, y, h, lit, energy=0.0, z=0.0):
    B = SB("ud_lamp")
    wd, cap = P("lampwood", "#7c5a46", 0.7), P("lampcap", "#4c5872", 0.5, 0.3)
    loft(B, [oval(x, y, z + q, r, r, 16) for q, r in ((-0.3, 0.34), (0.25, 0.32), (0.45, 0.17), (h, 0.14))], wd)
    loft(B, [oval(x, y, z + h + q, r, r, 20) for q, r in ((-0.05, 0.14), (0.0, 0.34), (0.14, 0.34), (0.16, 0.2))], cap)
    ball(B, (x, y, z + h + 0.58), 0.46, 0.46, 0.5, glow("#ffd884", 1.5) if lit else P("lampglass", "#fff2cc", 0.35, 0.4), 22, 12)
    loft(B, [oval(x, y, z + h + q, r, r, 20) for q, r in ((0.92, 0.42), (0.98, 0.52), (1.1, 0.36), (1.3, 0.06))], cap)
    B.build()
    if lit and energy:
        lamp((x, y + 0.2, z + h + 0.6), "#ffc070", energy, 0.6)

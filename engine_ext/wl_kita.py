# -*- coding: utf-8 -*-
"""34편 "세상에서 제일 약한 자물쇠" 세트A 공용 부품 + 룩 (engine_ext, 2026-12). 전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음).

완전 오리지널. 실제 장소·영화·애니의 디자인을 따르지 않음. 글씨·로고 없음. 29편 엔진(yg_kita, yg_kitb) 위에 얹음.
render/ 에 복사해서 setlib/wl_square.py 가 import 한다. import 되면 LOOKS 에 룩을 등록한다.

룩: wl_sq_day(기본, 맑은 오후) wl_sq_night(남보라 밤) wl_sq_snow(눈 쌓인 밤)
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

S.LOOKS["wl_sq_day"] = dict(
    exposure=0.02, sat=1.09, contrast=0.05, lift=(0.0, 0.0, 0.0),
    bloom=0.24, bloom_threshold=0.95, bloom_size=0.5,
    haze=dict(color="#d8ecf2", start=60.0, scale=290.0, max=0.70), dof=_DOF,
    sun=dict(energy=2.9, elev=46.0, az=36.0, color="#ffeec8", angle=10.0, jitter=True),
    ambient=dict(color="#b8ceec", strength=0.72), square="day",
    sky=[(0.0, "#f4f8ee"), (0.07, "#c4e8f6"), (0.28, "#74c2f2"), (0.8, "#3a8ee0")],
    clouds=[(0.62, "#e6f0f8"), (0.85, "#ffffff")])
S.LOOKS["wl_sq_night"] = dict(
    exposure=0.38, sat=1.10, contrast=0.06, lift=(0.003, 0.001, 0.014),
    bloom=0.42, bloom_threshold=0.86, bloom_size=0.6,
    haze=dict(color="#5a5cae", start=60.0, scale=230.0, max=0.74), dof=_DOF,
    sun=dict(energy=1.6, elev=46.0, az=-34.0, color="#dcdcff", angle=3.0),
    ambient=dict(color="#7a7ec8", strength=0.78), square="night", night=True, no_stars=True,
    sky=[(-0.2, "#6a66b8"), (0.0, "#6460b4"), (0.12, "#454596"), (0.38, "#292c6c"), (1.0, "#151a48")],
    clouds=[(0.5, "#38407e"), (0.75, "#50569c")])
S.LOOKS["wl_sq_snow"] = dict(
    exposure=0.24, sat=1.08, contrast=0.06, lift=(0.003, 0.002, 0.012),
    bloom=0.42, bloom_threshold=0.86, bloom_size=0.6,
    haze=dict(color="#6a74b4", start=50.0, scale=190.0, max=0.76), dof=_DOF,
    sun=dict(energy=1.3, elev=44.0, az=-36.0, color="#ccd4ff", angle=4.0),
    ambient=dict(color="#8890c6", strength=0.72), square="snow", night=True, no_stars=True,
    sky=[(-0.2, "#7a7cbc"), (0.0, "#7678ba"), (0.12, "#5a60a8"), (0.38, "#3c4488"), (1.0, "#242c66")],
    clouds=[(0.5, "#4c569a"), (0.8, "#6c74b0")])


def P(name, color, rough=0.85, spec=0.12):
    return M("wl_" + name, color, rough, spec=spec)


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


def place(obs, x, y, yaw=0.0, s=1.0, z=0.0):
    for o in obs:
        o.location, o.rotation_euler, o.scale = (x, y, z), (0, 0, yaw), (s, s, s)
    return obs


def stone(B, c, hx, hy, hz, m, e=0.5, yaw=0.0, seg=18, rows=10):
    """모서리가 둥근 돌·얼음 덩이 (반폭 hx, hy, hz). e 가 작을수록 네모남."""
    sp = lambda v, k: math.copysign(abs(v) ** k, v)                                  # noqa: E731
    cy, sy, rings = math.cos(yaw), math.sin(yaw), []
    for i in range(rows + 1):
        t = -math.pi / 2 + math.pi * i / rows
        r, z = max(0.02, sp(math.cos(t), e)), sp(math.sin(t), e)
        ring = []
        for j in range(seg):
            a = TAU * (j + 0.5) / seg
            u, v = hx * r * sp(math.cos(a), e), hy * r * sp(math.sin(a), e)
            ring.append((c[0] + u * cy - v * sy, c[1] + u * sy + v * cy, c[2] + hz * z))
        rings.append(ring)
    loft(B, rings, m)


ROCK = ("#8e93a6", "#7f8499", "#9da2b2")
WOOD = ("#a87a52", "#94683f", "#b98a60")


def rocks(tag="", cols=ROCK):
    return [P("rock%s%d" % (tag, i), c, 0.95, 0.06) for i, c in enumerate(cols)]


def stone_wall(B, p0, p1, h, d, ms, rng, w=2.3, rh=1.25, skip=None):
    """큰 둥근 돌을 어긋나게 쌓은 벽 (p0 -> p1, 높이 h, 반두께 d). skip(u, z) 이면 비움."""
    L = math.dist(p0, p1)
    ux, uy, n = (p1[0] - p0[0]) / L, (p1[1] - p0[1]) / L, max(1, round(h / rh))
    yaw, hz = math.atan2(uy, ux), h / n
    for r in range(n):
        u = -0.5 * w * (r % 2)
        while u < L - 0.1:
            q = w * rng.uniform(0.82, 1.18)
            a, b = max(0.0, u), min(L, u + q)
            u += q
            if b - a < 0.5 or (skip and skip((a + b) / 2, hz * (r + 0.5))):
                continue
            c = (a + b) / 2
            stone(B, (p0[0] + ux * c, p0[1] + uy * c, hz * (r + 0.5)), (b - a) / 2 + 0.03, d * rng.uniform(0.92, 1.08), hz / 2 + 0.03, ms[rng.randint(0, 2)], 0.5, yaw)


def log(B, p0, p1, r, m, end=None, k=18):
    """통나무 + 밝은 나이테 단면."""
    d = Vector(p1) - Vector(p0)
    cyl(B, p0, tuple(d), r, d.length, m, sides=k)
    if end:
        d.normalize()
        for p, s in ((Vector(p0), -1), (Vector(p1), 1)):
            disc(B, tuple(p - d * s * 0.05), tuple(d * s), r * 0.78, 0.11, end, 20)


def hang_lantern(x, y, z, top, energy, col="#ffc478", r=0.5, lit=True):
    """매단 등불: 굵은 끈, 지붕, 빛나는 몸, 받침."""
    B, G = SB("wl_lan"), SB("wl_lanl")
    cap = P("lancap", "#5c4c58", 0.6, 0.2)
    cyl(B, (x, y, z + 1.0 * r), (0, 0, 1), 0.075, top - z - r, P("cord", "#6a5448", 0.9), sides=10)
    loft(B, [oval(x, y, z + q * r, k * r, k * r, 22) for q, k in ((0.92, 0.78), (0.96, 1.22), (1.12, 1.18), (1.5, 0.62), (1.72, 0.2))], cap)
    loft(B, [oval(x, y, z + q * r, k * r, k * r, 22) for q, k in ((-1.22, 0.7), (-1.18, 1.0), (-0.95, 1.0), (-0.92, 0.7))], cap)
    loft(G, [oval(x, y, z + q * r, k * r, k * r, 22) for q, k in ((-1.0, 0.62), (-0.7, 0.84), (0.0, 0.92), (0.7, 0.84), (1.0, 0.62))], glow("#ffd490", 1.35) if lit else P("lanoff", "#f6e6c0", 0.5, 0.3))
    B.build(shadows=False)
    G.build(shadows=False)
    if energy:
        lamp((x, y, z - 0.2), col, energy, 0.6)


def snow_mat():
    def mk(nm):
        n = Nodes(nm, 0.95, 0.04)
        return n.done(n.mix(0.5, n.blotch("#dfeafa", "#cddcf2", 0.10), n.blotch("#e4edfb", "#d3e0f4", 0.04)))
    return cached("wl_snow", mk)


def drift(B, x, y, z, rx, ry, h):
    """부드러운 눈 둔덕."""
    loft(B, [oval(x, y, z + h * t, rx * q, ry * q, 32) for t, q in ((-0.4, 1.02), (0.0, 1.0), (0.3, 0.92), (0.6, 0.74), (0.85, 0.46), (0.97, 0.2), (1.0, 0.02))], snow_mat())


# ------------------------------------------------------------------ 나무·꽃·집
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


def fir(seed, snow):
    """둥글둥글한 전나무 (높이 약 10). snow 면 층마다 도톰한 눈."""
    def fn(B):
        rng = random.Random(seed)
        cyl(B, (0, 0, -0.5), (0, 0, 1), 0.5, 2.6, P("bark", "#94694a", 0.9), sides=18)
        m = [P("fir%d" % i, c, 0.95, 0.04) for i, c in enumerate(("#3f8f62", "#4a9c6a", "#57a874"))]
        for k, (z, r, h) in enumerate(((1.4, 3.0, 3.4), (3.6, 2.4, 3.2), (5.7, 1.75, 2.8), (7.5, 1.1, 2.4))):
            p, q0 = (rng.uniform(0, 6), rng.uniform(0, 6)), r
            loft(B, [rnd(0, 0, z + h * t, q0 * q, 36, p, 0.03) for t, q in ((0.12, 0.3), (0.02, 0.8), (0.0, 0.94), (0.06, 1.0), (0.16, 0.96), (0.45, 0.62), (0.8, 0.24), (0.96, 0.07), (1.0, 0.01))], m[k % 3])
            if snow:
                loft(B, [rnd(0, 0, z + h * t, q0 * q, 36, p, 0.05) for t, q in ((0.2, 0.6), (0.22, 0.96), (0.32, 1.0), (0.44, 0.88), (0.68, 0.58), (0.92, 0.28), (1.08, 0.09), (1.12, 0.01))], snow_mat())
    return fn


def gable_roof(sh, w, z0, h, y0, y1, cols, n=5, t=0.34, snow=False):
    """앞이 삼각인 널지붕 (반폭 w, 처마 z0, 용마루 z0+h): 층층이 겹친 널. snow 면 도톰한 눈 이불."""
    ln = math.hypot(w, h)
    nx, nz = h / ln, w / ln
    at = lambda u, d: (w * (1 - u) + nx * d, z0 + h * u + nz * d)                              # noqa: E731
    for s in (-1, 1):
        e = 0.03 * (s > 0)
        for i in range(n):
            a, b = i / n, (i + 1.0) / n
            q = [at(a, 0.16), at(b + (0.05 if i < n - 1 else 0.0), 0.0), at(b + (0.05 if i < n - 1 else 0.0), t), at(a, t + 0.18)]
            sh.prism([(s * x, z) for x, z in (q if s > 0 else q[::-1])], y0 + e + 0.02 * (i % 2), y1 - e - 0.02 * (i % 2), P("shin%s%d" % (cols[0].strip("#"), i % 2), cols[i % 2], 0.85), 0.05)
        if snow:
            q = [at(-0.05, t - 0.05), at(1.0, t - 0.05), at(1.03, t + 0.75), at(0.5, t + 0.72), at(-0.02, t + 0.55), at(-0.07, t + 0.25)]
            sh.prism([(s * x, z) for x, z in (q if s > 0 else q[::-1])], y0 - 0.12 + e, y1 + 0.14 - e, snow_mat(), 0.2)
    rt = z0 + h + t                                                                            # 용마루 덮개
    top = [(math.cos(a), 0.75 * math.sin(a)) for a in (math.pi * i / 12 for i in range(13))] + [(-0.35, -0.55), (0.35, -0.55)]
    k, dz, m = (1.0, 0.22, snow_mat()) if snow else (0.5, 0.0, P("shin%s1" % cols[0].strip("#"), cols[1], 0.85))
    sh.prism([(x * k, rt + dz + z * k) for x, z in top], y0 - 0.2, y1 + 0.2, m, 0.14 if snow else 0.06)

# ------------------------------------------------------------------ 이야기의 문과 자물쇠, 집
OAK, IRON, BRASS, BRASS_LIT, RING = "#8A5A34", "#4c4f5e", "#D9A441", "#F3CF7A", "#8C6A3A"


def arch(w, h, n=20):
    """위가 둥근 문 모양 (반폭 w, 높이 h)."""
    return [(w, 0.0)] + [(w * math.cos(a), h - w + w * math.sin(a)) for a in (math.pi * i / n for i in range(n + 1))] + [(-w, 0.0)]


def heart_lock(B, x, y, z, s):
    """통통한 하트에 가까운 둥근 놋쇠 자물쇠 (+y 를 봄, 폭 약 2s). y 는 문 앞면."""
    def out(k, yy):
        r = []
        for j in range(40):
            a = TAU * j / 40
            b = math.pi - abs(math.pi - (a - math.pi / 2) % TAU)                               # 0 = 위, pi = 아래 (wl_door 자물쇠와 같은 윤곽)
            q = 1.0 - 0.21 * math.exp(-(b / 0.42) ** 2) + 0.08 * (math.exp(-((b - 0.75) / 0.5) ** 2) + math.exp(-((b - math.pi) / 0.5) ** 2)) - 0.05 * math.exp(-((b - 2.3) / 0.4) ** 2)
            r.append((x + s * k * q * math.cos(a), yy, z + s * k * q * math.sin(a)))
        return r
    d = 0.62 * s
    hoop(B, (x, y + 0.5 * d, z + 0.98 * s), (0, 1, 0), 0.56 * s, 0.17 * s, P("lockring", RING, 0.45, 0.4), 36, 12)
    loft(B, [out(k, y + d * t) for k, t in ((0.86, 0.06), (0.97, 0.2), (1.0, 0.5), (0.96, 0.8), (0.84, 0.98), (0.66, 1.08))], P("brassb", BRASS, 0.35, 0.45))
    disc(B, (x, y + 1.0 * d, z), (0, 1, 0), 0.58 * s, 0.20 * d, P("brassl", BRASS_LIT, 0.28, 0.5), 32, 0.5)
    k = P("keyhole", "#3a2a24", 0.9, 0.04)
    disc(B, (x, y + 1.12 * d, z + 0.10 * s), (0, 1, 0), 0.17 * s, 0.16 * d, k, 22)
    loft(B, [[(x + s * w * math.cos(p), y + 1.12 * d + 0.12 * d * max(0.0, math.sin(p)), z + q * s) for p in (TAU * j / 14 for j in range(14))] for q, w in ((-0.26, 0.03), (-0.23, 0.08), (-0.1, 0.07), (0.05, 0.06))], k)


def shutter_window(sh, x, z, a, b, y, g, frame, shut):
    """네모 창: 유리, 도톰한 틀, 십자 살, 양쪽 덧문, 창턱. y 는 벽 앞면."""
    box = lambda a, b: [(x - a, z - b), (x + a, z - b), (x + a, z + b), (x - a, z + b)]               # noqa: E731
    sh.prism(box(a, b), y - 0.3, y + 0.10, g, 0.0)
    sh.ring(box(a + 0.2, b + 0.2), box(a, b), y - 0.3, y + 0.26, frame, 0.05)
    sh.prism(box(0.08, b), y - 0.1, y + 0.2, frame, 0.02)
    sh.prism(box(a, 0.08), y - 0.1, y + 0.17, frame, 0.02)
    for s in (-1, 1):
        q = [(x + s * (a + 0.28), z - b - 0.1), (x + s * (a + 0.28 + 0.62 * a), z - b - 0.1), (x + s * (a + 0.28 + 0.62 * a), z + b + 0.1), (x + s * (a + 0.28), z + b + 0.1)]
        sh.prism(q if s > 0 else q[::-1], y - 0.1, y + 0.20, shut, 0.05)
    sh.prism([(x - a - 0.32, z - b - 0.44), (x + a + 0.32, z - b - 0.44), (x + a + 0.32, z - b - 0.2), (x - a - 0.32, z - b - 0.2)], y - 0.1, y + 0.46, frame, 0.05)


def link(sh, name, x=0.0, y=0.0, yaw=0.0, z=0.0):
    ob = S._link(bpy.data.objects.new(name, sh.done(name)))
    ob.location, ob.rotation_euler = (x, y, z), (0, 0, yaw)
    return ob


def house(tag, x, y, yaw, w, d, h, roof, wall, shut, rng, z=0.0, rh=None, winter=False, lit=False, door=True, body=True):
    """돌 밑단, 회벽, 나무 기둥, 덧문 창, 널지붕, 굴뚝이 있는 집 (앞 +y, 반폭 w, 반깊이 d, 벽 높이 h)."""
    rh = rh or w * 1.02
    B, sh, ms = SB("wl_h" + tag), Shape(), rocks()
    fr, tb = P("sash", "#f2e2c4", 0.8), P("timber", "#80583f", 0.85)
    g = glow("#ffcf7c", 1.15) if lit else P("glass", "#8ccaea", 0.25, 0.45)
    for a, b in (((-w - 0.32, d), (w + 0.32, d)), ((-w, -d + 0.2), (-w, d - 0.2)), ((w, -d + 0.2), (w, d - 0.2)), ((-w - 0.32, -d), (w + 0.32, -d))):
        stone_wall(B, a, b, 1.15, 0.3, ms, rng, 1.8, 1.1)
    wm = P("wall" + wall.strip("#"), wall, 0.95, 0.04)
    if body:
        sh.prism([(-w, 0.0), (w, 0.0), (w, h), (0, h + rh), (-w, h)], -d, d, wm, 0.0)
        for s in (-1, 1):
            sh.prism([(s * w - 0.24, 1.0), (s * w + 0.24, 1.0), (s * w + 0.24, h + 0.05), (s * w - 0.24, h + 0.05)], d - 0.3, d + 0.18, tb, 0.05)
        sh.prism([(-w - 0.3, h - 0.25), (w + 0.3, h - 0.25), (w + 0.3, h + 0.2), (-w - 0.3, h + 0.2)], d - 0.2, d + 0.24, tb, 0.05)
        if h > 6.5:
            sh.prism([(-w - 0.1, 0.52 * h - 0.2), (w + 0.1, 0.52 * h - 0.2), (w + 0.1, 0.52 * h + 0.2), (-w - 0.1, 0.52 * h + 0.2)], d - 0.2, d + 0.21, tb, 0.05)
    sm = P("shut" + shut.strip("#"), shut, 0.8)
    if door:
        dx = 0.0 if w < 3.4 else 0.32 * w
        A = [(dx + px, pz) for px, pz in arch(1.25, 4.4)]
        sh.prism(A, d - 0.2, d + 0.42, tb, 0.08)
        sh.prism([(dx + px, pz) for px, pz in arch(0.98, 4.12)], d - 0.1, d + 0.56, sm, 0.06)
        sh.sphere((dx - 0.62, d + 0.62, 2.1), 0.15, P("brassb", BRASS, 0.35, 0.45))
        if w >= 3.4:
            shutter_window(sh, -0.45 * w, 2.75, 0.72, 0.8, d, g, fr, sm)
    if h > 6.5:
        for u in (-0.5, 0.5):
            shutter_window(sh, u * w, 0.76 * h, 0.55, 0.66, d, g, fr, sm)
    c = (0.0, d - 0.1, h + 0.34 * rh)                                                          # 다락 둥근 창
    disc(B, c, (0, 1, 0), 0.52, 0.22, g)
    hoop(B, (0.0, d + 0.12, c[2]), (0, 1, 0), 0.62, 0.17, fr)
    for s in (-1, 1):                                                                           # 옆 둥근 창
        disc(B, (s * (w - 0.1), 0.1 * d, 0.62 * h), (s, 0, 0), 0.66, 0.22, g)
        hoop(B, (s * (w + 0.12), 0.1 * d, 0.62 * h), (s, 0, 0), 0.78, 0.18, fr)
    gable_roof(sh, w + 1.0, h - 1.0 * rh / w + 0.08, rh + 1.0 * rh / w, -d - 0.8, d + 0.95, roof, 5, snow=winter)
    for k in range(4):                                                                          # 굴뚝
        stone(B, (0.55 * w, -0.3 * d, h + 0.5 * rh + 0.75 * k), 0.62, 0.58, 0.42, ms[k % 3], 0.45)
    if winter:
        stone(B, (0.55 * w, -0.3 * d, h + 0.5 * rh + 2.78), 0.58, 0.54, 0.24, snow_mat(), 0.55)
    place(B.build(), x, y, yaw, 1.0, z)
    link(sh, "wl_hs" + tag, x, y, yaw, z)


def at(x, y, yaw, lx, ly):
    """집 안 좌표 (lx, ly) 를 바깥 좌표로."""
    return x + lx * math.cos(yaw) - ly * math.sin(yaw), y + lx * math.sin(yaw) + ly * math.cos(yaw)


def smoke(x, y, z, m, s=1.0):
    """굴뚝 연기: 통통한 덩이 여덟이 이어져 48프레임 반복으로 천천히 피어오름."""
    for k in range(8):
        B = SB("wl_smoke")
        for dx, dz, q in ((0, 0, 1.0), (-0.62, 0.12, 0.7), (0.6, -0.1, 0.74)):
            ball(B, (dx * s, 0, dz * s), q * s, q * s, q * s * 0.9, m, 26, 14)
        ob = B.build(shadows=False)[0]
        ob.location[1] = y
        p = "fmod(frame/384+%.4f,1)" % (1 + k / 8.0)
        drive(ob, "location", "%.3f+5.2*%s" % (z, p), 2)
        drive(ob, "location", "%.3f+0.9*%s+0.15*sin(frame*2*pi/48+%.2f)" % (x, p, 1.57 * k), 0)
        for i in range(3):
            drive(ob, "scale", "sin(pi*%s)*(0.45+0.65*%s)+0.001" % (p, p), i)

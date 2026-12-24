# -*- coding: utf-8 -*-
"""33편 "눈사람의 여름휴가" 세트A 공용 부품 + 룩 (engine_ext, 2026-12). 전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음).

완전 오리지널. 실제 장소·영화·애니의 디자인을 따르지 않음. 글씨·로고 없음. 29편 엔진(yg_kita, yg_kitb) 위에 얹음.
render/ 에 복사해서 setlib/sv_ice.py, sv_yard.py 가 import 한다. import 되면 LOOKS 에 룩을 등록한다.

룩: sv_ice_in(기본) sv_ice_open(뒷문 열림) / sv_yard_sum(기본) sv_yard_snow(겨울 낮) sv_yard_snowev(눈 오는 저녁)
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

S.LOOKS["sv_ice_in"] = dict(
    exposure=0.16, sat=1.08, contrast=0.05, lift=(0.0, 0.003, 0.012),
    bloom=0.30, bloom_threshold=0.92, bloom_size=0.55, haze=None, dof=_DOF,
    sun=dict(energy=0.0, elev=40.0, az=180.0, color="#ffffff", angle=3.0),
    ambient=dict(color="#92b4e6", strength=0.74), ice="in",
    sky=[(0.0, "#e4f6fa"), (0.1, "#b4e0f8"), (0.4, "#74c0f2"), (1.0, "#4496e0")],
    clouds=[(0.6, "#e8f2f8"), (0.85, "#ffffff")])
S.LOOKS["sv_ice_open"] = dict(
    exposure=0.12, sat=1.08, contrast=0.05, lift=(0.0, 0.002, 0.008),
    bloom=0.34, bloom_threshold=0.92, bloom_size=0.6, haze=None, dof=_DOF,
    sun=dict(energy=3.0, elev=34.0, az=172.0, color="#fff0cc", angle=2.0),
    ambient=dict(color="#a4bfe6", strength=0.74), ice="open",
    sky=[(0.0, "#eef9f6"), (0.1, "#bfe8fa"), (0.4, "#78c6f6"), (1.0, "#4496e4")],
    clouds=[(0.6, "#e8f2f8"), (0.85, "#ffffff")])
S.LOOKS["sv_yard_sum"] = dict(
    exposure=0.02, sat=1.09, contrast=0.05, lift=(0.0, 0.0, 0.0),
    bloom=0.24, bloom_threshold=0.95, bloom_size=0.5,
    haze=dict(color="#d6eef2", start=60.0, scale=290.0, max=0.70), dof=_DOF,
    sun=dict(energy=3.0, elev=45.0, az=38.0, color="#fff0cc", angle=2.0),
    ambient=dict(color="#b8d0ee", strength=0.72), yard="sum",
    sky=[(0.0, "#f2faf2"), (0.07, "#c0e8f8"), (0.28, "#70c2f4"), (0.8, "#378ee4")],
    clouds=[(0.62, "#e6f0f8"), (0.85, "#ffffff")])
S.LOOKS["sv_yard_snow"] = dict(
    exposure=-0.10, sat=1.10, contrast=0.07, lift=(0.0, 0.0, 0.004),
    bloom=0.16, bloom_threshold=0.98, bloom_size=0.45,
    haze=dict(color="#cfe2f4", start=60.0, scale=260.0, max=0.70), dof=_DOF,
    sun=dict(energy=2.3, elev=38.0, az=42.0, color="#ffecd0", angle=2.0),
    ambient=dict(color="#a8c4ec", strength=0.66), yard="snow",
    sky=[(0.0, "#eaf4fa"), (0.08, "#bcdcf4"), (0.3, "#7cb6ea"), (0.8, "#4a8cd6")],
    clouds=[(0.62, "#e0eaf4"), (0.85, "#fafcff")])
S.LOOKS["sv_yard_snowev"] = dict(
    exposure=0.24, sat=1.08, contrast=0.06, lift=(0.003, 0.002, 0.012),
    bloom=0.40, bloom_threshold=0.88, bloom_size=0.6,
    haze=dict(color="#7484bc", start=40.0, scale=170.0, max=0.76), dof=_DOF,
    sun=dict(energy=1.5, elev=44.0, az=-36.0, color="#ccd8ff", angle=4.0),
    ambient=dict(color="#8a94c6", strength=0.72), yard="snowev", no_stars=True,
    sky=[(0.0, "#a08cbc"), (0.1, "#7c7cb8"), (0.36, "#4e5ca0"), (1.0, "#2c3a78")],
    clouds=[(0.5, "#5c68a8"), (0.8, "#7c86bc")])


def P(name, color, rough=0.85, spec=0.12):
    return M("sv_" + name, color, rough, spec=spec)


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


def plank_door(sh, w, h, z0=0.0, y=0.0, c=("#a06a42", "#8e5b38"), iron="#59607a"):
    """두꺼운 널문 (앞 +y): 세로 널 다섯, 쇠띠 둘, 둥근 손잡이."""
    n = 5
    for i in range(n):
        a, b = -w / 2 + w * i / n, -w / 2 + w * (i + 1) / n
        sh.prism([(a + 0.03, z0), (b - 0.03, z0), (b - 0.03, z0 + h), (a + 0.03, z0 + h)], y - 0.35, y + 0.35, P("door%d" % (i % 2), c[i % 2], 0.8), 0.06)
    for q in (0.2, 0.76):
        sh.prism([(-w / 2 + 0.15, z0 + h * q), (w / 2 - 0.4, z0 + h * q), (w / 2 - 0.2, z0 + h * q + 0.28), (w / 2 - 0.4, z0 + h * q + 0.56), (-w / 2 + 0.15, z0 + h * q + 0.56)], y - 0.46, y + 0.46, P("iron", iron, 0.5, 0.35), 0.05)
    for s in (1, -1):
        sh.sphere((w / 2 - 0.62, y + s * 0.55, z0 + h * 0.5), 0.24, P("brass", "#e0b050", 0.35, 0.45))


def hang_lantern(x, y, z, top, energy, col="#ffc478", r=0.5, lit=True):
    """매단 등불: 굵은 끈, 지붕, 빛나는 몸, 받침."""
    B, G = SB("sv_lan"), SB("sv_lanl")
    cap = P("lancap", "#5c4c58", 0.6, 0.2)
    cyl(B, (x, y, z + 1.0 * r), (0, 0, 1), 0.075, top - z - r, P("cord", "#6a5448", 0.9), sides=10)
    loft(B, [oval(x, y, z + q * r, k * r, k * r, 22) for q, k in ((0.92, 0.78), (0.96, 1.22), (1.12, 1.18), (1.5, 0.62), (1.72, 0.2))], cap)
    loft(B, [oval(x, y, z + q * r, k * r, k * r, 22) for q, k in ((-1.22, 0.7), (-1.18, 1.0), (-0.95, 1.0), (-0.92, 0.7))], cap)
    loft(G, [oval(x, y, z + q * r, k * r, k * r, 22) for q, k in ((-1.0, 0.62), (-0.7, 0.84), (0.0, 0.92), (0.7, 0.84), (1.0, 0.62))], glow("#ffd490", 1.35) if lit else P("lanoff", "#f6e6c0", 0.5, 0.3))
    B.build(shadows=False)
    G.build(shadows=False)
    if energy:
        lamp((x, y, z - 0.2), col, energy, 0.6)


# ------------------------------------------------------------------ 얼음
def ice_mat(i=0):
    """불투명한 얼음: 안쪽 깊은 푸른빛, 위와 모서리는 밝은 하늘빛."""
    c = (("#7cbcec", "#b4e0fa", "#e2f5ff"), ("#6caee4", "#a4d6f6", "#d8f0fe"))[i]

    def mk(nm):
        n = Nodes(nm, 0.22, 0.5)
        s = noise01(n, 0.32, None, 1.0)
        col = n.mix(ramp01(n, s, 0.34, 0.62), c[0], c[1])
        g = n.nt.nodes.new("ShaderNodeNewGeometry")
        sp = n.nt.nodes.new("ShaderNodeSeparateXYZ")
        n.nt.links.new(g.outputs["Normal"], sp.inputs[0])
        return n.done(n.mix(n.math("MULTIPLY", ramp01(n, sp.outputs["Z"], 0.2, 0.9), 0.75), col, c[2]))
    return cached("sv_icem%d" % i, mk)


def ice_block(B, x, y, z, hx, hy, hz, yaw=0.0, i=0):
    stone(B, (x, y, z + hz), hx, hy, hz, ice_mat(i), 0.16, yaw, 28, 14)


def icicle(B, x, y, z, L, r, i=0):
    """굵은 고드름 (위 z 에서 아래로 L)."""
    loft(B, [oval(x, y, z - L * t, r * q, r * q, 22) for t, q in ((1.0, 0.06), (0.96, 0.2), (0.8, 0.36), (0.55, 0.58), (0.3, 0.8), (0.1, 1.0), (-0.08, 1.15))], ice_mat(i))


def snow_mat():
    def mk(nm):
        n = Nodes(nm, 0.95, 0.04)
        return n.done(n.mix(0.5, n.blotch("#dfeafa", "#cddcf2", 0.10), n.blotch("#e4edfb", "#d3e0f4", 0.04)))
    return cached("sv_snow", mk)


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


def sunflower(seed, h=4.0):
    """큰 해바라기 한 송이: 굵은 줄기, 넓은 잎 넷, 도톰한 꽃잎 두 겹."""
    def fn(B):
        rng = random.Random(seed)
        st = P("sfstem", "#5fa94a")
        pts = [(0.0, 0.0, -0.3), (0.05, 0.0, h * 0.35), (-0.04, 0.03, h * 0.7), (0.0, 0.16, h)]
        rope(B, pts, 0.12, st, 12)
        for k in range(4):                                                                   # 넓은 잎
            a, z, L = 1.57 * k + rng.uniform(-0.3, 0.3), h * (0.24 + 0.15 * k), 1.25 - 0.12 * k
            o, s = Vector((math.cos(a), math.sin(a), 0.0)), Vector((-math.sin(a), math.cos(a), 0.0))
            rings = []
            for t, w in ((0.0, 0.08), (0.15, 0.22), (0.4, 0.42), (0.65, 0.36), (0.88, 0.16), (1.0, 0.03)):
                c = Vector((0, 0, z + L * (0.62 * t - 0.55 * t * t))) + o * L * t
                rings.append([tuple(c + s * w * math.cos(p) + Vector((0, 0, 0.06 * math.sin(p)))) for p in (TAU * j / 14 for j in range(14))])
            loft(B, rings, P("sfleaf%d" % (k % 2), ("#5cb04e", "#6cc058")[k % 2], 0.95, 0.04))
        c, n = Vector((0.0, 0.30, h + 0.02)), Vector((0.0, 0.94, 0.34)).normalized()
        u = Vector((1, 0, 0))
        v = n.cross(u)
        for ring, (cnt, R, L, w, col) in enumerate(((13, 0.92, 0.52, 0.24, "#ffb52e"), (13, 0.76, 0.46, 0.22, "#ffcf3e"))):
            m = P("sfpetal%d" % ring, col, 0.8)
            for j in range(cnt):
                a = TAU * (j + 0.5 * ring) / cnt
                d, s = u * math.cos(a) + v * math.sin(a), v * math.cos(a) - u * math.sin(a)
                b0 = c + n * (0.02 + 0.13 * ring)
                rings = []
                for t, q in ((-1.0, 0.05), (-0.7, 0.62), (-0.2, 1.0), (0.3, 0.88), (0.75, 0.46), (1.0, 0.04)):
                    p0 = b0 + d * (R + L * t) + n * (0.10 * t * t)
                    rings.append([tuple(p0 + s * (w * q * math.cos(p)) + n * (0.07 * q * math.sin(p))) for p in (TAU * i / 12 for i in range(12))])
                loft(B, rings, m)
        disc(B, tuple(c - n * 0.12), tuple(n), 0.60, 0.42, P("sfcore", "#7a4a30", 0.9), 30, 0.6)
        disc(B, tuple(c + n * 0.1), tuple(n), 0.36, 0.26, P("sfcore2", "#94603c", 0.9), 26, 0.6)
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

# -*- coding: utf-8 -*-
"""27편 "재채기하면 1년이 지나가요" 세트A 공용 부품 + 룩 (engine_ext, 2026-12). 전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음).

완전 오리지널. 실제 장소·작품의 디자인을 따르지 않음. 글씨·로고 없음. 24편 엔진(mu_kita, mu_kitc, dr_kitb) 위에 얹음.
render/ 에 복사해서 setlib/ac_hill.py, ac_street.py 가 import 한다. import 되면 LOOKS 에 룩을 등록한다.

룩: ac_hill_morning(맑은 봄 아침) ac_hill_sunset(분홍·금빛 노을) ac_street_day(봄 한낮)
반투명 재질·가는 선·작은 점 없음. 바닥 무늬는 재질 안의 색만 (겹친 판 없음).
"""
import math

import bpy
from mathutils import Vector

import dr_kitb as D
import mu_kita as MU
import mu_kitc as K
import sets as S

M, glow, ball, cyl, loft, rbox, oval, Batch, SB, Nodes = K.M, K.glow, K.ball, K.cyl, K.loft, K.rbox, K.oval, K.Batch, K.SB, K.Nodes
Shape, ss, drive, grid_mesh, steps, front_fill, cached = D._Door, D.smooth01, D.drive, D.grid_mesh, D.steps, K.front_fill, K.cached
ramp01, sky_glow, no_haze = MU.ramp01, MU.sky_glow, MU.no_haze
_DOF = ((18.0, 0.0), (10.0, 2.5), (5.5, 5.0))

S.LOOKS["ac_hill_morning"] = dict(
    exposure=0.04, sat=1.08, contrast=0.05, lift=(0.0, 0.0, 0.0),
    bloom=0.24, bloom_threshold=0.95, bloom_size=0.5,
    haze=dict(color="#d6ecf4", start=60.0, scale=300.0, max=0.70), dof=_DOF,
    sun=dict(energy=2.9, elev=44.0, az=38.0, color="#fff1d2", angle=2.0),
    ambient=dict(color="#b8d0ee", strength=0.72), hill="morning",
    sky=[(0.0, "#eef8f6"), (0.07, "#c2e8f8"), (0.28, "#74c0f2"), (0.8, "#3c90e2")],
    clouds=[(0.62, "#e4eff8"), (0.85, "#ffffff")])
S.LOOKS["ac_hill_sunset"] = dict(
    exposure=0.12, sat=1.08, contrast=0.05, lift=(0.008, 0.002, 0.003),
    bloom=0.38, bloom_threshold=0.88, bloom_size=0.6,
    haze=dict(color="#ffbf9c", start=60.0, scale=260.0, max=0.70), dof=_DOF,
    sun=dict(energy=2.5, elev=27.0, az=52.0, color="#ffd8a4", angle=2.5),
    ambient=dict(color="#c4b0d0", strength=0.80), hill="sunset",
    sky=[(0.0, "#ffe292"), (0.06, "#ffc68c"), (0.18, "#fb9c98"), (0.42, "#d47cb0"), (1.0, "#7c60ac")],
    clouds=[(0.62, "#f6a09c"), (0.85, "#ffdcae")])
S.LOOKS["ac_street_day"] = dict(
    exposure=0.03, sat=1.08, contrast=0.05, lift=(0.003, 0.0, 0.002),
    bloom=0.24, bloom_threshold=0.95, bloom_size=0.5,
    haze=dict(color="#e2eef6", start=60.0, scale=240.0, max=0.68), dof=_DOF,
    sun=dict(energy=2.9, elev=50.0, az=30.0, color="#fff2d8", angle=2.0),
    ambient=dict(color="#c0cdf0", strength=0.74),
    sky=[(0.0, "#eef7fa"), (0.08, "#c6e6f8"), (0.3, "#80c2f2"), (0.8, "#4898e4")],
    clouds=[(0.55, "#e6eff8"), (0.8, "#ffffff")])


def P(name, color, rough=0.85, spec=0.12):
    return M(name, color, rough, spec=spec)


# ------------------------------------------------------------------ 복사본 (같은 모양을 여러 곳에)
class Stamp:
    """SB 하나를 원점에 만들어 두고 place() 로 복사해서 놓는다 (메시 공유). 원본은 지움."""

    def __init__(self, name, fn):
        B = SB(name)
        fn(B)
        self.obs, self.name, self.n = B.build(), name, 0

    def place(self, x, y, z, s=1.0, yaw=0.0, sway=None):
        root = S._link(bpy.data.objects.new("%s_%d" % (self.name, self.n), None))
        self.n += 1
        root.location, root.scale, root.rotation_euler = (x, y, z), (s, s, s), (0, 0, yaw)
        for o in self.obs:
            c = S._link(o.copy())
            c.parent = root
        if sway:                                                           # (각도, 위상): 48프레임 반복으로 살랑
            drive(root, "rotation_euler", "%.4f*sin(frame*2*pi/48+%.3f)" % (math.radians(sway[0]), sway[1]), 1)
            drive(root, "rotation_euler", "%.4f*sin(frame*2*pi/48+%.3f)" % (math.radians(sway[0] * 0.5), sway[1] + 1.2), 0)
        return root

    def close(self):
        for o in self.obs:
            bpy.data.objects.remove(o, do_unlink=True)


# ------------------------------------------------------------------ 풀·꽃
GRASS = ("#6fbf52", "#84cc5c", "#5cae4e")


def blade(B, x, y, a, L, w, lean, m):
    """굵은 풀잎 하나: 끝이 휘어 넘어가는 도톰한 잎."""
    out, side = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
    rings = []
    for t, q in ((0.0, 0.85), (0.3, 1.0), (0.6, 0.82), (0.85, 0.45), (1.0, 0.10)):
        c = Vector((x, y, -0.08)) + out * (lean * L * t * t) + Vector((0, 0, L * (t - 0.18 * lean * t * t)))
        rings.append([tuple(c + side * (math.cos(p) * w * q) + out * (math.sin(p) * w * 0.5 * q)) for p in (2 * math.pi * j / 10 for j in range(10))])
    loft(B, rings, m)


def tuft(B, x, y, s, rng, m, n=7):
    for k in range(n):
        a = 2 * math.pi * k / n + rng.uniform(-0.3, 0.3)
        blade(B, x + 0.16 * s * math.cos(a), y + 0.16 * s * math.sin(a), a, s * rng.uniform(0.7, 1.1), 0.12 * s, rng.uniform(0.35, 0.75), m)


def flower(B, x, y, h, r, kind, rng):
    """들꽃: daisy(흰 꽃잎 7 + 노란 가운데), gold(민들레꽃처럼 겹겹 노란 뭉치), pink."""
    st = P("ac_stem", "#5aa84a")
    lx, ly = rng.uniform(-0.12, 0.12) * h, rng.uniform(0.0, 0.16) * h
    cyl(B, (x, y, -0.05), tuple(Vector((lx, ly, h)).normalized()), 0.065 * (0.6 + r), h + 0.05, st, sides=10)
    c = Vector((x + lx, y + ly, h))
    if kind == "gold":
        ball(B, tuple(c), r, r, r * 0.55, P("ac_gold0", "#ffc928"), 20, 11)
        ball(B, tuple(c + Vector((0, 0, r * 0.32))), r * 0.68, r * 0.68, r * 0.45, P("ac_gold1", "#ffdc50"), 18, 10)
        return
    pm = P("ac_white", "#fbf6ea") if kind == "daisy" else P("ac_pinkp", "#f8a8c4")
    tilt = 0.62                                                            # 꽃 얼굴이 앞(+y)을 살짝 봄
    u, v = Vector((1, 0, 0)), Vector((0, -math.sin(tilt), math.cos(tilt)))
    nrm = Vector((0, math.cos(tilt), math.sin(tilt)))
    n = 7 if kind == "daisy" else 5
    for k in range(n):
        a = 2 * math.pi * k / n
        d = u * math.cos(a) + v * math.sin(a)
        e = nrm.cross(d)
        rings = []
        for t, w in ((0.1, 0.10), (0.35, 0.24), (0.65, 0.32 if n == 7 else 0.44), (0.88, 0.24 if n == 7 else 0.34), (1.0, 0.05)):
            cc = c + d * (r * t) + nrm * (0.10 * r * t * t)
            rings.append([tuple(cc + e * (math.cos(p) * w * r) + nrm * (math.sin(p) * 0.09 * r)) for p in (2 * math.pi * j / 10 for j in range(10))])
        loft(B, rings, pm)
    ball(B, tuple(c + nrm * 0.10 * r), r * 0.32, r * 0.32, r * 0.28, P("ac_gold0", "#ffc928"), 16, 9)


def flower_patch(kind, seed):
    """풀 한 포기 + 꽃 세 송이 (폭 약 1.8)."""
    import random

    def fn(B):
        rng = random.Random(seed)
        g = [P("ac_grass%d" % i, c) for i, c in enumerate(GRASS)]
        tuft(B, 0.0, -0.1, 0.8, rng, g[seed % 3], 7)
        if kind:
            for k in range(3):
                a = 2.1 * k + rng.uniform(-0.3, 0.3)
                flower(B, 0.52 * math.cos(a), 0.45 * math.sin(a), rng.uniform(0.75, 1.15), rng.uniform(0.30, 0.38), kind, rng)
        else:
            tuft(B, 0.62, 0.1, 0.55, rng, g[(seed + 1) % 3], 6)
    return fn


# ------------------------------------------------------------------ 나무
def round_tree(B, x, y, z, s, mats, rng, trunk="#8c6646"):
    """둥근 잎 뭉치 나무."""
    cyl(B, (x, y, z - 0.6), (0, 0, 1), 0.5 * s, 4.6 * s, P("ac_trunk", trunk, 0.9), sides=14, r1=0.36 * s)
    m = mats[rng.randint(0, len(mats) - 1)]
    for dx, dy, dz, q in ((0, 0, 6.0, 2.6), (-1.8, 0.3, 4.9, 1.9), (1.8, 0.2, 5.1, 1.95), (0.2, 1.5, 4.7, 1.8), (-0.3, -1.4, 5.2, 1.8), (0.9, 0.2, 7.3, 1.6)):
        ball(B, (x + dx * s, y + dy * s, z + dz * s), q * s, q * s * 0.95, q * s * 0.86, m, 24, 13)


PINK, IVORY, YEL = ("#f8aecb", "#fbbdd6", "#f5a2c2"), ("#fbf0ea", "#fdf5ee", "#f7e8e4"), ("#ffd75e", "#ffe07a", "#fbcc4a")


def blossom(cols, seed, tag):
    """꽃나무 (높이 약 12, 꽃 뭉치 폭 약 9): 굵은 줄기와 가지 셋 + 큰 꽃 덩어리에 도톰한 꽃송이가 반쯤 박힘."""
    import random

    def fn(B):
        rng = random.Random(seed)
        bark = P("ac_bark", "#8a6250", 0.9)
        cyl(B, (0, 0, -0.4), (0.03, 0.02, 1.0), 0.62, 4.6, bark, sides=16, r1=0.44)
        ball(B, (0.12, 0.08, 4.2), 0.5, 0.5, 0.5, bark, 16, 9)
        a0 = rng.uniform(0, 6.28)
        for k in range(3):
            a = a0 + 2.094 * k
            cyl(B, (0.12, 0.08, 4.0), tuple(Vector((math.cos(a) * 0.75, math.sin(a) * 0.75, 1.0)).normalized()), 0.34, 3.4, bark, sides=12, r1=0.2)
        ms = [P("ac_bl_%s%d" % (tag, i), c, 0.95, 0.05) for i, c in enumerate(cols)]
        cl = [(0.0, 0.0, 8.7, 2.7)]
        for k in range(5):
            a = a0 + 2 * math.pi * k / 5 + rng.uniform(-0.15, 0.15)
            cl.append((2.35 * math.cos(a), 2.2 * math.sin(a), 7.3 + rng.uniform(-0.4, 0.5), rng.uniform(1.85, 2.2)))
        cl.append((0.3, 0.2, 10.7, 1.75))
        cs = [Vector(c[:3]) for c in cl]
        for i, (x, y, z, r) in enumerate(cl):
            ball(B, (x, y, z), r, r, r * 0.88, ms[i % 2 * 2], 26, 14)
        for i, (x, y, z, r) in enumerate(cl):                               # 꽃송이: 다른 덩어리 속에 묻히는 것은 뺌
            n = 24
            for j in range(n):
                zz = 1 - 2 * (j + 0.5) / n
                a = j * 2.39996 + i
                d = Vector((math.cos(a) * math.sqrt(1 - zz * zz), math.sin(a) * math.sqrt(1 - zz * zz), zz * 0.88))
                p = cs[i] + d * (r * 0.80)
                if any(k != i and (p - cs[k]).length < cl[k][3] * 0.72 for k in range(len(cl))):
                    continue
                q = r * rng.uniform(0.30, 0.40)
                ball(B, tuple(p), q, q, q * 0.9, ms[(i + j * 2) % 3], 16, 9)
    return fn


# ------------------------------------------------------------------ 집
def win(B, axis, face, n, a, z0, w, h, glass, frame, bar=True, sill=True):
    """벽에 붙은 창. axis 'y' 면 벽이 y=face 이고 n(±1)쪽을 봄 (a = x 가운데), 'x' 면 x=face (a = y 가운데)."""
    t = 0.36

    def put(u, o, z, su, so, sz, m):
        c, s = ((a + u, face + n * o, z), (su, so, sz)) if axis == "y" else ((face + n * o, a + u, z), (so, su, sz))
        B.box(c, s, m)
    zc = z0 + h / 2
    put(0, 0.0, zc, w + 0.1, 0.24, h + 0.1, glass)
    for zz in (z0 - t / 2, z0 + h + t / 2):
        put(0, 0.08, zz, w + 2 * t, 0.6, t, frame)
    for s in (-1, 1):
        put(s * (w / 2 + t / 2), 0.06, zc, t, 0.56, h, frame)
    if bar:
        put(0, -0.03, zc, 0.2, 0.5, h, frame)
        put(0, -0.06, z0 + h * 0.55, w, 0.48, 0.2, frame)
    if sill:
        put(0, 0.2, z0 - t - 0.12, w + 2 * t + 0.4, 0.9, 0.3, frame)


def house(name, x, y, w, d, h, rise, wall, roof, frame, glass, road, door="#c97a4a", chimney=True):
    """박공집: 박공이 ±y 를 보고, 길은 road(±1: 길이 있는 x 방향) 쪽. 벽 앞면 y + d/2."""
    sh = Shape()
    sh.prism([(-w / 2, -0.3), (w / 2, -0.3), (w / 2, h), (0.0, h + rise), (-w / 2, h)], -d / 2, d / 2, wall, bevel=0.0)
    o, k = 1.0, rise / (w / 2)
    e, t = w / 2 + o, 0.62
    sh.prism([(-e, h - o * k), (0.0, h + rise), (e, h - o * k), (e, h - o * k + t), (0.0, h + rise + t + 0.12), (-e, h - o * k + t)], -d / 2 - 0.8, d / 2 + 0.8, roof, bevel=0.0)
    ob = S._link(bpy.data.objects.new(name, sh.done(name)))
    ob.location = (x, y, 0.0)
    B = Batch(name + "_d")
    B.box((x, y, 0.5), (w + 0.4, d + 0.4, 1.5), P("ac_base", "#d8cbbb"))
    for n in (1, -1):
        win(B, "y", y + n * d / 2, n, x, h - 0.3, 1.9, 2.0, glass, frame)
        for u in (-w * 0.26, w * 0.26):
            win(B, "y", y + n * d / 2, n, x + u, 2.5, 1.8, 2.2, glass, frame)
    fx = x + road * w / 2
    for u in (-d * 0.30, d * 0.30):
        win(B, "x", fx, road, y + u, 2.5, 1.9, 2.2, glass, frame)
    B.box((fx + road * 0.13, y, 2.35), (0.5, 2.0, 4.0), P("ac_door_" + door, door, 0.6))
    B.box((fx + road * 0.09, y, 2.5), (0.36, 2.6, 4.5), frame)
    if chimney:
        B.box((x + w * 0.22, y - d * 0.2, h + rise * 0.75), (1.1, 1.1, 3.0), wall)
        B.box((x + w * 0.22, y - d * 0.2, h + rise * 0.75 + 1.5), (1.5, 1.5, 0.45), frame)
    B.build()


def cloud_mat(name, top, low):
    """구름: 빛나는 재질, 아래를 보는 면만 부드럽게 어두운 색 (안개를 먹지 않음)."""
    old = bpy.data.materials.get(name)
    if old:
        return old
    m = sky_glow(name, top, 0.97)
    nt = m.node_tree
    g, sp, r, mx = (nt.nodes.new(k) for k in ("ShaderNodeNewGeometry", "ShaderNodeSeparateXYZ", "ShaderNodeMapRange", "ShaderNodeMix"))
    r.interpolation_type, mx.data_type = "SMOOTHSTEP", "RGBA"
    r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = -0.75, 0.55
    nt.links.new(g.outputs["Normal"], sp.inputs[0])
    nt.links.new(sp.outputs["Z"], r.inputs["Value"])
    nt.links.new(r.outputs["Result"], mx.inputs[0])
    mx.inputs[6].default_value, mx.inputs[7].default_value = S.hexcol(low), S.hexcol(top)
    em = next(n for n in nt.nodes if n.type in ("EMISSION", "BSDF_PRINCIPLED"))
    nt.links.new(mx.outputs[2], em.inputs["Color" if em.type == "EMISSION" else "Emission Color"])
    return m


def cloud(B, x, y, z, s, m, rng):
    """먼 하늘의 뭉게구름: 아래는 납작하고 위로 몽글몽글."""
    for u, v, q in ((0, 0.30, 1.0), (-1.05, 0.10, 0.74), (1.1, 0.12, 0.78), (-1.95, -0.08, 0.5), (2.0, -0.06, 0.52), (-0.5, 0.72, 0.68), (0.55, 0.62, 0.72)):
        q *= rng.uniform(0.92, 1.08)
        ball(B, (x + u * s, y + rng.uniform(-0.2, 0.2) * s, z + v * s), q * s, q * s * 0.7, q * s * 0.78, m, 32, 18)
    ball(B, (x, y, z - 0.18 * s), 2.3 * s, 0.8 * s, 0.34 * s, m, 36, 14)


def ridge(name, y, h0, amp, seed, m, x0=-700.0, x1=700.0, depth=70.0, back=1.0):
    """겹겹이 선 먼 산줄기 한 장 (부드러운 능선). back=-1 이면 반대쪽(+y) 배경."""
    f = lambda x: h0 + amp * (0.55 * math.sin(x * 0.0135 + seed) + 0.32 * math.sin(x * 0.031 + 2.1 * seed) + 0.13 * math.sin(x * 0.067 + 3.7 * seed))     # noqa: E731
    grid_mesh(name, steps((x0, x1, 7.0)), sorted(y + back * depth * t for t in (0.5, 0.36, 0.22, 0.1, 0.0, -0.12, -0.3, -0.5)),
              lambda x, yy: -16.0 + (f(x) + 16.0) * max(0.0, math.cos((yy - y) / depth * math.pi)) ** 0.9, m)

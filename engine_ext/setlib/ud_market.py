# -*- coding: utf-8 -*-
"""ud_market: 30편 안개 낀 해 질 녘 중고 장터 뒷골목 (engine_ext 2026-12, 전부 직접 모델링, 오리지널, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 앞 무대 [-6..6, -4..16] 평평한 돌바닥 z=0, 비움.
- 뒤 양옆 비스듬한 천막 (6.6,-10.5) (-6.6,-11.5), 그 앞 y -6..-8 에 낡은 물건 더미. 가운데 x -2..2 는 골목 안쪽 아치 (0,-27) 까지 열린 길.
- 물건은 y -4.9 보다 뒤, 양옆 |x| 6.4 바깥에만 있음. 그 바깥은 천막과 물건, 그 뒤로 비뚤비뚤한 낡은 집. 머리 위 등불 줄 (z 8.6 이상).
- 반대쪽(+y): 골목이 이어지고 y 38 에서 집으로 막힘.
룩: ud_market_dusk.
"""
import math
import random

from mathutils import Vector

import ud_kita as K
import sets as S

P = K.P


def floor_mat():
    """큰 판석: 줄마다 어긋난 넓은 돌, 돌마다 색이 조금씩 다름. 줄눈은 굵고 부드러운 색."""
    def mk(nm):
        n = K.Nodes(nm, 0.82, 0.2)
        w = n.math("MULTIPLY", n.math("SUBTRACT", K.noise01(n, 0.35), 0.5), 0.5)
        v = n.math("DIVIDE", n.math("ADD", n.y, w), 2.4)
        row = n.math("FLOOR", v)
        u = n.math("ADD", n.math("DIVIDE", n.math("ADD", n.x, w), 3.2), n.math("MULTIPLY", n.math("FLOORED_MODULO", row, 2.0), 0.5))
        k = n.math("ADD", n.math("MULTIPLY", n.math("FLOOR", u), 2.0), n.math("MULTIPLY", row, 3.0))
        a = n.math("DIVIDE", n.math("FLOORED_MODULO", k, 5.0), 4.0)
        col = n.mix(a, "#8a8096", "#a0949e")
        col = n.mix(n.math("MULTIPLY", K.noise01(n, 0.16), 0.5), col, "#7c7290")
        for q, s in ((u, 3.2), (v, 2.4)):
            f = n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FLOORED_MODULO", q, 1.0), 0.5))
            col = n.mix(n.math("MULTIPLY", K.ramp01(n, f, 0.5 - 0.17 / s, 0.5 - 0.07 / s), 0.5), col, "#655c78")
        return n.done(col)
    return K.cached("ud_flag", mk)


def place(obs, x, y, yaw, s=1.0, z=0.0):
    for o in obs:
        o.location, o.rotation_euler, o.scale = (x, y, z), (0, 0, yaw), (s, s, s)


def tent(name, x, y, yaw, c1, c2, w=7.0, lit=True):
    """줄무늬 천막 (앞 +y). 폭 w, 깊이 4.4, 처마 z 5.6, 등 z 7.2. 판매대와 등불 포함."""
    cloth = [P("cloth_" + c.strip("#"), c, 0.92, 0.05) for c in (c1, c2)]
    n, sub = 7, 6
    V, F, FM = [], [], []
    prof = [(-2.2, 6.9), (-1.6, 7.25), (-0.6, 7.0), (0.6, 6.5), (1.6, 6.0), (2.15, 5.72), (2.28, 5.5)]
    low = [(p[0] - (0.16 if i == 6 else 0.02), p[1] - (0.0 if i == 6 else 0.16)) for i, p in enumerate(prof)]
    for i in range(n * sub + 1):
        u, t = -w / 2 + w * i / (n * sub), (i % sub) / sub
        sag = -0.22 * (1 - (2 * u / w) ** 2)
        hem = 4.95 - 0.34 * abs(math.sin(math.pi * i / sub))
        ring = [(d, z + sag * (0.4 + 0.15 * k)) for k, (d, z) in enumerate(prof)] + [(2.30, hem + sag), (2.14, hem + sag)] + [(d, z + sag * (0.4 + 0.15 * (6 - k))) for k, (d, z) in enumerate(reversed(low))]
        V += [(u, d, z) for d, z in ring]
    m = len(prof) * 2 + 2
    for i in range(n * sub):
        for j in range(m):
            F.append((i * m + j, (i + 1) * m + j, (i + 1) * m + (j + 1) % m, i * m + (j + 1) % m))
            FM.append((i // sub) % 2)
    F += [tuple(range(m)), tuple(reversed(range(n * sub * m, n * sub * m + m)))]
    FM += [0, (n - 1) % 2]
    me = S.bpy.data.meshes.new(name)
    me.from_pydata(V, [], F)
    for c in cloth:
        me.materials.append(c)
    me.polygons.foreach_set("material_index", FM)
    me.update()
    ob = S._link(S.bpy.data.objects.new(name, me))
    obs = K.KC.smooth([ob], 40)
    B = K.SB(name + "_p")
    wd, wd2 = P("post", "#7a5844", 0.85), P("counter", "#93694c", 0.8)
    for sx in (-1, 1):
        for d, h in ((-1.7, 7.0), (1.75, 5.7)):
            K.cyl(B, (sx * (w / 2 - 0.35), d, -0.2), (0, 0, 1), 0.17, h, wd, sides=14)
    obs += B.build()
    sh = K.Shape()                                                                             # 판매대: 상자 + 두꺼운 윗판 + 뒤 가림천
    hw = w / 2 - 0.75
    sh.prism([(-hw, 0.0), (hw, 0.0), (hw, 1.75), (-hw, 1.75)], 0.1, 1.45, wd2, 0.08)
    sh.prism([(-hw - 0.2, 1.68), (hw + 0.2, 1.68), (hw + 0.2, 1.98), (-hw - 0.2, 1.98)], -0.1, 1.68, wd, 0.08)
    sh.prism([(-w / 2 + 0.25, 0.0), (w / 2 - 0.25, 0.0), (w / 2 - 0.25, 6.4), (-w / 2 + 0.25, 6.4)], -2.05, -1.93, P("back", "#5e5070", 0.95, 0.04), 0.03)
    c = S._link(S.bpy.data.objects.new(name + "_c", sh.done(name + "_c")))
    obs.append(c)
    if lit:
        G = K.SB(name + "_l")
        lantern(G, (0.0, 1.0, 4.9), 0.42)
        obs += G.build(shadows=False)
        q = Vector((math.cos(yaw + math.pi / 2), math.sin(yaw + math.pi / 2), 0)) * 1.4
        K.lamp((x + q.x, y + q.y, 4.4), "#ffb468", 260.0, 0.5)
    place(obs, x, y, yaw)


def lantern(B, c, r, col="#ffcc78"):
    """동글 등불: 빛나는 몸 + 위아래 뚜껑."""
    x, y, z = c
    cap = P("lancap", "#6a4a48", 0.7)
    K.ball(B, c, r, r, r * 0.92, K.glow(col, 1.35), 24, 13)
    for s in (1, -1):
        K.loft(B, [K.oval(x, y, z + s * r * q, r * k, r * k, 18) for q, k in ((0.72, 0.5), (0.8, 0.56), (1.02, 0.52), (1.1, 0.3))][::s], cap)


# ------------------------------------------------------------------ 낡은 물건
WOOD = ("#a2744e", "#8a6044", "#b4855a")


def crate(B, x, y, z, s, yaw, k=0):
    """나무 상자: 널 색 몸 + 도톰한 테두리."""
    m, e = P("crate%d" % (k % 3), WOOD[k % 3]), P("crate_e", "#76523c")
    c, q = math.cos(yaw), math.sin(yaw)

    def box(u0, u1, v0, v1, w0, w1, mt):
        vs, fs = B.parts.setdefault(mt, ([], []))
        o = len(vs)
        vs.extend((x + (u * c - v * q) * s, y + (u * q + v * c) * s, z + w * s) for u, v, w in ((u0, v0, w0), (u1, v0, w0), (u1, v1, w0), (u0, v1, w0), (u0, v0, w1), (u1, v0, w1), (u1, v1, w1), (u0, v1, w1)))
        fs.extend(tuple(o + i for i in f) for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)))
    box(-0.5, 0.5, -0.5, 0.5, 0.0, 0.94, m)
    for u in (-0.5, 0.5):
        for v in (-0.5, 0.5):
            box(u - 0.09, u + 0.09, v - 0.09, v + 0.09, -0.01, 1.0, e)
    for w in (0.03, 0.83):
        for t in (-0.5, 0.5):
            box(-0.41, 0.41, t - 0.06, t + 0.06, w, w + 0.14, e)
            box(t - 0.06, t + 0.06, -0.41, 0.41, w, w + 0.14, e)


def barrel(B, x, y, z, s, k=0):
    K.loft(B, [K.oval(x, y, z + h * s, r * s, r * s, 26) for h, r in ((0.0, 0.50), (0.3, 0.60), (0.75, 0.66), (1.2, 0.60), (1.5, 0.50), (1.5, 0.42), (1.42, 0.40))], P("crate%d" % (k % 3), WOOD[k % 3]))
    for h, r in ((0.24, 0.62), (1.18, 0.64)):
        K.loft(B, [K.oval(x, y, z + (h + d) * s, q * s, q * s, 26) for d, q in ((0.0, r - 0.04), (0.02, r + 0.02), (0.14, r + 0.02), (0.16, r - 0.04))], P("band", "#5c6078", 0.5, 0.35))


def pot(B, x, y, z, s, col, tall=1.0):
    K.loft(B, [K.oval(x, y, z + h * s * tall, r * s, r * s, 28) for h, r in ((0.0, 0.32), (0.1, 0.42), (0.45, 0.62), (0.8, 0.55), (1.05, 0.30), (1.2, 0.28), (1.3, 0.40), (1.36, 0.38), (1.34, 0.28), (1.1, 0.2))], P("pot_" + col.strip("#"), col, 0.45, 0.35))


def trunk(B, x, y, z, s, yaw, col):
    """여행 가방: 둥근 몸, 띠 둘, 손잡이."""
    d, w = Vector((math.cos(yaw), math.sin(yaw), 0)), Vector((-math.sin(yaw), math.cos(yaw), 0))
    o = Vector((x, y, z))

    def slab(u0, u1, g, m):
        rings = []
        for u in (u0, u0 + 0.05, u1 - 0.05, u1):
            e = g - (0.05 if u in (u0, u1) else 0)
            rings.append([tuple(o + d * (u * s) + w * ((0.36 + e) * s * math.copysign(abs(math.cos(a)) ** 0.35, math.cos(a))) + Vector((0, 0, (0.5 + (0.5 + e) * math.copysign(abs(math.sin(a)) ** 0.35, math.sin(a))) * s))) for a in (K.TAU * (j + 0.5) / 28 for j in range(28))])
        K.loft(B, rings, m)
    slab(-0.75, 0.75, 0.0, P("bag_" + col.strip("#"), col, 0.7))
    for u in (-0.42, 0.30):
        slab(u, u + 0.14, 0.05, P("strap", "#e2b878", 0.6))
    K.hoop(B, tuple(o + Vector((0, 0, 1.02 * s))), tuple(w), 0.17 * s, 0.05 * s, P("strap", "#e2b878", 0.6), 20, 8)


def globe(B, x, y, z, s):
    wd = P("crate1", WOOD[1])
    K.loft(B, [K.oval(x, y, z + h * s, r * s, r * s, 22) for h, r in ((0, 0.42), (0.1, 0.42), (0.16, 0.14), (0.4, 0.09))], wd)
    K.ball(B, (x, y, z + 0.92 * s), 0.52 * s, 0.52 * s, 0.52 * s, P("globe", "#5aa8c0", 0.4, 0.35), 28, 15)
    K.hoop(B, (x, y, z + 0.92 * s), (0.25, 1, 0.1), 0.62 * s, 0.05 * s, P("brass", "#d8a850", 0.35, 0.45), 32, 8)


def clock(B, x, y, z, s, yaw):
    """키 큰 괘종시계 (숫자 없음)."""
    d, f = Vector((math.cos(yaw), math.sin(yaw), 0)), Vector((-math.sin(yaw), math.cos(yaw), 0))
    wd, wl, o = P("crate1", WOOD[1]), P("clockl", "#b88a5c"), Vector((x, y, z))
    for h0, h1, w, t, m in ((0.0, 0.6, 0.62, 0.42, wd), (0.55, 2.7, 0.46, 0.32, wl), (2.65, 3.9, 0.66, 0.42, wd)):
        K.loft(B, [[tuple(o + d * (w * e * s * cx) + f * (t * e * s * cy) + Vector((0, 0, h * s))) for cx, cy in ((1, 1), (-1, 1), (-1, -1), (1, -1))] for h, e in ((h0, 1.0), (h1, 1.0))], m)
    K.loft(B, [[tuple(o + d * (0.8 * e * s * cx) + f * (0.52 * e * s * cy) + Vector((0, 0, h * s))) for cx, cy in ((1, 1), (-1, 1), (-1, -1), (1, -1))] for h, e in ((3.88, 1.0), (4.08, 1.0), (4.5, 0.3))], wl)
    c = o + Vector((0, 0, 3.28 * s))
    K.disc(B, tuple(c + f * 0.36 * s), tuple(f), 0.48 * s, 0.16 * s, P("face", "#f6ecd4", 0.6))
    K.hoop(B, tuple(c + f * 0.5 * s), tuple(f), 0.5 * s, 0.07 * s, P("brass", "#d8a850", 0.35, 0.45), 30, 8)
    for a, L in ((0.5, 0.3), (-1.2, 0.22)):
        e = d * math.sin(a) + Vector((0, 0, math.cos(a)))
        K.cyl(B, tuple(c + f * 0.58 * s), tuple(e), 0.045 * s, L * s, P("hand", "#4a3a40", 0.6), sides=8)


def wheel(B, x, y, z, s, n):
    """기대어 놓은 수레바퀴."""
    wd = P("crate0", WOOD[0])
    c, n = Vector((x, y, z + 0.98 * s)), Vector(n).normalized()
    K.hoop(B, tuple(c), tuple(n), 0.86 * s, 0.12 * s, wd, 40, 10)
    K.disc(B, tuple(c - n * 0.14 * s), tuple(n), 0.2 * s, 0.28 * s, P("crate1", WOOD[1]))
    u = Vector((0, 0, 1)).cross(n).normalized()
    v = n.cross(u)
    for k in range(4):
        a = math.pi * k / 4 + 0.2
        d = u * math.cos(a) + v * math.sin(a)
        K.cyl(B, tuple(c - d * 0.8 * s + n * (0.004 * k)), tuple(d), 0.065 * s, 1.6 * s, wd, sides=10)


def carpet(B, x, y, z, L, r, d, col, col2):
    """말아 둔 양탄자: 굵은 띠 무늬."""
    d = Vector(d).normalized()
    for t0, t1, c, q in ((0.0, 0.16, col2, 1.12), (0.15, 0.85, col, 1.0), (0.84, 1.0, col2, 1.12)):
        K.cyl(B, tuple(Vector((x, y, z)) + d * (L * t0)), tuple(d), r * q, L * (t1 - t0), P("rug_" + c.strip("#"), c, 0.95), sides=24)


def teapot(B, x, y, z, s, col):
    m = P("pot_" + col.strip("#"), col, 0.45, 0.35)
    K.ball(B, (x, y, z + 0.42 * s), 0.5 * s, 0.5 * s, 0.42 * s, m, 24, 13)
    K.ball(B, (x, y, z + 0.88 * s), 0.12 * s, 0.12 * s, 0.12 * s, m, 14, 8)
    K.cyl(B, (x + 0.38 * s, y, z + 0.35 * s), (0.8, 0, 0.75), 0.11 * s, 0.5 * s, m, sides=12, r1=0.07 * s)
    K.hoop(B, (x - 0.48 * s, y, z + 0.48 * s), (0, 1, 0), 0.22 * s, 0.06 * s, m, 20, 8)


def pile(B, x, y, seed, s=1.0):
    """물건 더미 (폭 약 3.4)."""
    r = random.Random(seed)
    crate(B, x - 0.8 * s, y, 0, 1.5 * s, 0.2, seed)
    crate(B, x + 0.95 * s, y - 0.2, 0, 1.2 * s, -0.25, seed + 1)
    if seed % 2:
        trunk(B, x - 0.75 * s, y, 1.5 * s, 1.0 * s, 0.1, r.choice(("#5a86a8", "#a8604e", "#6e8c5c")))
        teapot(B, x + 0.95 * s, y - 0.2, 1.2 * s, 1.0 * s, "#d8a04c")
    else:
        globe(B, x - 0.8 * s, y, 1.5 * s, 1.1 * s)
        pot(B, x + 0.95 * s, y - 0.2, 1.2 * s, 0.9 * s, "#6a9cb0")
    pot(B, x + 0.2 * s, y + 1.05 * s, 0, 0.9 * s, r.choice(("#b8684a", "#7a9a6c", "#c89a54")))


# ------------------------------------------------------------------ 낡은 집
def oldhouse(name, x, y, yaw, w, h, rise, wall, roof, seed, lit=0.5, d=6.0):
    """비뚤비뚤한 뾰족집 (앞 +y): 둥근 모서리 벽, 도톰한 지붕, 큰 둥근머리 창."""
    r = random.Random(seed)
    sh, k = K.Shape(), r.uniform(-0.5, 0.5)
    W, R, T = P("ow_" + wall.strip("#"), wall, 0.95, 0.05), P("or_" + roof.strip("#"), roof, 0.9, 0.08), P("otrim", "#6a5266", 0.85)
    sh.prism([(-w / 2, -0.4), (w / 2, -0.4), (w / 2 + 0.25, h), (k, h + rise), (-w / 2 - 0.25, h)], -d / 2, d / 2, W, 0.12)
    q = rise / (w / 2 + 0.25)
    e = w / 2 + 1.1
    sh.prism([(-e, h - 0.85 * q), (k, h + rise), (e, h - 0.85 * q), (e + 0.1, h - 0.85 * q + 0.75), (k, h + rise + 0.95), (-e - 0.1, h - 0.85 * q + 0.75)], -d / 2 - 0.7, d / 2 + 0.7, R, 0.14)
    sh.prism([(-w / 2 - 0.15, h * 0.42), (w / 2 + 0.15, h * 0.42), (w / 2 + 0.15, h * 0.42 + 0.5), (-w / 2 - 0.15, h * 0.42 + 0.5)], -d / 2 - 0.2, d / 2 + 0.28, T, 0.08)
    arch = lambda c, z, a, b: [(c + a, z)] + [(c + a * math.cos(t), z + b - a + a * math.sin(t)) for t in (math.pi * i / 12 for i in range(13))] + [(c - a, z)]      # noqa: E731
    rows = [h * 0.42 + 1.6] + ([h * 0.42 + 5.4] if h > 13 else [])
    for z in rows + [h * 0.1]:
        for c in ((-w * 0.25, w * 0.25) if w > 6.5 else (0.0,)):
            g = K.glow("#ffc070", 1.1) if r.random() < lit else P("oglass", "#544a70", 0.5, 0.2)
            sh.prism(arch(c, z - 0.25, 1.15, 2.85), d / 2 - 0.3, d / 2 + 0.22, T, 0.07)
            sh.prism(arch(c, z, 0.85, 2.35), d / 2 - 0.2, d / 2 + 0.34, g, 0.03)
            sh.prism([(c - 1.35, z - 0.55), (c + 1.35, z - 0.55), (c + 1.35, z - 0.18), (c - 1.35, z - 0.18)], d / 2 - 0.2, d / 2 + 0.62, T, 0.07)
    ob = S._link(S.bpy.data.objects.new(name, sh.done(name)))
    ob.location, ob.rotation_euler = (x, y, 0), (0, 0, yaw)


def archway(x, y):
    """골목 끝 돌 아치."""
    sh, st = K.Shape(), P("arch", "#8c7c98", 0.95, 0.06)
    a = 3.0
    pts = [(5.4, -0.3), (5.4, 11.0), (4.4, 12.4), (0.0, 13.4), (-4.4, 12.4), (-5.4, 11.0), (-5.4, -0.3), (-a, -0.3)]
    pts += [(-a * math.cos(t), 5.2 + a * math.sin(t)) for t in (math.pi * i / 18 for i in range(19))] + [(a, -0.3)]
    sh.prism(pts, -1.3, 1.3, st, 0.0)
    n, tr = 11, P("arch2", "#a896ac", 0.95, 0.06)
    for i in range(n):                                                                         # 아치돌
        t0, t1 = math.pi * (i + 0.06) / n, math.pi * (i + 0.94) / n
        sh.prism([(r * math.cos(t), 5.2 + r * math.sin(t)) for r, t in ((a - 0.12, t0), (a + 1.05, t0), (a + 1.05, t1), (a - 0.12, t1))], -1.5, 1.5, tr, 0.08)
    ob = S._link(S.bpy.data.objects.new("ud_arch", sh.done("ud_arch")))
    ob.location = (x, y, 0)


def string(B, G, p0, p1, sag, n, cols):
    """처마 사이 등불 줄."""
    pts = [(p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t, p0[2] + (p1[2] - p0[2]) * t - sag * 4 * t * (1 - t)) for t in (i / 24 for i in range(25))]
    K.rope(B, pts, 0.075, P("rope", "#5a4450", 0.9))
    for i in range(n):
        t = (i + 0.5) / n
        q = [p0[j] + (p1[j] - p0[j]) * t for j in range(3)]
        q[2] -= sag * 4 * t * (1 - t)
        lantern(G, (q[0], q[1], q[2] - 0.52), 0.42, cols[i % len(cols)])


def build(rng, lk):
    rng = random.Random(3002)
    K.grid_mesh("ud_ground", [-60, -20, 0, 20, 60], [-60, -20, 0, 20, 70], lambda x, y: 0.0, floor_mat())
    A, C = "#f0e2c8", (("#c8584a", "#f0e2c8"), ("#4a8c94", "#f0e2c8"), ("#d89c48", "#8c5a7c"), ("#7a68a8", "#e8d8c4"), ("#5c8c64", "#f0e2c8"), ("#b8705c", "#e8c888"))
    # ---------------- 천막: 뒤 둘은 비스듬히, 양옆 줄지어
    tents = [(6.7, -10.6, -0.35, 0), (-6.7, -11.4, 0.35, 1), (11.2, -2.6, math.pi / 2, 2), (-11.2, -3.2, -math.pi / 2, 3), (11.4, 6.4, math.pi / 2, 1), (-11.4, 6.0, -math.pi / 2, 4), (11.3, 15.6, math.pi / 2, 5), (-11.3, 15.4, -math.pi / 2, 0),
             (8.6, 26.0, math.pi - 0.45, 3), (-8.6, 26.6, math.pi + 0.45, 2)]
    for i, (x, y, a, c) in enumerate(tents):
        tent("ud_tent%d" % i, x, y, a, *C[c])
        G = K.SB("ud_goods%d" % i)                                                             # 판매대 위 물건
        for j in range(4):
            u = -1.95 + 1.3 * j + rng.uniform(-0.12, 0.12)
            k = (i + j * 2 + j // 2) % 5
            if k == 0:
                teapot(G, u, 0.75, 1.98, 0.85, ("#d8a04c", "#7aa8b8")[j % 2])
            elif k == 1:
                pot(G, u, 0.75, 1.98, 0.72, ("#b8684a", "#6a9cb0", "#c8a058")[(i + j) % 3], 1.15)
            elif k == 2:
                globe(G, u, 0.75, 1.98, 0.85)
            elif k == 3:
                trunk(G, u, 0.75, 1.98, 0.72, 0.0, ("#5a86a8", "#a8604e")[i % 2])
            else:
                crate(G, u, 0.75, 1.98, 0.85, 0.15, i + j)
        place(G.build(), x, y, a)
    # ---------------- 물건 더미
    B = K.SB("ud_junk")
    for x, y, q, s in ((3.9, -6.9, 1, 1.0), (-4.2, -7.4, 2, 1.05), (8.4, -5.9, 4, 1.05), (-8.2, -7.0, 3, 1.05), (7.9, 1.6, 3, 1.0), (-8.0, 1.4, 6, 1.0), (8.0, 10.9, 6, 1.0), (-8.1, 10.7, 5, 1.0), (7.6, 21.0, 1, 1.05), (-7.5, 21.2, 4, 1.05), (3.6, 31.5, 2, 1.1), (-4.0, 32.0, 7, 1.1)):
        pile(B, x, y, q, s)
    for x, y, s, k in ((5.95, -5.6, 0.95, 0), (-6.6, -5.6, 0.95, 2), (9.0, 3.6, 1.2, 1), (-9.0, 3.4, 1.2, 0), (7.6, 13.4, 1.15, 2), (-7.7, 13.4, 1.2, 1), (2.6, -17.0, 1.2, 0), (-2.9, -19.0, 1.3, 1), (5.6, 23.4, 1.2, 0), (-5.2, 24.0, 1.2, 2)):
        barrel(B, x, y, 0, s, k)
    B.build()
    B = K.SB("ud_junk2")
    wheel(B, 2.0, -8.05, 0, 1.1, (-0.1, 1, 0.22))
    wheel(B, -7.6, 8.4, 0, 1.1, (1, 0.2, 0.2))
    for x, y, z, L, r, d, c in ((-2.35, -8.2, 0.0, 3.5, 0.36, (-0.12, -0.10, 1), ("#a8506a", "#e8c888")), (-2.0, -7.5, 0.0, 2.9, 0.32, (0.10, -0.14, 1), ("#4a8c94", "#f0e2c8")), (7.5, 4.2, 0.36, 3.4, 0.36, (0.1, 1, 0), ("#7a68a8", "#e8d8c4")), (-7.6, 17.6, 0.36, 3.4, 0.36, (0.1, 1, 0), ("#a8506a", "#e8c888")), (2.0, 33.0, 0.0, 3.4, 0.38, (0.1, 0.1, 1), ("#4a8c94", "#f0e2c8"))):
        carpet(B, x, y, z, L, r, d, *c)
    B.build()
    B = K.Batch("ud_clocks")
    clock(B, 2.9, -9.7, 0, 1.0, -0.1)
    clock(B, -10.3, 1.4, 0, 1.1, -1.4)
    clock(B, 10.3, 11.0, 0, 1.1, 1.5)
    clock(B, -7.2, 30.6, 0, 1.1, 2.9)
    K.KC.smooth(B.build(), 40)
    # ---------------- 낡은 집들, 아치
    hs = [(9.5, -25.0, 0.0, 9.0, 13.5, 5.6, "#a88a98", "#5c5478"), (-9.6, -25.4, 0.0, 9.4, 11.8, 6.4, "#b09488", "#6c4c68"), (2.8, -37.5, 0.0, 9.6, 18.5, 6.6, "#9a88a8", "#584a70"), (-6.6, -38.5, 0.0, 9.0, 15.0, 6.2, "#a88c90", "#64507a"), (13.0, -39.0, 0.0, 9.0, 16.5, 6.0, "#9c8a9c", "#5a4a6a")]
    for s in (1, -1):
        for i, y in enumerate((-16.4, -7.0, 2.6, 12.2, 21.8, 31.4)):
            hs.append((s * (18.2 + 0.5 * (i % 2)), y, s * math.pi / 2, 9.0, 11.5 + 2.2 * ((i * 2 + (s > 0)) % 3), 5.4, ("#a88a98", "#b09488", "#9a88a8")[(i + (s > 0)) % 3], ("#5c5478", "#6c4c68", "#4e5a78")[(i * 2 + (s > 0)) % 3]))
    hs += [(-9.5, 42.0, math.pi, 9.4, 13.5, 6.0, "#a88a98", "#5c5478"), (0.4, 43.5, math.pi, 9.6, 16.5, 6.4, "#b09488", "#6c4c68"), (10.0, 42.0, math.pi, 9.0, 12.0, 5.8, "#9a88a8", "#4e5a78")]
    for i, h in enumerate(hs):
        oldhouse("ud_old%d" % i, *h, seed=40 + i)
    archway(0.0, -25.0)
    # ---------------- 등불 줄
    B, G = K.SB("ud_ropes"), K.SB("ud_lans")
    cols = ("#ffcc78", "#ffb46c", "#ffe09c")
    for p0, p1, sag, n in (((9.6, -12.4, 11.0), (-9.6, -11.4, 11.6), 1.5, 7), ((9.8, -19.4, 12.4), (-9.6, -20.4, 11.6), 1.6, 7), ((14.4, -3.4, 13.2), (-14.4, -5.4, 12.6), 1.6, 9), ((14.4, 8.0, 13.4), (-14.4, 6.6, 13.6), 1.5, 9), ((14.4, 19.0, 12.6), (-14.4, 20.4, 13.0), 1.6, 9), ((14.4, 29.0, 12.4), (-14.4, 28.0, 12.0), 1.6, 8)):
        string(B, G, p0, p1, sag, n, cols)
    lantern(G, (0.0, -23.2, 9.1), 0.6)
    B.build()
    G.build(shadows=False)
    for x, y, z, c, e in ((0.0, -20.0, 6.0, "#ffb878", 700.0), (0.0, -7.0, 10.0, "#ffc48c", 420.0), (0.0, 9.0, 11.5, "#ffd0a0", 420.0), (0.0, 24.0, 10.0, "#ffb878", 420.0)):
        K.lamp((x, y, z), c, e, 1.5)
    K.front_fill("#ffe4d8", 0.55)
    b = S.sun(0.7, 24.0, 180.0, "#c8a8e0", 20.0, False)
    b.name, b.data.specular_factor = "ud_back", 0.0

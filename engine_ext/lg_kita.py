# -*- coding: utf-8 -*-
"""35편 "접속을 끊을 수 없는 게임" 세트A 공용 부품 + 룩 (engine_ext, 2026-12). 전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음).

완전 오리지널. 실제 상표·게임·애니의 디자인을 따르지 않음. 글씨·로고 없음. 29편 엔진(yg_kita, yg_kitb) 위에 얹음.
render/ 에 복사해서 setlib/lg_room.py 가 import 한다. import 되면 LOOKS 에 룩을 등록한다.

룩: lg_room_night(기본) lg_room_red(빨간 경보) lg_room_off(도시 불 꺼짐) lg_room_real(진짜 집의 아침)
반투명 재질·가는 선·작은 점 없음. 바닥 무늬와 깔개는 재질 안의 색만.
"""
import math

import bpy
from mathutils import Vector

import sets as S
import yg_kita as Y
import yg_kitb as YB
import dr_kita as D
M, Batch = Y.M, Y.Batch
glow, ball, cyl, loft, oval, SB, Nodes = Y.glow, Y.ball, Y.cyl, Y.loft, Y.oval, Y.SB, Y.Nodes
Shape, ss, drive, grid_mesh, steps, front_fill, cached, cut = Y.Shape, Y.ss, Y.drive, Y.grid_mesh, Y.steps, Y.front_fill, Y.cached, D.cut
ramp01, sky_glow, cloud_mat, cloud, ridge, heaven, noise01, KC = Y.ramp01, Y.sky_glow, Y.cloud_mat, Y.cloud, Y.ridge, YB.heaven, Y.U.noise01, Y.K
_DOF = ((18.0, 0.0), (10.0, 2.5), (5.5, 5.0))
_NOSUN = dict(energy=0.0, elev=60.0, az=-30.0, color="#ffffff", angle=1.0, shadow=False)
TAU = 2 * math.pi

S.LOOKS["lg_room_night"] = dict(
    exposure=0.18, sat=1.06, contrast=0.05, lift=(0.004, 0.002, 0.012),
    bloom=0.30, bloom_threshold=0.95, bloom_size=0.5, haze=None, dof=_DOF, sun=dict(_NOSUN),
    ambient=dict(color="#aca4dc", strength=0.80), room="night", no_stars=True,
    sky=[(-0.2, "#5a3c98"), (0.0, "#6a3e9c"), (0.12, "#42328a"), (0.4, "#221f62"), (1.0, "#12143e")],
    clouds=[(0.55, "#4a3a90"), (0.8, "#7450a8")])
S.LOOKS["lg_room_red"] = dict(
    exposure=0.16, sat=1.05, contrast=0.06, lift=(0.010, 0.0, 0.004),
    bloom=0.32, bloom_threshold=0.95, bloom_size=0.5, haze=None, dof=_DOF, sun=dict(_NOSUN),
    ambient=dict(color="#c08ea4", strength=0.58), room="red", no_stars=True,
    sky=[(-0.2, "#8c2440"), (0.0, "#982844"), (0.12, "#661c40"), (0.4, "#341434"), (1.0, "#1a0c24")],
    clouds=[(0.55, "#6c2040"), (0.8, "#a03450")])
S.LOOKS["lg_room_off"] = dict(
    exposure=0.26, sat=1.04, contrast=0.05, lift=(0.004, 0.004, 0.014),
    bloom=0.28, bloom_threshold=0.95, bloom_size=0.5, haze=None, dof=_DOF,
    sun=dict(energy=1.1, elev=32.0, az=80.0, color="#b8ccff", angle=6.0),
    ambient=dict(color="#7888c4", strength=0.56), room="off", night=True, no_stars=True,
    sky=[(-0.2, "#34489a"), (0.0, "#2e4292"), (0.12, "#22327a"), (0.4, "#161f58"), (1.0, "#0c1236")],
    clouds=[(0.55, "#24347c"), (0.8, "#34489a")])
S.LOOKS["lg_room_real"] = dict(
    exposure=0.04, sat=1.07, contrast=0.04, lift=(0.006, 0.004, 0.0),
    bloom=0.26, bloom_threshold=0.95, bloom_size=0.5, haze=None, dof=_DOF,
    sun=dict(energy=1.9, elev=30.0, az=78.0, color="#ffe6b8", angle=3.0),
    ambient=dict(color="#dcdcec", strength=0.70), room="real",
    sky=[(-0.2, "#dff0f2"), (0.0, "#fbf0d8"), (0.10, "#cfeaf4"), (0.35, "#8fd0f4"), (1.0, "#56a8ea")],
    clouds=[(0.55, "#eef4f6"), (0.8, "#ffffff")])


def P(name, color, rough=0.85, spec=0.12):
    return M("lg_" + name, color, rough, spec=spec)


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


def link(sh, name, x=0.0, y=0.0, yaw=0.0, z=0.0):
    ob = S._link(bpy.data.objects.new(name, sh.done(name)))
    ob.location, ob.rotation_euler = (x, y, z), (0, 0, yaw)
    return ob


def box(sh, x0, x1, y0, y1, z0, z1, m, w=0.06):
    """모서리를 둥글린 상자."""
    sh.prism([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], y0, y1, m, w)


def rrect(cx, cz, a, b, r=0.3, k=5):
    """모서리가 둥근 네모 윤곽 (x, z), 반시계."""
    p = []
    for sx, sz, t0 in ((1, 1, 0.0), (-1, 1, 0.5), (-1, -1, 1.0), (1, -1, 1.5)):
        for i in range(k + 1):
            t = math.pi * (t0 + 0.5 * i / k)
            p.append((cx + sx * (a - r) + r * math.cos(t), cz + sz * (b - r) + r * math.sin(t)))
    return p


def star(cx, cz, R, r=0.5, rot=0.0):
    """통통한 별 윤곽 (x, z), 반시계."""
    return [(cx + (R if i % 2 == 0 else R * r) * math.cos(math.pi / 2 + rot + math.pi * i / 5), cz + (R if i % 2 == 0 else R * r) * math.sin(math.pi / 2 + rot + math.pi * i / 5)) for i in range(10)]


def tube(B, pts, r, m, k=12, closed=False):
    """굵은 네온 관 (점들을 잇는 둥근 막대, 이음매는 공)."""
    q = list(pts) + ([pts[0]] if closed else [])
    for a, b in zip(q, q[1:]):
        d = Vector(b) - Vector(a)
        cyl(B, a, tuple(d), r, d.length, m, sides=k)
    for p in (pts if closed else q):
        ball(B, p, r, r, r, m, k, 8)


def floor_mat(name, cols, seam, rings, c):
    """넓은 널 + 둥근 깔개를 재질 안의 색으로."""
    def mk(nm):
        n = Nodes(nm, 0.62, 0.25)
        q = n.math("DIVIDE", n.x, 1.7)
        i = n.math("FLOOR", q)
        col = n.mix(n.math("DIVIDE", n.math("FLOORED_MODULO", n.math("MULTIPLY", i, 2.0), 5.0), 4.0), cols[0], cols[1])
        f = n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FLOORED_MODULO", q, 1.0), 0.5))
        col = n.mix(n.math("MULTIPLY", ramp01(n, f, 0.5 - 0.09 / 1.7, 0.5 - 0.03 / 1.7), 0.7), col, seam)
        dx, dy = n.math("SUBTRACT", n.x, c[0]), n.math("SUBTRACT", n.y, c[1])
        r = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", dx, dx), n.math("MULTIPLY", dy, dy)))
        for R, k in rings:
            col = n.mix(ramp01(n, r, R + 0.04, R - 0.04), col, k)
        return n.done(col)
    return cached(name, mk)

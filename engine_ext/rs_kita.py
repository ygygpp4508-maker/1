# -*- coding: utf-8 -*-
"""35편 "인간은 나 하나뿐인 로봇 학교" 세트A 공용 부품 + 룩 (engine_ext, 2026-12). 전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음).

완전 오리지널. 실제 상표·게임·애니의 디자인을 따르지 않음. 글씨·로고 없음. 29편 엔진(yg_kita, yg_kitb) 위에 얹음.
render/ 에 복사해서 setlib/rs_gate.py, rs_home.py 가 import 한다. import 되면 LOOKS 에 룩을 등록한다.

룩: rs_gate_eve(초저녁 네온) rs_gate_day(맑은 아침, 깃발과 풍선) rs_home_eve(은찬의 방)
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
capsule = D.capsule
_DOF = ((18.0, 0.0), (10.0, 2.5), (5.5, 5.0))
_NOSUN = dict(energy=0.0, elev=60.0, az=-30.0, color="#ffffff", angle=1.0, shadow=False)
TAU = 2 * math.pi

S.LOOKS["rs_gate_eve"] = dict(
    exposure=0.10, sat=1.07, contrast=0.05, lift=(0.006, 0.002, 0.010),
    bloom=0.28, bloom_threshold=0.95, bloom_size=0.5, haze=None, dof=_DOF,
    sun=dict(energy=1.5, elev=34.0, az=28.0, color="#ffd2a4", angle=5.0),
    ambient=dict(color="#a8a4e0", strength=0.72), room="eve", no_stars=True,
    sky=[(-0.2, "#ffb48c"), (0.0, "#ff9c98"), (0.10, "#c874b4"), (0.28, "#6a54b0"), (0.6, "#383a92"), (1.0, "#262a74")],
    clouds=[(0.5, "#c878b0"), (0.75, "#ffb0a0")])
S.LOOKS["rs_gate_day"] = dict(
    exposure=0.02, sat=1.08, contrast=0.05, lift=(0.004, 0.002, 0.0),
    bloom=0.22, bloom_threshold=0.98, bloom_size=0.5, haze=None, dof=_DOF,
    sun=dict(energy=2.5, elev=46.0, az=32.0, color="#fff0d0", angle=3.0),
    ambient=dict(color="#cfdcf2", strength=0.68), room="day",
    sky=[(-0.2, "#e6f6fa"), (0.0, "#d8f2fa"), (0.12, "#a4def8"), (0.35, "#64bcf2"), (1.0, "#3f94e4")],
    clouds=[(0.5, "#eaf4fa"), (0.75, "#ffffff")])
S.LOOKS["rs_home_eve"] = dict(
    exposure=0.12, sat=1.06, contrast=0.05, lift=(0.008, 0.003, 0.006),
    bloom=0.28, bloom_threshold=0.95, bloom_size=0.5, haze=None, dof=_DOF, sun=dict(_NOSUN),
    ambient=dict(color="#d4c0cc", strength=0.70), room="home", no_stars=True,
    sky=[(-0.2, "#ffb08c"), (0.0, "#f49098"), (0.10, "#b468b0"), (0.28, "#5c4ca4"), (0.6, "#343688"), (1.0, "#24286c")],
    clouds=[(0.5, "#b46cac"), (0.75, "#f0a0a0")])


def P(name, color, rough=0.85, spec=0.12):
    return M("rs_" + name, color, rough, spec=spec)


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


def neon(c, mode, e=1.15):
    """네온 불빛 (낮에는 같은 색의 밝은 판)."""
    return P("dayneon" + c[1:], c, 0.5, 0.2) if mode == "day" else glow(c, e)


def put(obs, x, y, z=0.0, yaw=0.0, s=1.0, shadow=True):
    """만든 물체들을 한 번에 옮기고 돌리고 키움."""
    for o in obs if isinstance(obs, (list, tuple)) else [obs]:
        o.location, o.rotation_euler, o.scale = (x, y, z), (0, 0, yaw), (s, s, s)
        o.visible_shadow = shadow
    return obs


def sbuild(B):
    r = B.build()
    return list(r) if isinstance(r, (list, tuple)) else [r]


def circle(cx, cz, r, k=36, a0=0.0, a1=TAU):
    n = k if a1 - a0 >= TAU - 1e-6 else k + 1
    return [(cx + r * math.cos(a0 + (a1 - a0) * i / k), cz + r * math.sin(a0 + (a1 - a0) * i / k)) for i in range(n)]


def smile(cx, cz, R, r, a=1.0, k=20):
    """웃는 입 모양 (굵은 활)."""
    out = [(cx + R * math.cos(t), cz + R * math.sin(t)) for t in (-math.pi / 2 - a + 2 * a * i / k for i in range(k + 1))]
    inn = [(cx + (R - r) * math.cos(t), cz + (R - r) * math.sin(t)) for t in (-math.pi / 2 + a - 2 * a * i / k for i in range(k + 1))]
    return out + inn


def tower(name, w, h, kind, mode, rng, base=-0.5):
    """네온 건물 (앞면이 +y, 바닥 가운데가 원점). 큰 창과 굵은 띠만."""
    sh, G, day = Shape(), Shape(), mode == "day"
    pal = ("#8fb4e8", "#a8a0e4", "#7cc8d4", "#f0b8a0") if day else ("#4c4a9c", "#5a4aa4", "#3c5c9c", "#6a4c98")
    neo = ("#38e0e0", "#ff7ac8", "#ffd060", "#8c8cff", "#6fe3c4")
    b, c, c2 = P("tw%s%d" % (mode, kind % 4), pal[kind % 4], 0.85, 0.08), neo[kind % 5], neo[(kind + 2) % 5]
    d = w * 0.8
    sh.prism([(-w, base), (w, base), (w, h - 0.5 * w)] + [(w * math.cos(t), h - 0.5 * w + 0.5 * w * math.sin(t)) for t in (math.pi * i / 12 for i in range(1, 12))] + [(-w, h - 0.5 * w)] if kind % 3 == 0 else rrect(0.0, (h + base) / 2, w, (h - base) / 2, 0.22 * w), -2 * d, 0.0, b, 0.2)
    warm = "#ffe2a0"
    if kind % 3 == 0:
        for j in range(3):
            for s in (-1, 1):
                G.prism(rrect(s * 0.44 * w, h - (0.85 + 0.8 * j) * w, 0.28 * w, 0.27 * w, 0.09 * w), -0.3, 0.25, neon(warm if (j + (s > 0)) % 3 else c, mode, 0.95), 0.0)
    elif kind % 3 == 1:
        for j in range(4):
            box(G, -0.7 * w, 0.7 * w, -0.3, 0.25, h - (0.62 + 0.72 * j) * w, h - (0.36 + 0.72 * j) * w, neon((c, warm)[j % 2], mode, 0.95), 0.0)
    else:
        for s in (-1, 1):
            box(G, s * 0.7 * w - 0.1 * w, s * 0.7 * w + 0.1 * w, -0.3, 0.25, h - 3.2 * w, h - 0.4 * w, neon(c, mode, 1.0), 0.0)
        G.prism(circle(0.0, h - 0.95 * w, 0.36 * w, 28), -0.3, 0.3, neon(c2, mode, 1.0), 0.0)
        G.prism(rrect(0.0, h - 2.05 * w, 0.4 * w, 0.4 * w, 0.1 * w), -0.3, 0.25, neon(warm, mode, 0.95), 0.0)
    return [link(sh, name), link(G, name + "n")]


def school(name, mode):
    """로봇 얼굴 모양 학교 (앞면 y=0, 바닥 z=0, 폭 24, 머리 z 8.4..21)."""
    sh, G, B, day = Shape(), Shape(), SB(name + "r"), mode == "day"
    wall, wing, trim, dark = P("sc1" + mode, "#f4ecdc" if day else "#c8c4ee", 0.85, 0.06), P("sc2" + mode, "#8fd8cc" if day else "#6a78c4", 0.85, 0.06), P("sc3" + mode, "#ff9a3c" if day else "#e88a54", 0.7, 0.1), P("sc4", "#262c58", 0.5, 0.2)
    warm = neon("#ffe08c", mode, 1.0)
    for s in (-1, 1):                                                                                 # 양옆 낮은 건물
        a, b = sorted((s * 6.2, s * 13.0))
        box(sh, a, b, -7.0, -1.0, -0.5, 8.0, wing, 0.3)
        box(sh, a - 0.3, b + 0.3, -7.3, -0.6, 7.7, 8.7, trim, 0.2)
        for x in (8.2, 11.2):
            G.prism(rrect(s * x, 4.6, 1.05, 1.5, 0.4), -1.3, -0.75, warm, 0.0)
    box(sh, -6.4, 6.4, -7.5, 0.0, -0.5, 8.4, wall, 0.3)                                                # 몸통과 문
    sh.ring(rrect(0.0, 2.9, 2.5, 3.0, 0.9), rrect(0.0, 2.85, 1.9, 2.5, 0.6), -0.3, 0.35, trim, 0.06)
    G.prism(rrect(0.0, 2.7, 1.95, 2.6, 0.6), -0.3, 0.12, warm, 0.0)
    box(sh, -0.14, 0.14, -0.1, 0.24, 0.0, 5.3, trim, 0.03)
    for s in (-1, 1):
        G.prism(circle(s * 4.4, 4.2, 0.95, 28), -0.3, 0.2, warm, 0.0)
    sh.prism(rrect(0.0, 14.7, 9.0, 6.2, 2.4, 8), -7.0, 0.9, wall, 0.35)                                   # 머리
    sh.prism(rrect(0.0, 14.8, 7.4, 4.7, 1.6, 8), 0.5, 1.2, dark, 0.12)                                     # 얼굴 화면
    eye = neon("#6fe3c4", mode, 1.1)
    for s in (-1, 1):
        G.prism(circle(s * 3.5, 16.0, 1.45, 36), 1.0, 1.42, eye, 0.0)
        G.prism(circle(s * 5.7, 13.2, 0.62, 24), 1.0, 1.38, neon("#ff9ab0", mode, 0.95), 0.0)
        sh.prism(rrect(s * 9.7, 14.7, 0.9, 2.2, 0.6), -4.6, -1.4, trim, 0.2)                               # 귀
        cyl(B, (s * 5.2, -3.2, 20.4), (s * 0.18, 0, 1), 0.28, 3.0, trim, sides=18)                          # 안테나
        ball(B, (s * 5.75, -3.2, 23.7), 0.85, 0.85, 0.85, neon("#ff9a3c", mode, 1.1), 26, 14)
    G.prism(smile(0.0, 14.6, 2.3, 0.62, 1.05), 1.0, 1.42, eye, 0.0)
    return [link(sh, name), link(G, name + "n")] + sbuild(B)


def leaf_tree(B, x, y, s, mode, k=0):
    """둥근 가로수."""
    leaf = (("#58b868", "#74cc74") if mode == "day" else ("#3c9c98", "#52b4a4"))
    tr = P("trunk" + mode, "#a87850" if mode == "day" else "#7c5c84", 0.9, 0.04)
    cyl(B, (x, y, -0.05), (0, 0, 1), 0.26 * s, 2.6 * s, tr, sides=18, r1=0.2 * s)
    ball(B, (x, y, 4.0 * s), 1.75 * s, 1.75 * s, 1.75 * s, P("leafa" + mode, leaf[k % 2], 0.95, 0.03), 36, 20)
    ball(B, (x + (0.8 if k % 2 else -0.8) * s, y + 0.45 * s, 5.35 * s), 1.05 * s, 1.0 * s, 1.0 * s, P("leafb" + mode, leaf[(k + 1) % 2], 0.95, 0.03), 30, 16)


def plaza_mat(name, path, side, line, seam):
    """교문 앞 바닥: 가운데 길, 굵은 띠, 넓은 돌판 (재질 안의 색만)."""
    def mk(nm):
        n = Nodes(nm, 0.8, 0.12)
        ax = n.math("ABSOLUTE", n.x)
        f = n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FLOORED_MODULO", n.math("DIVIDE", n.y, 4.2), 1.0), 0.5))
        j = n.math("MULTIPLY", ramp01(n, f, 0.5 - 0.12 / 4.2, 0.5 - 0.05 / 4.2), 0.55)
        col = n.mix(j, path, seam)
        col = n.mix(ramp01(n, ax, 4.55, 4.65), col, line)
        return n.done(n.mix(ramp01(n, ax, 5.05, 5.15), col, side))
    return cached(name, mk)

# -*- coding: utf-8 -*-
"""24편 "무인도에 라이벌과 단둘이 떨어졌다" 세트A 공용 부품 + 룩 (engine_ext, 2026-12). 전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음).

완전 오리지널. 실제 섬·게임·영화의 장소를 따르지 않음. 글씨 없음.
render/ 에 복사해서 setlib/mu_beach.py 가 import 한다. import 되면 LOOKS 에 룩을 등록한다. 23편 엔진(dr_kita, dr_kitb) 위에 얹음.

룩: mu_beach_day(쨍한 한낮) / _sunset(주황 노을) / _night(남색 밤, 큰 달과 별) / _gale(태풍 전 회녹색) / _dawn(태풍 뒤 분홍·금빛 아침)
반짝임 방지: 반투명 재질·가는 선·작은 점 없음. 물가 거품은 물 재질 안의 색(겹친 판 없음). 움직임은 프레임 식(48프레임 반복).
"""
import math

import bpy
from mathutils import Vector

import cl_kit as C
import dr_kita as A
import dr_kitb as D
import sets as S

M, glow, ball, loft, SB, Nodes = C.M, C.glow, C.ball, C.loft, C.SB, C._Nodes
drive, grid_mesh, steps, rock, smooth01, front_fill = D.drive, D.grid_mesh, D.steps, D.rock, D.smooth01, A.front_fill
_DOF = ((18.0, 0.0), (10.0, 2.5), (5.5, 5.0))

S.LOOKS["mu_beach_day"] = dict(
    exposure=0.0, sat=1.1, contrast=0.06, lift=(0.0, 0.0, 0.0),
    bloom=0.24, bloom_threshold=0.95, bloom_size=0.5,
    haze=dict(color="#d0eef4", start=80.0, scale=320.0, max=0.72), dof=_DOF,
    sun=dict(energy=3.0, elev=56.0, az=34.0, color="#fff3dc", angle=2.0),
    ambient=dict(color="#b0cef0", strength=0.7), beach="day",
    sky=[(0.0, "#dcf4f8"), (0.07, "#aee2f6"), (0.28, "#58b2f0"), (0.8, "#2a80de")],
    clouds=[(0.5, "#dcebf4"), (0.75, "#ffffff")])
S.LOOKS["mu_beach_sunset"] = dict(
    exposure=0.12, sat=1.08, contrast=0.05, lift=(0.006, 0.002, 0.0),
    bloom=0.4, bloom_threshold=0.88, bloom_size=0.6,
    haze=dict(color="#ffb878", start=80.0, scale=280.0, max=0.68), dof=_DOF,
    sun=dict(energy=2.4, elev=28.0, az=56.0, color="#ffd0a0", angle=2.5),
    ambient=dict(color="#b8a0d0", strength=0.75), beach="sunset",
    sky=[(0.0, "#ffd684"), (0.07, "#ffae62"), (0.22, "#f57e62"), (0.5, "#b8609a"), (1.0, "#5a4694")],
    clouds=[(0.5, "#ee8a74"), (0.75, "#ffd09c")])
S.LOOKS["mu_beach_night"] = dict(
    exposure=0.32, sat=1.1, contrast=0.06, lift=(0.0, 0.003, 0.016),
    bloom=0.42, bloom_threshold=0.88, bloom_size=0.6,
    haze=dict(color="#345094", start=70.0, scale=240.0, max=0.72), dof=_DOF,
    sun=dict(energy=1.7, elev=46.0, az=32.0, color="#cfdcff", angle=3.0),
    ambient=dict(color="#5c74bc", strength=0.74), beach="night", night=True, no_stars=True,
    sky=[(0.0, "#3a5698"), (0.1, "#28407e"), (0.35, "#172858"), (1.0, "#0b153c")],
    clouds=[(0.5, "#20356c"), (0.75, "#2c4680")])
S.LOOKS["mu_beach_gale"] = dict(
    exposure=0.14, sat=1.04, contrast=0.07, lift=(0.0, 0.006, 0.004),
    bloom=0.22, bloom_threshold=0.95, bloom_size=0.5,
    haze=dict(color="#8ba39a", start=50.0, scale=170.0, max=0.82), dof=_DOF,
    sun=dict(energy=1.9, elev=50.0, az=30.0, color="#eef0ea", angle=8.0),
    ambient=dict(color="#94aeac", strength=0.76), beach="gale", no_stars=True,
    sky=[(0.0, "#a3b8a8"), (0.08, "#7f988e"), (0.3, "#5c756f"), (1.0, "#3e5454")],
    clouds=[(0.32, "#435754"), (0.48, "#657b75"), (0.66, "#92a69c")])
S.LOOKS["mu_beach_dawn"] = dict(
    exposure=0.08, sat=1.08, contrast=0.05, lift=(0.006, 0.002, 0.004),
    bloom=0.34, bloom_threshold=0.9, bloom_size=0.6,
    haze=dict(color="#ffe0c8", start=80.0, scale=300.0, max=0.68), dof=_DOF,
    sun=dict(energy=2.6, elev=32.0, az=44.0, color="#ffe6c6", angle=2.5),
    ambient=dict(color="#c4b8e4", strength=0.74), beach="dawn",
    sky=[(0.0, "#fff0c4"), (0.06, "#ffd8b4"), (0.2, "#f9bcc4"), (0.45, "#c0b4e4"), (1.0, "#7aa4e2")],
    clouds=[(0.5, "#f8bcc0"), (0.75, "#fff0dc")])


def no_haze(m):
    m["no_haze"] = 1
    return m


def sky_glow(name, color, strength):
    """안개를 먹지 않는 하늘 물체(해·달·별) 재질."""
    old = bpy.data.materials.get(name)
    return old if old is not None else no_haze(S.emit_mat(name, color, strength))


def ramp01(n, v, a, b):
    r = n.nt.nodes.new("ShaderNodeMapRange")
    r.interpolation_type = "SMOOTHSTEP"
    r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = a, b
    n.nt.links.new(v, r.inputs["Value"])
    return r.outputs["Result"]


def attr(n, name):
    a = n.nt.nodes.new("ShaderNodeAttribute")
    a.attribute_name = name
    return a.outputs["Fac"]


# ------------------------------------------------------------------ 야자수
def palm(name, base, top, bend, r, rng, wind=0.0, amp=2.0, turns=1, fronds=10, L=6.2, nuts=True, detail=1):
    """휘어진 야자수. base 밑동, top 꼭대기, bend 가운데 휘어지는 쪽(벡터). 잎 뭉치는 따로 된 물체라 꼭대기를 축으로 천천히 흔들림.
    wind: 잎이 바람(-x 로)에 쏠리는 정도 0..1, amp 흔들림 각도, turns 48프레임에 흔들리는 횟수."""
    B = SB(name)
    bark = [M("mu_palm_bark0", "#b58a5c", 0.85, spec=0.15), M("mu_palm_bark1", "#9d7449", 0.85, spec=0.15)]
    p0, p2 = Vector(base), Vector(top)
    p1 = (p0 + p2) / 2 + Vector(bend)

    def at(t):
        return p0 * (1 - t) ** 2 + p1 * 2 * t * (1 - t) + p2 * t * t
    n, seg = 9, 16
    for i in range(n):                                                   # 굵은 마디: 위로 갈수록 살짝 벌어지고 다음 마디가 안에서 시작
        rings = []
        for t, k in ((i / n - 0.012, 0.9), (i / n + 0.03, 0.97), ((i + 0.8) / n, 1.1), ((i + 1) / n, 1.12), ((i + 1) / n + 0.012, 0.86)):
            t = max(0.0, t)
            rr = r * (1.25 - 0.62 * t) * k * (1.3 - 3.0 * t if t < 0.1 else 1.0)
            c, d = at(t), (at(min(1.0, t + 0.02)) - at(max(0.0, t - 0.02))).normalized()
            u = d.cross(Vector((0, 1, 0))).normalized()
            v = d.cross(u)
            rings.append([tuple(c - Vector((0, 0, 0.4 if i == 0 and t == 0.0 else 0.0)) + (u * math.cos(2 * math.pi * q / seg) + v * math.sin(2 * math.pi * q / seg)) * rr) for q in range(seg)])
        loft(B, rings, bark[i % 2])
    B.build()
    G = SB(name + "_crown")
    leaf = [M("mu_palm_leaf%d" % i, c, 0.7, spec=0.2) for i, c in enumerate(("#5cb456", "#78c660", "#48a050"))]
    for k in range(fronds):
        a = 2 * math.pi * (k + rng.uniform(-0.2, 0.2)) / fronds
        frond(G, a, L * rng.uniform(0.88, 1.08), (0.62, 0.2, 0.95)[k % 3] + rng.uniform(-0.08, 0.08), leaf[k % 3], wind, detail)
    ball(G, (0, 0, 0.05), 0.55, 0.55, 0.5, leaf[2], 18, 10)
    if nuts:
        cm = M("mu_coco", "#8a5a34", 0.7)
        for k in range(3):
            a = 2.1 * k + rng.uniform(0, 1)
            ball(G, (0.62 * math.cos(a), 0.62 * math.sin(a), -0.5), 0.42, 0.42, 0.46, cm, 18, 10)
    ph = rng.uniform(0, 6.28)
    for ob in G.build():
        ob.location = top
        drive(ob, "rotation_euler", "%.4f+%.4f*sin(frame*2*pi*%d/48+%.3f)" % (-0.10 * wind, math.radians(amp), turns, ph), 1)
        drive(ob, "rotation_euler", "%.4f*sin(frame*2*pi*%d/48+%.3f)" % (math.radians(amp * 0.7), turns, ph + 1.3), 0)


def frond(B, a, L, rise, m, wind=0.0, detail=1):
    """야자 잎 하나: 굵은 톱니(잎 조각 7쌍)가 있는, 가운데가 꺾여 처진 두께 있는 판."""
    n = 7
    out, side = Vector((math.cos(a), math.sin(a), 0.0)), Vector((-math.sin(a), math.cos(a), 0.0))

    def spine(t):
        p = out * (L * (t * 0.98 - 0.16 * t ** 3)) + Vector((0, 0, 0.2 + L * (rise * t - (0.62 + 0.55 * rise) * t * t)))
        p.x -= wind * L * 0.42 * t * t                                 # 바람에 쏠림
        p.z += wind * L * 0.10 * t * t
        return p
    pts = []                                                              # (t, 폭): 조각마다 좁은 곳에서 넓은 곳으로
    for i in range(n):
        t0, t1 = 0.06 + 0.94 * i / n, 0.06 + 0.94 * (i + 1) / n
        w = 0.21 * L * math.sin(math.pi * (0.16 + 0.80 * (i + 0.5) / n)) ** 0.8
        pts += [(t0 + 0.004, w * 0.42), (t0 + (t1 - t0) * 0.80, w * 1.0), (t1 - 0.004, w * 0.72)]
    pts = [(0.0, 0.10)] + pts + [(1.04, 0.03)]
    rings = []
    for t, w in pts:
        c = spine(t)
        d = (spine(t + 0.02) - spine(t - 0.02)).normalized()
        up = side.cross(d) * -1.0
        if up.z < 0:
            up = -up
        th = 0.10 * (1.0 - 0.6 * t)
        drop = 0.42                                                       # 가운데 맥에서 양옆으로 처짐
        ring = [c + up * th]
        ring += [c + side * w - up * (w * drop) + up * th * 0.35, c + side * w - up * (w * drop) - up * th * 0.35]
        ring += [c - up * th]
        ring += [c - side * w - up * (w * drop) - up * th * 0.35, c - side * w - up * (w * drop) + up * th * 0.35]
        rings.append([tuple(p) for p in ring])
    loft(B, rings, m)


# ------------------------------------------------------------------ 풀숲·나무
def leaf_mats(kind="bush"):
    cols = {"bush": ("#6cba5c", "#82c868", "#58aa54"), "tree": ("#5cae58", "#70bc62", "#4c9c50"), "far": ("#4d9c62", "#5cab6a", "#429058")}[kind]
    return [M("mu_%s%d" % (kind, i), c, 0.9, spec=0.1) for i, c in enumerate(cols)]


def bush(B, x, y, z, s, mats, rng, n=4):
    """둥근 덩어리 풀숲 (한 포기 한 색)."""
    m = mats[rng.randint(0, 2)]
    ball(B, (x, y, z + s * 0.35), s, s * 0.85, s * 0.9, m, 22, 12)
    for k in range(n):
        a = 2 * math.pi * k / n + rng.uniform(-0.3, 0.3)
        q = s * rng.uniform(0.5, 0.72)
        ball(B, (x + math.cos(a) * s * 0.85, y + math.sin(a) * s * 0.7, z + q * 0.35), q, q * 0.9, q * 0.9, m, 18, 10)


def bigleaf(B, x, y, z, s, mats, rng, n=7):
    """넓은 잎이 사방으로 휘어 나온 열대 풀 한 포기."""
    for k in range(n):
        a = 2 * math.pi * k / n + rng.uniform(-0.2, 0.2)
        out, side = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
        L, h = s * rng.uniform(1.6, 2.1), rng.uniform(0.9, 1.35)
        rings = []
        for t, w in ((0.0, 0.05), (0.2, 0.16), (0.45, 0.38), (0.68, 0.42), (0.88, 0.24), (1.0, 0.03)):
            c = Vector((x, y, z - 0.1)) + out * (L * t) + Vector((0, 0, s * (h * 2.2 * t - h * 1.7 * t * t)))
            rings.append([tuple(c + side * (math.cos(q) * w * s) + Vector((0, 0, 1)) * (math.sin(q) * 0.07 * s - abs(math.cos(q)) * w * s * 0.25)) for q in (2 * math.pi * j / 10 for j in range(10))])
        loft(B, rings, mats[k % 3])


def tree(B, x, y, z, s, mats, rng):
    """둥근 숲 나무 (뒤쪽 배경용)."""
    C.cyl(B, (x, y, z - 0.5), (0, 0, 1), 0.42 * s, 4.2 * s, M("mu_trunk", "#8a6442", 0.9), sides=12)
    m = mats[rng.randint(0, 2)]
    for (dx, dy, dz, q) in ((0, 0, 5.6, 2.5), (-1.6, 0.4, 4.6, 1.8), (1.7, 0.2, 4.8, 1.8), (0.2, 1.4, 4.4, 1.7)):
        ball(B, (x + dx * s, y + dy * s, z + dz * s), q * s, q * s * 0.9, q * s * 0.85, m, 22, 12)

# -*- coding: utf-8 -*-
"""23편 "세상의 모든 문이 뒤섞인 날" 세트A 공용 부품 + 룩 (engine_ext, 2026-12). 전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음).

완전 오리지널. 실제 게임·애니·상표·기지의 디자인·로고·국기를 따르지 않음. 글씨 없음.
render/ 에 복사해서 setlib/dr_home·dr_bath·dr_ice·dr_desert 가 import 한다. import 되면 LOOKS 에 룩을 등록한다 (cl_kit 부품 재사용).

룩
- dr_home_day   거실 아침 (오른쪽 -x 창으로 들어오는 햇살)
- dr_home_eve   거실 따뜻한 밤 조명
- dr_bath       밝고 깨끗한 민트 욕실
- dr_ice_day    맑고 눈부신 남극
- dr_ice_storm  푸른 밤 눈보라 하늘 (눈송이는 소품), 인물은 또렷하게
- dr_desert_day 맑은 사막 낮

반짝임 방지: 바닥 무늬(깔개·타일·얼음)는 재질 안에서 색만 바꿈. 붙는 부품은 0.04 이상 띄우거나 파묻음. 반투명 재질 없음.
"""
import math

import bpy

import cl_kit as C
import sets as S
from sets import Batch  # noqa: F401

_DOF = ((18.0, 0.0), (10.0, 2.5), (5.5, 5.0))
_NOSUN = dict(energy=0.0, elev=60.0, az=-30.0, color="#ffffff", angle=1.0, shadow=False)

S.LOOKS["dr_home_day"] = dict(
    exposure=0.12, sat=1.07, contrast=0.05, lift=(0.006, 0.003, 0.0),
    bloom=0.3, bloom_threshold=0.92, bloom_size=0.55, haze=None, dof=_DOF,
    sun=dict(energy=3.6, elev=29.0, az=78.0, color="#ffe2b4", angle=2.0),
    ambient=dict(color="#d6dcea", strength=0.72), home="day",
    sky=[(0.0, "#eaf5fa"), (0.1, "#c4e6f8"), (0.35, "#86c6f0"), (0.8, "#569ee4")],
    clouds=[(0.5, "#e6eff6"), (0.75, "#ffffff")])
S.LOOKS["dr_home_eve"] = dict(
    exposure=0.24, sat=1.08, contrast=0.05, lift=(0.012, 0.005, 0.0),
    bloom=0.42, bloom_threshold=0.86, bloom_size=0.6, haze=None, dof=_DOF, sun=dict(_NOSUN),
    ambient=dict(color="#b09a98", strength=0.62), home="eve", night=True, no_stars=True, lights=1.0,
    sky=[(-0.2, "#3c4a86"), (0.0, "#34427c"), (0.2, "#24306a"), (1.0, "#141c48")],
    clouds=[(0.5, "#26326a"), (0.75, "#323e78")])
S.LOOKS["dr_bath"] = dict(
    exposure=0.06, sat=1.1, contrast=0.06, lift=(0.0, 0.002, 0.0),
    bloom=0.26, bloom_threshold=0.94, bloom_size=0.5, haze=None, dof=_DOF, sun=dict(_NOSUN),
    ambient=dict(color="#dcecee", strength=0.6),
    sky=[(0.0, "#e0f2fc"), (0.3, "#9cd0f4"), (0.8, "#62aeea")], clouds=[(0.5, "#e6f0f8"), (0.75, "#ffffff")])
S.LOOKS["dr_ice_day"] = dict(
    exposure=0.06, sat=1.1, contrast=0.07, lift=(0.0, 0.0, 0.004),
    bloom=0.24, bloom_threshold=0.96, bloom_size=0.5,
    haze=dict(color="#cfe6f6", start=70.0, scale=230.0, max=0.72), dof=_DOF,
    sun=dict(energy=3.1, elev=36.0, az=42.0, color="#fff3e0", angle=2.0),
    ambient=dict(color="#9cc0f0", strength=0.62), ice="day",
    sky=[(0.0, "#d6eefa"), (0.08, "#a4d8f8"), (0.3, "#58aaf0"), (0.8, "#2c78da")],
    clouds=[(0.5, "#dcebf6"), (0.75, "#ffffff")])
S.LOOKS["dr_ice_storm"] = dict(
    exposure=0.18, sat=1.1, contrast=0.07, lift=(0.0, 0.004, 0.016),
    bloom=0.4, bloom_threshold=0.86, bloom_size=0.6,
    haze=dict(color="#36578e", start=20.0, scale=48.0, max=0.86), dof=_DOF,
    sun=dict(energy=1.9, elev=40.0, az=30.0, color="#d4e4ff", angle=5.0),
    ambient=dict(color="#5a80c4", strength=0.62), ice="storm", night=True, no_stars=True, lights=1.0,
    sky=[(-0.2, "#3a5c94"), (0.0, "#36578e"), (0.12, "#2a487e"), (0.4, "#1a3064"), (1.0, "#101f4a")],
    clouds=[(0.5, "#24407a"), (0.75, "#3a5a94")])
S.LOOKS["dr_desert_day"] = dict(
    exposure=0.0, sat=1.1, contrast=0.06, lift=(0.006, 0.002, 0.0),
    bloom=0.26, bloom_threshold=0.93, bloom_size=0.55,
    haze=dict(color="#fae2bc", start=70.0, scale=220.0, max=0.72), dof=_DOF,
    sun=dict(energy=3.1, elev=40.0, az=50.0, color="#fff0d0", angle=2.0),
    ambient=dict(color="#c0c4e4", strength=0.66),
    sky=[(0.0, "#fdf0d4"), (0.07, "#cfe8f0"), (0.28, "#74bdee"), (0.8, "#3a8ade")],
    clouds=[(0.5, "#f2e8dc"), (0.75, "#ffffff")])

M, glow, cyl, ball, light, area = C.M, C.glow, C.cyl, C.ball, C.light, C.area
SB, loft, oval, rbox, tile_mat = C.SB, C.loft, C.oval, C.rbox, C.tile_mat
Nodes = C._Nodes


def cached(name, fn):
    m = bpy.data.materials.get(name)
    return m if m is not None else fn(name)


def front_fill(color, energy, down=14.0):
    """카메라 쪽(+y)에서 고르게 들어오는 그림자 없는 채움 빛. 면 빛과 달리 천장에 빛 경계선이 생기지 않음."""
    ob = S.sun(energy, down, 0.0, color, 20.0, False)
    ob.name = "dr_fill"
    return ob


def ceil_mat(name, color, emit):
    return cached(name, lambda nm: S.mat(nm, color, 0.9, emit=emit, spec=0.1))


class cut:
    """with 안에서 만든 물체를 모아, 카메라가 벽 뒤로 가면 숨김."""

    def __init__(self, p, n):
        self.p, self.n = p, n

    def __enter__(self):
        self.before = set(bpy.data.objects)

    def __exit__(self, *a):
        S.cutaway([o for o in bpy.data.objects if o not in self.before and o.type == "MESH"], self.p, self.n)


def wall_open(B, axis, face, n, a0, a1, z1, holes, m, thick=0.5):
    """구멍 뚫린 벽. axis 'x': 안쪽 면 y=face 로 x a0..a1 / 'y': 안쪽 면 x=face 로 y a0..a1. n 안쪽 방향. holes [(가운데, 폭, z0, z1)]."""
    c = face - n * thick / 2

    def put(u0, u1, z0, zz):
        if u1 - u0 < 0.01 or zz - z0 < 0.01:
            return
        u, w = (u0 + u1) / 2, u1 - u0
        B.box((u, c, (z0 + zz) / 2) if axis == "x" else (c, u, (z0 + zz) / 2),
              (w, thick, zz - z0) if axis == "x" else (thick, w, zz - z0), m)
    u = a0
    for (hc, hw, h0, h1) in sorted(holes):
        put(u, hc - hw / 2, -0.2, z1)
        if h0 > 0.0:                                                    # 문 구멍(h0=0)은 바닥 면이 그대로 지나감
            put(hc - hw / 2, hc + hw / 2, -0.2, h0)
        put(hc - hw / 2, hc + hw / 2, h1, z1)
        u = hc + hw / 2
    put(u, a1, -0.2, z1)


def terrain(name, fn, x0, x1, y0, y1, step, material, sink=-1.4, edge=14.0):
    """높이 함수 fn(x, y) 로 만든 매끈한 한 장 땅. 가장자리는 부드럽게 sink 로 내려가 먼 바닥 속에 묻힘."""
    nx, ny = int(round((x1 - x0) / step)), int(round((y1 - y0) / step))
    vs = []
    for j in range(ny + 1):
        for i in range(nx + 1):
            x, y = x0 + i * step, y0 + j * step
            k = ss(min(x - x0, x1 - x, y - y0, y1 - y) / edge)
            vs.append((x, y, sink + (fn(x, y) - sink) * k))
    w = nx + 1
    fs = [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(ny) for i in range(nx)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    me.materials.append(material)
    me.polygons.foreach_set("use_smooth", [True] * len(fs))
    me.update()
    return S._link(bpy.data.objects.new(name, me))


def ss(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def smax(a, b, k=0.6):
    """부드러운 최댓값 (만나는 골이 각지지 않게)."""
    h = max(k - abs(a - b), 0.0) / k
    return max(a, b) + h * h * k * 0.25


def capsule(B, p0, p1, r, m, seg=24, lobes=0, amp=0.0):
    """양 끝이 둥근 굵은 막대. lobes 를 주면 굵은 골이 있는 선인장 단면."""
    from mathutils import Vector
    a, b = Vector(p0), Vector(p1)
    d = (b - a).normalized()
    ref = Vector((1, 0, 0)) if abs(d.x) < 0.9 else Vector((0, 1, 0))
    u = d.cross(ref).normalized()
    v = d.cross(u)
    rings = []
    prof = [(a, -math.cos(t) * r, math.sin(t) * r) for t in (0.12, 0.4, 0.75, 1.15, 1.571)] + \
           [(b, math.cos(t) * r, math.sin(t) * r) for t in (1.571, 1.15, 0.75, 0.4, 0.12)]
    for (o, along, rr) in prof:
        ring = []
        for k in range(seg):
            q = 2 * math.pi * k / seg
            w = rr * (1.0 + amp * math.cos(lobes * q))
            ring.append(tuple(o + d * along + (u * math.cos(q) + v * math.sin(q)) * w))
        rings.append(ring)
    loft(B, rings, m)


def pot_plant(B, x, y, s, rng, pot="#e9e2d6", z0=0.0):
    """둥근 화분 + 굵은 잎 화초."""
    pm, soil = M("dr_pot_" + pot[1:], pot, 0.55), M("dr_soil", "#5a4434", 0.95)
    loft(B, [oval(x, y, z0 + z * s, r * s, r * s, 28) for r, z in ((0.55, 0.02), (0.72, 0.3), (0.86, 1.2), (0.92, 1.36), (0.8, 1.38), (0.76, 1.2))], pm, True, False)
    loft(B, [oval(x, y, z0 + z * s, r * s, r * s, 28) for r, z in ((0.79, 1.1), (0.79, 1.24))], soil, True, True)
    leaf = [M("dr_leaf%d" % i, c, 0.7, spec=0.2) for i, c in enumerate(("#4f9c5c", "#66b26a", "#3f8850"))]
    for k in range(9):
        a = k * 2.4 + rng.uniform(-0.2, 0.2)
        lean = 0.25 + 0.6 * (k / 9.0)
        L = (2.9 - 1.1 * k / 9.0) * s
        rings = []
        for t, w in ((0.0, 0.07), (0.25, 0.2), (0.5, 0.34), (0.72, 0.33), (0.9, 0.17), (1.0, 0.03)):
            out = lean * L * (t * 0.55 + t * t * 0.45)
            up = L * (t - 0.32 * lean * t * t)
            cx, cy, cz = x + math.cos(a) * out, y + math.sin(a) * out, z0 + 1.15 * s + up
            tx, ty = -math.sin(a), math.cos(a)
            ring = []
            for j in range(10):
                q = 2 * math.pi * j / 10
                e, f = math.cos(q) * w * s * 1.15, math.sin(q) * 0.05 * s
                ring.append((cx + tx * e - math.cos(a) * f * 0.7, cy + ty * e - math.sin(a) * f * 0.7, cz + f * 0.7))
            rings.append(ring)
        loft(B, rings, leaf[k % 3])


def picture(B, x, y, z, w, h, kind, axis="x", n=1):
    """벽 액자 (굵은 틀 + 단순한 그림, 글씨 없음). 벽 안쪽 면 = y (axis x) 또는 x (axis y)."""
    fr = M("dr_frame", "#b98652", 0.5)

    def put(u, v, su, sv, o0, o1, m):
        c, t = (o0 + o1) / 2 * n, o1 - o0
        B.box((x + u, y + c, z + v) if axis == "x" else (x + c, y + u, z + v), (su, t, sv) if axis == "x" else (t, su, sv), m)
    put(0, 0, w, h, -0.1, 0.16, fr)
    pw, ph = w - 0.36, h - 0.36
    if kind == "ice":
        put(0, ph * 0.18, pw, ph * 0.64, -0.05, 0.22, M("dr_pic_sky", "#8ccbee", 0.7))
        put(0, -ph * 0.32, pw, ph * 0.36, -0.05, 0.22, M("dr_pic_snow", "#f2f7fb", 0.7))
        put(-pw * 0.18, -ph * 0.02, pw * 0.3, ph * 0.3, 0.0, 0.27, M("dr_pic_berg", "#cfe8f6", 0.7))
        put(pw * 0.2, -ph * 0.07, pw * 0.2, ph * 0.18, 0.0, 0.27, M("dr_pic_base", "#d9534a", 0.7))
    else:
        put(0, ph * 0.2, pw, ph * 0.6, -0.05, 0.22, M("dr_pic_bg", "#f4dcae", 0.7))
        put(0, -ph * 0.3, pw, ph * 0.4, -0.05, 0.22, M("dr_pic_hill", "#7fb58a", 0.7))
        put(pw * 0.2, ph * 0.2, ph * 0.26, ph * 0.26, 0.0, 0.27, M("dr_pic_sun", "#ee8a5a", 0.7))

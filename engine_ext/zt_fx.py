# -*- coding: utf-8 -*-
"""42편 "답을 다 아는데 0점 맞는 아이" 효과(말풍선, 고구마, 수박, 빛줄기, 시험지, 박수 등). 전부 직접 모델링 (2026-12, 상업용 OK). 실제 작품의 디자인을 닮지 않은 창작 모양.

kingdom_props 끝에서 BUILDERS / SIZES 에 합쳐 proplib 에서 쓴다 (zt_fx_install.py).
바닥 z = 0, 앞 = +y (카메라 쪽), 캐릭터 키 약 5. 앞에서 보면 +x 가 화면 왼쪽.
키프레임은 장면 첫 프레임 = 1 기준. 늦추려면 props 의 delay.
반투명 재질 없음 (사라짐 = 크기 0), 번쩍임 없음 (밝기는 안 바뀌고 크기만 바뀜), 그림자 없음. 같은 방향 면은 0.08 이상 띄움.
"""
import math
import random

import dr_props as D
import game_props as G
import gp_props as P
import tw_props as T
import yg_props as Y

_prism, _mesh = G._prism, G._mesh
_keys, _pivot = T._keys, T._pivot
_cyc, _sin = D._cyc, D._sin
_ease, _spark_shape = P._ease, P._spark_shape
_curve, _stube, _blob, _bevel, _ramp, _paint = Y._curve, Y._stube, Y._blob, Y._bevel, Y._ramp, Y._paint
TAU = 2 * math.pi

def _s3(s):
    return (s, s, s)


def _cut0(s, lim=0.14):
    """아주 작아지면 아예 안 보이게."""
    return 0.0 if s < lim else s


def _puffy_star(k, R, col, hi, emit=0.6):
    """통통한 다섯 갈래 별 (앞뒤로 볼록, 원점 = 가운데)."""
    n, m = 100, 10
    V, F = [], []

    def edge(a):
        b = (a - math.pi / 2) % (TAU / 5)
        b = abs(b - TAU / 10) / (TAU / 10)                      # 끝 1, 오목한 곳 0
        return R * (0.54 + 0.46 * (0.25 * b + 0.75 * b ** 2.0))
    for sg in (1, -1):
        for j in range(m + 1):
            q = j / m
            for i in range(n):
                a = TAU * i / n
                e = edge(a) * q
                V.append((e * math.cos(a), sg * 0.34 * R * math.sqrt(max(0.0, 1 - q ** 2.2)), e * math.sin(a)))
    o = (m + 1) * n
    for s in (0, o):
        for j in range(m):
            F += [(s + j * n + i, s + j * n + (i + 1) % n, s + (j + 1) * n + (i + 1) % n, s + (j + 1) * n + i) for i in range(n)]
    import bmesh
    bm = bmesh.new()
    vs = [bm.verts.new(v) for v in V]
    for f in F:
        bm.faces.new([vs[j] for j in f])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4 * max(1.0, R))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = k._ob(bm, col, (0, 0, 0), (0, 0, 0), 0.5, emit, 0.0, True)
    return _paint(ob, lambda x, y, z: _ramp([(0.0, hi), (0.25, hi), (0.72, col)], math.hypot(x, z) / R), rough=0.5, emit=emit)


def _rise(k, name, fn, P0, ph, path, size, n=24, rot=None):
    """떠가며 나타났다 사라지는 조각 (P0 반복). path(q) -> 자리, size(q) -> 크기, rot(q) -> 각도 (q 0..1)."""
    p = _pivot(k, name, (0, 0, 0), fn)
    L, S, Q = [], [], []
    for j in range(n + 1):
        q = ((j % n) / n + ph) % 1.0
        f = 1 + j * P0 / n
        L.append((f, path(q)))
        S.append((f, _s3(size(q))))
        if rot:
            Q.append((f, rot(q)))
    _keys(p, "location", L, "LINEAR", cyc=True)
    _keys(p, "scale", S, "LINEAR", cyc=True)
    if rot:
        _keys(p, "rotation_euler", Q, "LINEAR", cyc=True, deg=True)
    return p


def _bump(q, a=0.25, b=0.45):
    """0 -> 1 -> 0 (커지는 구간 a, 사라지는 구간 b)."""
    return _cut0(_ease(min(1.0, q / a, (1 - q) / b)), 0.32)


def _puff(k, R, col, seed=0):
    """통통한 먼지·구름 한 덩이."""
    r = random.Random(seed)
    b = [(0, 0, 0, R)]
    for j in range(5):
        a = TAU * j / 5 + r.uniform(-0.3, 0.3)
        b.append((0.62 * R * math.cos(a), 0.45 * R * r.uniform(-1, 1), 0.50 * R * math.sin(a), R * r.uniform(0.62, 0.76)))
    return _blob(k, b, col, voxel=max(0.03, 0.12 * R), smooth=10, rough=1.0, emit=0.22)


def _tube(kk, P3, rad, col, grow=0.0, y=0.0, n=8, sides=28, **kw):
    """양 끝이 반달로 둥근 관. P3 = [(x, y, z)] (화면을 보는 앞은 +y)."""
    from mathutils import Vector
    P_ = [Vector(p) + Vector((0, y, 0)) for p in P3]
    R_ = [r + grow for r in rad]
    a, b = (P_[0] - P_[1]).normalized(), (P_[-1] - P_[-2]).normalized()
    cap = ((0.38, 0.925), (0.70, 0.714), (0.90, 0.436), (0.985, 0.17))
    pts = [P_[0] + a * R_[0] * u for u, _ in cap[::-1]] + P_ + [P_[-1] + b * R_[-1] * u for u, _ in cap]
    rs = [R_[0] * v for _, v in cap[::-1]] + R_ + [R_[-1] * v for _, v in cap]
    return _stube(kk, [tuple(p) for p in pts], rs, col, n=n, sides=sides, **kw)


def _line(a, b, m=3):
    return [tuple(a[i] + (b[i] - a[i]) * j / m for i in range(3)) for j in range(m + 1)]


def _round_rect(w, h, r, n=5):
    O = []
    for cx, cz, a0 in ((w - r, h - r, 0), (-w + r, h - r, 90), (-w + r, -h + r, 180), (w - r, -h + r, 270)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            O.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    return O


INK = "#2f3a63"
PAPER, PEDGE, PLINE = "#fff6e0", "#a9d3ec", "#a7a9b4"


def _pop(k, name, fn, N=10.0, n=150, z0=0.0, bob=0.05, tilt=10.0, hop=0.0):
    """통 튀어나와(1 -> N) 살짝 까딱이며 버팀. 원점 = 아래 끝."""
    p = _pivot(k, name, (0, 0, 0), fn)
    S, L, Q = [], [], []
    for f in list(range(1, 17)) + list(range(18, n + 1, 2)):
        t = (f - 1) * 9.0 / (N - 1)                             # 10 프레임 기준 시간
        s = _ease(t / 4.0) * (1 + 0.20 * math.exp(-((t - 4.6) / 1.5) ** 2) - 0.05 * math.exp(-((t - 7.4) / 1.1) ** 2))
        sq = 0.10 * math.exp(-((t - 4.4) / 1.4) ** 2) - 0.10 * math.exp(-((t - 7.4) / 0.9) ** 2)
        S.append((f, (s * (1 - sq), s * (1 - sq), s * (1 + sq)) if s > 0.12 else _s3(0.0)))
        u = _ease((f - 12) / 12.0) * math.sin(TAU * (f - 12) / 48.0)
        h = hop * math.sin(math.pi * min(1.0, t / 7.0)) if t < 7 else 0.0
        L.append((f, (0, 0, h + z0 * (1 - _ease(t / 4.0)) + bob * (0.5 + 0.5 * u - 0.5) + (bob * 0.5 * _ease((f - 12) / 12.0)))))
        Q.append((f, (0, tilt * (1 - _ease(t / 7.0)) + 0.3 * tilt * u, 0)))
    _keys(p, "scale", S, "LINEAR")
    _keys(p, "location", L, "LINEAR")
    _keys(p, "rotation_euler", Q, "LINEAR", deg=True)
    return p


# ================================================================== 말풍선
def _grow(O, d):
    """다각형(반시계)을 바깥으로 d 만큼 키움."""
    n, R = len(O), []
    for i in range(n):
        (ax, az), (bx, bz) = O[i - 1], O[(i + 1) % n]
        tx, tz = bx - ax, bz - az
        m = math.hypot(tx, tz) or 1.0
        R.append((O[i][0] + d * tz / m, O[i][1] - d * tx / m))
    return R


def _bubble(kk, txt, face, edge, ink, hi):
    """통통한 말풍선 (폭 5, 꼬리 끝 = 원점, 글자는 앞면에서 도드라짐)."""
    a, b, cz = 2.36, 1.24, 2.16
    O = []
    n = 120
    for i in range(n):                                           # 네모에 가까운 타원, 반시계
        t = math.radians(-90 + 11 + (360 - 26) * i / (n - 1))
        c, s = math.cos(t), math.sin(t)
        O.append((a * math.copysign(abs(c) ** 0.72, c), cz + b * math.copysign(abs(s) ** 0.78, s)))
    p0, p1 = O[-1], O[0]
    tail = []
    for j in range(1, 13):                                       # 꼬리: 휘어 내려왔다 둥근 끝을 돌아 올라감
        u = j / 13.0
        tail.append((p0[0] + (-0.10 - p0[0]) * u ** 0.8, p0[1] + (0.20 - p0[1]) * u))
    tail += [(0.10 * math.cos(math.radians(x)), 0.20 + 0.10 * math.sin(math.radians(x))) for x in range(190, 351, 20)]
    for j in range(1, 13):
        u = j / 13.0
        tail.append((0.10 + (p1[0] - 0.10) * u ** 1.25, 0.20 + (p1[1] - 0.20) * u))
    O = O + tail
    _bevel(_prism(kk, _grow(O, 0.15), 0.40, edge, "xz", -0.14, 0.7, 0.05), 0.05)
    f = _bevel(_prism(kk, O, 0.40, face, "xz", 0.02, 0.8, 0.22), 0.06)
    import bpy
    obs = []
    for col, y, ex, off in ((ink, 0.30, 0.06, 0.0),):
        ob = G._text(kk, txt, (0, y, cz), 1.5, col, emit=0.75, extrude=ex)
        obs.append(ob)
    bpy.context.view_layer.update()
    for ob in obs:
        d = ob.dimensions
        s = min(4.02 / max(d.x, 1e-3), 1.62 / max(d.y, 1e-3))
        ob.scale = (s, s, 1)
        bpy.context.view_layer.update()
        bb = [ob.matrix_world @ __import__("mathutils").Vector(c) for c in ob.bound_box]
        x = (min(v.x for v in bb) + max(v.x for v in bb)) / 2
        z = (min(v.z for v in bb) + max(v.z for v in bb)) / 2
        ob.location = (ob.location.x - x, ob.location.y, ob.location.z + cz - z)


def zt_word_goguma(k):
    """말풍선 "고구마!" (1 -> 8 에 커지고 뒤로 살짝 까딱, 150 까지. 폭 5, 높이 3.6). 원점 = 꼬리 끝 (말하는 입 앞)."""
    _pop(k, "word", lambda kk: _bubble(kk, "고구마!", "#fff3d2", INK, "#a8326c", "#ffffff"), N=8.0, tilt=8)


def zt_word_subak(k):
    """말풍선 "수박 맛!" (1 -> 8 에 커지고 뒤로 살짝 까딱, 150 까지. 폭 5, 높이 3.6). 원점 = 꼬리 끝."""
    _pop(k, "word", lambda kk: _bubble(kk, "수박 맛!", "#dff5d8", INK, "#d8343f", "#ffffff"), N=8.0, tilt=-8)


# ================================================================== 고구마, 수박
def _cute(kk, x, y, z, s=1.0, wide=0.34):
    """콩알 눈, 웃는 입, 볼 (앞 = +y)."""
    for sg in (1, -1):
        kk.sphere(0.125 * s, (x + sg * wide * s, y, z), "#2b2338", scale=(0.85, 0.5, 1.15), rough=0.35)
        kk.sphere(0.042 * s, (x + sg * wide * s + 0.035 * s, y + 0.062 * s, z + 0.055 * s), "#ffffff", rough=0.4, emit=0.4)
        kk.sphere(0.12 * s, (x + sg * (wide + 0.27) * s, y - 0.03 * s, z - 0.17 * s), "#ff9aa0", scale=(1.1, 0.35, 0.7), rough=0.9, emit=0.15)
    _tube(kk, [(x + 0.13 * s, y + 0.01, z - 0.13 * s), (x + 0.06 * s, y + 0.03, z - 0.20 * s), (x - 0.06 * s, y + 0.03, z - 0.20 * s), (x - 0.13 * s, y + 0.01, z - 0.13 * s)], [0.032 * s, 0.04 * s, 0.04 * s, 0.032 * s], "#2b2338", n=6, sides=16, rough=0.5)


def zt_sweet(k):
    """귀여운 고구마 하나가 통 튀어나와 멈춤 (1 -> 10, 뒤로 살짝 까딱, 150 까지. 폭 2.6, 앞뒤 1.3, 높이 2.1). 원점 = 바닥에 닿는 가운데."""
    def b(kk):
        P_, R_ = [], []
        for j in range(25):
            u = -1 + 2 * j / 24.0
            u = math.copysign(1 - (1 - abs(u)) ** 1.5, u)
            P_.append((-1.20 * u, 0, 0.76 + 0.16 * u + 0.16 * u * u * abs(u) * (1 if u > 0 else -0.9)))
            R_.append(max(0.012, 0.70 * (1 - abs(u) ** 2.3) ** 0.62 * (1.0 if u < 0 else 0.97)))
        ob = _stube(kk, [(x, y, z) for x, y, z in P_], R_, "#a63d6b", n=1, sides=64, rough=0.75)
        _paint(ob, lambda x, y, z: _ramp([(-0.75, "#7d2a55"), (-0.2, "#a03a68"), (0.35, "#bf5580"), (0.75, "#d37397")], z - 0.76 + 0.16 * x + 0.05 * math.sin(7 * x + 2 * z)), rough=0.75)
        for x, z, w in ((0.40, 1.17, 0.13), (-0.42, 1.30, 0.13), (0.42, 0.36, 0.14), (-0.40, 0.42, 0.13)):     # 굵은 주름 몇 개
            r = 0.70 - 0.30 * abs(x) ** 2.2
            zc = 0.76 - 0.16 * x
            y = math.sqrt(max(0.02, r * r - (z - zc) ** 2))
            _tube(kk, [(x + w, y - 0.03, z - 0.02), (x, y + 0.005, z), (x - w, y - 0.03, z + 0.03)], [0.022, 0.036, 0.022], "#7d2a55", n=5, sides=14, rough=0.8)
        _cute(kk, 0.03, 0.70, 0.88, 1.05)
        _tube(kk, [(-0.98, 0, 1.12), (-1.06, 0.02, 1.38), (-1.02, 0.04, 1.62)], [0.06, 0.055, 0.05], "#6fae4e", n=6, sides=18, rough=0.7)
        for a, l in ((-42, 0.52), (38, 0.46)):                  # 잎 두 장
            _pivot(kk, "leaf", (-1.02, 0.04, 1.58), lambda q: _blob(q, [(0, 0, 0.24 * l / 0.5, 0.17, 0.07, 0.25 * l / 0.5), (0, 0, 0.44 * l / 0.5, 0.10, 0.06, 0.16)], "#7cc25a", voxel=0.03, smooth=6, rough=0.7), rot=(-8, a, 0))
    _pop(k, "sweet", b, N=10.0, hop=1.0, tilt=12, bob=0.0)


def zt_melon(k):
    """수박 반쪽이 통 튀어나와 멈춤 (1 -> 10, 뒤로 살짝 까딱, 150 까지. 폭 2.7, 앞뒤 1.5, 높이 2.6). 원점 = 바닥에 닿는 가운데, 빨간 속이 앞."""
    R = 1.28

    def b(kk):
        def half(q):                                             # 자른 면이 위(z 0)인 반쪽 → 앞을 보게 눕힘
            prof = [(0.0, -R)] + [(R * math.sin(math.radians(a)), -R * math.cos(math.radians(a))) for a in range(4, 88, 4)] + [(R, -0.03), (R - 0.03, 0.0), (R - 0.085, 0.0), (R - 0.10, 0.0), (0, 0.0)]
            ob = G._lathe(q, prof, "#4fae55", sides=144, rough=0.5)

            def col(x, y, z):
                if z > -0.02:
                    return _ramp([(R - 0.10, "#e4f3bd"), (R - 0.084, "#2f8547"), (R, "#2f8547")], math.hypot(x, y))
                a = math.atan2(y, x)
                s = math.cos(9 * a + 0.55 * math.sin(6 * z + 2 * math.sin(a)))
                return _ramp([(-1.0, "#6cc261"), (0.15, "#5cb558"), (0.45, "#2c7a41"), (1.0, "#23683a")], s)
            _paint(ob, col, rough=0.5)
            fl = G._lathe(q, [(0, -0.10), (R - 0.20, -0.10), (R - 0.20, 0.035), (R - 0.22, 0.05), (R - 0.26, 0.055), (0, 0.055)], "#f0525a", sides=112, rough=0.7)
            fl.visible_shadow = False
            _paint(fl, lambda x, y, z: _ramp([(0.0, "#f4525b"), (0.80, "#f2606a"), (1.02, "#fb9a98"), (1.08, "#ffc4b4")], math.hypot(x, y)), rough=0.7, emit=0.08)
        _pivot(kk, "half", (0, 0.35, 1.29), half, rot=(-90 + 16, 0, 0))

        def on(x, z):                                            # 눕힌 앞면 위의 자리
            t = math.radians(16)
            return (x, 0.35 + 0.055 * math.cos(t) - z * math.sin(t), 1.29 + 0.055 * math.sin(t) + z * math.cos(t))
        for x, z, a in ((0.0, 0.72, 0), (0.52, 0.56, 38), (-0.52, 0.56, -38), (0.72, -0.42, 118), (-0.72, -0.42, -118), (0.30, -0.70, 155), (-0.30, -0.70, -155)):
            _pivot(kk, "seed", on(x, z), lambda q: G._lathe(q, _curve([(0, -0.13), (0.075, -0.09), (0.095, -0.01), (0.06, 0.10), (0, 0.17)], 4), "#33242c", sides=20, rough=0.4, scale=(1, 0.5, 1)), rot=(16, a, 0))
        x, y, z = on(0, 0.04)
        _cute(kk, 0, y + 0.01, z, 1.15)
    _pop(k, "melon", lambda kk: _pivot(kk, "turn", (0, 0, 0), b, rot=(0, 0, -24)), N=10.0, hop=1.0, tilt=-12, bob=0.0)


# ================================================================== 문에서 퍼지는 빛줄기
def zt_burst(k):
    """기계 문에서 사방으로 퍼지는 복숭아빛 빛줄기 (1 -> 16 에 쭉 뻗고, 뒤로 천천히 숨 쉬듯 버팀, 150 까지. 폭 13, 높이 13, 가운데 반지름 2.5 는 비움). 원점 = 문 가운데."""
    n = 14
    for i in range(n):
        a = 360.0 * i / n + 360.0 / 28
        r0, L = 2.55, (4.1, 3.2)[i % 2]
        w0, w1, c = 0.36, (0.94, 0.81)[i % 2], 0.16
        col = ("#f7a468", "#fbc795")[i % 2]
        O = [(w1 - c + c * math.cos(math.radians(d)), L - c + c * math.sin(math.radians(d))) for d in range(0, 91, 15)]
        O += [(-x, z) for x, z in O[::-1]] + [(-w0 + 0.08 - 0.08 * math.cos(math.radians(d)), 0.08 - 0.08 * math.sin(math.radians(d))) for d in range(0, 91, 30)]
        O += [(w0 - 0.08 + 0.08 * math.sin(math.radians(d)), 0.08 - 0.08 * math.cos(math.radians(d))) for d in range(0, 91, 30)]

        def ray(kk):
            q = _pivot(kk, "ray", (0, 0, r0), lambda c: _bevel(_prism(c, O, 0.12, col, "xz", 0.0, 0.9, 0.14), 0.03))
            S = []
            for f in list(range(1, 21)) + list(range(22, 151, 2)):
                t = _ease((f - 1 - 0.25 * (i * 5 % 8)) / 12.0)
                u = _ease((f - 16) / 12.0) * math.sin(TAU * (f - 16) / 48.0 + (0 if i % 2 else math.pi))
                g = t * (1 + 0.08 * math.sin(math.pi * t)) * (1 + 0.05 * u)
                S.append((f, (min(1.0, 0.45 + 0.55 * t), 1, g) if g > 0.06 else _s3(0.0)))
            _keys(q, "scale", S, "LINEAR")
        _pivot(k, "rays", (0, 0.10 * (i % 2), 0), ray, rot=(0, a, 0))


# ================================================================== 구름, 시험지, 별, 박수, 김
def zt_cloud(k):
    """인물 뒤를 천천히 지나는 뭉게구름 두 줄 (48 반복, 192 까지 이어짐, 화면 오른쪽으로 흐름. 폭 24, z 1~10, 모두 y -4 뒤). 원점 = 바닥 가운데."""
    def cloud(kk, s, seed):
        r = random.Random(seed)
        B = [(0, 0, 0.35, 1.05), (0.95, 0.05, 0.12, 0.80), (-1.0, 0, 0.10, 0.84), (1.65, 0, -0.10, 0.52), (-1.72, 0, -0.10, 0.55), (0.42, 0.1, 0.72, 0.72), (-0.45, 0, 0.62, 0.66)]
        B = [(x * s, y * s, (z + r.uniform(-0.12, 0.16)) * s, R * r.uniform(0.86, 1.12) * s, 0.72 * R * s, R * s * (0.92 if z > 0 else 0.8)) for x, y, z, R in B]
        ob = _blob(kk, B, "#ffffff", voxel=0.10 * s, smooth=8, rough=1.0, emit=0.16)
        _paint(ob, lambda x, y, z: _ramp([(-0.75, "#a9cfec"), (-0.25, "#cfe5f5"), (0.4, "#eef5fb"), (1.3, "#fbfcfd")], z / s), rough=1.0, emit=0.16)
    for row, (y, z, s, gap, off) in enumerate(((-5.0, 2.4, 1.05, 6.0, 0.0), (-7.0, 7.6, 1.25, 8.0, 3.1))):
        loops, m, W = 4, int(24 / gap) + 1, 12.0
        for j in range(-loops, m):
            def st(u):
                x = W - off * 0 - gap * (j + u) - off
                e = _ease((W - abs(x)) / 1.6) if abs(x) < W else 0.0
                return (max(-W, min(W, x)), y, z + (0.0, 0.7, -0.5)[(j + loops) % 3] + 0.12 * math.sin(TAU * (0.5 * u + 0.3 * j))), _s3(_cut0(e, 0.3))
            U = [f / 48.0 for f in range(0, 48 * loops + 1, 4)]
            if not any(st(u)[1][0] > 0 for u in U):
                continue
            p = _pivot(k, "cloud", (0, 0, 0), lambda kk: cloud(kk, s * (1.0, 0.8, 1.12)[(j + loops) % 3], (j + loops) % 3 + 3 * row))
            _keys(p, "location", [(1 + 48 * u, st(u)[0]) for u in U], "LINEAR")
            _keys(p, "scale", [(1 + 48 * u, st(u)[1]) for u in U], "LINEAR")


def _sheet(kk, s, red=False):
    """시험지 한 장 (앞뒤 같은 무늬, 원점 = 가운데, 폭 1.0 s, 높이 1.25 s)."""
    pr = lambda w, h, r, th, c, em=0.10: _bevel(_prism(kk, [(x * s, z * s) for x, z in _round_rect(w, h, r)], th, c, "xz", 0.0, 0.9, em), 0.012)
    pr(0.50, 0.625, 0.06, 0.07, PEDGE)
    pr(0.44, 0.565, 0.04, 0.16, PAPER)
    for z, w in ((0.30, 0.17), (0.02, 0.22), (-0.26, 0.19)):
        _bevel(kk.box((2 * w * s, 0.25, 0.085 * s), (-0.10 * s, 0, z * s), PLINE, rough=0.9, bevel=0.0), 0.02)
        G._prism(kk, [(0.27 * s + 0.075 * s * math.cos(TAU * j / 24), z * s + 0.075 * s * math.sin(TAU * j / 24)) for j in range(24)], 0.25, "#8fb7d6", "xz", 0.0, 0.9, 0.05)


def _papers(k, items):
    for i, (x0, y0, z0, s, ph) in enumerate(items):
        sg = 1 if i % 2 else -1
        _rise(k, "paper", lambda kk: _sheet(kk, s), 48, ph,
              lambda q: (x0 + sg * 0.75 * math.sin(TAU * q + 0.7 * i), y0, max(0.9, z0 - 4.6 * q + 0.22 * math.cos(2 * TAU * q))), lambda q: _bump(q, 0.16, 0.18), n=48,
              rot=lambda q: (16 + 20 * math.sin(TAU * q + i), sg * 26 * math.cos(TAU * q + 0.7 * i), 26 * math.sin(TAU * q + 2.0 * i)))


def zt_paper(k):
    """흩날리며 내려오는 시험지 여덟 장 (48 반복, 폭 12, z 0.5~11.5, 인물 뒤: 모두 y -1.8~-5). 원점 = 바닥 가운데."""
    c = ((-4.9, 0.0), (1.5, 0.27), (-1.8, 0.52), (4.8, 0.76))    # 네 줄, 줄마다 위아래 두 장 (서로 안 겹침)
    _papers(k, [(x + (0.0, 0.5)[t], -2.6 - 1.1 * t - 0.3 * i, (11.0, 6.0)[t] + 0.35 * (i % 2), 1.4 + 0.12 * ((i + t) % 3), (ph + 0.13 * t) % 1.0) for i, (x, ph) in enumerate(c) for t in (0, 1)])


def zt_paperf(k):
    """인물 앞에 드문드문 내려오는 시험지 셋 (48 반복, 폭 11, 가운데 폭 4 는 비움, z 0.5~11, y 2~4). 원점 = 바닥 가운데."""
    _papers(k, [(3.9, 2.8, 10.0, 1.35, 0.0), (-4.1, 3.2, 8.2, 1.5, 0.36), (3.6, 3.4, 5.8, 1.4, 0.7)])


def zt_stars(k):
    """누나의 빨간 작은 별 여섯이 살랑이며 떠오름 (48 반복, 폭 5, 높이 5, 앞뒤 1). 원점 = 떠오르기 시작하는 자리 가운데 (시험지나 손 위)."""
    for i in range(6):
        x0 = (0.3, -1.5, 1.6, -0.6, 1.0, -2.1)[i]
        R = (0.40, 0.34, 0.36, 0.30, 0.33, 0.31)[i]
        _rise(k, "star", lambda kk: _puffy_star(kk, R, "#e0322f", "#ff6f62", emit=0.25), 48, i / 6.0,
              lambda q: (x0 * (0.55 + 0.6 * q) + 0.22 * math.sin(TAU * q + 1.3 * i), 0.25 * (i % 3) - 0.25, 0.3 + 4.2 * q), lambda q: _bump(q, 0.2, 0.24), n=48,
              rot=lambda q: (0, 24 * math.sin(TAU * q + i), 0))


def _palm(kk, sg):
    """박수 치는 손 하나 (손바닥이 x 0 쪽, 손끝 위, 하늘색 소매)."""
    s = sg
    B = [(s * 0.30, 0, -0.02, 0.28, 0.15, 0.30), (s * 0.02, 0.03, 0.06, 0.13, 0.10, 0.11), (s * -0.05, 0.04, 0.16, 0.095, 0.09, 0.14)]
    B += [(s * x, 0, z, 0.085, 0.11, 0.25) for x, z in ((0.105, 0.36), (0.235, 0.43), (0.365, 0.42), (0.49, 0.34))]
    _blob(kk, B, "#ffc49c", voxel=0.026, smooth=3, rough=0.75, emit=0.05)
    G._lathe(kk, [(0, -0.60), (0.24, -0.60), (0.29, -0.55), (0.29, -0.33), (0.24, -0.27), (0, -0.27)], "#5fa9dc", center=(s * 0.32, 0, 0), sides=40, rough=0.8)


def zt_clap(k):
    """짝짝짝 박수: 손 세 쌍이 박자를 맞춰 치고 노란 획이 톡톡 (48 반복 = 네 번 침, 폭 6.4, 높이 2.6, 앞뒤 1). 원점 = 아래 가운데 (화면 아래쪽 인물 앞에 놓음)."""
    for i, (x, z, sc, ph) in enumerate(((0.0, 1.15, 1.25, 0.0), (2.35, 0.95, 1.05, 0.34), (-2.35, 0.95, 1.05, 0.67))):
        def pair(kk):
            g = lambda u: abs(math.sin(math.pi * (4 * u + ph))) ** 0.8        # 0 = 손이 만남
            for sg in (1, -1):
                h = _pivot(kk, "hand", (0, 0, 0), lambda c: _palm(c, sg))
                _cyc(h, "location", lambda u: (sg * (-0.10 + 0.42 * g(u)), 0.17 * sg, 0), 48, step=1)
                _cyc(h, "rotation_euler", lambda u: (0, -sg * (24 - 10 * g(u)), 0), 48, step=1, deg=True)
            for a in (-52, 0, 52):
                t = _pivot(kk, "tick", (0, 0, 0), lambda c: _tube(c, _line((0, 0, 0), (0, 0, 0.26)), [0.06, 0.075, 0.08, 0.085], "#ffc93c", n=4, sides=18, rough=0.5, emit=0.3))
                d = (math.sin(math.radians(a)), 0, math.cos(math.radians(a)))

                def c4(u):                                       # 만난 뒤 지난 시간 0..1
                    return (4 * u + ph) % 1.0
                _cyc(t, "scale", lambda u: _s3(_cut0(_ease(c4(u) / 0.12) * (1 - _ease((c4(u) - 0.36) / 0.24)), 0.45)), 48, step=1)
                _cyc(t, "location", lambda u: (d[0] * (0.62 + 0.30 * min(1, c4(u) / 0.6)), 0.05, 0.32 + d[2] * (0.62 + 0.30 * min(1, c4(u) / 0.6))), 48, step=1)
                t.rotation_euler = (0, math.radians(a), 0)
        _pivot(k, "clap", (x, 0.3 * (i == 0), z), pair, rot=(0, (0, 9, -9)[i], 0), scale=sc)


def zt_steam(k):
    """기계에서 퐁퐁 나오는 김 뭉치 (48 반복, 폭 3.2, 앞뒤 1.6, 높이 4.6). 원점 = 김이 나오는 구멍."""
    for i in range(7):
        R = (0.46, 0.38, 0.52, 0.40, 0.48, 0.36, 0.44)[i]
        x0 = (0.2, -0.7, 0.8, -0.2, -1.0, 1.05, 0.4)[i]
        _rise(k, "puff_steam", lambda kk: _puff(kk, R, ("#f3f6fa", "#e3ecf4")[i % 2], i), 48, i / 7.0,
              lambda q: (x0 * (0.15 + 0.95 * q) + 0.12 * math.sin(TAU * q + i), 0.3 * ((i % 3) - 1), 0.1 + 3.9 * q ** 0.85), lambda q: (0.55 + 0.5 * q) * _bump(q, 0.18, 0.4), n=48)


# ------------------------------------------------------------------ 목록
NAMES = ("zt_word_goguma zt_word_subak zt_sweet zt_melon zt_burst zt_cloud zt_paper zt_paperf zt_stars zt_clap zt_steam").split()
_SHADOW = ("zt_sweet", "zt_melon")                               # 바닥이나 손 위에 놓이는 것만 그림자가 있음


def _build(name):
    fn = G._clean(globals()[name])

    def b(k):
        fn(k)
        if name not in _SHADOW:
            for o in k.root.children_recursive:
                o.visible_shadow = False
    b.__doc__ = fn.__doc__
    return b


BUILDERS = {n: _build(n) for n in NAMES}
SIZES = {
    "zt_word_goguma": dict(size=(5.1, 0.8, 3.7)), "zt_word_subak": dict(size=(5.1, 0.8, 3.7)), "zt_sweet": dict(size=(2.6, 1.3, 2.1)), "zt_melon": dict(size=(2.7, 1.5, 2.6)), "zt_burst": dict(size=(13.0, 0.4, 13.0)),
    "zt_cloud": dict(size=(24.0, 4.0, 10.0)), "zt_paper": dict(size=(12.0, 3.6, 11.5)), "zt_paperf": dict(size=(11.0, 2.0, 11.0)), "zt_stars": dict(size=(5.0, 1.0, 5.0)), "zt_clap": dict(size=(6.4, 1.2, 2.6)), "zt_steam": dict(size=(3.2, 1.6, 4.6)),
}

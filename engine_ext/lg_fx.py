# -*- coding: utf-8 -*-
"""43편 "레벨 1만 뽑는 길드" 효과(꽃잎, 바람, 날아가는 용사, 그림자, 고리, 레벨업, 불꽃놀이 등). 전부 직접 모델링 (2026-12, 상업용 OK). 실제 작품의 디자인을 닮지 않은 창작 모양.

kingdom_props 끝에서 BUILDERS / SIZES 에 합쳐 proplib 에서 쓴다 (lg_fx_install.py).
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


INK = "#2f3a63"
SKIN = "#f2c29c"
LEAF, STEM = "#8cc63f", "#5e9a34"


def _puffy(k, O, th, col, hi, rough=0.45, emit=0.25, y=0.0):
    """윤곽 O(가운데에서 다 보이는 꼴, 반시계)를 앞뒤로 볼록하게 부풀린 덩어리."""
    import bmesh
    n, m = len(O), 10
    bm = bmesh.new()
    for sg in (1, -1):
        c = bm.verts.new((0, y + sg * th, 0))
        prev = None
        for j in range(1, m + 1):
            q = j / m
            q = math.sin(0.5 * math.pi * q)
            ring = [bm.verts.new((px * q, y + sg * th * math.sqrt(max(0.0, 1 - q ** 2.4)), pz * q)) for px, pz in O]
            for i in range(n):
                f = (c, ring[i], ring[(i + 1) % n]) if prev is None else (prev[i], ring[i], ring[(i + 1) % n], prev[(i + 1) % n])
                bm.faces.new(f)
            prev = ring
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = k._ob(bm, col, (0, 0, 0), (0, 0, 0), rough, emit, 0.0, True)
    zs = [p[1] for p in O]
    a, b = min(zs), max(zs)
    return _paint(ob, lambda x, yy, z: _ramp([(0.0, col), (0.45, col), (1.0, hi)], (z - a) / (b - a)), rough=rough, emit=emit)


def _petal(kk, R, col="#ffd23c", hi="#fff08a"):
    """통통한 유채 꽃잎 하나 (끝이 살짝 팬 둥근 잎)."""
    O = []
    for i in range(48):
        a = TAU * i / 48
        r = 0.80 + 0.20 * math.sin(a) - 0.16 * math.exp(-((math.degrees(a) - 90) / 17.0) ** 2)
        O.append((R * 0.80 * r * math.cos(a), R * 1.05 * r * math.sin(a) + 0.10 * R))
    _puffy(kk, O, 0.17 * R, col, hi, emit=0.18)


def _petals(k, items, drop, side):
    for i, (x0, y0, z0, R, ph) in enumerate(items):
        sg = 1 if i % 2 else -1
        _rise(k, "petal", lambda kk: _petal(kk, R, ("#ffd23c", "#ffc52e", "#ffe066")[i % 3]), 48, ph,
              lambda q: (x0 - side * (q - 0.5) + 0.40 * math.sin(TAU * q + i), y0, max(0.45, z0 - drop * q + 0.18 * math.cos(2 * TAU * q + i))), lambda q: _bump(q, 0.16, 0.18), n=48,
              rot=lambda q: (24 + 38 * math.sin(TAU * q + 1.7 * i), sg * 150 * q + 47 * i, 40 * math.sin(TAU * q + 2.0 * i)))


def lg_petal(k):
    """노란 유채 꽃잎이 바람에 비스듬히 흩날림 (48 반복, 폭 12, z 0.5~11.5, 인물 뒤: 모두 y -1.8~-4.8, 화면 오른쪽으로 흐름). 원점 = 바닥 가운데."""
    it = []
    for i in range(20):
        it.append((-5.6 + 11.2 * ((i * 0.618 + 0.10) % 1.0), -2.0 - 2.7 * ((i * 0.37) % 1.0), 3.0 + 8.4 * ((i * 0.7549 + 0.3) % 1.0), 0.46 + 0.06 * (i % 3), (i * 0.283) % 1.0))
    _petals(k, it, 3.0, 2.4)


def lg_petalf(k):
    """인물 앞에 드문드문 날리는 유채 꽃잎 셋 (48 반복, 폭 10, 가운데 폭 3.4 는 비움, y 2~3.5, z 0.5~10). 원점 = 바닥 가운데."""
    _petals(k, [(3.8, 2.4, 9.4, 0.56, 0.0), (-3.8, 3.0, 7.0, 0.60, 0.36), (3.6, 3.4, 4.8, 0.52, 0.7)], 3.2, 1.4)


# ================================================================== 바람 줄기
def lg_wind(k):
    """끝이 동그랗게 말린 굵은 바람 줄기 넷이 화면 오른쪽으로 휙휙 지나감 (48 반복, 폭 13, z 1~9, 모두 y -1.5~-3). 원점 = 바닥 가운데. 반대로 불리려면 yaw 180 (그러면 y 1.5~3 앞쪽)."""
    def gust(kk, L, curl, up):
        P_, R_ = [], []
        for j in range(13):
            u = j / 12.0
            P_.append((L * (1 - u), 0, 0.24 * math.sin(TAU * 0.8 * u)))
            R_.append(0.05 + 0.20 * _ease(u / 0.75))
        z1 = P_[-1][2]
        for j in range(1, 23):                                   # 앞머리가 안으로 말림
            a = math.radians(-90 - 17.5 * j)
            r = curl * (1 - 0.62 * j / 22.0)
            P_.append((r * math.cos(a) - 0.10, 0.012 * j, up * (curl + r * math.sin(a)) + z1))
            R_.append(0.25 - 0.13 * j / 22.0)
        _tube(kk, P_, R_, "#f1f7f4", n=2, sides=20, rough=0.9, emit=0.25)
    for i, (z, L, c, up, y, ph) in enumerate(((7.9, 4.6, 0.95, 1, -2.2, 0.0), (5.6, 3.6, 0.80, -1, -1.7, 0.5), (3.2, 4.4, 0.90, 1, -2.8, 0.26), (1.7, 3.2, 0.70, -1, -1.9, 0.76))):
        p = _pivot(k, "gust", (0, 0, 0), lambda kk: gust(kk, L, c, up))
        LO, SC = [], []
        for f in range(1, 50):
            q = (((f - 1) % 48) / 48.0 + ph) % 1.0
            s = _bump(q, 0.22, 0.20)
            LO.append((f, (5.0 - 9.6 * q, y, z + 0.22 * math.sin(TAU * q + i))))
            SC.append((f, (s * (0.75 + 0.35 * math.sin(math.pi * q)), s, s)))
        _keys(p, "location", LO, "LINEAR", cyc=True)
        _keys(p, "scale", SC, "LINEAR", cyc=True)


# ================================================================== 날아가는 용사 셋
def _hero(k, armor, dark, plume, kind):
    """단순한 용사 인형 (키 2.7, 원점 = 몸 가운데, 앞 = +y, 배 평평). 팔다리를 활짝 벌림."""
    bx = lambda kk, dim, loc, col, rot=(0, 0, 0), b=0.08: _bevel(kk.box(dim, loc, col, rot=rot, rough=0.55, bevel=0.0), b)
    bx(k, (1.00, 0.54, 0.96), (0, 0, 0), armor)
    for s in (1, -1):
        def arm(kk):
            bx(kk, (0.36, 0.40, 0.62), (0, 0, 0.32), dark)
            bx(kk, (0.29, 0.28, 0.28), (0, 0, 0.75), SKIN, b=0.07)
        _pivot(k, "arm", (s * 0.56, 0, 0.28), arm, rot=(0, s * 58, 0))

        def leg(kk):
            bx(kk, (0.40, 0.44, 0.60), (0, 0, -0.32), dark)
            bx(kk, (0.50, 0.54, 0.26), (0, 0.11, -0.73), armor)
        _pivot(k, "leg", (s * 0.26, 0, -0.46), leg, rot=(0, -s * 26, 0))
        k.sphere(0.27, (s * 0.52, 0, 0.45), armor, scale=(1.0, 1.08, 0.7), rough=0.5)
    G._lathe(k, [(0, 0.52), (0.36, 0.52), (0.45, 0.58), (0.47, 0.70), (0.47, 1.12), (0.40, 1.24), (0, 1.26)], SKIN, sides=48, rough=0.7)
    G._lathe(k, [(0, 1.56), (0.20, 1.53), (0.40, 1.42), (0.53, 1.24), (0.56, 1.10), (0.56, 1.02), (0.44, 1.00), (0, 1.00)], armor, sides=48, rough=0.45)
    if kind == 0:                                                # 깃털 볏
        _tube(k, [(0, 0.16, 1.60), (0, 0.0, 1.78), (0, -0.28, 1.84), (0, -0.52, 1.62)], [0.09, 0.15, 0.16, 0.09], plume, n=6, sides=20, rough=0.8)
    elif kind == 1:                                              # 둥근 방울
        k.sphere(0.17, (0, 0, 1.64), plume, rough=0.7)
    else:                                                        # 양옆 둥근 귀 장식
        for s in (1, -1):
            _tube(k, [(s * 0.50, 0, 1.20), (s * 0.70, 0, 1.36), (s * 0.70, 0, 1.60)], [0.12, 0.12, 0.09], plume, n=5, sides=18, rough=0.7)
    for s in (1, -1):                                            # 놀란 동그란 눈
        k.sphere(0.115, (s * 0.175, 0.42, 0.86), "#ffffff", scale=(1, 0.5, 1.15), rough=0.5)
        k.sphere(0.06, (s * 0.175, 0.50, 0.86), "#2a2233", scale=(1, 0.5, 1.1), rough=0.5)
    k.sphere(0.10, (0, 0.45, 0.65), "#7a2b2b", scale=(1.1, 0.4, 0.9), rough=0.7)


def lg_fly(k):
    """용사 셋이 빙글빙글 돌며 먼 하늘로 날아가고 끝에 별이 반짝 (1 -> 24, 25 부터 안 보임. 원점 = 바닥 가운데에서 떠올라 폭 9, 높이 13, y -11 까지 멀어짐)."""
    for i, (x0, y0, x1, z1, y1, tw, f0, c) in enumerate(((0.0, 0.7, 0.6, 12.0, -11.0, 400, 1, ("#e8b53a", "#b98322", "#c8323c", 0)), (2.45, -0.2, 4.2, 9.8, -9.5, -360, 2, ("#6f93c8", "#47659a", "#f3e6c8", 1)), (-2.45, -0.2, -3.9, 10.6, -10.0, 420, 3, ("#d06a5a", "#97443c", "#f0c24a", 2)))):
        p = _pivot(k, "flyer", (0, 0, 0), lambda kk: _hero(kk, *c))
        L, S, Q = [], [], []
        for f in range(1, 26):
            t = min(1.0, max(0.0, (f - f0) / (21.0 - f0)))
            e = 1 - (1 - t) ** 1.7
            L.append((f, (x0 + (x1 - x0) * e, y0 + (y1 - y0) * e, 1.55 + (z1 - 1.55) * e + 0.5 * math.sin(math.pi * t))))
            s = (1.0 - 0.52 * _ease(t)) * (1 - _ease((t - 0.84) / 0.16))
            S.append((f, _s3(_cut0(s, 0.16) if f < 22 else 0.0)))
            Q.append((f, (20 * math.sin(3 * t + i) - 24 * t, tw * e, 26 * math.sin(4 * t + 2 * i))))
        _keys(p, "location", L, "LINEAR")
        _keys(p, "scale", S, "LINEAR")
        _keys(p, "rotation_euler", Q, "LINEAR", deg=True)
        g = _pivot(k, "glint", (x1, y1 + 0.3, z1), lambda kk: _spark_shape(kk, 1.35, "#fff3b0", 0.5, th=0.14))
        fs = 19 + i * 0.7
        _keys(g, "scale", [(f, _s3(_cut0(_ease((f - fs + 1) / 2.0) * (1 - _ease((f - fs - 1.6) / 2.6)), 0.2) if f < 25 else 0.0)) for f in range(1, 26)], "LINEAR")
        _keys(g, "rotation_euler", [(f, (0, 5 * (f - 18), 0)) for f in range(1, 26)], "LINEAR", deg=True)


# ================================================================== 덮쳐 오는 그림자
def lg_shadow(k):
    """귀 둘과 떡잎 두 장이 난 괴물의 큰 그림자가 뒤에서 앞으로 바닥을 덮어 옴 (1 -> 24 뒤 멈춤, 폭 15, 길이 19, 판은 z 0.08~0.16). 원점 = 그림자 뿌리(괴물 발밑), 앞(+y)으로 19 까지 뻗음."""
    O = [(-4.6, 0.0), (4.6, 0.0)]
    O += [(4.6 + 2.6 * math.sin(math.pi * 0.5 * u), 6.5 * u) for u in [j / 10.0 for j in range(1, 11)]]                      # 몸
    O += [(7.2 - 0.7 * u ** 2, 6.5 + 5.2 * u) for u in [j / 8.0 for j in range(1, 9)]]                                             # 볼
    O += [(5.75 + 1.75 * math.cos(math.radians(a)), 14.0 + 2.1 * math.sin(math.radians(a))) for a in range(-60, 151, 15)]        # 둥근 귀
    O += [(3.6, 14.75), (2.7, 15.0), (1.8, 15.15), (0.9, 15.25)]
    R_ = O[2:]
    O = O + [(0.42, 15.9)] + [(-0.42, 15.9)] + [(-x, y) for x, y in R_[::-1]]
    leaf = []
    for sg in (1, -1):
        L = []
        for j in range(40):
            a = TAU * j / 40
            u, v = 2.15 * math.cos(a), 0.98 * math.sin(a) * (1 - 0.22 * math.cos(a))
            t = math.radians(90 - sg * 42)
            cx, cy = sg * 1.75, 17.45
            L.append((cx + u * math.cos(t) - v * math.sin(t), cy + u * math.sin(t) + v * math.cos(t)))
        leaf.append(L)

    def b(kk):
        _shade(kk, O + [], 0.08)
        for i, L in enumerate(leaf):
            _shade(kk, L, 0.08 + 0.04 * (i + 1))
    p = _pivot(k, "shade", (0, 0, 0), b)
    S = []
    for f in range(1, 25):
        t = _ease((f - 1) / 23.0)
        S.append((f, (0.72 + 0.28 * t, 0.03 + 0.97 * t, 1) if f > 1 else _s3(0.0)))
    _keys(p, "scale", S, "LINEAR")


def _shade(kk, O, z):
    import bmesh
    bm = bmesh.new()
    f = bm.faces.new([bm.verts.new((x, y, z)) for x, y in O])
    f.normal_update()
    if f.normal.z < 0:
        bmesh.ops.reverse_faces(bm, faces=[f])
    bmesh.ops.triangulate(bm, faces=bm.faces)
    kk._ob(bm, "#3a3654", (0, 0, 0), (0, 0, 0), 1.0, 0.0, 0.0, False)


# ================================================================== 커질 때 고리, 작아질 때 퐁
def lg_ring(k):
    """커질 때 바닥을 따라 퍼지는 통통한 고리 (1 -> 14, 15 부터 안 보임. 지름 3 에서 11 로, 높이 0.6). 원점 = 커지는 것의 바닥 가운데. 크기에 맞춰 scale."""
    n = 16
    for r_, (f0, R0, R1, w, col) in enumerate(((1, 1.6, 5.4, 0.92, "#ffe49a"), (3, 1.2, 4.0, 0.66, "#a996ee"))):
        for i in range(n):
            a = TAU * (i + 0.5 * r_) / n
            d = _pivot(k, "arc", (0, 0, 0), lambda kk: _tube(kk, [(-w * 0.62, -0.10, 0), (0, 0.05, 0), (w * 0.62, -0.10, 0)], [0.13, 0.22, 0.13], col, n=6, sides=20, rough=0.7, emit=0.3))
            d.rotation_euler = (0, 0, a - math.pi / 2)
            L, S = [], []
            for f in range(1, 16):
                t = min(1.0, max(0.0, (f - f0) / (14.0 - f0)))
                R = R0 + (R1 - R0) * (1 - (1 - t) ** 1.8)
                s = _ease((f - f0 + 1) / 2.5) * (1 - _ease((t - 0.5) / 0.5))
                L.append((f, (R * math.cos(a), R * math.sin(a), 0.32 + 0.10 * r_)))
                S.append((f, (s * (0.55 + 0.75 * t), s, s) if s > 0.22 and f < 15 else _s3(0.0)))
            _keys(d, "location", L, "LINEAR")
            _keys(d, "scale", S, "LINEAR")


def lg_poof(k):
    """작아질 때 퐁 터지는 뭉치와 작은 별 (1 -> 12, 13 부터 안 보임. 지름 5). 원점 = 뭉치 가운데 (바닥에 놓으면 z 1.2 쯤)."""
    n = 9
    for i in range(n):
        a = TAU * i / n + 0.2
        R = (0.92, 0.74, 0.84)[i % 3]
        p = _pivot(k, "puff", (0, 0, 0), lambda kk: _puff(kk, R, ("#f4eefb", "#d9cdf4", "#fff4dc")[i % 3], i))
        L, S = [], []
        for f in range(1, 14):
            t = min(1.0, (f - 1) / 11.0)
            e = 1 - (1 - t) ** 2.4
            L.append((f, ((0.35 + 1.55 * e) * math.cos(a), 0.35 * ((i % 3) - 1), (0.30 + 1.40 * e) * math.sin(a))))
            s = _ease((f + 0.4) / 3.0) * (1 - _ease((t - 0.42) / 0.58))
            S.append((f, _s3(_cut0(s, 0.26) if f < 13 else 0.0)))
        _keys(p, "location", L, "LINEAR")
        _keys(p, "scale", S, "LINEAR")
    for i in range(5):
        a = TAU * i / 5 + math.pi / 2
        p = _pivot(k, "bit", (0, 0, 0), lambda kk: _puffy_star(kk, 0.30, "#ffcf4a", "#ffe99a", emit=0.35))
        L, S, Q = [], [], []
        for f in range(1, 14):
            t = min(1.0, max(0.0, (f - 2) / 10.0))
            e = 1 - (1 - t) ** 2.0
            L.append((f, ((0.6 + 2.1 * e) * math.cos(a), 0.9, (0.6 + 2.0 * e) * math.sin(a))))
            S.append((f, _s3(_cut0(_ease((f - 1) / 3.0) * (1 - _ease((t - 0.6) / 0.4)), 0.3) if f < 13 else 0.0)))
            Q.append((f, (0, 90 * e * (1 if i % 2 else -1), 0)))
        _keys(p, "location", L, "LINEAR")
        _keys(p, "scale", S, "LINEAR")
        _keys(p, "rotation_euler", Q, "LINEAR", deg=True)


def lg_ding(k):
    """레벨업: 사람 둘레로 금빛 줄기가 솟고 별이 튀어 오름 (1 -> 16, 17 부터 안 보임. 폭 5, 높이 7). 원점 = 사람 발. 얼굴 앞은 비움."""
    for i in range(10):
        a = TAU * (i + 0.5) / 10
        h = (1.9, 1.3)[i % 2]
        x, y = 1.95 * math.cos(a), 1.35 * math.sin(a)
        p = _pivot(k, "beam", (0, 0, 0), lambda kk: _tube(kk, _line((0, 0, 0), (0, 0, h)), [0.12, 0.15, 0.15, 0.12], ("#ffc93c", "#ffe48a")[i % 2], n=4, sides=20, rough=0.5, emit=0.4))
        f0 = 1 + (i * 3 % 10) * 0.35
        L, S = [], []
        front = y > 0.3 and abs(x) < 1.4
        for f in range(1, 18):
            t = min(1.0, max(0.0, (f - f0) / (15.5 - f0)))
            e = 1 - (1 - t) ** 1.7
            L.append((f, (x, y, 0.25 + ((1.6 if front else 4.4)) * e)))
            s = _ease((f - f0 + 1) / 3.0) * (1 - _ease((t - 0.55) / 0.45))
            S.append((f, (min(1, 0.3 + s) if s > 0.24 and f < 17 else 0.0, min(1, 0.3 + s) if s > 0.24 and f < 17 else 0.0, s if s > 0.24 and f < 17 else 0.0)))
        _keys(p, "location", L, "LINEAR")
        _keys(p, "scale", S, "LINEAR")
    for i, (x, z, R) in enumerate(((0.0, 6.5, 0.52), (1.45, 6.0, 0.42), (-1.45, 6.0, 0.42), (2.35, 4.7, 0.34), (-2.35, 4.7, 0.34))):
        p = _pivot(k, "star", (0, 0, 0), lambda kk: _puffy_star(kk, R, "#ffc93c", "#ffeb9c", emit=0.4))
        L, S, Q = [], [], []
        for f in range(1, 18):
            t = min(1.0, max(0.0, (f - 2 - 0.4 * i) / 11.0))
            e = 1 - (1 - t) ** 2.2
            L.append((f, (x * (0.45 + 0.55 * e), 0.5, 3.4 + (z - 3.4) * e if abs(x) > 1 else 5.4 + (z - 5.4) * e)))
            S.append((f, _s3(_cut0(_ease((f - 1 - 0.4 * i) / 3.0) * (1 - _ease((f - 12.0) / 4.0)), 0.28) if f < 17 else 0.0)))
            Q.append((f, (0, (1 if x >= 0 else -1) * 72 * (1 - e), 0)))
        _keys(p, "location", L, "LINEAR")
        _keys(p, "scale", S, "LINEAR")
        _keys(p, "rotation_euler", Q, "LINEAR", deg=True)


# ================================================================== 하트, 불꽃놀이, 간질간질
def _heart(kk, R, col="#f2607a", hi="#ffa3b0"):
    O = []
    for i in range(72):
        t = TAU * i / 72
        O.append((R * math.sin(t) ** 3, -R * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / -16.5))
    O = [(x, z + 0.10 * R) for x, z in O][::-1]
    _puffy(kk, O, 0.36 * R, col, hi, emit=0.25)


def lg_hearts(k):
    """작은 하트 넷이 살랑이며 떠오름 (48 반복, 폭 3.4, 높이 4, 앞뒤 0.8). 원점 = 떠오르기 시작하는 자리."""
    for i in range(4):
        x0, R = (1.0, -1.0, 0.65, -0.65)[i], (0.44, 0.36, 0.38, 0.34)[i]
        _rise(k, "heart", lambda kk: _heart(kk, R, ("#f2607a", "#ff8a9c")[i % 2], ("#ffa3b0", "#ffc2ca")[i % 2]), 48, i / 4.0,
              lambda q: (x0 * (0.5 + 0.7 * q) + 0.20 * math.sin(TAU * q + 1.5 * i), 0.3 * (i % 2) - 0.15, 0.3 + 3.2 * q), lambda q: _bump(q, 0.2, 0.24), n=48,
              rot=lambda q: (0, 14 * math.sin(TAU * q + i), 0))


def lg_fire(k):
    """밤하늘에 차례로 피는 불꽃놀이 다섯 송이 (48 반복, 폭 16, z 8~17, 앞뒤 2). 원점 = 바닥 가운데 (인물과 세트 뒤 멀리 놓음). 굵은 방울이라 반짝임 없음."""
    C = (("#ff6f61", "#ffc49a"), ("#ffd04a", "#fff0a8"), ("#6fc7f0", "#c8ecfb"), ("#9adf6a", "#dcf5b4"), ("#f08ac8", "#fbd0e8"))
    for b, (x, z, R, ph) in enumerate(((0.3, 14.0, 2.9, 0.0), (5.2, 11.8, 2.4, 0.42), (-5.0, 12.4, 2.5, 0.22), (2.9, 9.6, 1.8, 0.78), (-2.4, 9.4, 1.7, 0.60))):
        for ring, (n, rr, w) in enumerate(((12, 1.0, 0.25), (7, 0.50, 0.21))):
            for i in range(n):
                a = TAU * (i + 0.5 * ring) / n

                def tr(q):                                       # q: 0 터짐 .. 0.62 사라짐
                    t = min(1.0, q / 0.62)
                    e = 1 - (1 - t) ** 2.6
                    return t, R * rr * (0.10 + 0.90 * e)
                _rise(k, "spark", lambda kk: _tube(kk, _line((0, 0, -0.30 * R / 2.4), (0, 0, 0.30 * R / 2.4)), [w * 0.55, w * 0.85, w, w], C[b][ring], n=4, sides=18, rough=0.6, emit=0.6), 48, (1 - ph) % 1.0,
                      lambda q: (x + tr(q)[1] * math.cos(a), 0.35 * (b % 3 - 1), z + tr(q)[1] * math.sin(a) - 0.9 * tr(q)[0] ** 2),
                      lambda q: _cut0(_ease(q / 0.06) * (1 - _ease((q - 0.34) / 0.28)), 0.34), n=48, rot=lambda q: (0, 90 - math.degrees(a), 0))
        tt = lambda q: (q - 0.80) / 0.20                        # 터지기 전 올라가는 꼬리
        _rise(k, "trail", lambda kk: _tube(kk, _line((0, 0, -0.55), (0, 0, 0.1)), [0.08, 0.14, 0.19, 0.20], "#ffe9b0", n=4, sides=18, rough=0.6, emit=0.6), 48, (1 - ph) % 1.0,
              lambda q: (x + 0.12 * math.sin(9 * q), 0.35 * (b % 3 - 1), z - 4.2 * (1 - max(0.0, tt(q))) ** 1.6), lambda q: _cut0(_ease(tt(q) / 0.25) * (1 - _ease((tt(q) - 0.8) / 0.2)) if tt(q) > 0 else 0.0, 0.3), n=48)


def _feather(kk, s, col, hi):
    """통통한 깃털 (끝이 위, 원점 = 깃대 아래, 길이 2.5). 넓은 잎 꼴에 가장자리 골 넷."""
    O, m = [], 60
    for i in range(m):
        a = TAU * i / m
        d = math.degrees(a) % 360
        w = 1.0
        for c0 in (205, 330, 15, 160):
            w -= 0.20 * math.exp(-(((d - c0 + 180) % 360 - 180) / 6.5) ** 2)
        O.append((0.48 * w * math.cos(a) * (1 - 0.20 * math.sin(a)) + s * 0.16 * max(0.0, math.sin(a)) ** 2, 0.98 * (0.35 + 0.65 * w) * math.sin(a)))
    _pivot(kk, "vane", (0, 0, 1.50), lambda q: _puffy(q, O, 0.15, col, col, rough=0.9, emit=0.12))
    _tube(kk, [(0, 0, 0), (0, 0, 0.6), (0, 0, 1.4), (s * 0.05, 0, 2.05)], [0.07, 0.07, 0.06, 0.04], hi, n=6, sides=16, y=0.135, rough=0.8)


def lg_tick(k):
    """간질간질: 양옆에서 깃털 둘이 살살 흔들리고 구불한 줄 넷이 꼼지락 (48 반복, 폭 6.6, 높이 3.9, 앞뒤 0.6). 원점 = 간지럼 타는 몸 가운데. 가운데 폭 2 는 비움."""
    for s in (1, -1):
        p = _pivot(k, "feather", (s * 2.95, 0.3, -0.75), lambda kk: _feather(kk, -s, ("#8fd0ea", "#ff9f5a")[s > 0], "#fff1d2"))
        _cyc(p, "rotation_euler", lambda u: (0, -s * (52 + 13 * math.sin(TAU * (4 * u) + s)), 0), 48, step=1, deg=True)
        _cyc(p, "location", lambda u: (s * (2.95 + 0.10 * math.sin(TAU * 4 * u + 0.8)), 0.3, -0.75 + 0.10 * math.sin(TAU * 2 * u)), 48, step=1)
        for j, (x, z, r) in enumerate(((1.80, 1.95, 24), (2.45, 1.90, 50))):
            q_ = _pivot(k, "wig", (s * x, 0.2, z), lambda kk: _tube(kk, [(0.13 * math.sin(TAU * 1.25 * v / 14.0), 0, -0.42 + 0.84 * v / 14.0) for v in range(15)], [0.05 + 0.03 * math.sin(math.pi * v / 14.0) for v in range(15)], "#ffd04a", n=3, sides=18, rough=0.6, emit=0.25), rot=(0, s * r, 0))
            _cyc(q_, "scale", lambda u: ((1 if math.sin(TAU * 0) == 0 else 1), 1, 0.90 + 0.16 * math.sin(TAU * (4 * u) + 1.6 * j)), 48, step=1)
            _cyc(q_, "rotation_euler", lambda u: (0, s * r + 11 * math.sin(TAU * (4 * u) + 1.6 * j), 0), 48, step=1, deg=True)


# ================================================================== 글자
def lg_word_tteok(k):
    """말풍선 "콩떡!" (1 -> 8 에 커지고 뒤로 살짝 까딱, 150 까지. 폭 4.6, 높이 3.3). 원점 = 꼬리 끝 (말하는 입 앞)."""
    _pop(k, "word", lambda kk: _pivot(kk, "b", (0, 0, 0), lambda q: _bubble(q, "콩떡!", "#fff8e6", INK, "#3f8a2e", "#ffffff"), scale=0.9), N=8.0, tilt=8)


def lg_word_ha(k):
    """웃음 글자 "하하하" 세 자가 차례로 통통 (48 반복, 폭 5.8, 높이 2.6). 원점 = 글자 줄의 아래 가운데. 남색 테."""
    import bpy
    for i, (x, col, s, a) in enumerate(((1.95, "#ff7a3c", 1.0, -8), (0.0, "#ffb01f", 1.12, 0), (-1.95, "#ff7a3c", 1.0, 9))):
        def ch(kk):
            for c, y, ex, off in ((INK, -0.10, 0.10, 0.075), (col, 0.10, 0.10, 0.0)):
                ob = G._text(kk, "하", (0, y, 0.92), 1.72, c, emit=0.75 if off == 0 else 0.55, extrude=ex)
                ob.data.offset = off
        p = _pivot(k, "ha", (x, 0, 0), ch)
        yy = 0.07 if i == 1 else 0.0
        h = lambda u: max(0.0, math.sin(TAU * (2 * u - i / 6.0))) ** 1.2
        _cyc(p, "location", lambda u: (x, yy, 0.12 + 0.50 * h(u)), 48, step=1)
        _cyc(p, "scale", lambda u: (s * (1.05 - 0.09 * h(u)), s, s * (0.94 + 0.12 * h(u))), 48, step=1)
        _cyc(p, "rotation_euler", lambda u: (0, a + 4 * math.sin(TAU * (u - i / 3.0)), 0), 48, step=1, deg=True)


# ------------------------------------------------------------------ 목록
NAMES = ("lg_petal lg_petalf lg_wind lg_fly lg_shadow lg_ring lg_poof lg_ding lg_hearts lg_fire lg_tick lg_word_tteok lg_word_ha").split()


def _build(name):
    fn = G._clean(globals()[name])

    def b(k):
        fn(k)
        for o in k.root.children_recursive:                      # 효과는 그림자를 안 만듦
            o.visible_shadow = False
    b.__doc__ = fn.__doc__
    return b


BUILDERS = {n: _build(n) for n in NAMES}
SIZES = {
    "lg_petal": dict(size=(12.0, 3.0, 11.5)), "lg_petalf": dict(size=(10.0, 1.6, 10.0)), "lg_wind": dict(size=(13.0, 1.8, 9.0)), "lg_fly": dict(size=(9.0, 12.0, 13.0)), "lg_shadow": dict(size=(15.2, 19.2, 0.1)),
    "lg_ring": dict(size=(11.4, 11.4, 0.7)), "lg_poof": dict(size=(5.4, 2.2, 5.4)), "lg_ding": dict(size=(5.2, 3.0, 7.0)), "lg_hearts": dict(size=(3.4, 0.8, 4.0)), "lg_fire": dict(size=(16.0, 2.0, 17.0)),
    "lg_tick": dict(size=(6.6, 0.6, 3.9)), "lg_word_tteok": dict(size=(4.6, 0.7, 3.3)), "lg_word_ha": dict(size=(5.8, 0.5, 2.6)),
}

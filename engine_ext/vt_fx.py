# -*- coding: utf-8 -*-
"""40편 "도둑 100명이 갇힌 금고" 효과와 소품 셋(먼지 구름, 큰 시계, 찐빵 수레). 전부 직접 모델링 (2026-12, 상업용 OK). 실제 작품의 디자인을 닮지 않은 창작 모양.

kingdom_props 끝에서 BUILDERS / SIZES 에 합쳐 proplib 에서 쓴다 (vt_fx_install.py).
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

CREAM, GOLD, GOLD_HI = "#fff3d6", "#ffc94a", "#ffe08a"
DUST = ("#d3d8cf", "#ebe6d6", "#bccac6")
SKIN = "#f0bf97"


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


def _puffs(k, items, n):
    """items = [(반지름, 색, 시작 프레임, 끝 프레임, path(t))] 먼지가 뭉게 피었다 사라짐 (n 프레임까지 키)."""
    for i, (R, col, f0, f1, path) in enumerate(items):
        p = _pivot(k, "puff", (0, 0, 0), lambda kk: _puff(kk, R, col, i))
        L, S = [], []
        for f in range(1, n + 1):
            t = min(1.0, max(0.0, (f - f0) / float(f1 - f0)))
            s = _cut0(_ease(t / 0.28) * (1 - _ease((t - 0.45) / 0.55)), 0.22)
            L.append((f, path(t)))
            S.append((f, _s3(s if 0 < t < 1 else 0.0)))
        _keys(p, "location", L, "LINEAR")
        _keys(p, "scale", S, "LINEAR")


# ================================================================== 빛살, 충격 별, 먼지, 바람 줄
def vt_flash(k):
    """뒤에 퍼지는 크림색 굵은 빛살판 (1 -> 10 에 활짝, 뒤로 버티며 아주 천천히 흔들. 폭 13, 바닥 위 높이 14, 판은 y -1.0~-1.5, 가운데 z 6)."""
    for i, (y, q, m, col, em) in enumerate(((-1.42, 1.0, 14, "#ffdc9c", 0.15), (-1.22, 0.76, 14, "#fff0cc", 0.18), (-1.02, 0.50, 14, "#fffaec", 0.22))):
        r, O = random.Random(8), []                               # 세 겹이 같은 모양으로 안에 쏙 들어감
        for j in range(m):
            for d, w in ((0, 1.0), (0.5, 0.66)):
                a = TAU * (j + d) / m + math.pi / 2
                g = q * (w * (r.uniform(0.90, 1.0) if d == 0 else 1))
                O.append((6.5 * g * math.cos(a), 8.0 * g * math.sin(a)))
        p = _pivot(k, "rays", (0, y, 6.0), lambda kk: _bevel(_prism(kk, O, 0.10, col, "xz", 0.0, 0.7, em), 0.03))
        S, Q = [], []
        for f in list(range(1, 13)) + list(range(14, 151, 2)):
            t = min(1.0, max(0.0, (f - 1 - 0.8 * i) / 7.5))
            s = 0.05 + 0.95 * _ease(t) + 0.05 * math.sin(math.pi * min(1.0, max(0.0, (f - 5.5) / 5.0)))
            S.append((f, (s, 1, s)))
            Q.append((f, (0, (8 * (1 - _ease(t)) + 1.6 * math.sin(TAU * max(0, f - 10) / 96.0)), 0)))
        _keys(p, "scale", S, "LINEAR")
        _keys(p, "rotation_euler", Q, "LINEAR", deg=True)


def vt_hit(k):
    """부딪힌 자리에서 톡 터지는 통통한 충격 별 (1 -> 5 에 활짝, 14 에 사라짐. 폭 5, 높이 2.8, 원점 = 바닥)."""
    from mathutils import Vector
    r = random.Random(3)
    dirs = [(TAU * i / 9, 14, 2.35) for i in range(9)] + [(TAU * (i + 0.5) / 6, 46, 2.45) for i in range(6)] + [(0.4, 88, 2.55)]

    def star(kk):
        kk.sphere(0.85, (0, 0, 0.1), CREAM, rough=0.6, emit=0.25)
        for a, el, L in dirs:
            e = math.radians(el)
            d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
            L *= r.uniform(0.86, 1.08)

            def spike(q):
                ob = G._lathe(q, [(z_[0], z_[1]) for z_ in _curve([(0.0, 0.3), (0.50, 0.35), (0.46, 0.62), (0.30, 0.62 * L), (0.12, 0.93 * L), (0.0, L)], 5)], GOLD, sides=28, rough=0.6, emit=0.25)
                _paint(ob, lambda x, y, z: _ramp([(0.30, "#fff3d0"), (0.52, "#ffdc6e"), (0.80, "#ffab3a"), (1.0, "#f4742c")], z / L), rough=0.6, emit=0.3)
            _pivot(kk, "spike", (0, 0, 0.05), spike, rot=tuple(math.degrees(v) for v in d.to_track_quat("Z", "Y").to_euler()))
    p = _pivot(k, "hit", (0, 0, 0), star)
    K = []
    for f in range(1, 15):
        s = 0.25 + 0.75 * _ease((f - 1) / 3.0) + 0.10 * math.exp(-((f - 4.5) / 1.3) ** 2)
        s *= 1 - _ease((f - 7.0) / 7.0)
        K.append((f, _s3(0.0 if f == 14 or s < 0.12 else s)))
    _keys(p, "scale", K, "LINEAR")
    for i in range(8):                                          # 둘레로 톡톡 튀는 작은 별
        a = TAU * (i + 0.5) / 8
        R, up = r.uniform(0.30, 0.42), r.uniform(1.0, 1.9)
        q = _pivot(k, "bit", (0, 0, 0), lambda kk: _puffy_star(kk, R, ("#ffbe3c", "#ffd45e")[i % 2], "#fff0b4"))
        L, S, W = [], [], []
        for f in range(1, 15):
            t = (f - 1) / 13.0
            e = 1 - (1 - t) ** 2.2
            L.append((f, ((0.9 + 2.0 * e) * math.cos(a), (0.9 + 2.0 * e) * math.sin(a), 0.35 + 4 * up * t * (1 - t) * 0.9 + 0.15 * (i % 3))))
            s = _ease(f / 4.0) * (1 - _ease((t - 0.45) / 0.52))
            S.append((f, _s3(0.0 if s < 0.16 or f == 14 else s)))
            W.append((f, (0, (1 if math.cos(a) > 0 else -1) * 95 * t + 20 * i, 0)))
        _keys(q, "location", L, "LINEAR")
        _keys(q, "scale", S, "LINEAR")
        _keys(q, "rotation_euler", W, "LINEAR", deg=True)


def vt_dust(k):
    """넘어지거나 문이 쾅 닫힐 때 풀썩 이는 먼지 (1 -> 16, 폭 5, 높이 2.2, 원점 = 바닥)."""
    r = random.Random(23)
    it = []
    for i in range(13):
        a = math.pi * (i + 0.5) / 13
        sg, R = (1 if i % 2 else -1), r.uniform(0.36, 0.62)
        d = r.uniform(1.0, 2.0)
        it.append((R, DUST[i % 3], 0.3 + 0.25 * (i % 4), 14.5 + 0.4 * (i % 4), lambda t, a=a, d=d, sg=sg, R=R: ((0.5 + d * (1 - (1 - t) ** 2)) * math.cos(a), 0.9 * sg * math.sin(a) * (0.4 + 0.6 * t) + 0.3, 0.7 * R + (0.35 + 1.25 * math.sin(a) ** 2 * (d - 0.7)) * (1 - (1 - t) ** 1.8))))
    _puffs(k, it, 17)


def vt_speed(k):
    """휙 움직일 때 뒤(-y)로 흐르는 굵은 바람 줄 여덟 (1 -> 14, 15 부터 안 보임. 폭 6, z 0.6~5.6, 가운데 몸 자리는 비움).
    옆으로 피하면 yaw 90 (화면 왼쪽으로 흐름) 또는 -90 (화면 오른쪽으로 흐름). 원점 = 사람 발."""
    pos = ((2.1, 1.0), (-2.2, 1.5), (2.6, 2.7), (-2.6, 3.3), (2.0, 4.4), (-1.9, 5.0), (1.2, 5.6), (-1.6, 0.6))
    for i, (x, z) in enumerate(pos):
        Ln, R = (4.8, 5.8, 6.4, 5.2)[i % 4], (0.20, 0.25, 0.22)[i % 3]
        sg = 1 if i % 2 else -1
        p = _pivot(k, "wind", (0, 0, 0), lambda kk: _stube(kk, [(0, Ln / 2, 0), (0.02 * sg, 0.30 * Ln, 0.02), (0.05 * sg, 0, 0.04), (0.02 * sg, -0.30 * Ln, 0.02), (0, -Ln / 2, 0)], [0.015, 0.75 * R, R, 0.7 * R, 0.015], ("#ffffff", "#d9f2ff", "#eafff8")[i % 3], n=10, sides=24, rough=0.8, emit=0.35))
        f0 = 0.4 + (i * 3) % 5
        L, S = [], []
        for f in range(1, 16):
            t = min(1.0, max(0.0, (f - f0) / 9.0))
            L.append((f, (x, 4.0 - 8.5 * (0.6 * t + 0.4 * _ease(t)), z)))
            w = 0.0 if t <= 0 or t >= 1 or f == 15 else _ease(min(1.0, t / 0.35, (1 - t) / 0.45))
            S.append((f, (w, 0.35 + 0.65 * w, w) if w > 0.28 else _s3(0.0)))
        _keys(p, "location", L, "LINEAR")
        _keys(p, "scale", S, "LINEAR")


# ================================================================== 물음표, 느낌표, 딸깍 고리
INK = "#2b3350"


def _pop(k, name, fn, n=150, bob=0.06):
    """뿅 튀어나와(1 -> 10) 살짝 까딱이며 버팀. 원점 = 아래 끝."""
    p = _pivot(k, name, (0, 0, 0), fn)
    S, L, Q = [], [], []
    for f in list(range(1, 17)) + list(range(18, n + 1, 2)):
        t = f - 1
        s = _ease(t / 4.5) * (1 + 0.26 * math.exp(-((f - 6.0) / 1.5) ** 2) - 0.07 * math.exp(-((f - 8.8) / 1.2) ** 2))
        sq = 0.10 * math.exp(-((f - 6.0) / 1.5) ** 2)
        S.append((f, (s * (1 - sq), s, s * (1 + sq)) if s > 0.12 else _s3(0.0)))
        u = _ease((f - 10) / 10.0) * math.sin(TAU * (f - 10) / 48.0)
        L.append((f, (0, 0, bob * u)))
        Q.append((f, (0, 14 * (1 - _ease(t / 7.0)) + 4 * u, 0)))
    _keys(p, "scale", S, "LINEAR")
    _keys(p, "location", L, "LINEAR")
    _keys(p, "rotation_euler", Q, "LINEAR", deg=True)
    return p


def _mark_tube(kk, pts, rad, col, hi):
    """남색 테가 둘린 통통한 획. pts = 화면에서 본 (오른쪽, 위)."""
    from mathutils import Vector
    P3 = [Vector((-x, 0.0, z)) for x, z in pts]

    def tube(grow, y, c, **kw):                                # 양 끝을 반달로 둥글게 닫음
        R_ = [r + grow for r in rad]
        a, b = (P3[0] - P3[1]).normalized(), (P3[-1] - P3[-2]).normalized()
        cap = ((0.38, 0.925), (0.70, 0.714), (0.90, 0.436), (0.985, 0.17))
        P_ = [P3[0] + a * R_[0] * u for u, _ in cap[::-1]] + P3 + [P3[-1] + b * R_[-1] * u for u, _ in cap]
        Q_ = [R_[0] * v for _, v in cap[::-1]] + R_ + [R_[-1] * v for _, v in cap]
        _stube(kk, [(p.x, y, p.z) for p in P_], Q_, c, n=10, sides=32, **kw)
    tube(0.11, -0.20, INK, rough=0.7)
    tube(0.0, 0.0, col, rough=0.5, emit=0.25)


def _mark_dot(kk, r, z, col):
    kk.sphere(r + 0.11, (0, -0.20, z), INK, rough=0.7)
    kk.sphere(r, (0, 0, z), col, rough=0.5, emit=0.25)


def vt_q(k):
    """머리 위에 뿅 나타나는 노란 물음표 (1 -> 10, 뒤로 살짝 까딱이며 150 까지 버팀. 폭 1.4, 높이 2.2, 원점 = 아래 끝. 남색 테)."""
    def b(kk):
        _mark_tube(kk, [(-0.42, 1.52), (-0.33, 1.83), (0.02, 1.98), (0.38, 1.80), (0.42, 1.44), (0.16, 1.15), (0.0, 0.92), (0.0, 0.74)], [0.17, 0.18, 0.185, 0.185, 0.185, 0.18, 0.17, 0.165], "#ffcf3f", None)
        _mark_dot(kk, 0.19, 0.31, "#ffcf3f")
    _pop(k, "mark", b)


def vt_ex(k):
    """머리 위에 뿅 나타나는 주황 느낌표 (1 -> 10, 뒤로 살짝 까딱이며 150 까지 버팀. 폭 0.8, 높이 2.3, 원점 = 아래 끝. 남색 테)."""
    def b(kk):
        _mark_tube(kk, [(0, 1.98), (0, 1.6), (0, 1.2), (0, 0.80)], [0.25, 0.235, 0.19, 0.14], "#ff7a3c", None)
        _mark_dot(kk, 0.205, 0.32, "#ff7a3c")
    _pop(k, "mark", b, bob=0.05)


def vt_click(k):
    """딸깍 하는 순간 퍼지는 작은 놋쇠빛 고리 (1 -> 12, 13 부터 안 보임. 지름 3.4 까지, 앞(+y)을 봄, 원점 = 고리 가운데)."""
    n = 10
    for i in range(n):
        a = TAU * i / n
        half = 0.93 * math.pi / n

        def arc(kk):                                            # 고리 조각 (가운데가 원점)
            R = 1.15
            pts = [(R * math.sin(t) , 0, R * math.cos(t) - R) for t in (-half, -half / 2, 0, half / 2, half)]
            _stube(kk, pts, [0.05, 0.115, 0.12, 0.115, 0.05], "#f2b63c", n=6, sides=24, rough=0.4, emit=0.35)
        def ray(kk):                                            # 바깥으로 튀는 짧은 줄
            _stube(kk, [(0, 0, -0.26), (0, 0, -0.08), (0, 0, 0.10), (0, 0, 0.26)], [0.02, 0.085, 0.085, 0.02], "#fff0b8", n=6, sides=20, rough=0.5, emit=0.4)
        for nm, fn, r0, r1, f0, f1, sm in (("arc", arc, 0.45, 1.15, 1, 11.5, 1.0), ("ray", ray, 0.75, 1.58, 2, 12.5, 1.0)):
            b = a + (math.pi / n if nm == "ray" else 0)
            p = _pivot(k, nm, (0, 0, 0), fn, rot=(0, math.degrees(b), 0))
            L, S = [], []
            for f in range(1, 14):
                t = min(1.0, max(0.0, (f - f0) / (f1 - f0)))
                e = 1 - (1 - t) ** 2.4
                r = r0 + (r1 - r0) * e
                L.append((f, (r * math.sin(b), 0.0, r * math.cos(b))))
                g = _ease((f - f0 + 1.2) / 2.4) * (1 - _ease((t - 0.45) / 0.55))
                w = (r / 1.15 if nm == "arc" else 1.0)
                S.append((f, (w * g, g, g) if g > 0.2 and f < 13 else _s3(0.0)))
            _keys(p, "location", L, "LINEAR")
            _keys(p, "scale", S, "LINEAR")


# ================================================================== 후광, 바닥 빛, 종이 꽃가루
def _disc(k, y, th, col, em, fr, n=180):
    """둘레가 fr(각) 인 도톰한 판 (앞을 봄)."""
    return _bevel(_prism(k, [(fr(TAU * i / n) * math.cos(TAU * i / n), fr(TAU * i / n) * math.sin(TAU * i / n)) for i in range(n)], th, col, "xz", y, 0.7, em), 0.03)


def vt_glow(k):
    """콩이 뒤의 금빛 후광 (48 반복, 지름 6.1, 가운데 z 3.1, 모두 y -0.7 뒤. 원점 = 사람 발)."""
    c = (0, 0, 3.1)

    def rays(kk):
        for i in range(12):
            a = TAU * i / 12
            L = 3.05 if i % 2 == 0 else 2.65
            w0, w1 = 0.15, 0.31
            u, v = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
            pts = [(1.2, -w0)] + [(L - w1 + w1 * math.cos(b), w1 * math.sin(b)) for b in (math.pi * (j / 14.0 - 0.5) for j in range(15))] + [(1.2, w0)]     # 끝은 반달
            _bevel(_prism(kk, [(r * u[0] + s * v[0], r * u[1] + s * v[1]) for r, s in pts], 0.12, "#ffc648", "xz", -1.62, 0.7, 0.22), 0.04)
    p = _pivot(k, "rays", c, rays)
    _keys(p, "rotation_euler", [(1, (0, 0, 0)), (49, (0, 60, 0))], "LINEAR", cyc=True, deg=True)
    for y, R, m, amp, col, em, ph in ((-1.36, 1.80, 10, 0.07, "#ffdc7c", 0.24, 0.0), (-1.10, 1.36, 10, 0.05, "#fff0c0", 0.26, 0.25)):
        q = _pivot(k, "halo", c, lambda kk: _disc(kk, y, 0.12, col, em, lambda a: R * (1 + amp * abs(math.cos(m * a / 2)))))
        _cyc(q, "scale", lambda u: (1 + 0.035 * _sin(u, 1, ph), 1, 1 + 0.035 * _sin(u, 1, ph)), 48)
    for i in range(8):
        a = TAU * i / 8 + 0.35
        R = (0.30, 0.24, 0.34, 0.26)[i % 4]
        _rise(k, "bit", lambda kk: _spark_shape(kk, R, "#fff3c4", 0.5, th=0.18), 48, (i * 0.382) % 1.0,
              lambda q: ((2.1 + 0.8 * q) * math.cos(a), -0.80, 3.1 + (2.1 + 0.8 * q) * math.sin(a) * 0.92 + 0.3 * q), lambda q: _bump(q))


def _floor_light(k, w0, w1, ln, grow):
    """문에서 앞(+y) 바닥으로 뻗는 크림색 빛 무늬 두 겹 (z 0.08, 0.14)."""
    for z, g, l, c0, c1, em in ((0.04, 1.0, 1.0, "#ffe3a6", "#eebb78", 0.16), (0.10, 0.66, 0.80, "#fff4d4", "#ffdf9e", 0.20)):
        def b(kk):
            L, n = ln * l, 24
            hw = lambda y: g * (w0 + (w1 - w0) * y / ln)
            V, F = [], []
            rows = 40
            for zz in (z, z + 0.04):
                for j in range(rows + 1):
                    r = 1.3 * g * w0 / 3.7                       # 끝 모서리는 둥글게 (끝 쪽은 촘촘히)
                    y = (L - r) * j / 16.0 if j <= 16 else L - r + r * math.sin(math.pi / 2 * (j - 16) / (rows - 16))
                    d = max(0.0, y - (L - r))
                    h = hw(y) - (r - math.sqrt(max(0.0, r * r - d * d)))
                    for i in range(n + 1):
                        V.append((h * (2 * i / n - 1), y + 0.05, zz))
            m = n + 1
            o = (rows + 1) * m
            for j in range(rows):
                for i in range(n):
                    q = (j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i)
                    F += [tuple(o + v for v in q), q[::-1]]
                for i, s in ((0, 1), (n, -1)):
                    e = (j * m + i, (j + 1) * m + i, o + (j + 1) * m + i, o + j * m + i)
                    F.append(e[::-1] if s > 0 else e)
            F += [(rows * m + i, rows * m + i + 1, o + rows * m + i + 1, o + rows * m + i)[::-1] for i in range(n)]
            F += [(i, i + 1, o + i + 1, o + i) for i in range(n)]
            ob = _mesh(kk, V, F, c0, 0.9, em, smooth=False)
            _paint(ob, lambda x, y, zz: _ramp([(0.0, c0), (0.35, c0), (1.0, c1)], y / L), rough=0.9, emit=em)
        p = _pivot(k, "light", (0, 0, 0), b)
        if grow:
            S = []
            for f in range(1, grow + 3):
                t = _ease((f - 2.0) / (grow - 2.0))
                S.append((f, (0.03 + 0.97 * t, 0.35 + 0.65 * _ease((f - 1.0) / (0.7 * grow)), 1) if f > 1 else _s3(0.0)))
            _keys(p, "scale", S, "LINEAR")


def vt_light(k):
    """금고 문이 열리며 앞바닥으로 뻗는 크림색 빛 (1 -> 36 에 가는 틈에서 활짝, 뒤로 멈춤. 문 쪽 폭 7.4, 끝 폭 11, 길이 15, z 0.04~0.14).
    원점 = 문구멍 가운데 바닥 (문 소품과 같은 자리)."""
    _floor_light(k, 3.7, 5.5, 15.0, 36)


def vt_light_on(k):
    """vt_light 가 다 펴진 채 멈춘 것."""
    _floor_light(k, 3.7, 5.5, 15.0, 0)


def vt_light_h(k):
    """친구 집 문용 작은 바닥 빛 (1 -> 30 에 활짝, 뒤로 멈춤. 문 쪽 폭 3.4, 끝 폭 5.6, 길이 8). 원점 = 문구멍 가운데 바닥."""
    _floor_light(k, 1.7, 2.8, 8.0, 30)


def _round_rect(w, h, r, n=5):
    O = []
    for cx, cz, a0 in ((w - r, h - r, 0), (-w + r, h - r, 90), (-w + r, -h + r, 180), (w - r, -h + r, 270)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            O.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    return O


def vt_conf(k):
    """굵은 종이 꽃가루가 인물 뒤에서 흩날림 (48 반복, 폭 13, z 0.5~12, 모두 y -1.3 뒤. 원점 = 바닥 가운데)."""
    r = random.Random(31)
    cols = ("#ffc648", "#ff8468", "#5cc4b8", "#fff0d0", "#b79be8")
    for i in range(32):
        x0 = -6.6 + 13.2 * ((i * 0.618 + 0.17) % 1.0)
        z0 = 3.0 + 9.4 * ((i * 0.414 + 0.3) % 1.0)
        y0, R = r.uniform(-4.6, -1.8), r.uniform(0.40, 0.54)
        t0, s1, s2 = r.uniform(0, 360), r.choice((-1, 1)), r.choice((1, 2))
        O = _round_rect(R, 0.66 * R, 0.2 * R) if i % 3 else [(0.8 * R * math.cos(TAU * j / 32), 0.8 * R * math.sin(TAU * j / 32)) for j in range(32)]
        _rise(k, "paper", lambda kk: _bevel(_prism(kk, O, 0.13, cols[i % 5], "xz", 0.0, 0.7, 0.2), 0.03), 48, (i * 0.29) % 1.0,
              lambda q: (x0 - 1.2 * (q - 0.5) + 0.35 * math.sin(TAU * q + i), y0, max(0.35, z0 - 3.6 * q)), lambda q: _bump(q, 0.16, 0.18),
              rot=lambda q: (35 * math.sin(TAU * q + i), t0 + s1 * 200 * q, 45 * math.sin(s2 * TAU * q + 2 * i)))


# ================================================================== 뒤엉킨 먼지 구름
def _limb(kk, leg, cloth, tip):
    """팔이나 다리 하나 (아래 z 0 에서 위 z 1.9 쪽으로 뻗음)."""
    if leg:
        _stube(kk, [(0, 0, -0.6), (0, 0, 0.2), (0.03, 0, 0.8), (0, 0, 1.28)], [0.34, 0.34, 0.32, 0.31], cloth, n=6, sides=28, rough=0.8)
        G._lathe(kk, [(0, 1.08), (0.33, 1.08), (0.37, 1.13), (0.37, 1.30), (0.33, 1.35), (0, 1.35)], "#efe2c4", sides=36, rough=0.8)
        _blob(kk, [(0, 0, 1.50, 0.32, 0.32, 0.26), (0, 0.10, 1.70, 0.33, 0.38, 0.24), (0, 0.42, 1.76, 0.31, 0.34, 0.20)], tip, voxel=0.045, smooth=5, rough=0.6)
    else:
        _stube(kk, [(0, 0, -0.6), (0, 0, 0.2), (-0.03, 0, 0.7), (0, 0, 1.12)], [0.27, 0.28, 0.28, 0.29], cloth, n=6, sides=28, rough=0.8)
        G._lathe(kk, [(0, 1.02), (0.31, 1.02), (0.35, 1.07), (0.35, 1.18), (0.31, 1.23), (0, 1.23)], tip, sides=36, rough=0.8)
        _blob(kk, [(0, 0, 1.36, 0.22, 0.22, 0.20), (0, 0.02, 1.62, 0.33, 0.29, 0.30), (0.26, 0.06, 1.50, 0.15, 0.15, 0.20)], SKIN, voxel=0.04, smooth=5, rough=0.7)
        for x in (-0.15, 0.02, 0.18):                          # 꼭 쥔 주먹의 손가락 마디
            kk.sphere(0.115, (x, 0.245, 1.66), SKIN, scale=(0.9, 0.8, 1.35), rough=0.7)


def _head(kk, kind):
    """눈을 질끈 감은 둥근 얼굴 (원점 = 머리 가운데, 앞 = +y)."""
    G._lathe(kk, [(0, -0.50), (0.36, -0.50), (0.50, -0.42), (0.55, -0.26), (0.55, 0.28), (0.48, 0.44), (0.34, 0.50), (0, 0.50)], SKIN, sides=48, rough=0.7)
    for s in (1, -1):                                          # > < 눈
        _stube(kk, [(s * 0.32, 0.485, 0.16), (s * 0.12, 0.555, 0.05), (s * 0.12, 0.555, 0.03), (s * 0.32, 0.485, -0.08)], [0.03, 0.038, 0.038, 0.03], "#33262b", n=5, sides=16, rough=0.6)
    if kind == 0:                                              # 짧고 곱슬한 주황 머리
        b = [(0, -0.14, 0.40, 0.52, 0.48, 0.28)]
        for j in range(11):
            a = math.radians(-14 + 208 * j / 10)
            b.append((0.50 * math.cos(a), 0.02, 0.30 + 0.32 * math.sin(a), 0.19))
            b.append((0.40 * math.cos(a), 0.30, 0.38 + 0.20 * math.sin(a), 0.15))
        _blob(kk, b, "#e8823a", voxel=0.04, smooth=4, rough=0.85)
        kk.sphere(0.13, (0, 0.50, -0.24), "#8c2f35", scale=(1.2, 0.5, 0.9), rough=0.6)
    elif kind == 1:                                            # 보라색 곱슬 머리
        b = [(0, -0.16, 0.36, 0.56, 0.48, 0.32)]
        for j in range(13):
            a = math.radians(-40 + 260 * j / 12)
            b.append((0.58 * math.cos(a), -0.02 + 0.1 * (j % 2), 0.22 + 0.40 * math.sin(a), 0.20))
        for x in (-0.36, -0.14, 0.10, 0.34):
            b.append((x, 0.36, 0.44, 0.15))
        _blob(kk, b, "#8a62c4", voxel=0.04, smooth=4, rough=0.85)
        kk.sphere(0.12, (0, 0.50, -0.24), "#8c2f35", scale=(1.3, 0.5, 0.7), rough=0.6)
    else:                                                      # 말린 콧수염과 낮은 중절모
        G._lathe(kk, [(0, 0.34), (0.80, 0.34), (0.86, 0.38), (0.86, 0.43), (0.78, 0.47), (0.54, 0.48), (0.52, 0.80), (0.40, 0.92), (0, 0.90)], "#4d5564", sides=56, rough=0.8)
        G._lathe(kk, [(0.50, 0.50), (0.575, 0.50), (0.575, 0.64), (0.50, 0.64)], "#c9553f", sides=56, rough=0.8)
        for s in (1, -1):
            _stube(kk, [(s * 0.02, 0.57, -0.14), (s * 0.18, 0.58, -0.17), (s * 0.40, 0.52, -0.15), (s * 0.56, 0.47, -0.02), (s * 0.50, 0.50, 0.08), (s * 0.41, 0.53, 0.02)], [0.06, 0.095, 0.075, 0.055, 0.045, 0.03], "#26222b", n=7, sides=20, rough=0.7)


def vt_pile(k):
    """도둑 여럿이 서로 뒤엉켜 버둥거리는 만화풍 먼지 구름 (48 반복, 폭 8, 높이 6.4, 앞뒤 y -2.1~3, 원점 = 바닥 가운데)."""
    from mathutils import Vector
    r = random.Random(5)
    c = Vector((0, 0, 2.55))
    core = _blob(k, [(0, 0, 2.5, 2.25, 1.35, 1.95)], "#c9cdc6", voxel=0.12, smooth=4, rough=1.0)
    core.name = "core"
    cols = ("#e2e0d2", "#cfd3ca", "#f0ebdc", "#c2c9c4")
    n = 30
    for i in range(n):                                          # 뭉게뭉게 들썩이는 먼지 (앞, 옆, 위)
        u = (i + 0.5) / n
        el = math.asin(max(-0.95, 1 - 1.80 * u))
        a = TAU * i * 0.618
        d = Vector((math.cos(a) * math.cos(el), 0.9 * math.sin(a) * math.cos(el), math.sin(el)))
        R = r.uniform(0.78, 1.06)
        b = c + Vector((d.x * 1.98, d.y * 1.15, d.z * 1.72))
        b.z = max(b.z, 0.62 * R)
        q = _pivot(k, "puff", tuple(b), lambda kk: _puff(kk, R, cols[i % 4], i))
        ph, m = r.random(), (1, 2, 2)[i % 3]
        _cyc(q, "location", lambda w: tuple(b + d * (0.17 * _sin(w, m, ph)) + Vector((0.07 * _sin(w, 1, ph + 0.4), 0, 0.05 * _sin(w, 2, ph + 0.2)))), 48)
        _cyc(q, "scale", lambda w: _s3(1 + 0.075 * _sin(w, m, ph + 0.25)), 48)
    red, mus, sky, pink, gray, grn = "#c9553f", "#d9a33c", "#6fb4dc", "#e58fa8", "#7d8594", "#6f9b5c"
    # (다리?, 각도(화면 위 = 90, +x = 0), 앞으로 기운 정도, 옷, 끝 색, 반복 수, 위상)
    lim = [(0, 62, 0.25, mus, "#8a5a34", 2, 0.0), (1, 98, 0.10, "#5a4a3c", "#3b2d28", 2, 0.3), (0, 128, 0.30, sky, "#fff0d0", 3, 0.6), (1, 24, 0.30, gray, "#3d3440", 2, 0.75),
           (0, 158, 0.35, pink, "#fff0d0", 2, 0.45), (1, 187, 0.35, "#4a5f86", "#6b4428", 3, 0.1), (0, -4, 0.45, grn, "#e9d9a8", 3, 0.9)]
    for i, (leg, an, fw, cloth, tip, m, ph) in enumerate(lim):
        a = math.radians(an)
        d = Vector((math.cos(a), fw, math.sin(a))).normalized()
        b = c + Vector((d.x * 2.25, d.y * 1.3, d.z * 2.0))
        e = d.to_track_quat("Z", "Y").to_euler()
        q = _pivot(k, "limb", tuple(b), lambda kk: _pivot(kk, "sw", (0, 0, 0), lambda z: _limb(z, leg, cloth, tip)), rot=tuple(math.degrees(v) for v in e))
        sw = next(o for o in q.children if o.name.startswith("sw"))
        _cyc(sw, "location", lambda w: (0, 0, -0.05 + 0.24 * _sin(w, m, ph)), 48)
        _cyc(sw, "rotation_euler", lambda w: (15 * _sin(w, m, ph + 0.2), 19 * _sin(w, m, ph + 0.35), 0), 48, deg=True)
    for i, (x, y, z, kind, tilt, m, ph) in enumerate(((1.45, 1.75, 3.75, 0, 16, 2, 0.0), (-1.35, 1.80, 3.15, 1, -18, 2, 0.5), (0.35, 2.05, 1.75, 2, -8, 1, 0.25))):
        q = _pivot(k, "head", (x, y, z), lambda kk: _head(kk, kind))
        _cyc(q, "location", lambda w: (x + 0.12 * _sin(w, m, ph + 0.25), y + 0.10 * _sin(w, m, ph), z + 0.13 * _sin(w, m, ph)), 48)
        _cyc(q, "rotation_euler", lambda w: (4 * _sin(w, m, ph), tilt + 11 * _sin(w, m, ph + 0.25), 7 * _sin(w, m, ph + 0.4)), 48, deg=True)
    for i in range(7):                                          # 톡톡 튀는 별
        a = math.radians(-8 + 196 * i / 6.0)
        R = (0.34, 0.27, 0.31)[i % 3]
        _rise(k, "bit", lambda kk: _puffy_star(kk, R, "#ffc23c", "#fff0b0", emit=0.3), 48, (i * 0.382) % 1.0,
              lambda q: ((2.5 + 1.0 * q) * math.cos(a + 0.3), 1.9, 2.6 + (2.2 + 1.2 * q) * math.sin(a + 0.1)), lambda q: _bump(q, 0.2, 0.3), rot=lambda q: (0, 90 * q, 0))


# ================================================================== 큰 시계
TEAL, TEAL_DK, BRASS, WALNUT, WALNUT_DK = "#2f7d7a", "#1f5a5a", "#e0a63e", "#8a5636", "#6b4029"


def vt_clock(k):
    """세워 둔 큰 시계 (폭 3.2, 앞뒤 1.7, 높이 6.9, 원점 = 바닥 가운데, 앞을 봄). 긴바늘이 48 에 한 바퀴 (240 까지 이어서 돎), 짧은바늘은 따라 조금씩, 아래 창에서 추가 24 반복으로 흔들림."""
    bx = lambda dim, loc, col, b=0.06, **kw: _bevel(k.box(dim, loc, col, rough=kw.get("rough", 0.6), bevel=0.0), b)
    bx((2.9, 1.6, 0.50), (0, 0, 0.25), WALNUT_DK, 0.08)
    bx((2.6, 1.4, 0.62), (0, 0, 0.80), WALNUT, 0.08)
    # 몸통: 가운데 창이 뚫린 틀
    bx((0.46, 1.16, 2.70), (0.82, 0, 2.44), WALNUT, 0.06)
    bx((0.46, 1.16, 2.70), (-0.82, 0, 2.44), WALNUT, 0.06)
    bx((1.30, 0.20, 2.56), (0, -0.36, 2.44), "#24464c", 0.03, rough=0.9)
    bx((1.30, 1.04, 0.34), (0, 0, 1.26), WALNUT, 0.05)
    bx((1.30, 1.04, 0.34), (0, 0, 3.62), WALNUT, 0.05)
    for s in (1, -1):                                          # 놋쇠 기둥 장식
        k.cyl(0.10, 2.34, (s * 0.82, 0.62, 2.44), BRASS, sides=32, rough=0.35)
        for z in (1.24, 3.64):
            k.sphere(0.17, (s * 0.82, 0.62, z), BRASS, rough=0.35)
    # 흔들리는 추
    def pend(kk):
        kk.cyl(0.05, 1.55, (0, 0, -0.80), BRASS, sides=24, rough=0.35)
        kk.cyl(0.36, 0.14, (0, 0, -1.62), BRASS, rot=(90, 0, 0), sides=64, rough=0.3, bevel=0.04)
        kk.cyl(0.21, 0.14, (0, 0.08, -1.62), "#f6cf76", rot=(90, 0, 0), sides=48, rough=0.3, bevel=0.03)
    p = _pivot(k, "pend", (0, 0.12, 3.46), pend)
    _cyc(p, "rotation_euler", lambda u: (0, 11 * _sin(u, 2), 0), 48, deg=True)
    # 머리: 둥근 시계판
    zc = 5.15
    k.cyl(1.58, 1.24, (0, 0, zc), WALNUT, rot=(90, 0, 0), sides=128, rough=0.6, bevel=0.10)
    k.torus(1.40, 0.15, (0, 0.62, zc), BRASS, rot=(90, 0, 0), seg=128, ring=24, rough=0.3)
    k.cyl(1.32, 0.16, (0, 0.62, zc), "#fff3d8", rot=(90, 0, 0), sides=128, rough=0.8, bevel=0.02)
    for i in range(12):
        a = TAU * i / 12
        if i % 3:
            k.sphere(0.075, (1.02 * math.sin(a), 0.72, zc + 1.02 * math.cos(a)), WALNUT_DK, scale=(1, 0.6, 1), rough=0.6)
    for t, sx, z in (("12", 0, 0.93), ("3", 0.93, 0), ("6", 0, -0.93), ("9", -0.93, 0)):
        G._text(k, t, (-sx, 0.745, zc + z), 0.46, "#3a2a24", emit=0.0, extrude=0.03)

    def hand(L, w, col):
        def b(kk):
            _bevel(_prism(kk, [(-0.55 * w, -0.24), (0.55 * w, -0.24), (w, 0.62 * L), (0, L), (-w, 0.62 * L)], 0.07, col, "xz", 0.0, 0.5), 0.02)
        return b
    h = _pivot(k, "hour", (0, 0.87, zc), hand(0.62, 0.105, "#3a2a24"))
    m = _pivot(k, "minute", (0, 0.99, zc), hand(0.90, 0.075, "#c8452f"))
    _keys(m, "rotation_euler", [(1 + 12 * j, (0, -90.0 * j, 0)) for j in range(21)], "LINEAR", deg=True)
    _keys(h, "rotation_euler", [(1, (0, 60, 0)), (241, (0, 60 - 150, 0))], "LINEAR", deg=True)
    k.cyl(0.14, 0.32, (0, 0.95, zc), BRASS, rot=(90, 0, 0), sides=40, rough=0.3, bevel=0.03)
    # 어깨와 꼭대기 장식
    bx((2.3, 1.36, 0.26), (0, 0, 3.72), WALNUT_DK, 0.07)
    G._lathe(k, [(0, 6.60), (0.42, 6.60), (0.46, 6.66), (0.40, 6.76), (0.14, 6.80), (0.12, 6.86), (0.22, 6.96), (0.24, 7.08), (0.15, 7.22), (0, 7.28)], BRASS, sides=48, rough=0.35)


# ================================================================== 찐빵 수레
def _bun(k, R, loc, seed):
    """위에 주름이 모인 통통한 찐빵."""
    n = 48
    C = _curve([(0.0, 0.0), (0.72, 0.0), (0.96, 0.16), (1.0, 0.42), (0.86, 0.80), (0.55, 1.08), (0.26, 1.18), (0.10, 1.20), (0.0, 1.14)], 4)
    V, F = [], []
    ph = 1.7 * seed
    for q, w in C:
        q = max(0.004, q)
        g = 0.075 * _ease((w - 0.40) / 0.45)
        for i in range(n):
            a = TAU * i / n
            rr = R * q * (1 + g * math.cos(8 * (a + 0.9 * w) + ph))
            V.append((loc[0] + rr * math.cos(a), loc[1] + rr * math.sin(a), loc[2] + 0.98 * R * w))
    m = len(C)
    for j in range(m - 1):
        F += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    F += [tuple(range(n))[::-1], tuple(range((m - 1) * n, m * n))]
    ob = _mesh(k, V, F, "#fff1da", 0.85, 0.06)

    def col(x, y, z):                                          # 아래는 노릇, 위는 하얗고 주름 골은 살짝 어둡게
        w = (z - loc[2]) / (0.98 * R)
        c = _ramp([(0.0, "#d9a76c"), (0.28, "#f0cf9f"), (0.62, "#ffedd0"), (1.0, "#fff4e2"), (1.2, "#f6dcb4")], w)
        a = math.atan2(y - loc[1], x - loc[0])
        d = 1 - 0.24 * _ease((w - 0.50) / 0.35) * (0.5 - 0.5 * math.cos(8 * (a + 0.9 * w) + ph)) ** 2
        return (c[0] * (1 + d) / 2, c[1] * d, c[2] * d * d) + tuple(c[3:])
    return _paint(ob, col, rough=0.85, emit=0.06)


def _spoke_wheel(k, R, w):
    """앞에서 동그랗게 보이는 나무 바퀴 (축 = y, 원점 = 축)."""
    def b(kk):
        Y._ring(kk, [(0.76 * R, -0.5 * w), (0.96 * R, -0.5 * w), (R, -0.4 * w), (R, 0.4 * w), (0.96 * R, 0.5 * w), (0.76 * R, 0.5 * w), (0.73 * R, 0.4 * w), (0.73 * R, -0.4 * w)], WALNUT_DK, sides=80, rough=0.7)
        G._lathe(kk, [(0, -0.62 * w), (0.22 * R, -0.62 * w), (0.27 * R, -0.5 * w), (0.27 * R, 0.5 * w), (0.22 * R, 0.62 * w), (0, 0.62 * w)], BRASS, sides=48, rough=0.35)
        for i in range(6):
            a = math.radians(60 * i + 30)
            kk.box((0.62 * R, 0.17 * R, w * 0.55), (0.50 * R * math.cos(a), 0.50 * R * math.sin(a), 0), WALNUT, rot=(0, 0, math.degrees(a)), rough=0.7, bevel=0.04)
    return _pivot(k, "wheel", (0, 0, 0), b, rot=(90, 0, 0))


def vt_buns(k):
    """찐빵이 산처럼 담긴 큰 나무 수레 (폭 4.4 손잡이까지 5.0, 앞뒤 3.0, 찐빵 꼭대기 높이 4.5, 김은 그 위 6.2 까지 48 반복, 원점 = 바닥 가운데)."""
    bx = lambda dim, loc, col, b=0.06, rot=(0, 0, 0): _bevel(k.box(dim, loc, col, rot=rot, rough=0.75, bevel=0.0), b)
    for x in (1.15, -1.15):
        for y in (1.28, -1.28):
            _pivot(k, "wat", (x, y, 0.78), lambda kk: _spoke_wheel(kk, 0.78, 0.26))
        k.cyl(0.11, 2.4, (x, 0, 0.78), WALNUT_DK, rot=(90, 0, 0), sides=28, rough=0.7)
    bx((3.90, 2.10, 0.24), (0, 0, 1.18), WALNUT_DK)            # 바닥판
    for s in (1, -1):
        for j, z in enumerate((1.50, 1.90)):                    # 옆 널빤지 두 줄
            bx((4.10, 0.18, 0.34), (0, s * 1.02, z), ("#a86c42", "#b87a4b")[j])
            bx((0.18, 1.80, 0.34), (s * 1.94, 0, z), ("#a86c42", "#b87a4b")[j])
        for x in (1.72, 0, -1.72):                              # 세로 기둥
            bx((0.24, 0.16, 0.98), (x, s * 1.19, 1.68), WALNUT_DK, 0.05)
            k.sphere(0.075, (x, s * 1.29, 1.90), BRASS, rough=0.35)
    for y in (0.72, -0.72):                                     # 화면 왼쪽으로 뻗은 손잡이
        bx((0.95, 0.16, 0.16), (2.42, y, 1.36), WALNUT, 0.05, rot=(0, -14, 0))
    k.cyl(0.09, 1.78, (2.80, 0, 1.45), WALNUT_DK, rot=(90, 0, 0), sides=28, rough=0.7)
    r = random.Random(4)
    s = 0
    for lv in range(6):                                         # 찐빵 산
        nx, ny = 6 - lv, (3, 3, 2, 2, 1, 1)[lv]
        for ix in range(nx):
            for iy in range(ny):
                x = (ix - (nx - 1) / 2.0) * 0.61 + r.uniform(-0.03, 0.03)
                y = (iy - (ny - 1) / 2.0) * 0.61 + r.uniform(-0.03, 0.03)
                _bun(k, r.uniform(0.345, 0.375), (x, y, 1.74 + 0.425 * lv + r.uniform(-0.02, 0.02)), s)
                s += 1
    for i in range(6):                                          # 통통한 김 구름
        x0, y0 = (0.9, -0.8, 0.1, 1.35, -1.4, -0.3)[i], (0.3, 0.35, 0.1, 0.5, 0.45, -0.3)[i]
        z0 = 4.55 - 0.85 * abs(x0)
        R = (0.26, 0.30, 0.34, 0.24, 0.26, 0.30)[i]
        q = _rise(k, "puff_steam", lambda kk: _puff(kk, R, "#fffdf6", i), 48, i / 6.0 + 0.04 * (i % 2),
                  lambda q: (x0 + 0.16 * math.sin(TAU * q + i), y0, z0 + 1.55 * q), lambda q: _bump(q, 0.32, 0.45))


# ------------------------------------------------------------------ 목록
NAMES = ("vt_flash vt_hit vt_dust vt_q vt_ex vt_glow vt_speed vt_click vt_light vt_light_on vt_light_h vt_conf vt_pile vt_clock vt_buns").split()
_SHADOW = ("vt_clock", "vt_buns")                                # 서 있는 소품은 그림자가 있어야 함


def _build(name):
    fn = G._clean(globals()[name])

    def b(k):
        fn(k)
        for o in k.root.children_recursive:                      # 빛·먼지·글자표는 그림자를 안 만듦
            q, off = o, name not in _SHADOW and not o.name.startswith("core")
            while q is not None and not off:
                off = q.name.startswith("puff")
                q = q.parent
            if off:
                o.visible_shadow = False
    b.__doc__ = fn.__doc__
    return b


BUILDERS = {n: _build(n) for n in NAMES}
SIZES = {
    "vt_flash": dict(size=(13.0, 0.6, 14.0)), "vt_hit": dict(size=(5.6, 5.6, 2.8)), "vt_dust": dict(size=(5.2, 3.0, 2.2)), "vt_q": dict(size=(1.4, 0.7, 2.3)), "vt_ex": dict(size=(0.8, 0.7, 2.4)),
    "vt_glow": dict(size=(6.0, 1.0, 6.0)), "vt_speed": dict(size=(6.0, 10.0, 6.0)), "vt_click": dict(size=(3.6, 0.3, 3.6)), "vt_light": dict(size=(11.0, 15.0, 0.14)), "vt_light_on": dict(size=(11.0, 15.0, 0.14)),
    "vt_light_h": dict(size=(5.6, 8.0, 0.14)), "vt_conf": dict(size=(13.5, 3.4, 12.0)), "vt_pile": dict(size=(8.0, 5.0, 6.4)), "vt_clock": dict(size=(3.2, 1.9, 7.3)), "vt_buns": dict(size=(5.0, 3.0, 6.2)),
}

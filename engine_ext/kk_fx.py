# -*- coding: utf-8 -*-
"""38편 "사기꾼 사부의 진짜 제자" 효과. 전부 직접 모델링 (2026-12, 상업용 OK). 실제 작품의 디자인을 닮지 않은 창작 모양.

kingdom_props 끝에서 BUILDERS / SIZES 에 합쳐 proplib 에서 쓴다 (kk_fx_install.py).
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
WATER = [(0.0, "#2f8fe0"), (0.45, "#4db8f2"), (0.8, "#a5e4ff"), (1.0, "#f2fcff")]
DUST = ("#e6c796", "#f0d8ae", "#d9b57f")
SKIN = "#f0bf97"


def _s3(s):
    return (s, s, s)


def _cut0(s, lim=0.14):
    """아주 작아지면 아예 안 보이게."""
    return 0.0 if s < lim else s


FIRE = [(0.0, "#fff0a0"), (0.32, "#ffd445"), (0.62, "#ff9a2a"), (0.86, "#f4622a"), (1.0, "#e2401f")]


def _flame(k, r, h, lean=0.18, ph=0.0, emit=0.6, st=FIRE):
    """통통한 불꽃 한 덩이 (원점 = 바닥). 앞뒤에서 보면 속은 노랑, 가장자리와 끝은 붉은 주황."""
    C = _curve([(0.0, 0.0), (0.50, 0.015), (0.86, 0.10), (1.0, 0.26), (0.90, 0.44), (0.64, 0.62), (0.38, 0.78), (0.17, 0.91), (0.0, 1.0)], 6)
    n, V, F, T_ = 40, [], [], []
    for q, w in C:
        q = max(0.004, q)
        sx = r * (0.42 * math.sin(4.6 * w + ph) * w + lean * 2.2 * w * w)
        for i in range(n):
            a = TAU * i / n
            rr = q * r * (1 + 0.07 * math.cos(3 * a + ph) * w)
            V.append((rr * math.cos(a) + sx, 0.88 * rr * math.sin(a), h * w))
            T_.append(min(1.0, 0.62 * abs(math.cos(a)) ** 1.6 * (0.55 + 0.45 * w) + 0.95 * max(0.0, w - 0.16) ** 1.15))
    m = len(C)
    for j in range(m - 1):
        F += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    F += [tuple(range(n))[::-1], tuple(range((m - 1) * n, m * n))]
    ob = _mesh(k, V, F, "#ff9a2e", 0.7, emit)
    it = iter(T_)
    return _paint(ob, lambda x, y, z: _ramp(st, next(it)), rough=0.7, emit=emit)


def _waver(p, P0, amp=1.0, ph=0.0):
    """불꽃이 일렁임 (P0 반복, 부드럽게)."""
    _cyc(p, "scale", lambda u: (1 - 0.05 * amp * _sin(u, 3, ph), 1 - 0.05 * amp * _sin(u, 3, ph), 1 + 0.10 * amp * _sin(u, 3, ph) + 0.04 * amp * _sin(u, 5, ph)), P0)
    _cyc(p, "rotation_euler", lambda u: (2.5 * amp * _sin(u, 2, ph), 6 * amp * _sin(u, 2, ph + 0.3), 0), P0, deg=True)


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


def kk_hit(k):
    """맞은 바닥에서 톡 터지는 통통한 충격 별 (1 -> 5 에 활짝, 14 에 사라짐. 폭 5, 높이 2.8, 원점 = 바닥)."""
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
    return _cut0(_ease(min(1.0, q / a, (1 - q) / b)), 0.22)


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


# ================================================================== 물
def _water_tube(k, pts, radii, n=8, sides=24, emit=0.35):
    """굵은 물줄기: 꼬리는 파랗고 머리는 하얗게."""
    ob = _stube(k, pts, radii, "#4db8f2", n=n, sides=sides, rough=0.35, emit=emit)
    m = len(ob.data.vertices)
    idx = iter(range(m))
    return _paint(ob, lambda x, y, z: _ramp(WATER, next(idx) / float(m)), rough=0.35, emit=emit)


def _drop(k, R):
    k.sphere(R, (0, 0, 0), "#a5e4ff", rough=0.3, emit=0.4)
    k.sphere(0.28 * R, (0.30 * R, 0.72 * R, 0.52 * R), "#ffffff", rough=0.4, emit=0.5)


def kk_swirl(k):
    """빨래에서 일어나는 하늘색 물 회오리 (48 반복에 두 바퀴. 폭 7.4, 높이 8.2, 원점 = 사람 발).
    아래 고리 z 0.3~2.0, 머리 위 회오리 z 5.0~8.2. 얼굴 자리 z 2.2~4.8 과 가운데 반지름 1.5 는 비움."""
    def spiral(a0, span, z0, z1, r0, r1, R):
        n = 16
        pts, rad = [], []
        for j in range(n + 1):
            u = j / n
            a = math.radians(a0 + span * u)
            q = r0 + (r1 - r0) * u
            pts.append((q * math.cos(a), q * math.sin(a), z0 + (z1 - z0) * u))
            rad.append(R * (0.06 + 0.94 * math.sin(math.pi * min(1.0, 0.06 + 0.94 * u ** 0.75)) ** 0.7) if j not in (0, n) else 0.02)
        return pts, rad
    low = _pivot(k, "sw_low", (0, 0, 0), lambda kk: [_water_tube(kk, *spiral(180 * i, 215, 0.35, 1.75, 2.1, 2.85, 0.38), n=3) for i in range(2)])
    top = _pivot(k, "sw_top", (0, 0, 0), lambda kk: [_water_tube(kk, *spiral(120 * i, 250, 5.05 + 0.1 * i, 7.9, 1.1, 3.35, 0.48), n=3) for i in range(3)])
    _cyc(low, "rotation_euler", lambda u: (0, 0, 0), 48)
    for p, sg in ((low, 1), (top, 1)):
        p.animation_data_clear()
        _keys(p, "rotation_euler", [(1 + 2 * j, (0, 0, sg * 30.0 * j)) for j in range(121)], "LINEAR", deg=True)      # 240 프레임까지 이어서 돎
    r = random.Random(3)
    for i in range(12):
        up = i % 2
        a0, R = TAU * i / 12, r.uniform(0.13, 0.22)
        z0, r0 = (5.4, 2.0) if up else (0.4, 2.5)
        _rise(k, "drop", lambda kk: _drop(kk, R), 48, (i * 0.382) % 1.0,
              lambda q: ((r0 + 1.3 * q) * math.cos(a0 + 1.5 * TAU * q), (r0 + 1.0 * q) * math.sin(a0 + 1.5 * TAU * q), z0 + (2.6 if up else 1.4) * q), lambda q: _bump(q, 0.2, 0.3), n=48)


def kk_wave(k):
    """원점에서 +x (화면 왼쪽) 로 달려가는 큰 물바람 (1 -> 16 에 x 14 까지, 20 부터 안 보임. 앞뒤 폭 4, 높이 약 4.6, 원점 = 바닥). 반대로 보내려면 yaw 180."""
    def crest(kk):
        for i, (y, s, dx) in enumerate(((0.0, 1.0, 0.0), (1.25, 0.80, -0.45), (-1.25, 0.86, -0.35))):
            pts = [(-3.4, y, 0.10), (-2.2, y, 0.55), (-1.0, y, 1.75 * s), (0.05, y, 3.35 * s), (1.35, y, 4.05 * s), (2.35, y, 3.55 * s), (2.55, y, 2.70 * s), (1.95, y, 2.25 * s), (1.45, y, 2.60 * s)]
            _water_tube(kk, [(x + dx, yy, z) for x, yy, z in pts], [0.03, 0.42, 0.72, 0.78, 0.66, 0.50, 0.38, 0.26, 0.05], n=8)
        for i, (x, y, R) in enumerate(((-1.6, 0.55, 0.62), (-1.5, -0.6, 0.66), (-0.5, 0.9, 0.50), (-0.4, -0.95, 0.52), (0.35, 0.1, 0.55), (-2.6, 0.1, 0.45))):         # 발밑의 하얀 물거품
            _pivot(kk, "foam", (x, y, 0.35), lambda q: _puff(q, R, "#eafaff", i))
    p = _pivot(k, "wave", (0, 0, 0), crest)
    L, S = [], []
    for f in range(1, 21):
        t = min(1.0, (f - 1) / 15.0)
        L.append((f, (0.6 + 12.2 * (0.45 * t + 0.55 * t * t) + 0.15 * max(0, f - 16), 0, 0)))
        g = _ease(f / 4.5) * (1 - _ease((f - 15.0) / 5.0))
        S.append((f, (0.3 + 0.7 * g, 0.3 + 0.7 * g, 0.12 + 0.88 * g) if f < 20 and g > 0.03 else _s3(0.0)))
    _keys(p, "location", L, "LINEAR")
    _keys(p, "scale", S, "LINEAR")
    _keys(p, "rotation_euler", [(1, (0, -10, 0)), (6, (0, 5, 0)), (14, (0, 8, 0)), (20, (0, 14, 0))], "LINEAR", deg=True)
    r = random.Random(9)
    for i in range(14):                                         # 튀는 물방울
        R, y = r.uniform(0.16, 0.30), r.uniform(-1.8, 1.8)
        f0, x0, h = 2 + i, 0.8 + 0.85 * i, r.uniform(1.4, 3.4)
        q = _pivot(k, "drop", (0, 0, 0), lambda kk: _drop(kk, R))
        A, B = [], []
        for f in range(1, 23):
            t = min(1.0, max(0.0, (f - f0) / 8.0))
            A.append((f, (x0 + 2.2 * t, y * (1 + 0.3 * t), 1.2 + 4 * h * t * (1 - t) * 0.9)))
            B.append((f, _s3(_bump(t, 0.25, 0.4) if 0 < t < 1 and f < 22 else 0.0)))
        _keys(q, "location", A, "LINEAR")
        _keys(q, "scale", B, "LINEAR")


def kk_bub(k):
    """비누 방울 열두 개 (48 반복, 폭 5, z 0.4~5.2, 원점 = 바닥 가운데). 불투명한 진주빛 방울."""
    r = random.Random(17)
    for i in range(12):
        x0 = -2.3 + 4.6 * ((i * 0.618 + 0.13) % 1.0)
        y0, R = r.uniform(-0.6, 0.8), r.uniform(0.17, 0.36)

        def b(kk):
            import bmesh
            bm = bmesh.new()
            bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=24, radius=R)
            ob = kk._ob(bm, "#c9ecff", (0, 0, 0), (0, 0, 0), 0.25, 0.3, 0.0, True)
            _paint(ob, lambda x, y, z: _ramp([(-1.0, "#f7bfe6"), (-0.45, "#cfd2ff"), (0.15, "#bdeaff"), (1.0, "#f4fdff")], (z + 0.35 * x) / R), rough=0.25, emit=0.3)
            _stube(kk, [(R * 1.0 * math.cos(math.radians(a)) * 0.68, 0.76 * R, R * math.sin(math.radians(a)) * 0.68) for a in (28, 45, 62, 80)], [0.02 * R, 0.10 * R, 0.10 * R, 0.02 * R], "#ffffff", sides=14, rough=0.4, emit=0.5)
        _rise(k, "bub", b, 48, (i * 0.27 + 0.05 * (i % 3)) % 1.0,
              lambda q: (x0 * (0.7 + 0.35 * q) + 0.22 * math.sin(TAU * q + i), y0, 0.5 + 4.5 * q), lambda q: _bump(q, 0.22, 0.10))


# ================================================================== 날아가는 인형
def _doll(k, cloth, pants, hair, band, seed=0, mane=False, stout=1.0):
    """이 세계 인물을 줄인 둥근 인형 (키 2.6, 원점 = 몸 가운데, 앞 = +y). 팔다리를 활짝 벌림."""
    def bx(dim, loc, col, rot=(0, 0, 0), b=0.10):
        return _bevel(k.box(dim, loc, col, rot=rot, rough=0.7, bevel=0.0), b)
    w = 0.92 * stout
    bx((w, 0.56 * stout, 0.92), (0, 0, 0), cloth)
    bx((w + 0.12, 0.56 * stout + 0.12, 0.17), (0, 0, -0.34), band, b=0.05)
    for s in (1, -1):
        def arm(kk):
            _bevel(kk.box((0.34, 0.38, 0.62), (0, 0, 0.33), cloth, rough=0.7, bevel=0.0), 0.08)
            _bevel(kk.box((0.29, 0.32, 0.26), (0, 0, 0.75), SKIN, rough=0.7, bevel=0.0), 0.07)
        _pivot(k, "arm", (s * (w / 2 + 0.05), 0, 0.26), arm, rot=(0, s * 62, 0))

        def leg(kk):
            _bevel(kk.box((0.38, 0.42, 0.62), (0, 0, -0.32), pants, rough=0.7, bevel=0.0), 0.08)
            _bevel(kk.box((0.43, 0.54, 0.24), (0, 0.05, -0.72), "#4a3324", rough=0.7, bevel=0.0), 0.07)
        _pivot(k, "leg", (s * 0.24 * stout, 0, -0.44), leg, rot=(0, -s * 24, 0))
    G._lathe(k, [(0, 0.50), (0.34, 0.50), (0.42, 0.56), (0.44, 0.66), (0.44, 1.10), (0.41, 1.21), (0.33, 1.27), (0, 1.27)], SKIN, sides=40, rough=0.7)
    for s in (1, -1):                                          # 놀란 동그란 눈
        k.sphere(0.10, (s * 0.165, 0.385, 0.95), "#ffffff", scale=(1, 0.55, 1.15), rough=0.5)
        k.sphere(0.052, (s * 0.165, 0.437, 0.95), "#2a2233", scale=(1, 0.5, 1.1), rough=0.5)
    k.sphere(0.115, (0, 0.40, 0.70), "#7a2b2b", scale=(1, 0.45, 1.1), rough=0.7)       # 벌린 입
    if mane:                                                   # 먹보라 갈기 머리, 굵은 눈썹
        b = [(0, -0.12, 1.24, 0.46, 0.44, 0.30)]
        for j in range(15):
            a = math.radians(-52 + 284 * j / 14)
            w_ = (1.0, 1.16, 0.94)[j % 3]                      # 결마다 길이가 조금씩 다름
            b += [(0.47 * math.cos(a), -0.18, 0.98 + 0.42 * math.sin(a), 0.23), (0.64 * w_ * math.cos(a), -0.28, 0.93 + 0.56 * w_ * math.sin(a), 0.19), (0.78 * w_ * math.cos(a), -0.36, 0.86 + 0.66 * w_ * math.sin(a), 0.10)]
        _blob(k, b + [(0, -0.36, 0.85, 0.40, 0.20, 0.52), (0, -0.38, 0.35, 0.32, 0.18, 0.40)], hair, voxel=0.035, smooth=4, rough=0.85)
        for s in (1, -1):
            bx((0.23, 0.10, 0.085), (s * 0.18, 0.42, 1.125), hair, rot=(0, s * 16, 0), b=0.03)
            _blob(k, [(s * (0.50 * w + 0.02), 0, 0.50, 0.27, 0.32, 0.15), (s * (0.50 * w + 0.17), 0, 0.42, 0.19, 0.28, 0.13)], "#5b5566", voxel=0.04, smooth=4, rough=0.95)
    else:                                                      # 두건과 수염
        G._lathe(k, [(0, 1.40), (0.24, 1.39), (0.42, 1.30), (0.505, 1.16), (0.505, 1.07), (0.40, 1.04), (0, 1.04)], hair, sides=40, rough=0.8)
        k.sphere(0.12, (0.49, -0.10, 1.10), hair, rough=0.8)
        if seed % 2:
            _blob(k, [(x, 0.36 - 0.5 * abs(x) ** 2, 0.585 - 0.02 * math.cos(9 * x), 0.10, 0.10, 0.09) for x in (-0.30, -0.2, -0.1, 0, 0.1, 0.2, 0.30)], "#5a3a28", voxel=0.03, smooth=3, rough=0.9)


def kk_flyers(k):
    """산적 인형 열 명이 빙글빙글 돌며 하늘로 날아감 (1 -> 40, 끝엔 작아져 안 보임. 폭 14, 높이 14, 원점 = 바닥 가운데)."""
    r = random.Random(14)
    cl = ("#8a5a3c", "#6f7f4a", "#a8683a", "#5d6f86", "#94504a")
    hd = ("#7b4a8c", "#c2473a", "#3f7f78", "#d29a35", "#56649c")
    for i in range(10):
        a0 = TAU * i / 10 + 0.2
        st = (1.0, 1.22, 0.92)[i % 3]
        p = _pivot(k, "fly", (0, 0, 0), lambda kk: _doll(kk, cl[i % 5], ("#4b4038", "#5a4a3a", "#3f4652")[i % 3], hd[(i * 2) % 5], "#d9b06a", i, stout=st))
        x1, z1 = -5.9 + 11.8 * i / 9.0, 9.6 + 3.6 * ((i * 0.618 + 0.35) % 1.0)
        f0, sp, tl = 1 + (i * 3) % 7, r.choice((-1, 1)) * r.uniform(330, 470), r.uniform(-60, 60)
        x0, y0 = 0.58 * x1, (-1.9, 0.2, 2.3)[i % 3]                 # 세 줄로 서로 비켜 서서 안 부딪힘
        L, S, Q = [], [], []
        for f in range(1, 42):
            t = min(1.0, max(0.0, (f - f0) / (40.0 - f0 - 1.5 * (i % 3))))
            e = 1 - (1 - t) ** 1.55
            sw = 0.55 * math.sin(math.pi * min(1.0, 1.2 * t)) * (1 - 0.4 * t)
            L.append((f, (x0 + (x1 - x0) * e + sw * math.cos(a0 + 2.4 * TAU * e * 0.5), y0 * (1 - 0.25 * e) - 2.4 * e + 0.7 * sw * math.sin(a0 + 2.4 * TAU * e * 0.5), 1.45 + (z1 - 1.45) * e)))
            s = (1.0 - 0.45 * _ease(t)) * (1 - _ease((t - 0.84) / 0.16))
            S.append((f, _s3(_cut0(s, 0.10) if f < 41 else 0.0)))
            Q.append((f, (tl * t + 30 * math.sin(5 * t + i), sp * e, 40 * math.sin(4 * t + 2 * i))))
        _keys(p, "location", L, "LINEAR")
        _keys(p, "scale", S, "LINEAR")
        _keys(p, "rotation_euler", Q, "LINEAR", deg=True)


def kk_flyhk(k):
    """흑호 인형이 구름을 뚫고 저 위로 작아지며 날아감 (1 -> 40, 끝에 점이 되어 안 보임). 원점 = 바닥, 처음 자리 (0, 0, 3), 구름은 (0.6, -9, 10.5), 끝 자리 (1.2, -20, 19)."""
    def at(t):
        return (1.2 * t + 0.5 * math.sin(math.pi * t), -20.0 * t ** 1.15, 3.0 + 16.0 * (1 - (1 - t) ** 1.6))
    p = _pivot(k, "hk", (0, 0, 0), lambda kk: _pivot(kk, "big", (0, 0, 0), lambda q: _doll(q, "#2f2b3a", "#3b3548", "#3a2550", "#e0532f", 2, mane=True, stout=1.28), scale=1.75))
    L, S, Q = [], [], []
    for f in range(1, 42):
        t = (f - 1) / 39.0
        L.append((f, at(min(1.0, t))))
        S.append((f, _s3(0.0 if f >= 40 else 1.0 - 0.80 * _ease(min(1.0, t) ** 1.1))))
        Q.append((f, (-25 * t, 620 * (1 - (1 - min(1.0, t)) ** 1.3), 25 * math.sin(5 * t))))
    _keys(p, "location", L, "LINEAR")
    _keys(p, "scale", S, "LINEAR")
    _keys(p, "rotation_euler", Q, "LINEAR", deg=True)
    fh = next(f for f in range(1, 41) if at((f - 1) / 39.0)[1] <= -8.4)               # 구름에 닿는 프레임
    c = Vec(at((fh - 1) / 39.0))
    r = random.Random(2)
    for i in range(15):                                         # 뚫리면 둥글게 벌어지는 구름
        a = TAU * (i - 0.25) / 9 if i < 9 else TAU * i / 6      # 바로 위는 비워 인형이 안 가려짐
        q0 = 1.75 if i < 9 else 0.62
        R = r.uniform(0.95, 1.25) if i < 9 else r.uniform(0.85, 1.05)
        q = _pivot(k, "cloud", (0, 0, 0), lambda kk: _puff(kk, R, ("#ffffff", "#f3f8ff", "#e8f1fd")[i % 3], i))
        A, B = [], []
        for f in range(1, 97):
            u = max(0.0, f - fh + 3.5)
            e = 1 - math.exp(-u / (3.2 if i < 9 else 2.6))
            d = q0 + ((1.45 if i < 9 else 2.0) + 0.008 * u) * e
            A.append((f, (c[0] + 1.45 * d * math.cos(a), c[1] - 0.6 * (i % 2) - 0.5 * e, c[2] + (0.62 + 0.30 * e) * d * math.sin(a) + 1.5 * e + 0.05 * math.sin(TAU * f / 48 + i))))
            B.append((f, _s3(1 + 0.12 * math.exp(-((u - 3) / 2.5) ** 2) * (u > 0) - 0.14 * e)))
        _keys(q, "location", A, "LINEAR")
        _keys(q, "scale", B, "LINEAR")
    _puffs(k, [(0.55, "#ffffff", 2 + 2.6 * i, 14 + 2.6 * i, (lambda t, c0=at((1.5 + 2.6 * i) / 39.0), s=(-1) ** i: (c0[0] + 0.5 * s * t, c0[1] + 0.3, c0[2] - 0.8 - 0.6 * t))) for i in range(6)], 42)


def Vec(p):
    return tuple(p)


# ================================================================== 금빛 반달
def _crescent(R, W, a0, a1, n=40):
    """반지름 R 원 위의 반달 (가운데 굵기 W, 두 끝은 뾰족). 원의 가운데가 원점."""
    O, I = [], []
    for j in range(n + 1):
        u = j / n
        a = math.radians(a0 + (a1 - a0) * u)
        w = W * math.sin(math.pi * u) ** 0.85
        O.append(((R + 0.35 * w) * math.cos(a), (R + 0.35 * w) * math.sin(a)))
        I.append(((R - 0.65 * w) * math.cos(a), (R - 0.65 * w) * math.sin(a)))
    return O + I[-2:0:-1]


def kk_slash(k):
    """위에서 아래로 내려치는 굵은 금빛 반달 (1 -> 5 에 바닥까지, 8 까지 버티고 12 에 바닥 끝으로 모이며 사라짐. 폭 약 4.6, 높이 9, 원점 = 내려친 바닥).
    반달의 배가 +x (화면 왼쪽). 뒤집으려면 yaw 180 (앞뒤 모양이 같음)."""
    R, A = 4.45, 80
    cx, cz = -R * math.cos(math.radians(A)), 0.12 + R * math.sin(math.radians(A))

    def moon(kk):
        _bevel(_prism(kk, _crescent(R, 1.75, -A, A), 0.40, "#ffa826", "xz", 0.0, 0.5, 0.25), 0.08)
        _bevel(_prism(kk, _crescent(R + 0.07, 1.10, -A + 9, A - 9), 0.60, "#ffd768", "xz", 0.0, 0.5, 0.3), 0.07)
        _bevel(_prism(kk, _crescent(R + 0.14, 0.50, -A + 20, A - 20), 0.80, "#fff8e2", "xz", 0.0, 0.5, 0.4), 0.06)
    out = _pivot(k, "slash", (0, 0, 0), lambda kk: _pivot(kk, "turn", (cx, 0, cz), moon))
    turn = next(o for o in out.children if o.name.startswith("turn"))
    _keys(turn, "rotation_euler", [(f, (0, -88 * (1 - _ease((f - 0.4) / 4.4)), 0)) for f in range(1, 7)] + [(12, (0, 0, 0))], "LINEAR", deg=True)
    _keys(turn, "scale", [(f, _s3(0.72 + 0.28 * _ease(f / 4.5))) for f in range(1, 6)] + [(12, (1, 1, 1))], "LINEAR")
    _keys(out, "scale", [(1, (1, 1, 1)), (7.5, (1, 1, 1)), (9, (0.86, 1, 0.80)), (10, (0.62, 0.9, 0.52)), (11, (0.32, 0.7, 0.24)), (12, _s3(0.0))], "LINEAR")


# ================================================================== 갈라지는 산
def _mz(j, nz):
    return -2.5 + 18.5 * j / nz


def _mrad(a, z):
    """산 둘레 반지름 (a = 도는 각, z = 높이)."""
    t = max(0.0, min(1.0, z / 16.0))
    base = 8.6 * (1 - t) ** 0.92 * (1 - 0.16 * math.sin(math.pi * t)) + 0.55 * (1 - t) ** 0.2 * (t < 1)
    rg = 1 + (0.085 * math.cos(5 * a + 0.6 + 1.3 * t) + 0.05 * math.cos(9 * a + 2.0 - 2.2 * t) + 0.04 * math.sin(3 * a + 5 * t)) * (0.35 + 0.65 * min(1.0, 4 * (1 - t)))
    return max(0.02, base * rg) if t < 1 else 0.02


def _zig(z):
    """가운데 금의 들쭉날쭉한 자리."""
    t = max(0.0, min(1.0, z / 16.0))
    u = z / 2.1
    tri = 2 * abs(2 * (u / 2 - math.floor(u / 2 + 0.5))) - 1
    return 0.62 * tri * min(1.0, 2.2 * (1 - t))


def _mcol(x, y, z):
    n = 0.75 * math.sin(1.1 * x + 0.8) + 0.5 * math.sin(2.3 * x - 1.2 * y) + 0.35 * math.sin(3.9 * x + 1.0)
    st = [(-2.5, "#6fa84e"), (2.6, "#7fb557"), (4.6, "#8fbd63"), (5.3, "#a08d7c"), (9.0, "#94867d"), (11.6, "#a79a92"), (12.0, "#f4f7fb"), (16, "#ffffff")]
    return _ramp(st, z + 0.75 * n)


def _mpt(a, z):
    c, s = math.cos(a), math.sin(a)
    r = _mrad(a, z)
    return (_zig(z) * (1 - abs(c)) + r * c, 0.62 * r * s, z)


def _mount_skin(k, a0, a1, nu, nz=92, closed=False):
    V, F = [], []
    m = nu if closed else nu + 1
    for j in range(nz + 1):
        for i in range(m):
            V.append(_mpt(a0 + (a1 - a0) * i / nu, _mz(j, nz)))
    for j in range(nz):
        for i in range(nu):
            F.append((j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i))
    ob = _mesh(k, V, F, "#8fbd63", 0.95)
    return _paint(ob, _mcol, rough=0.95)


def _mount_cap(k, side, nz=92, nc=12):
    """갈라진 속살 (켜켜이 다른 흙빛)."""
    V, F = [], []
    for j in range(nz + 1):
        z = _mz(j, nz)
        a, b = _mpt(math.pi / 2, z), _mpt(-math.pi / 2, z)
        for i in range(nc + 1):
            u = i / nc
            V.append((a[0] - side * 0.0, a[1] + (b[1] - a[1]) * u, z))
    for j in range(nz):
        for i in range(nc):
            q = (j * (nc + 1) + i, j * (nc + 1) + i + 1, (j + 1) * (nc + 1) + i + 1, (j + 1) * (nc + 1) + i)
            F.append(q if side < 0 else q[::-1])
    import bmesh
    bm = bmesh.new()
    vs = [bm.verts.new(v) for v in V]
    for f in F:
        bm.faces.new([vs[i] for i in f])
    bm.normal_update()
    if sum(f.normal.x for f in bm.faces) * side > 0:           # 속살은 금 쪽(-side)을 봄
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    ob = k._ob(bm, "#8a6a52", (0, 0, 0), (0, 0, 0), 0.95, 0.0, 0.0, False)
    st = [(-2.5, "#7d5b45"), (2.0, "#93694c"), (4.0, "#b08058"), (6.5, "#8c6a58"), (9.0, "#a98a70"), (11.5, "#8d7a70"), (16, "#b8aaa2")]
    return _paint(ob, lambda x, y, z: _ramp(st, z + 0.5 * math.sin(1.4 * y)), rough=0.95)


def kk_mount0(k):
    """안 갈라진 아주 큰 산 (폭 18, 앞뒤 11, 높이 16, 바닥 아래 2.5 까지 있음, 원점 = 바닥 가운데)."""
    _mount_skin(k, 0.0, TAU, 160, closed=True)


def kk_mount(k):
    """kk_mount0 과 같은 산이 가운데가 쩍 갈라져 양쪽으로 벌어짐 (4 부터 벌어지기 시작, 24 에 활짝, 30 에 멈춤. 흙먼지는 40 까지). 벌어진 뒤 폭 약 24, 갈라진 틈 위쪽 폭 약 7.5."""
    for side in (1, -1):
        def half(kk):
            b = (-3.5 * side, 0, 0)

            def inner(q):
                a0 = -math.pi / 2 if side > 0 else math.pi / 2
                _mount_skin(q, a0, a0 + math.pi, 80)
                _mount_cap(q, side)
            _pivot(kk, "in", b, inner)
        p = _pivot(k, "half", (3.5 * side, 0, 0), half)
        L, Q = [], []
        for f in range(1, 33):
            t = (f - 3.0) / 21.0
            e = _ease(t) if t < 1 else 1.0
            e = 0.35 * e + 0.65 * _ease(max(0.0, t)) ** 1.4 if t < 1 else 1.0
            wob = 0.05 * math.exp(-max(0, f - 22) / 3.0) * math.sin(1.9 * (f - 22)) if f > 22 else 0.0
            sh = 0.06 * math.sin(2.6 * f) * _ease(f / 3.0) * (1 - _ease((f - 14) / 8.0))
            L.append((f, (side * (3.5 + 1.75 * e) + sh, 0, -0.35 * e)))
            Q.append((f, (0, side * (9.5 * e + 9.5 * wob), 0)))
        _keys(p, "location", L, "LINEAR")
        _keys(p, "rotation_euler", Q, "LINEAR", deg=True)
    r = random.Random(7)
    it = []
    for i in range(18):                                         # 산 밑에서 뭉게뭉게 피는 흙먼지
        x = -8.5 + 17 * i / 17.0
        y = 5.0 * math.sqrt(max(0.05, 1 - (x / 10.0) ** 2)) + 0.6
        f0 = 4 + 0.8 * abs(x)
        it.append((r.uniform(1.1, 1.75), DUST[i % 3], f0, f0 + r.uniform(22, 28), lambda t, x=x, y=y, h=r.uniform(1.4, 3.0): (x * (1 + 0.30 * t), y + 1.2 * t, 0.5 + h * t)))
    for i in range(9):                                          # 금에서 뿜어 나오는 먼지
        z = 1.5 + 12.0 * i / 8.0
        yy = 0.62 * _mrad(math.pi / 2, z)
        sg = 1 if i % 2 else -1
        it.append((r.uniform(0.65, 1.0), DUST[(i + 1) % 3], 3 + (8 - i) * 0.6, 21 + (8 - i) * 0.6, lambda t, z=z, yy=yy, sg=sg: (_zig(z) + sg * 1.6 * t, yy + 0.4 + 2.2 * t, z + 0.8 * t)))
    _puffs(k, it, 41)
    for i in range(9):                                          # 떨어지는 바위 조각
        x, z = _zig(5 + i) + (0.5 if i % 2 else -0.5), 5.0 + 9.0 * ((i * 0.618) % 1.0)
        R, f0, sg = r.uniform(0.35, 0.7), 5 + 1.3 * i, (1 if i % 2 else -1)
        yy = 0.62 * _mrad(math.pi / 2, z) + 0.6
        q = _pivot(k, "rock", (0, 0, 0), lambda kk: _bevel(T._rock(kk, R, (0, 0, 0), ("#94867d", "#a98a70", "#8a6a52")[i % 3], 30 + i, rough=0.95, sub=2), 0.05 * R))
        A, B, C = [], [], []
        for f in range(1, 42):
            t = max(0.0, (f - f0) / 14.0)
            zz = z + 2.0 * t - 11.0 * t * t
            A.append((f, (x + sg * 2.4 * t, yy + 2.6 * min(t, 1.2), max(-1.5, zz))))
            B.append((f, _s3(_ease(min(1.0, 4 * t)) if zz > -1.4 and t > 0 else 0.0)))
            C.append((f, (260 * t, 190 * t * sg, 0)))
        _keys(q, "location", A, "LINEAR")
        _keys(q, "scale", B, "LINEAR")
        _keys(q, "rotation_euler", C, "LINEAR", deg=True)


# ================================================================== 먼지, 떨림, 기운
def kk_ring(k):
    """발밑에서 동그랗게 퍼지는 흙먼지 고리 (1 -> 20 에 지름 6.4, 그 뒤 안 보임. 원점 = 바닥)."""
    r = random.Random(11)
    it = []
    for i in range(16):
        a = TAU * i / 16
        R = r.uniform(0.36, 0.52)
        it.append((R, DUST[i % 3], 0.4 + 0.5 * (i % 3), 18.5 + 0.5 * (i % 3), lambda t, a=a, R=R: ((0.7 + 2.5 * (1 - (1 - t) ** 2.2)) * math.cos(a), (0.7 + 2.5 * (1 - (1 - t) ** 2.2)) * math.sin(a), 0.08 + 0.75 * R + 0.45 * t)))
    _puffs(k, it, 21)


def kk_dust(k):
    """발차기하다 넘어질 때 풀썩 이는 먼지 (1 -> 16, 폭 5, 높이 2.2, 원점 = 바닥)."""
    r = random.Random(23)
    it = []
    for i in range(13):
        a = math.pi * (i + 0.5) / 13
        sg, R = (1 if i % 2 else -1), r.uniform(0.36, 0.62)
        d = r.uniform(1.0, 2.0)
        it.append((R, DUST[i % 3], 0.3 + 0.25 * (i % 4), 14.5 + 0.4 * (i % 4), lambda t, a=a, d=d, sg=sg, R=R: ((0.5 + d * (1 - (1 - t) ** 2)) * math.cos(a), 0.9 * sg * math.sin(a) * (0.4 + 0.6 * t) + 0.3, 0.7 * R + (0.35 + 1.25 * math.sin(a) ** 2 * (d - 0.7)) * (1 - (1 - t) ** 1.8))))
    _puffs(k, it, 17)


def kk_tremor(k):
    """떨리는 발 둘레로 퍼지는 구릿빛 물결 고리 (48 반복, 지름 6 까지, 바닥 위 0.08~0.2, 원점 = 바닥)."""
    for i in range(4):
        p = _pivot(k, "ring", (0, 0, 0.14), lambda kk: kk.torus(1.0, 0.085, (0, 0, 0), ("#c9713a", "#e39a5a")[i % 2], seg=128, ring=20, rough=0.6, emit=0.3))
        L, S = [], []
        for f in range(1, 50):
            q = ((f - 1) / 48.0 + i / 4.0) % 1.0
            s = 0.55 + 2.35 * q
            on = 0.03 < q < 0.97
            S.append((f, (s, s, 0.8) if on else _s3(0.0)))
            L.append((f, (0.03 * math.sin(TAU * 12 * (f - 1) / 48.0 + i), 0, 0.14 - 0.22 * (_ease((q - 0.35) / 0.65) + (1 - _ease(q / 0.12)) * (q < 0.12)))))
        _keys(p, "location", L, "LINEAR", cyc=True)
        _keys(p, "scale", S, "LINEAR", cyc=True)


AURA = [(0.0, "#ffe792"), (0.35, "#ffd860"), (0.7, "#ffc53d"), (1.0, "#f79a1f")]


def kk_aura(k):
    """인물 뒤에서 피어오르는 금빛 기운 (48 반복, 폭 6.4, 높이 약 9, 모두 y -0.9 뒤라 얼굴을 안 가림. 원점 = 사람 발)."""
    for i, (x, y, r, h, ln, ph) in enumerate(((0.0, -2.6, 2.05, 8.6, 0.05, 0.0), (1.55, -2.2, 1.15, 6.4, 0.22, 0.35), (-1.55, -2.2, 1.20, 6.8, -0.22, 0.7), (2.45, -1.7, 0.72, 3.9, 0.35, 0.15), (-2.45, -1.7, 0.72, 4.2, -0.35, 0.55))):
        _waver(_pivot(k, "au", (x, y, -0.25), lambda kk: _flame(kk, r, h, ln, 1.4 * i, emit=0.4, st=AURA)), 48, 0.6, ph)
    for i in range(8):
        x = (2.9, -2.8, 2.2, -2.3, 3.1, -3.2, 1.8, -1.7)[i]
        R = (0.30, 0.26, 0.34, 0.24)[i % 4]
        _rise(k, "bit", lambda kk: _spark_shape(kk, R, GOLD_HI, 0.6, th=0.18), 48, (i * 0.382) % 1.0,
              lambda q: (x + 0.2 * math.sin(TAU * q + i), -0.7, 1.0 + 6.0 * q), lambda q: _bump(q))


# ================================================================== 별, 빛살, 바람 줄, 꽃잎
def kk_star(k):
    """하늘 저 멀리에서 뿅 반짝이는 별 (1 -> 6 에 커졌다 14 까지 작아져, 뒤로는 작은 별로 남아 은은히 깜박. 가장 클 때 폭 3.2, 원점 = 별 가운데)."""
    p = _pivot(k, "star", (0, 0, 0), lambda kk: _spark_shape(kk, 1.6, "#ffe48f", 0.7, th=0.16))
    q = _pivot(k, "star_in", (0, 0.04, 0), lambda kk: _pivot(kk, "d", (0, 0, 0), lambda c: _spark_shape(c, 0.95, "#fffdf2", 0.75, th=0.34), rot=(0, 45, 0)))
    K, Q = [], []
    for f in range(1, 98):
        s = _ease((f - 0.5) / 4.5) * (1 - 0.70 * _ease((f - 6) / 8.0)) + 0.10 * math.exp(-((f - 6) / 1.4) ** 2)
        s *= 1 + 0.12 * math.sin(TAU * (f - 14) / 32.0) * _ease((f - 14) / 6.0)
        K.append((f, _s3(_cut0(s, 0.05))))
        Q.append((f, (0, 90 * _ease((f - 1) / 13.0), 0)))
    for o in (p, q):
        _keys(o, "scale", K, "LINEAR")
        _keys(o, "rotation_euler", Q, "LINEAR", deg=True)


def kk_flash(k, out=None):
    """벌떡 일어날 때 뒤에 퍼지는 굵은 빛살판 (1 -> 10 에 활짝, 뒤로 버티며 아주 천천히 흔들. 폭 13, 바닥 위 높이 14, 판은 y -1.0~-1.5, 가운데 z 6)."""
    for i, (y, q, m, col, em) in enumerate(((-1.42, 1.0, 14, "#ffd08a", 0.15), (-1.22, 0.76, 14, "#ffe6bd", 0.18), (-1.02, 0.50, 14, "#fff4df", 0.22))):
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
            if out:                                                  # out 부터 여덟 프레임 동안 작아지며 사라짐
                s *= max(0.001, 1.0 - _ease(min(1.0, max(0.0, (f - out) / 8.0))))
            S.append((f, (s, 1, s)))
            Q.append((f, (0, (8 * (1 - _ease(t)) + 1.6 * math.sin(TAU * max(0, f - 10) / 96.0)), 0)))
        _keys(p, "scale", S, "LINEAR")
        _keys(p, "rotation_euler", Q, "LINEAR", deg=True)


def kk_flash2(k):
    """kk_flash 와 같지만 번쩍 커졌다가 14 -> 22 에 사라짐."""
    kk_flash(k, 14)


def kk_speed(k):
    """피할 때 뒤(-y)로 흐르는 굵은 바람 줄 여덟 (1 -> 14, 15 부터 안 보임. 폭 6, z 0.6~5.6, 가운데 몸 자리는 비움).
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


def _petal(k, R, col, hi):
    """통통한 꽃잎 (끝이 살짝 갈라진 방울 모양)."""
    n, m = 40, 7
    V, F = [], []

    def edge(a):
        s = math.sin(a)
        return R * (0.66 + 0.34 * s - 0.16 * math.exp(-((a - math.pi / 2) / 0.28) ** 2)) * (1 - 0.10 * math.cos(a) ** 2)
    V.append((0, 0.17 * R, 0))
    V.append((0, -0.17 * R, 0))
    for sg in (1, -1):
        for j in range(1, m if sg < 0 else m + 1):
            q = j / m
            for i in range(n):
                a = TAU * i / n
                a = a if a < TAU * 0.75 else a - TAU
                e = edge(a) * q
                x, z = e * math.cos(a), e * math.sin(a)
                V.append((x, sg * 0.17 * R * math.sqrt(max(0.0, 1 - q * q)) + 0.22 * z * z / R, z))
    A = lambda j, i: 2 + (j - 1) * n + i % n
    B = lambda j, i: A(m, i) if j == m else 2 + m * n + (j - 1) * n + i % n
    for i in range(n):
        F += [(0, A(1, i), A(1, i + 1)), (1, B(1, i + 1), B(1, i))]
        for j in range(1, m):
            F += [(A(j, i), A(j + 1, i), A(j + 1, i + 1), A(j, i + 1)), (B(j, i + 1), B(j + 1, i + 1), B(j + 1, i), B(j, i))]
    ob = _mesh(k, V, F, col, 0.7, 0.2)
    return _paint(ob, lambda x, y, z: _ramp([(-0.35, hi), (0.75, col)], z / R), rough=0.7, emit=0.2)


def kk_confetti(k):
    """굵은 꽃잎이 인물 뒤에서 흩날림 (48 반복, 폭 13, z 0.5~12, 모두 y -1.6 뒤. 원점 = 바닥 가운데)."""
    r = random.Random(31)
    cols = (("#ff9fb5", "#ffd9e0"), ("#ffd3a0", "#fff1d8"), ("#fff4ea", "#ffe0d0"), ("#ff8d74", "#ffc9b0"))
    for i in range(30):
        x0 = -6.6 + 13.2 * ((i * 0.618 + 0.17) % 1.0)
        z0 = 3.0 + 9.4 * ((i * 0.414 + 0.3) % 1.0)
        y0, R = r.uniform(-4.6, -1.7), r.uniform(0.40, 0.60)
        t0, s1, s2 = r.uniform(0, 360), r.choice((-1, 1)), r.choice((1, 2))
        _rise(k, "petal", lambda kk: _petal(kk, R, *cols[i % 4]), 48, (i * 0.29) % 1.0,
              lambda q: (x0 - 1.2 * (q - 0.5) + 0.35 * math.sin(TAU * q + i), y0, max(0.35, z0 - 3.6 * q)), lambda q: _bump(q, 0.16, 0.18),
              rot=lambda q: (28 * math.sin(TAU * q + i), t0 + s1 * 200 * q, 40 * math.sin(s2 * TAU * q + 2 * i)))


# ------------------------------------------------------------------ 목록
NAMES = ("kk_swirl kk_wave kk_flyers kk_slash kk_mount kk_mount0 kk_hit kk_ring kk_tremor kk_flash kk_flash2 kk_star kk_flyhk kk_dust kk_aura kk_confetti kk_speed kk_bub").split()
_SHADOW = ("kk_mount", "kk_mount0")                              # 산은 스스로 그림자가 져야 입체로 보임


def _build(name):
    fn = G._clean(globals()[name])

    def b(k):
        fn(k)
        for o in k.root.children_recursive:                      # 빛·물·먼지는 그림자를 안 만듦
            q, puff = o, name not in _SHADOW
            while q is not None and not puff:
                puff = q.name.startswith("puff")
                q = q.parent
            if puff:
                o.visible_shadow = False
    b.__doc__ = fn.__doc__
    return b


BUILDERS = {n: _build(n) for n in NAMES}
SIZES = {
    "kk_swirl": dict(size=(7.4, 7.4, 8.2)), "kk_wave": dict(size=(15.5, 4.0, 4.6)), "kk_flyers": dict(size=(14.0, 6.0, 14.0)), "kk_slash": dict(size=(4.6, 0.8, 9.0)),
    "kk_mount": dict(size=(24.0, 14.0, 16.0)), "kk_mount0": dict(size=(18.0, 11.0, 16.0)), "kk_hit": dict(size=(5.6, 5.6, 2.8)), "kk_ring": dict(size=(6.8, 6.8, 1.2)),
    "kk_tremor": dict(size=(6.2, 6.2, 0.2)), "kk_flash": dict(size=(13.0, 0.6, 14.0)), "kk_flash2": dict(size=(13.0, 0.6, 14.0)), "kk_star": dict(size=(3.2, 0.7, 3.2)), "kk_flyhk": dict(size=(7.0, 22.0, 19.0)),
    "kk_dust": dict(size=(5.2, 3.0, 2.2)), "kk_aura": dict(size=(6.6, 4.0, 8.8)), "kk_confetti": dict(size=(13.5, 3.4, 12.0)), "kk_speed": dict(size=(6.0, 10.0, 6.0)), "kk_bub": dict(size=(5.0, 1.8, 5.2)),
}

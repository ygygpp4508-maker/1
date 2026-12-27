# -*- coding: utf-8 -*-
"""38편 "죽은 척만 하는 최강 헌터" 능력 효과. 전부 직접 모델링 (2026-12, 상업용 OK). 실제 작품의 디자인을 닮지 않은 창작 모양.

kingdom_props 끝에서 BUILDERS / SIZES 에 합쳐 proplib 에서 쓴다 (jj_fx_install.py).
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
JADE, JADE_HI, JADE_DK = "#3fb8a4", "#8fe6d2", "#1f7f78"
SKY, SKY_HI, SKY_DK = "#3fb4f2", "#dff5ff", "#1c7fd0"
# 능력 구슬 열두 색 (밝은 쪽, 가운데, 어두운 쪽)
HUES = [(JADE_HI, JADE, JADE_DK), ("#ffb98a", "#f2703a", "#b8431c"), ("#a8e2ff", "#3fa6ea", "#1c62b0"), ("#ffe79a", "#f3b52e", "#b97812"),
        ("#ffb3c6", "#e8648c", "#a93760"), ("#cdb8ff", "#8a68d8", "#54389c"), ("#c5ec9a", "#6fb845", "#3d7d28"), ("#ffa59a", "#dc4a42", "#952824"),
        ("#a9f0f0", "#38b7c6", "#1b7486"), ("#f3c4f2", "#c266c4", "#7f3686"), ("#fff0c8", "#e6c58a", "#a8803f"), ("#b9c8ff", "#5a78dc", "#304496")]


def _s3(s):
    return (s, s, s)


# ================================================================== 불
FIRE = [(0.0, "#fff0a0"), (0.32, "#ffd445"), (0.62, "#ff9a2a"), (0.86, "#f4622a"), (1.0, "#e2401f")]


def _flame(k, r, h, lean=0.18, ph=0.0, emit=0.6):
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
    return _paint(ob, lambda x, y, z: _ramp(FIRE, next(it)), rough=0.7, emit=emit)


def _waver(p, P0, amp=1.0, ph=0.0):
    """불꽃이 일렁임 (P0 반복, 부드럽게)."""
    _cyc(p, "scale", lambda u: (1 - 0.05 * amp * _sin(u, 3, ph), 1 - 0.05 * amp * _sin(u, 3, ph), 1 + 0.10 * amp * _sin(u, 3, ph) + 0.04 * amp * _sin(u, 5, ph)), P0)
    _cyc(p, "rotation_euler", lambda u: (2.5 * amp * _sin(u, 2, ph), 6 * amp * _sin(u, 2, ph + 0.3), 0), P0, deg=True)


def _rise(k, name, fn, P0, ph, path, size, n=24):
    """위로 솟으며 작아지는 조각 (P0 반복). path(q) -> 자리, size(q) -> 크기 (q 0..1)."""
    p = _pivot(k, name, (0, 0, 0), fn)
    L, S = [], []
    for j in range(n + 1):
        q = ((j % n) / n + ph) % 1.0
        L.append((1 + j * P0 / n, path(q)))
        S.append((1 + j * P0 / n, _s3(size(q))))
    _keys(p, "location", L, "LINEAR", cyc=True)
    _keys(p, "scale", S, "LINEAR", cyc=True)


def _bump(q, a=0.25, b=0.45):
    """0 -> 1 -> 0 (올라오는 구간 a, 사라지는 구간 b). 아주 작으면 0."""
    s = _ease(min(1.0, q / a, (1 - q) / b))
    return 0.0 if s < 0.12 else s


def jj_fire(k):
    """손 앞에서 피는 불 (48 반복, 폭 2.2, 높이 약 3.2, 원점 = 불 아래 가운데)."""
    _waver(_pivot(k, "fl_main", (0, 0, 0), lambda kk: _flame(kk, 0.78, 2.75, 0.10)), 48)
    for i, (x, y, r, h, ln, ph) in enumerate(((0.70, 0.22, 0.44, 1.60, 0.40, 0.35), (-0.74, 0.20, 0.45, 1.85, -0.40, 0.70), (0.10, 0.64, 0.33, 1.20, 0.05, 0.15), (-0.15, -0.40, 0.40, 1.25, 0.1, 0.55))):
        _waver(_pivot(k, "fl_side", (x, y, 0.02), lambda kk: _flame(kk, r, h, ln, 2.0 * i)), 48, 1.25, ph)
    for i in range(5):                                          # 위로 떨어져 오르는 불씨
        x = (0.55, -0.5, 0.15, -0.25, 0.4)[i]
        _rise(k, "ember", lambda kk: _flame(kk, 0.15, 0.42, 0.1, i), 48, (i * 0.382) % 1.0,
              lambda q, x=x, i=i: (x * (0.7 + 0.8 * q) + 0.12 * math.sin(TAU * q + i), 0.25, 1.35 + 1.75 * q), lambda q: _bump(q))


def jj_firewave(k):
    """원점에서 +y 로 달려오는 굵은 불 파도 (1 -> 16 에 y 14 도착, 20 부터 안 보임. 폭 4, 높이 3.2, 원점 = 바닥)."""
    def front(kk):
        for i, (x, y, r, h) in enumerate(((0.0, 0.25, 0.95, 3.15), (0.95, 0.0, 0.80, 2.60), (-0.95, -0.05, 0.82, 2.75), (1.58, -0.45, 0.55, 1.75), (-1.58, -0.50, 0.55, 1.65), (0.48, 0.72, 0.60, 1.55), (-0.50, 0.66, 0.62, 1.70))):
            f = _pivot(kk, "fl", (x, y, -0.08), lambda q: _flame(q, r, h, 0.12 * (1 if i % 2 else -1), 1.7 * i))
            _keys(f, "scale", [(j, (1 - 0.06 * math.sin(1.1 * j + 2 * i), 1 - 0.06 * math.sin(1.1 * j + 2 * i), 1 + 0.13 * math.sin(1.1 * j + 2 * i))) for j in range(1, 21)], "LINEAR")
    p = _pivot(k, "wave", (0, 0.6, 0), front)
    L, S = [], []
    for f in range(1, 21):
        t = min(1.0, (f - 1) / 15.0)
        L.append((f, (0, 0.6 + 12.9 * (0.35 * t + 0.65 * t * t) + 0.12 * max(0, f - 16), 0)))
        g = _ease((f - 0.2) / 4.0) * (1 - _ease((f - 15.0) / 5.0))
        h = 0.22 + 0.78 * g
        S.append((f, (h, h, 0.08 + 0.92 * g) if g > 0.02 else _s3(0.0)))
    S[-1] = (20, _s3(0.0))
    _keys(p, "location", L, "LINEAR")
    _keys(p, "scale", S, "LINEAR")
    _keys(p, "rotation_euler", [(1, (14, 0, 0)), (6, (20, 0, 0)), (14, (16, 0, 0)), (18, (4, 0, 0))], "LINEAR", deg=True)       # 끝이 뒤로 눕고 달림
    r = random.Random(5)
    for j in range(8):                                          # 지나간 자리에 남는 불꽃 (뒤에서부터 꺼짐)
        y = 0.4 + 1.55 * j
        t = math.sqrt(max(0.0, (y - 0.1) / 12.9 / 0.65 + (0.35 / 1.3) ** 2)) - 0.35 / 1.3
        f0 = 1.6 + 15 * t
        for i, x in enumerate((1.15, -0.1, -1.2) if j % 2 else (0.75, -0.75)):
            R, H = r.uniform(0.42, 0.56), r.uniform(1.0, 1.45)
            q = _pivot(k, "trail", (x + r.uniform(-0.2, 0.2), y + r.uniform(-0.3, 0.3), -0.05), lambda kk: _flame(kk, R, H, r.uniform(-0.2, 0.2), 3.1 * i + j))
            K = []
            for f in range(1, 21):
                s = _ease((f - f0) / 2.5) * (1 - _ease((f - max(f0 + 3.0, 9.0)) / 6.0))
                s = 0.0 if s < 0.14 or f == 20 else s
                K.append((f, (s, s, s * (1 + 0.1 * math.sin(1.2 * f + i + j)))))
            _keys(q, "scale", K, "LINEAR")


# ================================================================== 번개
def _zig_poly(pts, w):
    """꺾은선 pts [(x, z)] 를 굵기 w 목록으로 두껍게 한 다각형 (양 끝은 뾰족)."""
    L, R = [], []
    m = len(pts)
    for i, (x, z) in enumerate(pts):
        if i in (0, m - 1):
            if w[i] <= 0:
                L.append((x, z))
                continue
        a = pts[max(0, i - 1)]
        b = pts[min(m - 1, i + 1)]
        d0 = (x - a[0], z - a[1]) if i else (b[0] - x, b[1] - z)
        d1 = (b[0] - x, b[1] - z) if i < m - 1 else d0
        n0 = math.hypot(*d0)
        n1 = math.hypot(*d1)
        nx, nz = -(d0[1] / n0 + d1[1] / n1), d0[0] / n0 + d1[0] / n1
        q = math.hypot(nx, nz)
        nx, nz = nx / q, nz / q
        c = max(0.62, nx * -d0[1] / n0 + nz * d0[0] / n0)
        h = w[i] / 2 / c
        L.append((x + nx * h, z + nz * h))
        R.append((x - nx * h, z - nz * h))
    return L + R[::-1]


def _bolt_plate(k, pts, w, th, col, emit, y=0.0, b=0.07):
    return _bevel(_prism(k, _zig_poly(pts, w), th, col, "xz", y, 0.5, emit), b)


BOLT = [(0.35, 12.2), (-0.75, 9.7), (0.62, 8.7), (-0.62, 6.0), (0.70, 5.05), (-0.45, 2.75), (0.40, 2.05), (0.0, 0.0)]


def jj_bolt(k):
    """하늘에서 내려치는 굵은 하늘색 번개 (1 -> 4 에 바닥에 닿음, 8 까지 버티고 12 에 사라짐. 폭 2.6, 높이 12.2, 원점 = 맞는 바닥)."""
    def body(kk):
        w = [1.05, 1.0, 0.98, 0.92, 0.86, 0.74, 0.62, 0]
        _bolt_plate(kk, BOLT, w, 0.44, SKY, 0.6)
        _bolt_plate(kk, [(x - (0.13 if i == 0 else 0), z + (0.55 if i == 7 else -0.30 if i == 0 else 0)) for i, (x, z) in enumerate(BOLT)], [0.45 * v for v in w], 0.66, SKY_HI, 0.75, b=0.05)
        _bolt_plate(kk, [(-0.55, 8.95), (-1.30, 7.95), (-0.85, 7.70), (-1.55, 6.45)], [0.48, 0.44, 0.36, 0], 0.26, "#6fcbf8", 0.6, b=0.05)
        _bolt_plate(kk, [(0.55, 5.20), (1.25, 4.35), (0.85, 4.05), (1.50, 2.95)], [0.44, 0.40, 0.32, 0], 0.26, "#6fcbf8", 0.6, b=0.05)
    top = _pivot(k, "bolt", (0, 0, 12.2), lambda kk: _pivot(kk, "b", (0, 0, -12.2), body))
    _keys(top, "scale", [(1, (0.7, 0.8, 0.10)), (2, (0.85, 0.9, 0.42)), (3, (1.0, 1.0, 0.80)), (4, (1.10, 1.1, 1.0)), (6, (1.0, 1.0, 1.0)), (8, (0.94, 0.95, 1.0)), (10, (0.55, 0.6, 1.0)), (11, (0.34, 0.40, 1.0)), (12, _s3(0.0))], "LINEAR")
    _keys(top, "location", [(1, (0, 0, 12.2)), (12, (0, 0, 12.2))], "LINEAR")


def jj_boltwave(k):
    """원점에서 +y 로 뻗는 굵은 번개 세 줄기 (1 -> 5 에 y 14 까지, 12 에 사라짐. 폭 약 4.2, z 1.1~2.1, 원점 = 바닥)."""
    # 가운데 큰 줄기와 부채처럼 벌어지는 양옆 줄기 (모두 위를 봄): 하늘색 판 위에 하얀 속
    for i, (x0, z0, yaw, W, amp, L_, col, f0) in enumerate(((0.0, 1.9, 0, 1.10, 0.62, 14.0, SKY, 0), (0.75, 1.3, -6.5, 0.74, 0.46, 12.0, "#58c2f7", 0.6), (-0.75, 1.3, 6.5, 0.74, 0.46, 12.8, "#58c2f7", 1.0))):
        def strand(kk):
            n = 7
            pts, y = [(0.0, 0.0)], 0.0
            for j in range(1, n):                                 # 길게, 짧게 꺾임을 되풀이
                y += (0.27 if j % 2 else 0.035) * L_
                pts.append(((1 if (j + i) % 2 else -1) * amp * (0.95 if j % 4 else 1.1), y))
            pts.append((0.0, L_))
            w = [0.6 * W] + [W * (1 - 0.035 * j) for j in range(1, n)] + [0]

            def flat(q):
                _bolt_plate(q, pts, w, 0.20, col, 0.6)
                _bolt_plate(q, [(x, z + (0.25 if a == 0 else -0.9 if a == n else 0)) for a, (x, z) in enumerate(pts)], [0.42 * v for v in w], 0.36, SKY_HI, 0.75, b=0.05)
            _pivot(kk, "flat", (0, 0, 0), flat, rot=(-90, 0, 0))
        p = _pivot(k, "strand", (x0, 0, z0), strand, rot=(0, 0, yaw))
        K = []
        for f in range(1, 13):
            g = 0.06 + 0.94 * _ease((f - f0) / 4.2)
            w = (0.55 + 0.45 * _ease(f / 4.0)) * (1 - _ease((f - 6.5 - 0.4 * i) / 5.0))
            K.append((f, (w, g, w) if f < 12 and w > 0.20 else _s3(0.0)))
        _keys(p, "scale", K, "LINEAR")


# ================================================================== 충격 별
def jj_hit(k):
    """맞은 바닥에서 톡 터지는 통통한 충격 별 (1 -> 5 에 활짝, 14 에 사라짐. 폭 5, 높이 2.8, 원점 = 바닥)."""
    from mathutils import Vector
    r = random.Random(3)
    dirs = [(TAU * i / 9, 14, 2.35) for i in range(9)] + [(TAU * (i + 0.5) / 6, 46, 2.45) for i in range(6)] + [(0.4, 88, 2.55)]

    def star(kk):
        kk.sphere(0.85, (0, 0, 0.1), CREAM, rough=0.6, emit=0.5)
        for a, el, L in dirs:
            e = math.radians(el)
            d = Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
            L *= r.uniform(0.86, 1.08)

            def spike(q):
                ob = G._lathe(q, [(z_[0], z_[1]) for z_ in _curve([(0.0, 0.3), (0.50, 0.35), (0.46, 0.62), (0.30, 0.62 * L), (0.12, 0.93 * L), (0.0, L)], 5)], GOLD, sides=28, rough=0.6, emit=0.5)
                _paint(ob, lambda x, y, z: _ramp([(0.30, "#fff3d0"), (0.52, "#ffdc6e"), (0.80, "#ffab3a"), (1.0, "#f4742c")], z / L), rough=0.6, emit=0.55)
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


# ================================================================== 능력 구슬
def _moon(k, R, side=1, col=CREAM):
    """구슬 겉면에 도톰하게 얹힌 초승달 (side +1 앞, -1 뒤)."""
    n, m = 36, 8
    a0 = math.radians(128)                                      # 바깥 호가 도는 반각
    ro = 0.62 * R
    tip = (ro * math.cos(a0), ro * math.sin(a0))
    c = 0.30 * R                                                 # 안쪽 호의 가운데 (바깥 호 가운데에서 떨어진 만큼)
    ri = math.hypot(tip[0] + c, tip[1])
    b0 = math.atan2(tip[1], tip[0] + c)
    V, F = [], []
    for i in range(n + 1):
        u = -1 + 2 * i / n
        A = (ro * math.cos(a0 * u), ro * math.sin(a0 * u))
        B = (-c + ri * math.cos(b0 * u), ri * math.sin(b0 * u))
        for j in range(m + 1):
            v = j / m
            x, z = A[0] + (B[0] - A[0]) * v, A[1] + (B[1] - A[1]) * v
            x += 0.02 * R
            t = 1 - (2 * v - 1) ** 2                            # 가운데가 도톰, 가장자리는 구슬 속으로 파묻힘
            h = R * (1 - 0.03 + 0.09 * math.sqrt(max(0.0, t)) * min(1.0, 5 * (1 - abs(u))))
            y = math.sqrt(max(0.0, h * h - x * x - z * z))
            ca, sa = math.cos(math.radians(28)), math.sin(math.radians(28))
            V.append((side * (x * ca - z * sa), side * y, x * sa + z * ca))
    for i in range(n):
        F += [(i * (m + 1) + j, (i + 1) * (m + 1) + j, (i + 1) * (m + 1) + j + 1, i * (m + 1) + j + 1) for j in range(m)]
    ob = _mesh(k, V, F, col, 0.5, 0.55)
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.normal_update()
    if sum(f.normal.y for f in bm.faces) * side < 0:            # 열린 면이라 바깥쪽을 보게 맞춤
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def _orb(k, R=0.5, hue=HUES[0], moon=True):
    """능력 구슬: 위는 밝고 아래는 깊은 색, 앞뒤에 크림색 초승달, 왼쪽 위에 동그란 빛점."""
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=56, v_segments=32, radius=R)
    ob = k._ob(bm, hue[1], (0, 0, 0), (0, 0, 0), 0.45, 0.4, 0.0, True)
    st = [(-0.95, hue[2]), (-0.15, hue[1]), (0.45, hue[1]), (1.0, hue[0])]
    _paint(ob, lambda x, y, z: _ramp(st, z / R), rough=0.45, emit=0.4)
    if moon:
        _moon(k, R)
        _moon(k, R, -1)
    d = (0.50, 0.62, 0.60)
    q = math.sqrt(sum(c * c for c in d))
    for s in (1, -1):
        k.sphere(0.105 * R, tuple(0.965 * R * c / q * (1 if i == 2 else s) for i, c in enumerate(d)), "#ffffff", rough=0.5, emit=0.6)


def jj_orb(k):
    """옥빛 능력 구슬 (지름 1, 원점 = 구슬 가운데, 48 반복으로 두둥실). 둘레에 작은 별 셋."""
    p = _pivot(k, "orb", (0, 0, 0), lambda kk: _orb(kk))
    _cyc(p, "location", lambda u: (0, 0, 0.09 * _sin(u)), 48)
    _cyc(p, "rotation_euler", lambda u: (0, 5 * _sin(u, 1, 0.25), 9 * _sin(u, 1, 0.1)), 48, deg=True)
    for i, (x, z, R) in enumerate(((0.82, 0.52, 0.22), (-0.80, 0.30, 0.19), (0.62, -0.62, 0.17))):
        s = _pivot(k, "tw", (x, 0.15, z), lambda kk: _spark_shape(kk, R, GOLD_HI, 0.7, th=0.18))
        _cyc(s, "scale", lambda u, i=i: _s3(max(0.0, (_sin(u, 1, i / 3.0) + 0.25) / 1.25)), 48)


def jj_orb_out(k):
    """가슴(원점)에서 구슬이 나와 앞으로 3, 위로 2 떠 감 (1 -> 30, 뒤로는 그 자리에서 살살 두둥실. 지름 1). 옥빛 방울이 꼬리처럼 따라옴."""
    def at(t):
        e = _ease(t)
        return (0.35 * math.sin(math.pi * e), 3.0 * (1 - (1 - e) ** 1.35), 2.0 * e ** 1.25 - 0.12 * math.sin(math.pi * e))
    p = _pivot(k, "orb", (0, 0, 0), lambda kk: _orb(kk))
    L, S, Q = [], [], []
    for f in list(range(1, 31)) + list(range(32, 127, 2)):
        t = min(1.0, (f - 1) / 29.0)
        x, y, z = at(t)
        b = 0.09 * math.sin(TAU * (f - 30) / 48.0) * _ease((f - 30) / 16.0)
        L.append((f, (x, y, z + b)))
        S.append((f, _s3(0.12 + 0.88 * _ease((f - 1) / 12.0) + 0.06 * math.sin(math.pi * min(1.0, max(0.0, (f - 10) / 8.0))))))
        Q.append((f, (-22 * (1 - _ease(t)), 0, 30 * (1 - _ease(t)))))
    _keys(p, "location", L, "LINEAR")
    _keys(p, "scale", S, "LINEAR")
    _keys(p, "rotation_euler", Q, "LINEAR", deg=True)
    r = random.Random(4)
    for i in range(9):
        t0 = 0.06 + 0.085 * i
        x, y, z = at(t0)
        a = i * 2.4
        dx, dz = 0.34 * math.cos(a), 0.34 * math.sin(a)
        R = r.uniform(0.11, 0.17)
        q = _pivot(k, "drop", (x, y, z), lambda kk: kk.sphere(R, (0, 0, 0), (JADE_HI, "#c9f5ea", GOLD_HI)[i % 3], rough=0.5, emit=0.55))
        f0 = 2 + 29 * t0
        A, B = [], []
        for f in range(1, 47):
            u = min(1.0, max(0.0, (f - f0) / 14.0))
            A.append((f, (x + dx * (0.4 + 1.2 * _ease(u)), y - 0.1, z + dz * (0.4 + 1.0 * _ease(u)) - 0.15 * u)))
            B.append((f, _s3(_bump(u, 0.25, 0.6) if 0 < u < 1 else 0.0)))
        _keys(q, "location", A, "LINEAR")
        _keys(q, "scale", B, "LINEAR")


def jj_orbs(k):
    """여러 색 능력 구슬 열두 개가 사람 둘레를 돎 (반지름 3.2, 지름 0.84. 한 바퀴 144 프레임 = 이음매 없는 반복, 두둥실은 48 반복).
    아래 일곱(z 0.9~2.5), 위 다섯(z 6.0~6.6): 얼굴 높이 z 3.0~5.5 는 비움. 원점 = 사람 발."""
    for i in range(12):
        low = i < 7
        a0 = TAU * (i / 7.0 if low else (i - 7) / 5.0 + 0.07)
        z0 = (0.95, 2.05, 1.35, 2.45, 1.05, 2.15, 1.6)[i] if low else (6.1, 6.55, 6.2, 6.6, 6.3)[i - 7]
        hue = HUES[(i * 5) % 12]
        p = _pivot(k, "orb", (0, 0, 0), lambda kk: _orb(kk, 0.42, hue))
        sg, Rr = (1, 3.2) if low else (-1, 2.9)
        _cyc(p, "location", lambda u: (Rr * math.cos(a0 + sg * TAU * u), Rr * math.sin(a0 + sg * TAU * u), z0 + 0.12 * _sin(u, 3, i * 0.29)), 144)


# ================================================================== 별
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


def jj_stars(k):
    """능력 구슬들이 두둥실 떠오르며 별로 바뀌어 하늘로 올라감 (1 -> 90, 뒤에도 천천히 계속 오름. 폭 12, 처음 z 0.8~3.5, 90 에 z 6~14, 원점 = 바닥 가운데)."""
    r = random.Random(21)
    n = 18
    for i in range(n):
        x = -5.6 + 11.2 * ((i * 0.618 + 0.31) % 1.0)
        y = -3.4 + 4.6 * ((i * 0.414 + 0.2) % 1.0)
        z0 = 0.8 + 2.7 * ((i * 0.732 + 0.1) % 1.0)
        z1 = 6.2 + 7.6 * ((i * 0.569 + 0.4) % 1.0)
        f0, fc = 1 + (i * 7) % 16, 24 + (i * 11) % 26              # 떠오르기 시작, 별로 바뀌는 때
        hue = HUES[(i * 5) % 12]
        R, ph = r.uniform(0.34, 0.46), r.uniform(0, TAU)
        p = _pivot(k, "rise", (0, 0, 0), lambda kk: None)                     # 자리 하나에 구슬과 별을 같이 매닮
        orb = _pivot(k, "orb", (0, 0, 0), lambda q: _orb(q, R, hue))
        star = _pivot(k, "star", (0, 0, 0), lambda q: _puffy_star(q, 1.95 * R, ("#ffbe3c", hue[0], "#ffd45e")[i % 3], ("#ffeea6", "#fff6da", "#fff0b4")[i % 3]))
        orb.parent = star.parent = p
        L, A, B, Q = [], [], [], []
        for f in range(1, 151, 2):
            t = max(0.0, (f - f0) / (90.0 - f0))
            e = (0.30 * t + 0.70 * t * t) if t <= 1 else 1 + 1.0 * (t - 1)
            L.append((f, (x * (1 + 0.06 * min(t, 1.5)) + 0.28 * math.sin(f / 17.0 + ph), y, z0 + (z1 - z0) * e + 0.08 * math.sin(f / 9.0 + ph))))
            g = _ease((f - fc - 3.5) / 9.0)
            a = 1 - _ease((f - fc) / 6.5)
            A.append((f, _s3(0.0 if a < 0.05 else a)))
            s = g * (1 + 0.16 * math.sin(math.pi * min(1.0, max(0.0, (f - fc - 4) / 12.0)))) * (1 - 0.18 * min(1.0, t) * g)
            B.append((f, _s3(0.0 if s < 0.05 else s)))
            Q.append((f, (0, 14 * math.sin(f / 15.0 + ph) + 120 * (1 - g), 16 * math.sin(f / 19.0 + 2 * ph))))
        _keys(p, "location", L, "LINEAR")
        _keys(orb, "scale", A, "LINEAR")
        _keys(star, "scale", B, "LINEAR")
        _keys(star, "rotation_euler", Q, "LINEAR", deg=True)


def jj_spark(k):
    """반짝 별 열 개 (48 반복, 폭 6.4, 높이 0.6~5.6, 가운데 얼굴 자리는 비움. 원점 = 바닥 가운데)."""
    pos = ((2.7, 4.9, 0.52), (-2.6, 4.4, 0.58), (2.3, 3.2, 0.36), (-2.9, 2.7, 0.40), (3.0, 1.7, 0.48), (-2.4, 1.2, 0.46), (1.3, 5.6, 0.38), (-1.2, 5.7, 0.42), (2.1, 0.7, 0.34), (-3.1, 5.6, 0.34))
    for i, (x, z, R) in enumerate(pos):
        ph = (i * 0.382) % 1.0
        s = _pivot(k, "spark", (x, 0.5 * math.sin(2.1 * i), z), lambda kk: _spark_shape(kk, R, (GOLD_HI, CREAM, JADE_HI)[i % 3], 0.75, th=0.16))
        _cyc(s, "scale", lambda u: _s3(max(0.0, (_sin(u, 1, ph) + 0.15) / 1.15)), 48)
        _cyc(s, "rotation_euler", lambda u: (0, 16 * _sin(u, 1, ph + 0.25), 0), 48, deg=True)


# ================================================================== 바람 줄, 물결, 빛살
def jj_speed(k):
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


def jj_ripple(k):
    """발소리를 나타내는 옥빛 동그란 물결 세 겹 (1 -> 20 에 지름 4 까지 퍼지고 사라짐, 원점 = 바닥). 납작하고 둥근 고리가 바닥 위 0.08~0.2 에 떠 있다가 스르르 가라앉음."""
    for i, (f0, col, Rm) in enumerate(((1, JADE, 1.86), (4.5, JADE_HI, 1.42), (8, "#c9f5ea", 0.95))):
        p = _pivot(k, "ring", (0, 0, 0.14), lambda kk: kk.torus(1.0, 0.11, (0, 0, 0), col, seg=112, ring=20, rough=0.6, emit=0.45))
        L, S = [], []
        for f in range(1, 21):
            t = min(1.0, max(0.0, (f - f0) / (20.0 - f0 - 0.5 * (2 - i))))
            e = 1 - (1 - t) ** 1.8
            on = 0 < t < 1 or (i == 0 and f == 1)
            s = 0.14 + (Rm - 0.14) * e
            S.append((f, (s, s, 0.62) if on else _s3(0.0)))
            L.append((f, (0, 0, 0.14 - 0.225 * max(0.0, (t - 0.25) / 0.75) ** 1.3)))
        _keys(p, "location", L, "LINEAR")
        _keys(p, "scale", S, "LINEAR")


def jj_flash(k):
    """벌떡 일어날 때 뒤에 퍼지는 굵은 빛살판 (1 -> 10 에 활짝, 뒤로 버티며 아주 천천히 흔들. 폭 13, 바닥 위 높이 14, 판은 y -1.0~-1.5, 가운데 z 6)."""
    for i, (y, q, m, col, em) in enumerate(((-1.42, 1.0, 14, "#ffd98c", 0.5), (-1.22, 0.76, 14, "#ffe9b8", 0.5), (-1.02, 0.50, 14, "#fff7e2", 0.5))):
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


# ------------------------------------------------------------------ 목록
NAMES = "jj_fire jj_firewave jj_bolt jj_boltwave jj_hit jj_orb jj_orb_out jj_orbs jj_stars jj_speed jj_spark jj_ripple jj_flash".split()


def _build(name):
    fn = G._clean(globals()[name])

    def b(k):
        fn(k)
        for o in k.root.children_recursive:                      # 빛과 바람은 그림자를 안 만듦
            o.visible_shadow = False
    b.__doc__ = fn.__doc__
    return b


BUILDERS = {n: _build(n) for n in NAMES}
SIZES = {
    "jj_fire": dict(size=(2.3, 1.6, 3.2)), "jj_firewave": dict(size=(4.2, 14.5, 3.3)), "jj_bolt": dict(size=(3.0, 0.7, 12.2)), "jj_boltwave": dict(size=(4.2, 14.0, 3.0)),
    "jj_hit": dict(size=(5.2, 5.2, 2.8)), "jj_orb": dict(size=(2.0, 1.0, 1.6)), "jj_orb_out": dict(size=(1.4, 3.6, 2.8)), "jj_orbs": dict(size=(7.3, 7.3, 7.1)),
    "jj_stars": dict(size=(12.6, 6.0, 14.0)), "jj_speed": dict(size=(6.0, 10.0, 6.0)), "jj_spark": dict(size=(6.8, 1.2, 6.2)), "jj_ripple": dict(size=(4.0, 4.0, 0.2)), "jj_flash": dict(size=(13.0, 0.6, 14.0)),
}

# -*- coding: utf-8 -*-
"""25편 "하루 먼저 오는 신문" 시계탑·시계판·먼지·비둘기·인쇄기·단추·소나기 소품. 전부 직접 모델링 (2026-12, 상업용 OK).
완전 오리지널. 글씨는 Black Han Sans (OFL, 상업용 가능).

mu_raft.py 와 같은 방식: kingdom_props 끝에서 BUILDERS / SIZES 에 합쳐 proplib 에서 쓴다 (nw_tower_install.py).
바닥 z = 0, 앞 = +y (카메라 쪽), 캐릭터 키 약 5. 앞에서 보면 +x 가 화면 왼쪽.
키프레임은 장면 첫 프레임 = 1 기준. 늦추려면 props 의 delay 또는 shift_keys(root, n).

반짝임(z-fighting) 방지: 부품끼리 같은 방향 면은 0.04 이상 띄움. 가는 선·촘촘한 무늬·반투명 재질 없음. 사라짐은 크기 0.
"""
import math
import random

import game_props as G
import mu_raft as M
import tw_props as T

_tube, _prism, _plate, _round_rect, _lathe, _mesh = G._tube, G._prism, G._plate, G._round_rect, G._lathe, G._mesh
_keys, _pivot = T._keys, T._pivot
_cyc, _sin, _smooth, _nodemat, _lin, _spline = M._cyc, M._sin, M._smooth, M._nodemat, M._lin, M._spline
shift_keys = T.shift_keys
TAU = 2 * math.pi

# ------------------------------------------------------------------ 색
WALL = "#f4dfba"
WALL_DK = "#e6c896"
CORAL = "#ea7a5c"
TRIM = "#fff5e2"
BASE = "#8b98b4"
BASE_DK = "#6f7c9a"
ROOF = "#2c9d98"
ROOF_DK = "#1f7d7b"
GOLD = "#f2b53a"
NAVY = "#26335c"
DIAL = "#fffaf0"
GLASS = "#4b76b8"
WOOD = "#9c6239"
WOOD_DK = "#7c4a2a"
CRACK = "#3a2f36"
DUST = ("#e3d5bd", "#d6c6ab", "#ecdfca")
IRON = "#3f6068"
IRON_DK = "#2d474f"
STEEL = "#b9c4cf"
BRASS = "#d9a441"
RED = "#e8323a"
PAPER = "#f4efe2"
INK = "#8d929c"
INK_DK = "#4d5260"


def _text(k, body, loc, size, color, extrude=0.05):
    """앞(+y)을 보는 납작한 굵은 글씨. 앞면 = loc.y + extrude."""
    import proplib
    ob = G._text(k, body, loc, size, color, emit=0, extrude=extrude)
    ob.data.materials.clear()
    ob.data.materials.append(proplib._m(color, 0.6))
    return ob


# ================================================================== 시계판
def _hand(k, a, L, w, y, col, th=0.12, tail=0.0, name="hand"):
    """바늘 하나 (원점 = 축, a = 12시에서 시계 방향 각도). 앞에서 보면 +x 가 왼쪽이라 y 축 회전은 -a."""
    def b(kk):
        _prism(kk, [(-w * 0.5, -tail), (w * 0.5, -tail), (w * 0.62, L * 0.62), (0, L), (-w * 0.62, L * 0.62)], th, col, "xz", 0.0, rough=0.5)
    return _pivot(k, name, (0, y, 0), b, rot=(0, -a, 0))


def _dial(k, D, hour_a, min_a, full=False, hands=True):
    """둥근 시계판 (원점 = 가운데, 뒤 y 0, 앞 +y). D = 테두리까지 지름."""
    R = D / 2
    s = D / 7.0
    k.cyl(R * 0.93, 0.3 * s, (0, 0.15 * s, 0), DIAL, rot=(90, 0, 0), sides=64, rough=0.55, bevel=0.0)            # 판 앞면 0.30 s
    k.torus(R * 0.925, 0.3 * s, (0, 0.2 * s, 0), GOLD, rot=(90, 0, 0), seg=72, ring=16, rough=0.35)
    for i in range(12):
        a = TAU * i / 12
        x, z = -math.sin(a), math.cos(a)
        if i % 3 == 0 or full:
            sz = (1.25 if i % 3 == 0 else 0.95) * s
            _text(k, str(i or 12), (x * R * 0.70, 0.35 * s, z * R * 0.70 - 0.02 * s), sz, CORAL if i % 3 == 0 else NAVY, extrude=0.05 * s)
        else:
            k.box((0.26 * s, 0.14 * s, 0.62 * s), (x * R * 0.71, 0.33 * s, z * R * 0.71), NAVY, rot=(0, -30 * i, 0), bevel=0.03)
    out = {}
    if hands:
        out["h"] = _hand(k, hour_a, R * 0.50, 0.46 * s, 0.56 * s, NAVY, 0.12 * s, 0.35 * s, "hand_h")
        out["m"] = _hand(k, min_a, R * 0.76, 0.33 * s, 0.76 * s, NAVY, 0.12 * s, 0.45 * s, "hand_m")
        k.cyl(0.32 * s, 0.58 * s, (0, 0.69 * s, 0), CORAL, rot=(90, 0, 0), sides=32, bevel=0.06 * s)
    return out


def _angles(h, m):
    return (h % 12) * 30 + m * 0.5, m * 6.0


# ================================================================== 시계탑
LAYERS = ((0.0, 3.0, 7.7), (3.0, 8.7, 6.5), (8.7, 14.2, 6.4), (14.2, 19.6, 6.3), (19.6, 28.4, 7.4), (28.4, 34.0, 6.4))


def _arch(w, h, cx=0.0, z0=0.0, n=12):
    """위가 둥근 문·창 모양."""
    r = w / 2
    return [(cx - r, z0), (cx + r, z0)] + [(cx + r * math.cos(math.pi * i / n), z0 + h - r + r * math.sin(math.pi * i / n)) for i in range(n + 1)]


def _window(k, w, h, z0, face, col=GLASS, frame=TRIM, cx=0.0):
    _prism(k, _arch(w, h, cx, z0), 0.2, col, "xz", face, rough=0.3)                                 # 앞면 face + 0.10
    P = _arch(w, h, cx, z0)
    P = [(P[1][0], z0 - 0.08)] + P[2:-1] + [(P[0][0], z0 - 0.08)]
    _tube(k, [(x, face + 0.08, z) for x, z in P], 0.17, frame, sides=12, rough=0.7)
    k.box((w + 0.8, 0.55, 0.3), (cx, face + 0.16, z0 - 0.1), frame, rough=0.7, bevel=0.08)
    k.box((0.16, 0.12, h - 0.35), (cx, face + 0.13, z0 + h / 2), frame, rough=0.7, bevel=0.03)


def _sides(k, fn, n=4):
    """앞·옆·뒤 네 면에 같은 부품 (i = 0 앞)."""
    for i in range(n):
        _pivot(k, "side%d" % i, (0, 0, 0), lambda kk, i=i: fn(kk, i), rot=(0, 0, 90 * i))


def _layer(k, i, hour, minute):
    """탑의 i 번째 층. 원점 = 그 층의 아래 가운데 (무너질 때 따로 움직임)."""
    z0, z1, w = LAYERS[i]
    h = z1 - z0
    f = w / 2
    if i == 0:                                                                   # 밑받침: 돌 받침 두 단 + 문
        k.box((8.0, 8.0, 1.0), (0, 0, 0.5), BASE_DK, rough=0.85, bevel=0.14)
        k.box((w - 0.3, w - 0.3, h - 0.6), (0, 0, h / 2 + 0.15), BASE, rough=0.85, bevel=0.12)
        k.box((7.7, 7.7, 0.45), (0, 0, h - 0.1), TRIM, rough=0.7, bevel=0.12)
        return
    if i in (1, 2, 3):
        k.box((w, w, h + 0.1), (0, 0, h / 2), WALL if i != 2 else WALL_DK, rough=0.8, bevel=0.08)
        for sx in (-1, 1):
            for sy in (-1, 1):
                k.box((1.05, 1.05, h - 0.1), (sx * (f - 0.38), sy * (f - 0.38), h / 2), CORAL, rough=0.75, bevel=0.14)
        k.box((w + 0.9, w + 0.9, 0.5), (0, 0, h - 0.1), TRIM, rough=0.7, bevel=0.14)
        if i == 1:
            def door(kk, s):
                if s:
                    return _window(kk, 1.7, 2.9, 1.5, f)
                _prism(kk, _arch(2.6, 4.4, 0, 0.35), 0.3, WOOD, "xz", f, rough=0.8)                # 앞면 f + 0.15
                P = _arch(2.6, 4.4, 0, 0.35)
                _tube(kk, [(x, f + 0.12, z) for x, z in [(P[1][0], 0.27)] + P[2:-1] + [(P[0][0], 0.27)]], 0.24, TRIM, sides=14, rough=0.7)
                k.box((0.2, 0.14, 3.6), (0, f + 0.17, 2.2), WOOD_DK, bevel=0.03, rough=0.8)
                for sx in (-1, 1):
                    kk.sphere(0.16, (sx * 0.38, f + 0.28, 2.2), GOLD, rough=0.35)
            _sides(k, door)
        else:
            _sides(k, lambda kk, s: _window(kk, 1.7, 3.1, 1.05, f))
        return
    if i == 4:                                                                   # 시계 층
        k.box((w, w, h + 0.1), (0, 0, h / 2), CORAL, rough=0.75, bevel=0.18)
        for sx in (-1, 1):
            for sy in (-1, 1):
                k.cyl(0.5, h - 0.2, (sx * (f - 0.1), sy * (f - 0.1), h / 2), TRIM, sides=24, rough=0.7)
                k.sphere(0.62, (sx * (f - 0.1), sy * (f - 0.1), h + 0.42), GOLD, rough=0.35)
        k.box((w + 1.0, w + 1.0, 0.5), (0, 0, h - 0.1), TRIM, rough=0.7, bevel=0.14)

        def face(kk, s):
            _pivot(kk, "dial", (0, f - 0.02, 24.0 - z0), lambda q: _dial(q, 7.0, *_angles(hour, minute)))
        _sides(k, face)
        return
    # 종루 + 지붕
    k.box((w - 0.4, w - 0.4, 0.5), (0, 0, 0.3), WALL_DK, rough=0.8, bevel=0.1)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.cyl(0.42, 1.9, (sx * 2.2, sy * 2.2, 1.35), TRIM, sides=24, rough=0.7)
    prof = [(0.0, 1.75), (0.34, 1.75), (0.45, 1.6), (0.62, 1.05), (0.95, 0.8), (0.95, 0.72), (0.0, 0.72)]
    _lathe(k, prof, GOLD, sides=32, rough=0.3)
    k.box((6.3, 6.3, 0.42), (0, 0, 2.3), TRIM, rough=0.7, bevel=0.12)
    rings = [(3.45, 2.42), (3.05, 2.75), (2.1, 3.45), (1.2, 4.25), (0.45, 4.85), (0.0, 5.0)]     # 네모 지붕을 살짝 오목하게
    V, F, MI = [], [], []
    n = 7
    for r, z in rings[:-1]:
        for s in range(4):
            for j in range(n):
                t = -1 + 2 * j / n
                x, y = ((t, 1), (1, -t), (-t, -1), (-1, t))[s]
                q = (abs(x) ** 8 + abs(y) ** 8) ** (1 / 8.0)
                V.append((r * x / q, r * y / q, z))
    m = 4 * n
    V.append((0, 0, 5.0))
    for a in range(len(rings) - 2):
        for j in range(m):
            F.append((a * m + j, a * m + (j + 1) % m, (a + 1) * m + (j + 1) % m, (a + 1) * m + j))
            MI.append(a % 2)
    for j in range(m):
        F.append(((len(rings) - 2) * m + j, (len(rings) - 2) * m + (j + 1) % m, len(V) - 1))
        MI.append(0)
    F.append(tuple(range(m))[::-1])
    MI.append(1)
    _mesh(k, V, F, ROOF, 0.6, smooth=False, mats=MI, extra=((ROOF_DK, 0.6, 0.0),))
    k.sphere(0.36, (0, 0, 5.02), GOLD, rough=0.35)
    k.cyl(0.13, 0.5, (0, 0, 5.38), GOLD, r2=0.03, sides=16, bevel=0.0, rough=0.35)


def _tower(k, hour, minute):
    out = []
    for i, (z0, _, _) in enumerate(LAYERS):
        out.append(_pivot(k, "tower_l%d" % i, (0, 0, z0), lambda kk, i=i: _layer(kk, i, hour, minute)))
    return out


def nw_tower_day(k):
    """시계탑 (밑면 8x8, 높이 34, 앞 +y, 시계판 지름 7 중심 z 24). 3시."""
    _tower(k, 3, 0)


def nw_tower_5(k):
    """시계탑, 5시 정각."""
    _tower(k, 5, 0)


def nw_tower_558(k):
    """시계탑, 5시 58분."""
    _tower(k, 5, 58)


def _zigzag(k, pts, w, y, th=0.14, col=CRACK):
    """굵은 금: 가운데가 두껍고 끝이 뾰족한 꺾은 띠 (앞면 = y + th/2)."""
    n = len(pts)
    A, B = [], []
    for i, (x, z) in enumerate(pts):
        t = i / (n - 1.0)
        q = w * (0.12 + 0.88 * math.sin(math.pi * min(1, max(0, t))) ** 0.6)
        a, b = pts[max(0, i - 1)], pts[min(n - 1, i + 1)]
        dx, dz = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dz) or 1.0
        nx, nz = -dz / L, dx / L
        A.append((x + nx * q / 2, z + nz * q / 2))
        B.append((x - nx * q / 2, z - nz * q / 2))
    V, F = [], []
    for s in (-1, 1):
        V += [(x, y + s * th / 2, z) for x, z in A] + [(x, y + s * th / 2, z) for x, z in B]
    m = 2 * n
    for i in range(n - 1):
        F += [(i, i + 1, n + i + 1, n + i), (m + i, m + n + i, m + n + i + 1, m + i + 1), (i, m + i, m + i + 1, i + 1), (n + i, n + i + 1, m + n + i + 1, m + n + i)]
    F += [(0, n, m + n, m), (n - 1, m + n - 1, m + 2 * n - 1, 2 * n - 1)]
    return _mesh(k, V, F, col, 0.95, smooth=False)


CRACKS = {                                                                        # 층: ((점들), 굵기)
    1: (([(-2.3, 5.3), (-1.75, 4.3), (-2.35, 3.4), (-1.7, 2.3), (-2.2, 1.2), (-1.8, 0.3)], 0.42), ([(2.4, 0.4), (1.9, 1.5), (2.4, 2.4), (1.95, 3.3)], 0.32)),
    2: (([(1.8, 5.0), (2.4, 4.1), (1.6, 3.2), (2.3, 2.1), (1.7, 1.1), (2.2, 0.3)], 0.44), ([(-2.4, 4.9), (-1.7, 4.2), (-2.3, 3.2)], 0.34)),
    3: (([(-1.6, 5.0), (-2.3, 4.0), (-1.7, 3.0), (-2.4, 1.9), (-1.8, 0.3)], 0.44), ([(1.7, 0.3), (2.3, 1.4), (1.7, 2.5)], 0.34)),
}


def _cracks(k, parts):
    for i, lst in CRACKS.items():
        f = LAYERS[i][2] / 2

        def b(kk, lst=lst, f=f):
            for pts, w in lst:
                _zigzag(kk, pts, w, f + 0.12, th=0.24)                              # 앞면이 모서리 기둥보다 0.09 앞
        p = _pivot(k, "crack%d" % i, (0, 0, 0), b)
        p.parent = parts[i]
    f = LAYERS[4][2] / 2

    def c(kk):                                                                   # 시계판을 가로지르는 금 (바늘 밑)
        _zigzag(kk, [(2.75, 6.6), (1.75, 5.75), (2.0, 4.7), (1.0, 3.9), (1.25, 2.9), (0.35, 2.0), (0.75, 1.3)], 0.36, f + 0.33, th=0.26)
        _zigzag(kk, [(1.9, 4.75), (2.55, 4.2), (2.5, 3.5)], 0.24, f + 0.26, th=0.32)
        _zigzag(kk, [(-3.1, 8.0), (-2.5, 7.4), (-2.85, 6.95)], 0.36, f + 0.05, th=0.2)
    p = _pivot(k, "crack4", (0, 0, 0), c)
    p.parent = parts[4]


def _chunk(k, r, size, col, loc, rot=(0, 0, 0), bevel=0.12):
    """울퉁불퉁한 돌 조각 (모서리를 조금씩 어긋나게 한 상자)."""
    import bmesh
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x = v.co.x * size[0] * r.uniform(0.72, 1.08)
        v.co.y = v.co.y * size[1] * r.uniform(0.72, 1.08)
        v.co.z = v.co.z * size[2] * r.uniform(0.72, 1.08)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    return k._ob(bm, col, loc, rot, 0.88, 0.0, min(bevel, min(size) * 0.16), False)


def nw_tower_crack(k):
    """5시 58분 + 굵은 금, 살짝 흔들림과 떨어지는 돌 부스러기 (48프레임 반복)."""
    st = []

    def b(kk):
        st.extend(_tower(kk, 5, 58))
        _cracks(kk, st)
    p = _pivot(k, "tower_shake", (0, 0, 0), b)
    _cyc(p, "rotation_euler", lambda u: (0.22 * _sin(u, 3, 0.1), 0.42 * _sin(u, 2) + 0.18 * _sin(u, 5, 0.3), 0), 48, 1, deg=True)
    for i, q in enumerate(st[1:], 1):                                              # 층마다 조금씩 어긋나게 덜컹
        z0 = LAYERS[i][0]
        _cyc(q, "location", lambda u, i=i, z0=z0: (0.045 * _sin(u, 4, 0.17 * i), 0.03 * _sin(u, 3, 0.23 * i), z0), 48, 1)
    r = random.Random(5)
    for i in range(10):
        x, z = r.uniform(-3.4, 3.4), (8.6, 14.1, 19.5)[i % 3]
        y = 4.1 + 0.25 * (i % 2)
        s = r.uniform(0.3, 0.55)
        q = _pivot(k, "pebble%d" % i, (x, y, z), lambda kk: _chunk(kk, r, (s, s, s), (WALL, CORAL, TRIM, WALL_DK)[i % 4], (0, 0, 0), bevel=0.05))
        n = int(math.ceil(math.sqrt(z / 17.0) * 24))                                # 24프레임에 약 17 떨어짐
        ph = (i * 48) // 10
        L, S, RR = [], [], []
        for f in range(49):
            t = (f + ph) % 48
            on = 0 < t < n
            tt = min(t, n) / 24.0
            L.append((1 + f, (x, y + 0.9 * tt, z - 17.0 * tt * tt)))
            S.append((1 + f, (min(1, t / 2.0),) * 3 if on else (0, 0, 0)))
            RR.append((1 + f, (300 * tt * (1 if i % 2 else -1), 220 * tt, 0)))
        _keys(q, "location", L, "LINEAR", cyc=True)
        _keys(q, "scale", S, "LINEAR", cyc=True)
        _keys(q, "rotation_euler", RR, "LINEAR", cyc=True, deg=True)


# ================================================================== 먼지·돌 더미
def _puff(k, r, col, seed=0):
    """둥근 덩이 여러 개가 뭉친 두툼한 먼지 (원점 = 가운데, 대략 반지름 r)."""
    rr = random.Random(seed)
    k.sphere(r * 0.78, (0, 0, 0), col, rough=0.95, emit=0.12)
    for i in range(6):
        a = TAU * i / 6 + rr.uniform(-0.3, 0.3)
        e = rr.uniform(-0.25, 0.75)
        d = r * 0.62
        k.sphere(r * rr.uniform(0.38, 0.52), (d * math.cos(a) * math.cos(e), d * math.sin(a) * math.cos(e), d * math.sin(e)), col, rough=0.95, emit=0.12)


def _cloud(k, spec, F0, F1):
    """spec = [(시작 프레임, 각도, 처음 거리, 끝 거리, 높이, 크기, 사는 길이)]. 크기는 부풀었다가 0 으로."""
    for i, (f0, a, d0, d1, h, r, life) in enumerate(spec):
        q = _pivot(k, "puff%02d" % i, (0, 0, 0), lambda kk: _puff(kk, r, DUST[i % 3], i))
        L, S, RR = [], [], []
        for f in range(F0, F1 + 1, 1):
            t = (f - f0) / float(life)
            tt = max(0.0, min(1.0, t))
            e = 1 - (1 - tt) ** 2.4
            d = d0 + (d1 - d0) * e
            L.append((f, (d * math.sin(a), d * math.cos(a), r * 0.45 + h * math.sin(math.pi * min(1.0, 0.15 + 0.75 * e)) - r * 0.25 * tt)))
            s = 0.0 if t <= 0 or t >= 1 else min(1.0, (t / 0.22) ** 0.6) * (0.75 + 0.45 * tt) * (1 - _smooth((tt - 0.65) / 0.35))
            S.append((f, (s, s, s)))
            RR.append((f, (0, 40 * e * (1 if i % 2 else -1), 25 * e)))
        _keys(q, "location", L, "LINEAR")
        _keys(q, "scale", [(F0 - 1, (0, 0, 0))] + S, "LINEAR")                       # delay 로 늦추면 그때까지 안 보임
        _keys(q, "rotation_euler", RR, "LINEAR", deg=True)


def nw_dust(k):
    """먼지 구름이 둥글게 퍼졌다가 사라짐 (1->30, 지름 약 12, 높이 약 5)."""
    r = random.Random(8)
    spec = [(-1 + i % 3, TAU * i / 13 + r.uniform(-0.15, 0.15), 0.6, r.uniform(3.4, 5.2), r.uniform(0.6, 1.8), r.uniform(1.1, 1.6), 29 - i % 3) for i in range(13)]
    spec += [(0, 0.5 + 2.1 * i, 0.2, 1.3, r.uniform(2.4, 3.4), r.uniform(1.3, 1.7), 28 + i) for i in range(3)]
    _cloud(k, spec, 1, 30)


def _rubble(k, dusty=False):
    """무너진 탑 돌 더미 (지름 약 15, 높이 5). dusty: 먼지가 덮인 색."""
    def c(col, q=0.58):
        if not dusty:
            return col
        a, b = [int(col[i:i + 2], 16) for i in (1, 3, 5)], [int(DUST[1][i:i + 2], 16) for i in (1, 3, 5)]
        return "#%02x%02x%02x" % tuple(int(x + (y - x) * q) for x, y in zip(a, b))
    r = random.Random(12)

    def hz(d):
        return 3.7 * max(0.0, 1 - (d / 7.4) ** 1.25)
    n, m = 36, 9                                                                    # 속을 채우는 울퉁불퉁한 흙더미
    V, F = [(0, 0, hz(0) - 0.35)], []
    for i in range(1, m + 1):
        d = 7.6 * i / m
        for j in range(n):
            a = TAU * j / n
            dd = d * (1 + 0.07 * math.sin(3 * a + i) + 0.04 * math.sin(7 * a + 2 * i))
            V.append((dd * math.cos(a), dd * math.sin(a), -0.12 if i == m else max(0.06, hz(d) - 0.35 + 0.22 * math.sin(5 * a + 1.7 * i))))
    for j in range(n):
        F.append((0, 1 + j, 1 + (j + 1) % n))
        for i in range(m - 1):
            a, b = 1 + i * n + j, 1 + i * n + (j + 1) % n
            F.append((a, a + n, b + n, b))
    _mesh(k, V, F, c("#c9b490", 0.35), 0.95)
    cols = (WALL, CORAL, WALL_DK, TRIM, BASE, WALL, CORAL, ROOF)
    for i in range(64):
        t = (i + 0.5) / 64.0
        d = 7.0 * math.sqrt(t) * r.uniform(0.92, 1.05)
        a = i * 2.39996 + r.uniform(-0.2, 0.2)
        s = r.uniform(1.0, 2.1) * (1.0 - 0.45 * t)
        sz = (s * r.uniform(0.9, 1.5), s * r.uniform(0.7, 1.1), s * r.uniform(0.6, 0.95))
        _chunk(k, r, sz, c(cols[(i * 5 + i // 7) % 8]), (d * math.cos(a), d * math.sin(a), max(sz[2] * 0.3, hz(d) + 0.05)),
               (r.uniform(-35, 35), r.uniform(-35, 35), r.uniform(0, 360)))
    # 알아볼 수 있는 조각: 반쯤 묻힌 시계판, 지붕 꼭대기, 기둥
    _pivot(k, "rub_dial", (1.6, 3.7, 2.75), lambda kk: _dial(kk, 4.6, *_angles(5, 58)), rot=(-30, 14, -9))
    _pivot(k, "rub_roof", (-2.6, 0.6, 3.2), lambda kk: (_lathe(kk, [(0, -0.4), (1.9, -0.4), (1.9, 0.0), (1.1, 0.75), (0.35, 1.6), (0, 1.75)], c(ROOF), sides=4, rough=0.7),
                                                         kk.sphere(0.33, (0, 0, 1.78), GOLD, rough=0.4)), rot=(14, -24, 20))
    for x, y, z, ry, rz, L in ((4.6, 2.7, 1.3, 68, 25, 3.0), (-4.3, 3.2, 1.35, 74, 150, 3.3), (-0.8, 5.6, 0.55, 86, 12, 2.6)):
        _pivot(k, "rub_col", (x, y, z), lambda kk: kk.cyl(0.42, L, (0, 0, 0), c(TRIM), sides=24, rough=0.8), rot=(0, ry, rz))


def nw_rubble(k):
    """다음 날의 돌 더미 (지름 약 15, 높이 5)."""
    _rubble(k)


def nw_tower_fall(k):
    """1->48: 아래층부터 차례로 주저앉음 + 두툼한 먼지 덩이가 옆으로 퍼짐, 끝에는 먼지 덮인 돌 더미.
    탑 조각은 바닥(z 0) 아래로 내려가 크기 0 이 되므로 불투명한 바닥 위에 놓을 것."""
    parts = _tower(k, 5, 58)
    _cracks(k, parts)
    lean = ((0, 0), (1.0, -3.0), (-2.5, 4.0), (3.0, -5.5), (7.0, 6.0), (-6.0, -11.0))
    for i, p in enumerate(parts):
        z0, z1, _ = LAYERS[i]
        f0 = 4.0 + 1.3 * i
        L, S, RR = [], [], []
        for f in range(1, 49):
            t = max(0.0, (f - f0) / 24.0)
            z = z0 - 31.0 * t ** 1.9
            wob = 0.10 * math.sin(f * 2.4 + i) * min(1.0, f / 3.0) if f < f0 + 6 else 0.0
            sw = min(1.0, t / 0.9)
            L.append((f, (wob + 0.10 * lean[i][1] * sw, 0.10 * lean[i][0] * sw, max(z, -12.0))))
            S.append((f, (0, 0, 0) if z <= -(z1 - z0) - 1.8 else (1, 1, 1)))
            RR.append((f, (-lean[i][0] * sw, lean[i][1] * sw, 0)))
        _keys(p, "location", L, "LINEAR")
        _keys(p, "scale", S, "CONSTANT")
        _keys(p, "rotation_euler", RR, "LINEAR", deg=True)
    rub = _pivot(k, "fall_rubble", (0, 0, 0), lambda kk: _rubble(kk, dusty=True))              # 먼지 속에서 쌓여 오름
    _keys(rub, "scale", [(f, (0, 0, 0) if f < 14 else (0.6 + 0.4 * _smooth((f - 14) / 16.0),) * 2 + (0.25 + 0.75 * _smooth((f - 14) / 20.0),)) for f in range(1, 49)], "LINEAR")
    r = random.Random(21)
    spec = []
    for i in range(18):                                                              # 바닥을 따라 퍼지는 큰 덩이
        spec.append((4 + (i * 5) % 9, TAU * i / 18 + r.uniform(-0.1, 0.1), 3.6, r.uniform(10.5, 14.5), r.uniform(0.8, 2.4), r.uniform(2.0, 2.9), 50 + (i * 3) % 7))
    for i in range(14):                                                              # 가운데로 솟는 덩이
        spec.append((9 + (i * 7) % 17, TAU * i / 14 * 3 + 0.3, 2.4, r.uniform(5.0, 8.0), r.uniform(4.0, 7.5), r.uniform(2.1, 3.0), 34 + (i * 5) % 6))
    _cloud(k, spec, 1, 49)
    for i in range(16):                                                              # 튀어 나가는 돌
        a = TAU * i / 16 + r.uniform(-0.15, 0.15)
        s = r.uniform(0.6, 1.1)
        q = _pivot(k, "fly%02d" % i, (0, 0, 0), lambda kk: _chunk(kk, r, (s * 1.2, s, s * 0.85), (WALL, CORAL, TRIM, WALL_DK)[i % 4], (0, 0, 0)))
        f0, n = 7 + (i * 3) % 12, 17 + i % 5
        d1, h, z0 = r.uniform(8.0, 11.5), r.uniform(3.0, 6.0), r.uniform(3.0, 9.0)
        L, S, RR = [], [], []
        for f in range(1, 49):
            t = max(0.0, min(1.0, (f - f0) / float(n)))
            roll = max(0.0, min(1.0, (f - f0 - n) / 6.0))
            d = 3.4 + (d1 - 3.4) * t + 0.7 * (1 - (1 - roll) ** 2)
            z = z0 * (1 - t) + 4 * h * t * (1 - t) * 0.7 + s * 0.36 + 0.35 * math.sin(math.pi * roll)
            L.append((f, (d * math.sin(a), d * math.cos(a), z)))
            S.append((f, (0, 0, 0) if f <= f0 else (1, 1, 1)))
            RR.append((f, (-(400 + 20 * i) * t - 40 * roll, 0, math.degrees(-a))))
        _keys(q, "location", L, "LINEAR")
        _keys(q, "scale", S, "CONSTANT")
        _keys(q, "rotation_euler", RR, "LINEAR", deg=True)


# ================================================================== 시계판 클로즈업
def _clock_big(k, h, m, second=False):
    k.box((9.4, 1.0, 9.4), (0, -0.52, 4.7), CORAL, rough=0.75, bevel=0.25)                          # 앞면 y -0.02
    for sx in (-1, 1):
        for z in (0.75, 8.65):
            k.sphere(0.34, (sx * 3.95, 0.0, z), GOLD, scale=(1, 0.6, 1), rough=0.35)
    st = {}

    def b(kk):
        st.update(_dial(kk, 8.0, *_angles(h, m), full=True))
        if second:
            def sh(q):
                q.box((0.15, 0.1, 3.7), (0, 0, 1.15), RED, bevel=0.03)
                q.cyl(0.24, 0.28, (0, 0.04, 0), RED, rot=(90, 0, 0), sides=24)
            st["s"] = _pivot(kk, "hand_s", (0, 1.21, 0), sh)
    _pivot(k, "big_dial", (0, 0, 4.7), b)
    return st


def nw_clock_big(k):
    """시계판 클로즈업 (판 9.4x9.4, 시계 지름 8, 중심 z 4.7). 5시 58분, 초침이 24프레임마다 한 칸씩 똑딱 (끊김 없이 계속 감)."""
    s = _clock_big(k, 5, 58, True)["s"]
    a0 = 282.0
    seq = []
    for j in range(2):
        a, f = a0 + 6 * j, 1 + 24 * j
        seq += [(f, a), (f + 19, a), (f + 21, a + 7.6), (f + 23, a + 6)]
    seq.append((49, a0 + 12))
    _keys(s, "rotation_euler", [(f, (0, -a, 0)) for f, a in seq], "LINEAR", deg=True)
    for fc in T._fcurves(s):                                                       # 돌 때마다 이어서 앞으로 (뒤로 튀지 않음)
        md = fc.modifiers.new("CYCLES")
        md.mode_before = md.mode_after = "REPEAT_OFFSET"


def nw_clock_5(k):
    """같은 시계판, 1->12 에 바늘이 딱 5시 정각에 맞춰짐 (그 뒤 멈춤)."""
    st = _clock_big(k, 4, 58)
    m = ((1, 348), (3, 349), (5, 353), (7, 358), (8, 363.5), (9, 361.5), (10, 358.8), (11, 360.4), (12, 360))
    _keys(st["m"], "rotation_euler", [(f, (0, -a, 0)) for f, a in m], "LINEAR", deg=True)
    _keys(st["h"], "rotation_euler", [(f, (0, -(149 + (a - 348) / 12.0), 0)) for f, a in m], "LINEAR", deg=True)


# ================================================================== 꼭대기 방 바닥
def nw_floor_break(k):
    """나무 바닥 8x8 이 1->20 에 갈라져 떨어짐. 세트 바닥(z 0) 위에 그대로 얹음: 밑에 어두운 구멍 판(z 0.05)이 있어 구멍처럼 보임."""
    r = random.Random(4)
    hole = []
    for i in range(40):
        a = TAU * i / 40
        q = 3.62 / (abs(math.cos(a)) ** 6 + abs(math.sin(a)) ** 6) ** (1 / 6.0)
        q *= 1 - (0.10 if i % 2 else 0.0)
        hole.append((q * math.cos(a), q * math.sin(a)))
    _prism(k, hole, 0.03, "#140d12", "xy", 0.045, rough=1.0)                                     # 윗면 0.06
    cols = ("#b57a48", "#a86d3e", "#bf8552", "#ad7343")
    TH = 0.10
    for p in range(8):
        TOP = 0.20 + 0.045 * (p % 2)                                                 # 이웃 널빤지끼리 높이를 어긋나게
        x0 = -4.0 + p
        cuts = [-4.0]
        while cuts[-1] < 4.0:
            cuts.append(cuts[-1] + r.uniform(1.15, 1.9))
        cuts = cuts[:-1]
        cuts[-1] = 4.0 if 4.0 - cuts[-1] < 0.8 else cuts[-1]
        if cuts[-1] != 4.0:
            cuts.append(4.0)
        jag = [[0.0] * 5 if y in (-4.0, 4.0) else [r.uniform(-0.28, 0.28) for _ in range(5)] for y in cuts]
        for c in range(len(cuts) - 1):
            ya, yb = cuts[c], cuts[c + 1]
            cx, cy = x0 + 0.5, (ya + yb) / 2
            pts = [(-0.5 + j / 4.0, ya + jag[c][j] - cy) for j in range(5)] + [(0.5 - j / 4.0, yb + jag[c + 1][4 - j] - cy) for j in range(5)]
            q = _pivot(k, "plank", (cx, cy, TOP - TH / 2), lambda kk: _prism(kk, pts, TH, cols[(p * 3 + c % 2) % 4], "xy", 0.0, rough=0.8))
            edge = max(abs(cx), max(abs(ya), abs(yb)) if c in (0, len(cuts) - 2) else abs(cy))
            sx, sy = (1 if cx > 0 else -1), (1 if cy > 0 else -1)
            stay = edge > 3.4
            d = math.hypot(cx, cy)
            tx, ty = r.uniform(5, 11) * (sy if abs(cy) > abs(cx) else 0), r.uniform(5, 11) * (-sx if abs(cx) >= abs(cy) else 0)
            L, S, RR = [], [], []
            f0 = 5.0 + 1.35 * d + r.uniform(0, 1.0)
            j1 = r.uniform(0.02, 0.06)
            for f in range(1, 25):
                sh = min(1.0, (f - 1) / 3.0)
                if stay:                                                          # 가장자리에 남아 안쪽으로 살짝 기운 판
                    e = _smooth((f - f0) / 5.0)
                    L.append((f, (cx, cy, TOP - TH / 2 + (0.02 + j1 * abs(math.sin(f * 1.9 + p)) * (1 - e)) * sh)))
                    RR.append((f, (0.12 * tx * e, 0.12 * ty * e, 0.0)))
                    S.append((f, (1, 1, 1)))
                    continue
                t = max(0.0, (f - f0) / 8.0)
                hop = 0.45 * math.sin(math.pi * min(1.0, t / 0.45)) if t > 0 else j1 * abs(math.sin(f * 1.9 + p)) * sh
                z = TOP - TH / 2 + hop - 3.2 * max(0.0, t - 0.3) ** 2
                s = max(0.0, 1 - 0.55 * max(0.0, t - 0.2))
                gone = z < -1.1 or f >= 20
                L.append((f, (cx * (1 - 0.12 * t), cy * (1 - 0.12 * t), z)))
                RR.append((f, (tx * 5 * t, ty * 5 * t, 9 * t * (1 if (p + c) % 2 else -1))))
                S.append((f, (0, 0, 0) if gone else (s, s, s)))
            _keys(q, "location", L, "LINEAR")
            _keys(q, "rotation_euler", RR, "LINEAR", deg=True)
            _keys(q, "scale", S, "LINEAR")


# ================================================================== 비둘기
PIG, PIG_DK, PIG_LT = "#9aa6ba", "#5f6b84", "#c9d1de"


def _ball(k, loc, col, scale, rough=0.7, emit=0.0):
    """촘촘한 공 (서로 파묻힌 경계가 각지지 않게)."""
    ob = _lathe(k, [(math.sin(math.pi * i / 28) if 0 < i < 28 else 0.0, -math.cos(math.pi * i / 28)) for i in range(29)], col, sides=56, rough=rough, emit=emit)
    ob.location, ob.scale = loc, scale
    return ob


def _bird_body(k, legs=True):
    prof = _spline([(0.0, -0.44, 0), (0.17, -0.40, 0), (0.33, -0.2, 0), (0.37, 0.02, 0), (0.29, 0.25, 0), (0.15, 0.42, 0), (0.0, 0.47, 0)], 5)
    _pivot(k, "p_body", (0, -0.03, 0.50), lambda kk: _lathe(kk, [(max(0.0, a) if 0 < i < len(prof) - 1 else 0.0, b) for i, (a, b, _) in enumerate(prof)], PIG, sides=56, rough=0.7), rot=(-62, 0, 0))
    _ball(k, (0, 0.13, 0.46), PIG_LT, (0.285, 0.265, 0.27), rough=0.75)                    # 앞가슴
    _prism(k, [(-0.12, 0.0), (0.12, 0.0), (0.19, -0.42), (0.0, -0.47), (-0.19, -0.42)], 0.09, PIG_DK, "xy", 0.0, rough=0.7).location = (0, -0.36, 0.42)
    if legs:
        for s in (-1, 1):
            _tube(k, [(s * 0.13, 0.02, 0.26), (s * 0.13, 0.03, 0.05)], 0.035, "#f08a7a", sides=10, rough=0.6)
            for a in (-32, 0, 32):
                t = math.radians(a)
                _tube(k, [(s * 0.13, 0.02, 0.04), (s * 0.13 + 0.15 * math.sin(t), 0.03 + 0.15 * math.cos(t), 0.035)], [0.035, 0.028], "#f08a7a", sides=10, rough=0.6)


def _bird_head(k):
    """원점 = 목 아래."""
    _tube(k, [(0, -0.02, -0.06), (0, 0.02, 0.08), (0, 0.04, 0.2)], [0.215, 0.195, 0.17], "#4fa08a", sides=48, rough=0.45)
    k.torus(0.185, 0.055, (0, 0.03, 0.05), "#8d6bb0", rot=(-10, 0, 0), seg=48, ring=12, rough=0.45)
    _ball(k, (0, 0.06, 0.29), PIG, (0.225, 0.225, 0.214))
    _lathe(k, [(0.0, 0.0), (0.075, 0.0), (0.06, 0.08), (0.03, 0.15), (0.0, 0.17)], "#e8a13a", sides=16, rough=0.5).rotation_euler = (math.radians(-100), 0, 0)
    k.root.children[-1].location = (0, 0.25, 0.27)
    k.sphere(0.06, (0, 0.275, 0.325), "#ffffff", scale=(1.15, 0.9, 0.7), rough=0.6)
    for s in (-1, 1):
        k.sphere(0.092, (s * 0.115, 0.19, 0.345), "#ffffff", scale=(0.75, 0.75, 1), rough=0.3)
        k.sphere(0.058, (s * 0.13, 0.24, 0.345), "#1c2130", scale=(0.8, 0.8, 1.1), rough=0.2)
        k.sphere(0.02, (s * 0.137, 0.287, 0.372), "#ffffff", rough=0.3, emit=0.6)


def _wing_folded(k, s):
    """접은 날개 (원점 = 어깨)."""
    _ball(k, (0, -0.2, -0.05), "#8a97ad", (0.085, 0.34, 0.2))
    for y, c in ((-0.22, PIG_DK), (-0.37, PIG_DK)):
        k.box((0.06, 0.075, 0.25 if y > -0.3 else 0.19), (s * 0.062 if y > -0.3 else s * 0.05, y, -0.05), c, rot=(18, 0, 0), bevel=0.02, rough=0.7)


def nw_pigeon(k):
    """통통한 회색 비둘기 (높이 1.1, 앞 +y): 숨쉬기와 고개 까딱 24프레임 반복."""
    _bird_body(k)
    for s in (-1, 1):
        w = _pivot(k, "p_wing", (s * 0.345, 0.08, 0.56), lambda kk: _wing_folded(kk, s), rot=(22, 0, s * 4))
        _cyc(w, "rotation_euler", lambda u: (22 + 1.5 * _sin(u, 1, 0.3), s * (2 + 2 * _sin(u, 1)), s * 4), 24, 2, deg=True)
    h = _pivot(k, "p_head", (0, 0.17, 0.66), _bird_head)
    H = [(1, 0, 0), (5, 0, 0), (7, 0.05, 6), (9, 0, 0), (12, 0, 0), (14, 0.05, 6), (16, 0, 0), (25, 0, 0)]
    _keys(h, "location", [(f, (0, 0.17 + d, 0.66 - d * 0.4)) for f, d, _ in H], "BEZIER", cyc=True)
    _keys(h, "rotation_euler", [(f, (-a, 0, z)) for (f, _, a), z in zip(H, (0, 0, 4, 10, 10, 4, 0, 0))], "BEZIER", cyc=True, deg=True)


def _wing_part(k, s, L, w0, w1, col, tip=False):
    """펼친 날개 한 마디 (어깨에서 s*x 쪽으로 L, 두께가 있는 납작한 판)."""
    n = 8
    lead = [(s * L * j / n, w0 * 0.45 * (1 - 0.25 * (j / n) ** 2)) for j in range(n + 1)]
    if tip:
        trail = [(s * L * (1 - j / n) * 1.0, -(w1 + (w0 - w1) * (j / n)) * (0.62 if j % 2 else 0.52)) for j in range(n + 1)]
        lead[-1] = (s * L, 0.05)
    else:
        trail = [(s * L * (1 - j / n), -(w1 + (w0 - w1) * (j / n)) * 0.6) for j in range(n + 1)]
    _prism(k, lead + trail, 0.07, col, "xy", 0.0, rough=0.7)


def nw_pigeon_fly(k):
    """날갯짓하는 비둘기 12프레임 반복 (앞 +y 로 날아감, 원점 = 몸 아래, 몸 가운데 z 0.5, 날개 편 폭 2.2)."""
    def body(kk):
        _bird_body(kk, legs=False)
        for s in (-1, 1):
            _tube(kk, [(s * 0.11, -0.1, 0.22), (s * 0.11, -0.3, 0.2), (s * 0.11, -0.42, 0.24)], [0.05, 0.04, 0.03], "#f08a7a", sides=10, rough=0.6)
        _pivot(kk, "p_head", (0, 0.24, 0.62), _bird_head, rot=(-16, 0, 0))
        for s in (-1, 1):
            def wing(q):
                _wing_part(q, s, 0.52, 0.62, 0.6, PIG)
                _tube(q, [(s * 0.48, 0.2, 0.02), (s * 0.48, -0.32, 0.02)], [0.07, 0.055], PIG, sides=20, rough=0.7)
                o = _pivot(q, "p_wing2", (s * 0.47, 0, 0.0), lambda z: _pivot(z, "w2", (0, 0, 0.045), lambda y: _wing_part(y, s, 0.52, 0.58, 0.34, PIG_DK, True)))
                _cyc(o, "rotation_euler", lambda u: (0, -s * (4 + 34 * _sin(u, 1, 0.08)), 0), 12, 1, deg=True)
            w = _pivot(kk, "p_wing", (s * 0.24, 0.06, 0.66), wing)
            _cyc(w, "rotation_euler", lambda u: (8 * _sin(u, 1, 0.0), -s * (14 + 46 * _sin(u, 1, 0.25)), 0), 12, 1, deg=True)
    p = _pivot(k, "p_fly", (0, 0, 0), body)
    _cyc(p, "location", lambda u: (0, 0, -0.09 * _sin(u, 1, 0.25)), 12, 1)


POO = "#fbfaf3"
DOME = 0.70                       # 시장 머리(공 꼴) 반지름


def nw_poop(k):
    """흰 덩이가 떨어짐 1->10 (원점 = 닿는 자리, z 7 에서 시작, 10프레임에 닿고 11부터 사라짐)."""
    def b(kk):
        _lathe(kk, [(0.0, -0.2), (0.12, -0.17), (0.2, -0.06), (0.2, 0.06), (0.14, 0.2), (0.07, 0.34), (0.02, 0.46), (0.0, 0.48)], POO, sides=24, rough=0.45, emit=0.1)
        kk.sphere(0.085, (0.06, 0.15, -0.02), "#a9b08c", scale=(1, 0.7, 1), rough=0.6)
    p = _pivot(k, "poop", (0, 0, 7), b)
    L, S = [(0, (0, 0, 7.0))], [(0, (0, 0, 0))]                                     # delay 로 늦추면 그때까지 안 보임
    for f in range(1, 12):
        t = min(1.0, (f - 1) / 9.0)
        L.append((f, (0.05 * math.sin(f * 1.3) * (1 - t), 0, 7.0 - 6.85 * (0.25 * t + 0.75 * t * t))))
        S.append((f, (0, 0, 0) if f > 10 else (1.05 - 0.15 * t, 1.05 - 0.15 * t, 0.85 + 0.5 * t)))
    _keys(p, "location", L, "LINEAR")
    _keys(p, "scale", S, "CONSTANT")


def nw_poop_head(k):
    """머리 위에 얹히는 흰 철퍽 (폭 0.9, 원점 = 정수리). 1->6 에 납작해지고, 옆으로 조금 흘러내린 모습에서 멈춤."""
    def b(kk):
        n, V, F = 48, [], []
        lob = [0.36 + 0.055 * math.sin(5 * TAU * j / n + 0.4) + 0.03 * math.sin(3 * TAU * j / n) for j in range(n)]
        prof = ((1.0, -0.10), (1.06, -0.02), (1.0, 0.055), (0.8, 0.10), (0.5, 0.125))
        for q, z in prof:                                                          # 둥근 머리에 맞춰 가장자리를 내림
            V += [(lob[j] * q * math.cos(TAU * j / n), lob[j] * q * math.sin(TAU * j / n), z - DOME + math.sqrt(DOME ** 2 - (lob[j] * q) ** 2)) for j in range(n)]
        for a in range(len(prof) - 1):
            for j in range(n):
                F.append((a * n + j, a * n + (j + 1) % n, (a + 1) * n + (j + 1) % n, (a + 1) * n + j))
        V += [(0, 0, -0.10), (0, 0, 0.13)]
        for j in range(n):
            F += [(j, (j + 1) % n, 5 * n), (4 * n + j, 4 * n + (j + 1) % n, 5 * n + 1)]
        _mesh(kk, V, F, POO, 0.45, 0.1)
        _lathe(kk, [(0.0, 0.06), (0.2, 0.07), (0.21, 0.14), (0.17, 0.19), (0.10, 0.245), (0.045, 0.285), (0.0, 0.295)], POO, sides=24, rough=0.45, emit=0.1)
        kk.sphere(0.07, (0.13, 0.17, 0.12), "#a9b08c", scale=(1.2, 1, 0.5), rough=0.6)
    p = _pivot(k, "splat", (0, 0, 0), b)
    _keys(p, "scale", [(0, (0, 0, 0)), (1, (0.42, 0.42, 2.1)), (2, (0.85, 0.85, 1.1)), (3, (1.18, 1.18, 0.6)), (4, (1.08, 1.08, 0.85)), (5, (0.97, 0.97, 1.08)), (6, (1, 1, 1))], "LINEAR")
    for i, (a, ln, f0) in enumerate(((78, 0.40, 4), (118, 0.24, 6), (30, 0.28, 7), (-60, 0.30, 6))):               # 머리를 타고 흘러내리는 방울
        t = math.radians(a)

        def on(q, rr):                                                             # 머리 면 위의 점 (q = 정수리에서 잰 각도)
            return (rr * math.sin(q) * math.cos(t), rr * math.sin(q) * math.sin(t), rr * math.cos(q) - DOME)
        o = on(0.46, DOME)
        P = [tuple(u - v for u, v in zip(on(0.46 + ln / DOME * j / 6.0, DOME + 0.015), o)) for j in range(7)]
        q = _pivot(k, "drip%d" % i, o, lambda kk: (_tube(kk, P, [0.075, 0.068, 0.062, 0.058, 0.056, 0.056, 0.05], POO, sides=20, rough=0.45, emit=0.1),
                                                   _ball(kk, P[-1], POO, (0.082, 0.082, 0.09), rough=0.45, emit=0.1)))
        _keys(q, "scale", [(1, (0, 0, 0)), (2, (0, 0, 0)), (3, (0.2,) * 3), (f0 + 3, (0.65,) * 3), (f0 + 10, (1, 1, 1))], "LINEAR")


# ================================================================== 인쇄기
SLOT = (0.0, 1.75, 2.55)          # 신문이 들어가는 입구 가운데


def _gear(k, n, R, th, col, spokes=4, hub=GOLD):
    """굵은 톱니바퀴 (원점 = 축, 축 방향 y, 앞 = +y)."""
    pts = []
    for i in range(n):
        for d, q in ((-0.36, 0.86), (-0.2, 1.06), (0.2, 1.06), (0.36, 0.86)):
            a = TAU * (i + d) / n
            pts.append((R * q * math.sin(a), R * q * math.cos(a)))
    _prism(k, pts, th, col, "xz", 0.0, rough=0.45)
    k.torus(R * 0.70, R * 0.075, (0, th / 2, 0), _sh(col, 0.72), rot=(90, 0, 0), seg=40, ring=10, rough=0.5)
    for i in range(spokes):
        a = TAU * i / spokes
        k.sphere(R * 0.13, (R * 0.42 * math.sin(a), th / 2, R * 0.42 * math.cos(a)), _sh(col, 0.62), scale=(1, 0.5, 1), rough=0.5)
    k.cyl(R * 0.2, th + 0.3, (0, 0.05, 0), hub, rot=(90, 0, 0), sides=28, rough=0.35, bevel=0.05)


def _sh(c, f):
    return M._shade(c, f)


def _roller(k, R, L, col, band):
    """굴림통 (원점 = 가운데, 축 x). 띠 세 개가 돌아가는 것이 보임."""
    k.cyl(R, L, (0, 0, 0), col, rot=(0, 90, 0), sides=40, rough=0.4, bevel=0.06)
    for i in range(6):
        a = TAU * i / 6
        k.box((L - 0.7, 0.2, 0.34), (0, (R - 0.02) * math.cos(a), (R - 0.02) * math.sin(a)), band, rot=(math.degrees(a), 0, 0), bevel=0.05, rough=0.5)


def _press(k, run=True):
    W = 9.0
    k.box((W, 4.0, 0.7), (0, 0, 0.35), IRON_DK, rough=0.7, bevel=0.12)                               # 받침
    k.box((5.6, 1.7, 5.0), (0, -0.77, 3.0), IRON, rough=0.65, bevel=0.12)                            # 뒤 몸통 앞면 y 0.08
    for x, w in ((3.55, 1.7), (-3.35, 2.1)):                                                       # 양옆 기둥 (앞면 y 1.65)
        k.box((w, 3.4, 4.7), (x, -0.05, 2.95), IRON, rough=0.65, bevel=0.16)
        k.box((w + 0.3, 3.58, 0.4), (x, -0.05, 5.35), BRASS, rough=0.4, bevel=0.1)
    k.box((8.2, 1.7, 0.5), (0, -0.75, 5.72), IRON_DK, rough=0.65, bevel=0.14)                          # 윗머리
    for x in (-3.35, 3.55):
        k.sphere(0.32, (x, 0.95, 5.65), BRASS, rough=0.35)
    sp = []
    for z, y, R, c, b, t in ((4.45, 0.62, 0.62, STEEL, "#8e9cab", 1), (3.25, 0.72, 0.5, "#4a4f63", "#6d748c", -1), (1.62, 0.72, 0.66, STEEL, "#8e9cab", 1)):
        sp.append((_pivot(k, "roller", (0.1, y, z), lambda kk: _roller(kk, R, 5.2, c, b)), t))
    # 신문이 들어가는 입구: 황동 테두리와 어두운 틈
    k.box((4.7, 0.9, 0.34), (0.1, 1.45, SLOT[2] - 0.36), BRASS, rot=(-14, 0, 0), rough=0.4, bevel=0.08)
    k.box((4.7, 0.55, 0.3), (0.1, 1.42, SLOT[2] + 0.32), BRASS, rough=0.4, bevel=0.08)
    k.box((4.3, 0.5, 0.42), (0.1, 1.08, SLOT[2]), "#17191f", rough=0.9, bevel=0.0)
    # 받침 접시와 신문 더미
    k.box((3.6, 1.2, 0.18), (0.1, 1.55, 0.86), BRASS, rough=0.45, bevel=0.05)
    r = random.Random(2)
    for i in range(3):
        k.box((2.5, 0.85, 0.16), (0.1 + r.uniform(-0.1, 0.1), 1.6 + r.uniform(-0.05, 0.05), 1.03 + 0.17 * i), (PAPER, "#e6dfcd")[i % 2], rot=(0, 0, r.uniform(-5, 5)), rough=0.85, bevel=0.03)
    # 왼쪽(+x) 앞 톱니 셋
    gs = []
    for x, z, n, R, c, sk, ph, d in ((3.55, 4.15, 12, 0.98, BRASS, 4, 0.0, 1), (3.95, 2.62, 8, 0.65, "#c65d46", 4, 0.0, -1), (3.15, 1.55, 8, 0.65, STEEL, 4, 0.5, 1)):
        g = _pivot(k, "gear", (x, 1.82 if c == "#c65d46" else 1.88, z), lambda kk: _gear(kk, n, R, 0.3, c, sk, IRON_DK))
        gs.append((g, 360.0 * 6 / n * d, 360.0 / n * ph))
    # 오른쪽(-x): 계기판과 붉은 단추
    x = -3.35
    _plate(k, 1.7, 1.9, 0.16, BRASS, cx=x, y=1.68, cz=3.0, r=0.2, rough=0.4)                         # 앞면 1.76
    k.cyl(0.62, 0.2, (x, 1.78, 3.0), IRON_DK, rot=(90, 0, 0), sides=36, bevel=0.05)
    k.cyl(0.46, 0.34, (x, 1.91, 3.0), RED, rot=(90, 0, 0), sides=36, bevel=0.12, rough=0.35, emit=0.35 if run else 0.0)
    k.cyl(0.5, 0.16, (x, 1.66, 4.55), "#fff8e6", rot=(90, 0, 0), sides=36, bevel=0.0, rough=0.5)
    k.torus(0.5, 0.1, (x, 1.7, 4.55), BRASS, rot=(90, 0, 0), seg=36, ring=12, rough=0.35)
    nd = _pivot(k, "needle", (x, 1.82, 4.45), lambda kk: kk.box((0.1, 0.08, 0.42), (0, 0, 0.17), RED, bevel=0.02), rot=(0, 45, 0))
    for i in range(3):
        k.sphere(0.15, (x + 0.48 - 0.48 * i, 1.64, 1.55), ("#ffd34d", "#7be08a", "#ffd34d")[i] if run else "#8b8a80", scale=(1, 0.7, 1), rough=0.3, emit=0.9 if run else 0.0)
    if run:
        for p, t in sp:
            _keys(p, "rotation_euler", [(1, (0, 0, 0)), (49, (360 * t, 0, 0))], "LINEAR", cyc=True, deg=True)
        for g, a, o in gs:
            _keys(g, "rotation_euler", [(1, (0, o, 0)), (49, (0, o + a, 0))], "LINEAR", cyc=True, deg=True)
        _cyc(nd, "rotation_euler", lambda u: (0, 12 * _sin(u, 1) + 5 * _sin(u, 4), 0), 48, 2, deg=True)
    else:
        for g, a, o in gs:
            g.rotation_euler = (0, math.radians(o), 0)


def nw_press(k):
    """낡은 커다란 인쇄기 (폭 9, 깊이 4, 높이 6, 앞 +y): 톱니·굴림통·바늘이 48프레임 반복. 붉은 단추 = (-3.35, 2.08, 3.0), 신문 입구 = (0.1, 1.75, 2.55)."""
    _press(k, True)


def nw_press_off(k):
    """멈춘 인쇄기 (불 꺼짐)."""
    _press(k, False)


# ------------------------------------------------------------------ 신문이 말려 들어감
def _glowpaper(tag, col, warm, e0, e1):
    """신문 종이: 빛나며 밝아지는 재질 (1->30 키프레임)."""
    def make(nt):
        bs = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        bs.inputs["Base Color"].default_value = _lin(col)
        bs.inputs["Roughness"].default_value = 0.8
        bs.inputs["Emission Color"].default_value = _lin(warm)
        s = bs.inputs["Emission Strength"]
        for f, v in ((1, e0), (12, e0 + (e1 - e0) * 0.7), (24, e1)):
            s.default_value = v
            s.keyframe_insert("default_value", frame=f)
    return _nodemat(("nw", "gp" + tag), make)


def nw_sendpaper(k):
    """앞에 세워진 신문이 빛나며 아래부터 인쇄기 속으로 말려 들어감 (1->30). 인쇄기와 같은 자리에 놓으면 입구에 딱 맞음."""
    H = 4.0
    yz = ((3.45, 7.6), (3.4, 6.6), (3.3, 5.6), (3.15, 4.6), (2.9, 3.75), (2.45, 3.0), (1.95, 2.62), (1.5, 2.55), (1.0, 2.55), (0.4, 2.5), (-0.3, 2.45), (-0.9, 2.45), (-1.5, 2.45))
    pts = [(p[0], p[1]) for p in _spline([(y, z, 0.0) for y, z in yz], 8)]
    acc = [0.0]
    for a, b in zip(pts, pts[1:]):
        acc.append(acc[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))

    def at(s):
        s = max(0.0, min(acc[-1] - 1e-4, s))
        i = next(j for j in range(1, len(acc)) if acc[j] >= s)
        t = (s - acc[i - 1]) / (acc[i] - acc[i - 1])
        a, b = pts[i - 1], pts[i]
        L = math.hypot(b[0] - a[0], b[1] - a[1])
        return a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, (b[1] - a[1]) / L, -(b[0] - a[0]) / L       # 자리, 위쪽 법선

    xs = [-1.5, -1.3, -0.15, 0.15, 1.3, 1.5]
    top = [0.0, 0.2, 0.85, 1.05, 1.25, 1.4, 1.6, 1.75, 1.95, 2.1, 2.3, 2.5, 2.7, 2.85, 3.05, 3.2, 3.4, 3.8, 4.0]
    vs = [round(H - t, 2) for t in reversed(top)]                                 # 먼저 들어가는 아래 끝에서 잰 거리
    TH = 0.035

    def mat_of(i, j):
        if not 1 <= i <= 3 or not 0 < j < len(vs) - 2:
            return 0
        a = round(H - vs[j + 1], 2)                                              # 위(제목 쪽)에서 잰 거리: 제목이 나중에 들어감
        if a == 0.2:
            return 2                                                             # 큰 제목 띠
        if 1.05 <= a < 1.95 or a == 1.95:
            if i == 1:
                return 3                                                         # 사진 자리
        if i == 2:
            return 0
        return 1 if top.index(a) % 2 == 1 else 0

    def shape(s0, wob):
        out = []
        for side in (-1, 1):
            for v in vs:
                y, z, nu, nw = at(s0 - v)
                free = max(0.0, min(1.0, (z - 3.2) / 3.0))
                for x in xs:
                    lift = free * (0.10 * math.sin(v * 1.7 + wob) + 0.05 * (x / 1.5) ** 2)
                    out.append((0.1 + x, y + nu * (side * TH + lift), z + nw * (side * TH + lift)))
        return out
    m = len(xs)
    B = m * len(vs)
    F, MI = [], []
    for j in range(len(vs) - 1):
        for i in range(m - 1):
            a = j * m + i
            F += [(a, a + 1, a + m + 1, a + m), (B + a, B + a + m, B + a + m + 1, B + a + 1)]
            MI += [mat_of(i, j)] * 2
    for j in range(len(vs) - 1):
        for i in (0, m - 1):
            a, b = j * m + i, (j + 1) * m + i
            F.append((a, b, B + b, B + a))
            MI.append(0)
    for i in range(m - 1):
        for j in (0, len(vs) - 1):
            a = j * m + i
            F.append((a, a + 1, B + a + 1, B + a))
            MI.append(0)
    S0 = H + 0.35
    S1 = next(a for a, p in zip(acc, pts) if p[0] < 1.1)                           # 뒤 끝이 입구 안 (y 1.1) 까지 들어가면 끝
    frames = list(range(1, 31))

    def s_at(f):
        t = (f - 1) / 27.0
        t = max(0.0, min(1.0, t))
        return S0 + (S1 + H - S0) * (0.35 * t + 0.65 * t * t)
    ob = _mesh(k, shape(S0, 0.0), F, PAPER, 0.8, smooth=False, mats=MI, extra=((INK, 0.8, 0.0), (INK_DK, 0.8, 0.0), ("#7fa3bd", 0.8, 0.0)))
    for i, (c, w) in enumerate(((PAPER, "#ffd873"), (INK, "#c98f2c"), (INK_DK, "#7a4c10"), ("#7fa3bd", "#e0b050"))):
        ob.data.materials[i] = _glowpaper(str(i), c, w, 0.05, (1.0, 0.7, 0.5, 0.8)[i])
    ob.shape_key_add(name="Basis")
    for f in frames:
        sk = ob.shape_key_add(name="f%02d" % f)
        for q, co in zip(sk.data, shape(s_at(f), f * 0.35)):
            q.co = co
        for g, v in ((f - 1, 0.0), (f, 1.0), (f + 1, 0.0)):
            if 1 <= g <= 30:
                sk.value = v
                sk.keyframe_insert("value", frame=g)
    T._interp(ob.data.shape_keys, "LINEAR")
    _keys(ob, "scale", [(1, (1, 1, 1)), (29, (1, 1, 1)), (30, (0, 0, 0))], "CONSTANT")
    r = random.Random(6)
    for i in range(16):                                                             # 입구로 빨려 드는 금빛 알갱이
        q = _pivot(k, "spark%02d" % i, (0, 0, 0), lambda kk: kk.sphere(0.1, (0, 0, 0), "#ffd860", rough=0.5, emit=1.6))
        a0, d0, f0, n = r.uniform(0, TAU), r.uniform(1.6, 2.6), 2 + (i * 5) % 16, 11
        L, S = [], []
        for f in range(1, 32):
            t = max(0.0, min(1.0, (f - f0) / float(n)))
            d = d0 * (1 - t * t)
            a = a0 + 2.2 * t
            L.append((f, (0.1 + d * math.cos(a), 2.2 + 1.6 * (1 - t), SLOT[2] + 0.35 * (1 - t) + 0.75 * d * math.sin(a))))
            s = 0.0 if t <= 0 or t >= 1 else min(1.0, t / 0.2, (1 - t) / 0.25) * 1.0
            S.append((f, (s, s, s)))
        _keys(q, "location", L, "LINEAR")
        _keys(q, "scale", S, "LINEAR")


# ================================================================== 단추 클로즈업
def _button(k, push=False):
    _plate(k, 7.0, 7.0, 0.5, BRASS, y=0.0, cz=3.5, r=0.5, rough=0.42)                                # 앞면 0.25
    rim = _round_rect(6.6, 6.6, 0.4, 6, 0, 3.5)
    i0 = min(range(len(rim)), key=lambda i: rim[i][1])
    rim = rim[i0:] + rim[:i0]
    mid = ((rim[0][0] + rim[-1][0]) / 2, (rim[0][1] + rim[-1][1]) / 2)
    _tube(k, [(x, 0.25, z) for x, z in [mid] + rim + [mid]], 0.15, "#a8742a", sides=14, rough=0.4)
    for sx in (-1, 1):
        for z in (0.75, 6.25):
            k.sphere(0.2, (sx * 2.75, 0.27, z), "#8a5d20", scale=(1, 0.6, 1), rough=0.4)
    _text(k, "어제로 보내기", (0, 0.31, 5.45), 1.0, "#3a2414", extrude=0.07)
    c = (0, 0, 2.65)
    k.cyl(1.98, 0.3, (0, 0.27, c[2]), IRON_DK, rot=(90, 0, 0), sides=64, bevel=0.08, rough=0.5)         # 앞면 0.42
    k.torus(1.38, 0.17, (0, 0.44, c[2]), STEEL, rot=(90, 0, 0), seg=64, ring=14, rough=0.3)

    def cap(kk):
        prof = [(0.0, -0.5), (1.2, -0.5), (1.2, 0.35), (1.14, 0.5), (0.98, 0.6), (0.6, 0.68), (0.0, 0.71)]
        _lathe(kk, prof, RED, sides=64, rough=0.3).rotation_euler = (math.radians(-90), 0, 0)
    p = _pivot(k, "cap", (0, 0.72, c[2]), cap)
    on = []
    for i in range(12):
        a = TAU * i / 12
        x, z = 1.72 * math.sin(a), c[2] + 1.72 * math.cos(a)
        k.sphere(0.135, (x, 0.44, z), "#a99a78", rough=0.35)
        if push:
            on.append(_pivot(k, "bulb%02d" % i, (x, 0.44, z), lambda kk: kk.sphere(0.19, (0, 0, 0), "#ffd23c", rough=0.4, emit=0.75)))
    return p, on


def nw_button(k):
    """단추 클로즈업 (폭 7, 높이 7, 앞 +y): 황동판에 "어제로 보내기"와 커다란 붉은 단추 (중심 z 2.65, 앞 끝 y 1.43)."""
    _button(k)


def nw_button_push(k):
    """1->10 에 단추가 눌리고 둘레 전구 12개에 차례로 불이 켜짐 (그 뒤 켜진 채 멈춤)."""
    p, on = _button(k, True)
    z = 2.65
    _keys(p, "location", [(f, (0, y, z)) for f, y in ((1, 0.72), (2, 0.66), (3, 0.5), (4, 0.33), (5, 0.24), (7, 0.24), (9, 0.33), (10, 0.36))], "LINEAR")
    for i, q in enumerate(on):
        f0 = 4 + min(i, 12 - i) * 0.8                                               # 위에서 양옆으로 번져 내려옴
        S = []
        for f in range(1, 13):
            t = f - f0
            s = 0.0 if t <= 0 else (1.25 if t < 1.5 else 1.0)
            S.append((f, (s, s, s)))
        _keys(q, "scale", S, "LINEAR")


# ================================================================== 소나기
def nw_rainfall(k):
    """소나기 굵은 빗줄기 60개 (48프레임 반복, [-14..14, -20..10, 0..18]) + 바닥에 튀는 물방울."""
    r = random.Random(17)
    N, P = 60, 16                                                                  # 16프레임에 한 번 떨어짐 (48에 세 번)
    for i in range(N):
        gx, gy = i % 10, i // 10
        x, y = -14 + 2.8 * (gx + r.uniform(0.15, 0.85)), -20 + 5.0 * (gy + r.uniform(0.1, 0.9))
        ph = (i * 7 + r.randrange(3)) % P
        q = _pivot(k, "rain%02d" % i, (x, y, 0), lambda kk: _tube(kk, [(0, 0, 0.0), (0, 0, 0.16), (0, 0, 0.9), (0, 0, 1.7)], [0.035, 0.095, 0.075, 0.02], "#a9d3f2", sides=10, rough=0.4, emit=0.45))
        s = _pivot(k, "splash%02d" % i, (x, y, 0.03), lambda kk: [kk.sphere(0.085, (0.2 * math.cos(TAU * j / 4 + i), 0.2 * math.sin(TAU * j / 4 + i), 0.1), "#c4e2f7", rough=0.4, emit=0.4) for j in range(4)])
        L, S, SS = [], [], []
        for f in range(P + 1):
            t = (f + ph) % P
            L.append((1 + f, (x, y, 18.0 - 18.0 * t / (P - 2.0))))
            S.append((1 + f, (0, 0, 0) if t in (0, P - 1) or t > P - 2 else (1, 1, 1)))
            g = (t - (P - 2)) % P
            v = {0: 0.5, 1: 1.0, 2: 1.35, 3: 1.5}.get(g, 0.0)
            SS.append((1 + f, (v, v, {0: 0.6, 1: 1.6, 2: 1.9, 3: 0.9}.get(g, 0.0)) if v else (0, 0, 0)))
        _keys(q, "location", L, "LINEAR", cyc=True)
        _keys(q, "scale", S, "LINEAR", cyc=True)
        _keys(s, "scale", SS, "LINEAR", cyc=True)


# ------------------------------------------------------------------ 목록
NAMES = ("nw_tower_day nw_tower_5 nw_tower_558 nw_tower_crack nw_tower_fall nw_rubble nw_clock_big nw_clock_5 nw_floor_break nw_dust "
         "nw_pigeon nw_pigeon_fly nw_poop nw_poop_head nw_press nw_press_off nw_button nw_button_push nw_sendpaper nw_rainfall").split()
_NOSHADOW = {"nw_rainfall"}


def _build(name):
    fn = G._clean(globals()[name])

    def b(k):
        fn(k)
        for o in k.root.children_recursive:
            if name in _NOSHADOW or (o.parent and o.parent.name.startswith("spark")):
                o.visible_shadow = False
    b.__doc__ = fn.__doc__
    return b


BUILDERS = {n: _build(n) for n in NAMES}
BUILDERS["nw_tower"] = BUILDERS["nw_tower_day"]

_TW = dict(size=(8.4, 9.4, 34.0))
_PR = dict(size=(9.0, 4.2, 6.0))
SIZES = {
    "nw_tower": dict(_TW), "nw_tower_day": dict(_TW), "nw_tower_5": dict(_TW), "nw_tower_558": dict(_TW), "nw_tower_crack": dict(_TW), "nw_tower_fall": dict(_TW),
    "nw_rubble": dict(size=(15.0, 15.0, 5.0)), "nw_clock_big": dict(size=(9.4, 2.4, 9.4)), "nw_clock_5": dict(size=(9.4, 2.2, 9.4)),
    "nw_floor_break": dict(size=(8.0, 8.0, 0.3)), "nw_dust": dict(size=(12.0, 12.0, 5.0)),
    "nw_pigeon": dict(size=(0.8, 1.3, 1.1)), "nw_pigeon_fly": dict(size=(2.2, 1.3, 1.1)), "nw_poop": dict(size=(0.4, 0.4, 0.7)), "nw_poop_head": dict(size=(0.9, 0.9, 0.5)),
    "nw_press": dict(_PR), "nw_press_off": dict(_PR), "nw_button": dict(size=(7.0, 1.7, 7.0)), "nw_button_push": dict(size=(7.0, 1.7, 7.0)),
    "nw_sendpaper": dict(size=(3.0, 3.0, 6.0)), "nw_rainfall": dict(size=(28.0, 30.0, 18.0)),
}

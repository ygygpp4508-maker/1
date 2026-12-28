# -*- coding: utf-8 -*-
"""40편 "도둑 100명이 갇힌 금고" 클로즈업 소품. 전부 직접 모델링 (2026-12, 상업용 OK).
완전 오리지널: 실제 상표·작품의 디자인을 닮지 않은 창작 소품. 글자는 엔진의 Black Han Sans (OFL), 한글과 숫자만.

kingdom_props 끝에서 BUILDERS / SIZES 에 합쳐 proplib 에서 쓴다 (vt_close_install.py).
원점 = 바닥 가운데, 폭 6, 높이 7 안. 앞 = +y (카메라 쪽), 앞에서 보면 +x 가 화면 왼쪽. 장면 첫 프레임 = 1.
반짝임 방지: 같은 방향 면은 0.04 이상 띄우거나 둥근 면으로. 가는 선·촘촘한 무늬·반투명 없음. 사라짐은 크기 0.
"""
import math

import fk_props as F
import game_props as G

_plate, _prism, _round_rect, _lathe, _mesh = F._plate, F._prism, F._round_rect, F._lathe, F._mesh
_keys, _pivot, _ease = F._keys, F._pivot, F._ease
_curve, _stube, _blob, _crisp, _bevel, _ramp, _paint = F._curve, F._stube, F._blob, F._crisp, F._bevel, F._ramp, F._paint
_box_b = F._box_b
TAU = 2 * math.pi

WHITE, CREAM = "#fffaf0", "#fbf0da"
KID, MAN = "#f6cbab", "#e6ae88"
TEAL, TEAL_DK, TEAL_HI, TEAL_IN = "#2f7478", "#1f5358", "#4b9695", "#173e44"
BRASS, BRASS_DK, BRASS_HI = "#d9a441", "#a87428", "#f0c867"
INK, GLOVE = "#2d2738", "#40394f"
WINE, WINE_DK = "#8a2f45", "#6b2236"
NAVY, NAVY_DK = "#27407c", "#1a2b58"
RED, GREEN, LIGHT = "#cf4a33", "#3f9d63", "#ffdc8c"
WOOD, WOOD_DK, WOOD_HI = "#a86f42", "#7a4a2a", "#c08a58"


# ================================================================== 도우미
def _puffy(k, O, c, T, col, rough=0.35, emit=0.0, n=14, y=0.0, sq=1.0):
    """별 모양으로 보이는 외곽선 O [(x, z)] 를 가운데 c 에서 도톰하게 부풀린 덩어리 (앞뒤 대칭, 두께 2T)."""
    m = len(O)
    V, Fc = [(c[0], y + T, c[1]), (c[0], y - T, c[1])], []
    for j in range(1, n + 1):
        a = math.pi / 2 * j / n
        s, h = math.sin(a), T * math.cos(a) ** sq
        for sg in ((1, -1) if j < n else (0,)):
            V += [(c[0] + (x - c[0]) * s, y + sg * h, c[1] + (z - c[1]) * s) for x, z in O]

    def ix(j, side, i):
        i %= m
        return 2 + (2 * n - 2) * m + i if j == n else 2 + (2 * (j - 1) + side) * m + i
    for side in (0, 1):
        Fc += [(side, ix(1, side, i), ix(1, side, i + 1)) for i in range(m)]
        Fc += [(ix(j, side, i), ix(j + 1, side, i), ix(j + 1, side, i + 1), ix(j, side, i + 1)) for j in range(1, n) for i in range(m)]
    return _mesh(k, V, Fc, col, rough, emit)


def _closed(pts, n=8):
    """닫힌 부드러운 외곽선."""
    P = pts[-2:] + pts + pts[:2]
    Q = _curve(P, n)
    return Q[2 * n:(2 + len(pts)) * n]


def _text(k, body, x, y, z, size, col, th=0.05, tr=0.05, rough=0.6, emit=0.1):
    """Black Han Sans 글자. (x, z) = 가운데(숫자·글자 높이의 가운데), 앞면은 y + th."""
    import bpy
    import proplib
    import sets as S
    import os
    font = bpy.data.fonts.load(os.path.join(S.ROOT, "assets", "fonts", "BlackHanSans-Regular.ttf"), check_existing=True)
    L = []
    for ch in body:
        if ch == " ":
            L.append((None, 0, 0.30 * size, 0, 0))
            continue
        cu = bpy.data.curves.new("vt_ch", "FONT")
        cu.body, cu.size, cu.font, cu.extrude, cu.resolution_u = ch, size, font, th, 8
        ob = bpy.data.objects.new("vt_ch", cu)
        bpy.context.scene.collection.objects.link(ob)
        bpy.context.view_layer.update()
        xs, zs = [c[0] for c in ob.bound_box], [c[1] for c in ob.bound_box]
        cu.materials.append(proplib._m(col, rough, emit))
        ob.parent = k.root
        L.append((ob, min(xs), max(xs) - min(xs), min(zs), max(zs)))
    tot = sum(q[2] for q in L) + tr * size * (len(L) - 1)
    lo, hi = min(q[3] for q in L if q[0]), max(q[4] for q in L if q[0])
    u = x + tot / 2
    for ob, a, w, _, _ in L:
        if ob is not None:
            ob.location = (u + a, y, z - (lo + hi) / 2)
            ob.rotation_euler = (math.radians(90), 0, math.radians(180))
        u -= w + tr * size


def _wisp(k, name, x, y, z0, h, w, r, col, ph, emit=0.5, rise=0.9):
    """끝이 가는 S자 김 한 줄기가 오르며 피었다 사라짐 (48 반복)."""
    p = _pivot(k, name, (x, y, z0), lambda kk: _stube(kk, [(0, 0, 0), (w, 0, 0.28 * h), (-w, 0, 0.62 * h), (0.6 * w, 0, h)], [0.25 * r, r, 0.9 * r, 0.12 * r], col, n=10, sides=16, rough=0.95, emit=emit))
    L, S = [], []
    for j in range(25):
        q = (j % 24 / 24 + ph) % 1.0
        s = _ease(min(1.0, q / 0.22, (1 - q) / 0.30))
        s = 0.0 if s < 0.08 else s
        L.append((1 + 2 * j, (x + 0.10 * math.sin(TAU * q), y, z0 + rise * q)))
        S.append((1 + 2 * j, (s, s, s * (0.75 + 0.35 * q))))
    _keys(p, "location", L, "LINEAR", cyc=True)
    _keys(p, "scale", S, "LINEAR", cyc=True)


def _drop(k, r, col=("#6fd0e6", "#bff0f7"), emit=0.35):
    """눈물방울 (원점 = 둥근 부분 가운데, 뾰족한 끝이 위)."""
    pr = [(0, -r)] + [(r * math.sin(a), -r * math.cos(a)) for a in [math.pi * j / 24 for j in range(1, 15)]]
    r0, z0 = pr[-1]
    pr += [(r0 * (1 - u) ** 1.35 + 0.02 * r * u * (1 - u), z0 + (2.25 * r - z0) * u) for u in [j / 14 for j in range(1, 14)]] + [(0, 2.25 * r)]
    ob = _lathe(k, pr, col[0], sides=48, rough=0.15, emit=emit)
    _paint(ob, lambda x, y, z: _ramp([(0, "#4fb6d8"), (0.5, col[0]), (1, col[1])], 0.45 + 0.4 * x / r + 0.30 * z / r), rough=0.15, emit=emit)
    _pivot(k, "hi", (0.42 * r, 0.80 * r, 0.22 * r), lambda kk: kk.sphere(1.0, (0, 0, 0), WHITE, scale=(0.17 * r, 0.09 * r, 0.26 * r), rough=0.3, emit=0.6), rot=(0, 20, 0))


def _bevel3(k, dim, loc, col):
    """모서리가 아주 둥근 돌."""
    ob = k.box(dim, loc, col, rough=0.9, bevel=0.0)
    md = ob.modifiers.new("bevel", "BEVEL")
    md.width, md.segments, md.limit_method = 0.16, 4, "NONE"
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


def _back_hand(k, s, col=KID):
    """엎은 손 (손끝 +y, 손등 +z, 원점 = 손등 가운데 바닥). s = 엄지 쪽."""
    B = []
    for j in range(12):
        y = -1.55 + 1.75 * j / 11
        q = 0.80 + 0.20 * _ease(j / 8.0)
        B += [((-1 + 2 * i / 8) * 0.66 * q, y, 0.62 - 0.10 * ((-1 + 2 * i / 8) * q) ** 2, 0.36, 0.34, 0.46) for i in range(9)]
    for x, L, a in ((0.72, 0.92, 5), (0.245, 1.12, 1.5), (-0.235, 1.05, -1.5), (-0.70, 0.76, -5)):
        for j in range(16):
            u = j / 15.0
            B.append((s * (x + math.sin(math.radians(a)) * L * u), 0.20 + L * u, 0.60 - 0.26 * u * u, 0.235, 0.25, 0.27))
    for j in range(12):
        u = j / 11.0
        B.append((s * (0.78 + 0.34 * math.sin(math.pi * 0.62 * u)), -0.75 + 1.05 * u, 0.42, 0.24, 0.26, 0.26))
    _blob(k, B, col, voxel=0.045, smooth=7, rough=0.6)


def _sleeve(k, L, col, r=0.98, trim=None, fl=1.0):
    """-y 로 뻗는 소매 (원점 = 손목, 소맷부리가 도톰하게 말림)."""
    pr = [(0, 0.10), (0.62 * r, 0.10), (0.90 * r, 0.02), (1.02 * r, -0.05), (1.10 * r, 0.04), (1.10 * r, 0.26), (1.02 * r, 0.36), (1.0 * r, 0.46), (1.02 * r * fl, 0.5 * L), (1.05 * r * fl, L - 0.25), (0.92 * r * fl, L), (0, L + 0.06)]
    _pivot(k, "sl", (0, 0, 0), lambda q: _crisp(_lathe(q, pr, col, sides=56, rough=0.9, scale=(1.0, 0.82, 1.0)), 60), rot=(90, 0, 0))
    if trim:
        _pivot(k, "tr", (0, -0.62, 0), lambda q: _lathe(q, [(1.0 * r, -0.17), (1.10 * r, -0.15), (1.125 * r, 0.0), (1.10 * r, 0.15), (1.0 * r, 0.17)], trim, sides=56, rough=0.85, scale=(1.0, 0.82, 1.0)), rot=(90, 0, 0))

def _extr(k, pts, y0, y1, col, bev=0.06, rough=0.55):
    """(x, z) 외곽선 (오목해도 됨) 을 y0 ~ y1 로 두껍게."""
    import bmesh
    n = len(pts)
    V = [(x, y1, z) for x, z in pts] + [(x, y0, z) for x, z in pts]
    Fc = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n)), tuple(range(n, 2 * n))[::-1]]
    ob = _mesh(k, V, Fc, col, rough, smooth=False)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    return _bevel(ob, bev)


def _rivet(k, x, y, z, r=0.13, col=BRASS):
    k.sphere(1.0, (x, y, z), col, scale=(r, r * 0.6, r), rough=0.35)


def _wheel(k, R, r=0.17, hub=0.42):
    """놋쇠 손잡이 바퀴 (앞 = +y, 원점 = 축 가운데). 살 넷, 90도마다 같은 모양."""
    _pivot(k, "ring", (0, 0, 0), lambda q: q.torus(R, r, (0, 0, 0), BRASS, seg=96, ring=20, rough=0.3), rot=(90, 0, 0))
    for i in range(4):
        a = TAU * i / 4
        c, s = math.cos(a), math.sin(a)
        _stube(k, [(0.2 * c, 0, 0.2 * s), (0.5 * R * c, 0.02, 0.5 * R * s), (R * c, 0, R * s)], [0.80 * r, 0.62 * r, 0.80 * r], BRASS, 4, sides=20, rough=0.3)
        k.sphere(1.45 * r, (R * c, 0, R * s), BRASS_HI, rough=0.3)
    _pivot(k, "hub", (0, 0, 0), lambda q: _crisp(_lathe(q, [(0, -0.25), (hub, -0.25), (hub, 0.12), (0.8 * hub, 0.26), (0.4 * hub, 0.33), (0, 0.35)], BRASS_HI, sides=48, rough=0.3), 45), rot=(-90, 0, 0))


def _grip(k, skin, sleeve, trim, s=1, L=5.0, glove=False):
    """앞에서 본 손이 바퀴 테를 움켜쥠 (원점 = 테 가운데, 테는 x 방향, 팔은 -z 로, 손등이 앞)."""
    B = []
    for j in range(9):
        z = -1.25 + 1.30 * j / 8
        w = 0.52 + 0.16 * _ease(j / 6.0)
        B += [((-1 + 2 * i / 7) * w, 0.36, z, 0.27, 0.27, 0.27) for i in range(8)]
    for x in (-0.62, -0.21, 0.21, 0.62):
        for j in range(15):
            a = math.radians(-35 + 205 * j / 14)
            B.append((x, 0.44 * math.cos(a), 0.46 * math.sin(a), 0.225, 0.215, 0.215))
    for j in range(11):
        u = j / 10.0
        B.append((s * (0.72 + 0.34 * math.sin(math.pi * 0.7 * u)), 0.40, -0.80 + 0.95 * u, 0.22, 0.22, 0.24))
    ob = _blob(k, B, skin, voxel=0.045, smooth=6, rough=0.6)
    if glove:
        _paint(ob, lambda x, y, z: _ramp([(0, "#2a2436"), (0.5, GLOVE), (1, "#6a6180")], 0.40 + 0.35 * y + 0.12 * z), rough=0.55)
    _pivot(k, "arm", (0, 0.34, -1.12), lambda q: _sleeve(q, L, sleeve, 0.86, trim, 1.10), rot=(90, 0, 0))


def _boss(k, z):
    """바퀴가 달린 둥근 강철 문 조각."""
    def b(q):
        ob = _crisp(_lathe(q, [(0, -0.35), (2.80, -0.35), (2.92, -0.25), (2.92, 0.05), (2.80, 0.17), (2.42, 0.17), (2.34, 0.06), (0, 0.06)], TEAL, sides=96, rough=0.5), 40)
        _paint(ob, lambda x, y, zz: _ramp([(0, TEAL_DK), (0.5, TEAL), (1, TEAL_HI)], 0.50 - 0.10 * y + (0.18 if math.hypot(x, y) > 2.38 else 0)), rough=0.5)
        _crisp(_lathe(q, [(0, 0.0), (0.85, 0.0), (0.85, 0.18), (0.76, 0.27), (0, 0.27)], BRASS_DK, sides=64, rough=0.4), 45)
    _pivot(k, "boss", (0, -0.95, z), b, rot=(-90, 0, 0))
    for i in range(12):
        a = TAU * (i + 0.5) / 12
        _rivet(k, 2.62 * math.cos(a), -0.77, z + 2.62 * math.sin(a), 0.15)


# ================================================================== 빗장 (이야기의 열쇠)
def _boltwork(k, move):
    """문 속을 자른 그림. 바퀴의 핀이 막대로 빗장을 밀고 당김: 반 바퀴면 잠기고, 또 반 바퀴면 열림."""
    AX, AZ, C, ROD = 1.62, 4.42, 0.95, 1.52                   # 축, 핀 반지름, 막대 길이
    z0, z1, c0, c1 = 2.12, 6.92, 3.80, 5.04                   # 문 아래·위, 빗장 길 아래·위
    door = [(3.0, z0), (3.0, z1), (-0.72, z1), (-0.72, c1), (0.06, c1), (0.06, 5.98), (2.86, 5.98), (2.86, 2.86), (0.06, 2.86), (0.06, c0), (-0.72, c0), (-0.72, z0)]
    jamb = [(-1.10, z0), (-3.0, z0), (-3.0, z1), (-1.10, z1), (-1.10, c1), (-2.66, c1), (-2.66, c0), (-1.10, c0)]
    for P, tag in ((door, 0), (jamb, 1)):
        ob = _extr(k, P, -0.72, 0.62, TEAL if tag == 0 else TEAL_DK, 0.05)
    _box_b(k, (3.60, 0.20, z1 - z0 - 0.12), (1.13, -0.90, (z0 + z1) / 2), TEAL_IN, 0.04)
    _box_b(k, (1.78, 0.20, z1 - z0 - 0.12), (-2.05, -0.90, (z0 + z1) / 2), TEAL_IN, 0.04)
    # 자른 자리의 굵은 놋쇠 테
    y = 0.64
    _stube(k, [(-0.70, y, c1), (0.04, y, c1), (0.06, y, c1 + 0.02), (0.06, y, 5.96), (0.08, y, 5.98), (2.84, y, 5.98), (2.86, y, 5.96), (2.86, y, 2.88), (2.84, y, 2.86), (0.08, y, 2.86), (0.06, y, 2.88), (0.06, y, c0 - 0.02), (0.04, y, c0), (-0.70, y, c0)], [0.075] * 14, BRASS, 1, sides=14, rough=0.35)
    _stube(k, [(-1.12, y, c1), (-2.64, y, c1), (-2.66, y, c1 - 0.02), (-2.66, y, c0 + 0.02), (-2.64, y, c0), (-1.12, y, c0)], [0.075] * 6, BRASS, 1, sides=14, rough=0.35)
    for x, z in ((2.55, 6.45), (1.15, 6.45), (-0.25, 6.45), (2.55, 2.48), (1.15, 2.48), (-0.25, 2.48), (-1.55, 6.45), (-2.6, 6.45), (-1.55, 2.48), (-2.6, 2.48), (-1.55, 5.60), (-2.6, 5.60), (-1.55, 3.25), (-2.6, 3.25)):
        _rivet(k, x, 0.63, z, 0.15)
    # 각도: 0 = 핀이 화면 왼쪽(+x) = 열림, 180 = 잠김
    if move:
        T = ((2, 6), (3, 20), (4, 40), (5, 64), (6, 90), (7, 116), (8, 140), (9, 160), (10, 174), (11, 183), (12, 180))
        A = [(1, 0)] + [(f + d, a + b) for d, b in ((0, 0), (24, 180)) for f, a in ((0, 0),) * (d > 0) + T] + [(49, 360)]
    else:
        A = [(1, 0)]

    def ang(f):
        for (f0, a0), (f1, a1) in zip(A, A[1:]):
            if f0 <= f <= f1:
                return a0 + (a1 - a0) * (f - f0) / (f1 - f0)
        return A[-1][1]
    fr = range(1, 50) if move else (1,)
    w = _pivot(k, "wheel", (AX, -0.42, AZ), lambda q: (_wheel(q, 1.14, 0.14, 0.34), _pivot(q, "pin", (C, 0, 0), lambda e: _lathe(e, [(0, 0), (0.17, 0), (0.17, 1.03), (0, 1.03)], BRASS_DK, sides=32, rough=0.35), rot=(-90, 0, 0))))

    def tail(a):
        x, z = AX + C * math.cos(math.radians(a)), AZ + C * math.sin(math.radians(a))
        return x, z, x - math.sqrt(ROD ** 2 - (z - AZ) ** 2)

    def rod(q):                                               # 원점 = 핀, -x 로 뻗음
        O = [(0.30 * math.cos(t), 0.30 * math.sin(t)) for t in [-math.pi / 2 + 0.35 + (math.pi - 0.7) * i / 12 for i in range(13)]]
        O += [(-ROD - x, z) for x, z in O[::-1]]
        _extr(q, O, 0.50, 0.66, "#c9d2da", 0.04, 0.35)
        for x in (0, -ROD):
            q.sphere(1.0, (x, 0.68, 0), BRASS_HI, scale=(0.20, 0.10, 0.20), rough=0.3)
    r = _pivot(k, "rod", (0, 0, 0), rod)

    def bolt(q):                                              # 원점 = 꼬리 핀, 빗장은 -x 로
        ob = _loft_x(q, [(0.34, 0.34, 0.40), (0.30, 0.42, 0.50), (-0.2, 0.42, 0.50), (-1.48, 0.42, 0.50), (-1.66, 0.38, 0.46), (-1.72, 0.30, 0.38)], BRASS)
        _paint(ob, lambda x, y, z: _ramp([(0, BRASS_DK), (0.45, BRASS), (1, "#ffe08c")], 0.42 + 0.9 * z), rough=0.3)
        _lathe_x(q, -1.18, 0.10)
        _pivot(q, "tp", (0, 0.2, 0), lambda e: _lathe(e, [(0, 0), (0.15, 0), (0.15, 0.45), (0, 0.45)], BRASS_DK, sides=28, rough=0.35), rot=(-90, 0, 0))
    b = _pivot(k, "bolt", (0, -0.10, AZ), bolt)
    KW, KR, KL, KB = [], [], [], []
    for f in fr:
        a = ang(f)
        x, z, t = tail(a)
        KW.append((f, (0, -a, 0)))
        KL.append((f, (x, 0, z)))
        KR.append((f, (0, math.degrees(math.asin((AZ - z) / ROD)), 0)))
        KB.append((f, (t, -0.10, AZ)))
    if move:
        _keys(w, "rotation_euler", KW, "LINEAR", deg=True)
        _keys(r, "location", KL, "LINEAR")
        _keys(r, "rotation_euler", KR, "LINEAR", deg=True)
        _keys(b, "location", KB, "LINEAR")
    else:
        w.rotation_euler = (0, 0, 0)
        r.location, b.location = KL[0][1], KB[0][1]

    # 아래 글자판: 뒤집히는 판
    def side(q, body, col):
        _bevel(_plate(q, 3.7, 1.62, 0.16, col, 0, 0.10, 0, 0.30, 0.6), 0.05)
        _text(q, body, 0, 0.22, 0.0, 1.28, WHITE, 0.05)

    def sign(q):
        side(q, "열림", GREEN)
        _pivot(q, "back", (0, 0, 0), lambda e: side(e, "잠김", RED), rot=(180, 0, 0))
    s = _pivot(k, "sign", (0, 0.10, 0.98), sign)
    for q in (1, -1):
        _box_b(k, (0.34, 0.5, 1.86), (q * 2.18, 0.10, 0.98), BRASS_DK, 0.10)
    _box_b(k, (4.7, 0.9, 0.12), (0, 0.10, 0.06), BRASS_DK, 0.05)
    if move:
        S = [(1, 0), (9, 0), (10, 40), (11, 105), (12, 172), (13, 186), (14, 180), (32, 180), (33, 220), (34, 285), (35, 340), (36, 366), (37, 360), (49, 360)]
        _keys(s, "rotation_euler", [(f, (a, 0, 0)) for f, a in S], "LINEAR", deg=True)


def _loft_x(k, secs, col):
    """secs = [(x, 반두께 y, 반높이 z)] 를 이은 둥근 네모 막대."""
    n, V, Fc = 48, [], []
    for x, a, b in secs:
        for i in range(n):
            t = TAU * i / n
            c, s = math.cos(t), math.sin(t)
            V.append((x, a * math.copysign(abs(c) ** 0.5, c), b * math.copysign(abs(s) ** 0.5, s)))
    m = len(secs)
    for j in range(m - 1):
        Fc += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    Fc += [tuple(range(n)), tuple(range((m - 1) * n, m * n))[::-1]]
    ob = _mesh(k, V, Fc, col, 0.3)
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    return _crisp(ob, 50)


def _lathe_x(k, x, w):
    """빗장 허리의 도톰한 띠."""
    _loft_x(k, [(x - w, 0.40, 0.48), (x - 0.8 * w, 0.48, 0.555), (x + 0.8 * w, 0.48, 0.555), (x + w, 0.40, 0.48)], BRASS_HI)


def vt_c_bolt(k):
    """문 속을 자른 그림: 바퀴 반 바퀴에 빗장이 쑥 나와 "잠김" (1 -> 12), 또 반 바퀴에 쏙 들어가 "열림" (24 -> 36). 48 반복."""
    _boltwork(k, True)


def vt_c_bolt_open(k):
    """빗장이 들어간 채 "열림" (움직임 없음)."""
    _boltwork(k, False)


# ================================================================== 초대장
def vt_c_invite(k):
    """남색 초대장이 위로 펼쳐짐 (1 -> 10): "세상에 없는 / 보물이 있습니다. / 오늘 밤, / 금고로 오세요."."""
    W, h, z0 = 5.9, 3.42, 0.05

    def panel(q, up, L):
        c = h / 2 if up else -h / 2
        _bevel(_plate(q, W, h - 0.03, 0.12, NAVY, 0, 0, c, 0.16, 0.6), 0.035)
        _bevel(_plate(q, W - 0.30, h - 0.33, 0.06, BRASS, 0, 0.08, c, 0.12, 0.4), 0.02)
        _bevel(_plate(q, W - 0.50, h - 0.53, 0.06, "#fff3d6", 0, 0.13, c, 0.10, 0.9), 0.02)
        for body, z, s, col in L:
            _text(q, body, 0, 0.18, c + z, s, col, 0.045)
    _pivot(k, "base", (0, 0, z0 + h), lambda q: panel(q, False, (("오늘 밤,", 0.62, 0.98, RED), ("금고로 오세요.", -0.62, 0.86, INK))))

    def top(q):
        panel(q, True, (("세상에 없는", 0.62, 0.86, INK), ("보물이 있습니다.", -0.62, 0.76, INK)))
        # 접혔을 때 보이는 겉면: 금빛 테와 열쇠 구멍 문장
        def cover(e):
            _bevel(_plate(e, W - 0.5, h - 0.5, 0.05, BRASS, 0, 0.09, 0, 0.2, 0.4), 0.02)
            _bevel(_plate(e, W - 0.74, h - 0.74, 0.05, NAVY_DK, 0, 0.14, 0, 0.16, 0.6), 0.02)
            O = [(0.95 * math.cos(TAU * i / 48), 0.95 * math.sin(TAU * i / 48)) for i in range(48)]
            _puffy(e, O, (0, 0), 0.12, BRASS_HI, 0.35, y=0.17)
            a = [math.radians(-62 + 304 * i / 20) for i in range(21)]
            H = [(0.27 * math.cos(t), 0.20 + 0.27 * math.sin(t)) for t in a] + [(-0.26, -0.52), (0.26, -0.52)]
            _extr(e, H, 0.27, 0.35, INK, 0.02)
        _pivot(q, "cover", (0, 0, h / 2), cover, rot=(180, 0, 0))
    _stube(k, [(-W / 2 + 0.04, 0, z0 + h), (0, 0, z0 + h), (W / 2 - 0.04, 0, z0 + h)], [0.05] * 3, NAVY, 2, sides=20, rough=0.6)
    t = _pivot(k, "top", (0, 0, z0 + h), top)
    A = [(1, 164), (2, 156), (3, 134), (4, 100), (5, 64), (6, 32), (7, 9), (8, -4), (9, -2), (10, 0), (11, 0)]
    _keys(t, "rotation_euler", [(f, (-a, 0, 0)) for f, a in A], "LINEAR", deg=True)


# ================================================================== 손잡이 바퀴
def vt_c_lock(k):
    """먹색 장갑 손이 놋쇠 손잡이 바퀴를 돌리고 딸깍 (1 -> 14, 12 에서 살짝 지나쳤다 14 에 물림)."""
    Z, R = 4.05, 1.95
    _boss(k, Z)
    p = _pivot(k, "turn", (0, 0, Z), lambda q: (_wheel(q, R, 0.21, 0.52), _pivot(q, "hand", (0, 0, -R), lambda e: _grip(e, GLOVE, WINE, BRASS, 1, 6.0, True))))
    A = [(1, 104), (2, 103), (3, 100), (4, 95), (5, 88), (6, 80), (7, 72), (8, 65), (9, 59), (10, 55), (11, 52), (12, 49), (13, 51), (14, 53), (15, 53)]
    _keys(p, "rotation_euler", [(f, (0, a, 0)) for f, a in A], "LINEAR", deg=True)


def vt_c_lock2(k):
    """같은 바퀴를 네 가지 소매의 손들이 차례로 잡아 돌림 (한 손에 12 프레임, 48 반복)."""
    Z, R = 4.05, 1.95
    _boss(k, Z)
    w = _pivot(k, "turn", (0, 0, Z), lambda q: _wheel(q, R, 0.21, 0.52))
    T = [0, 0, 0, 4, 12, 22, 32, 40, 45, 45, 45, 45, 45]      # 한 손의 12 프레임 동안 돈 각도
    _keys(w, "rotation_euler", [(1 + 12 * i + j, (0, 22 - 45 * i - T[j], 0)) for i in range(4) for j in range(12)] + [(49, (0, 22 - 180, 0))], "LINEAR", deg=True)
    H = (("#e8b48e", "#d9a02e", "#7a4a2a", 100), ("#f3c9a8", "#79bfe3", WHITE, -52), ("#d99a72", "#8d93a0", "#4b4f5c", 100), ("#f3c9a8", "#ef94b4", WHITE, -52))
    for i, (skin, col, tr, a0) in enumerate(H):
        def b(q, skin=skin, col=col, tr=tr, a0=a0):
            return _pivot(q, "slide", (0, 0, 0), lambda e: _pivot(e, "hand", (0, 0, -R), lambda g: _grip(g, skin, col, tr, 1 if a0 > 0 else -1, 6.0)))
        box = []
        p = _pivot(k, "arm%d" % i, (0, 0, Z), lambda q: box.append(b(q)))
        KA, KS = [], []
        for f in range(1, 50):
            j = (f - 1 - 12 * i) % 48                         # 0 = 제 차례 시작
            if j > 24:
                j -= 48                                       # 들어오기 전
            t = T[max(0, min(12, j))]
            out = 0.0
            if j < 1:
                out = 7.5 * min(1.0, (1 - j) / 5.0) ** 1.4
            elif j > 9:
                out = 7.5 * min(1.0, (j - 9) / 5.0) ** 1.4
            KA.append((f, (0, a0 - t, 0)))
            KS.append((f, (0, 0.35 * min(1.0, out), -out)))
        _keys(p, "rotation_euler", KA, "LINEAR", cyc=True, deg=True)
        _keys(box[0], "location", KS, "LINEAR", cyc=True)


# ================================================================== 숫자판
def vt_c_count(k):
    """큰 숫자판이 1 에서 98 까지 촤르륵 올라가 21 에 멈추고 쿵 (뒤로는 멈춤)."""
    def b(q):
        _bevel3(q, (5.9, 0.9, 5.2), (0, -0.35, 3.75), TEAL)
        _box_b(q, (5.3, 0.16, 4.6), (0, 0.16, 3.75), BRASS, 0.07)
        for s in (1, -1):
            _bevel3(q, (2.42, 0.34, 4.1), (s * 1.27, 0.22, 3.75), "#22303f")
            for z in (1, -1):
                _rivet(q, s * 2.72, 0.10, 3.75 + z * 2.36, 0.16)
        for s in (1, -1):
            _bevel3(q, (0.7, 1.4, 1.3), (s * 1.9, -0.35, 0.62), TEAL_DK)
        N = {}
        for f in range(1, 61):
            u = min(1.0, ((f - 1) // 2 * 2) / 20.0)                # 두 프레임마다 바뀌고 21 프레임에 98
            N[f] = 1 + int(round(97 * (1 - (1 - u) ** 1.7)))
        for place, x in ((10, 1.27), (1, -1.27)):
            for d in range(10):
                on = [f for f in range(1, 61) if (N[f] // place) % 10 == d and not (place == 10 and N[f] < 10)]
                if not on:
                    continue
                p = _pivot(q, "d%d%d" % (place, d), (x, 0.43, 3.75), lambda e: _text(e, str(d), 0, 0.0, 0, 3.55, BRASS_HI, 0.04, emit=0.25))
                K, last = [], None
                for f in range(1, 61):
                    v = 1.0 if f in on else 0.0
                    if v != last:
                        if last is not None and K[-1][0] < f - 1:       # 렌더러가 모든 키를 직선으로 잇기 때문에 바뀌기 바로 앞에도 키
                            K.append((f - 1, (last,) * 3))
                        K.append((f, (v,) * 3))
                        last = v
                if len(K) == 1:
                    K.append((61, K[0][1]))
                _keys(p, "scale", K, "CONSTANT")
    p = _pivot(k, "all", (0, 0, 0), b)
    _keys(p, "scale", [(1, (1, 1, 1)), (20, (1, 1, 1)), (21, (1.02, 1, 0.965)), (23, (0.985, 1, 1.03)), (25, (1.005, 1, 0.99)), (27, (1, 1, 1))], "LINEAR")


# ================================================================== 콩이의 공책
def vt_c_note(k):
    """콩이의 공책: 다섯씩 묶은 막대 표시 열아홉 묶음과 셋, 아래에 큰 숫자 98 (움직임 없음)."""
    _bevel(_plate(k, 5.9, 6.9, 0.30, "#7fa04a", 0, -0.22, 3.45, 0.28, 0.8), 0.06)
    _bevel(_plate(k, 5.5, 6.35, 0.14, "#fff6e0", 0, 0.02, 3.32, 0.16, 0.9), 0.03)
    for i in range(5):                                        # 굵은 고리
        x = -2.0 + i * 1.0
        _pivot(k, "ring", (x, 0.0, 6.62), lambda q: q.torus(0.30, 0.085, (0, 0, 0), BRASS, seg=40, ring=14, rough=0.35), rot=(0, 90, 0))
    n = 0
    for r in range(4):
        for c in range(5):
            x, z = 2.04 - 1.02 * c, 5.72 - 0.86 * r
            m = min(5, 98 - n)
            n += m
            for i in range(min(4, m)):
                e = 0.02 * math.sin(3 * i + c + 2 * r)
                _stube(k, [(x + 0.28 - 0.19 * i + e, 0.10, z - 0.28), (x + 0.28 - 0.19 * i, 0.115, z), (x + 0.28 - 0.19 * i - e, 0.10, z + 0.28)], [0.05] * 3, INK, 3, sides=12, rough=0.8)
            if m == 5:
                _stube(k, [(x + 0.42, 0.17, z - 0.17), (x, 0.185, z), (x - 0.42, 0.17, z + 0.17)], [0.055] * 3, RED, 3, sides=12, rough=0.8)
    _text(k, "98", 0.35, 0.10, 1.38, 2.05, RED, 0.05)
    A = [TAU * i / 48 for i in range(48)]
    A = A + A[:3]
    _stube(k, [(0.35 + 1.62 * math.cos(a), 0.12, 1.36 + 1.10 * math.sin(a)) for a in A], [0.075] * len(A), "#7fa04a", 1, sides=14, rough=0.8)

    def pencil(q):
        _lathe(q, [(0, 0), (0.05, 0.02), (0.08, 0.20)], INK, sides=20, rough=0.6)
        _lathe(q, [(0.075, 0.17), (0.20, 0.52)], "#f0cd94", sides=20, rough=0.8)
        _crisp(_lathe(q, [(0.19, 0.50), (0.215, 0.56), (0.215, 2.0), (0, 2.0)], "#e8b23c", sides=6, rough=0.5), 30)
        _lathe(q, [(0, 1.96), (0.235, 1.96), (0.235, 2.2), (0, 2.2)], BRASS, sides=24, rough=0.35)
        _lathe(q, [(0, 2.16), (0.205, 2.16), (0.205, 2.38), (0.14, 2.48), (0, 2.50)], "#ef94a4", sides=24, rough=0.8)
    _pivot(k, "pencil", (-1.55, 0.36, 0.55), pencil, rot=(0, -20, 0), scale=0.82)


# ================================================================== 98 = 짝수
def _boot(k, col, dk):
    """통통한 신 한 짝 (앞 = +y, 바닥 z 0, 길이 1.3)."""
    _blob(k, [(0, -0.42 + 0.14 * j, 0.36 - 0.012 * j * j * 0.5, 0.30 + 0.05 * math.sin(math.pi * j / 6), 0.26, 0.27) for j in range(7)] + [(0, -0.34, 0.45 + 0.10 * j, 0.29, 0.30, 0.2) for j in range(4)], col, voxel=0.05, smooth=4, rough=0.7)
    k.torus(0.25, 0.075, (0, -0.34, 0.90), dk, seg=36, ring=12, rough=0.8)
    k.sphere(1.0, (0, -0.34, 0.86), "#2a2230", scale=(0.23, 0.23, 0.05), rough=0.9)
    _bevel(_prism(k, [(0.40 * (1 + 0.06 * math.sin(a)) * math.cos(a), -0.02 + 0.70 * math.sin(a)) for a in [TAU * i / 40 for i in range(40)]], 0.16, WHITE, "xy", 0.0, rough=0.7), 0.04)


def vt_c_pair(k):
    """두 짝씩 묶인 신발 여섯 켤레가 톡톡 놓이고 위에 "98 = 짝수" (1 -> 20 뒤 멈춤)."""
    C = (("#cf4a33", "#9c3222"), ("#3f8fc4", "#2a6591"), ("#e0a530", "#a87422"), ("#4f9d63", "#357045"), ("#8a5fb0", "#634083"), ("#e07f9c", "#ad5670"))
    for i in range(6):
        x, z = 1.98 - 1.98 * (i % 3), (2.55, 0.35)[i // 3]
        yy = (-0.75, 0.55)[i // 3]

        def pair(q, c=C[i]):
            def tl(e):
                for s in (1, -1):
                    _pivot(e, "b", (s * 0.40, 0, 0), lambda g: _boot(g, *c), rot=(0, 0, -4 * s))
                a = [TAU * j / 40 for j in range(40)]         # 두 짝을 묶은 끈
                F._loop(e, [(0.80 * math.copysign(abs(math.cos(t)) ** 0.6, math.cos(t)), 0.16, 0.36 + 0.38 * math.copysign(abs(math.sin(t)) ** 0.7, math.sin(t))) for t in a], 0.075, BRASS_HI)
                for s in (1, -1):
                    e.sphere(1.0, (s * 0.20, 0.20, 0.80), BRASS_HI, scale=(0.20, 0.09, 0.13), rough=0.5)
                e.sphere(0.10, (0, 0.24, 0.78), BRASS, rough=0.5)
            _pivot(q, "tl", (0, 0, 0), tl, rot=(24, 0, 0), scale=1.12)
        p = _pivot(k, "pair%d" % i, (x, yy, z), pair)
        f = 1 + 2 * i
        _pop(p, f)
    _box_b(k, (6.0, 1.9, 0.30), (0, 0.55, 0.15), WOOD, 0.08)
    _box_b(k, (6.0, 1.3, 2.40), (0, -1.12, 1.20), WOOD_DK, 0.08)
    p = _pivot(k, "sum", (0, -0.55, 5.75), lambda q: (_bevel(_plate(q, 5.9, 1.9, 0.24, "#fff3d6", 0, -0.05, 0, 0.36, 0.8), 0.05), _text(q, "98 = 짝수", 0, 0.12, 0, 1.36, INK, 0.05), [_stube(q, [(e * 2.3, -0.40, -3.4), (e * 2.3, -0.40, -1.5), (e * 2.3, -0.40, 0.4)], [0.12] * 3, WOOD_DK, 2, sides=16, rough=0.8) for e in (1, -1)]))
    _pop(p, 14)


def _pop(p, f):
    """f 에 톡 나타나 f + 6 에 멈춤."""
    K = [(f, 0.35), (f + 1, 0.90), (f + 2, 1.12), (f + 3, 1.07), (f + 4, 0.97), (f + 6, 1.0)]
    if f > 1:
        K = [(1, 0.0)] + ([(f - 1, 0.0)] if f > 2 else []) + K
    _keys(p, "scale", [(g, (s,) * 3) for g, s in K], "LINEAR")


# ================================================================== 손가락 하나
def _point(k, skin, sleeve, trim, s=1):
    """검지를 위로 편 손 (손끝 = 원점, 팔은 -z, 손등이 앞 +y)."""
    B = []
    for j in range(9):
        z = -2.75 + 1.15 * j / 8
        w = 0.42 + 0.14 * _ease(j / 5.0)
        B += [((-1 + 2 * i / 6) * w, 0.0, z, 0.27, 0.33, 0.27) for i in range(7)]
    for j in range(20):
        B.append((s * 0.42, 0.02, -0.20 - 1.55 * j / 19, 0.225, 0.225, 0.22))
    for x in (0.02, -0.33, -0.62):
        for j in range(9):
            a = math.radians(20 + 190 * j / 8)
            B.append((s * x, 0.30 * math.cos(a) - 0.12, -1.72 + 0.32 * math.sin(a), 0.205, 0.21, 0.21))
    for j in range(10):
        u = j / 9.0
        B.append((s * (0.62 + 0.10 * math.sin(math.pi * u)), -0.10 - 0.15 * u, -2.35 + 0.80 * u, 0.20, 0.21, 0.22))
    _blob(k, B, skin, voxel=0.045, smooth=6, rough=0.6)
    _pivot(k, "arm", (0, 0, -2.62), lambda q: _sleeve(q, 4.5, sleeve, 0.80, trim, 1.1), rot=(90, 0, 0))


def _beam(k, xf, side, W, A, far, post=0.8):
    """열린 문틈에서 앞바닥으로 퍼지는 빛. xf = 문틀 모서리 x, side = 문이 있는 쪽 (+-1), W = 문 폭, A = [(프레임, 문 각도)], far = 먼 끝 색, post = 문틀 폭 안쪽.
    문 뒤 바닥은 틈만큼만 환하고, 앞바닥의 빛은 문틈 선 (y = 0) 에서 끊김 없이 이어져 문이 열린 만큼 넓어진다."""
    L, ny, nx = 3.1, 24, 8

    def noshadow(ob):
        ob.visible_shadow = False                             # 얇은 빛 판이 바닥에 테두리 그림자를 만들지 않게
        return ob

    def spread(q):                                            # 폭 1 (틈) 에서 시작하는 부채꼴
        V, Fc = [], []
        for j in range(ny + 1):
            y = L * j / ny
            a, b = side * (1.4 + 0.40 * y), -side * 0.30 * y
            for i in range(nx + 1):
                u = i / nx
                V.append((a + (b - a) * u, y + 0.30 * math.sin(math.pi * u) * (j / ny) ** 3, 0.0))
        for j in range(ny):
            for i in range(nx):
                c = (j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i)
                Fc.append(c if side < 0 else c[::-1])
        ob = noshadow(_mesh(q, V, Fc, LIGHT, 0.9, 0.8))
        _paint(ob, lambda x, y, z: _ramp([(0, LIGHT), (0.25, LIGHT), (1, far)], y / (L + 0.3)), rough=0.9, emit=0.8)

    def slab(q, x0, x1, y0, y1):
        c = [(x0, y0, 0.0), (x1, y0, 0.0), (x1, y1, 0.0), (x0, y1, 0.0)]
        noshadow(_mesh(q, c, [(0, 1, 2, 3)], LIGHT, 0.9, 0.9))
    def wedge(q):                                             # 문 끝에서 문틈 선까지. 문 쪽으로 살짝 벌어짐
        c = [(0, 0, 0), (0, -1, 0), (side, -1, 0), (side * 1.4, 0, 0)]
        noshadow(_mesh(q, c, [(0, 1, 2, 3) if side > 0 else (3, 2, 1, 0)], LIGHT, 0.9, 0.9))
    tip = _pivot(k, "glow1", (xf, 0.0, 0.089), wedge)
    inner = _pivot(k, "glow", (xf, 0.0, 0.085), lambda q: slab(q, min(0, side), max(0, side), -3.25, 0.0))
    beam = _pivot(k, "beam", (xf, 0.0, 0.085), spread)
    _pivot(k, "glow2", (xf, 0.0, 0.085), lambda q: slab(q, min(0, -side * post), max(0, -side * post), -3.25, -0.6))   # 문틀 뒤
    Ki, Kb, Kt = [], [], []
    for f in range(int(A[0][0]), int(A[-1][0]) + 1):
        t = 0.0
        for (f0, a0), (f1, a1) in zip(A, A[1:]):
            if f0 <= f <= f1:
                t = math.radians(a0 + (a1 - a0) * (f - f0) / (f1 - f0))
        u = t / math.radians(A[-1][1])
        g = max(1e-3, W * (1 - math.cos(t)) + 0.065 * min(1.0, u * 6))      # 지금 보이는 틈
        Ki.append((f, (g, 1.0, 1.0)))
        Kt.append((f, (g, max(1e-3, W * math.sin(t)), 1.0)))
        Kb.append((f, (g, max(1e-3, 1 - (1 - u) ** 2), 1.0)))
    _keys(inner, "scale", Ki, "LINEAR")
    _keys(tip, "scale", Kt, "LINEAR")
    _keys(beam, "scale", Kb, "LINEAR")


def vt_c_finger(k):
    """작은 손가락 하나가 강철 문을 톡 밀자 틈이 벌어지며 빛이 새어 나옴 (4 에 닿고 24 에 멈춤). 폭 6, 높이 7."""
    _bevel3(k, (1.75, 1.1, 7.0), (2.12, -0.55, 3.5), TEAL_DK)
    for z in (0.8, 2.6, 4.4, 6.2):
        _rivet(k, 2.25, 0.02, z, 0.20)
    HX, W = -3.0, 4.18                                        # 경첩 x, 문 폭

    def door(q):                                              # 원점 = 경첩, 문은 +x 로
        _bevel3(q, (W, 0.70, 6.96), (W / 2, -0.35, 3.5), TEAL)
        _box_b(q, (W - 1.0, 0.14, 5.9), (W / 2 - 0.05, 0.03, 3.5), TEAL_HI, 0.06)
        _box_b(q, (W - 1.34, 0.14, 5.56), (W / 2 - 0.05, 0.09, 3.5), TEAL, 0.06)
        for z in (0.55, 6.45):
            for x in (0.6, 2.05, 3.5):
                _rivet(q, x, 0.12, z, 0.17)
    d = _pivot(k, "door", (HX, 0, 0), door)
    k.box((3.2, 0.1, 6.9), (0.45, -3.3, 3.45), LIGHT, rough=0.9, emit=1.0)
    A = [(1, 0), (4, 0), (6, 2.2), (8, 6.0), (11, 12.6), (14, 18.6), (18, 24.6), (22, 27.6), (24, 28.2), (25, 28.2)]
    _beam(k, 1.245, -1, W, A, "#8ea17c")
    _keys(d, "rotation_euler", [(f, (0, 0, -a)) for f, a in A], "LINEAR", deg=True)
    px, pz = 0.45, 4.45                                       # 닿는 자리
    h = _pivot(k, "hand", (px, 0.3, pz), lambda q: _pivot(q, "tilt", (0, 0, 0), lambda e: _point(e, KID, "#f6ecd2", "#8fb552"), rot=(24, 0, 0)), rot=(0, 48, 0))
    K = [(1, (px - 0.62, 1.35, pz - 0.55)), (2, (px - 0.38, 1.05, pz - 0.34)), (3, (px - 0.14, 0.65, pz - 0.12))]
    for f, a in A[1:]:
        t = math.radians(a)
        u = px - HX
        K.append((f, (HX + u * math.cos(t) + 0.30 * math.sin(t), 0.16 + 0.24 - u * math.sin(t), pz)))
    _keys(h, "location", K, "LINEAR")
    _keys(h, "rotation_euler", [(f, (0, 48, -0.6 * a)) for f, a in A], "LINEAR", deg=True)


# ================================================================== 지갑 더미
def _wallet(k, col, dk, kind):
    """통통한 지갑 (앞면 = +y, 원점 = 가운데, 폭 1.7, 높이 1.25)."""
    _bevel3(k, (1.70, 0.34, 1.25), (0, 0, 0), col)
    if kind == 0:                                             # 덮개와 둥근 단추
        O = [(0.80, 0.55), (-0.80, 0.55), (-0.80, 0.10), (-0.45, -0.16), (0.45, -0.16), (0.80, 0.10)]
        _extr(k, O, 0.14, 0.27, dk, 0.05)
        k.sphere(1.0, (0, 0.28, -0.02), BRASS_HI, scale=(0.13, 0.08, 0.13), rough=0.3)
    elif kind == 1:                                           # 가운데 띠와 네모 장식
        _box_b(k, (0.42, 0.14, 1.28), (0, 0.17, 0), dk, 0.05)
        _box_b(k, (0.56, 0.12, 0.36), (0, 0.26, 0), BRASS_HI, 0.05)
    else:                                                     # 동전 지갑: 놋쇠 물림쇠와 구슬 둘
        _stube(k, [(0.80, 0.02, 0.50), (0.4, 0.02, 0.66), (0, 0.02, 0.70), (-0.4, 0.02, 0.66), (-0.80, 0.02, 0.50)], [0.12] * 5, BRASS, 4, sides=16, rough=0.3)
        for s in (1, -1):
            k.sphere(0.14, (s * 0.13, 0.04, 0.88), BRASS_HI, rough=0.3)


def vt_c_wallets(k):
    """갖가지 지갑이 우르르 떨어져 쌓임 (1 -> 20 뒤 멈춤)."""
    C = (("#b5523a", "#7f3323"), ("#3f7fa8", "#2a5876"), ("#7a5236", "#54361f"), ("#5c9160", "#3d6642"), ("#d99a34", "#a06a1c"), ("#8a62a8", "#5f4079"), ("#c96a86", "#96465f"), ("#46505f", "#2e3542"))
    n = 0
    for r, (m, z, y) in enumerate(((4, 0.66, 1.70), (4, 1.42, 1.00), (4, 2.18, 0.30), (3, 2.94, -0.40), (3, 3.70, -1.10), (1, 4.46, -1.80))):
        for i in range(m):
            sp = 1.42 if r % 2 == 0 else 1.36
            x = (i - (m - 1) / 2) * sp + (0.0, 0.22, -0.18, 0.1, -0.1, 0.1)[r] + 0.06 * math.sin(5 * n + r)
            tw = 11 * math.sin(2.3 * n + 0.7)
            yy = y + 0.17 * ((i % 2) * 2 - 1)
            p = _pivot(k, "w%d" % n, (x, yy, z), lambda q: _wallet(q, *C[(n * 5 + r) % 8], (n + r) % 3), rot=(-34, tw, 0), scale=1.10)
            f1 = 4 + int(round(13.0 * n / 18))                # 닿는 프레임
            K = [(f1 - 3, z + 4.6), (f1 - 2, z + 3.3), (f1 - 1, z + 1.7), (f1, z), (f1 + 1, z + 0.14), (f1 + 2, z)]
            S = [(f1 - 3, 1.10)]
            if f1 - 3 > 1:
                K, S = [(1, K[0][1])] + K, [(1, 0.0), (f1 - 4, 0.0), (f1 - 3, 1.10)] if f1 - 4 > 1 else [(1, 0.0), (f1 - 3, 1.10)]
            _keys(p, "location", [(f, (x, yy, a)) for f, a in K], "LINEAR")
            if len(S) > 1:
                _keys(p, "scale", [(f, (a,) * 3) for f, a in S], "CONSTANT")
            n += 1


# ================================================================== 찐빵
def _bun(k, r=0.92):
    """폭신한 찐빵 (바닥 z 0, 가운데 주름이 소용돌이)."""
    n, m, V = 96, 30, []
    for j in range(m + 1):
        t = math.pi * j / m
        q = math.sin(t) ** 0.86 if 0 < j < m else 0.0
        z = 0.56 * r * (1 - math.cos(t))
        for i in range(n):
            a = TAU * i / n
            g = max(0.0, (j / m - 0.52) / 0.48)
            c = 1 - 0.13 * math.sin(math.pi * min(1, g * 1.1)) * (0.5 + 0.5 * math.cos(9 * a + 2.6 * g))
            V.append((r * q * c * math.cos(a), r * q * c * math.sin(a), z + 0.10 * r * g ** 3))
    Fc = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m) for i in range(n)]
    ob = _mesh(k, V, Fc, "#fff3e0", 0.75)
    _paint(ob, lambda x, y, z: _ramp([(0, "#e0b98a"), (0.35, "#f6e0c0"), (1, "#fff1dc")], z / (1.1 * r)), rough=0.75)


def vt_c_buns(k):
    """김이 나는 찐빵이 가득한 나무 상자 (48 반복)."""
    for s, y in ((1, 1.62), (-1, -1.62)):
        for j in range(2):
            _box_b(k, (5.9, 0.24, 0.94), (0, y, 0.55 + 0.98 * j), (WOOD, WOOD_HI)[j], 0.07)
    for s in (1, -1):
        for j in range(2):
            _box_b(k, (0.24, 3.0, 0.94), (s * 2.80, 0, 0.55 + 0.98 * j), (WOOD, WOOD_HI)[j], 0.07)
        _box_b(k, (0.46, 0.16, 1.98), (s * 2.42, 1.82, 1.04), WOOD_DK, 0.05)
    _box_b(k, (5.5, 3.0, 0.2), (0, 0, 1.30), WOOD_DK, 0.04)
    _blob(k, [(x, y, 1.72, 0.55, 0.5, 0.22) for x in (-2.1, -1.05, 0, 1.05, 2.1) for y in (-0.9, 0, 0.9)], "#8fbf6a", voxel=0.08, smooth=5, rough=0.85)
    P = [(x, 0.78, 1.72, 8 * x) for x in (-1.92, -0.64, 0.64, 1.92)] + [(x, -0.62, 1.95, -8 * x) for x in (-1.92, -0.64, 0.64, 1.92)] + [(x, 0.28, 2.58, 9 * x) for x in (-1.28, 0, 1.28)] + [(x, -0.95, 2.70, 9 * x) for x in (-1.28, 0.0, 1.28)] + [(-0.62, -0.10, 3.42, -8), (0.62, -0.12, 3.42, 8)]
    for i, (x, y, z, t) in enumerate(P):
        _pivot(k, "bun", (x, y, z), lambda q: _bun(q), rot=(-14, 0.35 * t, 37 * i), scale=0.80 + 0.03 * (i % 3))
    for i, (x, z, h, ph) in enumerate(((1.75, 3.35, 2.0, 0.0), (0.35, 4.40, 1.9, 0.36), (-0.85, 4.30, 1.8, 0.70), (-2.0, 3.30, 2.0, 0.18))):
        _wisp(k, "steam%d" % i, x, -0.1, z, h, 0.26, 0.20, WHITE, ph, emit=0.4, rise=0.7)


# ================================================================== 시계
def vt_c_clock(k):
    """시계 바늘이 휘리릭 돌아감 (1 -> 48: 긴바늘 세 바퀴, 짧은바늘 세 시간. 12시에서 3시로)."""
    Z, R = 3.85, 2.85
    _pivot(k, "case", (0, -0.55, Z), lambda q: (_crisp(_lathe(q, [(0, -0.5), (R - 0.15, -0.5), (R, -0.35), (R, 0.45), (R - 0.10, 0.62), (R - 0.34, 0.62), (R - 0.42, 0.50), (R - 0.42, 0.30), (0, 0.30)], BRASS, sides=96, rough=0.35), 40),
                                                 _lathe(q, [(0, 0.36), (R - 0.40, 0.36), (R - 0.40, 0.2)], "#fff6e2", sides=96, rough=0.8)), rot=(-90, 0, 0))
    y = -0.17
    for i in range(12):
        a = math.radians(30 * i)
        x, z = -2.02 * math.sin(a), Z + 2.02 * math.cos(a)
        if i % 3 == 0:
            _text(k, str(i or 12), x * 0.93, y + 0.02, Z + (z - Z) * 0.93, 0.86, INK, 0.05)
        else:
            k.sphere(1.0, (x, y, z), TEAL, scale=(0.13, 0.07, 0.13), rough=0.5)

    def hand(L, w, col, yy):
        def b(q):
            _extr(q, [(w, -0.35), (w * 1.15, 0.0), (w, L * 0.72), (0.0, L), (-w, L * 0.72), (-w * 1.15, 0.0), (-w, -0.35)], yy, yy + 0.10, col, 0.03)
        return b
    h = _pivot(k, "hh", (0, y, Z), hand(1.22, 0.17, RED, 0.12))
    m = _pivot(k, "mh", (0, y, Z), hand(1.86, 0.12, INK, 0.28))
    k.sphere(1.0, (0, y + 0.40, Z), BRASS_HI, scale=(0.24, 0.12, 0.24), rough=0.3)
    KM, KH = [], []
    for f in range(1, 49):
        u = (f - 1) / 47.0
        e = (1 - math.cos(math.pi * u)) / 2 * 0.55 + u * 0.45
        KM.append((f, (0, -1080 * e, 0)))
        KH.append((f, (0, -90 * e, 0)))
    _keys(m, "rotation_euler", KM, "LINEAR", deg=True)
    _keys(h, "rotation_euler", KH, "LINEAR", deg=True)
    for s in (1, -1):
        _stube(k, [(s * 1.5, -0.55, 1.5), (s * 1.85, -0.55, 0.7), (s * 2.05, -0.55, 0.18)], [0.26, 0.24, 0.20], BRASS_DK, 4, sides=20, rough=0.4)
        k.sphere(0.26, (s * 2.06, -0.55, 0.26), BRASS, rough=0.35)


# ================================================================== 친구 집 문
def _keyhand(k):
    """만능열쇠를 위로 쥔 먹색 장갑 (열쇠 끝 = 원점, 팔은 -z)."""
    _stube(k, [(0, 0, -0.10), (0, 0, -0.6), (0, 0, -1.5)], [0.085] * 3, BRASS_HI, 2, sides=20, rough=0.3)
    for z, l in ((-0.16, 0.34), (-0.44, 0.26)):
        _box_b(k, (l, 0.13, 0.15), (-l / 2 - 0.02, 0, z), BRASS_HI, 0.03)
    k.torus(0.13, 0.05, (0, 0, -0.92), BRASS, seg=28, ring=12, rough=0.35)
    B = []
    for i in range(4):
        z, w = -1.42 - 0.36 * i, (0.44, 0.50, 0.50, 0.44)[i]
        B += [((-1 + 2 * j / 6) * w, 0.30 - 0.10 * abs(-1 + 2 * j / 6) ** 2, z, 0.24, 0.24, 0.215) for j in range(7)]
    B += [((-1 + 2 * i / 6) * 0.52, -0.05, -1.45 - 0.17 * j, 0.24, 0.30, 0.24) for i in range(7) for j in range(8)]
    B += [(0.50 - 0.62 * j / 9, 0.38 + 0.16 * math.sin(math.pi * j / 9), -2.0 + 0.72 * j / 9, 0.215, 0.20, 0.215) for j in range(10)]
    ob = _blob(k, B, GLOVE, voxel=0.045, smooth=5, rough=0.55)
    _paint(ob, lambda x, y, z: _ramp([(0, "#2a2436"), (0.5, GLOVE), (1, "#6a6180")], 0.35 + 0.45 * y), rough=0.55)
    _pivot(k, "arm", (0, 0, -2.55), lambda q: _sleeve(q, 5.0, WINE, 0.80, BRASS, 1.1), rot=(90, 0, 0))


def vt_c_hdoor(k):
    """먹색 장갑 손이 초록 나무문 자물쇠에 만능열쇠를 대려다 멈춤 (1 -> 12, 20 까지 망설임). 열쇠를 내리고 (20 -> 27) 다른 손바닥으로 살짝 밀자 (30 에 닿음) 문이 열리며 노란 빛 (30 -> 40 뒤 멈춤)."""
    HX, W, Y = 3.0, 5.35, 0.0                                 # 경첩 (화면 왼쪽)
    GR, GR_DK, GR_HI = "#4f8f5c", "#38693f", "#65a56f"

    def door(q):                                              # 원점 = 경첩, 문은 -x 로
        n = 5
        for i in range(n):
            w = W / n
            _box_b(q, (w - 0.02, 0.36, 6.9), (-(i + 0.5) * w, -0.20, 3.5), (GR, GR_HI)[i % 2], 0.06)
        q.box((W - 0.12, 0.20, 6.76), (-W / 2, -0.21, 3.5), GR_DK, rough=0.8)   # 널 사이로 뒤가 비치지 않게
        for z in (1.0, 6.0):
            _box_b(q, (W - 0.3, 0.22, 0.70), (-W / 2, 0.04, z), GR_DK, 0.05)
            for x in (0.6, 2.67, 4.75):
                _rivet(q, -x, 0.15, z, 0.13)
        # 고리와 열린 채 걸린 자물쇠
        lx, lz = -4.30, 4.95
        _box_b(q, (0.72, 0.16, 0.62), (lx, 0.13, lz + 0.72), BRASS_DK, 0.05)
        A = [math.pi * i / 16 for i in range(17)]
        _stube(q, [(lx - 0.34, 0.42, lz + 0.30)] + [(lx + 0.34 * -math.cos(a), 0.42, lz + 0.62 + 0.34 * math.sin(a)) for a in A] + [(lx + 0.34, 0.42, lz - 0.1)], [0.085] * 19, "#c9d2da", 2, sides=16, rough=0.3)
        _pivot(q, "eye", (lx, 0.24, lz + 0.90), lambda e: e.torus(0.22, 0.075, (0, 0, 0), BRASS, seg=32, ring=12, rough=0.35), rot=(0, 90, 0))
        _bevel3(q, (1.25, 0.46, 1.02), (lx, 0.42, lz - 0.38), BRASS)
        q.sphere(1.0, (lx, 0.66, lz - 0.32), INK, scale=(0.15, 0.05, 0.15), rough=0.6)
        _box_b(q, (0.13, 0.08, 0.30), (lx, 0.665, lz - 0.50), INK, 0.03)
    d = _pivot(k, "door", (HX, Y, 0), door)
    _bevel3(k, (0.62, 0.9, 7.0), (-2.72, -0.42, 3.5), WOOD_DK)
    k.box((2.4, 0.1, 6.8), (-1.75, -2.6, 3.5), "#ffd070", rough=0.9, emit=1.0)
    O = [(1, 0), (30, 0), (32, 2.2), (34, 6.6), (36, 12.0), (38, 16.8), (40, 19.2), (42, 19.8), (43, 19.8)]
    _beam(k, -2.41, 1, W, O, "#c79a92", 0.3)
    _keys(d, "rotation_euler", [(f, (0, 0, a)) for f, a in O], "LINEAR", deg=True)
    tx, tz = HX - 4.30, 3.76                                  # 자물쇠 바로 아래
    a = _pivot(k, "keyhand", (tx, 0.55, tz), lambda q: _pivot(q, "tilt", (0, 0, 0), _keyhand, rot=(20, 0, 0)), rot=(0, 44, 0))
    K = [(1, -2.0, -2.3), (3, -1.35, -1.5), (5, -0.80, -0.9), (7, -0.40, -0.45), (9, -0.16, -0.18), (11, -0.05, -0.05), (12, -0.04, -0.03), (14, -0.07, -0.06), (17, -0.10, -0.09), (20, -0.10, -0.09), (22, -0.55, -0.55), (24, -1.6, -1.7), (28, -4.6, -5.2)]
    _keys(a, "location", [(f, (tx + dx, 0.55, tz + dz)) for f, dz, dx in K], "LINEAR")

    def palm(q):
        def c(e):
            _back_hand(e, 1, GLOVE)
            _pivot(e, "arm", (0, -1.42, 0.60), lambda z: _sleeve(z, 5.0, WINE, 0.98, BRASS, 1.05), rot=(10, 0, 0))
        _pivot(q, "p", (0, 0, 0), c, rot=(90, 0, 180), scale=0.95)
    px, pz = 0.55, 3.55
    p = _pivot(k, "palm", (px, 0.1, pz), palm, rot=(0, -46, 0))
    u = HX - px
    P = [(1, (px + 7.0, 1.6, pz - 6.2)), (22, (px + 7.0, 1.6, pz - 6.2)), (24, (px + 4.6, 1.5, pz - 4.1)), (26, (px + 2.2, 1.2, pz - 1.95)), (28, (px + 0.55, 0.75, pz - 0.5)), (29, (px + 0.14, 0.38, pz - 0.13)), (30, (px, 0.02, pz))]
    for f, ang in O[2:]:
        t = math.radians(ang)
        P.append((f, (HX - u * math.cos(t), 0.02 - u * math.sin(t), pz)))
    _keys(p, "location", P, "LINEAR")
    _keys(p, "rotation_euler", [(f, (0, -46, ang)) for f, ang in O], "LINEAR", deg=True)


# ================================================================== 눈물
def vt_c_tears(k):
    """먹색 장갑 낀 두 손등에 굵은 눈물이 톡톡 (닿는 때 8, 16, 24. 30 에 멈춤). 폭 6, 높이 7."""
    _blob(k, [(s * 1.35, -1.6 + 0.42 * j, 0.55, 1.42, 0.9, 0.82) for s in (1, -1) for j in range(9)], "#5a5568", voxel=0.11, smooth=8, rough=0.95)
    for s in (1, -1):
        def h(q, s=s):
            _pivot(q, "h", (0, 0.1, 0), lambda w: _back_hand(w, -s, GLOVE))
            _pivot(q, "sl", (0, -1.40, 0.62), lambda w: _sleeve(w, 1.9, WINE, 1.02, BRASS))
        _pivot(k, "hand", (s * 1.28, 0.25, 1.32), h, rot=(0, 0, 5 * s))
    top = 2.40
    for i, (x, y, f1, r) in enumerate(((1.15, 0.05, 8, 0.52), (-1.25, 0.10, 16, 0.60), (1.30, 0.55, 24, 0.66))):
        f0 = f1 - 7
        d = _pivot(k, "tear%d" % i, (x, y, 6.2), lambda q: _drop(q, r))
        A = [(f0 + j, (x, y, 6.1 - (6.1 - top - 0.42) * (j / 7.0) ** 1.7)) for j in range(8)] + [(f1 + 1, (x, y, top + 0.05))]
        S = [(f0, (0.95, 0.95, 0.95)), (f0 + 6, (0.92, 0.92, 1.10)), (f1, (1.05, 1.05, 0.90)), (f1 + 1, (1.45, 1.45, 0.24)), (f1 + 2, (0,) * 3)]
        if f0 > 1:
            A, S = [(1, A[0][1])] + A, [(1, (0,) * 3), (f0 - 1, (0,) * 3)] + S
        _keys(d, "location", A, "LINEAR")
        _keys(d, "scale", S, "LINEAR")
        w = _pivot(k, "wet%d" % i, (x, y, top - 0.10), lambda q: q.sphere(1.0, (0, 0, 0), "#8fd6ee", scale=(0.44, 0.38, 0.13), rough=0.1, emit=0.15))   # 손등에 남은 방울
        _keys(w, "scale", [(1, (0,) * 3), (f1, (0,) * 3), (f1 + 1, (1.15, 1.15, 0.8)), (f1 + 3, (0.94, 0.94, 1.1)), (f1 + 5, (1, 1, 1))], "LINEAR")
        for j in range(6):
            a = TAU * j / 6 + 0.35 + i
            p = _pivot(k, "bit%d%d" % (i, j), (x, y, top), lambda q: q.sphere(0.12 + 0.035 * (j % 2), (0, 0, 0), "#8fdcec", rough=0.2, emit=0.35))
            D = [(0, 0, 0), (1, 0.2, 1), (3, 0.62, 1), (5, 0.98, 0.7), (6, 1.08, 0)]
            _keys(p, "location", [(1, (x, y, top))] + [(f1 + g, (x + 1.1 * u * math.cos(a), y + 0.9 * u * math.sin(a), top + 0.1 + 3.6 * u * (1.1 - u) * (0.75 + 0.25 * (j % 2)))) for g, u, s in D], "LINEAR")
            _keys(p, "scale", [(1, (0,) * 3)] + [(f1 + g, (s,) * 3) for g, u, s in D], "LINEAR")


# ------------------------------------------------------------------ 목록
NAMES = ("vt_c_bolt vt_c_bolt_open vt_c_invite vt_c_lock vt_c_lock2 vt_c_count vt_c_note vt_c_pair vt_c_finger vt_c_wallets vt_c_buns vt_c_clock vt_c_hdoor vt_c_tears").split()
_NS_PART = ("steam", "bit", "tear")                           # 김·물방울은 그림자를 안 만듦


def _build(name):
    fn = G._clean(globals()[name])

    def b(k):
        fn(k)
        for o in k.root.children_recursive:
            q, ns = o, False
            while q is not None and not ns:
                ns = q.name.startswith(_NS_PART)
                q = q.parent
            if ns:
                o.visible_shadow = False
    b.__doc__ = fn.__doc__
    return b


BUILDERS = {n: _build(n) for n in NAMES}
SIZES = {n: dict(size=(6.0, 3.0, 7.0)) for n in NAMES}

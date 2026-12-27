# -*- coding: utf-8 -*-
"""38편 "사기꾼 사부의 진짜 제자" 클로즈업 소품. 전부 직접 모델링 (2026-12, 상업용 OK).
완전 오리지널: 실제 상표·작품의 디자인을 닮지 않은 창작 소품. 글자는 엔진의 Black Han Sans (OFL), 한글만.

kingdom_props 끝에서 BUILDERS / SIZES 에 합쳐 proplib 에서 쓴다 (kk_close_install.py).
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

WHITE, CREAM, CREAM_DK = "#fffaf0", "#fbf0da", "#e3cfa8"
KID, MAN = "#f6cbab", "#e6ae88"                               # 바우 살색, 허풍 살색
SSUK, SSUK_DK = "#7c9468", "#5c7350"                          # 허풍 도포
NAVY, NAVY_DK = "#2e4a86", "#1a2748"                          # 새 신발
STRAW, STRAW_DK, STRAW_HI = "#c99a4e", "#8f6428", "#e2bd76"
WOOD, WOOD_DK, WOOD_HI, CUT = "#a86f42", "#7a4a2a", "#c08a58", "#f0cd94"
STONE, STONE_DK, STONE_HI = "#a7a9ab", "#7f8388", "#c3c4c2"
STEEL, INK, RED = "#c4ccd6", "#2d2738", "#d5492f"
SKY, SKY_HI = "#6fc0e2", "#d6f0fa"
GOLD, GOLD_DK = "#c79a45", "#8f6a2a"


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
        cu = bpy.data.curves.new("kk_ch", "FONT")
        cu.body, cu.size, cu.font, cu.extrude, cu.resolution_u = ch, size, font, th, 8
        ob = bpy.data.objects.new("kk_ch", cu)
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


def _loft(k, secs, col, rough=0.3, n=40, p=2.6, emit=0.0):
    """secs = [(y, 반폭, 아래 z, 위 z)] 를 이은 매끈한 덩어리 (단면은 둥근 네모)."""
    V, Fc = [], []
    for y, w, a, b in secs:
        for i in range(n):
            t = TAU * i / n
            c, s = math.cos(t), math.sin(t)
            V.append((w * math.copysign(abs(c) ** (2 / p), c), y, (a + b) / 2 + (b - a) / 2 * math.copysign(abs(s) ** (2 / p), s)))
    m = len(secs)
    for j in range(m - 1):
        Fc += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    Fc += [tuple(range(n))[::-1], tuple(range((m - 1) * n, m * n))]
    return _crisp(_mesh(k, V, Fc, col, rough, emit), 60)

def _spring(f0, f1, a, b, n=6):
    """f0 -> f1 에 a 에서 b 로 (끝이 부드럽게)."""
    return [(f0 + (f1 - f0) * i / n, a + (b - a) * (1 - (1 - i / n) ** 2)) for i in range(n + 1)]


def _cloth(k, B, col, voxel=0.06, smooth=8, dk=None):
    """천 덩어리 (아래로 갈수록 살짝 어두움)."""
    ob = _blob(k, B, col, voxel=voxel, smooth=smooth, rough=0.92)
    return ob


# ------------------------------------------------------------------ 손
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


def _patch(k, loc, rot, w, h, col, st=CREAM):
    """덧댄 천 조각과 굵은 바늘땀 넷."""
    def b(q):
        _bevel(_plate(q, w, h, 0.10, col, 0, 0, 0, 0.10, 0.95), 0.035)
        for x, z, a in ((w / 2, 0, 90), (-w / 2, 0, 90), (0, h / 2, 0), (0, -h / 2, 0)):
            q.sphere(1.0, (x, 0.05, z), st, scale=(0.05, 0.05, 0.13) if a == 0 else (0.13, 0.05, 0.05), rough=0.9)
    _pivot(k, "patch", loc, b, rot=rot)


# ================================================================== 동전 세 닢
def _palm(k):
    """위를 보고 편 작은 손 (손바닥 +z, 손끝 +y, 원점 = 손바닥 가운데). 가운데가 살짝 오목함."""
    B = []
    for j in range(17):
        y = -1.55 + 2.95 * j / 16
        w = 1.12 + 0.18 * math.sin(math.pi * min(1, max(0, (j - 1) / 15.0)))
        for i in range(13):
            x = (-1 + 2 * i / 12) * w
            d = min(1.0, (x / 1.25) ** 2 + (y / 1.6) ** 2)
            B.append((x, y, -0.42 + 0.22 * d, 0.36, 0.36, 0.40))
    for x, L, a in ((1.05, 1.15, -9), (0.36, 1.50, -3), (-0.36, 1.42, 3), (-1.03, 1.05, 10)):
        for j in range(18):
            u = j / 17.0
            B.append((x + math.sin(math.radians(-a)) * L * u, 1.45 + L * u, -0.20 + 0.50 * u * u, 0.335, 0.33, 0.33))
    for j in range(14):
        u = j / 13.0
        B.append((1.20 + 1.05 * u ** 0.85, -0.85 + 1.45 * u, -0.22 + 0.30 * u, 0.37 - 0.04 * u, 0.37 - 0.04 * u, 0.36 - 0.03 * u))
    for j in range(22):                                       # 손목
        B += [(x, -1.6 - 0.055 * j, -0.38, 0.40, 0.4, 0.44) for x in (-0.62, -0.3, 0, 0.3, 0.62)]
    _blob(k, B, KID, voxel=0.055, smooth=8, rough=0.6)


def _coin(k, r=0.62, col=GOLD):
    """가운데 네모 구멍이 뚫린 낡은 동전 (눕힌 판, 원점 = 바닥 가운데, 두께 0.17)."""
    n = 64
    sq = []
    for i in range(n):
        a = TAU * i / n
        c, s = math.cos(a), math.sin(a)
        m = 0.20 * r / (abs(c) ** 6 + abs(s) ** 6) ** (1 / 6.0)
        sq.append((m * c, m * s))
    R = [(1.0, 0.03), (1.0, 0.14), (0.97, 0.17), (0.84, 0.17), (0.80, 0.115)]
    V, Fc = [], []
    for q, z in R:
        V += [(q * r * math.cos(TAU * i / n), q * r * math.sin(TAU * i / n), z) for i in range(n)]
    for q, z in ((1.55, 0.115), (1.45, 0.17), (1.05, 0.17), (1.0, 0.14), (1.0, 0.03), (1.05, 0.0)):
        V += [(x * q, y * q, z) for x, y in sq]
    V += [(0.97 * r * math.cos(TAU * i / n), 0.97 * r * math.sin(TAU * i / n), 0.0) for i in range(n)]
    m = len(V) // n
    for j in range(m):
        a, b = j * n, (j + 1) % m * n
        Fc += [(a + i, a + (i + 1) % n, b + (i + 1) % n, b + i) for i in range(n)]
    ob = _crisp(_mesh(k, V, Fc, col, 0.42), 45)
    _paint(ob, lambda x, y, z: _ramp([(0, "#9a7a3a"), (0.55, col), (1, "#e0b867")], 0.55 + 0.30 * math.sin(3.1 * x + 1.3) * math.sin(2.7 * y + 0.4) + (0.15 if z > 0.15 else -0.10)), rough=0.42)


def kk_c_coins(k):
    """작은 손바닥 위에 낡은 동전 세 닢이 하나씩 톡 놓임 (닿는 때 5, 10, 15, 16 에 멈춤)."""
    def b(q):
        _palm(q)
        _pivot(q, "arm", (0, -2.55, -0.38), lambda w: _sleeve(w, 2.3, CREAM, 1.12, "#7fb6d8"))
        for i, (x, y, z, a, f) in enumerate(((0.62, -0.42, 0.13, 14, 5), (-0.66, -0.28, 0.14, -20, 10), (0.02, 0.62, 0.17, 40, 15))):
            p = _pivot(q, "coin%d" % i, (x, y, z), lambda w: _coin(w), rot=(0, 0, a))
            f0 = f - 4
            K = [(f0, 2.6, 1), (f0 + 1, 2.25, 1), (f0 + 2, 1.55, 1), (f0 + 3, 0.62, 1), (f, 0.0, 1), (f + 1, 0.10 if i < 2 else 0.0, 1), (f + 2, 0.0, 1)]
            if f0 > 1:
                K = [(1, 2.6, 0), (f0 - 1, 2.6, 0)] + K
            _keys(p, "location", [(g, (x, y, z + h)) for g, h, s in K], "LINEAR")
            _keys(p, "scale", [(g, (s,) * 3) for g, h, s in K], "LINEAR")
    _pivot(k, "hand", (0, 0.4, 3.45), b, rot=(52, 0, 180), scale=1.08)


# ================================================================== 빨래
def _tub(k, R=2.75, H=1.55):
    """통통한 나무 빨래통 (널 열여섯, 옅은 띠 둘, 물)."""
    n = 16
    for i in range(n):
        a = TAU * (i + 0.5) / n
        w = 2 * R * math.tan(math.pi / n) * 0.985
        _pivot(k, "st", (0, 0, 0), lambda q: _box_b(q, (w, 0.30, H), (0, R - 0.15, H / 2), (WOOD, WOOD_HI)[i % 2], 0.07), rot=(0, 0, math.degrees(a)))
    for z in (0.42, 1.12):
        k.torus(R + 0.06, 0.10, (0, 0, z), "#d9b071", seg=96, ring=14, rough=0.8)
    _lathe(k, [(0, 0.2), (R - 0.32, 0.2), (R - 0.32, H - 0.36), (0, H - 0.36)], SKY, sides=64, rough=0.15)


def _foam(k, P, seed=0):
    """비누 거품 덩어리."""
    _blob(k, P, WHITE, voxel=0.055, smooth=3, rough=0.6)


def _bubble(k, r):
    k.sphere(r, (0, 0, 0), "#bfe6f6", rough=0.12, emit=0.15)
    a = math.radians(38)
    k.sphere(1.0, (0.42 * r, 0.80 * r, 0.48 * r), WHITE, scale=(0.24 * r, 0.12 * r, 0.20 * r), rough=0.3, emit=0.5)
    k.sphere(1.0, (-0.40 * r, 0.84 * r, -0.30 * r), "#f7d3e4", scale=(0.13 * r, 0.09 * r, 0.13 * r), rough=0.3, emit=0.3)


def _washing(k, skin, sleeve, hs, old=False):
    _tub(k)
    TILT, L, W = 50, 5.0, 3.9

    def board(q):                                             # 판: 길이 y, 면 +z
        for s in (1, -1):
            _box_b(q, (0.42, L + 0.5, 0.42), (s * (W / 2), 0, 0), WOOD_DK, 0.12)
        _box_b(q, (W + 0.42, 0.62, 0.50), (0, -L / 2 - 0.02, 0), WOOD_DK, 0.14)
        _bevel(q.box((W - 0.2, L, 0.20), (0, 0, -0.10), WOOD, bevel=0.0), 0.04)
        for i in range(9):
            y = -L / 2 + 0.62 + i * 0.50
            _stube(q, [(-W / 2 + 0.12, y, 0.02), (0, y, 0.02), (W / 2 - 0.12, y, 0.02)], [0.19] * 3, WOOD_HI, 4, sides=20, rough=0.6)

        def work(w):
            B = []                                            # 주무르는 흰 빨래
            for i in range(13):
                a = -1 + i / 6.0
                B += [(1.42 * a, -0.10 + 0.55 * math.sin(2.6 * a + 0.5) + 0.35 * t, 0.42 + 0.10 * math.cos(5 * a + 3 * t), 0.36, 0.42, 0.30) for t in (-1.0, -0.2, 0.6, 1.4)]
            B += [(0.35 * math.sin(4.0 * u), 0.7 + 1.25 * u, 0.38, 0.72 - 0.2 * u, 0.36, 0.26) for u in [j / 5 for j in range(6)]]
            ob = _cloth(w, B, "#f6f4ee", 0.055, 5)
            for s in (1, -1):
                def h(e, s=s):
                    _back_hand(e, -s, skin)
                    _pivot(e, "arm", (0, -1.42, 0.60), lambda z: (_sleeve(z, 3.1, sleeve, 0.98), old and _patch(z, (0.05 * s, -1.55, 0.80), (90, 0, 8 * s), 0.78, 0.68, "#c9a24c")), rot=(16, 0, 0))
                _pivot(w, "hand", (s * 0.96, -0.42, 0.52), h, rot=(4, 0, 13 * s), scale=hs)
            _foam(w, [(x, y, 0.55, r) for x, y, r in ((1.62, 0.55, 0.30), (1.30, 0.95, 0.34), (0.90, 1.32, 0.26), (-1.55, 0.35, 0.30), (-1.36, 0.85, 0.36), (-0.95, 1.25, 0.30), (0.05, 1.62, 0.32), (0.45, 1.75, 0.24), (-0.40, 1.60, 0.26))])
        p = _pivot(q, "work", (0, -0.55, 0.10), work)
        K = []
        for f in range(1, 50, 2):                             # 위아래로 네 번 비빔
            t = TAU * (f - 1) / 48 * 4
            K.append((f, (0.05 * math.sin(t / 4), -0.45 + 0.50 * math.sin(t), 0.12 + 0.03 * math.cos(t))))
        _keys(p, "location", K, "LINEAR", cyc=True)
    _pivot(k, "board", (0, -0.35, 2.75), board, rot=(-TILT, 0, 0))
    P = []
    for i in range(26):                                       # 통 앞쪽 거품
        a = math.radians(-12 + 204 * i / 25)
        P.append((2.05 * math.cos(a), 1.95 * math.sin(a), 1.22, 0.32 + 0.14 * abs(math.sin(2.7 * i))))
    P += [(x, 1.25 + 0.2 * math.sin(3 * x), 1.24, 0.40) for x in (-1.2, -0.6, 0.0, 0.6, 1.2)]
    _foam(k, P)
    for i, (x, y, r, ph) in enumerate(((2.35, 0.9, 0.34, 0.0), (-2.30, 1.0, 0.42, 0.36), (1.75, 1.9, 0.24, 0.55), (-1.55, 1.9, 0.28, 0.78), (2.55, 0.2, 0.22, 0.28), (-2.6, 0.3, 0.24, 0.12))):
        p = _pivot(k, "bub%d" % i, (x, y, 1.5), lambda q: _bubble(q, r))
        KL, KS = [], []
        for j in range(25):
            u = (j % 24 / 24.0 + ph) % 1.0
            s = _ease(min(1.0, u / 0.16)) * (1.0 if u < 0.90 else 0.0)
            KL.append((1 + 2 * j, (x + 0.16 * math.sin(TAU * u * 1.0 + i), y, 1.35 + 4.4 * u)))
            KS.append((1 + 2 * j, (s,) * 3))
        _keys(p, "location", KL, "LINEAR", cyc=True)
        _keys(p, "scale", KS, "LINEAR", cyc=True)


def kk_c_wash(k):
    """작은 두 손이 빨래판에 빨래를 비비고 비누 방울이 퐁퐁 (48 반복, 크림색 소매 = 바우)."""
    _pivot(k, "all", (0, 0, 0), lambda q: _washing(q, KID, CREAM, 0.90), scale=0.90)


def kk_c_wash_old(k):
    """같은 구도, 쑥색 소매의 어른 손 (48 반복, 허풍)."""
    _pivot(k, "all", (0, 0, 0), lambda q: _washing(q, MAN, SSUK, 1.04, True), scale=0.90)


# ================================================================== 장작 패기
def _halflog(k, s, R, H):
    """세로로 쪼갠 통나무 반쪽 (자른 면이 x = 0, s 쪽으로 둥긂, 원점 = 바닥 가운데)."""
    n = 28
    A = [-math.pi / 2 + math.pi * i / n for i in range(n + 1)]

    def rr(a):
        return R * (1 + 0.025 * math.sin(7 * a))
    O = [(s * rr(a) * math.cos(a), rr(a) * math.sin(a)) for a in A]
    V = [(x * q, y * q, z) for q, z in ((0.96, 0.0), (1.0, 0.06), (1.0, H - 0.08), (0.95, H)) for x, y in O]
    m = n + 1
    Fc = [(j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i) for j in range(3) for i in range(n)]
    _crisp(_mesh(k, V, Fc, WOOD_DK, 0.9), 50)
    # 자른 면과 위아래 면 (밝은 속살)
    for z in (0.0, H):
        q = 0.96 if z == 0 else 0.95
        _mesh(k, [(x * q, y * q, z) for x, y in O], [tuple(range(m))], CUT, 0.8, smooth=False)
    Y0 = [-R, R]
    _mesh(k, [(0, Y0[0] * 0.97, 0.0), (0, Y0[1] * 0.97, 0.0), (0, Y0[1] * 0.97, H), (0, Y0[0] * 0.97, H)], [(0, 1, 2, 3)], CUT, 0.85, smooth=False)
    for r in (0.34, 0.66):                                    # 나이테 (도톰한 반쪽 고리)
        P = [(s * r * R * math.cos(a), r * R * math.sin(a), H + 0.0) for a in A[2:-2:2]]
        _stube(k, P, [0.045] * len(P), "#cf9c5c", 3, sides=10, rough=0.8)


def _axe(k):
    """통통한 도끼 (날 끝 = 원점, 날은 yz 평면, 자루는 -y 로)."""
    def head(q):
        S = []                                                # z 아래 = 날
        for z, w, y0, y1 in ((0.0, 0.03, -0.95, 0.95), (0.35, 0.13, -0.85, 0.85), (0.9, 0.24, -0.62, 0.62), (1.35, 0.30, -0.52, 0.52), (1.9, 0.32, -0.50, 0.50), (2.15, 0.28, -0.46, 0.46)):
            S.append((z, w, y0, y1))
        V, Fc = [], []
        for z, w, a, b in S:
            V += [(-w, a + 0.03, z), (-w, b - 0.03, z), (w, b - 0.03, z), (w, a + 0.03, z)]
        for j in range(len(S) - 1):
            Fc += [(j * 4 + i, j * 4 + (i + 1) % 4, (j + 1) * 4 + (i + 1) % 4, (j + 1) * 4 + i) for i in range(4)]
        Fc += [(0, 1, 2, 3), (20, 21, 22, 23)]
        ob = _bevel(_crisp(_mesh(q, V, Fc, STEEL, 0.35), 35), 0.03)
        _paint(ob, lambda x, y, z: _ramp([(0, "#f1f6fb"), (0.18, "#dfe7ef"), (0.26, "#8d97a6"), (1, "#6f7989")], z / 2.1), rough=0.35)
    head(k)
    _stube(k, [(0, 0.78, 1.62), (0, 0.0, 1.62), (0, -1.6, 1.72), (0, -3.6, 2.0), (0, -5.0, 2.1)], [0.20, 0.21, 0.20, 0.21, 0.25], WOOD_HI, 6, sides=24, rough=0.6)


def kk_c_chop(k):
    """도끼가 내려와 통나무를 쩍 가름 (6 에 맞음, 12 에 반쪽 둘이 벌어져 멈춤). 폭 6, 높이 7."""
    R, H, Z = 1.18, 2.7, 1.45

    def b(q):
        _crisp(_lathe(q, [(0, 0), (2.15, 0), (2.05, 0.12), (1.88, 0.5), (1.85, 1.0), (1.90, 1.36), (1.84, 1.45), (0, 1.45)], WOOD_DK, sides=56, rough=0.9), 40)
        _lathe(q, [(0, 1.38), (1.70, 1.38), (1.70, 1.47), (1.66, 1.50), (0, 1.50)], CUT, sides=56, rough=0.85)
        for r in (0.9, 1.35):
            q.torus(r, 0.05, (0, 0, 1.50), "#cf9c5c", seg=64, ring=10, rough=0.8)
        for s in (1, -1):
            p = _pivot(q, "half", (0, 0, Z + 0.09), lambda w: _halflog(w, s, R, H))
            K = [(f, x, R * math.sin(math.radians(a)), a) for f, x, a in ((1, 0, 0), (6, 0, 0), (7, 0.22, 7), (8, 0.34, 16), (9, 0.42, 23), (10, 0.45, 26), (11, 0.45, 25), (12, 0.45, 24))]
            _keys(p, "location", [(f, (s * x, 0, Z + 0.09 + z)) for f, x, z, a in K], "LINEAR")
            _keys(p, "rotation_euler", [(f, (0, s * a, 0)) for f, x, z, a in K], "LINEAR", deg=True)
        ax = _pivot(q, "axe", (0, 0, 7), _axe)
        T = Z + H + 0.09
        K = [(1, T + 2.55, -58), (2, T + 2.5, -52), (3, T + 2.15, -40), (4, T + 1.5, -24), (5, T + 0.6, -9), (6, T - 0.45, 0), (7, Z + 1.3, 2), (8, Z + 0.35, 0), (9, Z + 0.18, 0), (10, Z + 0.21, 0), (12, Z + 0.21, 0)]
        _keys(ax, "location", [(f, (0, 0, z)) for f, z, a in K], "LINEAR")
        _keys(ax, "rotation_euler", [(f, (a, 0, 0)) for f, z, a in K], "LINEAR", deg=True)
        for i in range(8):                                    # 튀는 나뭇조각
            a = TAU * i / 8 + 0.4
            c = _pivot(q, "chip%d" % i, (0, 0, T), lambda w: _box_b(w, (0.34, 0.20, 0.13), (0, 0, 0), (CUT, WOOD_HI)[i % 2], 0.03), rot=(40 * i, 30 * i, 0))
            D = [(1, 0, 0), (5, 0, 0), (6, 0.15, 1), (8, 0.55, 1), (10, 0.85, 1), (13, 1.15, 0.8), (15, 1.3, 0)]
            _keys(c, "location", [(f, (2.0 * u * math.cos(a), 1.3 * u * math.sin(a) + 0.5 * u, T - 0.4 + (2.6 + 0.8 * (i % 3)) * u * (1.25 - u))) for f, u, s in D], "LINEAR")
            _keys(c, "scale", [(f, (s,) * 3) for f, u, s in D], "LINEAR")
    _pivot(k, "all", (0, 0, 0), b, rot=(0, 0, 24), scale=0.96)


# ================================================================== 우물
def kk_c_well(k):
    """돌우물에서 물이 찰랑이는 두레박이 올라옴 (1 -> 24 뒤 멈춤, 물은 26 까지 잔잔해짐). 폭 6, 높이 7."""
    R = 2.25
    for j in range(3):                                        # 둥근 돌 세 켜
        n = 11
        for i in range(n):
            a = 360.0 * (i + 0.5 * (j % 2)) / n
            w = 2 * R * math.sin(math.pi / n) * 0.97
            c = (STONE, STONE_HI, "#98a0a4", "#b3aea4")[(i * 5 + j * 3) % 4]
            _pivot(k, "rock", (0, 0, 0), lambda q: _bevel3(q, (w, 0.72, 0.60), (0, R, 0.31 + 0.60 * j), c), rot=(0, 0, a))
    _lathe(k, [(0, 0.12), (R - 0.32, 0.12), (R - 0.32, 1.6)], "#232c3d", sides=48, rough=0.95)
    for s in (1, -1):                                         # 기둥과 도르래 대
        _stube(k, [(s * 2.62, -0.35, 0.0), (s * 2.60, -0.35, 3.2), (s * 2.58, -0.35, 6.75)], [0.24, 0.21, 0.22], WOOD_DK, 4, sides=20, rough=0.8)
    _stube(k, [(2.85, -0.35, 6.45), (0, -0.35, 6.52), (-2.85, -0.35, 6.45)], [0.24, 0.26, 0.24], WOOD, 6, sides=20, rough=0.8)
    TOP = 5.95
    _pivot(k, "wheel", (0, -0.02, TOP + 0.05), lambda q: (q.torus(0.38, 0.15, (0, 0, 0), WOOD_HI, seg=48, ring=16, rough=0.6), q.cyl(0.30, 0.16, (0, 0, 0), WOOD_DK, sides=36)), rot=(90, 0, 0))
    y = 0.40

    def bucket(q):
        n = 12
        for i in range(n):
            V = [(-0.262, 0.84, 0), (0.262, 0.84, 0), (0.262, 0.98, 0), (-0.262, 0.98, 0)]
            a = 360.0 * i / n
            _pivot(q, "st", (0, 0, 0), lambda w: _stave(w, 0.95, 1.18, 1.65, n, (WOOD, WOOD_HI)[i % 2]), rot=(0, 0, a))
        _lathe(q, [(0, 0.16), (0.90, 0.16), (0.90, 0.06), (0, 0.06)], WOOD_DK, sides=36, rough=0.8)
        for z, r in ((0.35, 1.02), (1.25, 1.15)):
            q.torus(r, 0.085, (0, 0, z), "#d9b071", seg=64, ring=12, rough=0.8)
        A = [math.pi * i / 14 for i in range(15)]
        _stube(q, [(1.12 * math.cos(a), 0, 1.48 + 1.05 * math.sin(a)) for a in A], [0.085] * 15, "#d9b071", 3, sides=16, rough=0.8)
        wt = _pivot(q, "water", (0, 0, 1.50), lambda w: _wavy(w, 1.02))
        _keys(wt, "rotation_euler", [(f, (4 * math.exp(-f / 22.0) * math.sin(f * 0.75), 6 * math.exp(-f / 20.0) * math.sin(f * 0.62 + 1), 0)) for f in range(1, 27)] + [(28, (0, 0, 0))], "LINEAR", deg=True)
    p = _pivot(k, "bucket", (0, y, 0), bucket)
    Z = [(f, -0.9 + 3.0 * _ease((f - 1) / 23.0) + (0.05 * math.sin(f * 1.05) if f < 23 else 0)) for f in range(1, 25)]
    _keys(p, "location", [(f, (0, y, z)) for f, z in Z], "LINEAR")
    _keys(p, "rotation_euler", [(f, (0, 3.5 * math.exp(-f / 18.0) * math.sin(f * 0.5), 0)) for f in range(1, 27)] + [(28, (0, 0, 0))], "LINEAR", deg=True)
    r = _pivot(k, "rope", (0, y, TOP), lambda q: _stube(q, [(0, 0, 0), (0, 0, -0.5), (0, 0, -1.0)], [0.10] * 3, "#e3c48d", 3, sides=18, rough=0.9))
    _keys(r, "scale", [(f, (1, 1, TOP - (z + 2.50))) for f, z in Z], "LINEAR")
    for i in range(7):                                        # 찰랑 튀는 물방울
        a = TAU * i / 7 + 0.2
        f0 = 12 + (i * 5) % 9
        d = _pivot(k, "drop%d" % i, (0, y, 3), lambda q: _drop(q, 0.15 + 0.03 * (i % 2)))
        D = [(0, 0.0, 0), (1, 0.12, 1), (3, 0.42, 1), (5, 0.72, 1), (7, 0.95, 0.9), (8, 1.05, 0)]
        z0 = dict(Z)[f0] + 1.5
        _keys(d, "location", [(1, (0, y, z0))] + [(f0 + g, ((0.95 + 0.75 * u) * math.cos(a), y + (0.95 + 0.6 * u) * math.sin(a), z0 + 2.3 * u * (0.95 - u))) for g, u, s in D], "LINEAR")
        _keys(d, "scale", [(1, (0,) * 3)] + [(f0 + g, (s,) * 3) for g, u, s in D], "LINEAR")


def _bevel3(k, dim, loc, col):
    """모서리가 아주 둥근 돌."""
    ob = k.box(dim, loc, col, rough=0.9, bevel=0.0)
    md = ob.modifiers.new("bevel", "BEVEL")
    md.width, md.segments, md.limit_method = 0.16, 4, "NONE"
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


def _stave(k, r0, r1, h, n, col):
    """아래가 좁은 통의 널 한 장 (앞 = +y)."""
    a = math.pi / n * 0.985
    V = []
    for z, r in ((0.0, r0), (h, r1)):
        for rr in (r - 0.17, r):
            V += [(rr * math.tan(a) * s, rr, z) for s in (-1, 1)]
    Fc = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    _bevel(_mesh(k, V, Fc, col, 0.7, smooth=False), 0.045)


def _wavy(k, r):
    n, m = 48, 10
    V, Fc = [(0, 0, 0.03)], []
    for j in range(1, m + 1):
        q = j / m
        V += [(r * q * math.cos(TAU * i / n), r * q * math.sin(TAU * i / n), 0.035 * math.cos(7 * q) * (1 - 0.4 * q)) for i in range(n)]
    Fc = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)] + [(1 + (j - 1) * n + i, 1 + j * n + i, 1 + j * n + (i + 1) % n, 1 + (j - 1) * n + (i + 1) % n) for j in range(1, m) for i in range(n)]
    ob = _mesh(k, V, Fc, SKY, 0.12, 0.1)
    _paint(ob, lambda x, y, z: _ramp([(0, "#4fa9d6"), (0.6, SKY), (1, "#c4eaf7")], 0.45 + 9 * z + 0.15 * x), rough=0.12, emit=0.12)


# ================================================================== 국밥
def _gukbap(k, seed):
    _crisp(_lathe(k, [(0, 0.10), (0.75, 0.10), (0.78, 0.0), (0.95, 0.0), (1.0, 0.16), (1.35, 0.55), (1.58, 1.05), (1.64, 1.42), (1.60, 1.50), (1.50, 1.50), (1.44, 1.42), (1.40, 1.12), (0, 1.12)], "#6b4630", sides=72, rough=0.35), 45)
    k.torus(1.57, 0.085, (0, 0, 1.46), "#8d6143", seg=80, ring=14, rough=0.35)
    _lathe(k, [(0, 1.22), (1.41, 1.22), (1.43, 1.16)], "#e8b36a", sides=64, rough=0.25)
    _blob(k, [(0.42 * math.cos(a), 0.40 * math.sin(a) - 0.12, 1.24 + 0.06 * math.cos(3 * a), 0.34) for a in [TAU * i / 9 for i in range(9)]] + [(0, -0.12, 1.42, 0.44)], WHITE, voxel=0.045, smooth=4, rough=0.75)
    for i, (x, y, a) in enumerate(((0.88, 0.45, 20), (0.45, 0.92, 70), (-0.98, 0.30, -30))):
        _pivot(k, "meat", (x, y, 1.30), lambda q: _bevel3(q, (0.62, 0.42, 0.15), (0, 0, 0), ("#a8593c", "#b96a48")[i % 2]), rot=(10, -8, a + 25 * seed))
    for x, y in ((-0.40, 0.88), (0.02, 1.12), (-0.78, 0.78), (0.98, -0.28)):
        _pivot(k, "scal", (x, y, 1.27), lambda q: q.torus(0.125, 0.062, (0, 0, 0), "#6fbf4e", seg=28, ring=12, rough=0.5), rot=(8, 5, 0))


def _spoon(k):
    """놋숟가락 (눕힘, 자루 -y 쪽, 원점 = 머리 가운데)."""
    k.sphere(1.0, (0, 0, 0.08), "#dcae4e", scale=(0.40, 0.52, 0.10), rough=0.3)
    _stube(k, [(0, -0.45, 0.09), (0, -1.2, 0.12), (0, -2.3, 0.10)], [0.10, 0.085, 0.12], "#dcae4e", 6, sides=18, rough=0.3)


def kk_c_bowl(k):
    """김이 모락모락 나는 국밥 두 그릇과 숟가락 둘 (48 반복). 폭 6, 높이 5.6."""
    _bevel(_prism(k, _round_rect(6.0, 4.4, 0.5, 8), 0.40, WOOD, "xy", 0.75, rough=0.55), 0.10)
    _bevel(_prism(k, _round_rect(5.3, 3.7, 0.4, 8), 0.30, WOOD_DK, "xy", 0.42, rough=0.6), 0.06)
    for s in (1, -1):
        for y in (1.45, -1.45):
            _box_b(k, (0.5, 0.5, 0.45), (s * 2.3, y, 0.22), WOOD_DK, 0.10)
    for i, s in enumerate((1, -1)):
        _pivot(k, "bowl", (s * 1.40, -0.35, 0.96), lambda q: _gukbap(q, i), scale=0.84)
        _pivot(k, "spoon", (s * 1.05, 1.55, 0.95), _spoon, rot=(0, 0, s * 90), scale=0.80)
        for j, (dx, ph, h) in enumerate(((0.45, 0.0, 1.9), (-0.40, 0.45, 1.6), (0.02, 0.74, 2.1))):
            _wisp(k, "steam%d%d" % (i, j), s * 1.40 + dx, -0.5, 2.35, h, 0.24, 0.20, WHITE, (ph + 0.22 * i) % 1.0, emit=0.45, rise=0.85)


# ================================================================== 흑호의 편지
def _paw(k, x, z, s, y, col):
    """호랑이 발 도장 (큰 발바닥 하나와 발가락 넷)."""
    O = _closed([(0.0, 0.62), (0.52, 0.42), (0.86, -0.08), (0.80, -0.52), (0.40, -0.60), (0.0, -0.44), (-0.40, -0.60), (-0.80, -0.52), (-0.86, -0.08), (-0.52, 0.42)], 6)
    _puffy(k, [(x + a * s, z + b * s) for a, b in O], (x, z), 0.09, col, 0.7, y=y)
    for a, b, r, t in ((1.02, 0.66, 0.30, -24), (0.40, 1.16, 0.34, -8), (-0.40, 1.16, 0.34, 8), (-1.02, 0.66, 0.30, 24)):
        c, d = math.cos(math.radians(t)), math.sin(math.radians(t))
        E = [(0.80 * r * math.cos(TAU * i / 32), 1.18 * r * math.sin(TAU * i / 32)) for i in range(32)]
        _puffy(k, [(x + s * (a + u * c - v * d), z + s * (b + u * d + v * c)) for u, v in E], (x + a * s, z + b * s), 0.09, col, 0.7, y=y)


def kk_c_letter(k):
    """접힌 편지가 펼쳐짐 (1 -> 10): "허풍! / 내일, / 결투다!" 아래에 먹색 호랑이 발 도장. 폭 5.4, 높이 6.9."""
    W, h, z0 = 5.4, 2.28, 0.04                                # 세 칸 (아래 z0 ~ , 가운데, 위)
    PAPER, BACK = "#f4e4be", "#dcc291"

    def sheet(q, up):
        """접는 선 = 원점, up 이면 위로 뻗음."""
        c = h / 2 if up else -h / 2
        _bevel(_plate(q, W, h - 0.03, 0.10, PAPER, 0, 0, c, 0.06, 0.9), 0.03)
    _bevel(_plate(k, W, h - 0.03, 0.10, PAPER, 0, 0, z0 + 1.5 * h, 0.04, 0.9), 0.03)
    _text(k, "내일,", 0, 0.06, z0 + 1.71 * h, 0.96, INK, 0.05)
    _text(k, "결투다!", 0, 0.06, z0 + 1.26 * h, 0.96, INK, 0.05)

    def top(q):
        sheet(q, True)
        _text(q, "허풍!", 0, 0.06, 0.52 * h, 1.30, RED, 0.05)

    def bot(q):
        sheet(q, False)
        _paw(q, 0, -0.60 * h, 0.80, 0.08, INK)
    for z in (z0 + h, z0 + 2 * h):                            # 접힌 자리의 둥근 심 (어느 각도에서도 틈으로 뒤가 비치지 않음)
        _stube(k, [(-W / 2 + 0.03, 0, z), (0, 0, z), (W / 2 - 0.03, 0, z)], [0.044] * 3, PAPER, 2, sides=20, rough=0.9)
    t = _pivot(k, "top", (0, 0, z0 + 2 * h), top)
    b = _pivot(k, "bot", (0, 0, z0 + h), bot)
    A = [(1, 152, 158), (2, 144, 158), (3, 122, 150), (4, 90, 128), (5, 55, 95), (6, 24, 58), (7, 4, 26), (8, -4, 6), (9, -1, -3), (10, 0, 0), (11, 0, 0)]
    _keys(t, "rotation_euler", [(f, (-a, 0, 0)) for f, a, c in A], "LINEAR", deg=True)
    _keys(b, "rotation_euler", [(f, (-1.09 * c, 0, 0)) for f, a, c in A], "LINEAR", deg=True)


# ================================================================== 신발
def _shoe(k, new=True):
    """코가 살짝 들린 신 한 짝 (원점 = 가운데 바닥, 앞 +y, 길이 3.0, 폭 1.3). new: 남색 새 신(흰 코, 흰 테), 아니면 구멍 난 헌 짚신."""
    def prof(u):
        w = 0.52 + 0.15 * math.sin(math.pi * min(1, max(0, u - 0.12) * 1.05)) ** 1.0
        if u > 0.62:
            w *= math.sqrt(max(0.0, 1 - ((u - 0.62) / 0.3803) ** 2.3)) * 0.98 + 0.02
        if u < 0.12:
            w *= math.sqrt(max(0.0, 1 - ((0.12 - u) / 0.125) ** 2)) * 0.95 + 0.05
        lift = 0.50 * max(0.0, (u - 0.72) / 0.28) ** 2.2
        a = 0.14 + lift * 0.80
        top = 1.12 - 0.10 * math.sin(math.pi * min(1, u / 0.4)) - 0.50 * _ease((u - 0.36) / 0.44) + lift * 0.75
        if u > 0.80:
            top = a + (top - a) * (math.sqrt(max(0.0, 1 - ((u - 0.80) / 0.202) ** 2)) * 0.88 + 0.12)
        if u < 0.06:
            top = a + (top - a) * (0.80 + 0.20 * math.sqrt(max(0, 1 - (1 - u / 0.06) ** 2)))
        return w, a, top
    L, n, m = 3.0, 72, 110
    yc, ry, rx = -0.72, 0.68, 0.40                            # 발 넣는 자리
    hy, hx, hr = 0.86, 0.16, 0.29                             # 헌 신의 구멍

    def Y(u):
        return -L / 2 + L * u

    def surf(x, y):
        w, a, b = prof(min(1, max(0, y / L + 0.5)))
        q = min(1.0, abs(x) / w)
        return (a + b) / 2 + (b - a) / 2 * (1 - q ** 2.4) ** (1 / 2.4)
    V, Fc, dark = [], [], set()
    for j in range(m + 1):
        u = 0.5 - 0.5 * math.cos(math.pi * j / m)
        w, a, b = prof(u)
        for i in range(n):
            t = TAU * i / n
            c, s = math.cos(t), math.sin(t)
            x, z = w * math.copysign(abs(c) ** (2 / 2.4), c), (a + b) / 2 + (b - a) / 2 * math.copysign(abs(s) ** (2 / 2.4), s)
            y = Y(u)
            if not new:
                z += 0.035 * abs(math.sin(math.pi * y / 0.27)) * (1 if s > 0 else 0)
                x *= 1 + 0.035 * abs(math.sin(math.pi * y / 0.27 + 0.6))
            e = ((y - yc) / ry) ** 2 + (x / rx) ** 2
            if s > 0 and e < 1:
                z = max(0.26, z - 0.62 * min(1.0, (1 - e) * 3.0) ** 0.5)
                if e < 0.93:
                    dark.add(len(V))
            if not new and s > 0:
                e = ((y - hy) ** 2 + (x - hx) ** 2) / hr ** 2 * (1 + 0.25 * math.sin(5 * math.atan2(y - hy, x - hx)))
                if e < 1:
                    z = max(0.24 + a - 0.14, z - 0.42 * min(1.0, (1 - e) * 4) ** 0.5)
                    dark.add(len(V))
            V.append((x, y, z))
    for j in range(m):
        Fc += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    Fc += [tuple(range(n)), tuple(range(m * n, (m + 1) * n))]
    ob = _mesh(k, V, Fc, NAVY if new else STRAW, 0.75)
    at = [i in dark for i in range(len(V))]
    it = iter(range(len(V)))
    if new:
        cols = lambda i, x, y, z: _ramp([(0, NAVY_DK), (0.5, NAVY), (1, "#4467ad")], 0.42 + 0.30 * (z - 0.4)) if not at[i] else _ramp([(0, "#10172b"), (1, "#1c2744")], z)
        nose = lambda x, y: y > 0.93 - 0.55 * x * x
    else:
        cols = lambda i, x, y, z: _ramp([(0, STRAW_DK), (0.45, STRAW), (1, STRAW_HI)], 0.30 + 0.65 * abs(math.sin(math.pi * y / 0.27)) + 0.12 * (z - 0.5)) if not at[i] else _ramp([(0, "#3a2612"), (1, "#5a3c1d")], z)
    _paint(ob, lambda x, y, z: (lambda c: _ramp([(0, WHITE), (1, WHITE)], 0.5) if new and nose(x, y) else c)(cols(next(it), x, y, z)), rough=0.8)
    # 밑창과 테
    S, sec = [], 60
    for j in range(sec + 1):
        u = 0.5 - 0.5 * math.cos(math.pi * j / sec)
        w, a, b = prof(u)
        h = 0.12 * min(1.0, 0.25 + 0.75 * math.sin(min(1.0, w / 0.42) * math.pi / 2))   # 코끝과 뒤꿈치에서 얇게 말림
        S.append((Y(u) * 1.02, w + 0.055, a - 0.02 - h, a - 0.02 + h))
    for ye, i, sg in ((S[-1][0], -1, 1), (S[0][0], 0, -1)):    # 앞뒤 끝을 둥글게 마감
        _, w, a, b = S[i]
        c, h = (a + b) / 2, (b - a) / 2
        E = [(ye + sg * 0.05 * math.sin(t), w * (0.10 + 0.90 * math.cos(t)), c - h * (0.10 + 0.90 * math.cos(t)), c + h * (0.10 + 0.90 * math.cos(t))) for t in (0.35, 0.7, 1.0, 1.25, 1.45, 1.57)]
        S = S + E if sg > 0 else E[::-1] + S
    _loft(k, S, "#f4efe3" if new else STRAW_DK, 0.8, p=4.0)
    A = [TAU * i / 40 for i in range(41)]
    rim = [(rx * 1.02 * math.cos(t), yc + ry * 1.02 * math.sin(t)) for t in A]
    P = [(x, y, surf(x, y) + 0.015) for x, y in rim]
    F._loop(k, P[:-1], 0.075 if new else 0.10, WHITE if new else STRAW_HI)
    if new:                                                   # 흰 코의 가장자리 (도톰한 솔기)
        P = []
        for i in range(41):
            q = -1 + i / 20.0
            x = q * 0.60
            for _ in range(8):
                y = 0.93 - 0.55 * x * x
                x = q * prof(y / L + 0.5)[0] * 1.0
            a, b = prof(y / L + 0.5)[1:]
            P.append((x, y, surf(x, y) + 0.004 if abs(q) < 1 else (a + b) / 2))
        P = [(p[0] * 1.01, p[1], a + 0.02) for p in P[:1]] + P + [(p[0] * 1.01, p[1], a + 0.02) for p in P[-1:]]
        _stube(k, P, [0.055] * len(P), WHITE, 2, sides=14, rough=0.75)
    if not new:                                               # 구멍 둘레에 삐죽 나온 지푸라기와 헤진 끝
        for i in range(9):
            a = TAU * i / 9 + 0.3
            x, y = hx + 0.27 * math.cos(a), hy + 0.27 * math.sin(a)
            z = surf(x, y)
            l = 0.24 + 0.10 * (i % 3)
            _stube(k, [(x, y, z - 0.03), (x + 0.4 * l * math.cos(a + 0.4), y + 0.4 * l * math.sin(a + 0.4), z + 0.5 * l), (x + l * math.cos(a + 0.7), y + l * math.sin(a + 0.7), z + 0.75 * l)], [0.055, 0.05, 0.03], (STRAW_HI, STRAW)[i % 2], 4, sides=10, rough=0.9)
        for s, y in ((1, -0.2), (-1, 0.15), (1, 0.45), (-1, -0.75)):
            w, a, b = prof(y / L + 0.5)
            _stube(k, [(s * w * 0.95, y, 0.45), (s * (w + 0.16), y + 0.06, 0.62), (s * (w + 0.30), y + 0.15, 0.56)], [0.05, 0.045, 0.028], STRAW_HI, 4, sides=10, rough=0.9)


def _stonestep(k, W=6.0, D=3.9, H=1.0):
    _bevel3(k, (W, D, H), (0, 0, H / 2), STONE).modifiers[0].width = 0.24
    for x, y, r in ((-1.9, D / 2 - 0.05, 0.42), (2.2, D / 2 - 0.06, 0.34)):   # 이끼
        _blob(k, [(x + 0.35 * i, y, 0.20 + 0.06 * math.cos(2 * i), r * 0.8, 0.16, r * (0.7 - 0.12 * abs(i))) for i in (-1, 0, 1)], "#86a35c", voxel=0.05, smooth=4)


def kk_c_shoes(k):
    """댓돌 위 새 남색 신발 한 켤레와 세워 둔 쪽지 "사부님. / 내일 꼭, / 이기세요. / 바우" (움직임 없음). 폭 6, 높이 7."""
    _stonestep(k)
    for s in (1, -1):
        _pivot(k, "shoe", (s * 0.98, 0.42, 1.0), lambda q: _shoe(q), rot=(0, 0, -s * 7), scale=1.02)

    def note(q):
        _bevel(_plate(q, 4.7, 5.4, 0.10, "#fff6dc", 0, 0, 2.70, 0.10, 0.9), 0.03)
        for t, z, s, c in (("사부님.", 4.65, 0.88, INK), ("내일 꼭,", 3.62, 0.88, INK), ("이기세요.", 2.59, 0.88, INK), ("바우", 1.62, 0.70, "#3d8fc4")):
            _text(q, t, 0.0 if s > 0.8 else -1.35, 0.06, z, s, c, 0.05)
    _pivot(k, "note", (0, -1.42, 1.03), note, rot=(7, 0, 0))
    _bevel3(k, (1.1, 0.42, 0.9), (0, -1.86, 1.42), STONE_DK)


def kk_c_oldshoe(k):
    """구멍 난 헌 짚신(화면 왼쪽)과 새 신발(오른쪽)이 나란히 (움직임 없음). 폭 6, 높이 3.2."""
    _stonestep(k, 6.0, 4.6, 0.8)
    _pivot(k, "old", (1.38, 0.1, 0.8), lambda q: _shoe(q, False), rot=(0, 0, -16), scale=1.28)
    _pivot(k, "new", (-1.38, 0.1, 0.8), lambda q: _shoe(q), rot=(0, 0, 16), scale=1.28)


# ================================================================== 덜덜 떨리는 다리
def _robe(k, z0, z1):
    """쑥색 도포 자락 (주름이 넉넉하고 아랫단이 말림, 앞에 덧댄 조각)."""
    n, nz, V, Fc = 144, 22, [], []

    def rr(t, u):
        return (2.15 - 0.42 * u) * (1 + 0.075 * (1 - u) ** 1.1 * math.cos(9 * t) + 0.035 * (1 - u) * math.cos(5 * t + 1))
    for j in range(nz + 1):
        u = j / nz
        V += [(rr(TAU * i / n, u) * math.cos(TAU * i / n), 0.74 * rr(TAU * i / n, u) * math.sin(TAU * i / n), z0 + (z1 - z0) * u) for i in range(n)]
    V += [(0.86 * rr(TAU * i / n, 0) * math.cos(TAU * i / n), 0.64 * rr(TAU * i / n, 0) * math.sin(TAU * i / n), z0 + 0.35) for i in range(n)]
    V += [(0, 0, z1), (0, 0, z0 + 0.6)]
    for j in range(nz):
        Fc += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    L = (nz + 1) * n
    for i in range(n):
        a = (i + 1) % n
        Fc += [(nz * n + i, nz * n + a, L + n), (a, i, L + i, L + a), (L + a, L + i, L + n + 1)]
    ob = _crisp(_mesh(k, V, Fc, SSUK, 0.92), 70)
    _paint(ob, lambda x, y, z: _ramp([(0, SSUK_DK), (0.5, SSUK), (1, "#98ad82")], 0.5 + 2.0 * (math.hypot(x, y / 0.74) / (2.15 - 0.42 * min(1, max(0, (z - z0) / (z1 - z0)))) - 1) + 0.12 * (z - z0) / (z1 - z0)), rough=0.92)
    F._loop(k, [(rr(TAU * i / n, 0) * math.cos(TAU * i / n), 0.74 * rr(TAU * i / n, 0) * math.sin(TAU * i / n), z0 + 0.03) for i in range(n)], 0.12, SSUK_DK)
    t, u = math.radians(62), 0.42
    r = rr(t, u)
    _patch(k, (r * math.cos(t), 0.74 * r * math.sin(t) + 0.075, z0 + (z1 - z0) * u), (6, 6, -22), 0.95, 0.85, "#c9a24c")


def kk_c_legs(k):
    """쑥색 도포 자락과 새 남색 신발, 두 다리가 덜덜 떨림 (48 반복, 여섯 프레임에 한 번씩), 발치에 작은 흙먼지. 폭 6, 높이 7."""
    r = _pivot(k, "robe", (0, 0, 0), lambda q: _robe(q, 3.35, 7.0))
    K = [(f, (0.035 * math.sin(TAU * (f - 1) / 6 + 0.5), 0, 0)) for f in range(1, 50)]
    _keys(r, "location", K, "LINEAR", cyc=True)
    for s in (1, -1):
        def leg(q):
            _stube(q, [(0, 0, 0.95), (0, -0.02, 1.25), (0, 0, 1.9), (0, 0.02, 2.9), (0, 0, 4.2)], [0.40, 0.44, 0.66, 0.76, 0.74], "#efe6d0", 8, sides=40, rough=0.92)
            _lathe(q, [(0.36, 1.06), (0.50, 1.08), (0.53, 1.18), (0.52, 1.36), (0.40, 1.42)], "#d9b04e", sides=44, rough=0.85)
        ph = 0 if s > 0 else math.pi * 0.9
        p = _pivot(k, "leg", (s * 0.98, -0.10, 0), leg)
        _keys(p, "location", [(f, (s * 0.98 + 0.085 * math.sin(TAU * (f - 1) / 6 + ph), -0.10, 0.03 + 0.03 * math.sin(TAU * (f - 1) / 6 + ph + 1))) for f in range(1, 50)], "LINEAR", cyc=True)
        _keys(p, "rotation_euler", [(f, (0, 3.2 * math.sin(TAU * (f - 1) / 6 + ph), 0)) for f in range(1, 50)], "LINEAR", cyc=True, deg=True)
        q = _pivot(k, "shoe", (s * 1.02, 0.62, 0), lambda w: _shoe(w), rot=(0, 0, -s * 13), scale=1.12)
        _keys(q, "location", [(f, (s * 1.02 + 0.075 * math.sin(TAU * (f - 1) / 6 + ph), 0.62, 0.015 + 0.015 * math.sin(TAU * (f - 1) / 6 + ph + 1))) for f in range(1, 50)], "LINEAR", cyc=True)
        for j, (x, y, sc, u0) in enumerate(((2.15, 0.7, 0.58, 0.0), (1.95, 1.9, 0.46, 0.5), (2.35, -0.3, 0.44, 0.25))):
            d = _pivot(k, "dust%d%d" % (s, j), (s * x, y, 0.2), lambda w: _blob(w, [(0, 0, 0, 0.62), (0.52, 0, -0.10, 0.46), (-0.50, 0.05, -0.12, 0.44), (0.12, 0.05, 0.36, 0.40)], "#e6cda2", voxel=0.06, smooth=9, rough=0.95))
            KL, KS = [], []
            for g in range(25):
                u = (g % 24 / 12.0 + u0 + (0.12 if s < 0 else 0)) % 1.0
                z = sc * math.sin(math.pi * min(1.0, u * 1.08)) ** 0.7 if u < 0.92 else 0.0
                KL.append((1 + 2 * g, (s * (x + 0.45 * u), y, 0.18 + 0.35 * u)))
                KS.append((1 + 2 * g, (max(0, z),) * 3))
            _keys(d, "location", KL, "LINEAR", cyc=True)
            _keys(d, "scale", KS, "LINEAR", cyc=True)


# ================================================================== 주먹 막기
def _fist(k):
    """호랑 대왕의 큰 맨주먹 (-x 를 향함, 손등이 위, 원점 = 주먹 앞면 가운데)."""
    B = []
    for i in range(4):                                        # 접은 손가락 넷 (위에서 아래로, 앞면은 -x)
        z = 1.08 - 0.72 * i
        r = (0.56, 0.60, 0.57, 0.50)[i]
        for j in range(9):
            B.append((0.55 + 0.02 * i, -0.75 + 0.19 * j, z, 0.56, 0.42, r * 0.80))
        for j in range(7):
            B.append((0.60 + 0.20 * j, 0.95 - 0.02 * j, z, 0.42, 0.42, r * 0.76))
    B += [(1.35 + 0.25 * i, y, z, 0.6, 0.55, 0.75) for i in range(5) for y in (-0.55, 0.0, 0.42) for z in (-0.65, 0.05, 0.70)]
    for j in range(9):                                        # 엄지: 앞쪽에서 손가락을 감쌈
        u = j / 8.0
        B.append((1.95 - 1.15 * u, 1.18 + 0.20 * math.sin(math.pi * u), 0.10 + 0.72 * u - 0.25 * u * u, 0.42, 0.36, 0.40))
    ob = _blob(k, B, "#d79a70", voxel=0.07, smooth=5, rough=0.55)
    _paint(ob, lambda x, y, z: _ramp([(0, "#b87a54"), (0.5, "#d79a70"), (1, "#e4ae88")], 0.42 + 0.14 * z + 0.14 * y), rough=0.55)

    def arm(q):
        _lathe(q, [(0, 0), (1.10, 0.0), (1.28, 0.06), (1.32, 0.35), (1.28, 0.62), (1.10, 0.68), (0, 0.68)], "#4c495c", sides=56, rough=0.7)
        _lathe(q, [(0, 0.6), (1.18, 0.6), (1.38, 0.75), (1.50, 1.6), (1.62, 4.2), (0, 4.2)], "#35313f", sides=56, rough=0.9)
    _pivot(k, "arm", (2.45, 0.0, 0.0), arm, rot=(0, 90, 0))


def _stop_hand(k):
    """활짝 편 작은 맨손 (손바닥 +x, 손끝 위, 원점 = 손바닥 가운데)."""
    B = []
    for j in range(9):
        z = -0.72 + 1.30 * j / 8
        w = 0.50 + 0.10 * _ease(j / 5.0)
        B += [(-0.32, (-1 + 2 * i / 6) * w, z, 0.27, 0.24, 0.26) for i in range(7)]
    for y, L, a in ((0.58, 0.72, 11), (0.20, 0.95, 3.5), (-0.20, 0.90, -3.5), (-0.57, 0.66, -11)):
        for j in range(13):
            u = j / 12.0
            B.append((-0.32 + 0.20 * u * u, y + math.sin(math.radians(a)) * L * u, 0.62 + L * u, 0.215, 0.205, 0.215))
    for j in range(11):
        u = j / 10.0
        B.append((-0.26 + 0.12 * u, 0.58 + 0.62 * u ** 0.9, -0.42 + 0.62 * u, 0.235, 0.235, 0.235))
    B += [(-0.36 - 0.06 * j, 0, -0.62 - 0.012 * j, 0.30, 0.42, 0.40) for j in range(25)]
    _blob(k, B, KID, voxel=0.04, smooth=7, rough=0.6)
    _pivot(k, "arm", (-1.45, 0, -0.80), lambda q: _sleeve(q, 5.2, CREAM, 0.80, "#7fb6d8", 1.15), rot=(0, 0, -90))


def kk_c_block(k):
    """먹색 큰 주먹을 작은 맨손 하나가 딱 막음 (5 에 부딪힘, 8 부터 버팀). 주먹은 화면 왼쪽에서 옴. 폭 7(소매 끝까지), 높이 6."""
    f = _pivot(k, "fist", (0, 0, 3.4), _fist, scale=1.12)
    K = [(1, 3.4), (2, 2.7), (3, 1.75), (4, 0.65), (5, -0.42), (6, -0.62), (7, -0.50), (8, -0.45), (9, -0.45)]
    _keys(f, "location", [(g, (x, 0, 3.45)) for g, x in K], "LINEAR")
    h = _pivot(k, "hand", (0, 0, 3.4), _stop_hand, scale=1.05)
    H = [(1, -0.40), (4, -0.40), (5, -0.45), (6, -0.66), (7, -0.54), (8, -0.49), (9, -0.49)]
    _keys(h, "location", [(g, (x, 0.1, 3.40)) for g, x in H], "LINEAR")
    for i in range(9):                                        # 부딪힌 자리에서 퍼지는 통통한 빛살
        a = math.radians(90 + 360.0 * i / 9 + 6)
        c, s = math.cos(a), math.sin(a)
        l = 1.0 if i % 2 else 1.35
        p = _pivot(k, "ray%d" % i, (-0.45, -1.35, 3.45), lambda q: _puffy(q, _closed([(0, 0.0), (0.20, 0.45), (0.27, 0.95), (0.0, l + 0.35), (-0.27, 0.95), (-0.20, 0.45)], 6), (0, 0.8), 0.14, ("#ffd666", "#fff1c4")[i % 2], 0.6, 0.45), rot=(0, math.degrees(math.pi / 2 - a), 0))
        D = [(1, 0, 0), (4, 0, 0), (5, 1.2, 0.55), (6, 1.75, 1.0), (7, 2.0, 1.08), (8, 2.08, 1.0), (10, 2.1, 1.0)]
        _keys(p, "location", [(g, (-0.45 + r * c, -1.35, 3.45 + r * s)) for g, r, z in D], "LINEAR")
        _keys(p, "scale", [(g, (z,) * 3) for g, r, z in D], "LINEAR")


# ================================================================== 눈물
def kk_c_tears(k):
    """쑥색 무릎 위 두 손등에 굵은 눈물이 톡톡 (닿는 때 8, 16, 24. 30 에 멈춤). 폭 6, 높이 7."""
    _blob(k, [(s * 1.35, -1.6 + 0.42 * j, 0.55, 1.42, 0.9, 0.82) for s in (1, -1) for j in range(9)], SSUK, voxel=0.11, smooth=8, rough=0.95)
    for s in (1, -1):
        def h(q, s=s):
            _pivot(q, "h", (0, 0.1, 0), lambda w: _back_hand(w, -s, MAN))
            _pivot(q, "sl", (0, -1.40, 0.62), lambda w: _sleeve(w, 1.9, SSUK, 1.02, "#c9a24c"))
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


# ================================================================== 커지는 소문
def _master(k, s, y, col, x0=0.0, z0=0.0):
    """허리에 두 손을 얹은 사부 그림자 (원점 = 발밑 가운데, 높이 2 s): 상투, 수염, 넓은 소매와 자락."""
    # 한 줄로 이은 외곽선 (오른쪽 반 -> 거울): 상투, 둥근 머리, 허리에 얹은 넓은 소매, 자락, 두 발
    R = [(0.0, 2.10), (0.10, 2.07), (0.14, 1.98), (0.08, 1.88), (0.09, 1.85), (0.26, 1.78), (0.35, 1.60), (0.31, 1.42), (0.17, 1.31), (0.17, 1.25), (0.42, 1.18), (0.78, 0.92), (0.92, 0.72), (0.80, 0.52), (0.60, 0.50), (0.40, 0.62), (0.44, 0.40), (0.54, 0.14), (0.44, 0.12), (0.46, 0.0), (0.14, 0.0), (0.12, 0.12), (0.0, 0.13)]
    O = R + [(-a, b) for a, b in R[::-1][1:-1]]
    O = _curve(O + [O[0]], 5)[:-1]
    n = len(O)
    BEARD = [(-0.17, 1.42), (0.0, 1.46), (0.17, 1.42), (0.11, 1.18), (0.0, 1.0), (-0.11, 1.18)]
    _puffy(k, _closed([(x0 + a * s, z0 + b * s) for a, b in BEARD], 5), (x0, z0 + 1.28 * s), 0.05, "#dce8cd", 0.8, y=y + 0.10)
    _box_b(k, (0.70 * s, 0.07, 0.13 * s), (x0, y + 0.10, z0 + 0.66 * s), "#d9ab3e", 0.02)
    V = [(x0 + a * s, y + h, z0 + b * s) for h in (0.07, -0.07) for a, b in O]
    Fc = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n)), tuple(range(n, 2 * n))[::-1]]
    ob = _mesh(k, V, Fc, col, 0.8, smooth=False)
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()


def _balloon(k, w, h, tail, inner):
    """크림색 말풍선 (원점 = 가운데, 폭 w, 높이 h). tail = 꼬리 끝 (x, z)."""
    def out(g):
        return [((w / 2 + g) * math.copysign(abs(math.cos(TAU * i / 72)) ** 0.72, math.cos(TAU * i / 72)), (h / 2 + g) * math.copysign(abs(math.sin(TAU * i / 72)) ** 0.72, math.sin(TAU * i / 72))) for i in range(72)]
    a = math.atan2(tail[1], tail[0])
    c, s = math.cos(a), math.sin(a)
    q = 0.26 * h
    b0 = (0.30 * w * c * 1.2, 0.30 * h * s * 1.2)
    for g, y, T, col in ((0.12, -0.16, 0.14, "#4a3a5e"), (0.0, 0.0, 0.16, CREAM)):
        _puffy(k, out(g), (0, 0), T, col, 0.7, y=y, sq=0.35)
        t = (tail[0] + g * 1.4 * c, tail[1] + g * 1.4 * s)
        O = [t, (b0[0] - s * (q / 2 + g), b0[1] + c * (q / 2 + g)), (b0[0] * 0.6, b0[1] * 0.6), (b0[0] + s * (q / 2 + g), b0[1] - c * (q / 2 + g))]
        O = [(O[i][0] + (O[(i + 1) % 4][0] - O[i][0]) * j / 8, O[i][1] + (O[(i + 1) % 4][1] - O[i][1]) * j / 8) for i in range(4) for j in range(8)]
        _puffy(k, O, (b0[0], b0[1]), T * 0.72, col, 0.7, y=y, sq=0.35)
    inner(k)


def kk_c_rumor(k):
    """커지는 소문: 말풍선 셋이 작은 사부(2), 큰 사부(14), 산만 한 사부(27) 차례로 톡톡 나타남 (40 에 멈춤). 폭 6, 높이 7."""
    G_, HILL, HILL2 = "#55704a", "#9cc48a", "#c3dcae"

    def one(q):
        _master(q, 0.40, 0.24, G_, 0, -0.42)

    def two(q):
        _master(q, 0.80, 0.24, G_, 0, -0.80)
        for x in (1.0, -1.0):                               # 옆에 선 작은 사람 둘
            q.sphere(0.15, (x, 0.24, -0.27), "#f0c39c", scale=(1, 0.5, 1), rough=0.7)
            _puffy(q, _closed([(x + a, -0.72 + b) for a, b in ((0, 0.34), (0.14, 0.28), (0.18, 0.04), (0.14, 0), (-0.14, 0), (-0.18, 0.04), (-0.14, 0.28))], 5), (x, -0.56), 0.07, "#d98b4a", 0.8, y=0.24)

    def three(q):
        _master(q, 1.20, 0.26, G_, 0, -1.16)
        for x, r, c, y in ((1.34, 0.74, HILL, 0.36), (-1.34, 0.80, HILL, 0.36), (0.66, 0.46, HILL2, 0.46), (-0.72, 0.50, HILL2, 0.46)):
            O = _closed([(x - r * 0.98, -1.16), (x - r * 0.55, -1.16 + 0.55 * r), (x, -1.16 + 1.12 * r), (x + r * 0.55, -1.16 + 0.55 * r), (x + r * 0.98, -1.16), (x, -1.20)], 6)
            _puffy(q, O, (x, -1.16 + 0.38 * r), 0.06, c, 0.85, y=y)
        for x, z in ((1.35, 0.72), (-1.42, 0.55)):            # 가슴 높이의 구름
            _blob(q, [(x + a, 0.22, z + b, r, 0.10, r) for a, b, r in ((0, 0.05, 0.22), (0.26, -0.03, 0.17), (-0.26, -0.03, 0.17))], "#bcd9ea", voxel=0.035, smooth=3)
    for i, (x, z, w, h, tail, fn, f0) in enumerate(((1.95, 1.35, 1.75, 1.55, (0.55, -1.20), one, 2), (-1.15, 2.42, 2.75, 2.25, (-0.95, -1.75), two, 14), (0.0, 5.28, 5.3, 3.15, (1.55, -2.35), three, 27))):
        p = _pivot(k, "say%d" % i, (x, 0.0 - 0.25 * (i == 2), z), lambda q: _balloon(q, w, h, tail, fn))
        K = [(f0 - 1, 0.0), (f0, 0.45), (f0 + 1, 0.92), (f0 + 2, 1.12), (f0 + 3, 1.08), (f0 + 5, 0.97), (f0 + 7, 1.0)]
        if f0 > 2:
            K = [(1, 0.0)] + K
        _keys(p, "scale", [(f, (s,) * 3) for f, s in K], "LINEAR")
        _keys(p, "rotation_euler", [(1, (0, 0, 0)), (f0, (0, 7, 0)), (f0 + 3, (0, -4, 0)), (f0 + 6, (0, 1.5, 0)), (f0 + 9, (0, 0, 0))], "LINEAR", deg=True)


# ------------------------------------------------------------------ 목록
NAMES = ("kk_c_coins kk_c_wash kk_c_wash_old kk_c_chop kk_c_well kk_c_bowl kk_c_letter kk_c_shoes kk_c_oldshoe kk_c_legs kk_c_block kk_c_tears kk_c_rumor").split()
_NS_PART = ("steam", "bub", "drop", "ray", "dust", "bit", "tear")   # 김·방울·빛살은 그림자를 안 만듦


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
SIZES = {
    "kk_c_coins": dict(size=(5.0, 4.6, 7.0)), "kk_c_wash": dict(size=(6.0, 6.2, 7.0)), "kk_c_wash_old": dict(size=(6.0, 6.2, 7.0)),
    "kk_c_chop": dict(size=(5.6, 5.0, 7.0)), "kk_c_well": dict(size=(5.9, 5.3, 6.8)), "kk_c_bowl": dict(size=(6.0, 4.4, 5.6)),
    "kk_c_letter": dict(size=(5.4, 0.3, 6.9)), "kk_c_shoes": dict(size=(6.0, 4.0, 6.4)), "kk_c_oldshoe": dict(size=(6.0, 4.6, 2.6)),
    "kk_c_legs": dict(size=(6.0, 5.0, 7.0)), "kk_c_block": dict(size=(6.0, 3.6, 6.4)), "kk_c_tears": dict(size=(6.0, 5.0, 7.0)), "kk_c_rumor": dict(size=(6.0, 0.9, 7.0)),
}

# -*- coding: utf-8 -*-
"""37편 "측정기가 고장 난 줄 알았다" 소품: 촛불, 불기둥, 구름, 종, 마법 효과. 전부 직접 모델링 (2026-12, 상업용 OK).
완전 오리지널: 실제 상표나 유명 작품의 소품을 닮지 않은 창작 소품. 글자는 검은고딕(OFL).

fk_props.py 와 같은 방식: kingdom_props 끝에서 BUILDERS / SIZES 에 합쳐 proplib 에서 쓴다 (zr_props_install.py).
바닥 z = 0, 앞 = +y (카메라 쪽), 캐릭터 키 약 5. 앞에서 보면 +x 가 화면 왼쪽.
키프레임은 장면 첫 프레임 = 1 기준. 늦추려면 props 의 delay 또는 shift_keys(root, n).

반짝임(z-fighting) 방지: 같은 방향 면은 0.04 이상 띄움. 반투명 재질·가는 선 없음. 사라짐은 크기 0.
"""
import math
import os
import random

import numpy as np

import dr_props as D
import game_props as G
import gp_props as P
import tw_props as T
import yg_props as Y

_tube, _plate, _prism, _round_rect, _lathe, _mesh = G._tube, G._plate, G._prism, G._round_rect, G._lathe, G._mesh
_keys, _pivot = T._keys, T._pivot
_cyc, _sin = D._cyc, D._sin
_ease, _sheet, _frame, _spark_shape = P._ease, P._sheet, P._frame, P._spark_shape
_curve, _stube, _ring, _blob, _crisp, _bevel = Y._curve, Y._stube, Y._ring, Y._blob, Y._crisp, Y._bevel
_rgb, _ramp, _paint, _polar, _leaf3, _twinkle = Y._rgb, Y._ramp, Y._paint, Y._polar, Y._leaf3, Y._twinkle
shift_keys = T.shift_keys
TAU = 2 * math.pi

# ------------------------------------------------------------------ 색
WHITE, CREAM = "#f6f7fb", "#fff3dc"
YEL, YEL_DK, NAVY, LIME, LIME_DK, WARN, WARN_DK = "#ffd23f", "#f2b32a", "#26306b", "#b6ff3c", "#7fcf1f", "#ff3b4e", "#b81f35"
LIME_L, WARN_L = "#92ea22", "#ee2338"                                                     # 스스로 빛나는 부품용 (빛을 더하면 라임·빨강으로 보임)
BLACK, SCREEN, GREY, GREY_DK, GREY_LT = "#15171f", "#10131c", "#aab2c2", "#6c7488", "#d6dce8"
CYAN, PINK, PURPLE, GOLD, GOLD_DK = "#35d6e6", "#ff5fb0", "#7a5cff", "#ffc93c", "#d9962a"
SMOKE = ("#eef0f2", "#dcdfe4", "#cbd0d8")


# ------------------------------------------------------------------ 도우미
def _ribbon(k, pts, w, color, y, th=0.08, closed=False, seed=1, wob=0.12, rough=0.9, taper=True):
    """정면을 보는 납작한 굵은 선 (크레파스 획). pts = [(x, z)], y = 뒷면 자리, 앞면 = y + th."""
    r = random.Random(seed)
    n = len(pts)
    V = []
    for i, (x, z) in enumerate(pts):
        a = pts[(i - 1) % n] if closed or i else pts[0]
        b = pts[(i + 1) % n] if closed or i < n - 1 else pts[-1]
        dx, dz = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dz) or 1.0
        q = w / 2 * (1 + r.uniform(-wob, wob))
        if not closed and taper:
            q *= 0.35 + 0.65 * _ease(min(1.0, min(i, n - 1 - i) / 2.0))
        nx, nz = -dz / L * q, dx / L * q
        V += [(x + nx, y, z + nz), (x - nx, y, z - nz), (x - nx, y + th, z - nz), (x + nx, y + th, z + nz)]
    F = []
    for i in range(n if closed else n - 1):
        a, b = 4 * i, 4 * ((i + 1) % n)
        F += [(a + j, a + (j + 1) % 4, b + (j + 1) % 4, b + j) for j in range(4)]
    if not closed:
        F += [(0, 1, 2, 3), (4 * n - 4, 4 * n - 3, 4 * n - 2, 4 * n - 1)]
    return _mesh(k, V, F, color, rough, 0.0, smooth=False)


def _oval(cx, cz, rx, rz, n=40, wob=0.0, seed=1, rot=0.0):
    r = random.Random(seed)
    p = [r.uniform(0, TAU) for _ in range(3)]
    O = []
    c_, s_ = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    for i in range(n):
        a = TAU * i / n
        q = 1 + wob * (math.sin(3 * a + p[0]) + 0.7 * math.sin(5 * a + p[1]) + 0.5 * math.sin(7 * a + p[2]))
        x, z = rx * q * math.cos(a), rz * q * math.sin(a)
        O.append((cx + x * c_ - z * s_, cz + x * s_ + z * c_))
    return O


def _mixhex(a, b, t):
    A, B = [int(a[i:i + 2], 16) for i in (1, 3, 5)], [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(round(x + (y - x) * t) for x, y in zip(A, B))


def _puff(k, R, col, seed=1, n=6, vox=0.13, emit=0.05):
    r = random.Random(seed)
    b = [(0, 0, 0, R)]
    for j in range(n):
        e = TAU * j / n + r.uniform(-0.3, 0.3)
        b.append((0.62 * R * math.cos(e), 0.5 * R * r.uniform(-1, 1), 0.62 * R * math.sin(e), R * r.uniform(0.5, 0.66)))
    return _blob(k, b, col, voxel=max(0.025, vox * R), smooth=4, rough=1.0, emit=emit)


def _drop3(k, r, col="#7cc9f0"):
    """굵은 물방울 (가운데 원점, 길이 약 2.9 r)."""
    n = 22
    P_ = [(1.32 * r * math.sin(math.pi * i / n) * math.sin(math.pi * i / n / 2) ** 1.3, r * (0.5 + 1.45 * math.cos(math.pi * i / n))) for i in range(n + 1)]
    return _lathe(k, [(0.0 if i in (0, n) else q, z) for i, (q, z) in enumerate(P_)][::-1], col, sides=32, rough=0.12)


def _nojump(S, U):
    """되돌아가는 순간(U 가 줄어드는 칸)의 양 끝 크기를 0 으로: 모션 블러에 세로 줄이 남지 않게. S[0] 과 S[-1] 은 같은 순간."""
    n = len(S) - 1
    for j in range(n):
        if U[j + 1] < U[j]:
            for q in (j, j + 1):
                for z in ((0, n) if q in (0, n) else (q,)):
                    S[z] = (S[z][0], (0.0, 0.0, 0.0))
    return S


def _puffs(k, name, spots, P0, path, cols, R, gate=(0.25, 0.4), vary=0.3):
    """불투명한 덩이가 path(i, q) 를 따라가며 커졌다 작아져 사라짐 (P0 반복). q = 0..1"""
    for i, ph in enumerate(spots):
        p = _pivot(k, "%s_%d" % (name, i), (0, 0, 0), lambda kk: _puff(kk, R * (1 - vary / 2 + vary * ((i * 0.618) % 1)), cols[i % len(cols)], i + 1))
        n, L, S, U = 24, [], [], []
        for j in range(n + 1):
            q = ((j % n) / n + ph) % 1.0
            U.append(q)
            L.append((1 + j * P0 / n, path(i, q)))
            s = _ease(min(1.0, q / gate[0], (1 - q) / gate[1])) * (0.65 + 0.6 * q)
            S.append((1 + j * P0 / n, (s if s >= 0.12 else 0.0,) * 3))
        _keys(p, "location", L, "LINEAR", cyc=True)
        _keys(p, "scale", _nojump(S, U), "LINEAR", cyc=True)


def _flake(k, R, col="#ffffff", emit=0.12):
    """도톰한 여섯 갈래 눈송이 (정면, 양면)."""
    O = []
    for i in range(72):
        a = TAU * i / 72
        q = R * (0.62 + 0.38 * math.cos(6 * a)) if True else R
        O.append((q * math.cos(a), q * math.sin(a)))
    ob = _bevel(_prism(k, O, 0.34 * R, col, "xz", 0.0, rough=0.7, emit=emit), 0.08 * R)
    return ob


CORAL, SKY, ROSE, ROSE_LT, BRASS, BRASS_DK, WAX, WAX_DK, NAVY_N = "#ff8a75", "#8ccff0", "#e0436a", "#ff9db5", "#dba643", "#a8752a", "#fff0d2", "#f1d5a2", "#1e2a52"
HOT = ((0.0, "#fff1b8"), (0.30, "#ffdc6a"), (0.62, "#ffb52e"), (1.0, "#ff8a22"))
CLOUD, CLOUD_SH = "#ffffff", "#c9dcef"


# ================================================================== 불꽃: 이음매 없는 한 덩이, 흔들림은 모양 열쇠 둘이 도는 물결
def _wave(ob, disp, loops=2, P0=48, amp=1.0):
    """disp(x, y, z) -> (A, B) 두 변위. 값이 cos, sin 으로 돌아 위로 흐르는 물결이 됨 (P0 반복)."""
    ob.shape_key_add(name="Basis")
    vs = [tuple(v.co) for v in ob.data.vertices]
    D_ = [disp(*v) for v in vs]
    for j, nm in enumerate(("A", "B")):
        kb = ob.shape_key_add(name=nm)
        kb.slider_min, kb.slider_max = -1.0, 1.0
        for i, v in enumerate(vs):
            kb.data[i].co = tuple(a + b for a, b in zip(v, D_[i][j]))
        for f in range(1, P0 + 2):
            a = TAU * loops * (f - 1) / P0
            kb.value = amp * (math.cos(a) if j == 0 else -math.sin(a))
            kb.keyframe_insert("value", frame=f)
    T._interp(ob.data.shape_keys, "LINEAR", True)
    return ob


def _tongue(k, h, R, lean=0.0, sway=0.10, cols=HOT, emit=0.50, loops=2, sides=36, n=40, fat=0.24, flat=0.85, k_=1.05, ph=0.0):
    """불꽃 한 가닥 (원점 = 아래 끝, 높이 h, 굵기 R). lean: 위로 갈수록 x 로 휨."""
    V, F = [], []
    ax = lambda t: lean * t ** 1.8                                                         # noqa: E731

    def rad(t):
        if t < fat:
            return R * math.sqrt(max(0.0, 1 - ((fat - t) / fat) ** 2))
        s = (t - fat) / (1 - fat)
        return R * (1 - s) ** 0.92 * (1 + 0.55 * s * (1 - s))
    for j in range(1, n):
        t = (j / n) ** 1.15
        for i in range(sides):
            a = TAU * i / sides
            V.append((ax(t) + rad(t) * math.cos(a), flat * rad(t) * math.sin(a), h * t))
    V += [(0, 0, 0), (ax(1.0), 0, h)]
    b, tp = len(V) - 2, len(V) - 1
    for j in range(n - 2):
        F += [(j * sides + i, j * sides + (i + 1) % sides, (j + 1) * sides + (i + 1) % sides, (j + 1) * sides + i) for i in range(sides)]
    F += [(b, (i + 1) % sides, i) for i in range(sides)] + [(tp, (n - 2) * sides + i, (n - 2) * sides + (i + 1) % sides) for i in range(sides)]
    ob = _mesh(k, V, F, cols[1][1], 0.8)

    def col(x, y, z):                                                                      # 아래 가운데는 밝고 가장자리와 끝은 진함
        t = max(0.0, min(1.0, z / h))
        q = min(1.0, abs(x - ax(t)) / max(0.02 * R, rad(t))) if 0 < t < 1 else 0.0
        return _ramp(cols, min(1.0, math.hypot(0.62 * q * (0.35 + t), 1.05 * max(0.0, t - 0.10))))
    _paint(ob, col, rough=0.9, emit=emit)

    def disp(x, y, z):
        t = max(0.0, z / h)
        g = sway * h * t ** 1.5
        c, s = math.sin(TAU * (k_ * t + ph)), math.cos(TAU * (k_ * t + ph))
        return (g * c, 0.35 * g * s, 0.0), (g * s, -0.35 * g * c, 0.0)
    return _wave(ob, disp, loops)


def _breathe(p, a=0.05, n=2, ph=0.0):
    _cyc(p, "scale", lambda u: (1 - 0.6 * a * _sin(u, n, ph), 1 - 0.6 * a * _sin(u, n, ph), 1 + a * _sin(u, n, ph)), 48)


def _flame(k, z, h, R, x=0.0, y=0.0):
    p = _pivot(k, "spark_fl", (x, y, z), lambda q: _tongue(q, h, R, sway=0.075, n=30, fat=0.30))
    _breathe(p, 0.05, 3)
    return p


# ================================================================== 촛불
def _dish(k, R, z=0.0):
    """놋쇠 촛대 접시 (손잡이 고리는 화면 오른쪽)."""
    _crisp(_lathe(k, [(0, z), (0.62 * R, z), (0.70 * R, z + 0.05 * R), (0.98 * R, z + 0.20 * R), (1.0 * R, z + 0.25 * R), (0.95 * R, z + 0.27 * R), (0.66 * R, z + 0.14 * R), (0, z + 0.13 * R)], BRASS, sides=72, rough=0.32), 50)
    k.torus(0.965 * R, 0.045 * R, (0, 0, z + 0.25 * R), BRASS_DK, seg=72, ring=14, rough=0.35)
    k.torus(0.26 * R, 0.075 * R, (-1.20 * R, 0, z + 0.36 * R), BRASS, rot=(90, 0, 0), seg=40, ring=16, rough=0.32)


def _wax(k, r, h, z=0.0, seed=1):
    """초 몸통: 녹아 흐른 촛농까지 한 덩이 (위가 살짝 오목)."""
    rd = random.Random(seed)
    n, m = 96, 40
    dr = [(rd.uniform(0, TAU), rd.uniform(0.18, 0.48), rd.uniform(0.26, 0.38)) for _ in range(5)]
    dr = [(TAU * i / 5 + rd.uniform(-0.25, 0.25), L, w) for i, (_, L, w) in enumerate(dr)]

    def bump(a, zz):
        b = 0.0
        for c, L, w in dr:
            d = abs((a - c + math.pi) % TAU - math.pi)
            t = (h - zz) / (L * h)
            g = _ease((1.0 - t) / 0.12) if t > 0.88 else 1.0
            b = max(b, math.sqrt(max(0.0, 1 - (d / w) ** 2)) * g * (0.75 + 0.35 * _ease(t)))
        return 0.13 * r * b
    V, F = [], []
    for j in range(m + 1):
        zz = h * j / m
        for i in range(n):
            a = TAU * i / n
            q = r * (1 - 0.10 * max(0.0, (zz / h - 0.93) / 0.07) ** 2) + bump(a, zz)
            V.append((q * math.cos(a), q * math.sin(a), z + zz))
    top = len(V)
    for q, d in ((0.80, 0.025), (0.62, -0.02), (0.32, -0.10)):
        V += [(q * r * math.cos(TAU * i / n), q * r * math.sin(TAU * i / n), z + h + d * r) for i in range(n)]
    V.append((0, 0, z + h - 0.12 * r))
    for j in range(m):
        F += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    R_ = [m * n, top, top + n, top + 2 * n]
    for a, b in zip(R_, R_[1:]):
        F += [(a + i, a + (i + 1) % n, b + (i + 1) % n, b + i) for i in range(n)]
    F += [(R_[-1] + i, R_[-1] + (i + 1) % n, len(V) - 1) for i in range(n)] + [tuple(range(n - 1, -1, -1))]
    ob = _mesh(k, V, F, WAX, 0.55)
    _paint(ob, lambda x, y, zz: _ramp(((0.0, WAX_DK), (0.55, WAX), (0.86, "#ffe9b0"), (1.0, "#ffd987")), (zz - z) / h), rough=0.55, emit=0.10)


def _wick(k, r, z, h):
    _stube(k, [(0, 0, z - 0.3 * h), (0.01 * r, 0, z + 0.4 * h), (0.10 * r, 0, z + h)], [0.075 * r, 0.07 * r, 0.06 * r], "#3a2a28", sides=14, rough=0.9)


def _candle(k, H, dish=True, seed=1):
    """높이 H 의 촛불 하나 (접시, 초, 불꽃)."""
    if dish:
        _dish(k, 0.40 * H)
    _wax(k, 0.17 * H, 0.44 * H, 0.05 * H if dish else 0.0, seed)
    _wick(k, 0.17 * H, 0.48 * H if dish else 0.43 * H, 0.09 * H)
    _flame(k, 0.545 * H if dish else 0.495 * H, 0.455 * H, 0.125 * H)


def zr_candle(k):
    """탁자 위 촛불 하나 (높이 1, 접시 폭 0.8, 손잡이까지 1.0, 원점 = 바닥, 불꽃 48 반복)."""
    _candle(k, 1.0)


def zr_candles2(k):
    """촛불 두 개 (폭 1.9, 높이 1, 원점 = 바닥 가운데. 왼쪽이 zr_candle 과 같은 초이고 오른쪽이 새로 켠 조금 짧은 초)."""
    _pivot(k, "a", (0.52, 0, 0), lambda q: _candle(q, 1.0))
    _pivot(k, "b", (-0.50, 0.06, 0), lambda q: _candle(q, 0.86, seed=5), rot=(0, 0, 0))


def zr_hcandle(k):
    """작은 촛불 (손 소품, 폭 0.75, 높이 1.45, 원점 = 자루 아래 끝: 놋쇠 자루를 쥠)."""
    k.cyl(0.10, 0.62, (0, 0, 0.31), BRASS, sides=32, rough=0.35, bevel=0.03)
    k.sphere(0.135, (0, 0, 0.03), BRASS_DK, rough=0.35)
    _pivot(k, "top", (0, 0, 0.58), lambda q: (_crisp(_lathe(q, [(0, 0), (0.14, 0), (0.34, 0.10), (0.355, 0.13), (0.33, 0.14), (0.16, 0.075), (0, 0.07)], BRASS, sides=56, rough=0.32), 50), _wax(q, 0.15, 0.36, 0.05, 3), _wick(q, 0.15, 0.39, 0.07), _flame(q, 0.44, 0.42, 0.115)))


def zr_c_candle(k):
    """촛불 클로즈업 (폭 4, 높이 6, 원점 = 바닥). 심지에 1->12 에 불이 톡 켜지고 뒤로 계속 흔들림 (불꽃 48 반복). 켜지는 순간 둘레에 작은 별 넷."""
    _dish(k, 1.62)
    _wax(k, 0.86, 2.75, 0.22, 7)
    _wick(k, 0.86, 2.92, 0.50)
    box = []
    pop = _pivot(k, "pop", (0, 0, 3.28), lambda q: box.append(_flame(q, 0, 2.7, 0.74)))
    S = [(1, 0.0), (3, 0.0), (5, 0.35), (7, 0.95), (8.5, 1.16), (10, 0.97), (12, 1.0)]
    _keys(pop, "scale", [(f, (s, s, s * (1.0 + 0.25 * math.sin(math.pi * min(1, max(0, (f - 4) / 6)))))) for f, s in S], "BEZIER")
    for i, (a, d) in enumerate(((38, 1.75), (142, 1.75), (8, 1.55), (172, 1.55))):
        a = math.radians(a)
        p = _pivot(k, "spark_p%d" % i, (0, 0, 0), lambda q: _spark_shape(q, 0.42, "#ffd45a", 0.6))
        _keys(p, "location", [(f, ((0.95 + (d - 0.95) * _ease((f - 4) / 9)) * math.cos(a), 0.3, 4.3 + (0.95 + (d - 0.95) * _ease((f - 4) / 9)) * math.sin(a))) for f in range(1, 18)], "LINEAR")
        _keys(p, "scale", [(f, (math.sin(math.pi * min(1, max(0, (f - 4) / 12))),) * 3) for f in range(1, 18)], "LINEAR")


# ================================================================== 불기둥
def zr_blaze(k):
    """손 앞에서 피어오르는 큰 금빛 불기둥 (폭 6.4, 높이 7, 깊이 2, 원점 = 바닥 가운데). 1->24 에 솟고 뒤로 계속 타오름 (48 반복). 가운데 x -1.1~1.1 은 z 1.3 위로 비어 얼굴이 보임. 그림자 없음."""
    T_ = [(2.15, 0.0, 6.9, 0.78, -0.75, 0), (-2.15, 0.0, 6.7, 0.78, 0.75, 7), (2.85, 0.25, 4.6, 0.62, 0.05, 4), (-2.85, 0.25, 4.8, 0.62, -0.05, 2),
          (1.62, 0.55, 3.5, 0.50, 0.25, 5), (-1.62, 0.55, 3.3, 0.50, -0.25, 3), (0.62, 0.75, 1.25, 0.42, 0.05, 8), (-0.58, 0.75, 1.15, 0.42, -0.05, 6), (0.02, 0.45, 1.2, 0.40, 0.0, 9)]
    for i, (x, y, h, R, lean, t0) in enumerate(T_):
        p = _pivot(k, "spark_t%d" % i, (x, y, 0), lambda q: _breathe(_pivot(q, "spark_b", (0, 0, 0), lambda e: _tongue(e, h, R, lean, sway=0.055 if h > 2 else 0.06, loops=2 if h > 2 else 3, ph=0.21 * i, n=52 if h > 4 else 34, fat=0.15 if h > 4 else 0.22)), 0.05, 2, 0.17 * i))
        t0 *= 0.7
        S = []
        for f in range(1, 25):
            u = min(1.0, max(0.0, (f - 1 - t0) / (23.0 - t0) * 1.02))
            z = _ease(u / 0.62) * 1.10 - 0.10 * _ease((u - 0.62) / 0.38)
            w = _ease(u / 0.35)
            S.append((f, (w, w, z)))
        _keys(p, "scale", S, "LINEAR")
    for i in range(8):                                                                     # 떨어져 나와 오르는 불씨 덩이
        s = 1 if i % 2 else -1
        x0 = s * (1.75 + 0.36 * (i // 2))
        p = _pivot(k, "spark_e%d" % i, (0, 0, 0), lambda q: _keys(_pivot(q, "spark_in", (0, 0, 0), lambda e: _tongue(e, 0.62, 0.17, sway=0.05, loops=2, n=18, sides=20)), "scale", [(1, (0, 0, 0)), (12 + i, (0, 0, 0)), (17 + i, (1, 1, 1))], "LINEAR"))
        L, S, U = [], [], []
        for j in range(25):
            u = ((j % 24) / 24.0 + 0.29 * i) % 1.0
            U.append(u)
            L.append((1 + 2 * j, (x0 + 0.22 * math.sin(TAU * (u + 0.3 * i)), 0.9, 1.6 + 5.0 * u)))
            q = _ease(min(1.0, u / 0.25, (1 - u) / 0.45))
            S.append((1 + 2 * j, (q, q, q)))
        _keys(p, "location", L, "LINEAR", cyc=True)
        _keys(p, "scale", _nojump(S, U), "LINEAR", cyc=True)


# ================================================================== 벽시계
def _crescent(R, off=0.42, r2=0.86, n=40):
    """초승달 외곽선 (가운데 원점, 바깥 반지름 R)."""
    d, b = off * R, r2 * R
    x = (R * R - b * b + d * d) / (2 * d)
    a0, a1 = math.acos(x / R), math.acos((x - d) / b)
    O = [(R * math.cos(a), R * math.sin(a)) for a in [a0 + (TAU - 2 * a0) * i / n for i in range(n + 1)]]
    I_ = [(d + b * math.cos(a), b * math.sin(a)) for a in [TAU - a1 - (TAU - 2 * a1) * i / n for i in range(1, n)]]
    return O + I_


def zr_clock(k):
    """벽시계 클로즈업 (폭 5.5, 높이 7.6, 원점 = 아래 가운데, 뒷면 y -0.4). 1->8 에 긴바늘이 톡 넘어가 열두 시 정각, 위 둥근 창밖에 초승달과 별."""
    arch = lambda R, zb, zc: [(R, zb)] + [(R * math.cos(math.pi * i / 36), zc + R * math.sin(math.pi * i / 36)) for i in range(37)] + [(-R, zb)]        # noqa: E731
    _bevel(_prism(k, arch(2.55, 0.12, 4.85), 0.16, "#232f66", "xz", -0.24, rough=0.8, emit=0.22), 0.02)
    _hollow(k, arch(2.75, 0.0, 4.85), arch(2.36, 0.40, 4.85), -0.40, 0.02, "#e8d5b4", 0.7, 0.0, 0.07)
    _pivot(k, "moon", (-0.62, -0.12, 5.95), lambda q: _bevel(_prism(q, [(x, z) for x, z in _crescent(0.88)][::-1], 0.20, "#ffe9a3", "xz", 0, rough=0.7, emit=0.45), 0.05), rot=(0, -28, 0))
    for x, z, R in ((1.15, 5.95, 0.34), (0.45, 6.72, 0.22), (1.72, 5.15, 0.22)):
        _pivot(k, "spark_s", (x, -0.12, z), lambda q: _spark_shape(q, R, "#fff2c0", 0.55))
    zc = 2.42
    k.cyl(2.12, 0.42, (0, 0.10, zc), "#8a5a34", rot=(90, 0, 0), sides=96, rough=0.6, bevel=0.07)
    k.torus(1.92, 0.17, (0, 0.33, zc), BRASS, rot=(90, 0, 0), seg=96, ring=20, rough=0.3)
    k.cyl(1.84, 0.12, (0, 0.30, zc), "#fff6e2", rot=(90, 0, 0), sides=96, rough=0.7, emit=0.08, bevel=0.01)
    for i in range(12):
        a = TAU * i / 12
        if i:
            big = i % 3 == 0
            _pivot(k, "mk", (1.50 * math.sin(a), 0.40, zc + 1.50 * math.cos(a)), lambda q: q.box((0.17 if big else 0.13, 0.10, 0.40 if big else 0.20), (0, 0, 0), NAVY_N, rough=0.6, bevel=0.03), rot=(0, math.degrees(a), 0))
    _t(k, "12", 0, zc + 1.42, 0.62, NAVY_N, y=0.39, ex=0.04)

    def hand(q, L, w, col, y):
        _bevel(_prism(q, [(w, -0.28), (w, 0.62 * L), (0, L), (-w, 0.62 * L), (-w, -0.28)], 0.09, col, "xz", y, rough=0.5), 0.02)
    _pivot(k, "hour", (0, 0, zc), lambda q: hand(q, 0.80, 0.135, CORAL, 0.46))
    m = _pivot(k, "min", (0, 0, zc), lambda q: hand(q, 1.16, 0.075, NAVY_N, 0.58))
    _keys(m, "rotation_euler", [(1, (0, 6, 0)), (3, (0, 6, 0)), (5, (0, -1.6, 0)), (6.5, (0, 0.7, 0)), (8, (0, 0, 0))], "BEZIER", deg=True)
    k.sphere(1.0, (0, 0.64, zc), BRASS, scale=(0.19, 0.11, 0.19), rough=0.3)


def _t(k, s, x, z, size, col="#f4f7ff", y=0.06, emit=0.95, ex=0.03):
    T._txt(k, s, (x, y, z), size, col, emit=emit, extrude=ex)


def _hollow(k, O, I, y0, y1, col, rough=0.45, emit=0.0, bev=0.05):
    """가운데가 뚫린 판 (O 바깥선, I 안쪽선. 점 개수가 같아야 함)."""
    n = len(O)
    V = [(x, y, z) for y in (y0, y1) for P_ in (O, I) for x, z in P_]
    F = []
    for i in range(n):
        j = (i + 1) % n
        F += [(i, j, n + j, n + i), (2 * n + i, 2 * n + j, 3 * n + j, 3 * n + i), (i, j, 2 * n + j, 2 * n + i), (n + i, n + j, 3 * n + j, 3 * n + i)]
    return _bevel(_mesh(k, V, F, col, rough, emit, smooth=False), bev)


# ================================================================== 바람과 구름
def _cloud(k, R, seed=1, flat=0.62, emit=0.16):
    """통통한 구름 (가운데 원점, 폭 약 3.4 R, 높이 약 1.7 R). 아래는 평평하고 살짝 파란 그늘."""
    r = random.Random(seed)
    B = [(0, 0, 0.12 * R, R, 0.8 * R, 0.86 * R)]
    for s in (1, -1):
        a = r.uniform(0.60, 0.74) * R
        B += [(s * 0.88 * R, r.uniform(-0.1, 0.1) * R, -0.10 * R, a, 0.75 * a, 0.88 * a), (s * 1.42 * R, 0, -0.26 * R, 0.44 * R, 0.36 * R, 0.38 * R)]
    B += [(r.uniform(-0.55, 0.55) * R, 0.38 * R, 0.0, 0.62 * R, 0.5 * R, 0.55 * R), (r.choice((-1, 1)) * 0.52 * R, 0.0, 0.56 * R, 0.52 * R, 0.46 * R, 0.48 * R)]
    ob = _blob(k, B, CLOUD, voxel=0.085 * R, smooth=4, rough=1.0)
    lo = -0.62 * R
    _paint(ob, lambda x, y, z: _ramp(((0.0, CLOUD_SH), (0.55, "#eef6fd"), (0.85, CLOUD)), (z - lo) / (1.5 * R)), rough=1.0, emit=emit)
    return ob


def _spiral(k, R, w, col=CLOUD, turns=1.55, s=1, emit=0.2):
    """통통한 소용돌이 (정면을 봄, 가운데 원점, 바깥 반지름 약 R)."""
    n = 26
    P_ = []
    for i in range(n + 1):
        t = i / n
        a, q = s * TAU * turns * t, R * (0.10 + 0.90 * t ** 0.9)
        P_.append((q * math.cos(a), 0, q * math.sin(a)))
    W = [w * (0.55 + 0.6 * math.sin(math.pi * min(1.0, 0.25 + 0.62 * i / n))) * (1.0 if i < n - 3 else (n - i + 0.6) / 3.6) for i in range(n + 1)]
    ob = _stube(k, P_, W, col, n=3, sides=18, rough=1.0, emit=emit)
    k.sphere(W[0] * 1.02, P_[0], col, rough=1.0, emit=emit)
    return ob


def zr_puff(k):
    """입에서 나가는 후 바람: 통통한 소용돌이 셋과 구름 덩이 다섯 (1->16 에 원점에서 -y 로 5.5 나가며 커졌다 사라짐, 끝 폭 3.4, 원점 = 입, 그림자 없음). 카메라 쪽으로 불면 yaw 180."""
    E_ = [(0.0, 0.0, 0.62, 0, 1), (0.85, 0.35, 0.50, 2, 1), (-0.80, -0.28, 0.52, 3, 1), (0.55, -0.75, 0.42, 1, 0), (-0.65, 0.72, 0.42, 2, 0), (1.25, -0.30, 0.34, 4, 0), (-1.30, 0.30, 0.34, 4, 0), (0.05, 0.95, 0.36, 3, 0)]
    for i, (x, z, R, t0, sw) in enumerate(E_):
        p = _pivot(k, "smoke_p%d" % i, (0, 0, 0), (lambda q: _spiral(q, 1.15 * R, 0.185 * R, "#d3eafa", 1.35, 1 if i % 2 else -1, 0.12)) if sw else (lambda q: _puff(q, 0.8 * R, "#f4f9ff", i + 3, emit=0.12)))
        L, S, Q = [], [], []
        for f in range(1, 17):
            u = min(1.0, max(0.0, (f - 1 - t0) / (14.6 - t0)))
            g = 1 - (1 - u) ** 1.7
            L.append((f, (x * g * 1.05, -0.15 - (4.6 + 0.9 * ((i * 0.618) % 1)) * g, z * g)))
            q = _ease(u / 0.35) * (0.45 + 0.75 * g) * (1 - _ease((u - 0.66) / 0.34))
            S.append((f, (q if f > 1 else 0.0,) * 3))
            Q.append((f, (0, (1 if i % 2 else -1) * 200 * g if sw else 0, 0)))
        _keys(p, "location", L, "LINEAR")
        _keys(p, "scale", S, "LINEAR")
        _keys(p, "rotation_euler", Q, "LINEAR", deg=True)


def zr_clouds_go(k):
    """하늘 가득한 통통한 구름 20개가 1->30 에 양옆으로 휙 밀려 사라짐 (처음 폭 24, 높이 0~13, 깊이 5, 원점 = 아래 가운데, 그림자 없음). 바람은 가운데에서 바깥으로: 가운데 구름부터 밀림."""
    r = random.Random(37)
    n = 0
    for row, (z, m, R) in enumerate(((1.6, 4, 2.15), (4.4, 5, 1.95), (7.2, 4, 2.1), (9.9, 5, 1.9), (12.3, 2, 1.8))):
        for j in range(m):
            x = (j - (m - 1) / 2) * (22.0 / max(4, m)) + r.uniform(-0.5, 0.5) + (0.5 if row % 2 else 0)
            y, z_, R_ = -1.1 * row + r.uniform(-0.5, 0.5), z + r.uniform(-0.4, 0.4), R * r.uniform(0.9, 1.12)
            s = 1 if x >= 0 else -1
            p = _pivot(k, "smoke_c%d" % n, (x, y, z_), lambda q: _cloud(q, R_, 10 + n))
            t0 = 2.5 + 7.0 * abs(x) / 12 + 0.6 * row
            L, S = [], []
            for f in range(1, 31):
                u = min(1.0, max(0.0, (f - t0) / 17.5))
                g = u * u * (1.6 - 0.6 * u)
                L.append((f, (x + s * (21.0 - 0.5 * abs(x)) * g, y, z_ + 1.8 * g * (1 if row > 1 else 0.3))))
                sq = 1 + 0.26 * math.sin(math.pi * min(1.0, u * 1.15)) if u * 1.15 < 1 else 1.0                    # 밀릴 때 옆으로 늘어남
                q = 1 - _ease((u - 0.80) / 0.20)
                S.append((f, (sq * q, q / math.sqrt(sq), q / math.sqrt(sq))))
            _keys(p, "location", L, "LINEAR")
            _keys(p, "scale", S, "LINEAR")
            n += 1


# ================================================================== 종
def zr_bell(k):
    """성의 큰 놋쇠 종이 나무 들보에 매달려 흔들림 (폭 5, 높이 5.6, 깊이 2.6 쯤, 원점 = 종 아래 가운데 바닥, 들보 가운데 z 5.1, 48 반복. 가장 기우는 때 13, 37)."""
    k.box((5.0, 0.62, 0.62), (0, 0, 5.1), "#8a5a34", rough=0.8, bevel=0.10)
    for s in (1, -1):
        k.box((0.34, 0.76, 0.76), (s * 1.75, 0, 5.1), BRASS_DK, rough=0.4, bevel=0.05)

    def body(q):
        P_ = _curve([(0.24, -0.62), (0.72, -0.78), (1.02, -1.15), (1.14, -1.75), (1.25, -2.45), (1.48, -3.05), (1.92, -3.52), (2.06, -3.72)], 6)
        In = _curve([(1.92, -3.76), (1.72, -3.50), (1.32, -2.95), (1.08, -2.4), (0.96, -1.7), (0.80, -1.2), (0.3, -0.95)], 5)
        _crisp(_lathe(q, [(0, -0.60)] + P_ + In + [(0, -0.92)], BRASS, sides=96, rough=0.30), 50)
        for z, R, w, c in ((-3.62, 2.03, 0.12, "#f0c566"), (-2.86, 1.40, 0.075, "#f0c566"), (-1.28, 1.075, 0.07, "#f0c566")):
            q.torus(R, w, (0, 0, z), c, seg=96, ring=16, rough=0.28)
        _stube(q, [(-0.24, 0, -0.66), (-0.30, 0, -0.30), (0, 0, -0.10), (0.30, 0, -0.30), (0.24, 0, -0.66)], 0.12, BRASS_DK, sides=20, rough=0.35)
        q.torus(0.42, 0.10, (0, 0, 0.0), BRASS_DK, rot=(0, 90, 0), seg=44, ring=14, rough=0.35)
        _pivot(q, "mark", (0, 1.23, -2.02), lambda e: e.torus(0.30, 0.085, (0, 0, 0), "#f0c566", rot=(90, 0, 0), seg=48, ring=14, rough=0.28), rot=(8, 0, 0))              # 성의 동그라미 문장
        c = _pivot(q, "clap", (0, 0, -0.9), lambda e: (e.cyl(0.09, 2.6, (0, 0, -1.3), "#6b4a2a", sides=20, rough=0.6, bevel=0.0), e.sphere(0.34, (0, 0, -2.86), BRASS_DK, rough=0.35)))
        _cyc(c, "rotation_euler", lambda u: (0, -12 * _sin(u, 1, -0.14), 0), 48, deg=True)
    p = _pivot(k, "swing", (0, 0, 5.1), body)
    _cyc(p, "rotation_euler", lambda u: (0, 17 * _sin(u, 1), 0), 48, deg=True)


# ================================================================== 마법: 불덩이, 번개, 빛줄기, 충격
FIRE = ((0.0, "#fff0b0"), (0.30, "#ffcf4a"), (0.66, "#ff8b2c"), (1.0, "#ee4a2a"))


def zr_fire(k):
    """날아가는 불덩이 (폭 1.5, 꼬리까지 길이 3.6, 원점 = 덩이 가운데, -y 로 날고 꼬리는 +y, 48 반복, 그림자 없음). 이동은 장면의 path 로. 옆으로 날리면 yaw."""
    b = _pivot(k, "spark_b", (0, 0, 0), lambda q: _paint(_polar(q, lambda x, y, z: 0.70 * (1 + 0.06 * math.sin(5 * x + 3 * z) * math.cos(4 * z)), "#ffcf4a", nu=64, nv=32), lambda x, y, z: _ramp(FIRE, 0.06 + 0.42 * (y + 0.7) / 1.4 + 0.12 * math.hypot(x, z)), rough=0.9, emit=0.6))
    _cyc(b, "rotation_euler", lambda u: (0, 360 * u, 0), 48, deg=True)
    for i, (a, d, h, R) in enumerate(((0, 0.0, 3.6, 0.60), (30, 0.30, 2.8, 0.42), (150, 0.30, 2.95, 0.42), (270, 0.30, 2.7, 0.42), (90, 0.30, 2.5, 0.40))):
        a = math.radians(a)
        p = _pivot(k, "spark_t%d" % i, (d * math.cos(a), -0.45, d * math.sin(a)), lambda q: _tongue(q, h, R, sway=0.07, cols=FIRE, emit=0.6, loops=3, ph=0.2 * i, n=30, sides=26, flat=1.0, fat=0.16), rot=(-90, 0, 0))
        _breathe(p, 0.07, 3, 0.2 * i)


def _inset(P_, d):
    """다각형 외곽선을 d 만큼 안으로 (모서리는 두 변의 교점)."""
    n = len(P_)
    A = sum(P_[i][0] * P_[(i + 1) % n][1] - P_[(i + 1) % n][0] * P_[i][1] for i in range(n))
    s, out = (1 if A > 0 else -1), []
    for i in range(n):
        (ax, ay), (bx, by), (cx, cy) = P_[i - 1], P_[i], P_[(i + 1) % n]
        l1, l2 = math.hypot(bx - ax, by - ay), math.hypot(cx - bx, cy - by)
        n1, n2 = (-s * (by - ay) / l1, s * (bx - ax) / l1), (-s * (cy - by) / l2, s * (cx - bx) / l2)
        q = d / max(0.12, 1 + n1[0] * n2[0] + n1[1] * n2[1])
        out.append((bx + q * (n1[0] + n2[0]), by + q * (n1[1] + n2[1])))
    return out


def zr_bolt(k):
    """굵은 번개가 위에서 내리꽂힘 (1->10: 4 에 바닥에 닿고 10 에 가늘어져 사라짐. 폭 3, 높이 10.2, 원점 = 맞는 자리 바닥, 정면을 봄, 그림자 없음). 바닥에 통통한 빛 별."""
    def shape(q):
        out = [(0.55, 10.2), (-0.62, 6.45), (0.32, 6.70), (-0.66, 3.35), (0.36, 3.62), (0.0, 0.0), (0.98, 4.62), (0.02, 4.42), (0.98, 7.75), (0.02, 7.52), (1.45, 10.2)]
        ob = _prism(q, [(x - 0.35, z) for x, z in out][::-1], 0.40, "#ffc62e", "xz", 0, rough=0.5, emit=0.5)
        _bevel(ob, 0.10)
        from mathutils import Vector
        from mathutils.geometry import tessellate_polygon
        C = [(x - 0.35, z) for x, z in _inset(out, 0.14)]                                   # 밝은 심: 오목한 판이라 삼각형으로 직접 나눔
        m = len(C)
        tri = [tuple(t) for t in tessellate_polygon([[Vector((x, z, 0)) for x, z in C]])]
        ar = lambda t: (C[t[1]][0] - C[t[0]][0]) * (C[t[2]][1] - C[t[0]][1]) - (C[t[2]][0] - C[t[0]][0]) * (C[t[1]][1] - C[t[0]][1])     # noqa: E731
        tri = [t if ar(t) < 0 else t[::-1] for t in tri]
        _mesh(q, [(x, y, z) for y in (0.29, 0.10) for x, z in C], tri + [(i, m + i, m + (i + 1) % m, (i + 1) % m) for i in range(m)], "#fff3c0", 0.5, 0.6, smooth=False)
    p = _pivot(k, "spark_b", (0, 0, 10.2), lambda q: _pivot(q, "spark_i", (0, 0, -10.2), shape))
    _keys(p, "scale", [(1, (0.6, 1, 0.0)), (2, (0.8, 1, 0.35)), (3, (1, 1, 0.75)), (4, (1.18, 1, 1.0)), (5, (1.0, 1, 1.0)), (6, (1.12, 1, 1.0)), (7, (1.0, 1, 1.0)), (8, (0.72, 0.8, 1.0)), (9, (0.34, 0.5, 1.0)), (10, (0.0, 0.0, 0.0))], "LINEAR")
    s = _pivot(k, "spark_s", (0, 0.35, 0.55), lambda q: _burst(q, 1.5, 9, "#fff0b0", 0.7))
    _keys(s, "scale", [(f, (v, v, v)) for f, v in ((1, 0), (3, 0), (4, 0.75), (5, 1.05), (7, 0.9), (9, 0.4), (10, 0.0))], "LINEAR")


def _burst(k, R, n, col, emit, inner=0.52, th=0.30, seed=2):
    """통통한 충격 별 (정면, 가운데 원점)."""
    r = random.Random(seed)
    O = []
    for i in range(2 * n):
        a = math.pi * i / n + math.pi / 2
        q = R * (r.uniform(0.86, 1.0) if i % 2 == 0 else inner)
        O.append((q * math.cos(a), q * math.sin(a)))
    return _bevel(_prism(k, O, th * R, col, "xz", 0, rough=0.7, emit=emit), 0.07 * R)


ROSY = ((0.0, "#ffd3dd"), (0.45, "#ff7d9b"), (1.0, "#dc3560"))


def zr_beam9(k):
    """루카가 쏘는 굵은 장미빛 빛줄기 (원점 = 손, -y 로 길이 14, 굵기 1.3, 감기는 띠까지 폭 2.3. 1->12 에 뻗고 뒤로 계속 흐름, 48 반복, 그림자 없음)."""
    def core(q):
        n, m = 48, 56
        V, F = [], []
        for j in range(m + 1):
            t = j / m
            rr = 0.62 * math.sqrt(min(1.0, t / 0.05 + 0.04)) if t < 0.05 else 0.62 + 0.05 * math.sin(TAU * 5 * t)
            if t > 0.95:
                rr *= math.sqrt(max(0.0, 1 - ((t - 0.95) / 0.05) ** 2))
            V += [(rr * math.cos(TAU * i / n), -14.0 * t, rr * math.sin(TAU * i / n)) for i in range(n)]
        for j in range(m):
            F += [(j * n + i, (j + 1) * n + i, (j + 1) * n + (i + 1) % n, j * n + (i + 1) % n) for i in range(n)]
        F += [tuple(range(n)), tuple(m * n + i for i in range(n - 1, -1, -1))]
        ob = _mesh(q, V, F, "#ff7d9b", 0.8)
        _paint(ob, lambda x, y, z: _ramp(ROSY, 0.5 + 0.35 * math.sin(3 * math.atan2(z, x) + 1.35 * y)), rough=0.8, emit=0.6)
        c = _pivot(q, "spark_h", (0, 0, 0), lambda e: [_stube(e, [((0.86 + 0.10 * math.sin(math.pi * t)) * math.cos(TAU * 2.0 * t + s * math.pi), -0.5 - 12.6 * t, (0.86 + 0.10 * math.sin(math.pi * t)) * math.sin(TAU * 2.0 * t + s * math.pi)) for t in [i / 22 for i in range(23)]], [0.03 + 0.15 * math.sin(math.pi * (0.04 + 0.92 * i / 22)) ** 0.6 for i in range(23)], "#ffc4d2", n=4, sides=16, rough=0.8, emit=0.55) for s in (0, 1)])
        _keys(c, "rotation_euler", [(1, (0, 0, 0)), (49, (0, -720, 0))], "LINEAR", cyc=True, deg=True)
        _cyc(ob, "scale", lambda u: (1 + 0.05 * _sin(u, 6), 1, 1 + 0.05 * _sin(u, 6)), 48)
    p = _pivot(k, "spark_beam", (0, 0, 0), core)
    _keys(p, "scale", [(f, (0.35 + 0.65 * _ease((f - 1) / 7), 0.02 + 0.98 * (1 - (1 - min(1.0, (f - 1) / 11.0)) ** 1.6), 0.35 + 0.65 * _ease((f - 1) / 7))) for f in range(1, 13)], "LINEAR")
    b = _pivot(k, "spark_m", (0, 0.05, 0), lambda q: _paint(_polar(q, lambda x, y, z: 0.92, "#ffd3dd", nu=48, nv=24), lambda x, y, z: _ramp(ROSY, math.hypot(x, z) / 1.2), rough=0.8, emit=0.6))
    _cyc(b, "scale", lambda u: (0.95 + 0.07 * _sin(u, 6),) * 3, 48)


def zr_impact(k):
    """빛이 부딪힐 때 통통한 충격 별 (1->14: 5 에 가장 크고 14 에 사라짐. 가장 클 때 폭 5, 원점 = 가운데, 정면을 봄, 그림자 없음)."""
    for i, (R, n, col, y, t0, rot) in enumerate(((2.5, 11, "#ff7d9b", -0.35, 0, 0), (1.75, 9, "#ffd45a", 0.10, 1, 14), (1.05, 8, "#fff6df", 0.50, 2, 30))):
        p = _pivot(k, "spark_i%d" % i, (0, y, 0), lambda q: _burst(q, R, n, col, 0.6, th=0.16, seed=i + 2))
        K, Q = [], []
        for f in range(1, 15):
            u = (f - 1 - t0) / 4.0
            v = _ease(u) * (1 + 0.10 * math.sin(math.pi * min(1, max(0, u)))) * (1 - _ease((f - 7) / 6.6))
            K.append((f, (v, v, v) if 0 < u and f < 14 else (0, 0, 0)))
            Q.append((f, (0, rot + 2.2 * f, 0)))
        _keys(p, "scale", K, "LINEAR")
        _keys(p, "rotation_euler", Q, "LINEAR", deg=True)
    for i in range(9):
        a = TAU * i / 9 + 0.2
        p = _pivot(k, "spark_d%d" % i, (0, 0, 0), lambda q: q.sphere(0.24 if i % 2 else 0.18, (0, 0, 0), ("#ffd45a", "#ff9db5", "#fff6df")[i % 3], rough=0.7, emit=0.5))
        _keys(p, "location", [(f, (3.1 * (1 - (1 - min(1, (f - 1) / 13.0)) ** 2) * math.cos(a), 0.6, 3.1 * (1 - (1 - min(1, (f - 1) / 13.0)) ** 2) * math.sin(a))) for f in range(1, 15)], "LINEAR")
        _keys(p, "scale", [(f, (_ease((f - 1) / 4) * (1 - _ease((f - 7) / 7)),) * 3) for f in range(1, 15)], "LINEAR")


# ================================================================== 먹이기와 돌려주기
GOLD_W = ((0.0, "#fff6cf"), (0.45, "#ffdf7a"), (1.0, "#f5ad35"))


def zr_pour(k):
    """영의 손에서 허기 입으로 흘러가는 금빛 물결 (원점 = 손, -y 로 길이 4, 폭 1.5, 48 반복, 그림자 없음): 굵은 물결 셋과 빛 구슬 여섯. 더 길게는 scale 이나 이어 놓기."""
    for i, (x, z, R) in enumerate(((0.0, 0.10, 0.30), (0.36, -0.12, 0.21), (-0.36, -0.10, 0.21))):
        P_ = [(x * math.sin(math.pi * t) ** 0.7 if 0 < t < 1 else 0.0, -4.0 * t, z * math.sin(math.pi * t)) for t in [j / 30 for j in range(31)]]
        W = [R * (0.10 + 0.90 * math.sin(math.pi * min(1.0, 0.03 + 0.94 * j / 30)) ** 0.55) for j in range(31)]

        def one(q):
            ob = _stube(q, P_, W, "#ffdf7a", n=2, sides=24, rough=0.7)
            _paint(ob, lambda a, b, c: _ramp(GOLD_W, 0.5 - 0.5 * math.sin(TAU * 1.0 * (b / 4.0) * 2 + 2.1 * i) * 0.8), rough=0.7, emit=0.6)

            def disp(a, b, c):
                t = min(1.0, max(0.0, -b / 4.0))
                g = 0.26 * math.sin(math.pi * t)
                w = TAU * (1.25 * t) + 2.1 * i
                return (g * math.sin(w), 0, 0.8 * g * math.cos(w)), (-g * math.cos(w), 0, 0.8 * g * math.sin(w))
            _wave(ob, disp, 2)
        _pivot(k, "spark_w%d" % i, (0, 0, 0), one)
    for i in range(6):
        p = _pivot(k, "spark_o%d" % i, (0, 0, 0), lambda q: q.sphere(0.15, (0, 0, 0), "#fff0b8", rough=0.6, emit=0.6))
        L, S, U = [], [], []
        for j in range(49):
            u = ((j % 48) / 48.0 * 2 + i / 6.0) % 1.0
            U.append(u)
            a = TAU * (0.8 * u + i / 6.0 * 2.4)
            L.append((1 + j, (0.68 * math.sin(math.pi * u) * math.cos(a), -4.0 * u, 0.62 * math.sin(math.pi * u) * math.sin(a))))
            q = _ease(min(1.0, u / 0.2, (1 - u) / 0.2))
            S.append((1 + j, (q, q, q)))
        _keys(p, "location", L, "LINEAR", cyc=True)
        _keys(p, "scale", _nojump(S, U), "LINEAR", cyc=True)


def zr_return(k):
    """허기에게서 사람들에게 돌아가는 빛 구슬 열두 개 (1->40, 원점 = 허기 발밑 가운데. (0, 0.5, 4.5) 에서 나와 앞(+y 5~9)으로 폭 12, 가슴 높이 z 2.6 에 닿으며 사라짐, 그림자 없음). 구슬마다 짧은 꼬리."""
    r = random.Random(9)
    for i in range(12):
        x, y = -5.6 + 11.2 * i / 11.0, 5.2 + 3.6 * ((i * 5) % 12) / 11.0
        t0 = 1.0 + 1.0 * ((i * 7) % 12)
        col = (("#fff6cf", "#ffc94a"), ("#ffdbe4", "#f0708f"), ("#e2f5ff", "#6cc0ea"))[i % 3]
        H = r.uniform(2.6, 4.2)
        pos = lambda u: (x * u, 0.5 + (y - 0.5) * u, 4.5 * (1 - u) + 2.6 * u + 4 * H * u * (1 - u) * 0.62)             # noqa: E731
        for m, (lag, R) in enumerate(((0.0, 0.34), (0.055, 0.24), (0.105, 0.16))):
            p = _pivot(k, "spark_o%d_%d" % (i, m), (0, 0, 0), lambda q: _paint(_polar(q, lambda a, b, c: R, col[0], nu=32, nv=16), lambda a, b, c: _ramp(((0, col[0]), (1, col[1])), 0.5 - 0.5 * c / R), rough=0.7, emit=0.55))
            L, S = [], []
            for f in range(1, 41):
                u = min(1.0, max(0.0, (f - t0) / 27.0))
                u = max(0.0, 0.5 * u + 0.5 * _ease(u) - lag * _ease(u / 0.2))
                L.append((f, pos(u)))
                e = (f - t0) / 27.0
                S.append((f, (_ease(e / 0.15) * (1 - _ease((e - 0.92) / 0.08)) if 0 < e < 1 else 0.0,) * 3))
            _keys(p, "location", L, "LINEAR")
            _keys(p, "scale", S, "LINEAR")


# ================================================================== 별, 바람 줄
def zr_spark(k):
    """반짝 별 10개 (폭 9, 높이 8.4, 48 반복, 가운데는 비움, 원점 = 아래 가운데, 그림자 없음)."""
    pos = ((3.7, 1.2, 0.85), (2.5, 2.9, 0.7), (4.1, 4.4, 0.95), (2.4, 6.1, 0.75), (3.6, 7.6, 0.85), (-3.9, 1.6, 0.9), (-2.4, 3.4, 0.7), (-3.9, 5.2, 0.95), (-2.3, 6.8, 0.75), (-3.6, 7.9, 0.7))
    _twinkle(k, pos, seed=37, y=(-0.8, 0.8), emit=0.6, cols=("#ffd45a", "#fff0b8"))


def zr_speed(k):
    """뛸 때 뒤로 흐르는 굵은 바람 줄 12개 (앞을 보고 뛸 때 +y 에서 -y 로 흐름, 폭 7, 길이 11, 높이 0.7~6, 48 반복, 원점 = 달리는 사람 발밑, 가운데 폭 2.8 은 비움, 그림자 없음). 옆으로 뛰면 yaw 를 사람과 같게."""
    r = random.Random(12)
    for i in range(12):
        s = 1 if i % 2 else -1
        x, z = s * (1.75 + 1.7 * ((i * 0.618) % 1)), 0.8 + 5.0 * ((i * 5) % 12) / 11.0
        Ln = r.uniform(1.7, 2.5)
        p = _pivot(k, "smoke_l%d" % i, (0, 0, 0), lambda q: _stube(q, [(0, Ln * (0.5 - t), 0) for t in [j / 10 for j in range(11)]], [0.015 + 0.125 * math.sin(math.pi * (0.04 + 0.92 * j / 10)) ** 0.7 for j in range(11)], "#ffffff" if i % 3 else "#d8f0ff", n=3, sides=16, rough=1.0, emit=0.35))
        L, S, U = [], [], []
        ph = i / 12.0
        for j in range(49):
            u = ((j % 48) / 48.0 * 3 + ph) % 1.0
            U.append(u)
            L.append((1 + j, (x, 5.0 - 10.0 * u, z)))
            q = _ease(min(1.0, u / 0.22, (1 - u) / 0.22))
            S.append((1 + j, (q, q, q)))
        _keys(p, "location", L, "LINEAR", cyc=True)
        _keys(p, "scale", _nojump(S, U), "LINEAR", cyc=True)


def zr_wand(k):
    """루카의 흰 지팡이 (손 소품, 길이 2.2, 원점 = 아래 끝, 위에 금빛 꽃받침과 장미빛 유리알)."""
    _stube(k, [(0, 0, 0.06), (0, 0, 0.6), (0, 0, 1.2), (0, 0, 1.72)], [0.10, 0.085, 0.075, 0.07], "#fbf7f0", sides=28, rough=0.4)
    k.sphere(0.135, (0, 0, 0.06), GOLD, rough=0.3)
    for z in (1.18, 1.62):
        k.torus(0.095, 0.045, (0, 0, z), GOLD, seg=36, ring=14, rough=0.3)
    for i in range(4):
        a = TAU * i / 4 + TAU / 8
        _stube(k, [(0.05 * math.cos(a), 0.05 * math.sin(a), 1.66), (0.23 * math.cos(a), 0.23 * math.sin(a), 1.78), (0.25 * math.cos(a), 0.25 * math.sin(a), 1.98), (0.19 * math.cos(a), 0.19 * math.sin(a), 2.12)], [0.05, 0.055, 0.045, 0.025], GOLD, sides=14, rough=0.3)
    ob = _polar(k, lambda x, y, z: 0.205, ROSE, c=(0, 0, 1.95), nu=48, nv=24, rough=0.15)
    _paint(ob, lambda x, y, z: _ramp(((0, "#ff9db5"), (1, "#d42f5c")), 0.5 - z / 0.41 if abs(z) < 1 else 0.5), rough=0.15, emit=0.3)
def zr_confetti(k):
    """색종이 26장 (폭 10, 깊이 4, 높이 0.4~11, 48 반복, 원점 = 바닥 가운데, 그림자 없음)."""
    r = random.Random(12)
    cols = ("#ff8a75", "#6fc4ec", "#ffd45a", "#fff1d0", "#e0607e")
    for i in range(26):
        w, h = r.uniform(0.44, 0.56), r.uniform(0.56, 0.74)
        p = _pivot(k, "conf_%d" % i, (0, 0, 0), lambda kk: kk.box((w, 0.07, h), (0, 0, 0), cols[i % 5], rough=0.7, emit=0.15, bevel=0.012))
        x, y, ph = -4.8 + 9.6 * ((i * 7 % 26) + r.uniform(0.1, 0.9)) / 26, r.uniform(-1.9, 1.9), (i + r.uniform(0.1, 0.9)) / 26.0
        a0, sg = r.uniform(0, 360), 1 if i % 2 else -1
        L, S, Q, U = [], [], [], []
        for j in range(25):
            f, u = 1 + 2 * j, ((j % 24) / 24 + ph) % 1.0
            U.append(u)
            L.append((f, (x + 0.35 * math.sin(TAU * u * 2 + i), y, 11.0 - 10.6 * u)))
            q = _ease(min(1.0, u / 0.08, (1 - u) / 0.08))
            S.append((f, (q, q, q)))
            Q.append((f, (a0 + sg * 360 * j / 24, 25 * math.sin(TAU * j / 24 + i), sg * 40 * math.sin(TAU * j / 24))))
        _keys(p, "location", L, "LINEAR", cyc=True)
        _keys(p, "scale", _nojump(S, U), "LINEAR", cyc=True)
        _keys(p, "rotation_euler", Q, "LINEAR", cyc=True, deg=True)





# ------------------------------------------------------------------ 목록
NAMES = ("zr_candle zr_candles2 zr_hcandle zr_c_candle zr_blaze zr_clock zr_puff zr_clouds_go zr_bell zr_fire zr_bolt zr_beam9 zr_impact zr_pour zr_return zr_spark zr_confetti zr_speed zr_wand").split()
_NS_PART = ("smoke", "spark_", "conf_")                                    # 불꽃·빛·구름·바람·색종이는 그림자를 안 만듦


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
_R90 = (-90.0, 0.0, 0.0)
SIZES = {
    "zr_candle": dict(size=(1.0, 0.8, 1.0)), "zr_candles2": dict(size=(1.9, 0.9, 1.0)), "zr_c_candle": dict(size=(4.0, 3.3, 6.0)), "zr_blaze": dict(size=(6.4, 2.0, 7.0)), "zr_clock": dict(size=(5.5, 1.2, 7.6)),
    "zr_puff": dict(size=(3.4, 5.5, 3.0)), "zr_clouds_go": dict(size=(24.0, 6.0, 14.0)), "zr_bell": dict(size=(5.0, 4.2, 5.5)), "zr_fire": dict(size=(1.5, 3.7, 1.5)), "zr_bolt": dict(size=(3.0, 0.8, 10.2)),
    "zr_beam9": dict(size=(2.3, 14.9, 2.3)), "zr_impact": dict(size=(5.0, 1.4, 5.0)), "zr_pour": dict(size=(1.5, 4.0, 1.4)), "zr_return": dict(size=(12.0, 9.0, 8.0)), "zr_spark": dict(size=(9.4, 2.0, 8.8)),
    "zr_confetti": dict(size=(10.0, 4.0, 11.0)), "zr_speed": dict(size=(7.0, 12.0, 6.0)),
    "zr_hcandle": dict(size=(0.72, 0.72, 1.45), hand=True, grip=(0.0, -0.30, -1.10), hold_rot=_R90), "zr_wand": dict(size=(0.5, 0.5, 2.2), hand=True, grip=(0.0, -0.72, -1.09), hold_rot=_R90),
}
VIEW = {"zr_candle": (10, 14), "zr_candles2": (6, 14), "zr_hcandle": (10, 8), "zr_c_candle": (6, 12), "zr_blaze": (0, 3, ((-3.3, -1, 0), (3.3, 1, 7.4))), "zr_clock": (6, 2), "zr_puff": (35, 8, ((-1.8, -5.5, -1.4), (1.8, 0.3, 1.6)), None, -3),
        "zr_clouds_go": (0, 2, ((-9, -4, 0), (9, 1, 14))), "zr_bell": (0, 2), "zr_fire": (110, 10, ((-1, -0.8, -1), (1, 3.2, 1)), None, -3), "zr_bolt": (0, 2, ((-2, -1, 0), (2, 1, 10.4))), "zr_beam9": (28, 14, ((-1.5, -14, -1.4), (1.5, 1, 1.4)), None, -3),
        "zr_impact": (0, 0, ((-3, -1, -3), (3, 1, 3)), None, -4), "zr_pour": (50, 14, ((-1, -4, -1), (1, 0, 1)), None, -3), "zr_return": (0, 8, ((-6.5, 0, 0), (6.5, 9, 9))), "zr_spark": (0, 0, ((-5, -1, 0), (5, 1, 9))), "zr_confetti": (0, 2, ((-5, -1, 0), (5, 1, 11))),
        "zr_speed": (24, 8, ((-3.6, -5, 0), (3.6, 5, 6.4))), "zr_wand": (10, 6)}

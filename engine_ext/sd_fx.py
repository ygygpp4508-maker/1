# -*- coding: utf-8 -*-
"""39편 "방패만 100개 든 기사" 효과: 쨍, 대포알, 폭발, 먼지, 빛살, 날아가는 방패, 땀, 꽃잎, 달려오는 병사들. 전부 직접 모델링 (2026-12, 상업용 OK).

proplib 의 BUILDERS / SIZES 에 합쳐 다른 소품과 똑같이 놓는다 (sd_fx_install.py).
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


def _burst(k, R, n, col, emit, inner=0.52, th=0.30, seed=2):
    """통통한 충격 별 (정면, 가운데 원점)."""
    r = random.Random(seed)
    O = []
    for i in range(2 * n):
        a = math.pi * i / n + math.pi / 2
        q = R * (r.uniform(0.86, 1.0) if i % 2 == 0 else inner)
        O.append((q * math.cos(a), q * math.sin(a)))
    return _bevel(_prism(k, O, th * R, col, "xz", 0, rough=0.7, emit=emit), 0.07 * R)


TEAL_S, CREAM_S, APRI_S, MUST_S, IRON = "#3f8c8a", "#e8d3a6", "#d98a5b", "#d0a13c", "#7d7a78"
DUST = ("#e6d6b8", "#d9c6a3", "#efe3cb")
NAVY_U, SASH = "#2f3f74", "#d9a93a"


def _once(k, name, make, n, loc, scale, rot=None, f0=1):
    """한 번 동작: loc(f), scale(f) 를 f0..n 에 한 칸씩 찍음. scale 은 숫자 또는 셋."""
    p = _pivot(k, name, (0, 0, 0), make)
    if callable(loc):
        _keys(p, "location", [(f, loc(f)) for f in range(f0, n + 1)], "LINEAR")
    else:
        p.location = loc
    S = [(f, scale(f)) for f in range(f0, n + 1)]
    _keys(p, "scale", [(f, s if isinstance(s, tuple) else (s, s, s)) for f, s in S], "LINEAR")
    if rot:
        _keys(p, "rotation_euler", [(f, rot(f)) for f in range(f0, n + 1)], "LINEAR", deg=True)
    return p


def _pop(f, a, b, c, d):
    """a 에서 자라 b 에 다 크고 c 부터 줄어 d 에 사라짐."""
    if f <= a or f >= d:
        return 0.0
    t = (f - a) / (b - a)
    s = _ease(min(1.0, t)) * (1 - _ease((f - c) / (d - c)))
    return s if s > 0.13 else 0.0                                                          # 작은 점으로 남지 않게


def _out(f, a, b, p=2.2):
    """a 에서 b 까지 빠르게 나갔다가 느려짐 (0..1)."""
    return 1 - (1 - min(1.0, max(0.0, (f - a) / (b - a)))) ** p


# ================================================================== 부딪힘
def sd_clang(k):
    """쨍 부딪는 별 (1->12: 4 에 가장 크고 12 에 사라짐. 가장 클 때 폭 4, 원점 = 부딪는 자리 가운데, 정면을 봄, 그림자 없음)."""
    for i, (R, n, col, y, inner, t0, rot) in enumerate(((2.0, 8, "#f0a24e", -0.28, 0.48, 1, 0), (1.45, 8, "#ffd764", 0.06, 0.46, 1, 22), (0.80, 7, "#fff3d2", 0.40, 0.52, 2, 8))):
        _once(k, "spark_b%d" % i, lambda q: _burst(q, R, n, col, 0.35, inner=inner, th=0.14, seed=i + 5), 12, (0, y, 0),
              lambda f: _pop(f, t0 - 0.5, t0 + 2.6, 6.5, 12) * (1 + 0.12 * math.exp(-((f - 4) / 1.2) ** 2)), lambda f: (0, rot + 1.5 * f, 0))
    for i in range(6):
        a = TAU * i / 6 + 0.35
        _once(k, "spark_c%d" % i, lambda q: _spark_shape(q, 0.40 if i % 2 else 0.30, ("#fff3d2", "#cfe6e4", "#ffd764")[i % 3], 0.35), 12,
              lambda f: (2.5 * _out(f, 1, 12) * math.cos(a), 0.5, 2.5 * _out(f, 1, 12) * math.sin(a)), lambda f: _pop(f, 1, 4, 7, 12))


# ================================================================== 대포알
def _iron_ball(k, R=0.55):
    """통통한 쇠 대포알 (가운데 원점)."""
    ob = _polar(k, lambda x, y, z: R, "#4a4a5c", nu=64, nv=32, rough=0.35)
    _paint(ob, lambda x, y, z: _ramp(((0.0, "#33334a"), (0.55, "#4f5068"), (1.0, "#8287a0")), 0.5 + 0.5 * (0.75 * z + 0.45 * x) / R), rough=0.35, emit=0.06)


def sd_ball(k):
    """대포알이 원점에서 +y 로 날아옴 (1->16, 길이 16, 가운데가 1.6 높은 포물선, 끝에서 원점 높이로 돌아와 멈춤. 지름 1.1). 지나간 자리의 통통한 꼬리 구름은 24 까지 다 사라짐 (구름은 그림자 없음)."""
    P_ = lambda u: (0.0, 16.0 * u, 6.4 * u * (1 - u))                                       # noqa: E731
    U = lambda f: min(1.0, max(0.0, (f - 1) / 15.0))                                       # noqa: E731
    _once(k, "ball", _iron_ball, 16, lambda f: P_(U(f)), lambda f: 1.0, lambda f: (-26.0 * (f - 1), 0, 0))
    for i in range(9):
        u = 0.02 + 0.80 * i / 8
        t = 1 + 15 * u + 1.2
        x, y, z = P_(u)
        s = (0.20 if i % 2 else -0.20)
        _once(k, "smoke_t%d" % i, lambda q: _puff(q, 0.50 + 0.10 * ((i * 0.618) % 1), DUST[2] if i % 2 else "#f4eee2", i + 1), 24,
              lambda f: (x + s * (1 + 0.08 * max(0, f - t)), y, z + 0.05 * max(0, f - t)), lambda f: _pop(f, t, t + 2.2, t + 3.5, min(24, t + 10)))


def sd_ballback(k):
    """대포알이 방패에 맞고 하늘로 통 튕겨 나감 (1->20, 원점 = 맞는 자리. 1~3 에 납작 눌렸다가 -y 쪽 뒤로 7, 위로 13 까지 빙글 돌며 작아져 사라지고 20~26 에 그 자리에서 별 하나가 반짝). 카메라 쪽으로 튕기면 yaw 180."""
    P_ = lambda f: (1.1 * _g(f), -0.55 - 6.5 * _g(f), 13.0 * _g(f) ** 0.85)                 # noqa: E731
    _g = lambda f: min(1.0, max(0.0, (f - 3) / 17.0)) ** 0.88                              # noqa: E731

    def S(f):
        q = 1 - 0.55 * _ease((f - 6) / 12.0)
        q *= 1 - _ease((f - 17) / 3.0)
        d = {1: 0.78, 2: 0.58, 3: 0.72, 4: 1.22, 5: 1.10}.get(f, 1.0)
        return (q / math.sqrt(d), q * d, q / math.sqrt(d))
    _once(k, "ball", _iron_ball, 20, P_, S)
    for i in range(6):
        a = TAU * i / 6 + 0.3
        _once(k, "smoke_h%d" % i, lambda q: _puff(q, 0.42, DUST[2] if i % 2 else "#f4eee2", i + 2), 15,
              lambda f: ((0.6 + 1.2 * _out(f, 1, 14)) * math.cos(a), -0.2, (0.6 + 1.2 * _out(f, 1, 14)) * math.sin(a)), lambda f: _pop(f, 1.2, 4, 6, 14))
    _once(k, "spark_s", lambda q: _spark_shape(q, 1.0, "#fff3d2", 0.45), 27, P_(20), lambda f: _pop(f, 19, 22, 23, 27))


def sd_boom(k):
    """통통한 주황·크림 폭발 구름 (1->24: 8 쯤 가장 크고 24 에 사라짐. 폭 8, 높이 8, 깊이 4, 원점 = 바닥 가운데, 구름 가운데 z 4, 그림자 없음). 주황 덩이가 먼저 부풀고 크림색 연기가 덮으며 흩어짐."""
    r = random.Random(39)
    _once(k, "spark_core", lambda q: _puff(q, 1.7, "#ffe08a", 3, emit=0.35), 14, (0, 0.6, 4.0), lambda f: _pop(f, 0.6, 4, 6, 13))
    for i in range(11):                                                                    # 주황
        a, d = TAU * i / 11 + 0.2, 1.9 if i % 2 else 2.55
        col = ("#f59a3f", "#f2803a", "#ffbe55")[i % 3]
        t0 = 0.7 + 0.12 * i
        _once(k, "spark_o%d" % i, lambda q: _puff(q, 1.25 if i % 2 else 1.05, col, i + 1, emit=0.28), 18,
              lambda f: (d * _out(f, 1, 12) * math.cos(a), 0.3 + 0.5 * (i % 2), 4.0 + d * _out(f, 1, 12) * math.sin(a)), lambda f: _pop(f, t0, t0 + 4.5, 7.5, 13))
    for i in range(14):                                                                    # 크림 연기
        a, d = TAU * i / 14, 2.9 if i % 2 else 2.1
        col, t0, R = ("#fff1d8", "#f3dfc0", "#e8cfae")[i % 3], 3.5 + 1.2 * r.random(), r.uniform(0.95, 1.25)
        _once(k, "smoke_c%d" % i, lambda q: _puff(q, R, col, i + 20, emit=0.08), 24,
              lambda f: (d * _out(f, 2, 20) * math.cos(a), -0.7 + 1.5 * ((i * 0.618) % 1), 4.0 + d * _out(f, 2, 20) * math.sin(a) * 0.98 + 0.03 * max(0, f - 8)), lambda f: _pop(f, t0, t0 + 6, 13, 21 + 3 * ((i * 0.382) % 1)))
    for i, (x, z, R) in enumerate(((0.5, 0.45, 1.35), (-0.55, -0.35, 1.3), (0.35, -0.8, 1.1))):       # 가운데가 비지 않게
        _once(k, "smoke_m%d" % i, lambda q: _puff(q, R, ("#f3dfc0", "#fff1d8", "#e8cfae")[i], i + 50, emit=0.08), 24,
              lambda f: (x * (1 + 0.5 * _out(f, 6, 22)), -0.5 - 0.3 * i, 4.0 + z * (1 + 0.5 * _out(f, 6, 22)) + 0.03 * max(0, f - 8)), lambda f: _pop(f, 5, 11, 14, 21 + i))
    for i in range(7):                                                                     # 튀는 덩이
        a = math.radians(12 + 26 * i)
        _once(k, "spark_d%d" % i, lambda q: q.sphere(0.24 if i % 2 else 0.18, (0, 0, 0), ("#ffd764", "#f59a3f")[i % 2], rough=0.8, emit=0.3), 16,
              lambda f: (3.9 * _out(f, 1, 15, 1.7) * math.cos(a), 1.4, 3.6 + 4.0 * _out(f, 1, 15, 1.7) * math.sin(a) - 0.010 * (f - 1) ** 2), lambda f: _pop(f, 1, 4, 11, 15))


# ================================================================== 먼지, 연기, 고리
def sd_puff(k):
    """먼지 구름 (1->16, 바닥에서 양옆으로 퍼지며 폭 4.4, 높이 1.8, 원점 = 바닥 가운데, 그림자 없음)."""
    for i in range(9):
        s = (i - 4) / 4.0
        R = 0.62 - 0.16 * abs(s) + 0.10 * ((i * 0.618) % 1)
        y, h = 0.45 * math.cos(2.4 * i), 0.55 + 0.75 * (1 - abs(s)) * ((i * 0.382) % 1)
        t0 = 0.6 + 1.6 * ((i * 0.618) % 1)
        sc = lambda f: _pop(f, t0, t0 + 4, 8, 14 + 2 * ((i * 0.5) % 1)) * (0.8 + 0.25 * _out(f, 1, 14))        # noqa: E731
        _once(k, "smoke_p%d" % i, lambda q: _puff(q, R, DUST[i % 3], i + 1), 16,
              lambda f: (1.75 * s * _out(f, 1, 13), y, 0.10 + 0.80 * R * sc(f) + h * _out(f, 2, 15)), sc)


def sd_smoke(k):
    """대포 연기 (1->24, 원점 = 포구. +y 로 3.6 뿜어 나와 둥글게 퍼지다 위로 1.6 떠오르며 사라짐, 끝 폭 4, 그림자 없음). 앞 3칸에 작은 주황 불꽃별."""
    r = random.Random(4)
    _once(k, "spark_f", lambda q: _burst(q, 1.15, 8, "#ffb04d", 0.35, inner=0.55, th=0.18), 8, (0, 0.45, 0), lambda f: _pop(f, 0.5, 2.6, 3.5, 7.5))
    for i in range(13):
        a, w, d = 2.4 * i, 0.35 + 1.25 * (i / 12.0), 3.5 - 2.6 * (i / 12.0)
        t0, R = 0.8 + 0.28 * i, r.uniform(0.62, 0.9)
        col = ("#f2ece2", "#dcd6d0", "#cbc6c6")[i % 3]
        _once(k, "smoke_s%d" % i, lambda q: _puff(q, R, col, i + 1), 24,
              lambda f: (w * _out(f, t0, 20) * math.cos(a), 0.2 + d * _out(f, t0, 14, 2.6), w * 0.85 * _out(f, t0, 20) * math.sin(a) + 1.6 * _ease((f - 6) / 18.0)), lambda f: _pop(f, t0, t0 + 6, 13, 21 + 3 * ((i * 0.618) % 1)))


def sd_ring(k):
    """발밑에서 퍼지는 흙먼지 고리 (1->20, 반지름 0.9 에서 3.6 으로, 덩이 높이 0.9, 바닥에서 0.08 위, 원점 = 발밑, 그림자 없음)."""
    n = 16
    for i in range(n):
        a = TAU * i / n + 0.12 * math.sin(5 * i)
        R, q0 = 0.46 + 0.14 * ((i * 0.618) % 1), 0.92 + 0.16 * ((i * 0.382) % 1)
        sc = lambda f: _pop(f, 0.6, 5, 9, 17 + 3 * ((i * 0.618) % 1))                     # noqa: E731
        _once(k, "smoke_r%d" % i, lambda q: _puff(q, R, DUST[i % 3], i + 1), 20,
              lambda f: (q0 * (0.9 + 2.6 * _out(f, 1, 18)) * math.cos(a), q0 * (0.9 + 2.6 * _out(f, 1, 18)) * math.sin(a), 0.08 + 1.12 * R * 0.8 * sc(f)), lambda f: (sc(f), sc(f), 0.8 * sc(f)))


# ================================================================== 빛살판
def _raypanel(k, cols, emit):
    """뒤에 세우는 빛살판: 톱니 둘레 판, 넓어지는 갈래, 가운데 별 세 겹 (겹 사이 0.2)."""
    def edge(n, W, H, inner, s0=0.0):                                                      # 굵은 톱니 둘레
        return [(W * g * math.sin(TAU * (i + s) / n), H * g * math.cos(TAU * (i + s) / n)) for i in range(n) for s, g in ((s0 - 0.42, inner), (s0 - 0.08, 1.0), (s0 + 0.08, 1.0), (s0 + 0.42, inner))]

    def wedges(n, W, H):                                                                   # 가운데에서 바깥으로 넓어지는 갈래
        O = []
        for i in range(n):
            O += [(W * g * math.sin(TAU * (i + s) / n), H * g * math.cos(TAU * (i + s) / n)) for s, g in ((-0.42, 0.16), (-0.25, 0.86), (-0.20, 0.90), (0, 0.905), (0.20, 0.90), (0.25, 0.86), (0.42, 0.16))]
        return O
    for i, (O, col) in enumerate(((edge(18, 6.5, 7.5, 0.88), cols[0]), (wedges(18, 6.5, 7.5), cols[1]), (edge(18, 2.5, 2.9, 0.86), cols[2]))):
        p = _pivot(k, "spark_l%d" % i, (0, 0.2 * i, 5.5), lambda q: _bevel(_prism(q, O, 0.10, col, "xz", 0, rough=0.9, emit=emit), 0.03))
        S = []
        for f in range(1, 11):
            u = min(1.0, max(0.0, (f - 1 - 0.8 * i) / (9.0 - 0.8 * i)))
            v = _ease(u / 0.7) * 1.06 - 0.06 * _ease((u - 0.7) / 0.3)
            S.append((f, (v, 1.0 if v else 0.0, v)))
        _keys(p, "scale", S, "LINEAR")


def sd_flash(k):
    """인물 뒤에서 퍼지는 크림색 빛살판 (1->10 뒤 버팀, 폭 13, 높이 15, 깊이 0.5, 원점 = 바닥 가운데. 빛의 가운데 z 5.5 라 원래 z -2~13 중 아래 2 는 바닥에 묻힘, 정면을 봄, 그림자 없음). 인물보다 2 이상 뒤에."""
    _raypanel(k, ("#e9bf78", "#f3d79c", "#fae8bf"), 0.10)


def sd_flash2(k):
    """sd_flash 와 같은 모양의 남보라 빛살판 (1->10 뒤 버팀, 폭 13, 높이 15, 빛의 가운데 z 5.5)."""
    _raypanel(k, ("#3f3a78", "#575098", "#776fbb"), 0.12)


# ================================================================== 날아가는 방패
def _shield(k, col):
    """통일 규격 방패 (가운데 원점, 지름 2.6, 두께 0.28, 앞면 +y, 회갈색 쇠테, 쇠꼭지)."""
    P_ = [(0, -0.12), (0.7, -0.12), (1.20, -0.14), (1.24, 0.02), (1.20, 0.10), (0.7, 0.14), (0, 0.16)]
    q = _pivot(k, "face", (0, 0, 0), lambda e: (_paint(_lathe(e, _curve(P_, 5), col, sides=96, rough=0.75), lambda x, y, z: _mix3(col, abs(((x + 1.3) / 0.52) % 1 - 0.5)), rough=0.75, emit=0.03),
                                                e.torus(1.21, 0.09, (0, 0, 0), IRON, seg=96, ring=18, rough=0.4), e.sphere(0.25, (0, 0, 0.15), IRON, rough=0.35)), rot=(-90, 0, 0))
    for i in range(4):
        a = TAU * i / 4 + TAU / 8
        k.sphere(0.075, (1.21 * math.cos(a), 0.085, 1.21 * math.sin(a)), "#a39d96", rough=0.35)
    return q


def _mix3(col, t):
    """널판 다섯 장이 은근히 보이게: 이음매 쪽만 조금 어둡게 (선이 아닌 부드러운 그늘)."""
    c = _rgb(col)
    s = 1.0 - 0.22 * _ease((t - 0.22) / 0.28)
    return tuple(v * s for v in c[:3])


def sd_flyshield(k):
    """방패 세 장이 빙글빙글 날아감 (1->24, 원점 = 바닥 가운데. (0, 0, 3)쯤에서 튕겨 나와 폭 12, 높이 9 로 갈라지며 멀어지고 19~24 에 작아져 사라짐). 방패 지름 2.6, 안 깨짐."""
    for i, (x1, y1, z1, col, sp, ax) in enumerate(((5.2, -1.0, 7.6, TEAL_S, 1.6, 1), (-5.4, 0.4, 6.4, MUST_S, -1.8, 1), (0.9, -2.6, 9.0, APRI_S, 1.4, 0))):
        x0, z0 = (0.9, -0.9, 0.0)[i], (2.9, 2.6, 4.4)[i]
        U = lambda f: _out(f, 1 + i, 24, 1.35)                                             # noqa: E731
        _once(k, "shield%d" % i, lambda q: _shield(q, col), 24,
              lambda f: (x0 + (x1 - x0) * U(f), 0.8 * (i - 1) + (y1 - 0.8 * (i - 1)) * U(f), z0 + (z1 - z0) * U(f) + 1.8 * math.sin(math.pi * U(f)) * (0.6 if ax else 0.2)),
              lambda f: (1 - 0.25 * U(f)) * (1 - _ease((f - 18.5) / 5.5)),
              lambda f: ((18 if ax else -360 * sp * U(f)), (360 * sp * U(f) if ax else 0), (32 * sp * math.sin(TAU * U(f)) if ax else 20)))


# ================================================================== 바람 줄, 땀, 하품
def sd_speed(k):
    """굵은 바람 줄 (1->14 한 번, 앞에서 뒤로 -y 9 만큼 흐름, 인물 양옆 x 2.2~4.4 에만, 높이 0.8~6, 원점 = 발밑, 그림자 없음). 옆으로 달리면 yaw 를 인물과 같게."""
    for i in range(12):
        s = 1 if i % 2 else -1
        x, z, t0 = s * (2.2 + 2.2 * ((i * 0.618) % 1)), 0.9 + 5.0 * ((i * 5) % 12) / 11.0, 0.5 + 4.0 * ((i * 0.382) % 1)
        L_ = 2.4 + 0.8 * ((i * 0.27) % 1)
        _once(k, "smoke_l%d" % i, lambda q: _stube(q, [(0, L_ * (0.5 - t), 0) for t in [j / 10 for j in range(11)]], [0.02 + 0.12 * math.sin(math.pi * (0.04 + 0.92 * j / 10)) ** 0.7 for j in range(11)], "#fff6e4" if i % 3 else "#cfe6e4", n=3, sides=18, rough=1.0, emit=0.25), 14,
              lambda f: (x, 4.8 - 9.0 * min(1, max(0, (f - t0) / 9.2)), z), lambda f: _pop(f, t0, t0 + 2.4, t0 + 6.4, t0 + 9.3))


def sd_sweat(k):
    """머리 위로 튀는 땀방울 (48 반복, 한 번에 여섯 방울씩 24마다, 폭 3, 높이 1.5, 원점 = 정수리, 그림자 없음)."""
    for i in range(6):
        s = 1 if i < 3 else -1
        a = math.radians((28, 52, 76)[i % 3])
        v, dl = (1.0, 1.0, 0.92)[i % 3], (i * 0.618) % 1 * 0.12
        p = _pivot(k, "spark_w%d" % i, (0, 0.25, 0), lambda q: _drop3(q, 0.15 if i % 3 else 0.18, "#79cdf2"))
        L, S, R_, U = [], [], [], []
        for j in range(49):
            u = ((j % 24) / 24.0 - dl) % 1.0
            t = min(1.0, u / 0.72)
            U.append(u)
            x, z = s * (0.35 + 1.15 * t) * math.cos(a) * v * 1.12, 0.10 + 2.6 * math.sin(a) * t * (1 - 0.52 * t) * v + 0.05
            vz, vx = 2.6 * math.sin(a) * (1 - 1.04 * t), 1.29 * math.cos(a)
            L.append((1 + j, (x, 0.25, min(z, 1.38))))
            q = _ease(u / 0.14) * (1 - _ease((u - 0.52) / 0.20))
            S.append((1 + j, (q, q, q)))
            R_.append((1 + j, (0, 180 + s * math.degrees(math.atan2(vx, vz)), 0)))
        _keys(p, "location", L, "LINEAR", cyc=True)
        _keys(p, "scale", _nojump(S, U), "LINEAR", cyc=True)
        _keys(p, "rotation_euler", R_, "LINEAR", cyc=True, deg=True)


def sd_zzz(k):
    """하품 방울 (48 반복, 원점 = 입 앞. 동그란 물빛 방울 셋이 차례로 부풀어 화면 왼쪽(+x) 위로 1.2, 2.6 떠오르다 사라짐, 그림자 없음). 반대쪽은 scale 대신 yaw 180 말고 delay 로 조절."""
    for i in range(3):
        def bub(q):
            R = 0.34
            ob = _polar(q, lambda x, y, z: R, "#cfe9f5", nu=48, nv=24, rough=0.3)
            _paint(ob, lambda x, y, z: _ramp(((0.0, "#8cc6e2"), (0.6, "#c4e5f4"), (1.0, "#eef9ff")), 0.5 + 0.5 * z / R), rough=0.3, emit=0.12)
            q.sphere(1.0, (0.12, 0.29, 0.13), "#ffffff", scale=(0.085, 0.06, 0.065), rough=0.4, emit=0.2)
        p = _pivot(k, "spark_z%d" % i, (0, 0, 0), bub)
        L, S, U = [], [], []
        for j in range(49):
            u = ((j % 48) / 48.0 + i / 3.0) % 1.0
            U.append(u)
            L.append((1 + j, (0.15 + 1.05 * u + 0.12 * math.sin(TAU * u * 1.5), 0.2, 0.05 + 2.5 * u)))
            q = (0.35 + 0.95 * _ease(u / 0.75)) * _ease(u / 0.12) * (1 - _ease((u - 0.90) / 0.10))
            w = 0.05 * math.sin(TAU * 4 * j / 48.0)
            S.append((1 + j, (q * (1 + w), q, q * (1 - w))))
        _keys(p, "location", L, "LINEAR", cyc=True)
        _keys(p, "scale", _nojump(S, U), "LINEAR", cyc=True)


# ================================================================== 흩날리는 것
def _petal(k, L=0.62, W=0.30, col="#f7b92e"):
    """도톰하고 살짝 휜 해바라기 꽃잎 (가운데 원점)."""
    n, m = 14, 9
    V, F = [], []
    for sd in (1, -1):
        for i in range(n + 1):
            t = i / n
            w = W * math.sin(math.pi * min(1.0, 0.04 + 0.94 * t)) ** 0.75 * (1.05 - 0.35 * t)
            for j in range(m):
                v = -1 + 2 * j / (m - 1)
                V.append((w * v, sd * 0.045 * math.sqrt(max(0.0, 1 - v * v)) + 0.16 * (2 * t - 1) ** 2 * L + 0.10 * abs(v) ** 2 * W, L * (t - 0.5) * 2 * 0.5 * 1.6))
    N = (n + 1) * m
    for i in range(n):
        for j in range(m - 1):
            a = i * m + j
            F += [(a, a + m, a + m + 1, a + 1), (N + a, N + a + 1, N + a + m + 1, N + a + m)]
        F += [(i * m, N + i * m, N + (i + 1) * m, (i + 1) * m), (i * m + m - 1, (i + 1) * m + m - 1, N + (i + 1) * m + m - 1, N + i * m + m - 1)]
    F += [tuple(range(m)) + tuple(N + j for j in range(m - 1, -1, -1)), tuple(n * m + j for j in range(m - 1, -1, -1)) + tuple(N + n * m + j for j in range(m))]
    ob = _mesh(k, V, F, col, 0.8)
    return _paint(ob, lambda x, y, z: _ramp(((0.0, "#e8932a"), (0.4, "#f9bd33"), (1.0, "#ffd95c")), z / (1.6 * L) + 0.5), rough=0.8, emit=0.15)


def _drift(k, name, n, make, W, H, Y0, Y1, dx, seed, tilt):
    """위에서 흔들리며 내려오는 조각 n 개 (48 반복)."""
    r = random.Random(seed)
    for i in range(n):
        p = _pivot(k, "%s_%d" % (name, i), (0, 0, 0), lambda q: make(q, i, r))
        x, y, ph = -W / 2 + W * ((i * 7 % n) + r.uniform(0.15, 0.85)) / n, r.uniform(Y0, Y1), (i + r.uniform(0.1, 0.9)) / n
        a0, sg = r.uniform(0, 360), 1 if i % 2 else -1
        L, S, Q, U = [], [], [], []
        for j in range(25):
            u = ((j % 24) / 24 + ph) % 1.0
            U.append(u)
            L.append((1 + 2 * j, (x + dx * (u - 0.5) + 0.45 * math.sin(TAU * u * 2 + i), y, H - (H - 0.4) * u)))
            q = _ease(min(1.0, u / 0.08, (1 - u) / 0.08))
            S.append((1 + 2 * j, (q, q, q)))
            Q.append((1 + 2 * j, (a0 + sg * 360 * j / 24, tilt * math.sin(TAU * j / 24 + i), sg * 1.6 * tilt * math.sin(TAU * j / 24))))
        _keys(p, "location", L, "LINEAR", cyc=True)
        _keys(p, "scale", _nojump(S, U), "LINEAR", cyc=True)
        _keys(p, "rotation_euler", Q, "LINEAR", cyc=True, deg=True)


def sd_petals(k):
    """해바라기 꽃잎 24장이 인물 뒤에서 흩날림 (48 반복, 폭 13, 높이 0.4~12, 깊이 y -4.5~-1.2, 원점 = 인물 발밑, 그림자 없음)."""
    _drift(k, "conf_p", 24, lambda q, i, r: _petal(q, r.uniform(0.66, 0.82), r.uniform(0.30, 0.37)), 11.6, 12.0, -4.5, -1.2, 1.4, 8, 35)


def sd_confetti(k):
    """굵은 색종이 30장 (48 반복, 폭 13, 높이 0.4~12, 깊이 y -2~2, 원점 = 바닥 가운데, 그림자 없음)."""
    cols = (TEAL_S, "#f3dca6", "#e8835a", "#f0b63a", "#4f63a8")
    _drift(k, "conf_c", 30, lambda q, i, r: q.box((r.uniform(0.44, 0.56), 0.07, r.uniform(0.56, 0.74)), (0, 0, 0), cols[i % 5], rough=0.7, emit=0.15, bevel=0.012), 12.4, 12.0, -2.0, 2.0, 0.0, 12, 25)


def sd_ember(k):
    """느린 불티 18개 (48 반복, 굵은 불씨 덩이가 천천히 떠오름, 폭 12, 높이 0.6~10, 깊이 y -3~1.5, 원점 = 바닥 가운데, 그림자 없음)."""
    r = random.Random(21)
    for i in range(18):
        R = r.uniform(0.16, 0.25)
        col = ("#ffa53d", "#ff8636", "#ffc95e")[i % 3]
        p = _pivot(k, "spark_e%d" % i, (0, 0, 0), lambda q: _polar(q, lambda x, y, z: R * (1 + 0.35 * max(0.0, z) ** 2), col, nu=28, nv=16, rough=0.9, emit=0.5))
        x, y, z0, ph = -5.8 + 11.6 * ((i * 7 % 18) + r.random()) / 18, r.uniform(-3.0, 1.5), 0.6 + 6.0 * ((i * 5 + i // 6 * 3) % 18) / 17.0, (i * 0.618) % 1
        L, S, U = [], [], []
        for j in range(25):
            u = ((j % 24) / 24 + ph) % 1.0
            U.append(u)
            L.append((1 + 2 * j, (x + 0.40 * math.sin(TAU * u + i), y, z0 + 3.2 * u)))
            q = _ease(min(1.0, u / 0.22, (1 - u) / 0.30))
            S.append((1 + 2 * j, (q, q, q)))
        _keys(p, "location", L, "LINEAR", cyc=True)
        _keys(p, "scale", _nojump(S, U), "LINEAR", cyc=True)


# ================================================================== 달려오는 병사들
def _soldier(k, i, r):
    """남색 병사 인형 (키 약 4.4, 앞 +y, 발밑 원점, 제자리 달리기 24 반복). 점 눈과 벌린 입."""
    skin = ("#f0c39a", "#e0a878", "#f5d0ac", "#c98d62")[i % 4]
    hair = ("#4a2f22", "#2b2430", "#b87a3a", "#7a3b26", "#d9b36a")[(i * 3) % 5]
    ph = ((i * 0.618) % 1)

    def body(q):
        q.box((1.30, 0.78, 1.45), (0, 0, 2.15), NAVY_U, rough=0.85, bevel=0.16)
        q.box((1.40, 0.88, 0.26), (0, 0, 1.72), SASH, rough=0.8, bevel=0.08)
        q.box((1.06, 0.92, 0.94), (0, 0.04, 3.42), skin, rough=0.8, bevel=0.22)
        for s in (1, -1):
            q.sphere(1.0, (s * 0.24, 0.50, 3.50), "#2a2024", scale=(0.075, 0.05, 0.115), rough=0.4)
            _pivot(q, "brow", (s * 0.25, 0.51, 3.72), lambda e: e.box((0.26, 0.08, 0.075), (0, 0, 0), hair, rough=0.9, bevel=0.03), rot=(0, s * 16, 0))
        q.sphere(1.0, (0, 0.485, 3.20), "#7a2f33", scale=(0.17, 0.055, 0.11), rough=0.7)
        if i % 3 == 0:                                                                     # 둥근 냄비 투구
            _crisp(_lathe(q, _curve([(0.80, 3.74), (0.82, 3.80), (0.70, 3.88), (0.66, 4.10), (0.50, 4.34), (0.0, 4.44)], 5), "#8b8f9c", sides=48, rough=0.4), 60)
        else:
            _blob(q, [(0, -0.08, 3.82, 0.60, 0.54, 0.34), (0, -0.36, 3.50, 0.52, 0.24, 0.42), (0.30, 0.22, 3.92, 0.28, 0.26, 0.20), (-0.26, 0.24, 3.94, 0.30, 0.26, 0.20), (0.06, 0.0, 4.08, 0.34, 0.34, 0.20)], hair, voxel=0.06, smooth=3, rough=0.9)
        for s in (1, -1):
            up = s < 0

            def arm(e):
                e.box((0.42, 0.46, 1.02), (0, 0, -0.44), NAVY_U, rough=0.85, bevel=0.12)
                e.box((0.40, 0.44, 0.34), (0, 0, -1.08), skin, rough=0.8, bevel=0.12)
                if up:                                                                     # 오른손의 뭉툭한 창
                    e.cyl(0.085, 3.0, (0, 0.30, -1.08), "#8a6038", rot=(90, 0, 0), sides=18, rough=0.8, bevel=0.0)
                    _pivot(e, "tip", (0, 1.78, -1.08), lambda g: _lathe(g, [(0, 0), (0.13, 0), (0.19, 0.14), (0.10, 0.42), (0, 0.56)], "#a9afbb", sides=24, rough=0.35), rot=(-90, 0, 0))
            a = _pivot(q, "arm", (s * 0.90, 0, 2.72), arm, rot=(0, -s * 5, 0))
            if up:
                _cyc(a, "rotation_euler", lambda u: (112 + 10 * _sin(u, 2, ph), 6, 0), 24, deg=True)
            else:
                _cyc(a, "rotation_euler", lambda u: (10 + 48 * _sin(u, 2, ph), -6, 0), 24, deg=True)
    b = _pivot(k, "body", (0, 0, 0), body, rot=(-9, 0, 0))
    _cyc(b, "location", lambda u: (0, 0, 0.10 + 0.13 * abs(math.sin(TAU * (u + ph / 2.0) * 2))), 24)
    for s in (1, -1):
        g = _pivot(k, "leg", (s * 0.34, 0, 1.58), lambda e: (e.box((0.52, 0.56, 1.00), (0, 0, -0.45), "#4b3a33", rough=0.85, bevel=0.12), e.box((0.56, 0.78, 0.40), (0, 0.10, -1.22), "#33262a", rough=0.7, bevel=0.12)))
        _cyc(g, "rotation_euler", lambda u: (-4 + s * 40 * _sin(u, 2, ph), 0, 0), 24, deg=True)
        _cyc(g, "location", lambda u: (s * 0.34, 0, 1.66 + 0.16 * max(0.0, s * math.cos(TAU * (2 * u + ph)))), 24)


def sd_crowd_run(k):
    """남색 병사 스무 명이 +y 로 우르르 달려옴 (제자리 달리기 24 반복, 폭 14, 깊이 9.5, 키 4.4, 원점 = 무리 가운데 바닥). 다가오는 이동은 장면의 path 로. 옆 사람과 부딪치지 않게 자리와 발이 저마다 다름."""
    r = random.Random(100)
    n = 0
    for row in range(4):
        for j in range(5):
            x = (j - 2) * 2.62 + (0.62 if row % 2 else -0.62) + r.uniform(-0.12, 0.12)
            y = 3.9 - 2.6 * row + r.uniform(-0.2, 0.2)
            i = n
            _pivot(k, "man%d" % n, (x, y, 0), lambda q: _soldier(q, i, r), rot=(0, 0, r.uniform(-5, 5)), scale=r.uniform(0.94, 1.04))
            n += 1


# ------------------------------------------------------------------ 목록
NAMES = ("sd_clang sd_ball sd_ballback sd_boom sd_puff sd_flash sd_flash2 sd_flyshield sd_speed sd_sweat sd_zzz sd_petals sd_confetti sd_smoke sd_crowd_run sd_ember sd_ring").split()
_NS_PART = ("smoke", "spark_", "conf_")                                    # 연기·빛·땀·꽃잎·색종이는 그림자를 안 만듦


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
    "sd_clang": dict(size=(4.0, 1.0, 4.0)), "sd_ball": dict(size=(1.4, 17.0, 2.8)), "sd_ballback": dict(size=(3.6, 8.0, 14.0)), "sd_boom": dict(size=(8.0, 4.0, 8.0)), "sd_puff": dict(size=(4.4, 1.8, 1.8)),
    "sd_flash": dict(size=(13.0, 0.6, 15.0)), "sd_flash2": dict(size=(13.0, 0.6, 15.0)), "sd_flyshield": dict(size=(12.0, 4.0, 9.0)), "sd_speed": dict(size=(9.0, 11.0, 6.0)), "sd_sweat": dict(size=(3.0, 0.5, 1.5)),
    "sd_zzz": dict(size=(1.7, 0.8, 3.0)), "sd_petals": dict(size=(13.0, 3.6, 12.0)), "sd_confetti": dict(size=(13.0, 4.0, 12.0)), "sd_smoke": dict(size=(4.0, 5.0, 4.4)), "sd_crowd_run": dict(size=(14.0, 10.5, 4.6)),
    "sd_ember": dict(size=(12.0, 4.5, 10.0)), "sd_ring": dict(size=(8.0, 8.0, 1.0)),
}
VIEW = {"sd_clang": (0, 0, ((-2.6, -1, -2.6), (2.6, 1, 2.6)), None, -4), "sd_ball": (62, 10, ((-1, -1, -1), (1, 16, 2.6)), None, -3), "sd_ballback": (20, 0, ((-2, -7, -2), (2.5, 0, 14)), None, -4), "sd_boom": (0, 2, ((-4.6, -1, 0), (4.6, 1, 8.8))),
        "sd_puff": (0, 6, ((-2.6, -1, 0), (2.6, 1, 2.6))), "sd_flash": (0, 1, ((-6.6, -1, 0), (6.6, 1, 13.2))), "sd_flash2": (0, 1, ((-6.6, -1, 0), (6.6, 1, 13.2))), "sd_flyshield": (0, 1, ((-6.4, -1, 0), (6.4, 1, 10))),
        "sd_speed": (18, 6, ((-4.6, -5, 0), (4.6, 5, 6.4))), "sd_sweat": (0, 0, ((-1.7, -0.5, -0.4), (1.7, 0.5, 1.8)), None, -2), "sd_zzz": (0, 0, ((-0.6, -0.5, -0.4), (1.8, 0.5, 3.0)), None, -2), "sd_petals": (0, 1, ((-6.6, -4, 0), (6.6, -1, 12.4))),
        "sd_confetti": (0, 1, ((-6.6, -1, 0), (6.6, 1, 12.4))), "sd_smoke": (55, 10, ((-2.2, 0, -2.2), (2.2, 5, 3.6)), None, -4), "sd_crowd_run": (0, 12, ((-7.4, -5, 0), (7.4, 5, 5))), "sd_ember": (0, 1, ((-6.2, -1, 0), (6.2, 1, 10.4))), "sd_ring": (0, 24, ((-4, -4, 0), (4, 4, 1.2)))}

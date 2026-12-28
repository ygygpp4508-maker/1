# -*- coding: utf-8 -*-
"""40편 "도둑 100명이 갇힌 금고" 무대 소품과 손 소품. 전부 직접 모델링 (2026-12, 상업용 OK).
완전 오리지널: 지어낸 동화풍 금고와 도둑 살림. 실제 작품·상표를 닮지 않음. 글자 없음.

kingdom_props 끝에서 BUILDERS / SIZES 에 합쳐 proplib 에서 쓴다 (vt_props_install.py).
바닥 z = 0, 앞 = +y (카메라 쪽), 캐릭터 키 약 5. 앞에서 보면 +x 가 화면 왼쪽. 장면 첫 프레임 = 1.

반짝임(z-fighting) 방지: 같은 방향 면은 0.04 이상 띄우거나 둥근 면으로. 가는 선·촘촘한 무늬·반투명 재질 없음. 사라짐은 크기 0.
"""
import math
import random

import fk_props as F
import game_props as G
import tw_props as T

_plate, _prism, _round_rect, _lathe, _mesh = F._plate, F._prism, F._round_rect, F._lathe, F._mesh
_keys, _pivot, _cyc, _ease = F._keys, F._pivot, F._cyc, F._ease
_curve, _stube, _blob, _crisp, _bevel, _ramp, _paint, _polar, _noise, _steam = F._curve, F._stube, F._blob, F._crisp, F._bevel, F._ramp, F._paint, F._polar, F._noise, F._steam
_box_b = F._box_b
TAU = 2 * math.pi

# ------------------------------------------------------------------ 색
STEEL, STEEL_DK, STEEL_HI = "#2f7378", "#1f5358", "#4b979a"
BRASS, BRASS_DK, BRASS_HI = "#d9a441", "#a87424", "#f3cd77"
WOOD, WOOD_DK, WOOD_HI = "#a8693d", "#7a4526", "#cc925c"
LINEN, LINEN_DK, LINEN_IN = "#c79a63", "#96693c", "#5c3d24"
ROPE = "#ecd3a0"
NAVY, NAVY_HI = "#26365f", "#3a4f86"
CREAM, BUN, BUN_DK = "#fbf0d6", "#f7e6c8", "#cf9f66"
WINE, PEA, LAV, LAV_DK = "#8d3047", "#8fae52", "#b7a0dc", "#8f78bb"
AMBER = "#ffc25a"
WCOL = ("#b5533c", "#3f8f8c", "#e0ae3f", "#7a4f9a", "#4d6fb0", "#8a5a35", "#d9798a", "#5e9250")


# ================================================================== 도우미
def _shape_wave(ob, fn, amp_name="w"):
    """fn(x, y, z) -> (cos 몫 xyz, sin 몫 xyz): 48프레임에 한 바퀴 도는 물결을 모양 키 두 개로 (이음매 없음)."""
    ob.shape_key_add(name="base")
    co = [v.co.copy() for v in ob.data.vertices]
    for q in (0, 1):
        kb = ob.shape_key_add(name=amp_name + str(q), from_mix=False)
        kb.slider_min, kb.slider_max = -1.0, 1.0
        for i, c in enumerate(co):
            d = fn(*c)[q]
            kb.data[i].co = (c.x + d[0], c.y + d[1], c.z + d[2])
        for j in range(25):
            a = TAU * (j % 24) / 24
            kb.value = math.cos(a) if q == 0 else math.sin(a)
            kb.keyframe_insert("value", frame=1 + 2 * j)
    T._interp(ob.data.shape_keys, "LINEAR", True)


def _sheet(k, P, th, col, rough=0.95, emit=0.0):
    """P[j][i] = (x, y, z) 격자 -> 두께 th 의 천 (테두리는 둥글게 닫음)."""
    from mathutils import Vector
    m, n = len(P), len(P[0])
    Q = [[Vector(p) for p in r] for r in P]
    V, Fc = [], []
    N = []
    for j in range(m):
        r = []
        for i in range(n):
            a = Q[j][min(n - 1, i + 1)] - Q[j][max(0, i - 1)]
            b = Q[min(m - 1, j + 1)][i] - Q[max(0, j - 1)][i]
            r.append(a.cross(b).normalized())
        N.append(r)
    for sg in (1, -1):
        for j in range(m):
            for i in range(n):
                e = min(i, n - 1 - i, j, m - 1 - j)
                h = th / 2 * (0.35 if e == 0 else (0.85 if e == 1 else 1.0))
                V.append(tuple(Q[j][i] + N[j][i] * h * sg))
    o = m * n
    for j in range(m - 1):
        for i in range(n - 1):
            a = j * n + i
            Fc += [(a, a + 1, a + n + 1, a + n), (o + a, o + a + n, o + a + n + 1, o + a + 1)]
    B = list(range(n)) + [j * n + n - 1 for j in range(1, m)] + [(m - 1) * n + i for i in range(n - 2, -1, -1)] + [j * n for j in range(m - 2, 0, -1)]
    Fc += [(B[i], o + B[i], o + B[(i + 1) % len(B)], B[(i + 1) % len(B)]) for i in range(len(B))]
    return _crisp(_mesh(k, V, Fc, col, rough, emit), 75)


def _rgb(c):
    return _ramp([(0, c)], 0)


def _mix(a, b, q):
    q = min(1.0, max(0.0, q))
    return tuple(u + (v - u) * q for u, v in zip(_rgb(a), _rgb(b)))


# ================================================================== 지갑
def _wallet(k, kind, col, s=1.0):
    """통통한 지갑 하나 (원점 = 가운데, 납작하게 누움, 앞 = +y). kind 0 접는 지갑, 1 똑딱 동전 지갑, 2 긴 지갑, 3 끈 주머니."""
    dk = "#5b3a26" if kind != 1 else BRASS
    if kind in (0, 2):
        w, d = ((0.92, 0.70) if kind == 0 else (1.20, 0.58))
        w, d = w * s, d * s
        _bevel(_prism(k, _round_rect(w, d, 0.13 * s, 6), 0.13 * s, col, "xy", -0.075 * s, rough=0.6), 0.045 * s)
        _bevel(_prism(k, _round_rect(w * 0.93, d * 0.88, 0.10 * s, 6), 0.09 * s, CREAM, "xy", 0.005 * s, rough=0.9), 0.02 * s)
        _bevel(_prism(k, _round_rect(w, d, 0.13 * s, 6), 0.13 * s, col, "xy", 0.085 * s, rough=0.6), 0.045 * s)
        _bevel(_prism(k, [(x * 1.0, y + 0.30 * d) for x, y in _round_rect(0.24 * s, 0.56 * d, 0.09 * s, 6)], 0.10 * s, dk, "xy", 0.155 * s, rough=0.6), 0.03 * s)
        k.sphere(1.0, (0, 0.14 * d, 0.205 * s), BRASS_HI, scale=(0.075 * s, 0.075 * s, 0.045 * s), rough=0.3)
    elif kind == 1:
        _polar(k, lambda a, b, c: s / math.sqrt((a / 0.44) ** 2 + (b / 0.38) ** 2 + (c / 0.20) ** 2), col, (0, -0.06 * s, 0), 56, 28, rough=0.75)
        _stube(k, [(-0.36 * s, 0.10 * s, 0), (-0.24 * s, 0.27 * s, 0), (0, 0.34 * s, 0), (0.24 * s, 0.27 * s, 0), (0.36 * s, 0.10 * s, 0)], 0.075 * s, BRASS, n=8, sides=16, rough=0.3)
        for q in (1, -1):
            k.sphere(1.0, (0.07 * q * s, 0.44 * s, 0.03 * q * s), BRASS_HI, scale=(0.085 * s,) * 3, rough=0.3)
    else:
        _polar(k, lambda a, b, c: s / math.sqrt((a / 0.38) ** 2 + (b / 0.42) ** 2 + (c / 0.25) ** 2) * (1 + 0.05 * math.cos(7 * math.atan2(c, a)) * max(0.0, b)), col, (0, -0.10 * s, 0), 64, 32, rough=0.9)
        _stube(k, [(0, 0.24 * s, 0), (0, 0.36 * s, 0), (0, 0.52 * s, 0)], [0.17 * s, 0.11 * s, 0.22 * s], col, n=6, sides=20, rough=0.9)
        k.torus(0.125 * s, 0.045 * s, (0, 0.36 * s, 0), ROPE, seg=32, ring=10, rot=(90, 0, 0), rough=0.8)


# (x, y, z, 돌림, 앞뒤 기울임, 좌우 기울임, 종류, 색)
_HEAP = []


def _heap():
    """지갑 더미 자리: 아래부터 넓게, 위로 갈수록 좁게 (폭 4, 깊이 2.4, 높이 1.7)."""
    if _HEAP:
        return _HEAP
    r = random.Random(40)
    n = 0
    for lay, (cnt, rx, ry) in enumerate(((12, 1.62, 0.88), (9, 1.18, 0.62), (6, 0.74, 0.40), (3, 0.34, 0.20), (1, 0, 0))):
        for i in range(cnt):
            a = TAU * (i + 0.5 * (lay % 2)) / cnt
            _HEAP.append((rx * math.cos(a), ry * math.sin(a), 0.20 + 0.33 * lay + 0.09 * (i % 2), math.degrees(a) + 90 + r.uniform(-35, 35), r.uniform(-9, 9), r.uniform(-9, 9), (0, 1, 2, 3, 0, 3, 1)[n % 7], WCOL[(n * 3 + lay) % 8]))
            n += 1
        if lay == 0:
            for x in (-0.72, 0.0, 0.72):
                _HEAP.append((x, 0.0, 0.21, 40 * x + 10, 3, -4, 0, WCOL[int(4 + 2 * x) % 8]))
    return _HEAP


def vt_wallets(k):
    """지갑 더미 (폭 4.3, 깊이 2.8, 높이 1.8)."""
    for x, y, z, rz, a, b, kind, c in _heap():
        _pivot(k, "w", (x, y, z), lambda kk: _wallet(kk, kind, c, 1.0), rot=(a, b, rz))


# ================================================================== 자루
_CL = [(0.0, 0.0), (0.62, 0.0), (0.98, 0.10), (1.20, 0.48), (1.22, 0.95), (1.02, 1.42), (0.62, 1.80), (0.27, 2.02), (0.20, 2.12), (0.27, 2.24), (0.46, 2.44), (0.56, 2.58), (0.48, 2.60), (0.32, 2.42), (0.17, 2.24), (0.11, 2.12), (0.06, 2.02), (0.0, 2.00)]
_OP = [(0.0, 0.0), (0.66, 0.0), (1.02, 0.08), (1.24, 0.32), (1.27, 0.62), (1.20, 0.88), (1.10, 1.08), (1.06, 1.20), (1.08, 1.29), (1.16, 1.36), (1.22, 1.32), (1.24, 1.22), (1.14, 1.20), (1.03, 1.30), (0.94, 1.18), (0.92, 0.95), (0.80, 0.66), (0.0, 0.60)]


def _sack_mesh(k, s=1.0, anim=False, patch=True):
    """삼베 자루: 단면 두 벌(묶인 모양, 활짝 열린 모양)을 같은 격자로. anim 이면 1 -> 9 에 스르르 열림."""
    def smooth(P):
        a, b = P[:12], P[11:]
        return _curve(a, 5) + _curve(b, 5)[1:]
    A, B = smooth(_CL), smooth(_OP)
    n, m = 120, len(A)

    def pt(P, j, i, op):
        r, z = P[j]
        t = TAU * i / n
        u = j / (m - 1.0)
        if not op:                                            # 묶인 목 가까이만 굵은 주름
            q = _ease((z - 1.1) / 0.9) * (1 if r > 0.02 else 0)
            f = 1 + 0.085 * q * math.cos(11 * t) + 0.030 * math.sin(3 * t + 1.0) + 0.018 * math.sin(5 * t + 3 * z)
        else:
            f = 1 + 0.035 * math.sin(3 * t + 1.0) + 0.025 * math.sin(5 * t + 4 * z)
            z = z + (0.10 * math.sin(3 * t + 0.6) - 0.20 * math.sin(t)) * _ease((z - 0.5) / 0.8) * (1 if u < 0.93 else 0.0)   # 앞(+y)이 낮게 열림
        return (s * r * f * math.cos(t), s * r * f * math.sin(t), s * z)
    V = [pt(A, j, i, False) for j in range(m) for i in range(n)]
    Fc = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m - 1) for i in range(n)]
    ob = _crisp(_mesh(k, V, Fc, LINEN, 0.95), 70)
    lip = 55 / float(m) * 0 + 11 * 5                           # 단면에서 바깥이 끝나는 줄

    me = ob.data
    at = {}
    for idx in range(len(V)):
        at[idx] = idx // n
    ca = {tuple(round(c, 5) for c in v): j // n for j, v in enumerate(V)}

    def col(x, y, z):
        j = ca.get((round(x, 5), round(y, 5), round(z, 5)), 0)
        if j > lip + 4:
            return _rgb(LINEN_IN)
        t = math.atan2(y, x)
        return _mix(LINEN_DK, LINEN, 0.55 + 0.30 * math.cos(11 * t) * _ease((z / s - 1.2) / 0.7) + 0.28 * _ease(z / s / 0.7))
    _paint(ob, col, rough=0.95)
    if anim:
        ob.shape_key_add(name="base")
        kb = ob.shape_key_add(name="open", from_mix=False)
        for j in range(m):
            for i in range(n):
                kb.data[j * n + i].co = pt(B, j, i, True)
        for f in range(1, 14):
            kb.value = _ease((f - 1) / 8.0)
            kb.keyframe_insert("value", frame=f)
        T._interp(me.shape_keys, "LINEAR", False)
    return ob


def _patch(k, surf, w, col, st):
    """자루 겉면 surf(u, v) (u 는 오른쪽, v 는 위로 잰 길이) 을 따라 휜 네모 천과 굵은 바늘땀 넷."""
    from mathutils import Vector

    def at(u, v, d):
        p = Vector(surf(u, v))
        nn = (Vector(surf(u + 0.02, v)) - Vector(surf(u - 0.02, v))).cross(Vector(surf(u, v + 0.02)) - Vector(surf(u, v - 0.02))).normalized()
        return tuple(p + nn * d)
    n = 16
    P = []
    for j in range(n + 1):
        P.append([])
        for i in range(n + 1):
            u, v = -1 + 2 * i / n, -1 + 2 * j / n
            e = 1.0 - 0.10 * (abs(u) * abs(v)) ** 4             # 모서리를 살짝 둥글게
            P[-1].append(at(0.5 * w * u * e, 0.46 * w * v * e, 0.045))
    _sheet(k, P, 0.10, col)
    for a in range(4):
        c, s = math.cos(math.pi / 2 * a), math.sin(math.pi / 2 * a)
        _stube(k, [at(q * w * c, 0.92 * q * w * s, d) for q, d in ((0.36, 0.09), (0.50, 0.115), (0.64, 0.05))], 0.042, st, n=4, sides=12, rough=0.9)


def _sack_surf(ang, z0):
    """묶인 자루 겉면에서 (앞에서 본 각도 ang, 높이 z0) 둘레의 점."""
    A = _curve(_CL[:12], 5)

    def f(u, v):
        z = z0 + v
        r = next(p[0] + (q[0] - p[0]) * (z - p[1]) / (q[1] - p[1]) for p, q in zip(A[3:], A[4:]) if p[1] <= z <= q[1])
        t = math.radians(90 + ang) - u / 1.15
        q = _ease((z - 1.1) / 0.9)
        r *= 1 + 0.085 * q * math.cos(11 * t) + 0.030 * math.sin(3 * t + 1.0) + 0.018 * math.sin(5 * t + 3 * z)
        return (r * math.cos(t), r * math.sin(t), z)
    return lambda u, v: f(-u, v)


def _tie(k, s=1.0, z=2.12):
    """자루 목의 굵은 끈과 매듭 (원점 = 목 가운데 z)."""
    k.torus(0.235 * s, 0.085 * s, (0, 0, z * s), ROPE, seg=48, ring=14, rough=0.8)
    k.sphere(1.0, (0, 0.30 * s, z * s), ROPE, scale=(0.13 * s, 0.11 * s, 0.12 * s), rough=0.8)
    for q in (1, -1):
        _stube(k, [(0.04 * q * s, 0.32 * s, z * s), (0.20 * q * s, 0.46 * s, (z - 0.08) * s), (0.30 * q * s, 0.56 * s, (z - 0.34) * s), (0.27 * q * s, 0.66 * s, (z - 0.56) * s)], 0.062 * s, ROPE, n=6, sides=12, rough=0.8)


def vt_sack(k):
    """콩이의 커다란 자루, 끈으로 묶임 (폭 2.6, 높이 2.6)."""
    _sack_mesh(k)
    _tie(k)
    _patch(k, _sack_surf(-24, 0.80), 0.62, PEA, CREAM)
    _patch(k, _sack_surf(36, 1.02), 0.44, WCOL[0], CREAM)


def vt_sack_open(k):
    """1 -> 16 에 자루가 스르르 열리며 지갑이 쏟아져 앞에 쌓이고 멈춤 (폭 4.6, 자루는 y 0, 지갑 더미는 y 1.0 ~ 3.6, 높이 2.6 에서 1.5 로)."""
    _sack_mesh(k, anim=True)
    tie = _pivot(k, "tie", (0, 0, 2.12), lambda kk: _tie(kk, 1.0, 0.0))
    L = [(1, (0, 0, 2.12))] + [(f, (0.55 * u, 0.6 * u + 1.0 * u * u, 2.12 + 0.55 * math.sin(math.pi * u) - 1.6 * u * u)) for f in range(2, 11) for u in [(f - 1) / 9.0]]
    _keys(tie, "location", L, "LINEAR")
    _keys(tie, "scale", [(1, (1, 1, 1)), (5, (1.15,) * 3), (9, (0.5,) * 3), (10, (0, 0, 0))], "LINEAR")
    r = random.Random(7)
    # 자루 입구에서 튀어나와 앞에 쌓임
    S = []
    for lay, (cnt, rx, ry) in enumerate(((11, 1.72, 0.86), (5, 0.95, 0.42), (2, 0.36, 0.10))):
        for i in range(cnt):
            a = TAU * (i + 0.3 * lay) / cnt
            S.append((rx * math.cos(a), 2.45 + ry * math.sin(a), 0.20 + 0.34 * lay, math.degrees(a) + 90 + r.uniform(-30, 30), lay))
    S += [(-0.75, 2.45, 0.20, 20, 0), (0.0, 2.45, 0.21, -30, 0), (0.75, 2.45, 0.20, 60, 0)]
    S.sort(key=lambda q: q[4])
    for n, (x, y, z, rz, lay) in enumerate(S):
        kind, c = (0, 1, 2, 3, 0, 3, 1)[n % 7], WCOL[(n * 3 + 1) % 8]
        p = _pivot(k, "w", (x, y, z), lambda kk: _wallet(kk, kind, c, 1.0))
        f0 = 4.5 + 5.0 * n / len(S)
        f1 = f0 + 6.5
        x0, z0 = 0.30 * math.sin(2.4 * n), 0.80
        A, B, C = [], [], []
        tilt = (r.uniform(-8, 8), r.uniform(-8, 8))
        for f in range(1, 17):
            u = min(1.0, max(0.0, (f - f0) / (f1 - f0)))
            h = 4.3 + 0.5 * math.sin(3.1 * n)                 # 입구 위로 솟았다가 앞으로 떨어짐 (자루 벽을 뚫지 않게)
            A.append((f, (x0 + (x - x0) * u * u, y * u * u, z0 * (1 - u) ** 2 + 2 * h * u * (1 - u) + z * u * u)))
            B.append((f, (tilt[0] + 360 * (1 - u) * (1 if n % 2 else -1), tilt[1] + 40 * (1 - u), rz)))
            C.append((f, (0.0 if u <= 0 else min(1.0, 0.40 + 1.5 * u),) * 3))
        _keys(p, "location", A, "LINEAR")
        _keys(p, "rotation_euler", B, "LINEAR", deg=True)
        _keys(p, "scale", C, "LINEAR")


# ================================================================== 받침대, 등불, 흔들의자
def vt_pedestal(k):
    """보물이 있어야 할 빈 받침대: 청록 돌기둥, 놋쇠 테, 움푹 눌린 포도주색 방석 (폭 1.9, 높이 2.4)."""
    ob = _crisp(_lathe(k, [(0, 0), (0.93, 0), (0.96, 0.04), (0.96, 0.24), (0.90, 0.30), (0.70, 0.36), (0.62, 0.50), (0.56, 0.90), (0.55, 1.30), (0.60, 1.62), (0.74, 1.76), (0.88, 1.82), (0.90, 1.86), (0.90, 2.04), (0.86, 2.08), (0, 2.08)], STEEL, sides=112, rough=0.45), 50)
    _paint(ob, lambda x, y, z: _mix(STEEL_DK, STEEL_HI, 0.25 + 0.28 * z + (0.12 * math.cos(8 * math.atan2(y, x)) if 0.4 < z < 1.7 else 0)), rough=0.45)
    for z, r, w in ((0.27, 0.95, 0.065), (0.52, 0.64, 0.06), (1.62, 0.63, 0.06), (1.95, 0.91, 0.075)):
        k.torus(r, w, (0, 0, z), BRASS, seg=96, ring=14, rough=0.3)

    def cushion(a, b, c):
        e = (abs(a) ** 3.2 + abs(b) ** 3.2) ** (1 / 3.2)
        r = 1 / math.sqrt((e / 0.74) ** 2 + (c / 0.20) ** 2)
        return r * (1 - 0.42 * max(0.0, c) ** 5)
    ob = _polar(k, cushion, WINE, (0, 0, 2.22), 96, 56, rough=0.85)
    _paint(ob, lambda x, y, z: _mix("#5f1d2f", "#a53b54", 0.30 + 1.1 * _ease(math.hypot(x, y) / 0.7) - 0.4 * (z < 2.2)), rough=0.85)
    for i in range(4):
        a = math.radians(45 + 90 * i)
        k.sphere(1.0, (0.83 * math.cos(a), 0.83 * math.sin(a), 2.21), BRASS_HI, scale=(0.10, 0.10, 0.10), rough=0.35)


def vt_lamp(k):
    """바닥 등불: 놋쇠 틀 안의 통통한 호박색 불빛 (폭 1.1, 높이 1.75)."""
    _crisp(_lathe(k, [(0, 0), (0.48, 0), (0.52, 0.04), (0.52, 0.16), (0.44, 0.24), (0.36, 0.28), (0, 0.28)], BRASS, sides=72, rough=0.35), 50)
    g = _polar(k, lambda a, b, c: 1 / math.sqrt((a / 0.36) ** 2 + (b / 0.36) ** 2 + (c / 0.42) ** 2), AMBER, (0, 0, 0.68), 64, 36, rough=0.6, emit=1.0)
    _paint(g, lambda x, y, z: _mix("#ffa63a", "#ffe39a", 1.0 - 1.5 * abs(z - 0.62)), rough=0.6, emit=1.0)
    for i in range(4):
        a = math.radians(45 + 90 * i)
        _stube(k, [(q * math.cos(a), q * math.sin(a), z) for q, z in ((0.44, 0.20), (0.47, 0.45), (0.47, 0.80), (0.38, 1.12))], 0.05, BRASS_DK, n=8, sides=14, rough=0.4)
    _crisp(_lathe(k, [(0, 1.06), (0.46, 1.06), (0.50, 1.10), (0.48, 1.18), (0.26, 1.34), (0.12, 1.40), (0, 1.40)], BRASS, sides=72, rough=0.35), 50)
    _stube(k, [(-0.30, 0, 1.26), (-0.33, 0, 1.50), (-0.18, 0, 1.68), (0, 0, 1.72), (0.18, 0, 1.68), (0.33, 0, 1.50), (0.30, 0, 1.26)], 0.05, BRASS_DK, n=8, sides=14, rough=0.4)


def vt_chair(k):
    """할머니의 흔들의자 (폭 3.2, 깊이 3.6, 높이 4.4. 앉는 면 z 1.24. 키 0.88 인물을 (0, 0.05, 0)에 두고 다리를 앞으로 90도)."""
    for s in (1, -1):
        R = 5.2                                               # 바닥에 닿는 둥근 다리
        _stube(k, [(s * 1.18, R * math.sin(a) - 0.10, 0.10 + R - R * math.cos(a)) for a in [math.radians(-21 + 42 * i / 10) for i in range(11)]], 0.10, WOOD_DK, n=3, sides=18, rough=0.55)
        for y, h in ((0.92, 1.70), (-0.80, 1.70)):            # 네 다리, 앞은 팔걸이까지
            _stube(k, [(s * 1.18, y * 1.04, 0.16), (s * 1.20, y, 0.60), (s * 1.19, y * 0.98, 1.10), (s * 1.22, y * 0.98, h - 0.10)], [0.085, 0.115, 0.09, 0.085], WOOD, n=6, sides=18, rough=0.55)
        _stube(k, [(s * 1.24, -1.00, 1.60), (s * 1.27, -0.3, 1.63), (s * 1.27, 0.6, 1.62), (s * 1.25, 1.12, 1.55)], [0.10, 0.12, 0.13, 0.11], WOOD_HI, n=8, sides=20, rough=0.5)
        _stube(k, [(s * 1.10, -0.86, 1.05), (s * 1.12, -1.02, 2.2), (s * 1.08, -1.26, 3.4), (s * 0.98, -1.44, 4.12)], [0.12, 0.115, 0.11, 0.10], WOOD, n=8, sides=20, rough=0.55)
        k.sphere(0.155, (s * 0.98, -1.47, 4.24), WOOD_HI, rough=0.5)
    _bevel(_prism(k, [(x, y + 0.04) for x, y in _round_rect(2.36, 2.10, 0.30, 8)], 0.20, WOOD, "xy", 1.02, rough=0.55), 0.06)
    _stube(k, [(-1.14, 0.92, 0.55), (0, 0.94, 0.55), (1.14, 0.92, 0.55)], 0.075, WOOD_DK, n=6, sides=14, rough=0.6)
    for x in (-0.72, -0.24, 0.24, 0.72):                      # 등받이 살
        _stube(k, [(x, -0.90, 1.06), (x * 1.02, -1.08, 2.2), (x * 1.0, -1.28, 3.3), (x * 0.96, -1.40, 4.00 - 0.42 * abs(x) ** 1.6)], [0.10, 0.12, 0.12, 0.10], WOOD_HI, n=8, sides=16, rough=0.55, flat=0.7)
    _stube(k, [(-1.02, -1.40, 3.62), (-0.55, -1.42, 3.92), (0, -1.43, 4.02), (0.55, -1.42, 3.92), (1.02, -1.40, 3.62)], [0.17, 0.23, 0.26, 0.23, 0.17], WOOD, n=8, sides=22, rough=0.55, flat=0.55)
    # 라벤더색 방석
    ob = _polar(k, lambda a, b, c: 1 / math.sqrt(((abs(a) ** 3.4 + abs(b * 1.10) ** 3.4) ** (1 / 3.4) / 1.02) ** 2 + (c / 0.13) ** 2), LAV, (0, 0.06, 1.15), 88, 40, rough=0.95)
    _paint(ob, lambda x, y, z: _mix(LAV_DK, LAV, 0.55 + 0.45 * _ease((z - 1.08) / 0.15)), rough=0.95)


# ================================================================== 손 소품
def _key_shape(k, L=1.3, r=0.24, th=0.085, y=0.0, z=0.0, col=BRASS):
    """둥근 고리 열쇠 (고리 아래, 이빨 위, 원점 = 고리 가운데)."""
    k.torus(r, th, (0, y, z), col, seg=48, ring=14, rot=(90, 0, 0), rough=0.3)
    _stube(k, [(0, y, z + r), (0, y, z + r + 0.5 * L), (0, y, z + r + L)], th * 0.95, col, n=4, sides=16, rough=0.3)
    k.torus(th * 1.15, th * 0.55, (0, y, z + r + 0.10), BRASS_HI, seg=28, ring=10, rough=0.3)
    for q, w in ((0.92, 0.26), (0.66, 0.20)):
        _bevel(k.box((w, th * 1.5, 0.13), (-w / 2 - 0.03, y, z + r + q * L - 0.05), col, rough=0.3, bevel=0.0), 0.03)


def vt_hinvite(k):
    """금테 두른 남색 초대장 (손 소품, 폭 1.5, 높이 1.05, 가운데 금빛 열쇠, 원점 = 아래 가운데, 앞 +y)."""
    _bevel(_plate(k, 1.50, 1.05, 0.10, BRASS, 0, 0, 0.525, 0.10, 0.35), 0.03)
    _bevel(_plate(k, 1.34, 0.89, 0.18, NAVY, 0, 0, 0.525, 0.07, 0.7), 0.025)
    for s in (1, -1):
        _pivot(k, "face", (0, 0.10 * s, 0.525), lambda kk: (_bevel(_prism(kk, [(-0.42, 0.0), (0.0, -0.26), (0.42, 0.0), (0.0, 0.26)], 0.07, NAVY_HI, "xz", 0.0, rough=0.7), 0.02),
                                                           kk.torus(0.12, 0.036, (0.16, 0.05, 0), BRASS_HI, seg=36, ring=12, rot=(90, 0, 0), rough=0.3),
                                                           _stube(kk, [(0.04, 0.05, 0), (-0.13, 0.05, 0), (-0.27, 0.05, 0)], 0.034, BRASS_HI, n=3, sides=12, rough=0.3),
                                                           _stube(kk, [(-0.24, 0.05, 0), (-0.24, 0.05, -0.05), (-0.24, 0.05, -0.10)], 0.032, BRASS_HI, n=3, sides=12, rough=0.3)), rot=(0, 0, 0 if s > 0 else 180))
    for sx in (1, -1):
        for sz in (0.17, 0.88):
            for s in (1, -1):
                k.sphere(1.0, (sx * 0.56, 0.09 * s, sz), BRASS_HI, scale=(0.055, 0.04, 0.055), rough=0.3)


def _bun(k, r=0.45, seed=0.0):
    """통통한 찐빵: 위로 모인 주름과 꼭지 (원점 = 바닥)."""
    def rad(a, b, c):
        e = r / math.sqrt(a * a + b * b + (c / (0.80 if c > 0 else 0.62)) ** 2)
        up = max(0.0, c)
        return e * (1 + 0.075 * _ease((up - 0.15) / 0.55) * (1 - _ease((up - 0.86) / 0.14)) * math.cos(9 * math.atan2(b, a) + 3.0 * up + seed) + 0.13 * _ease((up - 0.90) / 0.10))
    ob = _polar(k, rad, BUN, (0, 0, 0.60 * r), 108, 64, rough=0.75, emit=0.0)
    _paint(ob, lambda x, y, z: _mix(BUN_DK, BUN, 0.40 + 0.75 * z / r + 0.40 * math.cos(9 * math.atan2(y, x) + 3.0 * max(0.0, (z / r - 0.6) / 0.9) + seed) * _ease((z / r - 0.9) / 0.4)), rough=0.75, emit=0.0)
    return ob


def vt_hbun(k):
    """한 손 찐빵 (손 소품, 지름 0.96, 높이 0.72, 원점 = 바닥, 손 위에 얹힘)."""
    _bun(k, 0.48)


def vt_hbunbag(k):
    """찐빵 담은 종이봉투 (손 소품, 두 팔을 나란히 앞으로: 봉투가 두 손 사이에 끼임. 원점 = 오른손, 봉투 가운데 x -1.5, 폭 2.0, 높이 2.5)."""
    def f(kk):
        w, d, H, n = 0.96, 0.62, 1.55, 128
        prof = [(0.0, 0.0, 0.0), (0.90, 0.0, 0.0), (0.97, 0.05, 0.1), (1.0, 0.55, 0.6), (0.985, 1.05, 0.9), (1.02, H - 0.05, 1.0), (1.01, H + 0.01, 1.0), (0.95, H - 0.03, 1.0), (0.92, 1.20, 0.9), (0.90, 1.00, 0.8), (0.0, 0.98, 0.0)]
        V, Fc = [], []
        for q, z, a in prof:
            for i in range(n):
                t = TAU * i / n
                c, s = math.cos(t), math.sin(t)
                e = (abs(c) ** 7 + abs(s) ** 7) ** (-1 / 7.0)
                V.append((w * q * e * c * (1 - 0.018 * a * math.sin(5 * z + 1)), d * q * e * s * (1 - 0.07 * a * max(0.0, 1 - abs(c / max(0.2, abs(s))))), z + (0.05 * math.sin(4 * t + 1) if z > H - 0.1 else 0)))
        for j in range(len(prof) - 1):
            Fc += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
        ob = _crisp(_mesh(kk, V, Fc, "#d6a466", 0.9), 40)
        _paint(ob, lambda x, y, z: _mix("#a8743f", "#dfb27a", 0.35 + 0.42 * z), rough=0.9)
        for i, (x, y, z, r, a) in enumerate(((-0.44, 0.02, 1.12, 0.41, 8), (0.42, 0.03, 1.10, 0.42, -8), (0.0, -0.10, 1.30, 0.46, 0), (-0.40, -0.24, 1.22, 0.36, 5), (0.42, -0.24, 1.22, 0.36, -5))):
            _pivot(kk, "bun", (x, y, z), lambda q: _bun(q, r, i), rot=(-10 * (y > 0), a, 40 * i))
        _pivot(kk, "mark", (0, 0.585, 0.62), lambda q: (_bevel(_prism(q, _curve([(-0.36, -0.10), (-0.30, 0.10), (-0.12, 0.23), (0.0, 0.30), (0.12, 0.23), (0.30, 0.10), (0.36, -0.10), (0.24, -0.20), (-0.24, -0.20), (-0.36, -0.10)], 5)[:-1], 0.12, CREAM, "xz", 0.0, rough=0.8), 0.04),
                                                        [_stube(q, [(x * 0.35, 0.07, 0.17), (x * 0.8, 0.075, 0.07), (x, 0.07, -0.04)], 0.026, BUN_DK, n=4, sides=10, rough=0.8) for x in (-0.20, 0.0, 0.20)]))
    _pivot(k, "bag", (-1.5, 0, 0), f)


def vt_hnote(k):
    """콩이가 표시하는 작은 공책 (손 소품, 폭 1.0, 높이 1.35, 다섯씩 묶은 막대 표시, 위에 굵은 고리, 옆에 꽂은 연필, 원점 = 아래 가운데, 앞 +y)."""
    _bevel(_plate(k, 1.02, 1.30, 0.10, PEA, 0, -0.02, 0.65, 0.10, 0.7), 0.03)
    _bevel(_plate(k, 0.90, 1.16, 0.12, CREAM, 0, 0.055, 0.64, 0.06, 0.9), 0.02)
    for x in (-0.30, 0.0, 0.30):
        k.torus(0.10, 0.034, (x, 0.02, 1.29), BRASS, seg=32, ring=10, rot=(0, 90, 0), rough=0.35)
    ink = "#3d3f58"
    for r, (z, cnt) in enumerate(((0.92, 2), (0.56, 2), (0.24, 1))):       # 막대 넷과 빗금 하나
        for g in range(cnt):
            x0 = 0.22 - 0.46 * g
            for i in range(4):
                x = x0 + 0.13 - 0.087 * i
                _stube(k, [(x, 0.128, z - 0.10), (x, 0.128, z + 0.10)], 0.022, ink, n=3, sides=10, rough=0.8)
            _stube(k, [(x0 + 0.18, 0.162, z - 0.07), (x0 - 0.18, 0.162, z + 0.07)], 0.022, "#d2553f", n=3, sides=10, rough=0.8)
    _stube(k, [(-0.64, 0.03, 0.15), (-0.64, 0.03, 1.05)], 0.075, "#f0b83e", n=4, sides=16, rough=0.6)
    _crisp(_lathe(k, [(0, 1.02), (0.078, 1.02), (0.030, 1.20), (0.012, 1.25), (0, 1.25)], "#f3d9ae", center=(-0.64, 0.03, 0), sides=28, rough=0.7), 50)
    k.sphere(1.0, (-0.64, 0.03, 0.13), "#e98a8a", scale=(0.085, 0.085, 0.085), rough=0.7)


def vt_hknit(k):
    """뜨개 바늘과 라벤더색 뜨개 (손 소품, 두 팔을 나란히 앞으로: 원점 = 오른손, 왼손은 x -3.0, 가운데에 뜨개가 늘어짐. 폭 3.4, 아래로 1.0. 앉은 인물은 두 팔 85도면 뜨개가 무릎 위에 놓임)."""
    for s, x in ((1, 0.12), (-1, -3.12)):                     # 굵은 나무 바늘 둘이 가운데에서 엇갈림
        c = -1.5
        y = 0.07 * s
        _stube(k, [(x, y, -0.06), (c + 0.55 * s, y, 0.10), (c - 0.42 * s, y, 0.30)], [0.075, 0.07, 0.055], WOOD_HI, n=6, sides=16, rough=0.5)
        k.sphere(0.055, (c - 0.42 * s, y, 0.30), WOOD_HI, rough=0.5)
        k.sphere(0.15, (x + 0.05 * s, y, -0.07), BRASS, rough=0.4)
    # 굵은 코가 보이는 뜨개 (가로 이랑이 볼록한 두꺼운 천)
    n, m, P = 40, 64, []
    for j in range(m + 1):
        v = j / m
        row = []
        for i in range(n + 1):
            u = -1 + 2 * i / n
            row.append((-1.5 + 0.86 * u * (1 + 0.05 * math.sin(3 * v)), 0.05 * math.sin(3.2 * u + 0.5) * v + 0.035 * math.sin(TAU * 4 * v), 0.12 + 0.05 * u * u - 1.02 * v + 0.06 * u * math.sin(2 * v)))
        P.append(row)
    ob = _sheet(k, P, 0.17, LAV)
    _paint(ob, lambda x, y, z: _mix(LAV_DK, LAV, 0.62 + 0.38 * math.sin(TAU * 4 * (0.14 - z) / 1.02) * (1 if y > 0 else -1)) if not -0.76 < z - 0.05 * ((x + 1.5) / 0.86) ** 2 - 0.06 * (x + 1.5) / 0.86 * math.sin(2 * (0.12 - z) / 1.02) < -0.51 else _rgb(CREAM), rough=0.95)
    for i in range(6):                                        # 바늘에 걸린 코
        x = -1.5 + 0.78 * (-1 + 2 * i / 5)
        k.torus(0.125, 0.052, (x, 0.0, 0.15 + 0.03 * (i % 2)), LAV, seg=28, ring=10, rot=(0, 90, 0), rough=0.95)
    _stube(k, [(-0.80, 0.0, 0.08), (-0.42, 0.16, -0.12), (-0.50, 0.20, -0.45), (-0.36, 0.18, -0.72), (-0.46, 0.16, -0.94)], 0.055, LAV_DK, n=8, sides=12, rough=0.95)


def vt_hwallet(k):
    """지갑 (손 소품, 폭 1.0, 높이 0.76, 원점 = 아래 가운데, 앞 +y)."""
    _pivot(k, "w", (0, 0, 0.40), lambda kk: _wallet(kk, 0, WCOL[0], 1.10), rot=(90, 0, 180))


def vt_hpick(k):
    """작은 황동 만능열쇠 (손 소품, 길이 1.5, 원점 = 고리 가운데, 이빨이 위)."""
    _key_shape(k, 1.05, 0.23, 0.08)


def vt_hsack(k):
    """어깨 너머로 멘 큰 자루 (손 소품: 오른팔을 곧게 위로 든 자세. 원점 = 손, 자루는 등 뒤로 늘어짐)."""
    k.sphere(1.0, (0, 0, 0.02), LINEN, scale=(0.27, 0.27, 0.25), rough=0.95)
    _stube(k, [(0, 0, 0.0), (-0.03, -0.52, 0.00), (-0.20, -1.02, -0.36), (-0.44, -1.38, -0.92), (-0.62, -1.62, -1.50)], [0.18, 0.23, 0.31, 0.46, 0.60], LINEN, n=8, sides=28, rough=0.95)
    for i in range(3):                                        # 손 위로 삐친 자루 끝
        a = math.radians(30 + 60 * i)
        _stube(k, [(0, 0, 0.10), (0.16 * math.cos(a), 0.10 * math.sin(a), 0.34), (0.32 * math.cos(a), 0.18 * math.sin(a), 0.50)], [0.13, 0.15, 0.06], LINEN, n=5, sides=16, rough=0.95)

    def body(a, b, c):
        up = max(0.0, c)
        return 1.0 / math.sqrt((a / 1.20) ** 2 + (b / 0.95) ** 2 + (c / 1.22) ** 2) * (1 + 0.16 * up ** 5 + 0.045 * up * math.cos(9 * math.atan2(b, a)) + 0.02 * math.sin(4 * a + 3 * c))

    def f(kk):
        ob = _polar(kk, body, LINEN, (0, 0, 0), 112, 72, rough=0.95)
        _paint(ob, lambda x, y, z: _mix(LINEN_DK, LINEN, 0.72 + 0.35 * z + 0.25 * max(0.0, z) * math.cos(9 * math.atan2(y, x))), rough=0.95)

        def surf(a0, c0):
            def g(u, v):
                a, c = math.radians(a0) + u, c0 + v
                d = (math.cos(c) * math.cos(a), math.cos(c) * math.sin(a), math.sin(c))
                e = body(*d)
                return tuple(e * q for q in d)
            return g
        _patch(kk, surf(-78, -0.12), 0.60, PEA, CREAM)
        _patch(kk, surf(-10, 0.05), 0.44, WCOL[0], CREAM)
    _pivot(k, "body", (-0.72, -1.72, -2.05), f, rot=(-8, 6, 0))


# ------------------------------------------------------------------ 목록
NAMES = ("vt_sack vt_sack_open vt_wallets vt_pedestal vt_lamp vt_chair "
         "vt_hinvite vt_hbun vt_hbunbag vt_hnote vt_hknit vt_hwallet vt_hpick vt_hsack").split()
BUILDERS = {n: G._clean(globals()[n]) for n in NAMES}

_R90 = (-90.0, 0.0, 0.0)
SIZES = {
    "vt_sack": dict(size=(2.6, 2.6, 2.6)), "vt_sack_open": dict(size=(4.8, 5.2, 2.7)), "vt_wallets": dict(size=(4.4, 2.9, 1.8)),
    "vt_pedestal": dict(size=(2.0, 2.0, 2.4)), "vt_lamp": dict(size=(1.1, 1.1, 1.8)), "vt_chair": dict(size=(3.0, 3.8, 4.4)),
    "vt_hinvite": dict(size=(1.5, 0.3, 1.05), hand=True, grip=(0.0, 0.02, -1.13), hold_rot=_R90),
    "vt_hbun": dict(size=(1.0, 1.0, 0.75), hand=True, grip=(0.0, 0.50, -0.66), hold_rot=_R90),
    "vt_hbunbag": dict(size=(2.0, 1.3, 2.5), hand=True, grip=(0.0, -1.22, -0.86), hold_rot=_R90),
    "vt_hnote": dict(size=(1.4, 0.3, 1.4), hand=True, grip=(0.0, -0.15, -1.12), hold_rot=_R90),
    "vt_hknit": dict(size=(3.6, 0.6, 1.4), hand=True, grip=(0.0, 0.20, -1.12), hold_rot=_R90),
    "vt_hwallet": dict(size=(1.0, 0.4, 0.8), hand=True, grip=(0.0, 0.05, -1.22), hold_rot=_R90),
    "vt_hpick": dict(size=(0.7, 0.2, 1.6), hand=True, grip=(0.0, 0.10, -1.10), hold_rot=_R90),
    "vt_hsack": dict(size=(2.6, 3.0, 3.8), hand=True, grip=(0.0, 0.0, -1.10), hold_rot=(180.0, 0.0, 0.0)),
}

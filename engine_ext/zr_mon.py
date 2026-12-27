# -*- coding: utf-8 -*-
"""37편 "측정기가 고장 난 줄 알았다" 괴물 '허기' (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).
완전 오리지널: 배가 푹 꺼진 자둣빛 솜자루 괴물. 실제 게임·애니·영화의 괴물을 닮지 않은 창작 디자인.

kingdom_props 끝에서 BUILDERS / SIZES 에 합쳐 proplib 에서 쓴다 (zr_mon_install.py, 29편 yg_mon.py 의 공·눈꺼풀 도우미를 씀).
원점 = 바닥 가운데, 앞 = +y (카메라 쪽), 앞에서 보면 +x 가 화면 왼쪽. 허기는 폭 9 높이 11, 꼬마 허기는 높이 1.6.
모두 같은 몸(마디)에 자세 값만 바꿔 만들므로 장면이 이어져도 생김새가 튀지 않는다.
키프레임은 장면 첫 프레임 = 1. 입은 벌린 정도마다 모양을 따로 만들어 그 프레임에만 보이게 바꾼다 (크기 0/1).
"""
import math
import random

import numpy as np

import game_props as G
import mu_raft as MU
import tw_props as T
import yg_mon as Y

_tube, _pivot, _keys, _spline = G._tube, T._pivot, T._keys, MU._spline
_ball, _smooth, _e = Y._ball, Y._smooth, Y._e
TAU = 2 * math.pi

# ------------------------------------------------------------------ 색
PLUM = ("#8d4a8c", "#9c589a", "#7d3f7e")                                  # 솜 덩이 세 가지
FACE, BASE, LID, LIP = "#a765a4", "#84437f", "#8f4d8d", "#6d3269"
BELLY, NAVEL, PALM = "#e2bfdc", "#b783b1", "#c08abb"
MAW, THROAT, TONGUE, TOOTH = "#4a1738", "#2a0b22", "#ee8a9c", "#fff3d8"
EYEW, PUPIL, SHINE, INK = "#fffaf0", "#2b1430", "#ffffff", "#3b1a3d"
BLUSH, TEAR, CLOUD = "#ff8fab", "#7fd0ff", "#fff1dc"
FAR = ("#6a3a72", "#75437c", "#5f3267")

# ------------------------------------------------------------------ 치수
LC, LR = np.array((0, -0.3, 2.75)), np.array((4.0, 3.5, 3.4))             # 아랫몸 (자루 밑)
HC, HR = np.array((0, 0.75, 7.0)), np.array((3.75, 3.35, 3.55))           # 윗몸 (얼굴)
DC, DR, DD = (0.0, 2.95), (2.25, 1.75), 1.75                             # 꺼진 배 (가운데 x z, 반폭, 깊이)
MZ = -1.0                                                                 # 입 가운데 (얼굴 마디 기준)
EX, EZ, ER = 1.42, 0.95, 0.72                                             # 눈
SHO = (3.45, 0.7, 5.35)                                                   # 어깨
TAIL = (0, -3.1, 1.5)
BIG, PUP = 0.92, 1.6 / 12.1                                                       # 꼬마 크기
NECK = np.array((0, 0.0, 4.2))                                            # 윗몸이 도는 축


def _fy(x, z, off=0.0):
    """얼굴 앞면의 y (윗몸 가운데 기준)."""
    q = 1 - (x / HR[0]) ** 2 - (z / HR[2]) ** 2
    return HR[1] * math.sqrt(max(0.0, q)) + off


def _dent(x, z):
    r = ((x - DC[0]) / DR[0]) ** 2 + ((z - DC[1]) / DR[1]) ** 2
    return DD * math.exp(-1.1 * r ** 1.5)


def _ly(x, z, off=0.0):
    """아랫몸 앞면의 y (세계 좌표, 꺼진 배 포함)."""
    q = 1 - ((x - LC[0]) / LR[0]) ** 2 - ((z - LC[2]) / LR[2]) ** 2
    return LC[1] + LR[1] * math.sqrt(max(0.0, q)) - _dent(x, z) + off


def _puffs(k, c, r, n, size, cols, keep, seed, pop=0.42, flat=0.78, seg=28, ground=True):
    """타원 공 둘레에 고르게 박힌 폭신한 솜 덩이 (둥근 공이 서로 파고들어 겹치는 평면이 없음)."""
    rnd = random.Random(seed)
    from mathutils import Vector
    c, r = np.array(c, float), np.array(r, float)
    ga = math.pi * (3 - math.sqrt(5))
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n
        a = ga * i + rnd.uniform(-0.12, 0.12)
        u = np.array((math.sqrt(1 - z * z) * math.cos(a), math.sqrt(1 - z * z) * math.sin(a), z))
        p = c + r * u
        if not keep(p, u):
            continue
        s = size * rnd.uniform(0.86, 1.18)
        nn = u / r
        nn /= np.linalg.norm(nn)
        e = Vector(nn).to_track_quat("Z", "Y").to_euler()
        q = p + nn * (s * (pop - flat * 0.5))
        zmin = q[2] - s
        if ground and zmin < 0.06:
            q[2] += 0.06 - zmin
        _pivot(k, "puff", tuple(q), lambda kk, i=i: _ball(kk, (0, 0, 0), (s, s, s * flat), cols[(i * 7 + i // 3) % 3], 0.95, seg=seg, lump=0.05, seed=seed + i), rot=tuple(math.degrees(v) for v in e))


# ------------------------------------------------------------------ 아랫몸
def _lower(k, far=False):
    n, m = 72, 40
    V, F = [], []
    for j in range(m + 1):
        t = math.pi * j / m
        for i in range(n):
            a = TAU * i / n
            u = np.array((math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), math.cos(t)))
            p = LC + LR * u
            if u[1] > 0 and not far:
                p[1] -= _dent(p[0], p[2]) * min(1.0, u[1] * 2.2)
            p[2] = max(p[2], 0.05)
            V.append(p)
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m) for i in range(n)]
    _smooth(k, V, F, FAR[0] if far else BASE, 0.95)

    def keep(p, u):
        if u[1] > 0.1 and ((p[0] - DC[0]) / 2.95) ** 2 + ((p[2] - DC[1]) / 2.75) ** 2 < 1:
            return False
        return p[2] > 0.35 and u[2] < 0.72
    _puffs(k, LC, LR, 70 if far else 104, 1.05 if far else 0.9, FAR if far else PLUM, keep, 5)
    if not far:
        _patch(k)


def _patch(k):
    """꺼진 배의 연한 살: 움푹한 면을 그대로 따라가며 도톰하게 떠 있음."""
    n, R = 64, 14
    V, F = [], []
    for j in range(R + 1):
        s = j / R
        h = 0.16 * (1 - s ** 8) - (0.12 if j == R else 0)
        for i in range(n):
            a = TAU * i / n
            x, z = DC[0] + 2.3 * s * math.cos(a), DC[1] + 2.0 * s * math.sin(a)
            V.append((x, _ly(x, z, h), z))
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(R) for i in range(n)]
    _smooth(k, V, F, BELLY, 0.9)
    _ball(k, (0, _ly(0, DC[1] - 0.25) + 0.13, DC[1] - 0.25), (0.26, 0.2, 0.34), NAVEL, 0.8, seg=28)
    for s, z, w in ((1, 1.1, 1.15), (1, 0.62, 0.8)):                      # 배고파서 늘어진 주름 둘
        P = []
        for i in range(17):
            u = 2 * i / 16 - 1
            x, zz = w * u, DC[1] + z - 0.28 * (1 - u * u)
            P.append((x, _ly(x, zz, 0.14), zz))
        _tube(k, P, [0.13 * max(0.12, 1 - (2 * i / 16 - 1) ** 2) ** 0.5 for i in range(17)], NAVEL, 14, 0.9)


BEL = (0, 0.7, 2.95)


def _belly(k):
    """부른 배: 크기 0 → 1 로 꺼진 자리에서 부풀어 나옴 (다 부르면 동그랗게 빵빵)."""
    _ball(k, (0, 0, 0), (3.05, 3.75, 2.8), BELLY, 0.85, seg=72)
    _ball(k, (0, 3.68, -0.5), (0.26, 0.16, 0.34), NAVEL, 0.8, seg=28)


def _foot(k, s):
    _ball(k, (0, 0, 0.55), (1.15, 1.35, 0.8), PLUM[1], 0.9, seg=44, floor=0.03)
    for x in (-0.62, 0, 0.62):
        _ball(k, (x, 1.1 - 0.12 * abs(x), 0.42), (0.36, 0.42, 0.38), PALM, 0.85, seg=28, floor=0.05)


def _arm(k, s):
    """짧은 팔: 원점 = 어깨, 아래로 늘어짐."""
    P = _spline([(0, 0, 0.35), (s * 0.35, 0.12, -0.7), (s * 0.42, 0.35, -1.75), (s * 0.3, 0.6, -2.6)], 8)
    n = len(P)
    _tube(k, P, [1.02 * math.sqrt(max(0.02, 1 - (1 - i / (n * 0.3)) ** 2)) if i < n * 0.3 else 1.02 - 0.2 * (i / n) for i in range(n)], PLUM[0], 36, 0.95)
    _ball(k, (s * 0.28, 0.68, -2.85), (0.98, 0.92, 0.95), PLUM[1], 0.95, seg=44)
    for x in (-0.52, 0, 0.52):
        _ball(k, (s * 0.28 + x, 0.92, -3.55 + 0.12 * abs(x)), (0.32, 0.36, 0.46), PALM, 0.85, seg=28)


def _tail(k):
    """몽실몽실한 꼬리: 원점 = 엉덩이. 뒤로 위로 솟아 앞에서도 끝이 보임."""
    P = _spline([(0, 0.5, 0), (0, -0.9, 0.6), (0, -1.5, 2.2), (0, -1.5, 4.3)], 7)
    n = len(P)
    _tube(k, P, [0.85 - 0.2 * i / n for i in range(n)], PLUM[0], 28, 0.95)
    for i, (x, y, z, r) in enumerate(((0, -1.5, 5.4, 1.3), (0.85, -1.4, 4.9, 0.9), (-0.85, -1.45, 4.95, 0.9), (0.1, -2.0, 4.8, 1.0), (0.15, -1.2, 6.4, 0.85))):
        _ball(k, (x, y, z), (r, r, r), PLUM[i % 3], 0.95, seg=36, lump=0.05, seed=80 + i)


# ------------------------------------------------------------------ 얼굴 (윗몸 가운데가 원점)
def _upper(k, far=False):
    _ball(k, (0, 0, 0), HR, FAR[1] if far else FACE, 0.92, seg=80)

    def keep(p, u):
        if u[1] > 0.05 and (p[0] / 3.0) ** 2 + ((p[2] + 0.25) / 2.75) ** 2 < 1:
            return False
        return u[2] > (-0.62 if u[1] > -0.1 else -0.85)
    _puffs(k, (0, 0, 0), HR * 0.98, 74 if far else 112, 1.0 if far else 0.86, FAR if far else PLUM, keep, 9, ground=False)
    for i, (x, y, z, r) in enumerate(((0, 0.2, 3.62, 0.8), (0.75, 0, 3.4, 0.7), (-0.75, 0.05, 3.42, 0.7), (0.15, 0.35, 4.3, 0.5), (-0.2, 0.55, 4.72, 0.28))):   # 정수리 솜뭉치
        _ball(k, (x, y, z), (r, r, r), (FAR if far else PLUM)[i % 3], 0.95, seg=32, lump=0.05, seed=40 + i)


def _mouth(k, o, c, w):
    """입 하나. o 벌림 0~1, c 입꼬리 (+ 웃음, - 울상), w 반폭."""
    ht, hb = 0.05 + 1.0 * o, 0.05 + 1.12 * o
    N, M = 44, 12

    def edge(u, sg):
        q = max(0.0, 1 - u * u)
        q = q ** (0.62 if o > 0.25 else 0.8)
        return MZ + c * (u * u - 0.35) + (ht if sg > 0 else -hb) * q
    U = [math.sin(math.pi / 2 * (2 * i / N - 1)) for i in range(N + 1)]
    if o > 0.03:
        V = []
        for u in U:
            a, b = edge(u, -1), edge(u, 1)
            for j in range(M + 1):
                x, z = w * u, a + (b - a) * j / M
                V.append((x, _fy(x, z, 0.13), z))
        F = [(i * (M + 1) + j, (i + 1) * (M + 1) + j, (i + 1) * (M + 1) + j + 1, i * (M + 1) + j + 1) for i in range(N) for j in range(M)]
        _smooth(k, V, F, MAW, 0.9)
        if o > 0.22:                                                      # 목구멍과 혀
            for col, x0, z0, rx, rz, h, y1 in ((THROAT, 0, MZ + 0.12, 0.52 * w, 0.62 * (ht + hb) / 2, 0.2, 0.0), (TONGUE, 0, 0, 0.6 * w, 0.42 * hb, 0.3, 0.12)):
                if col == TONGUE:
                    z0 = edge(0, -1) + rz + 0.1
                R, n = 7, 48
                V = []
                for j in range(R + 1):
                    s = j / R
                    for i in range(n):
                        x, z = x0 + rx * s * math.cos(TAU * i / n), z0 + rz * s * math.sin(TAU * i / n)
                        V.append((x, _fy(x, z, 0.08 if j == R else h + y1 * math.sqrt(1 - s * s)), z))
                _smooth(k, V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(R) for i in range(n)], col, 0.7)
    up = [(w * u, _fy(w * u, edge(u, 1), 0.1), edge(u, 1)) for u in U]
    dn = [(w * u, _fy(w * u, edge(u, -1), 0.1), edge(u, -1)) for u in U]
    if o > 0.03:
        P = up + dn[::-1][1:-1]
        _ring(k, P, 0.17 if w > 1.15 else 0.27, LIP)
    else:
        _tube(k, [(a[0], a[1] + 0.02, (a[2] + b[2]) / 2) for a, b in zip(up, dn)], [0.17 * min(1.0, 0.5 + 5 * min(i, N - i) / N) for i in range(N + 1)], LIP, 14, 0.8)
    for s in (-1, 1) if w > 1.15 else ():                                 # 뭉툭한 아랫니 둘
        x = s * 0.5 * w
        z = edge(0.5, -1)
        _pivot(k, "tooth", (x, _fy(x, z, 0.2), z - 0.04), _tooth, rot=(0, -s * 5, -s * 18))


def _tooth(k):
    n, prof = 36, ((0.0, -0.16), (0.3, -0.14), (0.37, 0.0), (0.375, 0.25), (0.35, 0.45), (0.27, 0.6), (0.14, 0.68), (0.0, 0.7))
    V = [(r * math.cos(TAU * i / n), 0.62 * r * math.sin(TAU * i / n), z) for r, z in prof for i in range(n)]
    _smooth(k, V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(prof) - 1) for i in range(n)], TOOTH, 0.45)


def _ring(k, P, r, col, sides=14):
    """닫힌 고리 관 (입술)."""
    P = np.array(P)
    n = len(P)
    D = np.roll(P, -1, 0) - np.roll(P, 1, 0)
    D /= np.linalg.norm(D, axis=1)[:, None]
    B = np.tile((0.0, 1.0, 0.0), (n, 1))
    B -= D * (D * B).sum(1)[:, None]
    B /= np.linalg.norm(B, axis=1)[:, None]
    C = np.cross(D, B)
    a = TAU * np.arange(sides) / sides
    V = (P[:, None] + r * (np.cos(a)[None, :, None] * B[:, None] + np.sin(a)[None, :, None] * C[:, None])).reshape(-1, 3)
    _smooth(k, V, [(i * sides + j, i * sides + (j + 1) % sides, (i + 1) % n * sides + (j + 1) % sides, (i + 1) % n * sides + j) for i in range(n) for j in range(sides)], col, 0.8)


def _col(fn, col):
    old = Y.LID, Y.DARK
    Y.LID, Y.DARK = col
    try:
        return fn()
    finally:
        Y.LID, Y.DARK = old


def _iris(k):
    _ball(k, (0, 0.6, 0), (0.62, 0.5, 0.66), PUPIL, 0.25, seg=48)
    for x, z, r in ((0.2, 0.25, 0.19), (-0.17, -0.22, 0.1)):
        _ball(k, (x, 1.03 - 0.3 * (x * x + z * z), z), (r, 0.12, r), SHINE, 0.3, 0.8, seg=24)


def _brow(k):
    P = _spline([(-0.85, -0.12, -0.1), (-0.3, 0.05, 0.08), (0.35, 0.05, 0.08), (0.9, -0.12, -0.12)], 6)
    n = len(P)
    _tube(k, P, [0.06 + 0.2 * math.sin(math.pi * i / (n - 1)) ** 0.6 for i in range(n)], LIP, 18, 0.9)


def _drop(k):
    n, m = 36, 22
    V = []
    for j in range(m + 1):
        t = math.pi * j / m
        z, r = 0.75 * math.cos(t), 0.5 * math.sin(t) * math.sin(t / 2) ** 1.2
        V += [(r * math.cos(TAU * i / n), 0.85 * r * math.sin(TAU * i / n), z) for i in range(n)]
    _smooth(k, V, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m) for i in range(n)], TEAR, 0.15, 0.25)
    _ball(k, (0.16, 0.36, -0.2), (0.1, 0.1, 0.16), SHINE, 0.3, 0.8, seg=20)


# ------------------------------------------------------------------ 자세 값
# hloc/hrot 윗몸, low 아랫몸 크기, all 전체 크기, ful 배부름 0~1, lid (위, 아래, 기울기 -=울상), iris (좌우, 위아래, 크기), brow (올림, 기울기 -=울상)
# mth (벌림, 입꼬리, 반폭), arm (왼 rx ry rz 오른 rx ry rz: s=+1, s=-1), es 눈 크기, tail 꼬리 크기, blush 볼
SAD = dict(aloc=(0, 0, 0), ascl=(1, 1, 1), arot=(0, 0, 0), hloc=(0, 0, 0), hrot=(0, 0, 0), hscl=(1, 1, 1), low=(1, 1, 1), ful=0.0,
           lid=(38, -62, -20), iris=(0, -5, 1.0), brow=(0.0, -24), mth=(0.0, -0.42, 1.9), armp=(8, 6, 0), armn=(8, 6, 0), shut=0.0, es=1.0, tail=0.0, blush=0.0, tw=0.0, shp=(0, 0, 0))
FULL = dict(SAD, ful=1.0, low=(1.06, 1.04, 1.0), lid=(-41, -40, 0), brow=(0.32, -8), mth=(0.0, 0.55, 2.0), armp=(24, 30, 0), armn=(24, 30, 0), shut=1.0, blush=1.0)
WIDE = dict(lid=(66, -72, -8), brow=(0.4, -14))
ROAR = dict(SAD, hloc=(0, -0.25, 0.75), hrot=(6, 0, 0), hscl=(1.02, 1.0, 1.05), low=(1.02, 1.0, 1.03), lid=(24, -40, -16), brow=(-0.05, -20), mth=(1.0, -0.2, 2.65), armp=(58, 34, 0), armn=(58, 34, 0))
SIPP = dict(SAD, hloc=(0, 2.5, -2.2), hrot=(-14.0, 0, 0), low=(1.05, 1.06, 0.88), lid=(30, -34, -14), brow=(0.15, -20), iris=(0, 4, 1.08), mth=(0.2, 0.0, 0.85), armp=(30, 12, 0), armn=(30, 12, 0))
PUPP = dict(FULL, es=1.55, tail=1.4, lid=(70, -76, 0), brow=(0.55, -6), iris=(0, 2, 1.16), shut=0.0, mth=(0.24, 0.5, 1.45))


def _mx(a, b, t):
    r = {}
    for q in a:
        r[q] = tuple(x + (y - x) * t for x, y in zip(a[q], b[q])) if isinstance(a[q], tuple) else a[q] + (b[q] - a[q]) * t
    return r


def _breath(p, u, a=1.0):
    b = 0.5 - 0.5 * math.cos(TAU * u)
    c = 0.5 - 0.5 * math.cos(TAU * (u - 0.09))
    p = dict(p)
    s, h = p["low"], p["hloc"]
    p["low"] = (s[0] * (1 + 0.016 * a * b), s[1] * (1 + 0.016 * a * b), s[2] * (1 + 0.012 * a * b))
    p["hloc"] = (h[0], h[1], h[2] + 0.13 * a * c)
    for q in ("armp", "armn"):
        v = p[q]
        p[q] = (v[0], v[1] + 2.0 * a * c, v[2])
    return p


def _blink(p, f, f0):
    d = abs(f - f0)
    if d < 4 and p["shut"] == 0:
        t = _e(1 - d / 4)
        a = p["lid"]
        p = dict(p, lid=(a[0] + (-21 - a[0]) * t, a[1] + (-20 - a[1]) * t, a[2] * (1 - 0.7 * t)))
    return p


def _bump(f, a, b, c, d):
    """a~b 올라감, c~d 내려옴."""
    return _e((f - a) / (b - a)) * (1 - _e((f - c) / (d - c)))


TALK = (0.0, 0.3, 0.55, 0.25, 0.0, 0.0, 0.4, 0.6, 0.35, 0.12, 0.45, 0.2, 0.0, 0.0, 0.0, 0.0)


def _pose(kind, f, ful=0.0):
    u = (f - 1) / 48 % 1.0
    if kind in ("idle", "far"):
        return _blink(_breath(SAD, u), (f - 1) % 48 + 1, 31)
    if kind == "roar":                                                    # 1~7 웅크려 들이마심, 8~15 크게 벌림, 뒤로는 버티며 떨림
        i, o = _bump(f, 1, 6.5, 7, 13), _e((f - 7) / 7)
        p = _mx(SAD, ROAR, o)
        p["hloc"] = (0, p["hloc"][1] - 0.35 * i, p["hloc"][2] - 0.55 * i)
        p["low"] = tuple(a * (1 + b * i) for a, b in zip(p["low"], (0.035, 0.03, -0.045)))
        ov = math.exp(-((f - 14.5) / 2.2) ** 2)
        p["hloc"] = (0, p["hloc"][1], p["hloc"][2] + 0.22 * ov)
        p["mth"] = (min(1.0, o ** 0.8), p["mth"][1], p["mth"][2])
        return p
    if kind == "talk":
        p = _breath(SAD, u, 0.8)
        x = u * 16
        i = int(x)
        t = _e(x - i)
        o = TALK[i] * (1 - t) + TALK[(i + 1) % 16] * t
        p["mth"] = (o, -0.4, 1.9 - 0.25 * o)
        h = p["hloc"]
        p["hloc"] = (h[0], h[1], h[2] + 0.1 * o)
        p["hrot"] = (1.2 * o, 1.3 * math.sin(TAU * u), 0)
        return _blink(p, (f - 1) % 48 + 1, 41)
    if kind == "cry":
        p = _breath(SAD, u, 1.3)
        s = math.sin(TAU * 3 * u) * (0.35 + 0.65 * math.sin(math.pi * u) ** 2)
        h = p["hloc"]
        p["hloc"] = (0, h[1], h[2] + 0.08 * s)
        p["lid"], p["brow"], p["iris"] = (44, -50, -24), (0.16, -28), (0, -3, 1.12)
        p["mth"] = (0.17 + 0.05 * s, -0.5, 1.6)
        p["armp"] = p["armn"] = (26, -4, 0)
        return p
    if kind == "sip":                                                     # 한 바퀴에 네 모금
        a = SIPP
        g = 0.5 - 0.5 * math.cos(TAU * 4 * u)
        p = dict(a, ful=ful + 0.05 * g)
        p["low"] = (a["low"][0] * (1 + 0.012 * g + 0.02 * ful), a["low"][1], a["low"][2] * (1 + 0.02 * g))
        p["mth"] = (0.17 + 0.1 * g, 0.0, 0.8 + 0.1 * g)
        p["hloc"] = (0, a["hloc"][1] + 0.05 * g, a["hloc"][2] + 0.06 * g)
        return _blink(p, (f - 1) % 48 + 1, 27)
    if kind == "full":
        p = _breath(FULL, u, 1.2)
        s = math.sin(TAU * u)
        p["hrot"] = (0, 2.2 * s, 0)
        p["armp"], p["armn"] = (24, 30 + 5 * s, 0), (24, 30 - 5 * s, 0)
        return p
    if kind == "gulp":                                                    # 1~8 입 벌리고 기다림, 10~11 꿀꺽, 12~24 배 문지름
        o = _bump(f, 1, 5, 8.2, 10.4)
        p = _mx(SAD, dict(SAD, **WIDE), _bump(f, 1, 4, 9, 11))
        p["mth"] = (0.85 * o, -0.42 + 0.72 * _e((f - 9) / 4), 1.9 + 0.55 * o)
        w = _bump(f, 10, 12, 12.5, 16)                                    # 삼킬 때 윗몸이 쏙 내려감
        p["hloc"] = (0, 0.35 * o - 0.1 * w, 0.25 * o - 0.45 * w)
        p["hrot"] = (4 * o - 4 * w, 0, 0)
        p["low"] = (1 + 0.05 * w, 1 + 0.04 * w, 1 - 0.03 * w)
        p["ful"] = 0.42 * _e((f - 12) / 5)
        sh = _bump(f, 9.5, 11, 15, 17)
        a = p["lid"]
        p["lid"] = (a[0] + (-21 - a[0]) * sh, a[1] + (-20 - a[1]) * sh, a[2] * (1 - 0.6 * sh))
        r = _e((f - 11) / 4)
        c = TAU * (f - 14) / 10 if f > 14 else 0.0
        p["armp"] = (8 + 52 * r + 6 * math.sin(c) * r, 6 - 6 * r, 46 * r + 9 * (math.cos(c) - 1) * r)
        p["shp"] = (-0.55 * r, 0.95 * r, -0.35 * r)
        return p
    if kind == "burp":                                                    # 1~8 볼록 참음, 9~18 끄윽, 뒤로 행복
        h = _bump(f, 1, 7, 8, 11)
        o = _bump(f, 8, 11, 17, 23)
        p = dict(FULL)
        p["hloc"] = (0, -0.3 * h + 0.25 * o, -0.4 * h + 0.4 * o)
        p["hrot"] = (6 * h + 5 * o, 0, 0)
        p["low"] = tuple(a * (1 + b * h - c * o) for a, b, c in zip(FULL["low"], (0.04, 0.03, -0.03), (0.02, 0.02, -0.02)))
        p["mth"] = (0.62 * o, 0.55 - 0.45 * max(o, h), 2.0 - 0.75 * max(o, 0.6 * h))
        p["ful"] = 1.0 + 0.05 * h - 0.05 * o
        p["blush"] = 1 + 0.15 * h
        return p
    if kind == "shrink":                                                  # 스르르 줄어 강아지만 해짐, 27~36 폴짝 한 번
        t = _e((f - 3) / 23)
        p = _mx(FULL, PUPP, _e((f - 14) / 12))
        p["shut"] = 1.0 if f < 27 else 0.0
        if f < 27:
            p["lid"] = FULL["lid"]
        else:
            q = _e((f - 27) / 4)
            p["lid"] = tuple(a + (b - a) * q for a, b in zip((-21, -20, 0), PUPP["lid"]))
        s = BIG * math.exp(math.log(PUP / BIG) * t)
        w = math.sin(TAU * (f - 3) / 8) * _bump(f, 3, 8, 20, 27) * 0.06
        hop = max(0.0, math.sin(math.pi * (f - 27) / 6)) if 27 <= f <= 33 else 0.0
        sq = _bump(f, 24, 26.5, 26.5, 28.5) + 0.8 * _bump(f, 32, 33.5, 33.5, 36)
        p["ascl"] = (s * (1 + w + 0.09 * sq - 0.05 * hop), s * (1 + w + 0.09 * sq - 0.05 * hop), s * (1 - w - 0.13 * sq + 0.08 * hop))
        p["aloc"] = (0, 0, 0.42 * hop)
        p["hrot"] = (0, 0, 0)
        return p
    if kind == "pup":
        p = _breath(PUPP, u, 0.9)
        p["ascl"] = (PUP,) * 3
        p["tw"] = 17 * math.sin(TAU * 4 * u)
        p["hrot"] = (0, 3.0 * math.sin(TAU * u), 0)
        p["low"] = tuple(a * b for a, b in zip(p["low"], (1, 1, 1)))
        return _blink(p, (f - 1) % 48 + 1, 21)
    raise KeyError(kind)


LEN = dict(roar=20, gulp=24, burp=30, shrink=36)


def _light(k):
    """삼키는 마력 빛 덩이 (굵은 공 겹겹, 반투명 없음)."""
    _ball(k, (0, 0, 0), (0.85, 0.85, 0.85), "#ffe08a", 0.5, 1.6, seg=40)
    for i in range(6):
        a = TAU * i / 6
        _ball(k, (1.25 * math.cos(a), 0.15 * (-1) ** i, 1.25 * math.sin(a)), (0.2, 0.2, 0.2), "#fff3c4", 0.5, 1.8, seg=20)


def _cloud(k):
    for i, (x, y, z, r) in enumerate(((0, 0, 0, 1.0), (0.95, 0.1, -0.12, 0.72), (-0.95, 0.05, -0.1, 0.74), (0.5, 0.15, 0.55, 0.7), (-0.42, 0.1, 0.62, 0.74), (0.05, 0.45, -0.25, 0.75))):
        _ball(k, (x, y, z), (r, r, r * 0.95), CLOUD, 0.95, 0.12, seg=36, lump=0.03, seed=90 + i)


def _build(k, kind, ful=0.0):
    N = LEN.get(kind, 48)
    cyc = kind not in LEN
    J = {}
    far = kind == "far"

    def body(b):
        J["low"] = _pivot(b, "zr_low", (0, 0, 0), lambda q: _lower(q, far))
        if not far:
            J["ful"] = _pivot(b, "zr_belly", BEL, _belly)
        for s in (-1, 1):
            _pivot(b, "zr_foot", (s * 1.95, 2.55, 0), lambda q, s=s: _foot(q, s), rot=(0, 0, -s * 14))
            J["arm", s] = _pivot(b, "zr_arm", (s * SHO[0], SHO[1], SHO[2]), lambda q, s=s: _arm(q, s))
        if kind in ("pup", "shrink"):
            J["tail"] = _pivot(b, "zr_tail", TAIL, _tail)

        def head(h):
            _pivot(h, "zr_head_o", tuple(HC - NECK), face)
        J["head"] = _pivot(b, "zr_head", tuple(NECK), head)

    def face(h):
        _upper(h, far)
        for v in dict.fromkeys(v for _, v in mo):
            J["mouth", v] = _pivot(h, "zr_mouth", (0, 0, 0), lambda q, v=v: _mouth(q, *v))
        if kind == "cry":
            _tears(h)
        for s in (-1, 1):
            y = _fy(s * EX, EZ) - 0.2

            def eye(q, s=s):
                _ball(q, (0, 0, 0), (1, 1, 1), EYEW, 0.25, 0.25 if far else 0.06, seg=56)
                J["iris", s] = _pivot(q, "iris", (0, 0, 0), _iris)
                J["up", s] = _pivot(q, "lidu", (0, 0, 0), lambda z: _col(lambda: Y._lid(z, 1), (LID, INK)))
                J["dn", s] = _pivot(q, "lidd", (0, 0, 0), lambda z: _col(lambda: Y._lid(z, -1), (LID, INK)))
                if kind in ("full", "burp", "shrink"):
                    J["shut", s] = _pivot(q, "shut", (0, 0, 0), lambda z: _col(lambda: Y._shut(z, "smile"), (LID, INK)))
            J["eye", s] = _pivot(h, "eye", (s * EX, y, EZ), eye, rot=(0, 0, -s * 14), scale=ER)
            J["brow", s] = _pivot(h, "brow", (s * EX, y + 0.4, EZ + 1.0), _brow, rot=(0, 0, -s * 14))
            if kind in ("full", "burp", "shrink", "pup"):
                bx, bz = s * 2.2, -0.12
                J["blush", s] = _pivot(h, "blush", (bx, _fy(bx, bz) - 0.02, bz), lambda q: _ball(q, (0, 0, 0), (0.56, 0.2, 0.36), BLUSH, 0.9, 0.05, seg=36), rot=(0, 0, -s * 38))
    fr = list(range(1, N + 1)) if not cyc else list(range(1, N + 2))
    if kind in ("idle", "far", "full"):
        fr = [f for f in fr if f % 2]
    PS = [(f, _pose(kind, f if not cyc else (f - 1) % N + 1, ful)) for f in fr]
    mo = []
    for f, p in PS:
        o, c, w = p["mth"]
        o = 0.0 if o < 0.04 else round(o * 24) / 24
        mo.append((f, (o, round(c * 20) / 20, round(w * 20) / 20)))
    J["all"] = _pivot(k, "zr_all", (0, 0, 0), body)

    ch = {}

    def put(j, attr, f, v):
        ch.setdefault((j, attr), []).append((f, tuple(float(x) for x in v)))
    for f, p in PS:
        put("all", "location", f, p["aloc"]), put("all", "scale", f, p["ascl"] if kind in ("pup", "shrink") else (BIG,) * 3)
        put("low", "scale", f, p["low"])
        put("head", "location", f, np.array((0, 0, NECK[2])) + p["hloc"]), put("head", "rotation_euler", f, p["hrot"]), put("head", "scale", f, p["hscl"])
        if "ful" in J:
            g = p["ful"]
            z = 0.8 + 0.2 * g
            put("ful", "scale", f, (z * p["low"][0], (0.12 + 0.88 * g) * p["low"][1], z * p["low"][2]))
        if "tail" in J:
            put("tail", "scale", f, (p["tail"],) * 3), put("tail", "rotation_euler", f, (0, 58 + p["tw"], 0))
        a, b, tl = p["lid"]
        for s in (-1, 1):
            put(("up", s), "rotation_euler", f, (a, -s * tl, 0))
            put(("dn", s), "rotation_euler", f, (b, 0, 0))
            put(("iris", s), "rotation_euler", f, (p["iris"][1], 0, p["iris"][0] + s * 10))
            z = p["iris"][2]
            put(("iris", s), "scale", f, (z, 1, z))
            put(("eye", s), "scale", f, (ER * p["es"],) * 3)
            z = EZ + 1.02 * (0.35 + 0.65 * p["es"]) + p["brow"][0]
            put(("brow", s), "location", f, (s * EX, _fy(EX, z, 0.3 + 0.45 * _e((z - 1.9) / 0.9)), z))
            put(("brow", s), "rotation_euler", f, (0, -s * p["brow"][1], -s * 14))
            v = p["armp"] if s > 0 else p["armn"]
            put(("arm", s), "rotation_euler", f, (v[0], -s * v[1], s * v[2]))
            put(("arm", s), "location", f, np.array((s * SHO[0], SHO[1], SHO[2])) + (p["shp"] if s > 0 else (0, 0, 0)))
            if ("blush", s) in J:
                put(("blush", s), "scale", f, (p["blush"],) * 3)
            if ("shut", s) in J:
                put(("shut", s), "scale", f, (p["shut"],) * 3)
    for (j, attr), seq in ch.items():
        rot = attr == "rotation_euler"
        if all(max(abs(x - y) for x, y in zip(v, seq[0][1])) < 1e-6 for _, v in seq):
            v = seq[0][1]
            setattr(J[j], attr, tuple(math.radians(x) for x in v) if rot else v)
        else:
            _keys(J[j], attr, seq, "CONSTANT" if j[0] == "shut" else "LINEAR", cyc=cyc, deg=rot)
    ms = {j[1]: ob for j, ob in J.items() if j[0] == "mouth"}
    if len(ms) > 1:
        for v, ob in ms.items():
            sq = [(f, (1.0,) * 3 if v == x else (0.0,) * 3) for f, x in mo]
            _keys(ob, "scale", [s for i, s in enumerate(sq) if i in (0, len(sq) - 1) or s[1] != sq[i - 1][1]], "CONSTANT", cyc=cyc)
    if kind == "gulp":
        q = _pivot(k, "zr_glow", (0, 14, 6), _light)
        pts = [(f, _e((f - 1) / 9) ** 1.1) for f in range(1, 25)]
        _keys(q, "location", [(f, (0, 13.0 - 9.3 * t, 5.9 + 1.1 * math.sin(math.pi * t) - 0.2 * t)) for f, t in pts], "LINEAR")
        _nosh(q)
        _keys(q, "rotation_euler", [(f, (0, 14 * f, 0)) for f, _ in pts], "LINEAR", deg=True)
        _keys(q, "scale", [(f, (0.85 * (1 - _e((f - 8) / 2.5)),) * 3) for f, _ in pts], "LINEAR")
    if kind == "burp":
        q = _pivot(k, "zr_cloud", (0, 5, 6), _cloud)
        L, S = [], []
        for f in range(1, 31):
            t = min(1.0, max(0.0, (f - 10) / 20))
            e = 1 - (1 - t) ** 2.2
            L.append((f, (3.5 * e ** 1.5, 4.05 + 1.8 * e, 5.7 + 3.0 * e * e)))
            S.append((f, (1.15 * Y._pop((f - 10) / 11),) * 3))
        _keys(q, "location", L, "LINEAR")
        _nosh(q)
        _keys(q, "scale", S, "LINEAR")


def _nosh(q):
    """빛과 구름은 그림자 없음."""
    for o in q.children_recursive:
        o.visible_shadow = False


def _tears(h):
    """굵은 눈물: 눈 밑에 맺혔다가 볼을 타고 굴러 떨어짐. 한쪽에 셋씩, 48프레임 반복."""
    for s in (-1, 1):
        for i in range(3):
            q = _pivot(h, "tear", (s * 1.6, 3, 0), _drop)
            L, S, R = [], [], []
            for f in range(1, 50):
                t = ((f - 1) / 48 + i / 3 + (0.16 if s > 0 else 0)) % 1.0
                m, g = min(1.0, t / 0.22), max(0.0, (t - 0.22) / 0.5)
                z = EZ - 0.72 - 3.1 * min(1.2, g) ** 1.7
                x = s * (EX + 0.35 + 0.3 * min(1.0, g))
                y = _fy(x, max(z, -1.75), 0.12) + 0.2 * _e((g - 0.7) / 0.5)
                a = _e(m) * (1 - _e((g - 0.95) / 0.2))
                L.append((f, (x, y, z))), S.append((f, (a, a, a * (1 + 0.15 * min(1, g)))))
            _keys(q, "location", L, "LINEAR", cyc=True)
            _keys(q, "scale", S, "LINEAR", cyc=True)


# ------------------------------------------------------------------ 목록
KINDS = dict(zr_hg_idle=("idle", 0), zr_hg_roar=("roar", 0), zr_hg_gulp=("gulp", 0), zr_hg_talk=("talk", 0), zr_hg_cry=("cry", 0),
             zr_hg_sip=("sip", 0.12), zr_hg_sip2=("sip", 0.45), zr_hg_sip3=("sip", 0.8), zr_hg_full=("full", 1), zr_hg_burp=("burp", 1),
             zr_hg_shrink=("shrink", 1), zr_pup=("pup", 1), zr_hpup=("pup", 1), zr_hg_far=("far", 0))
NAMES = list(KINDS)


def _maker(name):
    def b(k):
        global PLUM, PALM
        old = PLUM, PALM
        if KINDS[name][0] == "far":
            PLUM, PALM = FAR, FAR[1]
        try:
            _build(k, *KINDS[name])
        finally:
            PLUM, PALM = old
    b.__doc__ = b.__name__ = name
    return b


BUILDERS = {n: _maker(n) for n in NAMES}
SIZES = {n: dict(size=(9.4, 8.6, 11.2)) for n in NAMES}
SIZES["zr_pup"] = dict(size=(2.1, 1.7, 1.6))
SIZES["zr_hpup"] = dict(size=(2.1, 1.7, 1.6), hand=True, grip=(-1.5, -0.62, -1.4), hold_rot=(-90.0, 0.0, 0.0))

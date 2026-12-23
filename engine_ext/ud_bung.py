# -*- coding: utf-8 -*-
"""30편 "드래곤을 중고로 샀어요" 아기 드래곤 '붕붕이' 소품 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).
완전 오리지널: 딸기우유빛 통통한 아기 드래곤. 실제 게임·애니·영화의 드래곤을 닮지 않은 창작 디자인.

yg_mon.py 와 같은 방식: kingdom_props 끝에서 BUILDERS / SIZES 에 합쳐 proplib 에서 쓴다 (ud_bung_install.py, 29편 묶음의 yg_mon.py 필요).
원점 = 바닥 가운데, 앞 = +y (카메라 쪽), 앞에서 보면 +x 가 화면 왼쪽. 선 키 약 4.5 (볏 끝까지).
모든 부품은 '서 있는 기본 자세의 좌표'로 만들고, 마디(_joint)로 돌리고 옮긴다. 같은 몸에 자세 값만 바꾸므로 장면이 이어져도 튀지 않는다.
키프레임은 장면 첫 프레임 = 1 기준.
"""
import math
import random

import numpy as np

import game_props as G
import mu_raft as MU
import tw_props as T
import yg_mon as Y

_tube, _pivot, _keys, _spline = G._tube, T._pivot, T._keys, MU._spline
_ball, _smooth, _e, _mix = Y._ball, Y._smooth, Y._e, Y._mix
TAU = 2 * math.pi

# ------------------------------------------------------------------ 색
SKIN, SKIN2, LID = "#f59ab5", "#f27fa2", "#f08cab"
CREAM, WING, CREST = "#fff0d6", "#ffeccb", "#e8688f"
HORN, BROW = "#8a5638", "#a8435f"
EYE_W, IRIS, IRIS2, WHITE, DARK = "#fffaf2", "#4a2a1e", "#7a4a30", "#ffffff", "#5a2432"
BLUSH, MOUTH, TONGUE = "#ff6f8f", "#8a2f42", "#ff9a9a"
TAG, TAG2, STRING = "#ffd23c", "#ffc21f", "#9a6a3c"
HAT, HAT2 = "#6e4830", "#4d3020"
SMOKE, TEAR = "#b9bcc4", "#7fd0ff"
FIRE = ("#ff5a1f", "#ff8a1e", "#ffc62e", "#fff0a0")
RED, RED2 = "#d8342f", "#a92522"

# ------------------------------------------------------------------ 치수 (선 자세)
TC, TR = (0, 0, 1.36), (1.26, 1.12, 1.28)                                 # 몸통
HC, HR = (0, 0.1, 2.92), (1.46, 1.24, 1.12)                                # 머리
MC, MR = (0, 1.0, 2.52), (0.74, 0.6, 0.46)                               # 주둥이
EYE, ER = (0.66, 0.92, 3.16), 0.45
HIP, NECK, SHO = (0, 0, 0.85), (0, -0.1, 2.15), (1.02, 0.2, 1.92)
BUTT = (0, -1.05, 0.72)
WS = 1.22                                                                 # 날개 크기


def _joint(k, name, org, fn, **kw):
    """org 를 축으로 도는 마디. fn 안에서는 기본 자세의 좌표를 그대로 씀."""
    return _pivot(k, name, org, lambda kk: _pivot(kk, name + "_o", tuple(-v for v in org), fn), **kw)


def _puff(k, O, th, color, rough=0.75, emit=0.0, back=None):
    """xz 외곽선 O 를 앞뒤로 도톰하게 부풀린 판 (가운데 두께 th)."""
    O = np.array(O, float)
    c, n = O.mean(0), len(O)
    rings = ((1.0, 0.0), (0.97, 0.34), (0.9, 0.62), (0.76, 0.84), (0.5, 0.96), (0.2, 1.0))
    V, F, st = [], [], []
    for sg in (1, -1):
        h = th / 2 if sg > 0 or back is None else back
        st.append(len(V))
        for s, q in rings:
            V += [(c[0] + (x - c[0]) * s, sg * h * q, c[1] + (z - c[1]) * s) for x, z in O]
        V.append((c[0], sg * h, c[1]))
        b = st[-1]
        for i in range(len(rings) - 1):
            F += [(b + i * n + j, b + i * n + (j + 1) % n, b + (i + 1) * n + (j + 1) % n, b + (i + 1) * n + j) for j in range(n)]
        F += [(b + (len(rings) - 1) * n + j, b + (len(rings) - 1) * n + (j + 1) % n, len(V) - 1) for j in range(n)]
    F += [(st[0] + j, st[0] + (j + 1) % n, st[1] + (j + 1) % n, st[1] + j) for j in range(n)]
    return _smooth(k, V, F, color, rough, emit)


def _decal(k, C, R, O, color, off=0.05, rough=0.6, emit=0.0, c=None):
    """타원 공(C, R) 앞면에 붙는 도톰한 무늬. O = (x, z) 외곽선. 가장자리는 면 속에 묻히고 안쪽은 off 만큼 떠 있음."""
    O = np.array(O, float)
    n = len(O)
    c = O.mean(0) if c is None else np.array(c, float)
    V, F = [], []
    prof = ((1.04, -0.05), (1.0, 0.0), (0.95, 0.6), (0.86, 0.9), (0.66, 1.0), (0.42, 1.0), (0.2, 1.0))

    def y(x, z):
        q = 1 - ((x - C[0]) / R[0]) ** 2 - ((z - C[2]) / R[2]) ** 2
        return C[1] + R[1] * math.sqrt(max(0.0, q))
    for s, h in prof:
        for x, z in c + (O - c) * s:
            V.append((x, y(x, z) + (h * off if h >= 0 else h), z))
    V.append((c[0], y(*c) + off, c[1]))
    m = len(prof)
    F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(m - 1) for j in range(n)]
    F += [((m - 1) * n + j, (m - 1) * n + (j + 1) % n, m * n) for j in range(n)]
    return _smooth(k, V, F, color, rough, emit)


def _oval(cx, cz, a, b, n=40, rot=0.0):
    c, s = math.cos(rot), math.sin(rot)
    return [(cx + a * math.cos(t) * c - b * math.sin(t) * s, cz + a * math.cos(t) * s + b * math.sin(t) * c) for t in np.linspace(0, TAU, n, endpoint=False)]


def _heart(r, n=48):
    O = []
    for t in np.linspace(0, TAU, n, endpoint=False):
        x = 16 * math.sin(t) ** 3
        z = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - 0.6 * math.cos(4 * t)
        O.append((r * x / 16, r * (z + 2.5) / 15))
    return O


# ------------------------------------------------------------------ 몸
def _torso(k):
    _ball(k, TC, TR, SKIN, 0.65, seg=72)
    _ball(k, (0, 0.27, 1.28), (0.98, 0.96, 1.06), CREAM, 0.7, seg=64)
    for z in (0.82, 1.2, 1.58):                                                          # 배의 굵은 마디 무늬
        P = []
        for i in range(25):
            x = 0.62 * (2 * i / 24 - 1) * math.sqrt(1 - ((z - 1.28) / 1.06) ** 2)
            zz = z - 0.05 + 0.1 * (x / 0.62) ** 2
            P.append((x, 0.27 + 0.965 * math.sqrt(max(0, 1 - (x / 0.98) ** 2 - ((zz - 1.28) / 1.06) ** 2)), zz))
        _tube(k, P, [0.045 * min(1, 0.4 + 5 * min(i, 24 - i) / 24) for i in range(25)], "#f2d3a8", 12, 0.7)


def _back(k):
    """나는 자세의 넓고 평평한 등 (사람 자리): 모서리가 둥근 살 방석. 윗면 y = -1.2, 평평한 넓이 약 2.3 x 1.9."""
    n, m, V, F = 72, 36, [], []

    def q(v, e):
        return math.copysign(abs(v) ** e, v)
    for j in range(m + 1):
        a = math.pi * j / m
        for i in range(n):
            t = TAU * i / n
            V.append((1.36 * q(math.sin(a), 0.4) * q(math.cos(t), 0.5), -0.5 - 0.7 * q(math.cos(a), 0.4), 1.22 + 1.16 * q(math.sin(a), 0.4) * q(math.sin(t), 0.5)))
    for j in range(m):
        F += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    _smooth(k, V, F, SKIN, 0.65)


def _spike(k, p, d, r):
    """끝이 둥근 볏 하나."""
    m = 14
    _tube(k, [(p[0] + d[0] * i / m, p[1] + d[1] * (i / m) ** 1.4, p[2] + d[2] * i / m) for i in range(m + 1)], [r * math.sqrt(max(0.0, 1 - (i / m) ** 2.2)) for i in range(m + 1)], CREST, 20, 0.65)


def _wing(k, s):
    """아주 작은 날개: 뿌리 (0.62, -0.92, 2.0) 에서 바깥 위로. 물결진 세 끝."""
    P = [(0, 0), (0.25, 0.42), (0.62, 0.82), (1.02, 0.98), (0.98, 0.66), (0.86, 0.5), (0.98, 0.3), (0.94, 0.1), (0.7, 0.08), (0.66, -0.14), (0.4, -0.16), (0.14, -0.16)]
    C = _spline([(x, 0, z) for x, z in P + P[:1]], 6)[:-1]

    def fn(kk):
        _puff(kk, [(s * p[0] * WS, p[2] * WS) for p in C], 0.19, WING, 0.75)
        for a, b in (((0.1, 0.0), (0.78, 0.74)), ((0.12, -0.04), (0.74, 0.3))):
            _tube(kk, [(s * WS * a[0], 0.0, WS * a[1]), (s * WS * (a[0] + b[0]) / 2, 0.02, WS * (a[1] + b[1]) / 2 + 0.05), (s * WS * b[0], 0.0, WS * b[1])], [0.12, 0.11, 0.05], "#f5cfa2", 16, 0.7)
    _pivot(k, "wingm", (s * 0.72, -0.82, 2.0), fn, rot=(0, s * 14, 0))


def _tail(k):
    P = _spline([(0, -0.7, 0.86), (-0.35, -1.35, 0.62), (-1.05, -1.75, 0.52), (-1.75, -1.6, 0.72), (-2.0, -1.45, 1.12)], 8)
    _ball(k, (0, -0.7, 0.86), (0.61, 0.61, 0.61), SKIN, 0.65, seg=40)
    n = len(P)
    R = [0.62 - 0.42 * (i / (n - 1)) ** 0.8 for i in range(n)]
    # 꼬리 끝을 둥글게 마감 (잘린 원통처럼 보이지 않게): 끝 방향으로 이어지다 하트 밑에서 둥글게 닫힘
    d = np.array(P[-1], float) - np.array(P[-2], float)
    d /= np.linalg.norm(d)
    d2 = (d + np.array((-0.02, 0.0, 1.0))) / 2
    for i in range(1, 13):
        a = math.pi / 2 * i / 12
        P.append(tuple(np.array(P[n - 1], float) + d2 * 0.24 * math.sin(a)))
        R.append(max(0.004, 0.2 * math.cos(a) ** 0.8))
    _tube(k, P, R, SKIN, 28, 0.65)
    _pivot(k, "heart", (-2.05, -1.42, 1.56), lambda kk: _puff(kk, _heart(0.46), 0.42, CREST, 0.6), rot=(0, -10, -12))


def _leg(k, s):
    _ball(k, (s * 0.62, 0.08, 0.6), (0.54, 0.58, 0.56), SKIN, 0.65, seg=40)
    _ball(k, (s * 0.68, 0.36, 0.3), (0.46, 0.66, 0.3), SKIN, 0.65, seg=40)
    for x in (-1, 0, 1):
        _ball(k, (s * 0.68 + 0.25 * x, 0.94 - 0.07 * abs(x), 0.2), (0.13, 0.16, 0.13), CREAM, 0.6, seg=20)


def _armtube(k):
    _tube(k, [(0, 0, 0.12), (0, 0, -0.15), (0, 0, -0.5), (0, 0, -0.85), (0, 0, -1.0)], [0.24, 0.31, 0.28, 0.25, 0.22], SKIN, 24, 0.65)


def _hand(k):
    _ball(k, (0, 0, 0), (0.29, 0.29, 0.29), SKIN, 0.65, seg=36)


# ------------------------------------------------------------------ 머리
def _head(k, horns=True, fins=0.8):
    _ball(k, HC, HR, SKIN, 0.62, seg=80)
    for s in (-1, 1):
        _ball(k, (s * 0.86, 0.5, 2.52), (0.56, 0.52, 0.46), SKIN, 0.62, seg=48)              # 넓은 볼
        if horns:
            C = _spline([(s * 0.5, -0.12, 3.75), (s * 0.62, -0.14, 4.06), (s * 0.66, -0.1, 4.36)], 12)
            m = len(C) - 1
            _tube(k, C, [0.235 * math.sqrt(max(0.0, 1 - max(0.0, (i / m - 0.55) / 0.45) ** 2)) * (1 - 0.12 * i / m) for i in range(m + 1)], HORN, 28, 0.55)
        # 귀 자리의 물결 지느러미 (뾰족하지 않게 둥근 세 끝)
        E = [(-0.1, 0.3), (0.3, 0.44), (0.74, 0.66), (0.72, 0.42), (0.6, 0.24), (0.98, 0.16), (0.9, -0.02), (0.6, -0.1), (0.72, -0.36), (0.5, -0.42), (0.2, -0.32), (-0.1, -0.24)]
        C = _spline([(x, 0, z) for x, z in E + E[:1]], 6)[:-1]

        def fin(kk, s=s, C=C):
            _puff(kk, [(s * p[0], p[2]) for p in C], 0.2, CREST, 0.65)
            for x, z in ((0.6, 0.46), (0.76, 0.1), (0.52, -0.26)):
                _tube(kk, [(s * 0.02, 0.0, z * 0.25), (s * x * 0.55, 0.03, z * 0.62), (s * x, 0.0, z)], [0.13, 0.115, 0.05], SKIN2, 16, 0.65)
        _pivot(k, "fin", (s * 1.28, -0.15, 3.05), fin, rot=(0, s * -4, -s * 20), scale=fins)
    _ball(k, MC, MR, "#f8a6bd", 0.6, seg=64)
    for s in (-1, 1):
        _ball(k, (s * 0.27, 1.38, 2.86), (0.17, 0.16, 0.13), "#f8a6bd", 0.6, seg=28)            # 봉긋한 콧구멍
        _ball(k, (s * 0.285, 1.515, 2.88), (0.075, 0.05, 0.055), DARK, 0.6, seg=20)
    for y, z, dy, dz, r in ((0.42, 3.92, -0.08, 0.4, 0.19), (-0.1, 3.98, -0.2, 0.46, 0.23), (-0.62, 3.78, -0.36, 0.38, 0.22), (-1.0, 3.38, -0.42, 0.2, 0.2)):  # 정수리 볏
        _spike(k, (0, y, z), (0, dy, dz), r)


def _mouth(k, kind):
    O, C = [], MC
    z0 = 2.44

    def line(f, w, r=0.05):
        n = 29
        P = []
        for i in range(n):
            u = 2 * i / (n - 1) - 1
            x, z = w * u, z0 + f(u)
            q = 1 - (x / MR[0]) ** 2 - ((z - C[2]) / MR[2]) ** 2
            P.append((x, C[1] + (MR[1] + 0.012) * math.sqrt(max(0.0, q)), z))
        _tube(k, P, [r * min(1.0, 0.45 + 6 * min(i, n - 1 - i) / n) for i in range(n)], DARK, 14, 0.6)
    if kind == "cat":
        line(lambda u: 0.03 - 0.075 * abs(math.sin(math.pi * u)) + 0.05 * u * u, 0.36)
    elif kind == "smile":
        line(lambda u: -0.1 + 0.16 * u * u, 0.42)
    elif kind == "flat":
        line(lambda u: -0.02 * u * u, 0.26)
    elif kind == "sad":
        line(lambda u: 0.02 - 0.13 * u * u, 0.32)
    elif kind == "wobble":
        line(lambda u: -0.02 + 0.045 * math.cos(3 * math.pi * u), 0.36)
    elif kind == "awk":                                                               # 머쓱: 한쪽만 올라간 입
        line(lambda u: -0.04 + 0.05 * u + 0.07 * u * u, 0.32)
    elif kind == "o":
        _decal(k, MC, MR, _oval(0, z0, 0.17, 0.15), MOUTH, 0.05)
    elif kind in ("open", "wail"):
        w, h = (0.44, 0.34) if kind == "open" else (0.42, 0.36)
        for t in np.linspace(0, TAU, 48, endpoint=False):
            c, s = math.cos(t), math.sin(t)
            if kind == "open":                                                       # 위가 납작한 웃는 입
                O.append((w * c, z0 + 0.08 + (0.07 * abs(c) ** 2 if s > 0 else h * s + 0.07 * abs(c) ** 2)))
            else:                                                                   # 아래가 넓은 우는 입
                O.append((w * c * (1 - 0.22 * s), z0 - 0.08 + (0.24 if s > 0 else 0.13) * s))
        _decal(k, MC, MR, O, MOUTH, 0.05, c=(0, z0 - 0.02))
        zt = z0 - 0.13 if kind == "open" else z0 - 0.13
        _decal(k, MC, MR, _oval(0, zt, 0.21, 0.085 if kind == "open" else 0.06), TONGUE, 0.1)


def _eyeball(k):
    _ball(k, (0, 0, 0), (1, 0.94, 1.06), EYE_W, 0.25, 0.04, seg=64)


def _iris(k, shine):
    _ball(k, (0, 0.5, 0), (0.83, 0.55, 0.9), IRIS, 0.22, seg=56)
    _ball(k, (0, 0.62, -0.3), (0.5, 0.45, 0.42), IRIS2, 0.3, seg=40)
    g = 1.25 if shine else 1.0
    for x, z, r in ((0.3, 0.34, 0.24), (-0.28, -0.3, 0.13)) + (((-0.32, 0.26, 0.1),) if shine else ()):
        _ball(k, (x, 1.06 - 0.34 * (x * x + z * z), z), (r * g, 0.1, r * g), WHITE, 0.3, 0.7, seg=24)


def _lid(k, sg):
    n, m = 64, 16
    V, F = [], []
    prof = [(1.24 * math.cos(a), 1.24 * math.sin(a)) for a in np.linspace(math.pi / 2, 0, m)]
    prof += [(1.22, -0.05), (1.17, -0.065), (1.14, -0.05), (1.13, 0.0)]
    prof += [(1.13 * math.cos(a), 1.13 * math.sin(a)) for a in np.linspace(0.15, math.pi / 2, 6)]
    for r, z in prof:
        V += [(r * math.cos(TAU * i / n), r * math.sin(TAU * i / n), sg * z) for i in range(n)]
    for j in range(len(prof) - 1):
        F += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    _smooth(k, V, F, LID, 0.65)


def _shut(k, kind, s):
    """감은 눈의 굵은 선: smile(반달) / sleep(아래로 볼록) / tight(꽉 감은 > < )."""
    P = []
    for i in range(33):
        u = 2 * i / 32 - 1
        if kind == "tight":                                                           # 안쪽으로 모이는 꺾쇠
            az, el = 40 * (1 - 2 * abs(u)) * -s, 26 * u
        else:
            az, el = 56 * u, (22 - 44 * u * u if kind == "smile" else -30 + 26 * u * u)
        az, el = math.radians(az), math.radians(el)
        P.append((1.26 * math.cos(el) * math.sin(az), 1.26 * math.cos(el) * math.cos(az), 1.26 * math.sin(el)))
    _tube(k, P, [0.12 * min(1.0, 0.45 + 5 * min(i, 32 - i) / 32) for i in range(33)], DARK, 14, 0.6)


def _brow(k):
    P = _spline([(-0.3, -0.05, -0.03), (-0.12, 0.01, 0.03), (0.12, 0.01, 0.03), (0.3, -0.05, -0.03)], 6)
    n = len(P)
    _tube(k, P, [0.02 + 0.055 * math.sin(math.pi * i / (n - 1)) ** 0.6 for i in range(n)], BROW, 16, 0.7)


def _drop(k, col=TEAR):
    n, m, V, F = 40, 24, [], []
    for j in range(m + 1):
        t = math.pi * j / m
        z, r = -0.28 + 0.28 * math.cos(t), 0.2 * math.sin(t) * math.sin(t / 2) ** 1.3
        V += [(r * math.cos(TAU * i / n), 0.85 * r * math.sin(TAU * i / n), z) for i in range(n)]
    for j in range(m):
        F += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    _smooth(k, V, F, col, 0.15, 0.25)
    _ball(k, (0.06, 0.13, -0.35), (0.045, 0.045, 0.07), WHITE, 0.3, 0.8, seg=20)


# ------------------------------------------------------------------ 딸린 것
def _tags(k):
    """노란 반품 딱지 9장 (글자 없음). 세 겹으로 0.1 씩 띄워 겹친 면이 없음."""
    n = 60
    ring = [(1.08 * math.sin(TAU * i / n), 0.12 + 0.98 * math.cos(TAU * i / n), 2.06 - 0.1 * math.cos(TAU * i / n)) for i in range(n + 1)]
    _tube(k, ring, 0.06, STRING, 14, 0.8)
    r = random.Random(9)
    W, H = 0.46, 0.68
    O = []
    for cx, cz, a0 in ((W / 2 - 0.1, -0.1, 0), (-W / 2 + 0.1, -0.1, 90), (-W / 2 + 0.1, -H + 0.1, 180), (W / 2 - 0.1, -H + 0.1, 270)):
        O += [(cx + 0.1 * math.cos(math.radians(a0 + 15 * j)), cz + 0.1 * math.sin(math.radians(a0 + 15 * j))) for j in range(7)]
    for i in range(9):
        a = math.radians(-54 + 13.5 * i)
        d = 0.1 + 0.1 * (i * 2 % 3)
        p = ((1.08 + d) * math.sin(a), 0.12 + (0.98 + d) * math.cos(a), 2.06 - 0.1 * math.cos(a))

        def tag(kk, i=i):
            import bmesh  # noqa: F401
            V = [(x, 0.03, z) for x, z in O] + [(x, -0.03, z) for x, z in O]
            m = len(O)
            G._mesh(kk, V, [tuple(range(m)), tuple(range(2 * m - 1, m - 1, -1))] + [(j, (j + 1) % m, m + (j + 1) % m, m + j) for j in range(m)], (TAG, TAG2)[i % 2], 0.8, smooth=False)
            _ball(kk, (0, 0.03, -0.13), (0.065, 0.035, 0.065), STRING, 0.7, seg=20)
        _pivot(k, "tag_%d" % i, p, tag, rot=(13, r.uniform(-13, 13), -math.degrees(a)))


def _hat(k):
    """판매자의 밤색 중절모. 원점 = 챙 밑 가운데, 머리에 씌우는 크기 (안지름 약 2.1)."""
    n = 72
    prof = [(1.0, 0.02), (1.3, -0.02), (1.6, 0.0), (1.86, 0.08), (1.93, 0.15), (1.9, 0.21), (1.62, 0.13), (1.3, 0.11), (1.14, 0.15), (1.1, 0.3), (1.07, 0.6), (1.02, 0.95), (0.94, 1.14), (0.78, 1.24), (0.5, 1.22), (0.25, 1.16), (0.001, 1.14)]
    V, F = [], []
    for r, z in prof:
        for i in range(n):
            t = TAU * i / n
            x, y = r * math.sin(t), r * math.cos(t)
            zz = z - (0.17 * math.exp(-(x / 0.3) ** 2) if z > 1.0 else 0.0)                # 가운데 골
            pin = 1 - (0.14 * math.exp(-((abs(math.degrees(t if t < math.pi else t - TAU)) - 32) / 20) ** 2) * min(1, max(0, (z - 0.55) / 0.5)))
            V.append((x * pin, y * pin, zz + (0.1 * (x / 1.9) ** 2 if r > 1.2 else 0)))
    for j in range(len(prof) - 1):
        F += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    _smooth(k, V, F, HAT, 0.85)
    m = 60
    for z in (0.3,):
        V, F = [], []
        for r, q in ((1.02, -0.13), (1.15, -0.13), (1.17, 0.0), (1.14, 0.13), (1.0, 0.13)):
            V += [(r * math.cos(TAU * i / m), r * math.sin(TAU * i / m), z + q) for i in range(m)]
        for j in range(4):
            F += [(j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i) for i in range(m)]
        _smooth(k, V, F, HAT2, 0.8)


def _handset(k):
    """빨간 수화기: 길이 1.5, 세로로 세움. 원점 = 손잡이 가운데, 귀·입 쪽이 -x."""
    _tube(k, _spline([(-0.12, 0, 0.62), (0.08, 0, 0.42), (0.14, 0, 0), (0.08, 0, -0.42), (-0.12, 0, -0.62)], 6), 0.13, RED, 20, 0.35)
    for s in (-1, 1):
        k.cyl(0.29, 0.24, (-0.2, 0, s * 0.64), RED, rot=(0, 90, 0), sides=40, rough=0.35, bevel=0.06)
        k.cyl(0.21, 0.1, (-0.35, 0, s * 0.64), RED2, rot=(0, 90, 0), sides=36, rough=0.5, bevel=0.03)


def _paper(k):
    """꼭 안은 광고지 (글자 없이 크레파스 분홍 드래곤 낙서). 정면 +y."""
    W, H = 1.5, 1.9
    O = [(-W / 2, -H / 2), (W / 2, -H / 2 + 0.05), (W / 2 - 0.03, H / 2), (-W / 2 + 0.04, H / 2 - 0.04)]
    V = [(x, 0.04, z) for x, z in O] + [(x, -0.04, z) for x, z in O]
    G._mesh(k, V, [(0, 1, 2, 3), (7, 6, 5, 4)] + [(j, (j + 1) % 4, 4 + (j + 1) % 4, 4 + j) for j in range(4)], "#f3dfae", 0.9, smooth=False)
    _ball(k, (0, 0.05, -0.1), (0.36, 0.05, 0.3), "#f27fa2", 0.9, seg=32)
    _ball(k, (0.2, 0.06, 0.28), (0.24, 0.06, 0.22), "#f27fa2", 0.9, seg=32)
    for z in (0.68,):
        _tube(k, [(-0.5, 0.05, z), (0, 0.055, z + 0.03), (0.5, 0.05, z)], 0.045, "#6e4830", 10, 0.9)


def _fire(k, org, d, L, R, P, kind="loop", n=16, seed=3):
    """불꽃: org 에서 d 방향으로 길이 L, 가장 굵은 반지름 R. loop: P 프레임 반복, burst: (시작, 끝) 한 번."""
    rnd = random.Random(seed)
    d = np.array(d, float) / np.linalg.norm(d)
    a = np.cross(d, (1, 0, 0))
    a /= np.linalg.norm(a)
    b = np.cross(d, a)
    from mathutils import Vector
    rot = tuple(math.degrees(v) for v in Vector(d).to_track_quat("Z", "Y").to_euler())
    org = np.array(org, float)

    def tongue(kk, col, em):
        V, F, N, M = [], [], 40, 22
        for j in range(M + 1):
            t = j / M
            r = max(0.001, math.sqrt(max(0.0, 1 - (1 - t / 0.26) ** 2)) if t < 0.26 else (0.5 + 0.5 * math.cos(math.pi * (t - 0.26) / 0.74)) ** 0.85)
            V += [(r * math.cos(TAU * i / N), r * math.sin(TAU * i / N), 3.4 * t - 0.88) for i in range(N)]
        for j in range(M):
            F += [(j * N + i, j * N + (i + 1) % N, (j + 1) * N + (i + 1) % N, (j + 1) * N + i) for i in range(N)]
        _smooth(kk, V, F, col, 0.6, em)
    # loop: 불꽃 혀는 같은 색 겉불(shell) 속에서만 나고 사라져서, 안쪽 불을 뚫고 점처럼 튀는 곳이 없음
    LAY = ((n, 1.0, 1.0, FIRE[0], 0.9), (n, 0.8, 0.78, FIRE[1], 1.2), (int(n * 0.75), 0.56, 0.56, FIRE[2], 1.6), (int(n * 0.5), 0.34, 0.36, FIRE[3], 2.0))
    for layer, (cnt, lf, rf, col, em) in enumerate(LAY[:1] if kind == "loop" else LAY):
        for i in range(cnt):
            ph, an, sp = i / cnt, TAU * (i * 0.382 + 0.13 * layer), rnd.uniform(0.25, 0.75)
            p = _pivot(k, "fire", (0, 0, 0), lambda kk: tongue(kk, col, em), rot=rot)
            lo, sc = [], []
            fr = range(1, P + 2) if kind == "loop" else range(1, P[1] + 1)
            for f in fr:
                if kind == "loop":
                    t = ((f - 1) * 2 / P + ph) % 1.0                                      # 한 덩이는 반 바퀴마다 새로 나옴
                    g = 1.0
                    if (f - 1) * 2 / P + ph >= 1 and t < 2 / P * 0.5:
                        t = 0.0
                else:
                    s0, s1 = P
                    t = (f - s0 - ph * (s1 - s0) * 0.42) / ((s1 - s0) * 0.55)
                    g = 1.0
                if t <= 0 or t >= 1:
                    r, t = 0.0, min(1.0, max(0.0, t))
                else:
                    r = R * rf * g * min(1.0, 0.42 + 1.4 * t) * min(1.0, (1 - t) / 0.55) ** 0.7 * min(1.0, t / 0.05)
                w = R * rf * (0.8, 0.8, 0.3, 0.2)[layer] * sp * math.sin(math.pi * min(1, t * 1.1)) if t > 0 else 0
                pos = org + d * L * lf * (0.5 + 0.42 * t if kind == "loop" else t ** 0.9) + (a * math.cos(an + 2.0 * t) + b * math.sin(an + 2.0 * t)) * w
                lo.append((f, tuple(pos)))
                sc.append((f, (r * 0.5, r * 0.5, r * (0.95 + 0.5 * t))))
            _keys(p, "location", lo, "LINEAR", cyc=kind == "loop")
            _keys(p, "scale", sc, "LINEAR", cyc=kind == "loop")
    if kind == "loop":                                                                    # 끊기지 않는 굵은 심지
        for q, (at, lf, rf, col, em) in enumerate(((0.0, 0.7, 0.62, FIRE[1], 1.2), (0.24, 0.74, 0.8, FIRE[0], 0.9))):       # 안불, 겉불
            p = _pivot(k, "core", tuple(org + d * L * at), lambda kk: tongue_core(kk, col, em), rot=rot)
            _keys(p, "scale", [(f, (R * rf * (1 + 0.05 * math.sin(TAU * (3 * (f - 1) / P + q * 0.3))),) * 2 + (L * lf * (1 + 0.07 * math.sin(TAU * (4 * (f - 1) / P + q * 0.21))),)) for f in range(1, P + 2)], "LINEAR", cyc=True)


def tongue_core(k, col, em):
    V, F, N, M = [], [], 40, 24
    for j in range(M + 1):
        t = j / M
        r = (0.3 + 0.7 * min(1, t / 0.3) ** 0.8) * (0.5 + 0.5 * math.cos(math.pi * max(0, (t - 0.3) / 0.7))) if j < M else 0.001
        V += [(r * math.cos(TAU * i / N), r * math.sin(TAU * i / N), t) for i in range(N)]
    for j in range(M):
        F += [(j * N + i, j * N + (i + 1) % N, (j + 1) * N + (i + 1) % N, (j + 1) * N + i) for i in range(N)]
    F.append(tuple(range(N)))
    _smooth(k, V, F, col, 0.6, em)


# ------------------------------------------------------------------ 자세 값
# arm = (화면 왼손 x, y, z), arm2 = 화면 오른손 (x 는 뒤집어 씀). lid = (위, 아래 각, 기울기), iris = (좌우, 위아래, 크기), brow = (올림, 기울기: + 화남)
STAND = dict(base=(0, 0, 0), brt=(0, 0, 0), body=(0, 0, 0), brot=(0, 0, 0), tsc=(1, 1, 1), head=(0, 0, 0), hrot=(0, 0, 0), arm=(1.42, 0.62, 1.28), arm2=(1.42, 0.62, 1.28), wing=(0,),
             leg=(0, 0, 0), lrot=(0, 0, 0), leg2=(0, 0, 0), lrot2=(0, 0, 0), tail=(0, 0, 0), lid=(62, -66, 0), iris=(0, 0, 1), brow=(0.1, -14), cheek=(0.9,), blush=(1,), tear=(0,), m=("cat",))
FLYB = dict(STAND, base=(0, 0, 0), brt=(-88, 0, 0), hrot=(74, 0, 0), head=(0, 0.16, 0.95), arm=(1.3, 0.75, 2.55), arm2=(1.3, 0.75, 2.55), leg=(0, 0.0, -0.05), lrot=(50, 0, 0), leg2=(0, 0.0, -0.05), lrot2=(50, 0, 0),
            tail=(72, 0, 0), wing=(0,), lid=(66, -60, 0), brow=(0.12, -8), m=("open",))
FLY_Z = 1.35                                                                   # 나는 자세에서 몸통 축의 높이
SEAT = (0, -1.2, 0.8)                                                        # 등 위 앉는 자리 (선 자세 좌표)


def _breath(p, u, a=1.0):
    b = 0.5 - 0.5 * math.cos(TAU * u)
    p = dict(p)
    s, h = p["tsc"], p["head"]
    p["tsc"] = (s[0] * (1 + 0.02 * a * b), s[1] * (1 + 0.03 * a * b), s[2] * (1 + 0.016 * a * b))
    p["head"] = (h[0], h[1], h[2] + 0.05 * a * b)
    for q in ("arm", "arm2"):
        v = p[q]
        p[q] = (v[0] + 0.03 * a * b, v[1], v[2] + 0.03 * a * b)
    return p


def _blink(p, f, *at):
    for f0 in at:
        d = abs(f - f0)
        if d < 3.5:
            t = _e(1 - d / 3.5)
            a = p["lid"]
            p = dict(p, lid=(a[0] + (-16 - a[0]) * t, a[1] + (-22 - a[1]) * t, a[2] * (1 - 0.6 * t)))
    return p


def _sweep(a, b, t):
    """자세 섞기 (입 모양은 그대로)."""
    q = _mix({x: v for x, v in a.items() if x != "m"}, {x: v for x, v in b.items() if x != "m"}, t)
    q["m"] = a["m"] if t < 0.5 else b["m"]
    return q


CLOSED = dict(smile=(-34, -40, 0), sleep=(-16, -22, 0), tight=(-8, -14, 0))
SHUT = dict(happy="smile", flap="tight", cry="sleep", push="tight", hug="sleep", puff="tight", stuck="tight")


def _pose(kind, f):
    u, v = (f - 1) / 48 % 1.0, (f - 1) / 24 % 1.0
    S, C = (lambda n, ph=0.0, q=None: math.sin(TAU * (n * (u if q is None else q) + ph))), math.cos
    if kind == "base":                                                         # 어리둥절: 고개를 갸웃
        t = _e((f - 6) / 8) * (1 - _e((f - 36) / 9))
        p = _breath(STAND, 2 * u % 1.0)
        p["hrot"] = (0, 9 * t, 5 * t)
        p["iris"] = (0, 4 * t, 1)
        p["tail"] = (0, 0, 7 * S(1))
        return _blink(p, f, 18, 40)
    if kind == "look":                                                         # 고개 숙이고 눈치
        p = _breath(dict(STAND, hrot=(-15, 0, 0), head=(0, 0.1, -0.12), arm=(0.42, 1.52, 1.12), arm2=(0.42, 1.52, 1.12), lid=(40, -58, -18), brow=(0.06, -24), tail=(0, 0, 10), m=("wobble",)), 2 * u % 1.0, 0.8)
        g = 1 if 4 < f < 20 else (-1 if 27 < f < 43 else 0)
        h = {1: _e((f - 4) / 4) * (1 - _e((f - 16) / 4)), -1: _e((f - 27) / 4) * (1 - _e((f - 39) / 4)), 0: 0}[g]
        p["iris"] = (17 * g * h, 13, 1)
        w = 0.05 * S(4)
        p["arm"], p["arm2"] = (0.3, 1.55, 1.12 + w), (0.3, 1.55, 1.12 - w)
        return _blink(p, f, 23)
    if kind == "phone":                                                        # 웅크려 앉아 수화기를 든 채 굳음
        p = dict(STAND, base=(0, 0, -0.32), brot=(3, 0, 0), leg=(0.14, 0.42, 0.33), lrot=(8, 0, 6), leg2=(0.14, 0.42, 0.33), lrot2=(8, 0, 6), hrot=(0, -4, 0), arm=(1.78, 0.62, 2.62), arm2=(0.62, 1.55, 1.3),
                 lid=(84, -84, 0), iris=(0, 0, 0.62), brow=(0.2, -12), m=("wobble",), tail=(0, 0, 48), wing=(-84,), blush=(0.7,))
        j = 0.012 * S(12)
        p["head"] = (j, 0, 0)
        p["body"] = (-j, 0, 0)
        return p
    if kind == "plead":
        p = _breath(dict(STAND, hrot=(8, 0, 0), arm=(0.2, 1.62, 1.42), arm2=(0.2, 1.62, 1.42), lid=(72, -58, -8), iris=(0, 5, 1.08), brow=(0.14, -28), m=("wobble",), tear=(0.45,), blush=(1.15,)), 2 * u % 1.0)
        p["hrot"] = (8, 5 * S(1), 0)
        w = 0.05 * S(3)
        p["arm"], p["arm2"] = (0.2, 1.62, 1.42 + w), (0.2, 1.62, 1.42 + w)
        p["tear"] = (0.5 + 0.06 * S(2),)
        p["tail"] = (0, 0, 10 * S(2))
        return p
    if kind == "happy":                                                        # 두 번 통통
        w = 2 * u % 1.0
        h = max(0.0, math.sin(math.pi * min(1, max(0, (w - 0.18) / 0.64))))
        sq = max(0.0, math.cos(TAU * w)) ** 3
        p = dict(STAND, lid=CLOSED["smile"], brow=(0.14, -8), m=("open",), blush=(1.25,), cheek=(1.0,))
        p["base"] = (0, 0, 0.62 * h)
        p["tsc"] = (1 + 0.05 * sq, 1 + 0.05 * sq, 1 - 0.08 * sq + 0.03 * h)
        p["body"], p["head"] = (0, 0, -0.06 * sq), (0, 0, -0.12 * sq + 0.05 * h)
        a = 1.25 + 1.0 * h
        p["arm"], p["arm2"] = (1.55 + 0.1 * h, 0.5, a), (1.55 + 0.1 * h, 0.5, a)
        p["hrot"] = (4 * h, 7 * S(1), 0)
        p["lrot"] = p["lrot2"] = (-18 * h, 0, 0)
        p["wing"] = (32 * S(6),)
        p["tail"] = (0, 0, 16 * S(2))
        return p
    if kind == "flap":                                                         # 까치발로 폴짝, 못 뜸
        h = max(0.0, math.sin(math.pi * min(1, max(0, (v - 0.3) / 0.4))))
        up = _e(v / 0.25) * (1 - _e((v - 0.72) / 0.25))
        p = dict(STAND, lid=CLOSED["tight"], brow=(-0.02, 18), m=("wobble",), blush=(1.35,), cheek=(1.2,))
        p["base"] = (0, 0, 0.3 * h + 0.05 * up)
        p["lrot"] = p["lrot2"] = (-20 * up, 0, 0)
        p["leg"] = p["leg2"] = (0, -0.06 * up, 0.1 * up)
        p["body"] = (0, 0, 0.12 * up)
        p["hrot"] = (9 * up, 2 * S(3, 0, v), 0)
        p["head"] = (0, 0, 0.08 * up)
        w = 0.28 * S(4, 0, v)
        p["arm"], p["arm2"] = (1.72, 0.3, 1.9 + w), (1.72, 0.3, 1.9 + w)
        p["wing"] = (48 * S(4, 0, v),)
        p["tail"] = (-8 * up, 0, 0)
        return p
    if kind == "hat":
        p = _breath(dict(STAND, hrot=(-14, 0, 0), head=(0, 0.12, -0.14), brot=(-3, 0, 0), arm=(1.24, 0.62, 1.05), arm2=(1.24, 0.62, 1.05), lid=(30, -52, -22), iris=(0, -9, 1), brow=(0.02, -26), m=("sad",), tail=(-10, 0, -8)), u, 1.2)
        return _blink(p, f, 26)
    if kind == "hatwalk":
        p = dict(_pose("hat", 1))
        a = S(1, 0, v)
        l1, l2 = max(0.0, a), max(0.0, -a)
        c = C(TAU * v)
        p["leg"], p["leg2"] = (0, 0.26 * -c, 0.16 * l1), (0, 0.26 * c, 0.16 * l2)
        p["lrot"], p["lrot2"] = (-12 * l1, 0, 0), (-12 * l2, 0, 0)
        p["body"] = (0.07 * -a, 0, 0.05 * abs(a) - 0.03)
        p["brot"] = (-5, 4 * a, 0)
        p["hrot"] = (-15 + 2.5 * S(2, 0.1, v), -3 * a, 0)
        p["arm"], p["arm2"] = (1.22, 0.55 + 0.2 * c, 1.02), (1.22, 0.55 - 0.2 * c, 1.02)
        p["tail"] = (-10, 0, 9 * a)
        return p
    if kind == "cry":
        b = 0.5 - 0.5 * C(TAU * 4 * u)
        p = dict(STAND, hrot=(9 + 3 * b, 0, 0), lid=CLOSED["sleep"], brow=(0.12, -30), m=("wail",), tear=(1 + 0.12 * S(2),), blush=(1.3,), arm=(1.38, 0.95, 1.7 + 0.1 * b), arm2=(1.38, 0.95, 1.7 + 0.1 * b))
        p["head"] = (0, 0, 0.06 * b)
        p["tsc"] = (1 + 0.02 * b, 1 + 0.025 * b, 1 + 0.02 * b)
        p["hrot"] = (9 + 3 * b, 3 * S(2), 0)
        p["tail"] = (0, 0, 6 * S(2))
        return p
    if kind == "push":                                                         # 1→24 힘 꽉
        t = _e((f - 1) / 9)
        j = (0.028 * math.sin(f * 1.7)) * _e((f - 8) / 6)
        q = _sweep(STAND, dict(STAND, body=(0, 0, -0.14), tsc=(1.1, 1.1, 0.93), head=(0, 0.06, -0.24), hrot=(-6, 0, 0), arm=(1.3, 0.98, 1.42), arm2=(1.3, 0.98, 1.42), lid=CLOSED["tight"], brow=(-0.06, 24), cheek=(1.42,), blush=(2.1,), tail=(-26, 0, 0), wing=(24,), m=("wobble",)), t)
        q["head"] = (q["head"][0] + j, q["head"][1], q["head"][2] + 0.5 * j)
        q["body"] = (q["body"][0] - 0.6 * j, 0, q["body"][2])
        q["wing"] = (24 * t + 130 * j,)
        q["m"] = ("cat",) if f < 5 else ("wobble",)
        return q
    if kind == "puff":                                                         # 1~11 들숨, 12~15 푸슉, 끝은 머쓱
        i, o, z = _e((f - 1) / 10) * (1 - _e((f - 11.5) / 2)), _e((f - 11.5) / 2) * (1 - _e((f - 15) / 4)), _e((f - 15) / 6)
        p = dict(STAND)
        p["tsc"] = (1 + 0.1 * i, 1 + 0.12 * i, 1 + 0.05 * i)
        p["head"] = (0, -0.1 * i + 0.16 * o, 0.1 * i - 0.06 * o)
        p["hrot"] = (13 * i - 9 * o - 3 * z, 7 * z, 9 * z)
        p["cheek"] = (0.9 + 0.5 * i,)
        a = 1.28 + 0.35 * i
        p["arm"], p["arm2"] = (1.5 + 0.08 * i, 0.55 + 0.2 * z, a), (1.5 + 0.08 * i - 0.5 * z, 0.55 + 0.9 * z, a + 0.0 * z)
        op = STAND["lid"]
        c = _e((f - 5) / 3) * (1 - _e((f - 13) / 3))
        p["lid"] = tuple(x + (y - x) * c for x, y in zip(op, CLOSED["tight"]))
        if z > 0:
            p["lid"] = (p["lid"][0] - 14 * z, p["lid"][1] + 6 * z, -10 * z)
        p["iris"] = (16 * z, 4 * z, 1)
        p["brow"] = (0.05 + 0.08 * z, -6 + 26 * c - 14 * z)
        p["blush"] = (1 + 0.5 * z + 0.3 * i,)
        p["m"] = ("flat",) if f < 12 else (("o",) if f < 17 else ("awk",))
        return p
    if kind == "butt":                                                         # 비스듬히 뒤로 돌아선 자세
        i, o = _e((f - 1) / 7) * (1 - _e((f - 8) / 1.5)), _e((f - 8) / 2) * (1 - _e((f - 13) / 8))
        z = _e((f - 9) / 3)
        p = dict(STAND, brt=(0, 0, 138), hrot=(0, 0, -84), tail=(-34, 0, -38), arm=(1.4, 0.7, 1.4), arm2=(1.4, 0.7, 1.4))
        p["body"] = (0, 0.22 * o, -0.1 * i)
        p["base"] = (0, 0, 0.42 * math.sin(math.pi * min(1, max(0, (f - 8) / 8))))
        p["tsc"] = (1 + 0.05 * i, 1 + 0.05 * i, 1 - 0.05 * i)
        p["hrot"] = (2 + 5 * o, 0, -60 - 26 * z)
        p["lid"] = (62 + 22 * z, -66 - 18 * z, 0)
        p["iris"] = (-14, 0, 1 - 0.3 * z)
        p["brow"] = (0.05 + 0.16 * z, -6 - 8 * z)
        w = 0.55 * z
        p["arm"], p["arm2"] = (1.42 + 0.2 * z, 0.62, 1.28 + w), (1.42 + 0.2 * z, 0.62, 1.28 + w)
        p["lrot"] = p["lrot2"] = (-14 * o, 0, 0)
        p["wing"] = (-74 + 7 * z * math.sin(f * 1.3),)                       # 접어 내려 얼굴과 겹치지 않게
        p["m"] = ("cat",) if f < 9 else ("o",)
        return p
    if kind in ("fly", "up"):
        p = dict(FLYB)
        a = S(1, 0, v)
        p["base"] = (0, 0, FLY_Z + 0.09 * a)
        p["brt"] = (-88 + 1.6 * S(1, 0.2, v), 1.5 * S(1, 0.4, v), 0)
        p["head"] = (0, 0.16, 0.95 + 0.03 * S(2, 0, v))
        p["wing"] = (18 + 34 * S(4, 0, v),)
        w = 0.05 * S(3, 0, v)
        p["arm"], p["arm2"] = (1.3, 0.75 + w, 2.55), (1.3, 0.75 - w, 2.55)
        p["lrot"], p["lrot2"] = (50 + 7 * S(3, 0, v), 0, 0), (50 + 7 * S(3, 0.5, v), 0, 0)
        p["tail"] = (72 + 5 * S(2, 0, v), 0, 10 * S(2, 0.25, v))
        return p
    if kind == "stuck":                                                        # 건초에 머리부터
        a = S(3, 0, v)
        p = dict(STAND, brt=(146 + 3 * S(2, 0, v), 6 * S(1, 0, v), 0), base=(0, -0.55, 2.85), arm=(0.7, 0.3, 1.9), arm2=(0.7, 0.3, 1.9), lid=CLOSED["tight"], m=("flat",))
        p["lrot"], p["lrot2"] = (30 * a, 0, 0), (-30 * a, 0, 0)
        p["leg"], p["leg2"] = (0.05, 0.05, -0.12), (0.05, 0.05, -0.12)
        p["tail"] = (62, 0, 20 * S(2, 0.1, v))
        return p
    if kind == "hug":                                                          # 옆으로 웅크려 새근새근
        p = dict(STAND, brt=(0, 78, 0), base=(-1.2, 0, 1.34), hrot=(-14, -12, 0), head=(-0.05, 0.12, -0.18), brot=(0, 0, 0), arm=(0.5, 1.62, 1.62), arm2=(0.62, 1.55, 1.1), leg=(0, 0.42, 0.34), lrot=(52, 0, 0), leg2=(0, 0.42, 0.34), lrot2=(52, 0, 0),
                 lid=CLOSED["sleep"], brow=(0.06, -14), m=("smile",), tail=(12, 0, -30), wing=(-10,), blush=(1.15,))
        return _breath(p, u, 1.6)
    raise KeyError(kind)


# ------------------------------------------------------------------ 조립
LEN = dict(puff=24, butt=24, flap=24, hatwalk=24, push=24, fly=24, up=24, stuck=24)
ONCE = {"puff", "butt", "push"}
CK = (0.86, 0.5, 2.52)


def _build(k, kind, tags=False):
    N, cyc = LEN.get(kind, 48), kind not in ONCE
    fr = range(1, N + 2) if cyc else range(1, N + 1)
    PO = [(f, _pose(kind, (f - 1) % N + 1 if cyc else f)) for f in fr]
    mouths = sorted({p["m"][0] for _, p in PO})
    J = {}
    hat, shine = kind in ("hat", "hatwalk"), kind in ("plead", "fly", "up")

    def head(kk):
        _head(kk, horns=not hat, fins=0.6 if kind == "phone" else 0.8)
        for m in mouths:
            J["m", m] = _pivot(kk, "mouth", (0, 0, 0), lambda q: _mouth(q, m))
        for s in (-1, 1):
            c = (s * CK[0], CK[1], CK[2])
            J["cheek", s] = _pivot(kk, "cheek", c, lambda q: _ball(q, (0, 0, 0), (0.5, 0.46, 0.41), SKIN, 0.62, seg=40))
            J["blush", s] = _pivot(kk, "blush", (s * 0.98, 0.99, 2.62), lambda q: _ball(q, (0, 0, 0), (0.2, 0.05, 0.13), BLUSH, 0.75, seg=32), rot=(8, 0, -s * 30))

            def eye(q):
                _eyeball(q)
                J["iris", s] = _pivot(q, "iris", (0, 0, 0), lambda z: _iris(z, shine))
                J["up", s] = _pivot(q, "lidu", (0, 0, 0), lambda z: _lid(z, 1))
                J["dn", s] = _pivot(q, "lidd", (0, 0, 0), lambda z: _lid(z, -1), scale=0.972)
                if kind in SHUT:
                    J["shut", s] = _pivot(q, "shut", (0, 0, 0), lambda z: _shut(z, SHUT[kind], s))
            _pivot(kk, "eye", (s * EYE[0], EYE[1], EYE[2]), eye, rot=(0, 0, -s * 14), scale=ER)
            J["brow", s] = _pivot(kk, "brow", (0, 0, 0), _brow)
            if kind in ("cry", "plead"):
                J["tear", s] = _pivot(kk, "tear", (s * 0.78, 1.36, 2.92), _drop)
        if hat:
            _pivot(kk, "hat", (0, -0.12, 3.72), _hat, rot=(4, 0, 0))
        if kind == "phone":
            for i, (x, y, z) in enumerate(((-1.24, 0.72, 3.62), (-0.98, 0.98, 3.78), (1.1, 0.88, 3.72))):
                d = _pivot(kk, "sweat", (x, y, z), _drop, scale=0.62)
                T._keys(d, "location", [(f, (x * (1 + 0.05 * g), y + 0.04 * g, z - 0.42 * g)) for f in range(1, 50) for g in [((f - 1) / 48 * 1 + i / 3) % 1.0]], "LINEAR", cyc=True)
                T._keys(d, "scale", [(f, (0.7 * min(1, g / 0.2) * min(1, (1 - g) / 0.2),) * 3) for f in range(1, 50) for g in [((f - 1) / 48 * 1 + i / 3) % 1.0]], "LINEAR", cyc=True)

    def body(kk):
        J["torso"] = _joint(kk, "ud_torso", HIP, lambda q: (_torso(q), _back(q) if kind in ("fly", "up") else None))
        for s in (-1, 1):
            wo = 0.62 if kind in ("fly", "up") else 0.0                                          # 나는 자세는 날개를 옆으로 옮겨 자리를 비움
            J["wing", s] = _pivot(kk, "ud_wing", (s * (0.72 + wo), -0.82 + 0.45 * wo, 2.0), lambda q: _pivot(q, "ud_wing_o", (-s * 0.72, 0.82, -2.0), lambda z: _wing(z, s) if kind != "stuck" else None))
            J["armt", s] = _pivot(kk, "ud_arm", (s * SHO[0], SHO[1], SHO[2]), _armtube)
            J["hand", s] = _pivot(kk, "ud_hand", (0, 0, 0), _hand)
        if kind in ("fly", "up"):                                                             # 꼬리 뿌리를 낮춰 등 자리를 비우고, 앞으로 뺀 머리는 목으로 이음
            J["tail"] = _pivot(kk, "ud_tail", (0, -0.4, 0.72), lambda q: _pivot(q, "ud_tail_o", (0, 0.75, -0.9), _tail), scale=0.85)
            _ball(kk, (0, 0.08, 2.4), (0.98, 0.9, 1.0), SKIN, 0.65, seg=56)
        else:
            J["tail"] = _joint(kk, "ud_tail", (0, -0.75, 0.9), _tail)
        if tags:
            _tags(kk)
        J["head"] = _joint(kk, "ud_head", NECK, head if kind != "stuck" else (lambda q: None))
        if kind == "phone":
            _pivot(kk, "hs", (1.72, 0.52, 2.72), _handset, rot=(0, -8, -14))
        if kind == "hug":
            _pivot(kk, "ad", (0.1, 1.5, 1.42), _paper, rot=(8, -78 + 14, 0))

    def base(kk):
        J["body"] = _joint(kk, "ud_body", HIP, body)
        for s in (-1, 1):
            J["leg", s] = _joint(kk, "ud_leg", (s * 0.62, 0, 0.72), lambda q: _leg(q, s))
        if kind in ("fly", "up"):
            _fire(kk, (0, -0.25, 0.75), (0, 0.02, -1), 9.5, 1.45, 24)
        if kind == "butt":
            _fire(kk, (0, -1.15, 0.72), (0, -1, 0.1), 3.0, 0.78, (8, 22), "burst", 9)

    def outer(kk):
        J["base"] = _joint(kk, "ud_base", (0, 0, 1.36) if kind in ("fly", "up", "stuck", "hug") else (0, 0, 0), base)
    _pivot(k, "ud_all", (0, 0, 0), outer, rot=(60, 0, 0) if kind == "up" else (0, 0, 0), scale=0.94 if kind == "phone" else 1)
    if kind == "puff":
        _smoke(k)
    if kind == "stuck":
        _hay(k)

    ch, last = {}, {}

    def put(j, attr, f, v):
        if j not in J:                                                                    # stuck 은 머리가 건초 속이라 부품이 없음
            return
        ch.setdefault((j, attr), []).append((f, tuple(v)))
    from mathutils import Vector
    org = np.array((0, 0, 1.36) if kind in ("fly", "up", "stuck", "hug") else (0, 0, 0), float)
    for f, p in PO:
        b = np.array(p["base"], float)
        put("base", "location", f, b if kind in ("fly", "up", "stuck", "hug") else org + b)
        put("base", "rotation_euler", f, p["brt"])
        put("body", "location", f, np.array(HIP) + p["body"]), put("body", "rotation_euler", f, p["brot"])
        put("torso", "scale", f, p["tsc"])
        put("head", "location", f, np.array(NECK) + p["head"]), put("head", "rotation_euler", f, p["hrot"])
        put("tail", "rotation_euler", f, p["tail"])
        a, b_, tl = p["lid"]
        for m in mouths if kind != "stuck" else ():
            put(("m", m), "scale", f, (1.0 if p["m"][0] == m else 0.0,) * 3)
        for s in (-1, 1):
            L, R = (p["leg"], p["lrot"]) if s > 0 else (p["leg2"], p["lrot2"])
            put(("leg", s), "location", f, (s * (0.62 + L[0]), L[1], 0.72 + L[2])), put(("leg", s), "rotation_euler", f, (R[0], 0, s * R[2]))
            h = p["arm"] if s > 0 else p["arm2"]
            h = Vector((s * h[0], h[1], h[2]))
            d = h - Vector((s * SHO[0], SHO[1], SHO[2]))
            e = (-d).to_track_quat("Z", "Y").to_euler("XYZ", last[s]) if s in last else (-d).to_track_quat("Z", "Y").to_euler("XYZ")
            last[s] = e
            put(("armt", s), "rotation_euler", f, [math.degrees(x) for x in e]), put(("armt", s), "scale", f, (1, 1, d.length))
            put(("hand", s), "location", f, h)
            w = p["wing"][0]
            put(("wing", s), "rotation_euler", f, (0, -s * w, s * 0.35 * w))
            put(("up", s), "rotation_euler", f, (a, -s * tl, 0)), put(("dn", s), "rotation_euler", f, (b_, 0, 0))
            put(("iris", s), "rotation_euler", f, (p["iris"][1], 0, -p["iris"][0] + s * 9)), put(("iris", s), "scale", f, (p["iris"][2], 1, p["iris"][2]))
            up = p["brow"][0]
            z = (3.5 if hat else 3.63) + 0.4 * up
            put(("brow", s), "location", f, (s * (EYE[0] + 0.02), EYE[1] + 0.03 + math.sqrt(max(0.0, 0.57 ** 2 - (z - EYE[2]) ** 2)), z)), put(("brow", s), "rotation_euler", f, (0, -s * p["brow"][1], -s * 26))
            put(("cheek", s), "scale", f, (p["cheek"][0],) * 3)
            c = p["blush"][0]
            pf = max(0.0, p["cheek"][0] - 1.0)
            put(("blush", s), "scale", f, (c, 1, c)), put(("blush", s), "location", f, (s * (0.98 + 0.2 * pf), 0.99 + 0.36 * pf, 2.62))
            if ("tear", s) in J:
                put(("tear", s), "scale", f, (p["tear"][0],) * 3)
            if ("shut", s) in J:
                put(("shut", s), "scale", f, (1.0 if a < CLOSED[SHUT[kind]][0] + 4 else 0.0,) * 3)
    for (j, attr), seq in ch.items():
        rot = attr == "rotation_euler"
        if all(max(abs(x - y) for x, y in zip(v, seq[0][1])) < 1e-6 for _, v in seq):
            v = seq[0][1]
            setattr(J[j], attr, tuple(math.radians(x) for x in v) if rot else v)
        else:
            _keys(J[j], attr, seq, "LINEAR", cyc=cyc, deg=rot)


def _smoke(k):
    """푸슉: 입에서 나온 작은 회색 연기 한 덩이 (공 세 개 묶음)가 앞 위로 떠오르며 작아져 사라짐."""
    def fn(kk):
        for x, z, r, i in ((0, 0, 0.36, 0), (0.3, 0.08, 0.26, 1), (-0.27, 0.1, 0.28, 2), (0.03, 0.3, 0.25, 3)):
            _ball(kk, (x, 0, z), (r, r, r), SMOKE, 0.95, seg=32, lump=0.05, seed=i)
    p = _pivot(k, "smoke", (0, 0, 0), fn)
    lo, sc = [], []
    for f in range(1, 25):
        t = min(1.0, max(0.0, (f - 12) / 12))
        e = 1 - (1 - t) ** 2
        lo.append((f, (0.1 * e, 1.75 + 1.15 * e, 2.42 + 0.95 * t ** 1.3)))
        sc.append((f, (min(1.0, t / 0.35) ** 0.6 * (1 - _e((t - 0.72) / 0.28)),) * 3))
    _keys(p, "location", lo, "LINEAR"), _keys(p, "scale", sc, "LINEAR")


def _hay(k):
    """건초더미 (폭 6.5, 높이 2.7): 굵은 지푸라기 덩이."""
    cols = ("#e8bd55", "#f3cf6d", "#d3a240")
    _ball(k, (0, -0.9, 0.3), (3.05, 2.2, 2.1), "#c69436", 0.95, seg=56, floor=0.0)
    Y._fur(k, (0, -0.9, 0.3), (3.05, 2.2, 2.1), 1.1, 0.36, lambda u: 0.3 + 2.1 * u[2] > 0.25, th0=5, th1=120, seed=12, lift=0.34, floor=None, cols=cols, step=0.5)


# ------------------------------------------------------------------ 목록
KINDS = dict(ud_bung_t=("base", 1), ud_bung_puff_t=("puff", 1), ud_bung_butt_t=("butt", 1), ud_bung_look_t=("look", 1), ud_bung_phone_t=("phone", 1), ud_bung_plead_t=("plead", 1),
             ud_bung=("base", 0), ud_bung_happy=("happy", 0), ud_bung_flap=("flap", 0), ud_bung_hat=("hat", 0), ud_bung_hatwalk=("hatwalk", 0), ud_bung_cry=("cry", 0), ud_bung_push=("push", 0),
             ud_bung_fly=("fly", 0), ud_bung_fly_up=("up", 0), ud_bung_stuck=("stuck", 0), ud_bung_hug=("hug", 0))
NAMES = list(KINDS)


def _maker(name):
    def b(k):
        _build(k, KINDS[name][0], bool(KINDS[name][1]))
        for o in k.root.children_recursive:
            if o.parent and o.parent.name.split(".")[0] in ("fire", "core", "smoke"):
                o.visible_shadow = False
    b.__doc__ = b.__name__ = name
    return b


BUILDERS = {n: _maker(n) for n in NAMES}
SIZES = {n: dict(size=(4.8, 3.9, 4.5)) for n in NAMES}
SIZES.update(ud_bung_t=dict(size=(4.8, 3.9, 4.5)), ud_bung_phone_t=dict(size=(3.9, 4.6, 3.9)), ud_bung_butt_t=dict(size=(4.6, 4.7, 4.8)), ud_bung_happy=dict(size=(4.8, 3.9, 5.1)), ud_bung_hat=dict(size=(4.8, 4.5, 4.9)), ud_bung_hatwalk=dict(size=(4.8, 4.9, 4.9)),
             ud_bung_fly=dict(size=(5.2, 13.0, 3.8)), ud_bung_fly_up=dict(size=(5.2, 9.0, 13.0)), ud_bung_stuck=dict(size=(6.6, 5.3, 4.7)), ud_bung_hug=dict(size=(4.6, 3.5, 4.0)))

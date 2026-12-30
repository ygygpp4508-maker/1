# -*- coding: utf-8 -*-
"""43편 "레벨 1만 뽑는 길드" 털 짐승 '몽실이' (engine_ext, 전부 직접 모델링, 글씨 없음).
완전 오리지널: 남보랏빛 털, 접힌 둥근 귀, 호박색 눈, 머리에 떡잎 두 장. 배 무늬 없음.

원점 = 바닥 가운데, 앞 = +y. 키 2.0 (떡잎 끝까지), 폭 1.75. 강아지 1배, 집 6배, 산 16배: 장면에서 scale 로 키움.
모두 같은 몸 하나에 자세 값만 바꾸므로 장면이 이어져도 생김새가 튀지 않는다. 키프레임은 장면 첫 프레임 = 1 기준.
안에서는 10배 크기로 만들고 맨 위 마디에서 0.1 로 줄임.
"""
import math
import random

import numpy as np

import game_props as G
import mu_raft as MU
import tw_props as T
import yg_mon as Y

_tube, _pivot, _keys = G._tube, T._pivot, T._keys
_smooth, _ball, _mix, _e = Y._smooth, Y._ball, Y._mix, Y._e
TAU = 2 * math.pi

# ------------------------------------------------------------------ 색
FUR = ("#6E63B8", "#776CC1", "#887ECF")
BASE, FACE, LID = "#6257AC", "#9389DA", "#7F74CA"
LIGHT, PAW, TOE = "#A79EE4", "#7B70C5", "#9A90DC"
AMBER, AMBER2, PUPIL, RIM, WHITE = "#F0A024", "#FFC84E", "#2A1B3A", "#3A2F72", "#FFFDF4"
NOSE, MOUTH, TONGUE, BLUSH = "#33285F", "#4A2148", "#F08A9C", "#C489D2"
LEAF, STEM = "#8CC63F", "#5E9A34"
TTEOK, BEAN = "#FBF6EA", "#2B2430"

# ------------------------------------------------------------------ 치수 (10배)
HC, HR = np.array((0, 2.6, 10.3)), np.array((7.5, 6.3, 6.5))              # 머리
BC, BR = np.array((0, -4.6, 7.4)), np.array((6.3, 7.4, 5.3))              # 몸통
EYE, ER = (3.1, 4.55, 0.35), 2.0                                        # 머리 기준 눈
ARM, LEG = (3.9, 1.6, 5.2), (4.2, -8.0, 5.2)                              # 다리 마디
EAR = (4.9, -0.6, 4.3)                                                    # 머리 기준 귀 뿌리
TAIL = (0, -11.0, 8.6)


def _skin(x, z, off=0.0):
    q = 1 - (x / HR[0]) ** 2 - (z / HR[2]) ** 2
    return (x, HR[1] * math.sqrt(max(0.0, q)) + off, z)


# ------------------------------------------------------------------ 털
def _clumps(k, items, cols=FUR, seed=1, wts=(5, 3, 2)):
    """items = [(뿌리, 바깥 방향, 흐르는 방향, 길이, 폭, 들림)] -> 끝이 둥근 도톰한 털 뭉치."""
    rnd = random.Random(seed)
    S, Q = 12, 10
    s = np.linspace(0, 1, S)
    an = TAU * np.arange(Q) / Q
    prof = (0.72 + 0.9 * s - 0.35 * s * s).clip(0, 1) * (1 - s ** 2.6) ** 0.8
    prof[-1] = 0.07
    out = [([], []) for _ in cols]
    for P0, N, D, L, W, up in items:
        N = np.array(N, float) / np.linalg.norm(N)
        D = np.array(D, float) - N * float(np.dot(D, N))
        D /= np.linalg.norm(D)
        B = np.cross(D, N)
        c = rnd.uniform(-0.3, 0.3)
        P = np.array(P0) + np.outer(L * s, D) + np.outer(-0.25 + up * L * s ** 1.25 - 0.16 * L * s ** 3, N) + np.outer(c * L * s ** 2, B)
        d = np.gradient(P, axis=0)
        d /= np.linalg.norm(d, axis=1)[:, None]
        n2 = np.cross(np.cross(d, N), d)
        n2 /= np.linalg.norm(n2, axis=1)[:, None]
        b2 = np.cross(d, n2)
        w = W / 2 * prof
        V = P[:, None] + b2[:, None] * (np.cos(an)[None, :, None] * w[:, None, None]) + n2[:, None] * (np.sin(an)[None, :, None] * w[:, None, None] * 0.5)
        VV, FF = out[rnd.choices(range(len(cols)), wts[:len(cols)])[0]]
        b = len(VV)
        VV.extend(V.reshape(-1, 3))
        for i in range(S - 1):
            for q in range(Q):
                q2 = (q + 1) % Q
                FF.append((b + i * Q + q, b + i * Q + q2, b + (i + 1) * Q + q2, b + (i + 1) * Q + q))
        FF += [tuple(b + q for q in range(Q)), tuple(b + (S - 1) * Q + q for q in range(Q))]
    for (V, F), col in zip(out, cols):
        if F:
            _smooth(k, V, F, col, 0.92)


def _coat(c, r, L, W, keep=None, seed=1, up=0.32, flow=(0, 0, -1), step=0.55, jit=0.16):
    """타원 공 위 털 자리: 황금각으로 고르게 (줄이 보이지 않음). flow 쪽으로 눕되 바깥으로 들림."""
    rnd = random.Random(seed)
    c, r = np.array(c, float), np.array(r, float)
    area = 4 * math.pi * (((r[0] * r[1]) ** 1.6 + (r[0] * r[2]) ** 1.6 + (r[1] * r[2]) ** 1.6) / 3) ** (1 / 1.6)
    n = int(area / (L * step * W * 0.8))
    it = []
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n
        a = i * 2.399963
        u = np.array((math.sqrt(1 - z * z) * math.cos(a), math.sqrt(1 - z * z) * math.sin(a), z))
        if keep and not keep(u):
            continue
        N = u / r
        N /= np.linalg.norm(N)
        f = np.array(flow(u) if callable(flow) else flow, float)
        f = f + np.array([rnd.uniform(-jit, jit) for _ in range(3)])
        t = f - N * float(f @ N)
        if np.linalg.norm(t) < 0.08:
            t = np.cross(N, (1, 0.3, 0))
        it.append((c + r * u, N, t, L * rnd.uniform(0.85, 1.2), W * rnd.uniform(0.9, 1.15), up * rnd.uniform(0.75, 1.3)))
    return it


# ------------------------------------------------------------------ 부분들
def _cap(k, r, ang, color, rough=0.3, emit=0.0, seg=72, rise=0.05, sx=1.0):
    """+y 를 보는 공 껍질 조각 (테두리가 완전한 원). 단위 = 눈알 반지름 1."""
    m = 14
    prof = [(r * math.sin(a), r * math.cos(a)) for a in np.linspace(0, ang, m)][1:]
    prof += [((r - rise * q) * math.sin(ang + d), (r - rise * q) * math.cos(ang + d)) for q, d in ((0.25, 0.02), (0.6, 0.03), (1.5, 0.03))]
    V = [(0, r, 0)]
    for x, y in prof:
        V += [(sx * x * math.cos(TAU * i / seg), y, x * math.sin(TAU * i / seg)) for i in range(seg)]
    F = [(0, 1 + i, 1 + (i + 1) % seg) for i in range(seg)]
    for j in range(len(prof) - 1):
        F += [(1 + j * seg + i, 1 + (j + 1) * seg + i, 1 + (j + 1) * seg + (i + 1) % seg, 1 + j * seg + (i + 1) % seg) for i in range(seg)]
    F.append(tuple(1 + (len(prof) - 1) * seg + i for i in range(seg)))
    return _smooth(k, V, F, color, rough, emit)


def _lid(k, sg):
    n, m, V, F = 72, 18, [], []
    A, Bn = 1.31, 1.19
    prof = [(A * math.cos(a), A * math.sin(a)) for a in np.linspace(math.pi / 2 - 0.02, 0, m)]
    prof += [(1.295, -0.045), (1.25, -0.065), (1.205, -0.045), (Bn, 0.0)]
    prof += [(Bn * math.cos(a), Bn * math.sin(a)) for a in np.linspace(0.15, math.pi / 2 - 0.02, 7)]
    for r, z in prof:
        V += [(r * math.cos(TAU * i / n), r * math.sin(TAU * i / n), sg * z) for i in range(n)]
    for j in range(len(prof) - 1):
        F += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    F.append(tuple(range(n)))
    _smooth(k, V, F, LID, 0.85)
    if sg > 0:                                                            # 윗눈꺼풀 가장자리 짙은 선 (감았을 때 눈이 또렷함)
        _tube(k, [(1.265 * math.cos(t), 1.265 * math.sin(t), -0.03) for t in np.linspace(-0.35, math.pi + 0.35, 60)], 0.075, RIM, 14, 0.7)


def _shut(k, s):
    """웃는 눈: 살갗 위 반달 선 (머리 기준)."""
    P = []
    for i in range(41):
        u = 2 * i / 40 - 1
        P.append(_skin(s * 3.0 + 1.55 * u, 1.15 - 1.45 * abs(u) ** 2.2, 0.06))
    _tube(k, P, [0.25 * min(1.0, 0.45 + 5 * min(i, 40 - i) / 40) for i in range(41)], PUPIL, 18, 0.6)


def _pupil(k):
    _cap(k, 1.075, math.radians(39), PUPIL, 0.25)
    for x, z, a in ((13, 15, 11), (-14, -14, 6)):
        _pivot(k, "gl", (0, 0, 0), lambda q: _cap(q, 1.115, math.radians(a), WHITE, 0.3, 0.7, 40, 0.035), rot=(z, 0, -x))


def _eyeball(k):
    _ball(k, (0, 0, 0), (1, 1, 1), AMBER, 0.25, 0.08, seg=72)
    _pivot(k, "am", (0, 0, 0), lambda q: _cap(q, 1.035, math.radians(50), AMBER2, 0.25, 0.1), rot=(-9, 0, 0))


def _patch(k, out, h0, h1, color, rough=0.7, emit=0.0, ctr=None, rings=8):
    """머리 살갗을 따라 붙는 도톰한 조각. out = [(x, z)] 테두리."""
    O = np.array(out, float)
    c = O.mean(0) if ctr is None else np.array(ctr, float)
    n, V, F = len(O), [], []
    lv = [(1.0, -0.35), (1.0, h0)] + [(1 - t, h0 + (h1 - h0) * math.sin(math.pi / 2 * min(1, t * 1.6))) for t in np.linspace(0.06, 0.94, rings)]
    for s, h in lv:
        V += [_skin(*(c + (o - c) * s), h) for o in O]
    V.append(_skin(*c, h1))
    for j in range(len(lv) - 1):
        F += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    F += [((len(lv) - 1) * n + i, (len(lv) - 1) * n + (i + 1) % n, len(V) - 1) for i in range(n)]
    return _smooth(k, V, F, color, rough, emit)


MZ = -2.35                                                                 # 입 높이 (머리 기준)


def _line(k, f, w):
    n = 41
    P = [_skin(w * (2 * i / (n - 1) - 1), f(2 * i / (n - 1) - 1), 0.05) for i in range(n)]
    _tube(k, P, [0.17 * min(1.0, 0.5 + 6 * min(i, n - 1 - i) / n) for i in range(n)], NOSE, 14, 0.6)


def _open_mouth(k, w=1.75, h=2.0, round_=False):
    """벌린 입: 원점 = 입 위쪽 가운데의 살갗. 마디의 z 크기로 여닫음."""
    if round_:
        out = [(0.85 * math.cos(a), MZ - 0.95 + 0.95 * math.sin(a)) for a in np.linspace(0, TAU, 48, endpoint=False)]
        tg = None
    else:
        top = [(w * u, MZ + 0.34 * u * u) for u in np.linspace(-1, 1, 25)]
        bot = [(w * math.cos(a) * (1 - 0.0 * a), MZ + 0.34 - (h + 0.34) * math.sin(a) ** 0.85) for a in np.linspace(0, math.pi, 34)[1:-1]]
        out = top + bot
        tg = [(0.95 * math.cos(a), MZ - h * 0.72 + 0.5 * math.sin(a)) for a in np.linspace(0, TAU, 40, endpoint=False)]

    def body(q):
        n0 = len(q.root.children)
        _patch(q, out, 0.02, 0.16, MOUTH, 0.8)
        if tg:
            _patch(q, tg, 0.2, 0.42, TONGUE, 0.6)
        import mathutils
        o = _skin(0, MZ)
        th = math.atan2(-(_skin(0, MZ - 1.2)[1] - o[1]), 1.2)               # 살갗 기울기만큼 눕혀서 z 크기가 살갗을 따라가게
        M = mathutils.Matrix.Rotation(-th, 4, "X").inverted() @ mathutils.Matrix.Translation(mathutils.Vector(o)).inverted()
        for ob in q.root.children[n0:]:
            ob.data.transform(M)
        body.th = th
    p = _pivot(k, "lg_mouth", _skin(0, MZ), body)
    p.rotation_euler = (-body.th, 0, 0)
    return p


def _leaf(k, s):
    """떡잎 한 장: 끝이 둥근 주걱 모양, 가운데가 살짝 오목."""
    L, n, m = 3.3, 26, 20
    V, F = [], []
    for i in range(n + 1):
        t = i / n
        w = 1.12 * (math.sin(math.pi * min(1, 0.05 + 0.95 * t) ** 1.55) ** 0.62 if t < 1 else 0.0) + 0.02
        x, z = s * (L * t * 0.72 + 0.35 * t * t), L * (0.98 * t - 0.36 * t * t) + 0.0
        dx, dz = s * (L * 0.72 + 0.7 * t), L * (0.98 - 0.72 * t)
        d = math.hypot(dx, dz)
        nx, nz = -dz / d * s, dx / d * s
        for j in range(m):
            a = TAU * j / m
            v = math.cos(a)
            h = 0.15 * math.sin(a) * min(1, w / 0.3) + 0.22 * w * v * v
            V.append((x + nx * h, w * v, z + nz * h))
    for i in range(n):
        F += [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for j in range(m)]
    F += [tuple(range(m)), tuple(n * m + j for j in range(m))]
    _smooth(k, V, F, LEAF, 0.6, 0.03)


def _sprout(k):
    _tube(k, MU._spline([(0, 0, -1.0), (0.08, 0, 0.0), (0, 0, 0.95)], 8), [0.3 - 0.004 * i for i in range(17)], STEM, 18, 0.7)
    _ball(k, (0, 0, 0.95), (0.36, 0.36, 0.3), STEM, 0.7, seg=28)
    for s in (-1, 1):
        _pivot(k, "lf", (s * 0.12, 0, 0.95), lambda q: _leaf(q, s), rot=(-14, 0, -s * 14))


def _ear(k, s, up):
    """접힌 둥근 귀: 위로 섰다가 앞으로 폭 접힘. 원점 = 뿌리."""
    C = np.array(MU._spline([(0, 0, -1.3), (s * 0.5, -0.15, 0.6), (s * 1.0, -0.05, 2.0), (s * 1.3, 0.75, 2.75), (s * 1.5, 1.85, 2.5), (s * 1.6, 2.5, 1.5)], 7))
    n = len(C)
    W = [(1.15 + 1.05 * math.sin(math.pi * 0.62 * i / (n - 1))) * math.sqrt(max(0.03, 1 - max(0, (i / (n - 1) - 0.62) / 0.38) ** 2)) for i in range(n)]
    ax = np.array((0.86, -s * 0.36 * 0, 0.0)) + np.array((0, 0, -s * 0.38))      # 귀 폭 방향 (바깥쪽이 낮음)
    ax /= np.linalg.norm(ax)
    D = np.gradient(C, axis=0)
    D /= np.linalg.norm(D, axis=1)[:, None]
    N = np.cross(ax[None], D)
    N /= np.linalg.norm(N, axis=1)[:, None]
    if N[n // 2][2] < 0:
        N = -N
    A = np.cross(D, N)
    m, V, F = 28, [], []
    for i in range(n):
        for j in range(m):
            a = TAU * j / m
            V.append(C[i] + A[i] * W[i] * math.cos(a) + N[i] * 0.42 * min(1, W[i]) * math.sin(a))
    for i in range(n - 1):
        F += [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for j in range(m)]
    F += [tuple(range(m)), tuple((n - 1) * m + j for j in range(m))]
    _smooth(k, V, F, BASE, 0.9)
    it, r = [], random.Random(50 + s)
    for i in range(3, n - 1, 2):
        c = max(3, int(2 * W[i] / 0.62))
        for j in range(c + 1):
            v = (2 * j / c - 1) * 0.96
            v += r.uniform(-0.05, 0.05)
            p = C[i] + A[i] * W[i] * v + N[i] * 0.42 * math.sqrt(max(0, 1 - v * v)) * 0.9
            nn = N[i] * math.sqrt(max(0.05, 1 - v * v)) + A[i] * v
            it.append((p, nn, D[i] + A[i] * v * 0.35, 1.35 * r.uniform(0.9, 1.15), 0.95, up * 0.5))
    _clumps(k, it, seed=60 + s)


def _head(k, up, L):
    _ball(k, (0, 0, 0), HR, FACE, 0.9, seg=96)

    def keep(u):
        p = HR * u
        if u[1] > 0.25 and (p[0] / 5.75) ** 2 + ((p[2] + 0.6) / (5.6 if p[2] > -0.6 else 3.9)) ** 2 < 1:
            return False
        return p[0] ** 2 + (p[1] - 0.3) ** 2 > 0.5 or p[2] < 0

    def flow(u):                                                          # 정수리에서 사방으로, 얼굴 둘레에서는 바깥 아래로
        if u[1] > 0 and u[2] < 0.55:
            return (u[0] * 1.6, -0.2, -0.55 if u[2] > -0.35 else -0.9)
        return (u[0] * 0.9, 0.8 * u[1], -0.55)
    def clear(it):                                                        # 끝이 눈썹이나 눈꺼풀에 닿는 털은 뺌
        P, N, D, l = np.array(it[0]), it[1], np.array(it[2], float), it[3]
        D = D - N * float(D @ N)
        D /= np.linalg.norm(D)
        for q in (0.35, 0.7, 1.0):
            e = P + D * l * q
            if e[1] > 1.2 and 0.9 < abs(e[0]) < 5.6 and e[2] < 4.15 - 0.12 * abs(abs(e[0]) - 3) and (e[0] / 5.9) ** 2 + (e[2] / 5.6) ** 2 < 1:
                return False
        return True
    _clumps(k, [i for i in _coat((0, 0, 0), HR * 0.985, 2.6 * L, 1.2, keep, seed=8, up=up, flow=flow, step=0.42) if clear(i)], seed=9)
    ch = []                                                               # 볼 옆 긴 털
    r = random.Random(4)
    for s in (-1, 1):
        for i in range(9):
            z = -3.6 + 0.62 * i
            x = s * 6.5 * math.sqrt(max(0.1, 1 - (z / HR[2]) ** 2))
            ch.append(((x, 1.7 + 0.3 * (i % 2), z), (s, 0.35, 0.1), (s * 1.0, 0.1, -0.55 - 0.05 * i), 2.9 * L * r.uniform(0.9, 1.1), 1.2, up * 0.9))
    _clumps(k, ch, (FUR[2], FUR[1]), 5, (3, 2))
    tp = [((0.55 * math.cos(a), 0.4 + 0.55 * math.sin(a), HR[2] - 0.25), (0, 0, 1), (math.cos(a), math.sin(a), 0), 2.0 * L, 1.15, up * 1.5) for a in np.linspace(0, TAU, 9, endpoint=False)]
    _clumps(k, tp, (FUR[2], LIGHT), 6, (2, 1))
    o = _skin(0, -0.95)                                                   # 작은 코
    _ball(k, (0, o[1] + 0.12, o[2]), (0.72, 0.5, 0.5), NOSE, 0.3, seg=48)


def _cheek(k):
    _ball(k, (0, 0, 0), (1.6, 1.0, 1.3), FACE, 0.9, seg=56)


def _blush(k, s):
    out = [(s * 4.25 + 0.9 * math.cos(a), -2.15 + 0.5 * math.sin(a)) for a in np.linspace(0, TAU, 40, endpoint=False)]
    _patch(k, out, 0.0, 0.13, BLUSH, 0.95)


def _brow(k):
    P = MU._spline([(-1.45, -0.22, -0.12), (-0.7, 0.03, 0.12), (0.1, 0.1, 0.18), (0.9, 0.0, 0.08), (1.45, -0.26, -0.14)], 7)
    n = len(P)
    _tube(k, P, [0.06 + 0.3 * math.sin(math.pi * i / (n - 1)) ** 0.6 for i in range(n)], BASE, 20, 0.9)


def _torso(k, up, L):
    _ball(k, BC, BR, BASE, 0.95, seg=64)

    def keep(u):
        p = BC + BR * u
        return p[2] > 2.2 and (((p - HC) / HR) ** 2).sum() > 0.8
    _clumps(k, _coat(BC, BR, 3.0 * L, 1.4, keep, 3, up, (0, -0.75, -0.6), step=0.42), seed=3)


def _tail(k, up, L):
    """짧고 도톰한 꼬리: 위로 말림, 끝은 밝은 털."""
    C = MU._spline([(0, 0.8, -0.5), (0, -1.2, 0.3), (0, -2.3, 1.9), (0, -2.2, 3.7)], 7)
    n = len(C)
    _tube(k, C, [1.35 * math.sqrt(max(0.05, 1 - max(0, (i / (n - 1) - 0.6) / 0.4) ** 2)) for i in range(n)], BASE, 28, 0.95)
    c = np.array(C)
    D = np.gradient(c, axis=0)
    a_, b_ = [], []
    r = random.Random(2)
    for i in range(3, n, 2):
        d = D[i] / np.linalg.norm(D[i])
        x = np.array((1.0, 0, 0))
        y = np.cross(d, x)
        for j in range(8):
            a = TAU * (j + 0.5 * (i // 2 % 2)) / 8
            nn = x * math.cos(a) + y * math.sin(a)
            (a_ if i < n * 0.62 else b_).append((c[i] + nn * 1.05 * (1 if i < n - 4 else 0.6), nn, d, 2.3 * L * r.uniform(0.9, 1.15), 1.35, up * 0.8))
    _clumps(k, a_, seed=12)
    _clumps(k, b_, (FUR[2], LIGHT), 13, (1, 1))


def _paw(k, y, z):
    _ball(k, (0, y, z), (1.95, 2.1, 1.15), PAW, 0.9, seg=56, floor=z - 1.1)
    for x in (-1, 0, 1):
        _ball(k, (x * 1.15, y + 1.55 - 0.28 * abs(x), z - 0.3), (0.68, 0.72, 0.75), TOE, 0.85, seg=36, floor=z - 1.06)


def _limb(k, s, up, L, hind):
    """짧은 다리: 원점 = 어깨(엉덩이) 마디, 발바닥 = -5.2."""
    c, r = (0, 0, -1.7), ((2.3, 2.5, 2.7) if hind else (1.95, 2.0, 2.9))
    _ball(k, c, r, BASE, 0.95, seg=40)
    _clumps(k, _coat(c, r, 1.9 * L, 1.05, lambda u: -3.6 < r[2] * u[2] + c[2] < 0.6, 20 + s + 5 * hind, up * 0.8, (0, 0, -1)), seed=22 + s)
    _paw(k, 0.75, -4.1)


def _tteok(k):
    """콩떡: 하얗고 둥근 떡, 까만 콩 셋."""
    _ball(k, (0, 0, 0), (1.6, 1.35, 1.3), TTEOK, 0.7, seg=64)
    for x, z in ((-0.8, -0.1), (0.12, 0.55), (0.55, -0.5)):
        y = 1.35 * math.sqrt(1 - (x / 1.6) ** 2 - (z / 1.3) ** 2)
        _ball(k, (x, y, z), (0.27, 0.16, 0.24), BEAN, 0.4, seg=32)


def _drop(k):
    Y._drop(k)


# ------------------------------------------------------------------ 자세 값
# lid = (위 각, 아래 각, 기울기(+ = 안쪽이 내려감)), look = (좌우, 위아래, 눈동자 크기), arm/leg 는 (옮김, 회전)
STAND = dict(body=(0, 0, 0), brot=(0, 0, 0), bscl=(1, 1, 1), head=(0, 0, 0), hrot=(0, 0, 0), arm=(0, 0, 0), arot=(0, 0, 0), leg=(0, 0, 0), lrot=(0, 0, 0),
             lid=(68, -104, 0), look=(0, 0, 1), brow=(0.25, -6), ear=(0, 0, 0), mo=(0,), cheek=(0.8,), tear=(0,), sp=(0, 0), tail=(0, 0), all=(1, 1, 1))
HAPPY = dict(STAND, lid=(-30, -38, 0), brow=(0.7, -8), cheek=(0.98,), ear=(6, 0, 0))
SAD = dict(STAND, head=(0, 0.3, -1.0), hrot=(-6, 0, 0), lid=(46, -50, -17), look=(0, 3, 1.14), brow=(0.35, -24), ear=(-8, 40, 0), tear=(1,), sp=(-14, 0), tail=(-30, 0))
BIG = dict(STAND, head=(0, 0.7, -0.5), hrot=(-7, 0, 0), bscl=(1.05, 1, 1.07), lid=(27, -52, 17), look=(0, 0, 0.74), brow=(-0.35, 23), ear=(-16, -8, 0), arm=(0.5, 0.3, 0), tail=(14, 0), cheek=(0.7,))
EAT = dict(STAND, body=(0, 0, -2.4), brot=(36, 0, 0), head=(0, -2.6, 0.7), hrot=(-3, 0, 0), lid=(50, -46, 0), look=(0, -9, 1.12), arm=(-0.4, 0.9, 0.3), arot=(80, 0, 14),
           leg=(1.5, 1.2, -1.5), lrot=(64, 0, -16), brow=(0.5, -8), tail=(-34, 0))            # 앉아서 두 앞발로 콩떡을 듦
POP = dict(STAND, lid=(80, -108, 0), look=(0, 0, 0.7), brow=(0.9, -12), ear=(12, -12, 0), mo=(1,))
RUN = dict(HAPPY, mo=(0.8,))


def _breath(p, u, a=1.0):
    b = 0.5 - 0.5 * math.cos(TAU * u)
    p = dict(p)
    s, h, q = p["bscl"], p["head"], p["sp"]
    p["bscl"] = (s[0] * (1 + 0.018 * a * b), s[1], s[2] * (1 + 0.026 * a * b))
    p["head"] = (h[0], h[1], h[2] + 0.24 * a * b)
    p["sp"] = (q[0] + 3 * a * math.sin(TAU * u - 0.6), q[1] + 4 * a * math.sin(TAU * u))
    p["tail"] = (p["tail"][0], p["tail"][1] + 9 * a * math.sin(TAU * u))
    return p


def _blink(p, f, f0):
    d = abs(f - f0)
    if d < 5:                                                             # 감은 채로 세 프레임 머묾
        t = _e(min(1.0, 1.3 * (1 - d / 5)))
        a = p["lid"]
        p = dict(p, lid=(a[0] + (-13 - a[0]) * t, a[1] + (-21 - a[1]) * t, a[2] * (1 - 0.7 * t)))
    return p


SYL = (0.8, 1.0, 0.6, 0.95, 1.0, 0.7)                                       # 한 소리 8프레임, 부드럽게 열렸다 닫힘 (한 프레임만 툭 닫히지 않게)


def _talk(f):
    q = (f - 1) / 8.0
    lo = 0.12
    return lo + (SYL[int(q) % 6] - lo) * (0.5 - 0.5 * math.cos(TAU * q))


def _boing(t):
    """0→1 로 튀어 오르며 멈춤 (조금 넘쳤다가 가라앉음)."""
    t = min(1.0, max(0.0, t))
    return 1 - math.exp(-5.5 * t) * math.cos(7.5 * t) * (1 - t)


def _pose(kind, f):
    u = (f - 1) / 48 % 1.0
    g = (f - 1) % 48 + 1
    if kind == "base":
        return _blink(_breath(STAND, u), g, 32)
    if kind == "talk":
        p = _breath(STAND, u, 0.6)
        m = _talk(g)
        p["mo"], h = (m,), p["head"]
        p["head"], p["hrot"] = (h[0], h[1], h[2] + 0.13 * math.sin(TAU * 3 * u)), (1.4 * math.sin(TAU * 3 * u + 0.4), 2.5 * math.sin(TAU * u), 0)
        p["brow"] = (0.45 + 0.12 * math.sin(TAU * 2 * u), -8)
        return _blink(p, g, 32)
    if kind == "sadtalk":
        p = _breath(SAD, u, 0.7)
        m = 0.62 * _talk(g)
        p["mo"], h = (m,), p["head"]
        p["hrot"] = (-5 + 1.0 * math.sin(TAU * 2 * u), 1.5 * math.sin(TAU * u), 0)
        p["tear"] = (0.95 + 0.07 * math.sin(TAU * u),)
        return _blink(p, g, 32)
    if kind == "sad":
        p = _breath(SAD, u, 0.8)
        p["tear"] = (0.95 + 0.07 * math.sin(TAU * u - 1),)
        return _blink(p, g, 30)
    if kind in ("happy", "wave"):
        p = _breath(HAPPY, u, 0.6)
        w = 2 * u % 1.0
        if kind == "happy":                                               # 통통: 12프레임 뜨고 12프레임 눌렸다 폄
            j = math.sin(math.pi * min(1, w / 0.62)) if w < 0.62 else 0.0
            q = math.sin(math.pi * (w - 0.62) / 0.38) if w >= 0.62 else 0.0
            p["all"] = (1 + 0.05 * q - 0.02 * j, 1 + 0.03 * q, 1 - 0.075 * q + 0.035 * j)
            p["hop"] = (2.6 * j,)
            p["arot"], p["lrot"] = (16 * j, 0, 0), (-16 * j, 0, 0)
            p["ear"] = (6 + 13 * math.sin(TAU * w + 2.4), 0, 0)
            p["sp"] = (11 * math.sin(TAU * w + 2.6), 0)
            p["hrot"] = (0, 3.0 * math.sin(TAU * u), 0)
        p["mo"] = (0.72 + 0.28 * abs(math.sin(TAU * 2 * u)),)
        return p
    if kind == "eat":
        p = _breath(EAT, u, 0.4)
        c = math.sin(TAU * 4 * u)
        p["cheek"] = (1.12 + 0.09 * c,)
        h = p["head"]
        p["head"], p["hrot"] = (0.1 * math.sin(TAU * 2 * u), h[1], h[2] + 0.16 * c), (2, 1.8 * math.sin(TAU * 2 * u), 0)
        p["mo"] = (0.28 + 0.2 * c,)
        return _blink(p, g, 32)
    if kind == "run":
        v = (f - 1) / 24 % 1.0
        p = dict(RUN)
        b = math.sin(TAU * v)
        p["body"], p["brot"] = (0, 0, 1.3 + 1.1 * b), (6 * math.cos(TAU * v), 0, 0)
        p["head"], p["hrot"] = (0, 0.3, 1.5 + 1.15 * math.sin(TAU * v - 0.45)), (-4 * math.cos(TAU * v), 0, 0)
        p["ear"], p["sp"] = (4 + 17 * math.sin(TAU * v + 2.7), 0, 0), (-10 + 13 * math.sin(TAU * v + 2.7), 0)
        p["tail"] = (12 * math.sin(TAU * v + 2.4), 0)
        return p
    if kind == "big":
        p = _breath(BIG, u, 1.0)
        p["hrot"] = (-7, 1.6 * math.sin(TAU * u), 0)
        return _blink(p, g, 36)
    if kind == "grow":                                                    # 1→20: 0.17→1 배
        t = _boing((f - 1) / 19) if f < 20 else 1.0
        s = 0.17 + 0.83 * t
        q = math.exp(-((f - 7) / 4.0) ** 2) - math.exp(-((f - 1) / 1.6) ** 2) * 0
        p = _mix(POP, STAND, _e((f - 13) / 7))
        p["mo"] = (0,)
        p["all"] = (s * (1 + 0.07 * q), s * (1 + 0.05 * q), s * (1 - 0.05 * q))
        return p
    if kind == "shrink":                                                  # 1→30: 1→0.4 배, 세 단계
        s, prev, sq = 1.0, 1.0, 0.0
        for a, to in ((1, 0.8), (11, 0.6), (21, 0.4)):
            t = min(1.0, max(0.0, (f - a) / 7))
            s = prev + (to - prev) * _e(t)
            sq += math.sin(math.pi * min(1, max(0, (f - a) / 9))) ** 2
            if f < a + 10:
                break
            prev = to
        p = _mix(BIG, STAND, _e((f - 3) / 14))
        p["all"] = (s * (1 + 0.06 * sq), s * (1 + 0.04 * sq), s * (1 - 0.09 * sq)) if f < 30 else (0.4,) * 3
        return p
    if kind == "pop":                                                     # 1→10: 1→1.6 배, 놀란 눈
        t = (f - 1) / 9
        s = 1 + 0.6 * (_boing(t) if t < 1 else 1.0)
        p = _mix(STAND, POP, _e((f - 1) / 4))
        q = math.sin(math.pi * min(1, t))
        p["all"] = (s * (1 - 0.04 * q), s, s * (1 + 0.05 * q))
        return p
    raise KeyError(kind)


# ------------------------------------------------------------------ 조립
LEN = dict(run=24, grow=20, shrink=30, pop=10)
SMILE = ("happy", "wave", "run")
ONCE = ("grow", "shrink", "pop")


def _build(k, kind):
    big = kind == "big"
    up, L = (0.75, 1.2) if big else (0.42, 1.0)
    J = {}

    def whole(w):
        J["body"] = _pivot(w, "lg_body", (0, 0, 0), lambda q: _torso(q, up, L))
        J["tail"] = _pivot(w, "lg_tail", TAIL, lambda q: _tail(q, up, L))

        def head(h):
            _head(h, up, L)
            if kind in ("talk", "sadtalk", "happy", "wave", "run", "eat"):
                J["mo"] = _open_mouth(h, 1.75 if kind not in ("eat", "sadtalk") else 1.2, 2.0 if kind not in ("eat", "sadtalk") else 1.35)
            if kind == "pop":
                J["mo"] = _open_mouth(h, round_=True)
            if kind in ("sad", "sadtalk"):
                _line(h, lambda x: MZ + 0.12 - 0.36 * x * x, 1.2)
            elif big:
                _line(h, lambda x: MZ - 0.05 - 0.42 * x * x, 1.7)
            elif kind == "shrink":                                        # 화난 눈에서 순한 눈으로 바뀌므로 입은 담담하게
                _line(h, lambda x: MZ + 0.04 * x * x, 1.25)
            elif kind != "pop":
                _line(h, lambda x: MZ + 0.34 * x * x, 1.75 if kind not in ("eat", "sadtalk") else 1.2)
            for s in (-1, 1):
                if not big:
                    _blush(h, s)

                def eye(q, s=s):
                    _eyeball(q)
                    J["look", s] = _pivot(q, "look", (0, 0, 0), _pupil)
                    J["up", s] = _pivot(q, "lidu", (0, 0, 0), lambda z: _lid(z, 1))
                    J["dn", s] = _pivot(q, "lidd", (0, 0, 0), lambda z: _lid(z, -1))
                if kind in SMILE:
                    _shut(h, s)
                else:
                    J["eye", s] = _pivot(h, "eye", (s * EYE[0], EYE[1], EYE[2]), eye, rot=(0, 0, -s * 13), scale=ER)
                J["brow", s] = _pivot(h, "brow", (0, 0, 0), _brow)
                if kind == "eat":
                    J["cheek", s] = _pivot(h, "cheek", (s * 3.7, 4.05, -2.6), _cheek)
                J["ear", s] = _pivot(h, "ear", (s * EAR[0], EAR[1], EAR[2]), lambda q, s=s: _ear(q, s, up))
                if kind in ("sad", "sadtalk"):
                    J["tear", s] = _pivot(h, "tear", (s * (EYE[0] + 0.5), EYE[1] + 1.95, EYE[2] - 1.35), _drop)
            J["sp"] = _pivot(h, "sprout", (0, 0.4, HR[2] - 0.1), _sprout)
        J["head"] = _pivot(w, "lg_head", tuple(HC), head)
        for s in (-1, 1):
            J["arm", s] = _pivot(w, "lg_arm", (s * ARM[0], ARM[1], ARM[2]), lambda q, s=s: _limb(q, s, up, L, False))
            J["leg", s] = _pivot(w, "lg_leg", (s * LEG[0], LEG[1], LEG[2]), lambda q, s=s: _limb(q, s, up, L, True))
        if kind == "eat":
            J["cake"] = _pivot(w, "lg_cake", (0, 11.0, 6.6), _tteok)
    J["all"] = _pivot(k, "lg_mong", (0, 0, 0), whole, scale=0.1)

    N = LEN.get(kind, 48)
    cyc = kind not in ONCE
    fr = range(1, N + 2) if cyc else range(1, N + 1)
    ch = {}

    def put(j, attr, f, v):
        if j in J:
            ch.setdefault((j, attr), []).append((f, tuple(float(x) for x in v)))
    for f in fr:
        p = _pose(kind, (f - 1) % N + 1 if cyc else f)
        put("all", "scale", f, [0.1 * x for x in p["all"]])
        put("all", "location", f, (0, 0, 0.1 * p.get("hop", (0,))[0]))
        # 몸 회전은 엉덩이(뒷다리 마디)를 축으로
        a = math.radians(p["brot"][0])
        y0, z0 = LEG[1], LEG[2]
        put("body", "location", f, (p["body"][0], p["body"][1] + y0 - (y0 * math.cos(a) - z0 * math.sin(a)), p["body"][2] + z0 - (y0 * math.sin(a) + z0 * math.cos(a))))
        put("body", "rotation_euler", f, p["brot"]), put("body", "scale", f, p["bscl"])
        put("head", "location", f, HC + p["head"]), put("head", "rotation_euler", f, p["hrot"])
        put("tail", "location", f, np.array(TAIL) + p["body"]), put("tail", "rotation_euler", f, (-p["tail"][0], 0, p["tail"][1]))
        put("sp", "rotation_euler", f, (p["sp"][0], p["sp"][1], 0))
        put("mo", "scale", f, (0.6 + 0.4 * min(1, p["mo"][0]), 0.12 + 0.88 * min(1, p["mo"][0] * 1.5), max(0.03, p["mo"][0])))
        if kind == "eat":
            c = math.sin(TAU * 4 * (f - 1) / 48)
            put("cake", "location", f, (0, 8.6, 6.1 + 0.1 * c)), put("cake", "rotation_euler", f, (0, 3 * math.sin(TAU * 2 * (f - 1) / 48), 0))
        up_, dn_, tl = p["lid"]
        for s in (-1, 1):
            put(("up", s), "rotation_euler", f, (up_, -s * tl, 0)), put(("dn", s), "rotation_euler", f, (dn_, 0, 0))
            put(("look", s), "rotation_euler", f, (p["look"][1], 0, p["look"][0] + s * 9))
            q = p["look"][2]
            put(("look", s), "scale", f, (q, 1 + 0.02 * (q < 1) * 0, q))
            x, z = s * 3.0, EYE[2] + 2.75 + 0.7 * p["brow"][0]
            put(("brow", s), "location", f, (x, _skin(x, z)[1] + 0.35, z))
            put(("brow", s), "rotation_euler", f, (0, -s * p["brow"][1], -s * 20))
            put(("cheek", s), "scale", f, (p["cheek"][0],) * 3)
            put(("ear", s), "rotation_euler", f, (-p["ear"][0], s * p["ear"][1], 0))
            put(("tear", s), "scale", f, (p["tear"][0],) * 3)
            for nm, B in (("arm", ARM), ("leg", LEG)):
                d, r = p[nm], p["arot" if nm == "arm" else "lrot"]
                l, q = (0, 0, 0), (0, 0, 0)
                if kind == "run":                                         # 앞발 둘, 뒷발 둘이 엇갈려 통통
                    v = (f - 1) / 24 % 1.0 - (0.5 if nm == "leg" else 0.0) - 0.05 * s
                    l, q = (0, 0, 1.3 * max(0.0, math.sin(TAU * v)) + 0.55 + 0.5 * math.sin(TAU * (f - 1) / 24)), (36 * math.cos(TAU * v), 0, 0)
                if kind == "wave" and nm == "arm" and s == 1:             # 화면 왼쪽 앞발을 들어 흔듦
                    w = math.sin(TAU * 3 * (f - 1) / 48)
                    l, q = (3.5, 1.6, 2.2), (18, -(138 + 15 * w), 0)
                put((nm, s), "location", f, (s * (B[0] + d[0]) + l[0], B[1] + d[1] + l[1], B[2] + d[2] + l[2]))
                put((nm, s), "rotation_euler", f, (r[0] + q[0], r[1] + q[1], s * r[2]))
    for (j, attr), seq in ch.items():
        rot = attr == "rotation_euler"
        if j == "mo" and rot:
            continue
        if all(max(abs(x - y) for x, y in zip(v, seq[0][1])) < 1e-6 for _, v in seq):
            v = seq[0][1]
            setattr(J[j], attr, tuple(math.radians(x) for x in v) if rot else v)
        else:
            _keys(J[j], attr, seq, "LINEAR", cyc=cyc, deg=rot)


# ------------------------------------------------------------------ 목록
KINDS = dict(lg_mong="base", lg_mong_talk="talk", lg_mong_happy="happy", lg_mong_sad="sad", lg_mong_eat="eat", lg_mong_run="run", lg_mong_big="big",
             lg_mong_grow="grow", lg_mong_shrink="shrink", lg_mong_pop="pop", lg_mong_sadtalk="sadtalk", lg_mong_wave="wave")
NAMES = list(KINDS)


def _maker(name):
    def b(k):
        _build(k, KINDS[name])
    b.__doc__ = b.__name__ = name
    return b


BUILDERS = {n: _maker(n) for n in NAMES}
SIZES = {n: dict(size=(1.75, 2.5, 2.0)) for n in NAMES}

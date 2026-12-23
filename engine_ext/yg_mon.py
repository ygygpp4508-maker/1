# -*- coding: utf-8 -*-
"""29편 "으르렁산의 전설의 열매" 괴물 소품 '으르렁산' (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).
완전 오리지널: 등에 숲이 자란 이끼 털 괴물. 실제 게임·애니·영화의 괴물을 닮지 않은 창작 디자인.

pk_props.py 와 같은 방식: kingdom_props 끝에서 BUILDERS / SIZES 에 합쳐 proplib 에서 쓴다 (yg_mon_install.py).
원점 = 바닥 가운데, 앞 = +y (카메라 쪽), 앞에서 보면 +x 가 화면 왼쪽. 캐릭터 키 약 5, 괴물은 폭 26 높이 22.
같은 몸(뼈대 마디)에 눈·자세 값만 바꿔 만들므로 장면이 이어져도 생김새가 튀지 않는다.
키프레임은 장면 첫 프레임 = 1 기준. 입은 늘 다물고 있음 (으르렁 소리는 배에서 남).
"""
import math
import random

import numpy as np

import game_props as G
import mu_raft as MU
import tw_props as T

_tube, _pivot, _keys = G._tube, T._pivot, T._keys
TAU = 2 * math.pi

# ------------------------------------------------------------------ 색
MOSS = ("#83ad4c", "#96bd58", "#6f9a42")          # 털 세 가지
BASE, FACE, LID = "#5f8638", "#9cc065", "#86ad50"
CREAM, CREAM2, MUZ = "#f4e7c6", "#e9d7ab", "#e6e3b0"
NOSE, DARK, HORN, HORN2 = "#5a4038", "#33272a", "#efdcae", "#c99b5e"
WHITE, IRIS, IRIS2, PUPIL = "#fffdf4", "#e59a2e", "#ffc65a", "#2a1d1c"
BROW = "#4c6f30"
BARK, LEAFS, ROCK = "#7a5334", ("#4f9450", "#63a84c", "#3f8257"), ("#98a094", "#838c84")
SKY, PINK, YOLK, STEM = "#8fd0f7", "#ff9fc4", "#ffd766", "#5f9a42"

# ------------------------------------------------------------------ 몸 치수 (앉은 기본 자세, 세계 좌표)
BC, BR = np.array((0, -5.2, 7.8)), np.array((12.0, 8.4, 11.6))           # 산 같은 몸통
HC, HR = np.array((0, 2.2, 11.4)), np.array((7.1, 5.4, 4.7))             # 머리
SEAT = (0.0, 1.0, 16.35)                                                  # 머리 위 평평한 자리 (기본 자세)
EYE = (3.15, 4.15, 1.25)                                                  # 머리 기준 눈 가운데
ER = 1.62


def _smooth(k, V, F, color, rough=0.8, emit=0.0):
    import bmesh
    import bpy
    me = bpy.data.meshes.new("ygtmp")
    me.from_pydata([tuple(map(float, v)) for v in V], [], [tuple(map(int, f)) for f in F])
    bm = bmesh.new()
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return k._ob(bm, color, (0, 0, 0), (0, 0, 0), rough, emit, 0.0, True)


def _ball(k, c, r, color, rough=0.8, emit=0.0, seg=48, lump=0.0, seed=0, floor=None):
    """매끈한 타원 공 (lump: 크게 울퉁불퉁). floor: 그 아래는 납작하게."""
    n, m = seg, seg // 2
    rnd = np.random.RandomState(seed)
    D = rnd.normal(size=(5, 3)) * 2.1
    ph = rnd.uniform(0, TAU, 5)
    V = []
    for j in range(m + 1):
        for i in range(n):
            t, a = math.pi * j / m, TAU * i / n
            u = np.array((math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), math.cos(t)))
            s = 1 + (lump * float(np.sin(D @ u + ph).sum()) / 3 if lump else 0)
            V.append(np.array(c) + np.array(r) * u * s)
    V = np.array(V)
    if floor is not None:
        V[:, 2] = np.maximum(V[:, 2], floor)
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(1, m - 1) for i in range(n)]
    F += [(0, n + (i + 1) % n, n + i) for i in range(n)] + [((m - 1) * n + i, (m - 1) * n + (i + 1) % n, m * n) for i in range(n)]
    return _smooth(k, V, F, color, rough, emit)


def _fur(k, c, r, L, W, keep=None, th0=6, th1=165, seed=1, lift=0.42, floor=0.05, cols=MOSS, step=0.56):
    """타원 공을 덮는 굵은 털 덩어리 (위에서 아래로 기와처럼 겹침). keep(u) 가 참인 자리만."""
    rnd = random.Random(seed)
    c, r = np.array(c, float), np.array(r, float)
    rm = float(r.mean())
    S, Q = 9, 8
    out = [([], []) for _ in cols]
    th = math.radians(th0)
    row = 0
    while th < math.radians(th1):
        cnt = max(5, int(TAU * float((r[0] + r[1]) / 2) * math.sin(th) / (W * 0.86)))
        for j in range(cnt):
            a = TAU * (j + 0.5 * (row % 2) + rnd.uniform(-0.16, 0.16)) / cnt
            t = th + rnd.uniform(-0.12, 0.12) * L / rm
            u0 = np.array((math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), math.cos(t)))
            if keep and not keep(u0):
                continue
            l, w, up = L * rnd.uniform(0.85, 1.2), W * rnd.uniform(0.9, 1.15), lift * rnd.uniform(0.7, 1.35)
            sw = rnd.uniform(-0.22, 0.22)
            s = np.linspace(0, 1, S)
            tt = t + l / rm * s
            aa = a + sw * l / rm * s ** 1.5 / max(0.35, math.sin(t))
            U = np.stack((np.sin(tt) * np.cos(aa), np.sin(tt) * np.sin(aa), np.cos(tt)), 1)
            N = U / r
            N /= np.linalg.norm(N, axis=1)[:, None]
            P = c + r * U + N * (-0.12 + up * s ** 1.6)[:, None]
            D = np.gradient(P, axis=0)
            D /= np.linalg.norm(D, axis=1)[:, None]
            B = np.cross(D, N)
            B /= np.linalg.norm(B, axis=1)[:, None]
            N2 = np.cross(B, D)
            wd = w / 2 * np.maximum(0.02, (np.sin(np.pi * np.clip(0.2 + 0.8 * s, 0, 1) ** 1.15)) ** 0.62)
            an = TAU * np.arange(Q) / Q
            V = P[:, None] + B[:, None] * (np.cos(an)[None, :, None] * wd[:, None, None]) + N2[:, None] * (np.sin(an)[None, :, None] * wd[:, None, None] * 0.42)
            V = V.reshape(-1, 3)
            if floor is not None:
                V[:, 2] = np.maximum(V[:, 2], floor + 0.05 * rnd.random())
            VV, FF = out[rnd.choices(range(len(cols)), (5, 3, 3)[:len(cols)])[0]]
            b = len(VV)
            VV.extend(V)
            for i in range(S - 1):
                for q in range(Q):
                    q2 = (q + 1) % Q
                    FF.append((b + i * Q + q, b + i * Q + q2, b + (i + 1) * Q + q2, b + (i + 1) * Q + q))
            FF += [tuple(b + q for q in range(Q)), tuple(b + (S - 1) * Q + q for q in range(Q))]
        th += L * step / rm
        row += 1
    for (V, F), col in zip(out, cols):
        if F:
            _smooth(k, V, F, col, 0.9)


def _top(x, y):
    """몸통 위 (x, y) 의 높이."""
    q = 1 - ((x - BC[0]) / BR[0]) ** 2 - ((y - BC[1]) / BR[1]) ** 2
    return BC[2] + BR[2] * math.sqrt(max(0.0, q))


# ------------------------------------------------------------------ 부분들
TREES = ((-9.4, -5.0, 1.0), (-6.9, -2.4, 0.8), (-6.2, -7.6, 1.25), (-3.9, -4.0, 1.15), (-2.9, -7.4, 1.35), (3.1, -7.2, 1.3), (4.1, -3.8, 1.1), (6.5, -7.0, 1.25), (7.2, -2.6, 0.85), (9.6, -5.2, 0.95))


def _tree(k, x, y, s, i):
    z = _top(x, y) - 0.5
    _tube(k, [(x, y, z), (x + 0.05, y, z + 1.2 * s), (x, y, z + 2.2 * s)], [0.42 * s, 0.32 * s, 0.28 * s], BARK, 14, 0.9)
    col = LEAFS[i % 3]
    for j, (dx, dy, dz, r) in enumerate(((0, 0, 2.9, 1.3), (-0.85, 0.35, 2.35, 0.92), (0.85, 0.3, 2.45, 0.95), (0.1, 0.75, 2.2, 0.85))):
        _ball(k, (x + dx * s, y + dy * s, z + dz * s), (r * s, r * s, r * s * 0.92), col, 0.9, seg=32, lump=0.07, seed=10 * i + j)


def _torso(k):
    _ball(k, BC, BR, BASE, 0.95, seg=72, floor=0.0)

    def keep(u):
        p = BC + BR * u
        if u[1] > 0 and (p[0] / 6.0) ** 2 + ((p[2] - 5.9) / 5.2) ** 2 < 1:       # 배 자리
            return False
        return p[2] > 1.2
    _fur(k, BC, BR, 2.9, 1.75, keep, seed=3, lift=0.5, floor=None)
    for i, (x, y, s) in enumerate(TREES):
        _tree(k, x, y, s, i)
    for i, (x, y, r) in enumerate(((-8.3, -1.6, 1.0), (-0.9, -1.6, 0.8), (8.8, -2.0, 1.1), (5.2, -1.2, 0.75), (-5.0, -0.9, 0.7), (0.9, -8.0, 1.2))):
        G_rock(k, (x, y, _top(x, y) + 0.1), r, i)


def G_rock(k, c, r, i):
    import bmesh
    ob = T._rock(k, r, c, ROCK[i % 2], 40 + i, (1.15, 1.0, 0.85), 0.9, sub=2)
    md = ob.modifiers.new("b", "BEVEL")
    md.width, md.segments = 0.08 * r, 2
    del bmesh


def _belly(k):
    """배: 마디 원점 = (0, 0.6, 6.0). 원점 기준 좌표."""
    _ball(k, (0, 0, 0), (6.3, 4.9, 5.5), CREAM, 0.85, seg=72, floor=-5.95)


def _seat(k):
    c, z = np.array(SEAT) - HC, SEAT[2] - HC[2]
    _ball(k, (c[0], c[1], z - 0.45), (2.7, 2.3, 0.45), MOSS[1], 0.95, seg=48)


def _head(k):
    _ball(k, (0, 0, 0), HR, FACE, 0.85, seg=72)

    def keep(u):
        p = HR * u
        if u[1] > 0.2 and abs(p[0]) < 5.7 and -4.4 < p[2] < 3.05 - 0.05 * abs(p[0]):
            return False
        if u[2] > 0.5 and (p[0] / 2.4) ** 2 + ((p[1] - (SEAT[1] - HC[1])) / 2.0) ** 2 < 1:
            return False
        return True
    _fur(k, (0, 0, 0), HR * 0.99, 2.0, 1.3, keep, th0=9, th1=150, seed=8, lift=0.4, floor=None)
    _seat(k)
    for s in (-1, 1):                                                                 # 짧고 둥근 뿔
        P = [(s * 4.5, -1.2, 2.2), (s * 5.4, -1.1, 3.6), (s * 5.95, -0.9, 4.8), (s * 5.85, -0.6, 6.1)]
        C = MU._spline(P, 14)
        H = np.linspace(0, 1, len(C))
        _tube(k, C, [1.2 * math.sqrt(max(0.0, 1 - max(0.0, (h - 0.62) / 0.38) ** 2)) * (1 - 0.18 * h) for h in H], HORN, 28, 0.55)
        for q, (t, r) in enumerate(((0.38, 1.17), (0.54, 1.13))):                       # 뿔 띠
            i = int(t * (len(C) - 1))
            _tube(k, [C[i - 2], C[i - 1], C[i], C[i + 1], C[i + 2]], [r * 0.9, r * 0.98, r, r * 0.98, r * 0.9], HORN2, 28, 0.6)
        # 잎사귀처럼 늘어진 귀
        E = MU._spline([(s * 5.9, -0.9, 2.0), (s * 7.3, -0.5, 1.9), (s * 8.4, 0.0, 0.7), (s * 8.7, 0.3, -0.9)], 6)
        n = len(E)
        _tube(k, E, [max(0.05, 1.15 * math.sin(math.pi * (0.16 + 0.84 * i / (n - 1))) ** 0.7) for i in range(n)], MOSS[2], 24, 0.9, flat=0.5, up=(0, 1, 0))
    # 주둥이와 코
    _ball(k, (0, 4.3, -1.45), MR, MUZ, 0.8, seg=64)
    _ball(k, (0, 6.55, -0.2), (1.75, 0.85, 0.85), NOSE, 0.35, seg=48)


MR = (3.7, 2.75, 2.05)


def _nostril(k):
    _ball(k, (0, 0, 0), (0.46, 0.3, 0.4), DARK, 0.6, seg=32)


def _on_muzzle(x, z, off=0.0):
    q = 1 - (x / MR[0]) ** 2 - ((z + 1.45) / MR[2]) ** 2
    return (x, 4.3 + (MR[1] + off) * math.sqrt(max(0.0, q)), z)


def _mouth(k, kind):
    f = {"flat": lambda u: -2.15 - 0.16 * u * u, "sad": lambda u: -2.0 - 0.42 * u * u, "smile": lambda u: -2.45 + 0.62 * u * u,
         "wobble": lambda u: -2.2 + 0.13 * math.cos(3 * math.pi * u), "small": lambda u: -2.3 + 0.35 * u * u}[kind]
    w = {"flat": 2.1, "sad": 1.8, "smile": 2.4, "wobble": 1.5, "small": 1.5}[kind]
    n = 33
    P = [_on_muzzle(w * (2 * i / (n - 1) - 1), f(2 * i / (n - 1) - 1)) for i in range(n)]
    _tube(k, P, [0.15 * min(1.0, 0.45 + 6 * min(i, n - 1 - i) / n) for i in range(n)], NOSE, 14, 0.6)
    _tube(k, [_on_muzzle(0, z) for z in np.linspace(-0.85, f(0), 7)], 0.11, NOSE, 12, 0.6)


# 눈: 단위 = 눈알 반지름 1 (마디 크기로 ER 배)
def _eyeball(k):
    _ball(k, (0, 0, 0), (1, 1, 1), WHITE, 0.25, 0.05, seg=64)


def _iris(k, shine):
    _ball(k, (0, 0.62, 0), (0.68, 0.47, 0.68), IRIS, 0.3, 0.05, seg=56)
    _ball(k, (0, 0.72, 0), (0.42, 0.43, 0.46), PUPIL, 0.25, seg=48)
    for x, z, r in ((0.2, 0.24, 0.17), (-0.2, -0.2, 0.09)) + (((-0.24, 0.2, 0.08),) if shine else ()):
        _ball(k, (x, 1.06 - 0.35 * (x * x + z * z), z), (r * (1.15 if shine else 1), 0.11, r * (1.15 if shine else 1)), WHITE, 0.3, 0.7, seg=24)


def _lid(k, sg):
    """눈꺼풀: 위(sg=1) 또는 아래(-1) 반구 껍질. 테두리는 도톰하게."""
    n, m = 64, 16
    V, F = [], []
    prof = [(1.24 * math.cos(a), 1.24 * math.sin(a)) for a in np.linspace(math.pi / 2, 0, m)]
    prof += [(1.22, -0.05), (1.17, -0.065), (1.13, -0.05), (1.12, 0.0)]
    prof += [(1.12 * math.cos(a), 1.12 * math.sin(a)) for a in np.linspace(0.15, math.pi / 2, 6)]
    for r, z in prof:
        for i in range(n):
            V.append((r * math.cos(TAU * i / n), r * math.sin(TAU * i / n), sg * z))
    for j in range(len(prof) - 1):
        for i in range(n):
            F.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    _smooth(k, V, F, LID, 0.8)


def _shut(k, kind):
    """감은 눈의 굵은 선. smile = 위로 볼록한 웃는 눈, sleep = 아래로 볼록."""
    P = []
    for i in range(25):
        u = 2 * i / 24 - 1
        el = math.radians(20 - 42 * u * u) if kind == "smile" else math.radians(-32 + 26 * u * u)
        az = math.radians(56 * u)
        P.append((1.25 * math.cos(el) * math.sin(az), 1.25 * math.cos(el) * math.cos(az), 1.25 * math.sin(el)))
    _tube(k, P, [0.1 * min(1.0, 0.4 + 5 * min(i, 24 - i) / 24) for i in range(25)], DARK, 14, 0.6)


def _brow(k):
    P = MU._spline([(-1.75, -0.25, -0.12), (-0.9, 0.05, 0.12), (0.1, 0.12, 0.2), (1.1, 0.0, 0.1), (1.8, -0.35, -0.15)], 6)
    n = len(P)
    _tube(k, P, [0.08 + 0.42 * math.sin(math.pi * i / (n - 1)) ** 0.6 for i in range(n)], BROW, 20, 0.9)


def _cheek(k):
    _ball(k, (0, 0, 0), (1.75, 1.35, 1.5), FACE, 0.85, seg=48)


def _drop(k):
    """눈물방울: 원점 = 매달린 위 끝."""
    n, m, V, F = 40, 24, [], []
    for j in range(m + 1):
        t = math.pi * j / m
        z, r = -0.95 + 0.95 * math.cos(t), 0.62 * math.sin(t) * math.sin(t / 2) ** 1.3
        for i in range(n):
            V.append((r * math.cos(TAU * i / n), 0.8 * r * math.sin(TAU * i / n), z))
    for j in range(m):
        for i in range(n):
            F.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    _smooth(k, V, F, "#7fd0ff", 0.15, 0.25)
    _ball(k, (0.18, 0.42, -1.15), (0.13, 0.12, 0.2), WHITE, 0.3, 0.8, seg=24)


def _paw(k, y, z, w=2.5):
    _ball(k, (0, y, z), (w, 2.7, 1.45), MOSS[0], 0.9, seg=48, floor=z - 1.4)
    for x in (-1, 0, 1):
        _ball(k, (x * w * 0.6, y + 2.05 - 0.35 * abs(x), z - 0.42), (w * 0.33, 0.95, 0.95), MOSS[1], 0.85, seg=32, floor=z - 1.36)


ARM = (7.7, 1.2, 8.2)                                                    # 어깨 마디
LEG = (9.0, -2.6, 5.6)                                                   # 뒷다리 마디


def _arm(k, s):
    """앞다리: 원점 = 어깨."""
    c, r = (s * -0.35, 1.7, -3.55), (2.2, 2.15, 4.2)
    _ball(k, c, r, BASE, 0.95, seg=40)
    _fur(k, c, r, 1.9, 1.35, lambda u: r[2] * u[2] + c[2] > -5.7, seed=20 + s, lift=0.36, floor=None)
    k_ = _pivot(k, "paw", (s * -0.6, 0, 0), lambda kk: _paw(kk, 3.6, -6.75))
    del k_


def _leg(k, s):
    """뒷다리: 원점 = 엉덩이 마디."""
    c, r = (0, 0.6, -2.0), (2.6, 3.2, 3.2)
    _ball(k, c, r, BASE, 0.95, seg=40)
    _fur(k, c, r, 1.9, 1.35, lambda u: r[2] * u[2] + c[2] > -3.3, seed=30 + s, lift=0.36, floor=None)
    _paw(k, 3.6, -4.15, 2.3)


# ------------------------------------------------------------------ 꽃과 열매 (몸통 마디)
def _flowers():
    """앞에서 보이는 산비탈에 고르게 퍼진 꽃 자리: (자리, 바깥 방향, 크기, 색, 줄기 길이). 가장자리에서 가운데 순서로 핌."""
    r = random.Random(29)
    out, tries = [], 0
    while len(out) < 40 and tries < 6000:
        tries += 1
        x, z = r.uniform(-11.6, 11.6), r.uniform(8.6, 19.1)
        q = 1 - (x / BR[0]) ** 2 - ((z - BC[2]) / BR[2]) ** 2
        if q < 0 or (abs(x) < 8.6 and z < 13.2) or (abs(x) < 1.5 and z > 17.6):
            continue
        R = r.uniform(1.0, 1.5)
        p = np.array((x, BC[1] + BR[1] * math.sqrt(q), z))
        n = (p - BC) / BR ** 2
        n /= np.linalg.norm(n)
        if any(np.linalg.norm(p - o[0]) < 0.92 * (R + o[2]) for o in out):
            continue
        if any((x - tx) ** 2 + (p[1] - ty) ** 2 < 1.1 for tx, ty, _ in TREES):
            continue
        out.append((p, n, R))
    out.sort(key=lambda o: -abs(o[0][0]) + 0.6 * r.random())
    return [(p, n, R, (SKY, PINK)[i % 2], 0.75 + 0.3 * (i % 3)) for i, (p, n, R) in enumerate(out)]


def _flower(k, R, col, h):
    """도톰한 다섯 잎 꽃. 줄기와 꽃 얼굴이 모두 +z (바깥)를 봄."""
    _tube(k, [(0, 0, -0.6), (0, 0, h * 0.5), (0, 0, h)], [0.15, 0.13, 0.14], STEM, 12, 0.8)
    for j in range(5):
        a = TAU * j / 5
        _pivot(k, "pt", (0, 0, h), lambda q: _ball(q, (0, R * 0.6, 0.1), (R * 0.43, R * 0.5, 0.2), col, 0.7, 0.12, seg=32), rot=(16, 0, math.degrees(a)))
    _ball(k, (0, 0, h + 0.14), (R * 0.32, R * 0.32, 0.3), YOLK, 0.6, 0.15, seg=28)


FRUIT, FS = (0.0, -4.6), 1.3


def _fruit(k):
    """빛나는 첫맛 열매: 복숭아와 별을 섞은 모양 (원점 = 아래 가운데, 높이 3)."""
    n, m, V, F = 80, 40, [], []
    for j in range(m + 1):
        t = math.pi * j / m
        for i in range(n):
            a = TAU * i / n
            s = 1 + 0.17 * math.cos(5 * a) * math.sin(t) ** 1.5
            z = math.cos(t) * (1.0 + 0.16 * math.cos(t)) - 0.3 * math.exp(-(t / 0.3) ** 2)
            V.append((1.35 * s * math.sin(t) * math.sin(a), 1.35 * s * math.sin(t) * math.cos(a), 1.45 + 1.3 * z))
    for j in range(m):
        for i in range(n):
            F.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    _smooth(k, V, F, "#ffab7d", 0.35, 0.55)
    _tube(k, [(0, 0, 2.4), (0.05, 0, 2.9), (0.2, 0, 3.25)], [0.13, 0.11, 0.13], STEM, 12, 0.7)
    for s in (-1, 1):
        P = MU._spline([(0, 0, 2.75), (s * 0.7, 0.1, 3.15), (s * 1.5, 0.2, 2.95), (s * 1.95, 0.25, 2.5)], 6)
        q = len(P)
        _tube(k, P, [max(0.03, 0.42 * math.sin(math.pi * (0.06 + 0.94 * i / (q - 1)))) for i in range(q)], "#6dbb4e", 16, 0.6, flat=0.3)


def _sprout(k):
    z = _top(*FRUIT)
    _tube(k, MU._spline([(0, 0, -0.8), (0.25, 0.1, 0.7), (-0.15, 0.15, 1.7), (0, 0.15, 2.5)], 6), 0.28, STEM, 16, 0.7)
    for s in (-1, 1):
        P = MU._spline([(0, 0.1, 1.0), (s * 0.9, 0.3, 1.6), (s * 1.8, 0.4, 1.5), (s * 2.5, 0.45, 1.0)], 6)
        q = len(P)
        _tube(k, P, [max(0.03, 0.55 * math.sin(math.pi * (0.06 + 0.94 * i / (q - 1)))) for i in range(q)], "#6dbb4e", 16, 0.7, flat=0.3)
    del z


# ------------------------------------------------------------------ 자세 값
def _mix(a, b, t):
    return {q: tuple(x + (y - x) * t for x, y in zip(a[q], b[q])) for q in a}


def _e(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


# 마디 값: loc 은 기본 자리에서 옮긴 양, rot 은 도. 왼쪽·오른쪽은 s 로 뒤집어 씀
# lid = (위 눈꺼풀 높이 각, 아래 눈꺼풀 높이 각, 기울기(+ = 안쪽이 내려감)), iris = (좌우, 위아래 도, 크기), brow = (올림, 기울기(+ = 안쪽이 내려감))
SIT = dict(body=(0, 0, 0), brot=(0, 0, 0), bscl=(1, 1, 1), head=(0, 0, 0), hrot=(0, 0, 0), hscl=(1, 1, 1), belly=(0, 0, 0), blscl=(1, 1, 1), arm=(0, 0, 0), arot=(0, 0, 0), leg=(0, 0, 0), lrot=(0, 0, 0),
           lid=(26, -62, 13), iris=(0, -3, 1), brow=(0, 17), cheek=(0.75,), nos=(1,), tear=(0,))
SAD = dict(SIT, head=(0, 0.2, -0.7), hrot=(-7, 0, 0), lid=(27, -46, -27), iris=(0, -10, 1.16), brow=(0.7, -30))
NEAR = dict(SIT, body=(0, -1.3, 0), bscl=(1.0, 0.98, 0.86), head=(0, 0.35, -6.1), hrot=(3, 0, 0), belly=(0, -3.6, -1.4), blscl=(0.9, 0.8, 0.7), arm=(2.3, 0.6, -1.4), arot=(9, 0, 0), leg=(0.4, -1.5, 0),
            lid=(62, -70, -5), iris=(0, 3, 1.18), brow=(0.85, -10))
SLEEP = dict(NEAR, head=(0, -1.5, -7.2), hrot=(-24, 0, 0), bscl=(1.03, 1.0, 0.84), arm=(1.7, -3.2, -2.2), lid=(-14, -20, 0), iris=(0, 0, 1), brow=(-0.35, -4), nos=(0.85,))
HAPPY = dict(SIT, head=(0, 0.5, -3.0), lid=(-34, -40, 0), brow=(0.75, -7), cheek=(0.98,))
CRY = dict(SIT, head=(0, 0.1, -0.2), lid=(58, -52, -12), iris=(0, 2, 1.2), brow=(0.8, -20), tear=(1,))
RUN = dict(HAPPY, body=(0, 0, 1.6), bscl=(0.92, 1.05, 0.86), head=(0, 0.5, 0.2), belly=(0, -0.7, 0.2), blscl=(0.95, 1.0, 0.8), hrot=(0, 0, 0), arm=(-1.2, 0.6, 0.6), arot=(12, 0, 0), leg=(-1.4, -3.0, 1.4))


def _breath(p, u, a=1.0):
    b = 0.5 - 0.5 * math.cos(TAU * u)
    p = dict(p)
    s = p["bscl"]
    p["bscl"] = (s[0] * (1 + 0.012 * a * b), s[1] * (1 + 0.012 * a * b), s[2] * (1 + 0.016 * a * b))
    s = p["blscl"]
    p["blscl"] = (s[0] * (1 + 0.02 * a * b), s[1] * (1 + 0.045 * a * b), s[2] * (1 + 0.02 * a * b))
    h = p["head"]
    p["head"] = (h[0], h[1], h[2] + 0.22 * a * b)
    return p


def _blink(p, f, f0):
    d = abs(f - f0)
    if d < 4:
        t = _e(1 - d / 4)
        a = p["lid"]
        p = dict(p, lid=(a[0] + (-14 - a[0]) * t, a[1] + (-22 - a[1]) * t, a[2] * (1 - 0.6 * t)))
    return p


def _pose(kind, f):
    u = (f - 1) / 48 % 1.0
    if kind == "sleep":
        return SLEEP
    if kind == "wake":                                                    # 1~7 눈 번쩍, 9~36 몸을 일으킴
        e = _e((f - 9) / 25)
        p = _mix(SLEEP, SIT, e)
        o = _e((f - 2) / 5)
        wide = (84, -84, 6)
        p["lid"] = tuple(a + (b - a) * o for a, b in zip(SLEEP["lid"], wide))
        q = _e((f - 24) / 11)
        p["lid"] = tuple(a + (b - a) * q for a, b in zip(p["lid"], SIT["lid"]))
        p["iris"] = (0, 20 * o * (1 - e) - 3 * e, 1 - 0.1 * o * (1 - q))
        p["brow"] = tuple(a + (b - a) * o for a, b in zip(SLEEP["brow"], (0.7 * (1 - q), 17)))
        h = math.sin(math.pi * min(1, max(0, (f - 9) / 27)))
        p["hrot"] = (p["hrot"][0] + 7 * h * h, 0, 0)
        p["bscl"] = tuple(a * (1 + b * h * h) for a, b in zip(p["bscl"], (-0.02, -0.01, 0.05)))
        return p
    if kind == "base":
        return _blink(_breath(SIT, u), (f - 1) % 48 + 1, 33)
    if kind == "sad":
        return _blink(_breath(SAD, u, 1.2), (f - 1) % 48 + 1, 30)
    if kind == "near":
        p = _breath(NEAR, u, 0.8)
        p["hrot"] = (p["hrot"][0], 3.0 * math.sin(TAU * u), 0)
        return _blink(p, (f - 1) % 48 + 1, 20)
    if kind == "rumble":
        p = _breath(SIT, u, 0.4)
        en = 0.35 + 0.65 * math.sin(math.pi * u) ** 2
        a, b = math.sin(TAU * 5 * u) * en, math.sin(TAU * 5 * u + 1.9) * en
        p["blscl"] = (1.03 + 0.055 * a, 1.05 + 0.075 * b, 1.0 - 0.06 * a)
        p["belly"] = (0.22 * math.sin(TAU * 3 * u) * en, 0, 0.2 * b)
        p["body"] = (0, 0, 0)
        h = p["head"]
        p["head"] = (h[0], h[1], h[2] + 0.09 * a)
        p["lid"], p["brow"], p["iris"] = (56, -66, 0), (0.45, 2), (0, 0, 1.05)
        return p
    if kind == "chew":
        p = _breath(dict(SIT, lid=(44, -52, -6), brow=(0.6, -8), iris=(0, 0, 1.1)), u, 0.6)
        c = math.sin(TAU * 4 * u)
        d = math.sin(TAU * 2 * u)
        p["cheek"] = (1.22 + 0.1 * c,)
        h = p["head"]
        p["head"] = (0.12 * d, h[1], h[2] + 0.13 * c)
        p["hrot"] = (0, 1.6 * d, 0)
        return _blink(p, (f - 1) % 48 + 1, 27)
    if kind == "cry":
        p = _breath(CRY, u, 1.3)
        p["tear"] = (0.96 + 0.09 * math.sin(TAU * u - 1.2),)
        return p
    if kind in ("happy", "bloom"):
        p = _breath(HAPPY, u if kind == "happy" else 0.0)
        s = math.sin(TAU * u) if kind == "happy" else 0.0
        p["hrot"] = (0, 2.6 * s, 0)
        if kind == "bloom":                                               # 눈물 글썽 -> 웃는 눈
            e = _e((f - 1) / 12)
            g = p["lid"]
            p = _mix(CRY, p, e)
            p["lid"] = tuple(a + (b - a) * _e((f - 1) / 7) for a, b in zip(CRY["lid"], g))
            p["tear"] = (max(0.0, 0.96 - 0.084 * 1.2 * 1 - _e((f - 1) / 7)) if f < 8 else 0.0,)
            g = math.sin(math.pi * min(1, max(0, (f - 6) / 40))) ** 2
            p["bscl"] = tuple(a * (1 + 0.02 * g) for a in p["bscl"])
        return p
    if kind == "snort":
        i, o = _e((f - 1) / 8) * (1 - _e((f - 8.5) / 2.5)), _e((f - 8.5) / 3) * (1 - _e((f - 13) / 7))
        p = _mix(SIT, SIT, 0)
        p["hrot"] = (9 * i - 8 * o, 0, 0)
        p["head"] = (0, -0.7 * i + 0.7 * o, 0.5 * i - 0.6 * o)
        p["blscl"] = (1 + 0.05 * i - 0.03 * o, 1 + 0.1 * i - 0.06 * o, 1 + 0.04 * i)
        p["bscl"] = (1 + 0.025 * i, 1 + 0.02 * i, 1 + 0.03 * i - 0.015 * o)
        p["nos"] = (1 + 0.35 * i + 0.55 * o,)
        p["cheek"] = (0.75 + 0.2 * i,)
        a = SIT["lid"]
        p["lid"] = (a[0] - 10 * o, a[1] + 14 * o, a[2] + 3 * o)
        return p
    if kind == "run":
        v = (f - 1) / 24 % 1.0
        p = dict(RUN)
        b = math.sin(TAU * v)
        p["body"] = (0, 0, RUN["body"][2] + 0.75 * b)
        p["brot"] = (3.5 * math.cos(TAU * v), 0, 0)
        p["head"] = (0, RUN["head"][1], RUN_HEAD + 0.75 * math.sin(TAU * v - 0.5))
        p["hrot"] = (-3.0 * math.cos(TAU * v), 0, 0)
        p["belly"] = (0, RUN["belly"][1], RUN["belly"][2] + 0.75 * b)
        return p
    raise KeyError(kind)


RUN_HEAD = 1.7


def _legs_run(f, s, hind):
    """달리기: 두 발씩 통통 (앞발과 뒷발이 엇갈림). (위치, 회전) 더할 값."""
    v = (f - 1) / 24 % 1.0 - (0.5 if hind else 0.0) - 0.05 * s
    return (0, 0, 0.75 * math.sin(TAU * ((f - 1) / 24)) + 0.7 * max(0.0, math.sin(TAU * v))), (26 * math.cos(TAU * v), 0, 0)


# ------------------------------------------------------------------ 조립
LEN = dict(sleep=1, wake=36, snort=20, bloom=48, run=24)
MOUTH = dict(sad="sad", near="small", happy="smile", bloom="smile", run="smile", cry="wobble", chew="small")


def _build_mon(k, kind):
    shine = kind in ("near", "cry", "bloom", "chew", "sad")
    J = {}

    def torso(kk):
        _torso(kk)
        if kind in ("bloom", "happy", "run"):
            _garden(kk, kind == "bloom")
    J["body"] = _pivot(k, "yg_body", (0, 0, 0), torso)
    J["belly"] = _pivot(k, "yg_belly", (0, 0.6, 6.0), _belly)

    def head(kk):
        _head(kk)
        _mouth(kk, MOUTH.get(kind, "flat"))
        for s in (-1, 1):
            J["nos", s] = _pivot(kk, "nos", (s * 0.8, 7.12, -0.3), _nostril, rot=(0, 0, -s * 24))
            J["cheek", s] = _pivot(kk, "cheek", (s * 4.1, 2.55, -2.1), _cheek)

            def eye(q, s=s):
                _eyeball(q)
                J["iris", s] = _pivot(q, "iris", (0, 0, 0), lambda z: _iris(z, shine))
                J["up", s] = _pivot(q, "lidu", (0, 0, 0), lambda z: _lid(z, 1))
                J["dn", s] = _pivot(q, "lidd", (0, 0, 0), lambda z: _lid(z, -1))
                if kind in ("happy", "run", "sleep", "bloom"):
                    J["shut", s] = _pivot(q, "shut", (0, 0, 0), lambda z: _shut(z, "sleep" if kind == "sleep" else "smile"))
            J["eye", s] = _pivot(kk, "eye", (s * EYE[0], EYE[1], EYE[2]), eye, rot=(0, 0, -s * 13), scale=ER)
            J["brow", s] = _pivot(kk, "brow", (s * EYE[0], EYE[1] + 0.75, EYE[2] + 2.15), _brow, rot=(0, 0, -s * 13))
            if kind in ("cry", "bloom"):
                J["tear", s] = _pivot(kk, "tear", (s * (EYE[0] + 0.25), EYE[1] + 1.62, EYE[2] - 1.15), _drop)
    J["head"] = _pivot(k, "yg_head", tuple(HC), head)
    for s in (-1, 1):
        J["arm", s] = _pivot(k, "yg_arm", (s * ARM[0], ARM[1], ARM[2]), lambda kk, s=s: _arm(kk, s))
        J["leg", s] = _pivot(k, "yg_leg", (s * LEG[0], LEG[1], LEG[2]), lambda kk, s=s: _leg(kk, s))
    if kind == "snort":
        _steam(k)
        for o in k.root.children_recursive:                            # 김은 그림자 없음
            if o.parent and o.parent.name.startswith("ygst_"):
                o.visible_shadow = False

    N = LEN.get(kind, 48)
    cyc = kind not in ("wake", "snort", "bloom", "sleep")
    fr = list(range(1, N + 1)) if not cyc else list(range(1, N + 2))
    if cyc and N == 48 and kind != "rumble":
        fr = [f for f in fr if f % 2 or f == 49]
    ch = {}

    def put(j, attr, f, v):
        ch.setdefault((j, attr), []).append((f, tuple(v)))
    for f in fr:
        p = _pose(kind, f if not cyc else (f - 1) % N + 1)
        put("body", "location", f, p["body"]), put("body", "rotation_euler", f, p["brot"]), put("body", "scale", f, p["bscl"])
        put("belly", "location", f, np.array((0, 0.6, 6.0)) + p["belly"]), put("belly", "scale", f, p["blscl"])
        put("head", "location", f, HC + p["head"]), put("head", "rotation_euler", f, p["hrot"]), put("head", "scale", f, p["hscl"])
        a, b, tl = p["lid"]
        for s in (-1, 1):
            put(("up", s), "rotation_euler", f, (a, -s * tl, 0))
            put(("dn", s), "rotation_euler", f, (b + 0.0, 0, 0))
            put(("iris", s), "rotation_euler", f, (p["iris"][1], 0, p["iris"][0] + s * 11))
            z = p["iris"][2]
            put(("iris", s), "scale", f, (z, 1, z))
            put(("brow", s), "location", f, (s * EYE[0], EYE[1] + 0.6 - 0.8 * max(0.0, p["brow"][0]), EYE[2] + 2.05 + 0.6 * p["brow"][0]))
            put(("brow", s), "rotation_euler", f, (0, -s * p["brow"][1], -s * 13))
            put(("cheek", s), "scale", f, (p["cheek"][0],) * 3)
            put(("nos", s), "scale", f, (p["nos"][0],) * 3)
            if ("tear", s) in J:
                put(("tear", s), "scale", f, (p["tear"][0],) * 3)
            if kind == "bloom":
                put(("shut", s), "scale", f, ((1.0,) * 3 if a < -30 else (0.0,) * 3))
            for nm, B in (("arm", ARM), ("leg", LEG)):
                d, r = p[nm], p["arot" if nm == "arm" else "lrot"]
                l, q = (0, 0, 0), (0, 0, 0)
                if kind == "run":
                    l, q = _legs_run(f, s, nm == "leg")
                put((nm, s), "location", f, (s * (B[0] + d[0]), B[1] + d[1] + l[1], B[2] + d[2] + l[2]))
                put((nm, s), "rotation_euler", f, (r[0] + q[0], 0, s * r[2]))
    for (j, attr), seq in ch.items():
        rot = attr == "rotation_euler"
        if len(seq) == 1 or all(max(abs(x - y) for x, y in zip(v, seq[0][1])) < 1e-6 for _, v in seq):
            v = seq[0][1]
            setattr(J[j], attr, tuple(math.radians(x) for x in v) if rot else v)
        else:
            _keys(J[j], attr, seq, "LINEAR", cyc=cyc, deg=rot)


def _garden(k, grow):
    from mathutils import Vector
    fl = _flowers()
    for i, (p, n, R, col, h) in enumerate(fl):
        d = Vector((n[0] * 0.9, n[1] + 0.25, n[2])).normalized()
        e = d.to_track_quat("Z", "Y").to_euler()
        p = _pivot(k, "ygfl_%02d" % i, tuple(p), lambda kk: _flower(kk, R, col, h), rot=tuple(math.degrees(v) for v in e))
        if grow:
            t0 = 6 + 27.0 * i / len(fl)
            _keys(p, "scale", [(1, (0, 0, 0))] + [(f, (_pop((f - t0) / 9),) * 3) for f in range(int(t0), int(t0) + 11)] + [(48, (1, 1, 1))], "LINEAR")
    z = _top(*FRUIT)
    q = _pivot(k, "ygsprout", (*FRUIT, z), _sprout)
    r = _pivot(k, "ygfruit", (FRUIT[0], FRUIT[1] + 0.15, z + 2.35), _fruit, scale=FS)
    if grow:
        _keys(q, "scale", [(f, (_pop((f - 24) / 12),) * 3) for f in range(1, 49)], "LINEAR")
        _keys(r, "scale", [(f, (FS * _pop((f - 33) / 14),) * 3) for f in range(1, 49)], "LINEAR")


def _pop(t):
    """0 -> 살짝 넘침 -> 1."""
    t = min(1.0, max(0.0, t))
    return max(0.0, 1 + 2.2 * (t - 1) ** 3 + 1.2 * (t - 1) ** 2)


def _steam(k):
    """콧김: 굵고 불투명한 김 덩이 14개가 두 콧구멍에서 앞으로 퍼지며 작아져 사라짐."""
    r = random.Random(5)
    for i in range(14):
        s = (-1, 1)[i % 2]
        t0 = 9 + 0.42 * i
        p = _pivot(k, "ygst_%02d" % i, (0, 0, -40), lambda kk, i=i: _ball(kk, (0, 0, 0), (1, 1, 0.92), "#dfe6ea", 0.95, 0.0, seg=36, lump=0.06, seed=60 + i))
        dx, dz, L, R = s * r.uniform(1.0, 6.0), r.uniform(-6.5, 0.5), r.uniform(8, 15), r.uniform(1.0, 1.75)
        lo, sc = [], []
        for f in range(1, 21):
            t = min(1.0, max(0.0, (f - t0) / (20 - t0)))
            e = 1 - (1 - t) ** 1.8
            z = R * min(1.0, t / 0.45) ** 0.7 * (1 - _e((t - 0.62) / 0.38))
            lo.append((f, (s * 0.9 + dx * e, HC[1] + 7.6 + L * e, max(HC[2] - 0.6 + dz * e, 0.92 * z + 0.05))))
            sc.append((f, (z, z, z)))
        _keys(p, "location", lo, "LINEAR")
        _keys(p, "scale", sc, "LINEAR")


# ------------------------------------------------------------------ 목록
KINDS = dict(yg_mon="base", yg_mon_sleep="sleep", yg_mon_wake="wake", yg_mon_snort="snort", yg_mon_rumble="rumble", yg_mon_sad="sad", yg_mon_near="near",
             yg_mon_chew="chew", yg_mon_cry="cry", yg_mon_bloom="bloom", yg_mon_happy="happy", yg_mon_run="run")
NAMES = list(KINDS)


def _maker(name):
    def b(k):
        _build_mon(k, KINDS[name])
    b.__doc__ = name
    b.__name__ = name
    return b


BUILDERS = {n: _maker(n) for n in NAMES}
SIZES = {n: dict(size=(26.0, 24.0, 22.0)) for n in NAMES}

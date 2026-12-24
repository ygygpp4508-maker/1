# -*- coding: utf-8 -*-
"""32편 "1분 뒤가 보이는 안경" 별·밧줄·운동화·문 소품 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음, 창작 디자인).

kingdom_props 끝에서 BUILDERS / SIZES 에 합쳐 proplib 에서 쓴다 (mg_star_install.py).
앞 = +y (카메라 쪽), 앞에서 보면 +x 가 화면 왼쪽. 키프레임은 장면 첫 프레임 = 1 기준.
움직이는 밧줄은 프레임마다 모양(shape key)을 하나씩 두고 직선으로 이어, 이음매 없이 매끈하게 휜다.
"""
import math
import random

import numpy as np
from mathutils import Euler, Matrix, Vector

import game_props as G
import mu_raft as MU
import tw_props as T

_tube, _pivot, _keys, _spline = G._tube, T._pivot, T._keys, MU._spline
TAU = 2 * math.pi

# ------------------------------------------------------------------ 색
GOLD, GOLD2, GOLD3 = "#f6c445", "#dd9a2c", "#ffd978"
ROPE = ("#d9b57c", "#c79d62", "#e6c794")
BULB, BULB_ON, CAP, HALO = "#e4d9c0", "#fff1c0", "#8a5a34", "#ffb347"
WHITE, SOLE, LACE, GREEN, GREEN2, IN = "#f7f5ef", "#e3ded2", "#ffffff", "#4e7a5a", "#3d6349", "#8f8a80"
CREAM, WOOD, BRASS, PALE = "#f3e9d6", "#b9824f", "#d9a441", "#dfeef0"
DUST = ("#efe3cc", "#e4d4b8", "#f6eedd")
CONF = ("#e8663c", "#f6c445", "#4e9a6a", "#5aa7d6", "#f08fae", "#f7f0dc")


# ------------------------------------------------------------------ 기본 모양
def _smooth(k, V, F, color, rough=0.8, emit=0.0, keep=False):
    import bmesh
    import bpy
    me = bpy.data.meshes.new("mgtmp")
    me.from_pydata([tuple(map(float, v)) for v in V], [], [tuple(map(int, f)) for f in F])
    bm = bmesh.new()
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return k._ob(bm, color, (0, 0, 0), (0, 0, 0), rough, emit, 0.0, True)


def _e(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def _track(f, *P):
    """(프레임, 값 튜플) 사이를 부드럽게 잇는 값."""
    if f <= P[0][0]:
        return P[0][1]
    for (f0, a), (f1, b) in zip(P, P[1:]):
        if f <= f1:
            t = _e((f - f0) / (f1 - f0))
            return tuple(x + (y - x) * t for x, y in zip(a, b))
    return P[-1][1]


def _ball(k, c, r, color, rough=0.8, emit=0.0, seg=40, lump=0.0, seed=0):
    n, m = seg, seg // 2
    U = np.array([(math.sin(math.pi * j / m) * math.cos(TAU * i / n), math.sin(math.pi * j / m) * math.sin(TAU * i / n), math.cos(math.pi * j / m)) for j in range(m + 1) for i in range(n)])
    s = np.ones(len(U))
    if lump:
        rnd = np.random.RandomState(seed)
        s += lump * np.sin(U @ (rnd.normal(size=(4, 3)) * 2.4).T + rnd.uniform(0, TAU, 4)).sum(1)
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(1, m - 1) for i in range(n)]
    F += [(0, n + (i + 1) % n, n + i) for i in range(n)] + [((m - 1) * n + i, (m - 1) * n + (i + 1) % n, m * n) for i in range(n)]
    return _smooth(k, np.array(c) + U * s[:, None] * np.array(r), F, color, rough, emit)


def _puff(k, O, th, color, rough=0.75, emit=0.0):
    """xz 외곽선 O 를 앞뒤로 도톰하게 부풀린 판."""
    O = np.array(O, float)
    c, n = O.mean(0), len(O)
    rings, V, F, st = ((1.0, 0.0), (0.985, 0.34), (0.95, 0.66), (0.88, 0.9), (0.6, 1.0), (0.25, 1.0)), [], [], []
    for sg in (1, -1):
        st.append(len(V))
        for s, q in rings:
            V += [(c[0] + (x - c[0]) * s, sg * th / 2 * q, c[1] + (z - c[1]) * s) for x, z in O]
        V.append((c[0], sg * th / 2, c[1]))
        b, m = st[-1], len(rings) - 1
        F += [(b + i * n + j, b + i * n + (j + 1) % n, b + (i + 1) * n + (j + 1) % n, b + (i + 1) * n + j) for i in range(m) for j in range(n)]
        F += [(b + m * n + j, b + m * n + (j + 1) % n, len(V) - 1) for j in range(n)]
    F += [(st[0] + j, st[0] + (j + 1) % n, st[1] + (j + 1) % n, st[1] + j) for j in range(n)]
    return _smooth(k, V, F, color, rough, emit)


# ------------------------------------------------------------------ 관과 모양 키
def _sweep(P, R, sides=12, up=(0.0, 1.0, 0.0)):
    """점 목록을 따라가는 관의 꼭짓점 (비틀림 없는 틀). R = 점마다 반지름."""
    P = np.asarray(P, float)
    D = np.gradient(P, axis=0)
    D /= np.linalg.norm(D, axis=1)[:, None] + 1e-9
    a = np.array(up, float)
    V = []
    for p, d, r in zip(P, D, R):
        a = a - d * (a @ d)
        a /= np.linalg.norm(a) + 1e-9
        b = np.cross(d, a)
        V += [p + r * (math.cos(TAU * i / sides) * a + math.sin(TAU * i / sides) * b) for i in range(sides)]
    return np.array(V)


def _sweep_faces(n, sides):
    F = [(j * sides + i, j * sides + (i + 1) % sides, (j + 1) * sides + (i + 1) % sides, (j + 1) * sides + i) for j in range(n - 1) for i in range(sides)]
    return F + [tuple(range(sides)), tuple(range((n - 1) * sides, n * sides))]


def _strands(P, r, phase=0.0, turns=1.0, up=(0.0, 1.0, 0.0)):
    """밧줄 가운데 선 P 를 감아 도는 세 가닥의 점 목록. turns = 전체 감긴 횟수."""
    P = np.asarray(P, float)
    n = len(P)
    D = np.gradient(P, axis=0)
    D /= np.linalg.norm(D, axis=1)[:, None] + 1e-9
    a = np.array(up, float)
    fr = []
    for d in D:
        a = a - d * (a @ d)
        a /= np.linalg.norm(a) + 1e-9
        fr.append((a, np.cross(d, a)))
    out = []
    for q in range(3):
        L = []
        for i in range(n):
            t = TAU * (turns * i / (n - 1) + q / 3) + phase
            L.append(P[i] + r * (math.cos(t) * fr[i][0] + math.sin(t) * fr[i][1]))
        out.append(np.array(L))
    return out


def _morph(k, frames, F, color, rough=0.85, cyc=False, emit=0.0):
    """frames = [(프레임, 꼭짓점 배열)]: 프레임마다 모양 키 하나, 사이는 직선."""
    ob = _smooth(k, frames[0][1], F, color, rough, emit)
    if len(frames) == 1:
        return ob
    assert len(ob.data.vertices) == len(frames[0][1])
    ob.shape_key_add(name="Basis")
    for i, (f, V) in enumerate(frames[1:], 1):
        sk = ob.shape_key_add(name="f%03d" % f)
        sk.data.foreach_set("co", np.asarray(V, float).ravel())
        for g, v in ((frames[i - 1][0], 0.0), (f, 1.0)) + (((frames[i + 1][0], 0.0),) if i + 1 < len(frames) else ()):
            sk.value = v
            sk.keyframe_insert("value", frame=g)
    T._interp(ob.data.shape_keys, "LINEAR", cyc=cyc)
    return ob


def _rope(k, curves, r=0.19, turn_len=0.95, cyc=False, samples=60):
    """밧줄 한 줄. curves = [(프레임, 점 목록)]. 굵은 세 가닥이 꼬인 모양."""
    def dense(P):
        Q = np.array(_spline([tuple(p) for p in P], 6))
        L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))])
        s = np.linspace(0, L[-1], samples)
        return np.stack([np.interp(s, L, Q[:, i]) for i in range(3)], 1), L[-1]
    D = [(f,) + dense(P) for f, P in curves]
    turns = round(D[0][2] / turn_len)
    F = _sweep_faces(samples, 10)
    for q in range(3):
        _morph(k, [(f, _sweep(_strands(P, 0.52 * r, 0.0, turns)[q], [0.56 * r] * samples, 10)) for f, P, _ in D], F, ROPE[q], cyc=cyc)


# ------------------------------------------------------------------ 별
def _star_outline(R=4.45, ri=0.5, m=9):
    """모서리가 둥근 다섯 꼭지 별 외곽선 (x, z). 폭 8 로 맞춤."""
    C = [((R if i % 2 == 0 else R * ri) * math.cos(math.radians(90 + 36 * i)), (R if i % 2 == 0 else R * ri) * math.sin(math.radians(90 + 36 * i))) for i in range(10)]
    O = []
    for i in range(10):
        p, a, b = np.array(C[i]), np.array(C[i - 1]), np.array(C[(i + 1) % 10])
        d = 0.36 if i % 2 == 0 else 0.22
        p0, p1 = p + (a - p) * d, p + (b - p) * d
        for j in range(m + 1):
            t = j / m
            O.append((1 - t) ** 2 * p0 + 2 * t * (1 - t) * p + t * t * p1)
        q0, q1 = p1, b + (p - b) * (0.36 if i % 2 else 0.22)
        O += [q0 + (q1 - q0) * t for t in (0.2, 0.4, 0.6, 0.8)]
    O = np.array(O)
    return O * (8.0 / np.ptp(O[:, 0]))


OUT = _star_outline()
OUT_A = np.unwrap(np.arctan2(OUT[:, 1], OUT[:, 0]))
OUT_R = np.linalg.norm(OUT, axis=1)
EYE_X = 2.35


def _star_r(x, z):
    """그 방향으로 가장자리까지의 거리."""
    a = math.atan2(z, x)
    a0 = OUT_A[0]
    a = a0 + ((a - a0) % TAU if OUT_A[-1] > a0 else -((a0 - a) % TAU))
    A, R = (OUT_A, OUT_R) if OUT_A[-1] > a0 else (OUT_A[::-1], OUT_R[::-1])
    return float(np.interp(a, A, R))


def _star_y(s):
    """가장자리에서 안으로: 둥근 모서리 다음 살짝 접힌 산 모양."""
    if s > 0.9:
        return 0.46 * math.sqrt(max(0.0, 1 - ((s - 0.9) / 0.1) ** 2))
    return 0.46 + 0.44 * (1 - s / 0.9)


def _top_z(x):
    """x 에서 별 윗가장자리 높이."""
    O = OUT
    zs = [O[i][1] + (O[(i + 1) % len(O)][1] - O[i][1]) * (x - O[i][0]) / (O[(i + 1) % len(O)][0] - O[i][0]) for i in range(len(O)) if (O[i][0] - x) * (O[(i + 1) % len(O)][0] - x) <= 0 and O[i][0] != O[(i + 1) % len(O)][0]]
    return max(zs)


EYES = {s: Vector((s * EYE_X, 0, _top_z(s * EYE_X) + 0.1)) for s in (-1, 1)}
BULBS = [(3.05 * math.cos(math.radians(90 + 72 * i)), 3.05 * math.sin(math.radians(90 + 72 * i))) for i in range(5)] + [(1.0 * math.cos(math.radians(90 + 120 * i)), 1.0 * math.sin(math.radians(90 + 120 * i))) for i in range(3)]


def _star(k, lit=False):
    n = len(OUT)
    S = (1.0, 0.995, 0.98, 0.96, 0.93, 0.9, 0.86, 0.7, 0.5, 0.3, 0.12)
    V, F, st = [], [], []
    for sg in (1, -1):
        st.append(len(V))
        for s in S:
            V += [(x * s, sg * _star_y(s), z * s) for x, z in OUT]
        V.append((0, sg * (_star_y(0.05)), 0))
        b, m = st[-1], len(S) - 1
        F += [(b + i * n + j, b + i * n + (j + 1) % n, b + (i + 1) * n + (j + 1) % n, b + (i + 1) * n + j) for i in range(m) for j in range(n)]
        F += [(b + m * n + j, b + m * n + (j + 1) % n, len(V) - 1) for j in range(n)]
    F += [(st[0] + j, st[0] + (j + 1) % n, st[1] + (j + 1) % n, st[1] + j) for j in range(n)]
    import bmesh  # noqa: F401
    _smooth(k, V, F, GOLD, 0.7, 0.22 if lit else 0.0)
    P = [(x, 0.0, z) for x, z in OUT]
    _tube(k, P + P[:1], 0.17, GOLD2, 14, 0.65)                                  # 가장자리 굵은 끈 장식
    for i, (x, z) in enumerate(BULBS):
        y = _star_y(math.hypot(x, z) / _star_r(x, z))
        _ball(k, (x, y, z), (0.52, 0.15, 0.52) if lit else (0.36, 0.16, 0.36), HALO if lit else CAP, 0.6, 1.1 if lit else 0.0, seg=36)      # 켜지면 둘레가 주황빛으로 환해짐
        p = _pivot(k, "mgbulb", (x, y + 0.24, z), lambda q: _ball(q, (0, 0, 0), (0.3, 0.29, 0.3) if lit else (0.27, 0.27, 0.27), BULB_ON if lit else BULB, 0.3, 3.2 if lit else 0.05, seg=36))
        if lit:                                                                  # 번갈아 부풀며 반짝
            _keys(p, "scale", [(f, (1.09 + 0.13 * math.sin(TAU * (2 * (f - 1) / 48 + i / 2.0)),) * 3) for f in range(1, 50)], "LINEAR", cyc=True)
    for s in (-1, 1):
        e = EYES[s]
        _tube(k, [(e.x + 0.24 * math.cos(TAU * i / 28), 0, e.z + 0.24 * math.sin(TAU * i / 28)) for i in range(29)], 0.075, BRASS, 12, 0.35)


TOP = 9.0
SLIP = 16.0                                                                    # 삐걱 끝의 기울기 (도). 화면 오른쪽(-x) 이 내려감


def _hang_pose(f, kind):
    """매달린 별의 (옮김, 회전 도)."""
    if kind == "hang":
        u = (f - 1) / 48
        a = 0.8 * math.sin(TAU * u)
        return Vector((math.radians(a) * 9, 0.05 * math.sin(TAU * u + 1.2), 0)), (0.5 * math.sin(TAU * u + 1.2), a, 0)
    j = math.sin(f * 2.1) * (0.35 if f < 7 else 0.0) * _e(f / 4)
    r, = _track(f, (1, (0.0,)), (6, (0.0,)), (9, (11.5,)), (11, (8.5,)), (13, (9.6,)), (15, (9.4,)), (18, (18.6,)), (20, (14.8,)), (22, (16.8,)), (24, (SLIP,)))
    return _tilt_loc(r + j), (0.35 * j + 1.2 * math.sin(f * 0.9) * _e((f - 6) / 3) * (1 - _e((f - 18) / 6)), r + j, 0)


def _tilt_loc(r):
    """화면 왼쪽(+x) 고리를 붙들고 r 도 기운 별의 가운데."""
    m = Euler((0, math.radians(-r), 0)).to_matrix()
    e = EYES[1]
    d = e - m @ e
    return Vector((d.x * 0.45, 0, d.z))


def _hang_mat(f, kind):
    loc, r = _hang_pose(f, kind)
    return Matrix.Translation(loc) @ Euler((math.radians(r[0]), math.radians(-r[1]), 0)).to_matrix().to_4x4()


def _put(ob, seq, cyc):
    """행렬 목록 [(f, 행렬)] 을 위치와 회전 키로."""
    lo, ro, last = [], [], None
    for f, m in seq:
        e = m.to_quaternion().to_euler("XYZ", last) if last else m.to_quaternion().to_euler("XYZ")
        last = e
        lo.append((f, tuple(m.translation)))
        ro.append((f, tuple(math.degrees(a) for a in e)))
    _keys(ob, "location", lo, "LINEAR", cyc=cyc), _keys(ob, "rotation_euler", ro, "LINEAR", cyc=cyc, deg=True)


def _build_hang(k, kind, lit=False):
    N, cyc = (48, True) if kind == "hang" else (24, False)
    fr = range(1, N + (2 if cyc else 1))
    p = _pivot(k, "mgstar", (0, 0, 0), lambda q: _star(q, lit))
    M = [(f, _hang_mat(f, kind)) for f in fr]
    _put(p, M, cyc)
    for s in (-1, 1):
        top = Vector((s * (EYE_X + 0.25), 0, TOP))
        C = []
        for f, m in M[::4 if cyc else 1]:
            e = m @ (EYES[s] + Vector((0, 0, 0.16)))
            slack = 0.0 if cyc else (0.22 * math.sin(f * 2.4) * _e((f - 6) / 2) * (1 - _e((f - 20) / 5)) * (1 if s < 0 else 0.5))
            C.append((f, [e + (top - e) * t + Vector((slack * math.sin(math.pi * t), 0.4 * slack * math.sin(math.pi * t), 0)) for t in np.linspace(0, 1, 9)]))
        _rope(k, C, cyc=cyc)
        q = _pivot(k, "mgknot", (0, 0, 0), lambda z: (_ball(z, (0, 0, 0), (0.31, 0.29, 0.27), ROPE[1], 0.85, seg=28), _tube(z, [(0.3 * math.cos(TAU * i / 24), 0.3 * math.sin(TAU * i / 24), 0.2) for i in range(25)], 0.09, ROPE[2], 10, 0.85)))
        _put(q, [(f, Matrix.Translation(m @ (EYES[s] + Vector((0, 0, 0.34)))) @ m.to_quaternion().to_matrix().to_4x4()) for f, m in M], cyc)


# ------------------------------------------------------------------ 떨어지는 별
HIT = 9                                                                        # 바닥에 닿는 프레임
_FACE = [(x * s, y * _star_y(s), z * s) for s in (1.0, 0.95, 0.9) for x, z in OUT[::2] for y in (1, -1)]
_FACE = np.array(_FACE) * 1.0


def _fall_mat(f):
    """떨어지는 별의 행렬 (원점 = 바닥). 가장 낮은 곳이 바닥에 닿게 맞춤."""
    r0 = SLIP
    if f <= HIT:
        t = (f - 1) / (HIT - 1)
        lean, roll = 16 * t, r0 - 10 * t
    else:
        lean, roll, _ = _track(f, (HIT, (16.0, 6.0, 0)), (12, (50.0, 1.0, 0)), (14, (41.0, 6.0, 0)), (16, (45.0, 5.0, 0)))
    R = Euler((math.radians(lean), math.radians(-roll), math.radians(-5 * _e((f - HIT) / 5))), "XYZ").to_matrix()
    low = -min(float((R @ Vector(v)).z) for v in _FACE) + 0.12
    if f <= HIT:
        z = 12 + _tilt_loc(r0).z
        z = z + (low - z) * t ** 1.8
        y = 0.0
    else:
        w = (f - HIT) / 4.0
        z = low + (0.75 * 4 * w * (1 - w) if w < 1 else (0.14 * 4 * ((w - 1) / 0.6) * (1 - (w - 1) / 0.6) if w < 1.6 else 0.0))
        y = 0.35 * _e((f - HIT) / 6)
    return Matrix.Translation((_tilt_loc(r0).x * (1 - _e((f - 1) / (HIT - 1))), y, z)) @ R.to_4x4()


REST = 30                                                                      # 끊어진 밧줄까지 다 멈추는 프레임


def _sim_ropes():
    """끊어진 밧줄 두 줄의 움직임 (점 이어 붙이기). {s: {프레임: 점 목록}}"""
    n, seg, sub, out = 15, 0.34, 14, {}
    for s in (-1, 1):
        rnd = random.Random(7 + s)
        m0 = _fall_mat(1)
        e = np.array(m0 @ (EYES[s] + Vector((0, 0, 0.16))))
        P = np.array([e + np.array((s * 0.015 * i, 0.02 * i, seg * i)) for i in range(n)])
        Q = P - np.array((0, 0, 0.0))
        out[s] = {1: P.copy()}
        kick = np.array((s * 0.012, 0.010 * rnd.uniform(0.6, 1), 0.0))
        for f in range(2, REST + 1):
            for u in range(sub):
                t = f - 1 + (u + 1) / sub
                M = _fall_mat(min(16.0, t))
                vel = (P - Q) * (0.985 if f < 18 else 0.93)
                Q = P.copy()
                P = P + vel + np.array((0, 0, -0.42 / sub ** 2 * 1.0)) + (kick * np.linspace(0, 1, n)[:, None] / sub if f < 9 else 0)
                Mi, R3 = M.inverted(), M.to_3x3()
                for _ in range(14):
                    P[0] = np.array(M @ (EYES[s] + Vector((0, 0, 0.16))))
                    P[1] = P[0] + (P[1] - P[0]) / (np.linalg.norm(P[1] - P[0]) + 1e-9) * seg
                    d = P[1:] - P[:-1]
                    L = np.linalg.norm(d, axis=1)[:, None] + 1e-9
                    c = d * (1 - seg / L) * 0.5
                    P[:-1] += c
                    P[1:] -= c
                    b = P[2:] - P[:-2]                                             # 너무 꺾이지 않게
                    bl = np.linalg.norm(b, axis=1)[:, None] + 1e-9
                    g = np.maximum(0, seg * 1.45 - bl) * b / bl * 0.25
                    P[2:] += g
                    P[:-2] -= g
                    P[:, 2] = np.maximum(P[:, 2], 0.2)
                    for i in range(2, n):
                        v = Mi @ Vector(P[i])
                        r = math.hypot(v.x, v.z)
                        h = _star_y(min(1.0, r / _star_r(v.x, v.z))) + 0.24 if r < _star_r(v.x, v.z) + 0.1 else 0
                        if abs(v.y) < h:
                            sg = 1.0 if v.y >= 0 else -1.0
                            P[i] = np.array(M @ Vector((v.x, sg * h, v.z)))
                            Q[i] = Q[i] + (P[i] - Q[i]) * 0.5
                low = P[:, 2] < 0.22
                Q[low, :2] += (P[low, :2] - Q[low, :2]) * 0.6
                del R3
            out[s][f] = P.copy()
    return out


def _fray(k, seq):
    """끊어진 끝의 풀린 세 가닥. seq = [(f, 끝에서 두 번째 점, 끝 점)]"""
    p = _pivot(k, "mgfray", (0, 0, 0), lambda q: [_tube(q, _spline([(0.05 * math.cos(a), 0.05 * math.sin(a), -0.1), (0.12 * math.cos(a), 0.12 * math.sin(a), 0.16), (0.3 * math.cos(a), 0.3 * math.sin(a), 0.4)], 5), [0.11, 0.11, 0.11, 0.11, 0.105, 0.1, 0.1, 0.09, 0.085, 0.075, 0.05], ROPE[i], 10, 0.85) for i, a in enumerate((0.3, 2.4, 4.5))])
    M = []
    for f, a, b in seq:
        d = Vector(b) - Vector(a)
        M.append((f, Matrix.Translation(Vector(b)) @ Vector((0, 0, 1)).rotation_difference(d).to_matrix().to_4x4()))
    if len(M) == 1:
        p.location, p.rotation_euler = M[0][1].translation, M[0][1].to_euler()
    else:
        _put(p, M, False)


def _build_fall(k, still=False, shoe=False):
    S = _sim_ropes()
    p = _pivot(k, "mgstar", (0, 0, 0), _star)
    if still:
        m = _fall_mat(16)
        p.location, p.rotation_euler = m.translation, m.to_euler()
    else:
        _put(p, [(f, _fall_mat(f)) for f in range(1, 17)], False)
    for s in (-1, 1):
        C = [(f, list(S[s][f])) for f in ([REST] if still else range(1, REST + 1))]
        _rope(k, C, samples=44)
        _fray(k, [(f, P[-2], P[-1]) for f, P in C])
        q = _pivot(k, "mgknot", (0, 0, 0), lambda z: _ball(z, (0, 0, 0), (0.31, 0.29, 0.27), ROPE[1], 0.85, seg=28))
        M = [(f, _fall_mat(min(f, 16)) @ Matrix.Translation(EYES[s] + Vector((0, 0, 0.3)))) for f in ([16] if still else range(1, 17))]
        if still:
            q.location, q.rotation_euler = M[0][1].translation, M[0][1].to_euler()
        else:
            _put(q, M, False)
    if shoe:
        _pivot(k, "mgshoe", SHOE_AT, _shoe, rot=(0, 0, 52))


SHOE_AT = (0.2, 2.15, 0.0)


# ------------------------------------------------------------------ 운동화
def _shoe(k):
    """흰 운동화 한 짝. 발끝 +x, 길이 1.4, 바닥 z 0."""
    n = 72

    def h(x):                                                                 # 윗면 높이
        t = (x + 0.7) / 1.4
        return 0.66 - 0.3 * _e((t - 0.36) / 0.34) - 0.02 * t

    foot = []                                                                 # 위에서 본 신발 바닥 모양
    for i in range(n):
        a = TAU * i / n
        x = 0.7 * math.copysign(abs(math.cos(a)) ** 0.86, math.cos(a))
        w = 0.232 + 0.05 * _e((x + 0.2) / 0.5) - 0.012 * math.exp(-((x + 0.1) / 0.25) ** 2)
        foot.append((x, w * math.copysign(abs(math.sin(a)) ** 0.8, math.sin(a))))
    foot = np.array(foot)

    def stack(L, color, rough):
        """L = [(바깥 배율, 바깥으로 키움, 높이 함수)] 를 아래에서 위로 쌓은 겉면."""
        V = []
        for q, g, z in L:
            d = foot / np.linalg.norm(foot * np.array((1, 2.4)), axis=1)[:, None]
            V += [(x * q + g * dx, y * q + g * dy * 2.0, z(x * q)) for (x, y), (dx, dy) in zip(foot, d)]
        m = len(L)
        F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m - 1) for i in range(n)] + [tuple(range(n)), tuple(range((m - 1) * n, m * n))]
        return _smooth(k, V, F, color, rough)
    stack([(0.9, 0.0, lambda x: 0.0), (1.0, 0.02, lambda x: 0.005), (1.0, 0.045, lambda x: 0.03), (1.0, 0.05, lambda x: 0.09), (1.0, 0.045, lambda x: 0.15), (1.0, 0.02, lambda x: 0.178), (0.94, 0.0, lambda x: 0.18), (0.6, 0.0, lambda x: 0.18)], SOLE, 0.8)
    stack([(1.0, -0.012, lambda x: 0.08)] + [(q, -0.012, lambda x, q=q: 0.16 + (h(x) - 0.16) * (1 - q ** (16 - 12.6 * _e((x + 0.35) / 0.55))) ** 0.5) for q in (1.0, 0.995, 0.98, 0.955, 0.92, 0.87, 0.8, 0.7, 0.58, 0.44, 0.3, 0.16, 0.05)], WHITE, 0.7)
    # 발목 구멍: 도톰한 테와 어두운 속
    rim = [(-0.36 + 0.27 * math.cos(TAU * i / 40), 0.165 * math.sin(TAU * i / 40), 0.655 - 0.06 * math.cos(TAU * i / 40)) for i in range(41)]
    _tube(k, rim, 0.055, WHITE, 14, 0.7)
    _pivot(k, "mgin", (-0.36, 0, 0.66), lambda q: _ball(q, (0, 0, 0), (0.25, 0.15, 0.03), IN, 0.9, seg=36), rot=(0, 12.5, 0))
    _pivot(k, "mgtongue", (-0.06, 0, 0.68), lambda q: _ball(q, (0, 0, 0), (0.05, 0.13, 0.15), SOLE, 0.8, seg=28), rot=(0, -30, 0))
    for x in (0.06, 0.18, 0.3):                                                    # 굵은 끈 세 줄
        z = h(x)
        _tube(k, _spline([(x, -0.17, z - 0.09), (x, -0.09, z + 0.03), (x, 0.09, z + 0.03), (x, 0.17, z - 0.09)], 5), 0.034, LACE, 12, 0.6)
    for s in (-1, 1):
        _tube(k, _spline([(-0.02, s * 0.02, h(0) + 0.05), (-0.02, s * 0.14, h(0) + 0.13), (0.04, s * 0.22, h(0) + 0.04), (0.02, s * 0.05, h(0) + 0.05)], 6), 0.03, LACE, 10, 0.6)
        _tube(k, _spline([(-0.42, s * 0.232, 0.24), (-0.2, s * 0.247, 0.4), (0.02, s * 0.262, 0.24)], 8), 0.032, GREEN, 12, 0.7)     # 옆 초록 물결
    _ball(k, (-0.7, 0, 0.42), (0.05, 0.11, 0.15), GREEN, 0.7, seg=28)


# ------------------------------------------------------------------ 밧줄 클로즈업
def _yarns(z0, z1, n, q, y, snap=0.0, side=0, f=0):
    """큰 밧줄의 가닥 q 안의 실 y 한 줄 (중심선). side 1 = 위쪽 반, -1 = 아래쪽 반. snap = 끊어진 뒤 풀린 정도."""
    P = []
    rnd = random.Random(100 * q + 7 * y + (3 if side > 0 else 0))
    aw, bw, cw = rnd.uniform(0, TAU), rnd.uniform(0.7, 1.25), rnd.uniform(-0.5, 0.5)
    for i in range(n):
        z = z0 + (z1 - z0) * i / (n - 1)
        a = TAU * (z / 6.2 + q / 3) + 0.25
        c = np.array((0.88 * math.cos(a), 0.88 * math.sin(a), z))
        b = TAU * (-z / 4.6 + y / 5)
        t = np.array((-math.sin(a), math.cos(a), 0.0))
        rr = np.array((math.cos(a), math.sin(a), 0.0))
        p = c + 0.6 * (math.cos(b) * rr + math.sin(b) * (t * 0.86 + np.array((0, 0, 0.69)) * 0.0))
        if snap > 0 and side:
            g = max(0.0, 1 - abs(z) / 3.9)                                          # 끊긴 끝일수록 많이 풀림
            g2 = g * g * snap
            out = np.array((math.cos(aw), 0.7 * math.sin(aw) + 0.2, 0.0))
            p = p + out * (1.75 * bw * g2 * g) + np.array((0, 0, side * (1.35 * snap * g + 0.9 * cw * g2 * g)))
        P.append(p)
    return np.array(P)


def _build_rope(k, snap):
    n, sd = 44, 12
    if not snap:
        for q in range(3):
            for y in range(5):
                fr = []
                for f in range(1, 50, 2):
                    P = _yarns(-4.6, 4.6, 72, q, y)
                    u = (f - 1) / 48
                    z = P[:, 2]
                    amp = 0.035 * np.cos(math.pi * z / 9.2)
                    P[:, 0] += amp * math.sin(TAU * (6 * u + q / 3))
                    P[:, 1] += 0.6 * amp * math.sin(TAU * (6 * u + q / 3 + 0.25))
                    fr.append((f, _sweep(P, [0.36] * 72, sd)))
                _morph(k, fr, _sweep_faces(72, sd), ROPE[q], 0.9, cyc=True)
        loose = ((0.2, 1.4, 0.4), (2.6, -1.8, -0.35), (3.6, 2.9, 0.3), (5.4, -0.4, -0.4))
        for i, (a, z, d) in enumerate(loose):                                        # 삐져나와 떨리는 굵은 실밥
            P = _spline([(1.42 * math.cos(a), 1.42 * math.sin(a), z - 0.5), (1.72 * math.cos(a), 1.72 * math.sin(a), z), (2.25 * math.cos(a + d), 2.0 * math.sin(a + d), z + 0.35), (2.45 * math.cos(a + 1.6 * d), 2.0 * math.sin(a + 1.6 * d), z + 0.95)], 6)
            m = len(P)
            p = _pivot(k, "mgloose", (0, 0, 0), lambda w: _tube(w, P, [0.15 - 0.07 * j / (m - 1) for j in range(m)], ROPE[i % 3], 12, 0.9))
            _keys(p, "rotation_euler", [(f, (0, 0, 2.2 * math.sin(TAU * (5 * (f - 1) / 48 + i / 4)))) for f in range(1, 50)], "LINEAR", cyc=True, deg=True)
        return
    br = (4, 6, 8)                                                            # 가닥마다 끊어지는 프레임
    for q in range(3):
        for side in (1, -1):
            for y in range(5):
                fr = []
                for f in range(1, 17):
                    t = max(0.0, (f - br[q]) / 4.0)
                    s = 1 - (1 - min(1, t)) ** 2.2
                    s = s * (0.55 + 0.45 * _e((f - 8) / 4))                            # 마지막 가닥까지 끊기면 크게 튐
                    s += 0.09 * math.sin((f - br[q]) * 1.5) * math.exp(-0.35 * max(0, f - br[q])) if t > 0 else 0
                    z0, z1 = (0.0, 4.7) if side > 0 else (0.0, -4.7)
                    P = _yarns(z0, z1, n, q, y, s, side)
                    pull = 0.12 * _e((f - 1) / 3) * (1 if f < 9 else 0) * math.sin(f * 2.3)
                    P[:, 0] += pull * np.cos(math.pi * P[:, 2] / 9.4)
                    R = 0.36 * (1 - 0.55 * s * np.linspace(1, 0, n) ** 6)
                    fr.append((f, _sweep(P, R, sd)))
                _morph(k, fr, _sweep_faces(n, sd), ROPE[q], 0.9)


# ------------------------------------------------------------------ 나머지 소품
def _bar(k, a, b, w, d, color, rough=0.6):
    """a 에서 b 까지의 각목 (x 폭 w, 앞뒤 d)."""
    a, b = Vector(a), Vector(b)
    v = b - a
    r = tuple(math.degrees(x) for x in v.to_track_quat("Z", "Y").to_euler())
    k.box((w, d, v.length), tuple((a + b) / 2), color, rot=r, rough=rough, bevel=0.06)


def mg_ladder(k):
    H, wb, wt, yb = 5.85, 1.25, 0.8, 1.25
    for s in (-1, 1):
        _bar(k, (s * wb, yb, 0.0), (s * wt, 0.2, H), 0.24, 0.3, WOOD, 0.7)
        _bar(k, (s * (wb - 0.02), -yb, 0.0), (s * (wt - 0.02), -0.2, H), 0.2, 0.24, "#a06f42", 0.7)
        _ball(k, (s * wb, yb, 0.1), (0.2, 0.22, 0.12), GREEN2, 0.8, seg=24), _ball(k, (s * wb, -yb, 0.1), (0.18, 0.2, 0.12), GREEN2, 0.8, seg=24)
    for i in range(1, 6):
        t = i / 6.15
        k.box((2 * (wb + (wt - wb) * t) - 0.1, 0.5, 0.14), (0, yb + (0.2 - yb) * t + 0.03, H * t), "#cf9a63", rough=0.7, bevel=0.04)
    for t in (0.3, 0.68):
        k.cyl(0.08, 2 * (wb + (wt - wb) * t), (0, -(yb + (0.2 - yb) * t), H * t), "#a06f42", rot=(0, 90, 0), sides=20, rough=0.7)
    k.box((2 * wt + 0.5, 0.95, 0.18), (0, 0, H + 0.05), GREEN, rough=0.6, bevel=0.06)
    for s in (-1, 1):                                                          # 벌어짐을 막는 쇠 띠
        _bar(k, (s * 1.24, 0.66, 2.75), (s * 1.24, -0.66, 2.75), 0.06, 0.14, BRASS, 0.4)


def mg_dust(k):
    r = random.Random(4)
    for i in range(18):
        a = TAU * i / 18 + r.uniform(-0.1, 0.1)
        far, big, up = r.uniform(3.2, 4.1), r.uniform(0.95, 1.3), r.uniform(0.3, 1.5)
        p = _pivot(k, "mgdust", (0, 0, 0), lambda q: (_ball(q, (0, 0, 0), (1, 1, 0.92), DUST[i % 3], 0.95, seg=36, lump=0.035, seed=i), _ball(q, (0.62, 0.2, 0.28), (0.6, 0.6, 0.56), DUST[(i + 1) % 3], 0.95, seg=28, lump=0.03, seed=i + 40)))
        lo, sc = [], []
        for f in range(1, 17):
            t = (f - 1) / 15
            e = 1 - (1 - t) ** 2.6
            s = big * min(1.0, 0.35 + 1.4 * t / 0.4) * (1 - _e((t - 0.52) / 0.48))
            lo.append((f, ((0.9 + far * e) * math.cos(a), (0.6 + 0.62 * far * e) * math.sin(a), 0.4 + 0.35 * big + 0.7 * up * e)))
            sc.append((f, (s,) * 3))
        _keys(p, "location", lo, "LINEAR"), _keys(p, "scale", sc, "LINEAR"), _keys(p, "rotation_euler", [(1, (0, 0, math.degrees(a))), (16, (20, 30, math.degrees(a) + 40))], "LINEAR", deg=True)


def _leaf_door(k, s):
    """문 한 짝. 경첩이 원점, 가운데 쪽으로 뻗음 (s 1 = 화면 왼쪽 문)."""
    d = -s
    W, H = 3.97, 8.94
    k.box((W, 0.3, H), (d * W / 2, 0, H / 2 + 0.03), GREEN, rough=0.6, bevel=0.05)
    for sg in (1, -1):
        for zc, h in ((2.3, 3.2), (6.3, 3.9)):
            k.box((2.9, 0.12, h), (d * W / 2, sg * 0.18, zc), GREEN2 if h < 3.5 else CREAM, rough=0.6, bevel=0.04)
        k.box((2.42, 0.12, 3.42), (d * W / 2, sg * 0.24, 6.3), PALE, rough=0.25, emit=0.15, bevel=0.03)     # 불투명한 유리
        k.box((0.16, 0.12, 3.26), (d * W / 2, sg * 0.3, 6.3), CREAM, rough=0.6, bevel=0.03)
        x = d * (W - 0.32)
        _tube(k, _spline([(x, sg * 0.14, 3.7), (x, sg * 0.42, 3.85), (x, sg * 0.42, 4.6), (x, sg * 0.14, 4.75)], 6), 0.09, BRASS, 14, 0.35)
        k.box((3.6, 0.1, 0.5), (d * W / 2, sg * 0.17, 0.32), BRASS, rough=0.4, bevel=0.03)


def _build_doors(k, op):
    for s in (-1, 1):
        p = _pivot(k, "mgdoor", (s * 4.0, 0, 0), lambda q: _leaf_door(q, s))
        if op:
            K = [(f, (0, 0, -s * _track(f, (1, (0.0,)), (2, (4.0,)), (9, (106.0,)), (11, (99.0,)), (12, (100.0,)))[0])) for f in range(1, 13)]
            _keys(p, "rotation_euler", K, "LINEAR", deg=True)


def mg_confetti(k):
    r = random.Random(12)
    H = 12.0
    for i in range(24):
        x0, y0, ph = -6 + 12 * ((i * 0.618) % 1), r.uniform(-2.6, 2.6), i / 24
        sh = i % 3
        w, h = (0.62, 0.4) if sh == 0 else ((0.46, 0.46) if sh == 1 else (0.72, 0.28))
        O = [(w / 2 * math.copysign(abs(math.cos(t)) ** 0.5, math.cos(t)), h / 2 * math.copysign(abs(math.sin(t)) ** 0.5, math.sin(t))) for t in np.linspace(0, TAU, 28, endpoint=False)]
        p = _pivot(k, "mgconf", (0, 0, 0), lambda q: _puff(q, O, 0.07, CONF[i % 6], 0.7))
        sp, a0, ax = r.choice((-1, 1)), r.uniform(0, 360), r.uniform(0.5, 0.9)
        lo, ro, sc = [], [], []
        for f in range(1, 50):
            t = ((f - 1) / 48 + ph) % 1.0
            if f == 49:
                t = ph % 1.0
            wv = math.sin(TAU * (2 * t + ph))
            lo.append((f, (x0 + ax * wv, y0 + 0.4 * math.cos(TAU * (2 * t + ph)), H * (1 - t))))
            ro.append((f, (35 * wv, a0 + sp * 360 * ((f - 1) / 48), 40 * wv)))
            sc.append((f, (min(1.0, t / 0.06, (1 - t) / 0.05) if 0 < t < 1 else 0.0,) * 3))
        _keys(p, "location", lo, "LINEAR", cyc=True), _keys(p, "rotation_euler", ro, "LINEAR", cyc=True, deg=True), _keys(p, "scale", sc, "LINEAR", cyc=True)


def mg_hit(k):
    for j, (R, ri, col, em, y, rot) in enumerate(((2.0, 0.56, "#e8663c", 0.5, 0.0, 0), (1.52, 0.56, "#f6c445", 0.8, 0.22, 9), (0.92, 0.6, "#fff6dc", 1.2, 0.44, 0))):
        n = 10
        C = [np.array(((R if i % 2 == 0 else R * ri) * (1 + (0.12 if i % 4 == 0 else -0.06) * (i % 2 == 0)) * np.array((math.sin(math.pi * i / n), math.cos(math.pi * i / n))))) for i in range(2 * n)]
        O = []
        for i in range(2 * n):
            p, a, b = C[i], C[i - 1], C[(i + 1) % (2 * n)]
            for t in np.linspace(0, 1, 6):
                p0, p1 = p + (a - p) * 0.3, p + (b - p) * 0.3
                O.append((1 - t) ** 2 * p0 + 2 * t * (1 - t) * p + t * t * p1)
        p = _pivot(k, "mghit", (0, y, 0), lambda q: _puff(q, O, 0.16, col, 0.7, em))
        S = {1: 0.25, 2: 0.85, 3: 1.12, 4: 1.0, 5: 0.98, 6: 0.8, 7: 0.42, 8: 0.0}
        _keys(p, "scale", [(f, (max(0.0, S[max(1, f - (j == 2 and f > 5))] if f < 8 else 0.0),) * 3) for f in S], "LINEAR")
        _keys(p, "rotation_euler", [(1, (0, rot - 12, 0)), (4, (0, rot, 0)), (8, (0, rot + 8, 0))], "LINEAR", deg=True)


# ------------------------------------------------------------------ 목록
BUILDERS = dict(
    mg_star_hang=lambda k: _build_hang(k, "hang"), mg_star_creak=lambda k: _build_hang(k, "creak"), mg_star_lit=lambda k: _build_hang(k, "hang", True),
    mg_star_fall=lambda k: _build_fall(k), mg_star_down=lambda k: _build_fall(k, True, True), mg_star_down_clean=lambda k: _build_fall(k, True),
    mg_rope=lambda k: _build_rope(k, False), mg_rope_snap=lambda k: _build_rope(k, True), mg_shoe=lambda k: _shoe(k), mg_ladder=mg_ladder, mg_dust=mg_dust,
    mg_doors=lambda k: _build_doors(k, False), mg_doors_open=lambda k: _build_doors(k, True), mg_confetti=mg_confetti, mg_hit=mg_hit)
NAMES = list(BUILDERS)
LEN = dict(mg_star_hang=48, mg_star_lit=48, mg_star_creak=24, mg_star_fall=30, mg_rope=48, mg_rope_snap=16, mg_dust=16, mg_doors_open=12, mg_confetti=48, mg_hit=8)
SIZES = dict(mg_star_hang=dict(size=(8.3, 2.0, 13.0)), mg_star_creak=dict(size=(8.8, 2.2, 14.0)), mg_star_lit=dict(size=(8.3, 2.0, 13.0)), mg_star_fall=dict(size=(9.0, 6.0, 17.0)), mg_star_down=dict(size=(9.0, 6.0, 6.0)), mg_star_down_clean=dict(size=(9.0, 6.0, 6.0)),
             mg_rope=dict(size=(5.0, 4.0, 9.2)), mg_rope_snap=dict(size=(7.0, 5.0, 9.4)), mg_shoe=dict(size=(1.5, 0.6, 0.85)), mg_ladder=dict(size=(2.8, 3.0, 6.0)), mg_dust=dict(size=(10.0, 7.0, 3.5)), mg_doors=dict(size=(8.0, 0.8, 9.0)), mg_doors_open=dict(size=(9.5, 4.2, 9.0)), mg_confetti=dict(size=(13.5, 6.5, 12.0)), mg_hit=dict(size=(4.2, 0.6, 4.2)))

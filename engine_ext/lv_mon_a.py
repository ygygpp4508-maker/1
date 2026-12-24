# -*- coding: utf-8 -*-
"""32편 "레벨이 거꾸로 내려가는 용사" 괴물 소품 A (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음, 창작 디자인).

바위 거인  lv_golem / lv_golem_walk / lv_golem_roar / lv_golem_break
자물쇠 문지기  lv_lock / lv_lock_swing / lv_lock_open
kingdom_props 끝에서 BUILDERS / SIZES 에 합쳐 proplib 에서 쓴다 (lv_mon_a_install.py). 다른 편 괴물 파일은 필요 없음.
원점 = 바닥 가운데, 앞 = +y (카메라 쪽), 앞에서 보면 +x 가 화면 왼쪽. 키프레임은 장면 첫 프레임 = 1 기준.
부품은 '기본 자세의 좌표'로 만들고, 마디마다 매 프레임 행렬을 계산해 놓는다 (마디끼리 부모 관계가 없어서 무너지는 장면도 같은 부품으로 이어짐).
"""
import math

import numpy as np
from mathutils import Euler, Matrix, Vector

import game_props as G
import mu_raft as MU
import tw_props as T

_tube, _pivot, _keys, _spline = G._tube, T._pivot, T._keys, MU._spline
TAU = 2 * math.pi

# ------------------------------------------------------------------ 색
ROCK, ROCK2, ROCK3 = "#ab9e88", "#938570", "#beb29c"
MOSS, MOSS2 = "#86ad4c", "#6f963d"
TRUNK, LEAF, LEAF2 = "#7c5636", "#6fae45", "#8cc458"
GLOW, PUPIL, WHITE, DARK, TOOTH = "#ffd23f", "#3a2a1c", "#ffffff", "#3b2f2a", "#efe6d2"
BRASS, BRASS2, BRASS3 = "#dca63c", "#b47e28", "#ecc062"
STEEL, IRON, IRON2, HOLE = "#8f9aa8", "#565d69", "#6d7583", "#33241c"
IVORY = "#fff6e2"


# ------------------------------------------------------------------ 기본 모양
def _smooth(k, V, F, color, rough=0.8, emit=0.0):
    import bmesh
    import bpy
    me = bpy.data.meshes.new("lvtmp")
    me.from_pydata([tuple(map(float, v)) for v in V], [], [tuple(map(int, f)) for f in F])
    bm = bmesh.new()
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return k._ob(bm, color, (0, 0, 0), (0, 0, 0), rough, emit, 0.0, True)


def _e(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def _grid(n, m):
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(1, m - 1) for i in range(n)]
    return F + [(0, n + (i + 1) % n, n + i) for i in range(n)] + [((m - 1) * n + i, (m - 1) * n + (i + 1) % n, m * n) for i in range(n)]


def _dirs(n, m):
    return np.array([(math.sin(math.pi * j / m) * math.cos(TAU * i / n), math.sin(math.pi * j / m) * math.sin(TAU * i / n), math.cos(math.pi * j / m)) for j in range(m + 1) for i in range(n)])


def _ball(k, c, r, color, rough=0.8, emit=0.0, seg=48):
    return _smooth(k, np.array(c) + _dirs(seg, seg // 2) * np.array(r), _grid(seg, seg // 2), color, rough, emit)


def _rock_s(U, seed):
    """둥근 바위의 방향별 반지름 배율: 부드럽게 깎인 넓은 면 몇 개 + 큰 굴곡."""
    rnd = np.random.RandomState(seed)
    N = rnd.normal(size=(11, 3))
    N /= np.linalg.norm(N, axis=1)[:, None]
    H = rnd.uniform(0.84, 0.95, 11)
    q = np.maximum(U @ N.T, 0.05) / H                                         # 면까지 거리의 역수
    s = 1.0 / (1.0 + (q ** 14).sum(1)) ** (1 / 14.0)
    D, ph = rnd.normal(size=(3, 3)) * 1.7, rnd.uniform(0, TAU, 3)
    return s * (1.04 + 0.018 * np.sin(U @ D.T + ph).sum(1))


def _rock(k, c, r, color=ROCK, seed=1, seg=64):
    U = _dirs(seg, seg // 2)
    return _smooth(k, np.array(c) + U * _rock_s(U, seed)[:, None] * np.array(r), _grid(seg, seg // 2), color, 0.92)


def _moss(k, c, r, seed, top=62, off=0.09, tilt=(0, 0), color=MOSS, wave=9):
    """바위 윗면을 덮는 도톰한 이끼. 가장자리는 물결지며 바위 속으로 묻힘. top = 정수리에서 내려오는 각도."""
    n, prof = 72, [(0.0, 1), (0.2, 1), (0.4, 1), (0.58, 1), (0.74, 1), (0.86, 0.96), (0.94, 0.8), (0.985, 0.5), (1.0, 0.1), (1.0, -0.6)]
    rnd = np.random.RandomState(seed + 50)
    ph = rnd.uniform(0, TAU, 3)
    R = Euler((math.radians(tilt[0]), math.radians(tilt[1]), 0)).to_matrix()
    U, O = [], []
    for a, o in prof:
        for i in range(n):
            t = TAU * i / n
            th = math.radians(top + wave * (math.sin(3 * t + ph[0]) + 0.7 * math.sin(5 * t + ph[1]) + 0.4 * math.sin(8 * t + ph[2]))) * a
            U.append(tuple(R @ Vector((math.sin(th) * math.cos(t), math.sin(th) * math.sin(t), math.cos(th)))))
            O.append(o * off)
    U = np.array(U)
    rm = float(np.mean(r))
    V = np.array(c) + U * (_rock_s(U, seed) + np.array(O) / rm)[:, None] * np.array(r)
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(1, len(prof) - 1) for i in range(n)]
    F += [(0, n + (i + 1) % n, n + i) for i in range(n)]
    return _smooth(k, V, [f[::-1] for f in F], color, 0.95)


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


def _lid(k, sg, color):
    """눈꺼풀 껍데기 (눈알 반지름 1 기준). 위아래는 반지름이 달라 겹치지 않음."""
    n, V, F = 56, [], []
    a0 = 1.24 if sg > 0 else 1.19
    b0 = a0 - 0.1
    prof = [(a0 * math.cos(a), a0 * math.sin(a)) for a in np.linspace(math.pi / 2, 0, 14)]
    prof += [(a0 - 0.02, -0.05), (a0 - 0.06, -0.06), (b0 + 0.01, -0.05), (b0, 0.0)] + [(b0 * math.cos(a), b0 * math.sin(a)) for a in np.linspace(0.15, math.pi / 2, 6)]
    for r, z in prof:
        V += [(r * math.cos(TAU * i / n), r * math.sin(TAU * i / n), sg * z) for i in range(n)]
    for j in range(len(prof) - 1):
        F += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    _smooth(k, V, F, color, 0.8)


def _spiral(k, turns=2.1, r1=0.72, w=0.085):
    """눈알 앞면에 붙는 굵은 어질어질 무늬."""
    P, n = [], 70
    for i in range(n + 1):
        t = i / n
        r, a = 0.05 + (r1 - 0.05) * t, TAU * turns * t
        x, z = r * math.cos(a), r * math.sin(a)
        P.append((x, 1.02 * math.sqrt(1 - x * x - z * z), z))
    _tube(k, P, [w * min(1.0, 0.5 + 6 * min(i, n - i) / n) for i in range(n + 1)], PUPIL, 12, 0.6)


def _arc(k, el0, el1, color=PUPIL, w=0.11, half=54):
    """감은 눈의 굵은 선."""
    P = []
    for i in range(33):
        u = 2 * i / 32 - 1
        az, el = math.radians(half * u), math.radians(el0 + (el1 - el0) * u * u)
        P.append((1.27 * math.cos(el) * math.sin(az), 1.27 * math.cos(el) * math.cos(az), 1.27 * math.sin(el)))
    _tube(k, P, [w * min(1.0, 0.45 + 5 * min(i, 32 - i) / 32) for i in range(33)], color, 14, 0.6)


# ------------------------------------------------------------------ 행렬 도우미
def _M(loc=(0, 0, 0), rot=(0, 0, 0)):
    return Matrix.Translation(loc) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4()


class _Rig:
    """이름 → (기본 자리, 만드는 함수). key(f, {이름: 행렬}) 로 프레임마다 놓고 done() 에서 키를 넣음."""

    def __init__(self, k):
        self.k, self.J, self.org, self.ch = k, {}, {}, {}

    def add(self, name, org, fn):
        self.org[name] = org
        self.J[name] = _pivot(self.k, "lvj_" + name, org, lambda kk: _pivot(kk, "lvo_" + name, tuple(-v for v in org), fn))

    def sub(self, kk, name, loc, fn, **kw):
        self.J[name] = _pivot(kk, "lvs_" + name, loc, fn, **kw)

    def put(self, name, attr, f, v):
        self.ch.setdefault((name, attr), []).append((f, tuple(v)))

    def mat(self, name, f, m):
        loc, q, _ = m.decompose()
        s = self.ch.get((name, "rotation_euler"))
        e = q.to_euler("XYZ", Euler([math.radians(a) for a in s[-1][1]])) if s else q.to_euler("XYZ")
        self.put(name, "location", f, loc)
        self.put(name, "rotation_euler", f, [math.degrees(a) for a in e])

    def done(self, cyc):
        for (n, attr), seq in self.ch.items():
            rot = attr == "rotation_euler"
            if all(max(abs(a - b) for a, b in zip(v, seq[0][1])) < 1e-6 for _, v in seq):
                v = seq[0][1]
                setattr(self.J[n], attr, tuple(math.radians(a) for a in v) if rot else v)
            else:
                _keys(self.J[n], attr, seq, "LINEAR", cyc=cyc, deg=rot)


def _blend(a, b, t):
    return {q: tuple(x + (y - x) * t for x, y in zip(a[q], b[q])) for q in a}


def _track(f, *P):
    """(프레임, 자세) 목록 사이를 부드럽게 잇는 값."""
    if f <= P[0][0]:
        return P[0][1]
    for (f0, a), (f1, b) in zip(P, P[1:]):
        if f <= f1:
            return _blend(a, b, _e((f - f0) / (f1 - f0)))
    return P[-1][1]


# ================================================================== 바위 거인
PEL, CHE, HED, JAW = (0, 0, 2.9), (0, 0, 3.5), (0, 0.35, 5.75), (0, 0.35, 5.75)
SHO, ELB, HIPX, ANK = (2.62, 0.1, 5.35), (2.98, 0.2, 3.75), 1.45, (1.5, 0.1, 0.9)
GEYE, GER = (0.74, 1.98, 6.42), 0.43


def _tree(k):
    _tube(k, _spline([(0.1, -0.1, 7.3), (0.05, -0.12, 7.75), (0.16, -0.1, 8.25)], 8), [0.24 - 0.1 * i / 16 for i in range(17)], TRUNK, 18, 0.9)
    for x, y, z, r, c, s in ((0.14, -0.1, 8.62, 0.62, LEAF, 3), (0.62, 0.02, 8.4, 0.42, LEAF2, 4), (-0.32, 0.06, 8.38, 0.44, LEAF2, 5), (0.16, 0.36, 8.36, 0.38, LEAF, 6)):
        _rock_leaf(k, (x, y, z), r, c, s)


def _rock_leaf(k, c, r, color, seed):
    U = _dirs(40, 20)
    D = np.random.RandomState(seed).normal(size=(4, 3)) * 2.6
    _smooth(k, np.array(c) + U * (r * (1 + 0.035 * np.sin(U @ D.T).sum(1)))[:, None], _grid(40, 20), color, 0.9)


def _golem_parts(g, dizzy):
    k = g.k

    def pel(q):
        _rock(q, (0, 0, 2.75), (2.15, 1.7, 1.2), ROCK2, 21)

    def che(q):
        _rock(q, (0, -0.05, 4.45), (2.75, 2.0, 1.62), ROCK, 7, 80)
        _moss(q, (0, -0.05, 4.45), (2.75, 2.0, 1.62), 7, 58, 0.1, (12, 0), MOSS)
        _rock(q, (0.95, 1.5, 3.85), (0.75, 0.5, 0.55), ROCK3, 33, 40)                          # 배에 박힌 둥근 돌 둘
        _rock(q, (-0.55, 1.62, 3.55), (0.55, 0.42, 0.42), ROCK2, 34, 40)

    def hed(q):
        _rock(q, (0, 0.42, 6.55), (1.95, 1.62, 1.2), ROCK3, 11, 80)
        _moss(q, (0, 0.42, 6.55), (1.95, 1.62, 1.2), 11, 50, 0.1, (14, 0), MOSS2, 8)
        _tree(q)
        _ball(q, (0, 0.72, 5.72), (1.32, 1.12, 0.44), HOLE, 0.9, seg=48)                          # 입안
        _ball(q, (0, 2.02, 6.02), (0.34, 0.26, 0.24), ROCK, 0.92, seg=32)                         # 코
        for s in (-1, 1):
            _rock(q, (s * 0.78, 1.72, 5.86), (0.72, 0.42, 0.3), ROCK3, 41 + s, 40)                     # 윗입술 돌

            def eye(z):
                _ball(z, (0, 0, 0), (1, 0.95, 1), GLOW, 0.4, 0.7, seg=56)
                g.sub(z, "gi%d" % s, (0, 0, 0), lambda y: (_ball(y, (0, 0.6, 0), (0.44, 0.47, 0.5), PUPIL, 0.3, seg=40), _ball(y, (0.16, 1.03, 0.2), (0.13, 0.07, 0.13), WHITE, 0.3, 0.8, seg=20)))
                if dizzy:
                    g.sub(z, "gs%d" % s, (0, 0, 0), _spiral)
                g.sub(z, "gu%d" % s, (0, 0, 0), lambda y: _lid(y, 1, ROCK2))
                g.sub(z, "gd%d" % s, (0, 0, 0), lambda y: _lid(y, -1, ROCK2))
            _pivot(q, "geye", (s * GEYE[0], GEYE[1] - 0.3, GEYE[2]), eye, rot=(0, 0, -s * 10), scale=GER)
            g.sub(q, "gb%d" % s, (s * GEYE[0], GEYE[1] - 0.05, 7.02), lambda y: _rock(y, (0, 0, 0), (0.7, 0.42, 0.25), ROCK2, 51 + s, 40))

    def jaw(q):
        _rock(q, (0, 0.72, 5.36), (1.5, 1.24, 0.46), ROCK2, 15, 64)
        for s in (-1, 1):
            _ball(q, (s * 0.7, 1.56, 5.72), (0.2, 0.17, 0.27), TOOTH, 0.6, seg=28)
    g.add("pel", PEL, pel), g.add("che", CHE, che), g.add("hed", HED, hed), g.add("jaw", JAW, jaw)
    for s in (-1, 1):
        def sho(q):
            _rock(q, (s * 2.72, 0, 5.3), (0.98, 1.05, 0.9), ROCK2, 61 + s)
            _moss(q, (s * 2.72, 0, 5.3), (0.98, 1.05, 0.9), 61 + s, 62, 0.08, (8, s * 14), MOSS2)

        def fist(q):
            _rock(q, (s * 3.04, 0.35, 2.75), (0.98, 1.0, 1.12), ROCK, 81 + s)
            _moss(q, (s * 3.04, 0.35, 2.75), (0.98, 1.0, 1.12), 81 + s, 44, 0.08, (-10, s * 30), MOSS)
            for i in range(3):
                _rock(q, (s * (2.5 + 0.52 * i), 0.82, 1.78), (0.33, 0.42, 0.4), ROCK3, 91 + i, 36)
            _rock(q, (s * 2.22, 0.8, 2.5), (0.32, 0.4, 0.44), ROCK3, 95, 36)

        def foot(q):
            _rock(q, (s * 1.5, 0.2, 0.66), (1.12, 1.35, 0.72), ROCK, 71 + s)
            for i in (-1, 0, 1):
                _rock(q, (s * 1.5 + 0.58 * i, 1.34 - 0.1 * abs(i), 0.36), (0.32, 0.34, 0.33), ROCK3, 101 + i, 36)
        g.add("sho%d" % s, (s * 2.62, 0.1, 5.35), sho)
        g.add("arm%d" % s, (s * SHO[0], SHO[1], SHO[2]), lambda q: _rock(q, (s * 2.92, 0.12, 4.35), (0.72, 0.74, 0.84), ROCK3, 64 + s, 48))
        g.add("fist%d" % s, (s * ELB[0], ELB[1], ELB[2]), fist)
        g.add("shin%d" % s, (s * 1.45, 0.05, 1.72), lambda q: _rock(q, (s * 1.45, 0.05, 1.72), (0.86, 0.88, 0.78), ROCK3, 67 + s, 48))
        g.add("foot%d" % s, (s * 1.5, 0.1, 0.1), foot)


# body = 몸 전체 (옮김), lean = 몸 기울기, che/hed/jaw = 도, a1/a2 = 화면 왼팔·오른팔 (앞으로, 옆으로, 팔꿈치 앞으로), f1/f2 = 발 (앞뒤, 위, 발끝 듦)
# lid = (위, 아래 각), iris = (좌우, 위아래, 크기), brow = (올림, 기울기 + 화남)
G0 = dict(body=(0, 0, 0), lean=(0, 0, 0), che=(0, 0, 0), hed=(0, 0, 0), hz=(0,), jaw=(0,), a1=(6, 8, 14), a2=(6, 8, 14), f1=(0, 0, 0), f2=(0, 0, 0), lid=(52, -60), iris=(0, 0, 1), brow=(0, 9), tree=(0,))
GROAR = dict(G0, body=(0, -0.1, 0.1), lean=(6, 0, 0), che=(7, 0, 0), hed=(9, 0, 0), hz=(0.18,), jaw=(-25,), a1=(18, 128, 22), a2=(18, 128, 22), lid=(66, -70), iris=(0, 0, 0.8), brow=(0.06, 24))


def _gpose(kind, f):
    u, v = (f - 1) / 48 % 1.0, (f - 1) / 24 % 1.0
    if kind == "idle":
        b = 0.5 - 0.5 * math.cos(TAU * u)
        s = math.sin(TAU * u)
        p = dict(G0, body=(0, 0, -0.05 + 0.1 * b), che=(1.6 * b, 0.8 * s, 0), hed=(-1.5 * b, 0, 3 * s), hz=(0.06 * b,), a1=(6 + 2 * s, 8 + 4 * b, 14 + 3 * b), a2=(6 + 2 * s, 8 + 4 * b, 14 + 3 * b), jaw=(-3 * b,), iris=(6 * s, 0, 1), tree=(4 * math.sin(TAU * 2 * u + 0.6),))
        d = abs(f - 31)
        if d < 3.5:
            t = _e(1 - d / 3.5)
            p["lid"] = (52 - 62 * t, -60 + 44 * t)
        return p
    if kind == "walk":
        a, c = math.sin(TAU * v), math.cos(TAU * v)

        def foot(w):                                                          # 앞 반: 땅을 딛고 뒤로 밀기, 뒤 반: 들어 앞으로
            if w < 0.5:
                return (1.0 - 4 * w, 0.0, 0.0)
            t = (w - 0.5) * 2
            return (-1.0 + 2.0 * _e(t), 0.85 * math.sin(math.pi * t) ** 1.2, 14 * math.sin(TAU * t) * (0.6 if t > 0.5 else 1) * -1)
        imp = math.exp(-((v % 0.5) * 24 / 2.6) ** 2) + math.exp(-(((v % 0.5) - 0.5) * 24 / 1.2) ** 2)      # 쿵 디딜 때 눌림
        bx = 0.3 * math.sin(TAU * (v + 0.02))
        return dict(G0, body=(bx, 0.1, 0.16 - 0.26 * imp), lean=(-9, 3.5 * a, 0), che=(-3, 2 * a, 9 * c), hed=(8 + 3 * imp, -4 * a, -7 * c), hz=(-0.06 * imp,), jaw=(-8 - 5 * imp,),
                    a1=(12 - 34 * c, 14, 34), a2=(12 + 34 * c, 14, 34), f1=foot(v), f2=foot((v + 0.5) % 1.0), lid=(58, -64), brow=(0, 17 - 3 * imp), tree=(12 * math.sin(TAU * 2 * v + 0.9),))
    if kind == "roar":
        wind = dict(G0, body=(0, 0, -0.22), lean=(-7, 0, 0), che=(-6, 0, 0), hed=(-6, 0, 0), hz=(-0.08,), a1=(24, 14, 46), a2=(24, 14, 46), lid=(24, -40), brow=(-0.08, 22))
        over = dict(GROAR, a1=(14, 138, 14), a2=(14, 138, 14), hed=(13, 0, 0), jaw=(-29,), body=(0, -0.12, 0.16))
        p = dict(_track(f, (1, G0), (5, wind), (11, over), (14, GROAR)))
        j = math.sin(f * 1.9) * _e((f - 8) / 2) * (1 - _e((f - 13) / 3))
        p["hed"] = (p["hed"][0], 0, 2.2 * j)
        p["tree"] = (14 * math.sin(f * 1.1) * _e((f - 4) / 4) * (1 - _e((f - 11) / 5)),)
        return p
    # 맞는 순간: 1 기본 → 4 뒤로 젖혀짐 → 9 비틀
    hit = dict(G0, body=(0, -0.9, 0.12), lean=(15, 0, 0), che=(12, 0, 0), hed=(16, 0, 0), a1=(52, 40, 20), a2=(52, 40, 20), f1=(0.5, 0.25, 20), f2=(0.2, 0, 10), jaw=(-24,), lid=(84, -84), iris=(0, 0, 0.6), brow=(0.16, -16), tree=(-22,))
    wob = dict(G0, body=(0, -1.6, -0.1), lean=(5, 5, 0), che=(4, -3, 0), hed=(6, 8, 0), a1=(20, 56, 10), a2=(20, 60, 10), f1=(-1.6, 0, 0), f2=(-1.7, 0, 0), jaw=(-16,), lid=(84, -84), iris=(0, 0, 0.6), brow=(0.16, -20), tree=(16,))
    return _track(f, (1, G0), (4, hit), (9, wob))


def _golem_fk(p):
    """자세 값 → 마디별 행렬."""
    B = _M(p["body"])
    P = B @ _M(PEL, p["lean"])
    C = P @ _M(Vector(CHE) - Vector(PEL), p["che"])
    H = C @ _M(Vector(HED) - Vector(CHE) + Vector((0, 0, p["hz"][0])), p["hed"])
    R = {"pel": P, "che": C, "hed": H, "jaw": H @ _M((0, 0, 0), (p["jaw"][0], 0, 0))}
    for s, a, f in ((1, p["a1"], p["f1"]), (-1, p["a2"], p["f2"])):
        o = Vector((s * SHO[0], SHO[1], SHO[2])) - Vector(CHE)
        up = max(0.0, a[1] - 60) / 70
        S = C @ _M(o + Vector((-s * 0.1 * up, 0, 0.32 * up)), (0.35 * a[0], -s * 0.35 * a[1], 0))
        A = C @ _M(o + Vector((-s * 0.1 * up, 0, 0.32 * up)), (0, 0, 0)) @ Matrix.Rotation(math.radians(-s * a[1]), 4, "Y") @ Matrix.Rotation(math.radians(a[0]), 4, "X")
        R["sho%d" % s], R["arm%d" % s] = S, A
        R["fist%d" % s] = A @ _M((s * (ELB[0] - SHO[0]), ELB[1] - SHO[1], ELB[2] - SHO[2]), (a[2], s * 0.12 * a[1], 0))
        F = _M((s * 1.5, 0.1 + f[0], 0.1 + f[1]), (f[2], 0, 0))
        R["foot%d" % s] = F
        top, bot = P @ Vector((s * 1.3, 0, -0.55)), F @ Vector((0, -0.05, 0.95))
        d = top - bot
        R["shin%d" % s] = Matrix.Translation((top + bot) / 2) @ Vector((0, 0, 1)).rotation_difference(d).to_matrix().to_4x4()
    return R


# 무너진 뒤 자리: (x, y, z), 회전, 떨어지기 시작 프레임, 닿는 프레임, 튀는 높이
PILE = {"che": ((-0.2, -2.3, 0.72), (6, -9, 14), 9, 14, 0.22), "pel": ((2.55, -3.1, 1.3), (18, 62, 30), 8, 13, 0.25),
        "hed": ((0.25, -1.75, 2.72), (-5, 11, -7), 9.5, 17, 0.42),
        "sho1": ((1.95, 0.05, 0.92), (30, 24, 40), 10, 15, 0.4), "sho-1": ((-1.75, 0.1, 0.94), (-24, -30, -50), 10.5, 16, 0.45),
        "arm1": ((3.9, -1.0, 0.95), (80, 20, 40), 9, 14, 0.35), "arm-1": ((-3.75, -0.75, 0.9), (70, -30, -30), 9.5, 15, 0.35),
        "fist1": ((3.35, -1.75, 2.5), (64, 34, 10), 8, 13.5, 0.3), "fist-1": ((-2.65, -2.7, 1.95), (30, -62, -14), 8.5, 14, 0.3),
        "shin1": ((0.35, 0.55, 0.74), (50, 30, 0), 10, 14, 0.25), "shin-1": ((-3.55, -2.9, 0.74), (40, 60, 10), 10, 15, 0.3),
        "foot1": ((1.6, -4.4, 0.1), (0, 0, -28), 9, 13, 0.2), "foot-1": ((-1.9, -4.3, 0.1), (0, 0, 34), 9.5, 14, 0.2)}


def _build_golem(k, kind):
    N, cyc, dz = {"idle": 48, "walk": 24, "roar": 16, "break": 24}[kind], kind in ("idle", "walk"), kind == "break"
    g = _Rig(k)
    _golem_parts(g, dz)
    R9 = _golem_fk(_gpose("break", 9)) if dz else None
    for f in range(1, N + (2 if cyc else 1)):
        p = _gpose(kind, (f - 1) % N + 1 if cyc else f)
        R = _golem_fk(p)
        if dz:
            for n, (loc, rot, t0, t1, h) in PILE.items():
                if f <= t0:
                    continue
                A = _golem_fk(_gpose("break", t0))[n] if t0 < 9 else R9[n]
                B = _M(loc, rot)
                t = (f - t0) / (t1 - t0)
                s = min(1.0, t)
                z = A.translation.z + (B.translation.z - A.translation.z) * s ** 2
                if t > 1:                                                     # 두 번 튀고 멈춤
                    w = (f - t1) / 4.0
                    z += h * (4 * w * (1 - w) if w < 1 else (0.3 * 4 * (w - 1) / 0.7 * (1 - (w - 1) / 0.7) if w < 1.7 else 0))
                e = 1 - (1 - s) ** 1.4
                xy = A.translation.lerp(B.translation, e)
                R[n] = Matrix.Translation((xy.x, xy.y, z)) @ A.to_quaternion().slerp(B.to_quaternion(), e).to_matrix().to_4x4()
            if f > PILE["hed"][2]:
                j = -16 + 8 * _e((f - 14) / 6)
                R["jaw"] = R["hed"] @ _M((0, 0, 0), (j, 0, 0))
        for n, m in R.items():
            g.mat(n, f, m)
        z = _e((f - 15) / 2) if dz else 0.0
        for s in (-1, 1):
            a, b = p["lid"]
            if dz:
                a, b = a + (58 - a) * _e((f - 14) / 4), b + (-62 - b) * _e((f - 14) / 4)
                g.put("gs%d" % s, "scale", f, (1.0 if z >= 0.5 else 0.0,) * 3)
            g.put("gu%d" % s, "rotation_euler", f, (a, 0, 0)), g.put("gd%d" % s, "rotation_euler", f, (b, 0, 0))
            i = p["iris"][2] if z < 0.5 else 0.0
            g.put("gi%d" % s, "rotation_euler", f, (p["iris"][1], 0, -p["iris"][0] + s * 7)), g.put("gi%d" % s, "scale", f, (i, 1 if i else 0, i))
            up, tl = p["brow"]
            g.put("gb%d" % s, "location", f, (s * GEYE[0], GEYE[1] - 0.05 - 0.4 * max(0, up), 7.02 + up)), g.put("gb%d" % s, "rotation_euler", f, (0, -s * tl, -s * 14))
    g.done(cyc)
    if dz:                                                                    # 어질어질 무늬만 끝까지 돈다 (24 프레임에 한 바퀴)
        for s in (-1, 1):
            _keys(g.J["gs%d" % s], "rotation_euler", [(f, (0, -s * 15 * (f - 1), 0)) for f in range(1, 26)], "LINEAR", cyc=True, deg=True)


# ================================================================== 자물쇠 문지기
LR, LC, LP = (2.6, 1.4, 2.35), (0, 0, 3.55), 5.0                              # 몸통 반지름·가운데·네모난 정도
LEYE, LER, LSH = (0.98, 1.22, 4.5), 0.56, (2.62, 0.15, 4.35)
PITCH, NLINK = 0.62, 5


def _box_pt(U, R=LR, p=LP):
    return U / (np.abs(U) ** p).sum(1)[:, None] ** (1 / p) * np.array(R)


def _band(k, z, r, color, grow=0.03):
    """몸통을 한 바퀴 두르는 굵은 테."""
    h = (1 - abs((z - LC[2]) / LR[2]) ** LP) ** (1 / LP)
    P = []
    for i in range(121):
        t = TAU * i / 120
        c, s = math.cos(t), math.sin(t)
        q = (abs(c) ** LP + abs(s) ** LP) ** (-1 / LP)
        P.append(((LR[0] * h + grow) * c * q, (LR[1] * h + grow) * s * q, z))
    _tube(k, P, r, color, 16, 0.4)


def _keyhole(grow, zc=3.05):
    O = []
    a0 = math.radians(-52)
    for i in range(33):
        a = a0 + (math.pi - 2 * a0) * i / 32
        O.append(((0.5 + grow) * math.cos(a), zc + 0.42 + (0.5 + grow) * math.sin(a)))
    w = 0.56 + grow
    B = [(-0.4 - 0.8 * grow, zc - 0.35), (-w + 0.04, zc - 0.78 - 0.5 * grow), (-w + 0.12, zc - 0.88 - grow), (0, zc - 0.92 - grow), (w - 0.12, zc - 0.88 - grow), (w - 0.04, zc - 0.78 - 0.5 * grow), (0.4 + 0.8 * grow, zc - 0.35)]
    return O + B


def _link(k):
    """쇠사슬 한 칸 (z 방향, 길이 약 1.0)."""
    P = []
    for i in range(41):
        t = TAU * i / 40
        P.append((0.27 * math.cos(t), 0, 0.27 * math.sin(t) + (0.21 if math.sin(t) > 0 else -0.21) * min(1, abs(math.sin(t)) * 3)))
    _tube(k, P, 0.135, STEEL, 14, 0.35)


def _lock_parts(g):
    def body(q):
        U = _dirs(112, 72)
        _smooth(q, np.array(LC) + _box_pt(U), _grid(112, 72), BRASS, 0.38)
        _band(q, 1.95, 0.2, BRASS2), _band(q, 5.32, 0.2, BRASS2)
        _pivot(q, "rim", (0, 1.4, 0), lambda z: _puff(z, _keyhole(0.2), 0.26, BRASS3, 0.4))                      # 열쇠 구멍 테 = 입술
        g.sub(q, "mouth", (0, 1.49, 3.05), lambda z: _puff(z, [(x, y - 3.05) for x, y in _keyhole(0.0)], 0.24, HOLE, 0.8))
        for s in (-1, 1):
            _ball(q, (s * 1.95, 1.36, 2.5), (0.22, 0.12, 0.22), BRASS3, 0.35, seg=28)                      # 큰 못머리
            _ball(q, (s * 1.8, 1.34, 3.5), (0.34, 0.09, 0.2), "#e88a5a", 0.6, seg=32)                       # 볼
            _tube(q, [(s * 1.4 + 0.72 * math.cos(TAU * i / 40), 0.72 * math.sin(TAU * i / 40), 5.86) for i in range(41)], 0.16, BRASS2, 14, 0.4)
            _tube(q, [(s * 2.44, 0.15, 4.35), (s * 2.86, 0.15, 4.35)], [0.52, 0.44], BRASS2, 32, 0.4)

            def eye(z):
                _ball(z, (0, 0, 0), (1, 0.8, 1), IVORY, 0.3, 0.05, seg=56)
                g.sub(z, "li%d" % s, (0, 0, 0), lambda y: (_ball(y, (0, 0.42, 0), (0.5, 0.46, 0.56), PUPIL, 0.3, seg=40), _ball(y, (0.17, 0.85, 0.22), (0.14, 0.07, 0.14), WHITE, 0.3, 0.8, seg=20)))
                g.sub(z, "lu%d" % s, (0, 0, 0), lambda y: _lid(y, 1, BRASS3))
                g.sub(z, "ld%d" % s, (0, 0, 0), lambda y: _lid(y, -1, BRASS3))
                g.sub(z, "lc%d" % s, (0, 0, 0), lambda y: _arc(y, -34, -8))
            _pivot(q, "leye", (s * LEYE[0], LEYE[1], LEYE[2]), eye, rot=(0, 0, -s * 6), scale=LER)
            g.sub(q, "lb%d" % s, (0, 0, 0), lambda y: _tube(y, _spline([(-0.62, 0, -0.04), (-0.25, 0.03, 0.04), (0.25, 0.03, 0.04), (0.62, 0, -0.04)], 6), [0.1 + 0.08 * math.sin(math.pi * i / 18) for i in range(19)], IRON, 16, 0.5))

    def shackle(q):
        P = [(-1.4, 0, 4.7), (-1.4, 0, 5.6), (-1.4, 0, 6.5)] + [(1.4 * -math.cos(math.pi * i / 24), 0, 6.55 + 1.28 * math.sin(math.pi * i / 24)) for i in range(25)] + [(1.4, 0, 6.4), (1.4, 0, 5.78), (1.4, 0, 5.62), (1.4, 0, 5.56)]
        _tube(q, P, [0.42] * (len(P) - 2) + [0.36, 0.2], STEEL, 32, 0.28)
    g.add("body", (0, 0, 1.25), body), g.add("shk", (-1.4, 0, 5.6), shackle)
    for s in (-1, 1):
        def foot(q):
            _ball(q, (s * 1.25, 0.3, 0.42), (0.86, 1.15, 0.46), IRON, 0.5, seg=48)
            _tube(q, [(s * 1.25, 0.0, 0.5), (s * 1.25, 0.0, 1.0), (s * 1.25, 0, 1.55)], [0.62, 0.56, 0.56], BRASS2, 32, 0.4)
        g.add("lf%d" % s, (s * 1.25, 0, 0), foot)
        for i in range(NLINK):
            g.add("ln%d_%d" % (s, i), (0, 0, 0), _link)

        def weight(q):
            _ball(q, (0, 0, -0.95), (0.98, 0.98, 0.98), IRON, 0.45, seg=56)
            _tube(q, [(1.0 * math.cos(TAU * i / 60), 1.0 * math.sin(TAU * i / 60), -0.95) for i in range(61)], 0.13, IRON2, 14, 0.4)
            _tube(q, [(0, 0, -0.2), (0, 0, 0.1)], [0.4, 0.3], IRON2, 28, 0.4)
        g.add("wt%d" % s, (0, 0, 0), weight)


# c1/c2 = 화면 왼팔·오른팔 사슬: (첫 마디 방위, 올림, 끝 마디 방위, 올림). 방위 0 = 바깥 옆, 90 = 앞, -90 = 뒤. 올림 -90 = 아래로
L0 = dict(body=(0, 0, 0), rot=(0, 0, 0), sq=(1, 1), c1=(20, -30, 20, -88), c2=(20, -30, 20, -88), f1=(0, 0, 0, 0), f2=(0, 0, 0, 0), shk=(0, 0, 0), lid=(44, -56), iris=(0, 0, 1), brow=(0, 14), mouth=(1, 1))


def _lpose(kind, f):
    u = (f - 1) / 48 % 1.0
    if kind == "idle":
        s, b = math.sin(TAU * u), 0.5 - 0.5 * math.cos(TAU * 2 * u)
        p = dict(L0, body=(0.1 * s, 0, 0.05 * b), rot=(0, 1.8 * s, 2.5 * s), sq=(1 - 0.012 * b, 1 + 0.018 * b), c1=(20, -30 + 3 * s, 20 + 10 * s, -86 + 5 * math.sin(TAU * u - 0.8)), c2=(20, -30 - 3 * s, 20 - 10 * s, -86 - 5 * math.sin(TAU * u - 0.8)),
                 iris=(16 * _e((f - 8) / 4) * (1 - _e((f - 18) / 4)) - 16 * _e((f - 26) / 4) * (1 - _e((f - 38) / 4)), 0, 1), mouth=(1, 1 + 0.05 * b))
        d = abs(f - 23)
        if d < 3.5:
            t = _e(1 - d / 3.5)
            p["lid"] = (44 - 58 * t, -56 + 38 * t)
        return p
    if kind == "swing":                                                       # 화면 왼팔을 뒤로 크게 빼었다가 앞을 휩쓸어 반대쪽까지
        wind = dict(L0, body=(0.25, -0.2, -0.1), rot=(3, 4, 34), c1=(-34, 24, -62, 34), c2=(44, -20, 50, -62), f1=(0, -0.45, 0, -14), lid=(30, -44), brow=(-0.06, 24), iris=(-10, 0, 0.9), mouth=(1.1, 0.8))
        mid = dict(L0, body=(0, 0.25, -0.05), rot=(-6, 0, -4), c1=(66, 6, 34, 16), c2=(8, 0, 0, -30), f1=(0, 0.25, 0.12, 0), lid=(58, -62), brow=(0, 26), iris=(0, 0, 0.9), mouth=(1.15, 1.18))
        end = dict(L0, body=(-0.3, 0.3, -0.12), rot=(-5, -5, -40), c1=(84, -4, 136, 2), c2=(-34, 8, -44, -8), f1=(0, 0.6, 0, 0), lid=(58, -62), brow=(0, 26), iris=(6, 0, 0.9), mouth=(1.15, 1.18))
        rest = dict(end, body=(-0.24, 0.24, -0.08), rot=(-4, -4, -34), c1=(80, -22, 118, -42), c2=(-20, -10, -30, -46))
        if f <= 6:
            return _track(f, (1, L0), (6, wind))
        if f <= 8.5:
            t = ((f - 6) / 2.5) ** 1.5
            return _blend(wind, mid, t)
        if f <= 11:
            t = 1 - (1 - (f - 8.5) / 2.5) ** 1.6
            return _blend(mid, end, t)
        return _track(f, (11, end), (16, rest))
    # 열림: 1~4 흔들, 5~8 고리가 철컥 튀어 오름, 9~20 스르르 주저앉음, 21~24 고개 숙여 잠듦
    jolt = dict(L0, body=(0, -0.15, 0.1), rot=(5, 0, 0), lid=(84, -84), iris=(0, 0, 0.6), brow=(0.2, -10), mouth=(0.8, 1.1), c1=(20, -14, 20, -70), c2=(20, -14, 20, -70), sq=(1.02, 0.97))
    pop = dict(jolt, body=(0, 0, 0.22), rot=(0, 0, 0), shk=(1.0, 34, -12), sq=(0.96, 1.05), c1=(20, 10, 20, -56), c2=(20, 10, 20, -56))
    pop2 = dict(pop, body=(0, 0, 0.0), shk=(0.88, 40, -9), sq=(1, 1), lid=(30, -50), brow=(0.1, -14), iris=(0, -8, 0.9), mouth=(0.9, 0.9), c1=(20, -18, 20, -74), c2=(20, -18, 20, -74))
    sink = dict(pop2, body=(0, -0.1, -1.0), rot=(-6, 4, 0), shk=(0.86, 42, -9), sq=(1.04, 0.95), lid=(-14, -20), brow=(0.04, -14), mouth=(0.72, 0.62), c1=(34, -34, 40, -52), c2=(24, -34, 30, -52), f1=(0.5, 0.75, 0, 0), f2=(0.5, 0.75, 0, 0))
    slp = dict(sink, body=(0, -0.05, -1.06), rot=(-9, 6, 0), sq=(1.02, 0.98), c1=(40, -30, 48, -26), c2=(30, -30, 38, -26))
    return _track(f, (1, L0), (3, jolt), (4.5, dict(jolt, sq=(1.03, 0.95), body=(0, -0.05, -0.05))), (7, pop), (10, pop2), (19, sink), (24, slp))


def _dir(s, az, el):
    a, e = math.radians(az), math.radians(el)
    return Vector((s * math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))


def _lock_fk(p):
    B = _M(Vector((0, 0, 1.25)) + Vector(p["body"]), p["rot"])
    R = {"body": B}
    sx, sz = p["sq"]
    K = B @ Matrix.Diagonal((sx, sx, sz, 1))
    h, yaw, tilt = p["shk"]
    R["shk"] = Matrix.Translation(K @ Vector((-1.4, 0, 5.6 - 1.25 + h))) @ (B.to_quaternion().to_matrix().to_4x4() @ _M((0, 0, 0), (0, tilt, yaw)))
    for s, c, f in ((1, p["c1"], p["f1"]), (-1, p["c2"], p["f2"])):
        R["lf%d" % s] = _M((s * (1.25 + f[0]), f[1], f[2]), (f[3], 0, -s * 22 * f[0]))
        q = K @ Vector((s * (LSH[0] + 0.2), LSH[1], LSH[2] - 1.25))
        yq = Euler((0, 0, math.radians(p["rot"][2]))).to_matrix()
        prev = None
        for i in range(NLINK + 1):
            t = i / NLINK
            d = yq @ _dir(s, c[0] + (c[2] - c[0]) * t, c[1] + (c[3] - c[1]) * t ** 0.8)
            rad = 1.93 if i == NLINK else 0.3                                    # 바닥을 뚫지 않게 마디마다 들어 올림
            zmin = 0.3
            if (q + d * (PITCH if i < NLINK else 0.95)).z < (0.98 if i == NLINK else zmin):
                need = ((0.98 if i == NLINK else zmin) - q.z) / (PITCH if i < NLINK else 0.95)
                need = max(-1.0, min(1.0, need))
                hz = Vector((d.x, d.y, 0))
                hz = hz.normalized() if hz.length > 1e-3 else yq @ _dir(s, c[2], 0)
                d = hz * math.sqrt(1 - need * need) + Vector((0, 0, need))
            del rad
            z = -d                                                           # 기본 모양은 아래로 매달림
            side = yq @ Vector((0, 1, 0)) if prev is None else prev
            y = side - z * side.dot(z)
            y = y.normalized() if y.length > 1e-3 else z.orthogonal().normalized()
            prev = y
            m = Matrix((y.cross(z), y, z)).transposed().to_4x4()
            if i < NLINK:
                R["ln%d_%d" % (s, i)] = Matrix.Translation(q + d * PITCH * 0.5) @ m @ Matrix.Rotation(math.radians(90 * (i % 2)), 4, "Z")
                q = q + d * PITCH
            else:
                R["wt%d" % s] = Matrix.Translation(q + d * 0.02) @ m
    return R


def _build_lock(k, kind):
    N, cyc = {"idle": 48, "swing": 16, "open": 24}[kind], kind == "idle"
    g = _Rig(k)
    _lock_parts(g)
    for f in range(1, N + (2 if cyc else 1)):
        p = _lpose(kind, (f - 1) % N + 1 if cyc else f)
        for n, m in _lock_fk(p).items():
            g.mat(n, f, m)
        g.put("body", "scale", f, (p["sq"][0], p["sq"][0], p["sq"][1]))
        g.put("mouth", "scale", f, (p["mouth"][0], 1, p["mouth"][1]))
        for s in (-1, 1):
            a, b = p["lid"]
            g.put("lu%d" % s, "rotation_euler", f, (a, 0, 0)), g.put("ld%d" % s, "rotation_euler", f, (b, 0, 0))
            g.put("lc%d" % s, "scale", f, (1.0 if a < -6 else 0.0,) * 3)
            i = p["iris"][2]
            g.put("li%d" % s, "rotation_euler", f, (p["iris"][1], 0, -p["iris"][0] + s * 4)), g.put("li%d" % s, "scale", f, (i, 1, i))
            up, tl = p["brow"]
            g.put("lb%d" % s, "location", f, (s * LEYE[0], LEYE[1] + 0.52 - 0.5 * max(0, up), 5.02 + up)), g.put("lb%d" % s, "rotation_euler", f, (0, -s * tl, -s * 8))
    g.done(cyc)


# ------------------------------------------------------------------ 목록
KINDS = dict(lv_golem=("g", "idle"), lv_golem_walk=("g", "walk"), lv_golem_roar=("g", "roar"), lv_golem_break=("g", "break"),
             lv_lock=("l", "idle"), lv_lock_swing=("l", "swing"), lv_lock_open=("l", "open"))
LEN = dict(lv_golem=48, lv_golem_walk=24, lv_golem_roar=16, lv_golem_break=24, lv_lock=48, lv_lock_swing=16, lv_lock_open=24)
NAMES = list(KINDS)


def _maker(name):
    def b(k):
        w, kind = KINDS[name]
        (_build_golem if w == "g" else _build_lock)(k, kind)
    b.__doc__ = b.__name__ = name
    return b


BUILDERS = {n: _maker(n) for n in NAMES}
SIZES = {n: dict(size=(8.2, 4.5, 9.2)) for n in NAMES}

# -*- coding: utf-8 -*-
"""32편 "레벨이 거꾸로 내려가는 용사" 괴물 B: 늪 두꺼비, 얼음 새 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).
완전 오리지널: 실제 게임·애니·영화의 괴물을 닮지 않은 창작 디자인. 반투명 재질 없음.

yg_mon.py 와 같은 방식: kingdom_props 끝에서 BUILDERS / SIZES 에 합쳐 proplib 에서 쓴다 (lv_mon_b_install.py).
앞 = +y (카메라 쪽), 앞에서 보면 +x 가 화면 왼쪽. 키프레임은 장면 첫 프레임 = 1 기준.
원점: 두꺼비와 lv_bird_fall 은 바닥 가운데, lv_bird 와 lv_bird_dive 는 몸 가운데.
"""
import math

import numpy as np

import game_props as G
import mu_raft as MU
import tw_props as T

_tube, _pivot, _keys, _spline = G._tube, T._pivot, T._keys, MU._spline
TAU = 2 * math.pi
WHITE, DARK = "#fffdf6", "#2c2226"
HOLD = 144                                           # 한 번 동작 뒤 잔잔한 움직임이 이어지는 마지막 프레임


# ------------------------------------------------------------------ 기본 모양
def _smooth(k, V, F, color, rough=0.7, emit=0.0):
    import bmesh
    import bpy
    me = bpy.data.meshes.new("lvtmp")
    me.from_pydata([tuple(map(float, v)) for v in V], [], [tuple(map(int, f)) for f in F])
    bm = bmesh.new()
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return k._ob(bm, color, (0, 0, 0), (0, 0, 0), rough, emit, 0.0, True)


def _sphere_dirs(n, m):
    t, a = np.meshgrid(math.pi * np.arange(m + 1) / m, TAU * np.arange(n) / n, indexing="ij")
    return np.stack([np.sin(t) * np.cos(a), np.sin(t) * np.sin(a), np.cos(t)], -1).reshape(-1, 3)


def _grid_faces(n, m):
    return [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m) for i in range(n)]


def _ball(k, c, r, color, rough=0.7, emit=0.0, seg=36, floor=None, fn=None):
    """매끈한 타원 공. floor: 그 높이에서 납작하게. fn(u): 모양 다듬기 배율."""
    n, m = seg, seg // 2
    U = _sphere_dirs(n, m)
    q = np.array([fn(u) for u in U])[:, None] if fn else 1.0
    V = np.array(c, float) + np.array(r, float) * U * q
    if floor is not None:
        V[:, 2] = np.maximum(V[:, 2], floor)
    return _smooth(k, V, _grid_faces(n, m), color, rough, emit)


def _rings(k, R, color, rough=0.7, emit=0.0, cap=(False, False)):
    """같은 개수 점으로 된 고리들을 이은 면."""
    n, V = len(R[0]), [p for r in R for p in r]
    F = _grid_faces(n, len(R) - 1)
    if cap[0]:
        F.append(tuple(range(n)))
    if cap[1]:
        F.append(tuple((len(R) - 1) * n + i for i in range(n)))
    return _smooth(k, V, F, color, rough, emit)


def _taper(n, a=0.12, b=0.12):
    """양 끝이 둥글게 닫히는 관 반지름 배율."""
    out = []
    for i in range(n):
        t, q = i / (n - 1), 1.0
        if t < a:
            q = math.sqrt(max(0.0, 1 - (1 - t / a) ** 2))
        if t > 1 - b:
            q = min(q, math.sqrt(max(0.0, 1 - (1 - (1 - t) / b) ** 2)))
        out.append(max(q, 0.02))
    return out


def _e(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


class Blob:
    """타원 공 여럿을 이음매 없이 부드럽게 합친 한 덩어리 몸 (중심에서 모든 겉면이 보이는 모양)."""

    def __init__(self, center, ells, soft=0.22):
        self.c, self.soft = np.array(center, float), soft
        self.E = [(np.array(c, float), np.array(r, float)) for c, r in ells]

    def sdf(self, P):
        D = []
        for c, r in self.E:
            q = (P - c) / r
            a = np.linalg.norm(q, axis=-1)
            D.append(a * (a - 1) / np.maximum(1e-6, np.linalg.norm(q / r, axis=-1)))
        D = np.array(D)
        lo = D.min(0)
        return lo - self.soft * np.log(np.exp(-(D - lo) / self.soft).sum(0))

    def hit(self, O, D, far=8.0, n=160):
        """O 에서 D 쪽으로 나가며 만나는 가장 바깥 겉면."""
        O, D = np.atleast_2d(np.asarray(O, float)), np.atleast_2d(np.asarray(D, float))
        O, D = np.broadcast_arrays(O, D)
        t = np.linspace(0, far, n)
        inside = np.stack([self.sdf(O + D * x) < 0 for x in t], 1)
        last = np.where(inside.any(1), n - 1 - np.argmax(inside[:, ::-1], 1), 0)
        a, b = t[last], t[np.minimum(last + 1, n - 1)]
        for _ in range(24):
            m = (a + b) / 2
            s = self.sdf(O + D * m[:, None]) < 0
            a, b = np.where(s, m, a), np.where(s, b, m)
        return O + D * a[:, None]

    def verts(self, n=96, m=48):
        return self.hit(self.c, _sphere_dirs(n, m))

    def build(self, k, color, rough=0.6, n=96, m=48, floor=None):
        V = self.verts(n, m)
        if floor is not None:
            V[:, 2] = np.maximum(V[:, 2], floor)
        return _smooth(k, V, _grid_faces(n, m), color, rough)

    def front(self, x, z, off=0.0):
        p = self.hit((x, self.c[1], z), (0, 1, 0))[0]
        return (x, p[1] + off, z)

    def top(self, x, y, off=0.0):
        p = self.hit((x, y, self.c[2]), (0, 0, 1))[0]
        return (x, y, p[2] + off)

    def normal(self, p):
        p, h = np.array(p, float), 1e-3
        g = np.array([self.sdf((p + d)[None])[0] - self.sdf((p - d)[None])[0] for d in np.eye(3) * h])
        return g / np.linalg.norm(g)


def _lid(k, sg, color):
    """눈꺼풀 반구 (눈알 반지름 1 기준)."""
    n = 44
    prof = [(1.2 * math.cos(a), 1.2 * math.sin(a)) for a in np.linspace(math.pi / 2, 0, 14)] + [(1.18, -0.05), (1.13, -0.06), (1.09, -0.03)]
    prof += [(1.09 * math.cos(a), 1.09 * math.sin(a)) for a in np.linspace(0.12, math.pi / 2, 6)]
    _rings(k, [[(r * math.cos(TAU * i / n), r * math.sin(TAU * i / n), sg * z) for i in range(n)] for r, z in prof], color, 0.55)


def _eye(k, J, s, at, r, yaw, lid, ball, iris, pupil, dizzy):
    """눈: 눈알 + 눈동자 + 눈꺼풀 둘 + (dizzy) 빙글빙글 눈."""
    def eye(q):
        _ball(q, (0, 0, 0), (1, 1, 1), ball, 0.25, 0.03, seg=44)

        def ir(z):
            if iris:
                _ball(z, (0, 0.6, 0), (0.66, 0.47, 0.7), iris, 0.3, 0.05, seg=36)
            _ball(z, (0, 0.7, 0), pupil, DARK, 0.25, seg=36)
            _ball(z, (0.2, 0.99 if iris else 1.0, 0.26), (0.17, 0.13, 0.18), WHITE, 0.3, 0.6, seg=20)
        J["iris", s] = _pivot(q, "iris", (0, 0, 0), ir)
        if dizzy:
            P = []
            for a in np.linspace(0.3, 2.25 * TAU, 80):                                   # 굵은 소용돌이 한 줄
                t = 0.95 * a / (2.25 * TAU)
                P.append((1.03 * math.sin(t) * math.cos(a), 1.03 * math.cos(t), 1.03 * math.sin(t) * math.sin(a)))
            J["swirl", s] = _pivot(q, "swirl", (0, 0, 0), lambda z: _tube(z, P, [0.085 * w for w in _taper(80, 0.05, 0.05)], DARK, 12, 0.5))
        J["up", s] = _pivot(q, "lidu", (0, 0, 0), lambda z: _lid(z, 1, lid))
        J["dn", s] = _pivot(q, "lidd", (0, 0, 0), lambda z: _lid(z, -1, lid), scale=0.965)
    return _pivot(k, "lveye", at, eye, rot=(0, 0, -s * yaw), scale=r)


def _star(k, r):
    """도톰하고 둥근 별."""
    _ball(k, (0, 0, 0), (r, 0.34 * r, r), "#ffd45c", 0.4, 0.25, seg=60, fn=lambda u: 1 - 0.4 * (0.5 + 0.5 * math.cos(5 * (math.atan2(u[0], u[2]) + math.pi / 5))) ** 0.8 * math.hypot(u[0], u[2]))


class Anim:
    """마디별 키를 모아 한 번에 넣음. 값이 그대로면 고정 값으로."""

    def __init__(self, J):
        self.J, self.ch = J, {}

    def put(self, j, at, f, v):
        self.ch.setdefault((j, at), []).append((f, tuple(map(float, v))))

    def flush(self, cyc):
        for (j, at), seq in self.ch.items():
            rot = at == "rotation_euler"
            if all(max(abs(x - y) for x, y in zip(v, seq[0][1])) < 1e-6 for _, v in seq):
                setattr(self.J[j], at, tuple(math.radians(x) for x in seq[0][1]) if rot else seq[0][1])
            else:
                _keys(self.J[j], at, seq, "LINEAR", cyc=cyc, deg=rot)


def _R(rx, ry, rz=0.0):
    a, b, c = map(math.radians, (rx, ry, rz))
    X = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    Y = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    Z = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    return Z @ Y @ X


def _stars(k, J, n, at, rad):
    """머리 위를 도는 어질어질 별 n 개."""
    def ring(q):
        for i in range(n):
            a = TAU * i / n
            J["star", i] = _pivot(q, "lvstar", (rad * math.cos(a), rad * math.sin(a), 0), lambda z: _star(z, 0.36))
    J["ring"] = _pivot(k, "lvring", at, ring)
    for o in J["ring"].children_recursive:
        o.visible_shadow = False


# ================================================================== 늪 두꺼비
SKIN, SKIN2, BELLY = "#9a9a3e", "#7b7a2c", "#efe6b4"
POUCH, MOUTH = "#f0cf7c", "#4b4a26"
MUD, WATER, PAD, REED, CAT = "#6b5638", "#3f8a86", "#58ad5c", "#5f9440", "#80502d"
TOAD = Blob((0, 0.1, 2.4), [((0, -0.7, 2.3), (3.15, 2.95, 2.05)), ((0, 1.25, 2.65), (2.7, 1.85, 1.35)), ((1.55, 1.25, 3.75), (0.8, 0.8, 0.75)), ((-1.55, 1.25, 3.75), (0.8, 0.8, 0.75))])
TC = np.array((0.0, 0.0, 2.4))                          # 뒤집힐 때 도는 가운데
POOL = (0.0, -1.45, 1.75, 1.3)                          # 등 늪 가운데 x, y 와 반지름


def _reed(k, h, lean, cat=True):
    """부들 한 줄기 (원점 = 뿌리)."""
    P = _spline([(0, 0, -0.25), (lean * 0.25, 0, h * 0.5), (lean, 0, h)], 7)
    _tube(k, P, 0.075, REED, 14, 0.6)
    if cat:
        a, b = np.array(P[-1]), np.array(P[-3])
        d = (a - b) / np.linalg.norm(a - b)
        Q = [tuple(a + d * t) for t in np.linspace(-0.32, 0.5, 18)]
        _tube(k, Q, [0.2 * w for w in _taper(18, 0.25, 0.25)], CAT, 20, 0.85)
        _tube(k, [tuple(a + d * 0.42), tuple(a + d * 0.78)], [0.06, 0.035], REED, 10, 0.6)


def _blade(k, h, lean):
    P = _spline([(0, 0, -0.25), (lean * 0.3, 0, h * 0.55), (lean, 0, h)], 8)
    _tube(k, P, [0.17 * w for w in _taper(len(P), 0.05, 0.8)], PAD, 16, 0.6, flat=0.4, up=(0, 1, 0))


def _pad(k, r):
    """연잎: 한쪽이 파인 도톰한 접시."""
    n, R = 48, []
    for q, z in ((0.05, 0.03), (0.6, 0.03), (0.93, 0.07), (1.0, 0.045), (0.94, 0.0), (0.5, -0.03), (0.05, -0.03)):
        ring = []
        for i in range(n):
            a = TAU * i / n
            w = 1 - 0.62 * max(0.0, 1 - abs((a - math.pi / 2 + math.pi) % TAU - math.pi) / 0.32)
            ring.append((r * q * w * math.cos(a), r * q * w * math.sin(a), z))
        R.append(ring)
    _rings(k, R, PAD, 0.5, cap=(True, True))


def _lotus(k):
    for ring, (m, tilt, l) in enumerate(((6, 58, 0.5), (5, 26, 0.46))):
        for i in range(m):
            a = 360 * i / m + 25 * ring
            P = _spline([(0, 0, 0), (0, 0.06, 0.5 * l), (0, 0, l)], 6)
            _pivot(k, "lvpet", (0, 0, 0.02 + 0.05 * ring), lambda q: _tube(q, P, [0.17 * w for w in _taper(len(P), 0.4, 0.6)], "#f7a8bd" if ring == 0 else "#fbd0da", 14, 0.6, flat=0.45, up=(0, 1, 0)), rot=(-tilt, 0, a))
    _ball(k, (0, 0, 0.16), (0.13, 0.13, 0.13), "#f5c84a", 0.6, seg=20)


def _swamp(k, J):
    """등 위의 작은 늪: 진흙 테 + 물 + 연잎 + 연꽃 + 부들."""
    px, py, rx, ry = POOL
    n, R = 60, []
    for q in (0.04, 0.3, 0.55, 0.8, 1.02):
        A = TAU * np.arange(n) / n
        O = np.stack([px + rx * q * np.cos(A), py + ry * q * np.sin(A), np.full(n, TOAD.c[2])], 1)
        R.append([tuple(p) for p in TOAD.hit(O, (0, 0, 1)) + np.array((0, 0, 0.12))])
    _rings(k, R, WATER, 0.18, cap=(True, False))
    ring = [TOAD.top(px + rx * math.cos(a), py + ry * math.sin(a), 0.07) for a in np.linspace(0, TAU, 73)]
    _tube(k, ring, [0.24 + 0.05 * math.sin(5 * TAU * i / 72) for i in range(73)], MUD, 18, 0.9)
    for x, y, r, a in ((-0.75, -0.95, 0.52, 40), (0.62, -1.1, 0.6, 200), (-0.1, -1.95, 0.45, 120)):
        p = TOAD.top(x, y, 0.26)
        N = TOAD.normal(TOAD.top(x, y))
        _pivot(k, "lvpad", p, lambda q: _pivot(q, "lvpad2", (0, 0, 0), lambda z: _pad(z, r), rot=(0, 0, a)), rot=(math.degrees(math.atan2(-N[1], N[2])), math.degrees(math.asin(N[0])), 0))
    J["lotus"] = _pivot(k, "lvlotus", TOAD.top(-0.75, -0.95, 0.31), _lotus)
    for i, (x, y, h, lean, kind) in enumerate(((1.25, -1.85, 1.75, 0.25, 1), (0.85, -2.25, 1.35, 0.1, 1), (-1.2, -1.95, 1.5, -0.3, 1), (1.55, -1.35, 1.0, 0.45, 0), (-1.55, -1.45, 1.1, -0.5, 0), (-0.75, -2.35, 1.2, -0.1, 0), (0.35, -2.5, 1.0, 0.12, 0))):
        J["reed", i] = _pivot(k, "lvreed", TOAD.top(x, y, 0.1), (lambda q: _reed(q, h, lean)) if kind else (lambda q: _blade(q, h, lean)))


REEDX = (1, 1, -1, 1, -1, -1, 1)


def _foot(k, s, l, w):
    """물갈퀴 발: 원점 = 발목, 앞(+y)으로 뻗음."""
    _ball(k, (0, 0.38 * l, -0.12), (w, 0.62 * l, 0.2), SKIN, 0.6, seg=32)
    for t in (-1, 0, 1):
        _ball(k, (t * 0.72 * w, (0.98 - 0.12 * abs(t)) * l, -0.1), (0.2, 0.3, 0.2), SKIN2, 0.6, seg=24)


def _hind(k, J, s):
    """뒷다리: 원점 = 엉덩이. 허벅지 -> 무릎 -> 정강이 -> 발."""
    P = _spline([(0, -0.35, 0.0), (s * 0.3, 0.45, 0.15), (s * 0.5, 1.25, 0.1)], 9)
    _tube(k, P, [(1.12 - 0.42 * i / (len(P) - 1)) * w for i, w in enumerate(_taper(len(P), 0.45, 0.35))], SKIN, 32, 0.6)

    def shin(q):
        Q = _spline([(0, 0.25, 0.05), (s * 0.05, -0.4, -0.55), (s * 0.05, -0.75, -1.0)], 7)
        _tube(q, Q, [(0.52 - 0.18 * i / (len(Q) - 1)) * w for i, w in enumerate(_taper(len(Q), 0.3, 0.12))], SKIN, 26, 0.6)
        J["hfoot", s] = _pivot(q, "lvhfoot", (s * 0.05, -0.75, -0.98), lambda z: _foot(z, s, 1.35, 0.6), rot=(0, 0, -s * 14))
    J["shin", s] = _pivot(k, "lvshin", (s * 0.5, 1.2, 0.08), shin)


def _fore(k, J, s):
    """앞다리: 원점 = 어깨."""
    P = _spline([(-s * 0.2, -0.2, 0.25), (s * 0.3, 0.15, -0.45), (s * 0.25, 0.4, -1.3)], 8)
    _tube(k, P, [(0.62 - 0.27 * i / (len(P) - 1)) * w for i, w in enumerate(_taper(len(P), 0.3, 0.1))], SKIN, 28, 0.6)
    J["ffoot", s] = _pivot(k, "lvffoot", (s * 0.25, 0.4, -1.28), lambda z: _foot(z, s, 0.85, 0.46), rot=(0, 0, -s * 18))


HIP, SHO = (2.75, -1.05, 1.28), (1.95, 1.45, 1.61)


def _toad_body(k, J, dizzy):
    def torso(q):
        TOAD.build(q, SKIN)
        Blob((0, 0.9, 1.6), [((0, 0.85, 1.5), (2.3, 2.22, 1.15)), ((0, -0.4, 1.28), (2.4, 2.3, 1.15))]).build(q, BELLY, 0.65, 80, 40)
        n = 41
        P = [TOAD.front(2.25 * u, 2.5 + 0.34 * abs(u) ** 2.4, 0.035) for u in np.linspace(-1, 1, n)]
        _tube(q, P, [0.085 * w for w in _taper(n, 0.08, 0.08)], MOUTH, 14, 0.6)
        for s in (-1, 1):
            _ball(q, TOAD.front(s * 0.36, 3.25, -0.02), (0.1, 0.08, 0.08), MOUTH, 0.6, seg=18)
        for x, y, r in ((2.15, -0.1, 0.34), (2.45, -0.9, 0.42), (1.95, 0.45, 0.24), (-2.25, -0.3, 0.42), (-2.0, 0.4, 0.27), (-2.5, -1.25, 0.32), (0.45, 0.62, 0.27), (-0.35, 0.3, 0.34), (0.35, -3.2, 0.36), (-1.1, -3.05, 0.42), (1.5, -2.95, 0.4)):
            p = TOAD.top(x, y)                                                           # 큼직한 혹
            N = TOAD.normal(p)
            _pivot(q, "lvwart", p, lambda z: _ball(z, (0, 0, 0), (r, r, 0.42 * r), SKIN2, 0.65, seg=28), rot=(math.degrees(math.atan2(-N[1], N[2])), math.degrees(math.asin(N[0])), 0))
        for s in (-1, 1):
            J["pouch", s] = _pivot(q, "lvpouch", (s * 2.12, 1.62, 2.2), lambda z: _ball(z, (s * 0.22, 0.2, 0), (0.95, 0.9, 0.85), POUCH, 0.45, seg=44))
            _eye(q, J, s, (s * 1.58, 1.6, 4.12), 0.72, 10, SKIN, "#fbe9a6", "#eaa92f", (0.5, 0.43, 0.3), dizzy)
        J["throat"] = _pivot(q, "lvthroat", (0, 2.35, 1.72), lambda z: _ball(z, (0, 0.12, 0), (1.3, 0.85, 0.62), "#f3dc9a", 0.45, seg=44))
        _swamp(q, J)
    J["torso"] = _pivot(k, "lvtorso", (0, 0, 0), torso)
    for s in (-1, 1):
        J["hip", s] = _pivot(k, "lvhip", (s * HIP[0], HIP[1], HIP[2]), lambda z: _hind(z, J, s))
        J["sho", s] = _pivot(k, "lvsho", (s * SHO[0], SHO[1], SHO[2]), lambda z: _fore(z, J, s))


def _blink(f, at, N=48, w=3.5):
    d = abs((f - at + N / 2) % N - N / 2)
    return _e(1 - d / w) if d < w else 0.0


def _lids(A, f, u, d, tilt=0.0, bl=0.0):
    for s in (-1, 1):
        A.put(("up", s), "rotation_euler", f, (u + (-16 - u) * bl, -s * tilt, 0))
        A.put(("dn", s), "rotation_euler", f, (d + (-20 - d) * bl, 0, 0))


def _reeds(A, f, u, amp, lay=0.0):
    for i, s in enumerate(REEDX):
        A.put(("reed", i), "rotation_euler", f, (amp * 0.5 * math.sin(TAU * u + i), (1 - lay) * amp * math.sin(TAU * u + 0.9 * i) + s * 82 * lay, 0))


def _put_legs(A, f, s, hip=(0, 0, 0), shin=(0, 0, 0), hf=(0, 0), sho=(0, 0, 0), ff=(0, 0)):
    A.put(("hip", s), "rotation_euler", f, (hip[0], s * hip[1], s * hip[2]))
    A.put(("shin", s), "rotation_euler", f, (shin[0], s * shin[1], s * shin[2]))
    A.put(("hfoot", s), "rotation_euler", f, (hf[0], 0, -s * 14 + s * hf[1]))
    A.put(("sho", s), "rotation_euler", f, (sho[0], s * sho[1], s * sho[2]))
    A.put(("ffoot", s), "rotation_euler", f, (ff[0], 0, -s * 18 + s * ff[1]))


def _pouches(A, f, p, thr):
    for s in (-1, 1):
        A.put(("pouch", s), "scale", f, (p, p, p))
    A.put("throat", "scale", f, (0.86 + 0.14 * thr, thr, 0.8 + 0.2 * thr))


def lv_toad(k):
    """늪 두꺼비: 앉아서 볼 부풀리기 (48 반복)."""
    J = {}
    J["body"] = _pivot(k, "lvbody", (0, 0, 0), lambda q: _toad_body(q, J, False))
    A = Anim(J)
    for f in range(1, 50):
        u = (f - 1) / 48
        b = 0.5 - 0.5 * math.cos(TAU * u)
        q = _e((f - 7) / 9) * (1 - _e((f - 27) / 7)) if f < 49 else 0.0                   # 7→16 부풂, 27→34 꺼짐
        q *= 1 + 0.05 * math.sin((f - 16) * 1.1) * (1 if 16 < f < 27 else 0)
        A.put("torso", "scale", f, (1 + 0.012 * b, 1 + 0.012 * b, 1 + 0.02 * q + 0.012 * b))
        _pouches(A, f, 0.7 + 0.55 * q, 0.92 + 0.3 * q)
        _lids(A, f, 40 - 8 * q, -56, -7, _blink(f, 40))
        _reeds(A, f, u, 3.5)
        for s in (-1, 1):
            A.put(("iris", s), "rotation_euler", f, (-3, 0, 7 * math.sin(TAU * u)))
    A.flush(True)


def lv_toad_hop(k):
    """늪 두꺼비: 제자리 펄쩍 (24 반복). 5 에 뛰어 12 에 가장 높고 19 에 쿵."""
    J = {}
    J["body"] = _pivot(k, "lvbody", (0, 0, 0), lambda q: _toad_body(q, J, False))
    A = Anim(J)
    for f in range(1, 26):
        g = (f - 1) % 24 + 1
        t = min(1.0, max(0.0, (g - 5) / 14))
        z = 3.3 * 4 * t * (1 - t)
        air = _e(z / 3.0)
        sq = np.interp(g, (1, 4, 5.5, 8, 12, 18.6, 20, 22, 25), (0.95, 0.80, 1.05, 1.08, 1.0, 1.05, 0.76, 0.99, 0.95))
        A.put("body", "location", f, (0, 0, z))
        A.put("body", "rotation_euler", f, (np.interp(g, (1, 4, 7, 12, 17, 20, 25), (0, 0, 9, 2, -7, 0, 0)), 0, 0))
        A.put("body", "scale", f, (1 / math.sqrt(sq), 1 / math.sqrt(sq), sq))
        lag = np.interp(g, (1, 5, 8, 13, 18, 20.5, 25), (0.72, 0.62, 0.5, 0.85, 1.0, 1.2, 0.72))
        _pouches(A, f, lag, 0.8 + 0.3 * lag)
        _lids(A, f, 44 + 10 * air, -58, -5, 0.75 * _blink(g, 20, 24, 2.5))
        _reeds(A, f, (g - 1) / 24, 9)
        ext = air * np.interp(g, (5, 9, 13, 18), (1.0, 1.0, 0.75, 0.25))
        for s in (-1, 1):
            _put_legs(A, f, s, hip=(-62 * ext, 0, -6 * ext), shin=(26 * ext, 0, 0), hf=(-42 * ext, 0), sho=(np.interp(g, (1, 5, 9, 14, 18, 20, 25), (0, 0, -30, 14, 22, 0, 0)), -14 * air, 0), ff=(-16 * air, 0))
            A.put(("iris", s), "rotation_euler", f, (-8 * air, 0, 0))
    A.flush(True)


def _dizzy(A, f, at):
    """at 프레임부터 눈동자 대신 소용돌이."""
    on = 1.0 if f >= at else 0.001
    for s in (-1, 1):
        A.put(("swirl", s), "scale", f, (on, on, on))
        A.put(("swirl", s), "rotation_euler", f, (0, s * 9 * (f - at), 0))
        A.put(("iris", s), "scale", f, (1.001 - on,) * 3)


def _star_keys(A, f, at, n, base):
    q = _e((f - at) / 6)
    A.put("ring", "rotation_euler", f, (0, 0, base + 5 * (f - at)))
    for i in range(n):
        A.put(("star", i), "scale", f, (max(q, 0.001),) * 3)
        A.put(("star", i), "rotation_euler", f, (0, 0, -base - 5 * (f - at)))


def lv_toad_flip(k):
    """늪 두꺼비: 1→24 옆으로 뒤집혀 배를 보이고 버둥, 끝은 어질어질 (24 뒤로도 잔잔히 버둥)."""
    J = {}
    J["body"] = _pivot(k, "lvbody", (0, 0, 0), lambda q: _toad_body(q, J, True))
    _stars(k, J, 3, (0, 1.6, 5.9), 1.7)
    A = Anim(J)
    sup = np.concatenate([TOAD.verts(48, 24)] + [np.array((s * 1.58, 1.6, 4.12)) + 0.87 * _sphere_dirs(16, 8) for s in (-1, 1)] + [np.array([TOAD.top(POOL[0] + POOL[2] * math.cos(a), POOL[1] + POOL[3] * math.sin(a), 0.36) for a in np.linspace(0, TAU, 24)])])
    for f in range(1, HOLD + 1):
        r = 180 * _e((f - 3) / 9.0) if f < 13 else 180.0
        w = max(0.0, f - 12)
        rock = 7 * math.exp(-w / 7) * math.sin(1.05 * w) + 2.2 * math.sin(TAU * f / 24) * _e(w / 12)
        rx = 17 * _e((f - 4) / 8.0)
        A.put("torso", "rotation_euler", f, (6 * _e(f / 2.5) * (1 - _e((f - 3) / 4)), 0, 0))          # 맞고 움찔 (발은 그대로)
        M = _R(rx, r + rock)
        t = min(1.0, max(0.0, (f - 3) / 9.0))
        low = -float((M @ (sup - TC).T)[2].min())
        zc = max(low + 0.02, TC[2] + (low - TC[2]) * _e(t) + 2.9 * 4 * t * (1 - t))
        L = np.array((0, 0, zc)) - M @ TC
        A.put("body", "location", f, L)
        A.put("body", "rotation_euler", f, (rx, r + rock, 0))
        sq = 1 - 0.13 * math.exp(-w / 2.2) * math.cos(0.9 * w) * _e(w / 1.0) if w else 1.0
        A.put("torso", "scale", f, (1 / math.sqrt(sq), 1 / math.sqrt(sq), sq) if w else (1, 1, 1))
        _pouches(A, f, 0.7 + 0.45 * math.exp(-w / 4) * _e(w / 1.5) + 0.05 * math.sin(TAU * f / 24), 0.95)
        _lids(A, f, 60 if f < 13 else 52, -66, 0)
        _reeds(A, f, f / 24, 4, _e((f - 4) / 7))
        lo = 1 - 0.82 * _e((f - 7) / 5)
        A.put("lotus", "scale", f, (1 + 0.2 * (1 - lo), 1 + 0.2 * (1 - lo), lo))
        air = _e((f - 3) / 5)
        amp = air * (0.45 + 0.55 * math.exp(-max(0, f - 18) / 9))
        for s in (-1, 1):
            a = TAU * f / 12 + (0 if s > 0 else math.pi)
            sl = TAU * f / 24 + (0 if s > 0 else math.pi)
            mix = _e((f - 18) / 10)
            wv, wc = (1 - mix) * math.sin(a) + mix * math.sin(sl), (1 - mix) * math.cos(a) + mix * math.cos(sl)
            _put_legs(A, f, s, hip=(-34 * air + 22 * amp * wv, 0, -5 * air), shin=(20 * air + 26 * amp * wc, 0, 0), hf=(-14 * air + 18 * amp * wv, 0),
                      sho=(8 * air - 26 * amp * wv, -12 * air, 0), ff=(-10 * air + 18 * amp * wc, 0))
        _dizzy(A, f, 12)
        _star_keys(A, f, 15, 3, 0)
    A.flush(False)


# ================================================================== 얼음 새
ICE, ICE2, ICE3 = "#98d6f2", "#d0effb", "#62aedb"
SNOW, BEAK, FEET = "#f7fbff", "#f5a93f", "#e8923a"
BIRD = Blob((0, 0, 0.1), [((0, -0.1, -0.35), (2.05, 1.95, 1.8)), ((0, 0.3, 1.15), (1.6, 1.5, 1.35))], 0.3)


def _icicle(k, p, d, l, w, color, flat=0.36, up=(0, 1, 0), bend=0.0, rough=0.3):
    """고드름 깃 한 장: 뿌리는 둥글고 끝은 뾰족."""
    d = np.array(d, float) / np.linalg.norm(d)
    p, b = np.array(p, float), np.array((0, 0, -1.0)) * bend
    n = 22
    P = [tuple(p + d * l * t + b * l * t * t) for t in np.linspace(0, 1, n)]
    R = []
    for i in range(n):
        t = i / (n - 1)
        R.append(max(0.025, w * (math.sqrt(max(0.0, 1 - (1 - t / 0.22) ** 2)) if t < 0.22 else (1 - (t - 0.22) / 0.78) ** 0.82)))
    _tube(k, P, R, color, 20, rough, flat=flat, up=up)


def _ang(s, a):
    return (s * math.cos(math.radians(a)), 0, math.sin(math.radians(a)))


def _bwing(k, J, s):
    """날개: 원점 = 어깨. 바깥(+-x)으로 뻗고 큰 고드름 깃이 아래로 늘어짐. 두 마디."""
    P = _spline([(-s * 0.35, 0, -0.1), (s * 0.7, 0, 0.12), (s * 1.6, 0, 0.0)], 8)
    _tube(k, P, [0.5 * w for w in _taper(len(P), 0.25, 0.1)], ICE, 26, 0.45, flat=0.75, up=(0, 1, 0))
    for i, (x, a, l) in enumerate(((0.35, -98, 1.7), (0.85, -90, 2.1), (1.35, -80, 2.4))):
        _icicle(k, (s * x, -0.12 - 0.24 * (i % 2), 0.05), _ang(s, a), l, 0.4, ICE2 if i % 2 else ICE)

    for i, (x, a, l) in enumerate(((0.3, -96, 1.0), (0.72, -92, 1.15), (1.14, -86, 1.25), (1.52, -80, 1.3))):       # 팔을 덮는 짧은 깃
        _icicle(k, (s * x, 0.3 + 0.13 * (i % 2), 0.22), _ang(s, a), l, 0.36, ICE2 if i % 2 else SNOW)

    def outer(q):
        A = _spline([(-s * 0.15, 0, 0.0), (s * 0.45, 0, 0.1), (s * 0.95, 0, 0.12)], 8)
        _tube(q, A, [0.42 * w for w in _taper(len(A), 0.3, 0.4)], ICE, 24, 0.45, flat=0.75, up=(0, 1, 0))
        for i, (x, a, l) in enumerate(((0.05, -70, 2.55), (0.38, -54, 2.65), (0.62, -37, 2.7), (0.78, -19, 2.65), (0.85, 1, 2.45))):
            _icicle(q, (s * x, -0.36 + 0.24 * (i % 2), 0.02 + 0.03 * i), _ang(s, a), l, 0.42 - 0.02 * i, ICE if i % 2 else ICE2)
        for i, (x, a, l) in enumerate(((0.3, -66, 1.3), (0.6, -44, 1.35), (0.78, -20, 1.3))):
            _icicle(q, (s * x, 0.3 + 0.13 * ((i + 1) % 2), 0.2 - 0.03 * i), _ang(s, a), l, 0.34, SNOW if i % 2 else ICE2)
    J["out", s] = _pivot(k, "lvwout", (s * 1.6, 0, 0), outer)


def _bird_body(k, J, dizzy, cap=False):
    BIRD.build(k, ICE, 0.45)
    Blob((0, 0.4, -0.3), [((0, 0.45, -0.55), (1.6, 1.62, 1.42)), ((0, 0.75, 0.65), (0.95, 1.0, 0.8))], 0.3).build(k, SNOW, 0.6, 80, 40)
    for s in (-1, 1):
        _eye(k, J, s, tuple(np.array(BIRD.front(s * 0.68, 1.45)) + np.array((0, -0.24, 0))), 0.43, 15, ICE, WHITE, None, (0.6, 0.46, 0.66), dizzy)
        q = BIRD.front(s * 0.72, 1.98, 0.07)
        B = [(s * x, y, z) for x, y, z in ((-0.42, 0.1, -0.1), (0.0, 0.06, 0.06), (0.5, -0.12, 0.16))]
        J["brow", s] = _pivot(k, "lvbrow", q, lambda z: _tube(z, _spline(B, 7), [0.13 * w for w in _taper(15, 0.3, 0.55)], ICE3, 14, 0.5))
        _ball(k, np.array(BIRD.front(s * 1.12, 0.92, -0.03)), (0.24, 0.1, 0.16), "#f6a9b4", 0.7, seg=24)
        J["bw", s] = _pivot(k, "lvwin", (s * 1.55, -0.15, 0.35), lambda z: _bwing(z, J, s), scale=0.84)
        J["foot", s] = _pivot(k, "lvfoot", (s * 0.72, 0.35, -2.0), lambda z: (_tube(z, [(0, 0, 0.35), (0, 0, -0.25)], 0.13, FEET, 14, 0.6), [_ball(z, (t * 0.2, 0.22 - 0.05 * abs(t), -0.32), (0.13, 0.32, 0.12), FEET, 0.6, seg=20) for t in (-1, 0, 1)]))
    y = BIRD.front(0, 1.05)[1]
    J["bup"] = _pivot(k, "lvbeak", (0, y - 0.25, 1.1), lambda z: _tube(z, _spline([(0, 0, 0.08), (0, 0.5, 0.08), (0, 0.95, -0.12)], 8), [0.4 * w for w in _taper(17, 0.15, 0.85)], BEAK, 24, 0.4, flat=0.62, up=(0, 0, 1)))
    J["bdn"] = _pivot(k, "lvbeak2", (0, y - 0.25, 0.95), lambda z: _tube(z, _spline([(0, 0, -0.02), (0, 0.4, -0.05), (0, 0.72, -0.06)], 8), [0.3 * w for w in _taper(17, 0.15, 0.85)], "#dc8a2c", 24, 0.5, flat=0.5, up=(0, 0, 1)))
    for i, (a, l) in enumerate(((-44, 0.95), (-22, 1.25), (0, 1.55), (22, 1.25), (44, 0.95))):             # 고드름 볏
        p = BIRD.top(0.95 * math.sin(math.radians(a)), 0.1 - 0.14 * (i % 2), -0.25)
        _icicle(k, p, (math.sin(math.radians(a)), -0.28, math.cos(math.radians(a))), l, 0.27, ICE3 if i % 2 else ICE2, flat=0.75)

    def tail(z):
        for i, (a, l) in enumerate(((-40, 1.7), (-20, 2.1), (0, 2.4), (20, 2.1), (40, 1.7))):
            _icicle(z, (0.3 * math.sin(math.radians(a)), 0, 0.13 * (i % 2)), (math.sin(math.radians(a)), -math.cos(math.radians(a)), -0.12), l, 0.38, ICE3 if i % 2 else ICE2, up=(0, 0, 1))
    J["tail"] = _pivot(k, "lvtail", (0, -1.65, -0.85), tail)
    if cap:                                                                          # 머리에 얹힌 눈
        J["cap"] = _pivot(k, "lvcap", BIRD.top(0.0, 0.62, -0.1), lambda z: Blob((0, 0, 0.1), [((0, 0, 0.05), (0.62, 0.45, 0.26)), ((0.2, 0, 0.22), (0.32, 0.3, 0.24))], 0.1).build(z, SNOW, 0.8, 40, 20))


def _wings(A, f, win, wout, sweep=0.0, pitch=0.0):
    for s in (-1, 1):
        a, b = (win, wout) if not isinstance(win, tuple) else (win[s > 0], wout[s > 0])
        A.put(("bw", s), "rotation_euler", f, (pitch, -s * a, -s * sweep))
        A.put(("out", s), "rotation_euler", f, (0, -s * b, -s * sweep * 0.25))


def _beak(A, f, o):
    A.put("bup", "rotation_euler", f, (5 * o, 0, 0))
    A.put("bdn", "rotation_euler", f, (-24 * o, 0, 0))


def lv_bird(k):
    """얼음 새: 제자리 날갯짓 (24 반복). 원점 = 몸 가운데."""
    J = {}
    J["body"] = _pivot(k, "lvbody", (0, 0, 0), lambda q: _bird_body(q, J, False))
    A = Anim(J)
    for f in range(1, 26):
        u = (f - 1) / 24
        A.put("body", "location", f, (0, 0, -0.3 * math.cos(TAU * u - 0.5)))
        A.put("body", "rotation_euler", f, (3 + 1.5 * math.sin(TAU * u), 0, 0))
        _wings(A, f, 9 + 30 * math.cos(TAU * u), -4 + 24 * math.cos(TAU * u - 0.95), 0, 6 * math.sin(TAU * u))
        A.put("tail", "rotation_euler", f, (-24 + 8 * math.sin(TAU * u - 0.8), 0, 0))
        _beak(A, f, 0.15)
        _lids(A, f, 34, -62, 14)
        for s in (-1, 1):
            A.put(("brow", s), "rotation_euler", f, (0, -s * 14, 0))
            A.put(("foot", s), "rotation_euler", f, (-22 + 8 * math.sin(TAU * u - 0.6 + 0.5 * s), 0, 0))
    A.flush(True)


def lv_bird_dive(k):
    """얼음 새: 날개 접고 앞아래로 내리꽂는 자세 (24 반복 떨림). 원점 = 몸 가운데."""
    J = {}
    J["body"] = _pivot(k, "lvbody", (0, 0, 0), lambda q: _bird_body(q, J, False))
    A = Anim(J)
    for f in range(1, 26):
        u = (f - 1) / 24
        w = math.sin(2 * TAU * u)
        A.put("body", "location", f, (0.05 * math.sin(TAU * u), 0, 0.05 * w))
        A.put("body", "rotation_euler", f, (-38 + 1.0 * w, 2.5 * math.sin(TAU * u), 0))
        _wings(A, f, 30 + 2.5 * w, 6 + 4 * math.sin(2 * TAU * u - 0.8), 56 + 1.5 * w, 0)
        A.put("tail", "rotation_euler", f, (4 + 3 * math.sin(2 * TAU * u - 1), 0, 0))
        _beak(A, f, 0.75)
        _lids(A, f, 28, -58, 20)
        for s in (-1, 1):
            A.put(("brow", s), "rotation_euler", f, (0, -s * 22, 0))
            A.put(("iris", s), "rotation_euler", f, (6, 0, s * 6))
            A.put(("foot", s), "rotation_euler", f, (-80 + 5 * math.sin(2 * TAU * u + s), 0, 0))
    A.flush(True)


SNOWPILE = Blob((0, 0, 0.35), [((0, 0, 0.1), (3.5, 2.9, 1.25)), ((1.9, 0.6, 0.1), (1.7, 1.5, 0.95)), ((-2.0, 0.3, 0.1), (1.8, 1.6, 1.0)), ((0.2, 1.5, 0.05), (1.7, 1.5, 0.75))], 0.25)


def lv_bird_fall(k):
    """얼음 새: 1→24 빙글 돌며 떨어져 (15 에 닿음) 눈더미에 폭 앉음, 끝은 어질어질. 원점 = 바닥."""
    J = {}
    J["pile"] = _pivot(k, "lvpile", (0, 0, 0), lambda q: SNOWPILE.build(q, SNOW, 0.85, 88, 44, floor=-0.06))
    J["body"] = _pivot(k, "lvbody", (0, 0, 7), lambda q: _bird_body(q, J, True, True))
    puff = []
    for i in range(12):                                                              # 튀는 눈덩이
        a = TAU * (i + 0.3 * (i % 3)) / 12
        puff.append((a, 2.0 + 0.7 * ((i * 5) % 7) / 7, 1.6 + 1.5 * ((i * 3) % 5) / 5, 0.26 + 0.05 * (i % 4)))
        J["puff", i] = _pivot(k, "lvpuff", (0, 0, 0), lambda z: _ball(z, (0, 0, 0), (1, 1, 0.92), SNOW, 0.85, seg=24))
    _stars(k, J, 3, (0, 0.2, 5.9), 1.5)
    A = Anim(J)
    HIT, REST = 15, 2.55
    for f in range(1, HOLD + 1):
        t = min(1.0, (f - 1) / (HIT - 1))
        w = max(0.0, f - HIT)
        sway = _e(w / 12) * math.sin(TAU * f / 48)
        z = 7.0 + (REST - 7.0) * (0.25 * t + 0.75 * t * t) if f <= HIT else REST - 0.42 * math.sin(min(1.0, w / 4) * math.pi) * math.exp(-w / 9)
        spin = -720 * (t * (1.35 - 0.35 * t)) if f <= HIT else -720.0
        A.put("body", "location", f, (0.7 * math.sin(TAU * t) * (1 - t), 0.2 * (1 - t), z))
        A.put("body", "rotation_euler", f, (-20 * math.sin(math.pi * t) + 7 * _e(w / 5), 24 * math.sin(math.pi * t) + 3.5 * sway, spin))
        sq = 1 - 0.2 * math.sin(min(1.0, w / 5) * math.pi) + 0.012 * sway if w else 1.0
        A.put("body", "scale", f, (1 / math.sqrt(sq), 1 / math.sqrt(sq), sq))
        A.put("pile", "scale", f, (1 + 0.07 * _e(w / 3), 1 + 0.07 * _e(w / 3), 1 - 0.14 * _e(w / 3)))
        q = _e(w / 7)
        fl = 30 * math.sin(0.9 * f) * (1 - _e(w / 3))
        _wings(A, f, (28 + fl * (1 - q)) * (1 - q) + (-3 + 1.5 * sway) * q, (6 + 0.6 * fl) * (1 - q) - 5 * q, 10 * q, 24 * q)
        A.put("tail", "rotation_euler", f, (22 * q, 0, 0))
        _beak(A, f, 0.8 - 0.45 * q)
        _lids(A, f, 58, -66, 0)
        for s in (-1, 1):
            A.put(("brow", s), "rotation_euler", f, (0, s * 16, 0))
            A.put(("foot", s), "rotation_euler", f, (30 * math.sin(1.3 * f + 2 * s) * (1 - q) + 62 * q, 0, 0))
        _dizzy(A, f, 1)
        _star_keys(A, f, 18, 3, 0)
        c = _e((w - 2) / 3)
        A.put("cap", "scale", f, (max(0.001, c),) * 3)
        for i, (a, sp, up, r) in enumerate(puff):
            v = min(1.0, w / 9)
            rr = r * _e(w / 1.5) * (1 - _e((w - 4) / 4)) if w else 0.0
            A.put(("puff", i), "location", f, ((1.6 + sp * v) * math.cos(a), (1.4 + sp * v) * math.sin(a), 0.8 + up * 4 * v * (1 - v) * 0.9 - 0.5 * v))
            A.put(("puff", i), "scale", f, (max(0.001, rr),) * 3)
    A.flush(False)


BUILDERS = dict(lv_toad=lv_toad, lv_toad_hop=lv_toad_hop, lv_toad_flip=lv_toad_flip, lv_bird=lv_bird, lv_bird_dive=lv_bird_dive, lv_bird_fall=lv_bird_fall)
SIZES = dict(lv_toad=dict(size=(8.0, 7.5, 6.3)), lv_toad_hop=dict(size=(8.4, 8.0, 9.5)), lv_toad_flip=dict(size=(8.4, 8.0, 7.5)),
             lv_bird=dict(size=(11.0, 5.5, 6.0)), lv_bird_dive=dict(size=(7.0, 7.0, 7.0)), lv_bird_fall=dict(size=(11.0, 7.0, 10.0)))
NAMES = list(BUILDERS)

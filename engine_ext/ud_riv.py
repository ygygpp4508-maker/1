# -*- coding: utf-8 -*-
"""30편 "드래곤을 중고로 샀어요" 판매자와 멋진 새 드래곤 소품 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).
완전 오리지널: 실제 게임·애니·영화의 인물·드래곤을 닮지 않은 창작 디자인.

yg_mon.py 와 같은 방식: kingdom_props 끝에서 BUILDERS / SIZES 에 합쳐 proplib 에서 쓴다 (ud_riv_install.py).
원점 = 바닥 가운데, 앞 = +y (카메라 쪽), 앞에서 보면 +x 가 화면 왼쪽. 키프레임은 장면 첫 프레임 = 1 기준.
"""
import math

import numpy as np

import game_props as G
import mu_raft as MU
import tw_props as T

_tube, _pivot, _keys, _spline = G._tube, T._pivot, T._keys, MU._spline
TAU = 2 * math.pi

PINK = "#F59AB5"                                    # 붕붕이 몸 색과 같음
COAT, COAT2, LINING = "#7a4c33", "#8f5d3f", "#4a2c22"
HAT, BAND = "#5f3a29", "#d39a55"
SHADE, EYEW, DARK = "#2b1f24", "#fff6df", "#2c1d1f"
BTN = "#e0b04e"
WHITE = "#fffdf6"


# ------------------------------------------------------------------ 기본 모양
def _smooth(k, V, F, color, rough=0.7, emit=0.0):
    import bmesh
    import bpy
    me = bpy.data.meshes.new("udtmp")
    me.from_pydata([tuple(map(float, v)) for v in V], [], [tuple(map(int, f)) for f in F])
    bm = bmesh.new()
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return k._ob(bm, color, (0, 0, 0), (0, 0, 0), rough, emit, 0.0, True)


def _ball(k, c, r, color, rough=0.7, emit=0.0, seg=40, top=None, floor=None, fn=None):
    """매끈한 타원 공. top/floor: 그 높이에서 납작하게. fn(u): 모양 다듬기 배율."""
    n, m, V = seg, seg // 2, []
    for j in range(m + 1):
        for i in range(n):
            t, a = math.pi * j / m, TAU * i / n
            u = np.array((math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), math.cos(t)))
            V.append(np.array(c, float) + np.array(r, float) * u * (fn(u) if fn else 1.0))
    V = np.array(V)
    if top is not None:
        V[:, 2] = np.minimum(V[:, 2], top)
    if floor is not None:
        V[:, 2] = np.maximum(V[:, 2], floor)
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m) for i in range(n)]
    return _smooth(k, V, F, color, rough, emit)


def _rings(k, R, color, rough=0.7, emit=0.0, cap=(False, False)):
    """같은 개수 점으로 된 고리들을 이은 면."""
    n, V, F = len(R[0]), [p for r in R for p in r], []
    for j in range(len(R) - 1):
        for i in range(n):
            F.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    if cap[0]:
        F.append(tuple(range(n)))
    if cap[1]:
        F.append(tuple((len(R) - 1) * n + i for i in range(n)))
    return _smooth(k, V, F, color, rough, emit)


def _taper(n, a=0.12, b=0.12):
    """양 끝이 둥글게 닫히는 관 반지름 배율."""
    out = []
    for i in range(n):
        t = i / (n - 1)
        q = 1.0
        if t < a:
            q = math.sqrt(max(0.0, 1 - (1 - t / a) ** 2))
        if t > 1 - b:
            q = min(q, math.sqrt(max(0.0, 1 - (1 - (1 - t) / b) ** 2)))
        out.append(q)
    return out


def _e(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


# ================================================================== 모자
def _hat(k):
    """중절모: 원점 = 챙 아래 가운데. 폭 3.6, 높이 1.5."""
    n = 72

    def ring(rx, ry, z, curl=0.0, dent=0.0, back=0.0):
        out = []
        for i in range(n):
            a = TAU * i / n
            c, s = math.cos(a), math.sin(a)
            zz = z + curl * c * c - 0.12 * curl * max(0.0, s)                        # 옆 챙이 살짝 말려 올라감
            x = rx * c * (1 - dent * max(0.0, s) ** 2 * 1.0)                          # 앞을 살짝 꼬집은 모양
            out.append((x, ry * s + back, zz))
        return out
    B = [ring(1.02, 1.12, 0.02), ring(1.45, 1.5, 0.0, 0.08), ring(1.72, 1.78, 0.0, 0.2), ring(1.8, 1.86, 0.05, 0.25), ring(1.8, 1.86, 0.12, 0.25), ring(1.72, 1.78, 0.17, 0.2), ring(1.45, 1.5, 0.17, 0.08), ring(1.0, 1.1, 0.18)]
    _rings(k, B, HAT, 0.85, cap=(True, False))
    C = [ring(1.08, 1.18, 0.1), ring(1.06, 1.16, 0.5), ring(1.02, 1.12, 0.85, 0, 0.1), ring(0.96, 1.05, 1.18, 0, 0.22), ring(0.86, 0.95, 1.4, 0, 0.27), ring(0.7, 0.8, 1.5, 0, 0.27),
         ring(0.5, 0.62, 1.48, 0, 0.25), ring(0.26, 0.4, 1.36, 0, 0.2), ring(0.05, 0.12, 1.3)]
    _rings(k, C, HAT, 0.85, cap=(False, True))
    _rings(k, [ring(1.0, 1.1, 0.2), ring(1.14, 1.24, 0.21), ring(1.155, 1.255, 0.3), ring(1.145, 1.245, 0.5), ring(1.12, 1.22, 0.54), ring(0.98, 1.08, 0.55)], BAND, 0.6)


# ================================================================== 외투
def _coat_ring(z, r, fold=0.0, n=96, depth=0.92, ph=0.0):
    out = []
    for i in range(n):
        a = TAU * i / n
        f = 1 + fold * (0.6 * math.cos(9 * a + ph) + 0.4 * math.cos(5 * a + 1.3))
        out.append((r * math.cos(a) * f, depth * r * math.sin(a) * f, z))
    return out


COATP = ((0.05, 1.86), (0.5, 1.8), (1.1, 1.68), (1.8, 1.53), (2.5, 1.38), (3.0, 1.24), (3.35, 1.05), (3.6, 0.78), (3.7, 0.4))


def _coat_r(z):
    return float(np.interp(z, [p[0] for p in COATP], [p[1] for p in COATP]))


def _coat_body(k):
    zs = np.linspace(0.05, 3.7, 28)
    R = [_coat_ring(0.3, 1.66, 0.0)] + [_coat_ring(0.05, 1.76, 0.03)]
    R += [_coat_ring(z, _coat_r(z), 0.035 * max(0.0, 1 - z / 2.9)) for z in zs]
    _rings(k, R, COAT, 0.85, cap=(False, True))
    _rings(k, [_coat_ring(0.24, 1.7), _coat_ring(0.3, 1.68)], LINING, 0.95, cap=(True, True))      # 밑단 속은 어둡게 막음
    # 앞여밈: 겹친 앞섶 한 줄과 큰 단추 넷
    P = [(-0.16, 0.92 * _coat_r(z) * (1 + 0.035 * max(0, 1 - z / 2.9)) + 0.02, z) for z in np.linspace(0.16, 3.1, 24)]
    _tube(k, P, [0.42 * q for q in _taper(24, 0.05, 0.08)], COAT2, 20, 0.85, flat=0.24, up=(0, 1, 0))
    for z in (0.95, 1.6, 2.25, 2.9):
        _ball(k, (-0.16, 0.92 * _coat_r(z) * (1 + 0.035 * max(0, 1 - z / 2.9)) + 0.13, z), (0.17, 0.1, 0.17), BTN, 0.35, seg=28)
    for s in (-1, 1):                                                                # 큰 주머니
        a = math.radians(90 - s * 40)
        r = _coat_r(0.95)
        _pivot(k, "udpk", (r * math.cos(a), 0.92 * r * math.sin(a), 0.95), lambda q: (_ball(q, (0, 0.0, 0), (0.42, 0.13, 0.32), COAT, 0.85, seg=32),
               _ball(q, (0, 0.06, 0.24), (0.47, 0.15, 0.13), COAT2, 0.85, seg=32)), rot=(0, 0, -s * 40))


def _collar(k):
    """세운 깃: 앞이 벌어진 두툼한 띠."""
    n, V, F = 56, [], []
    prof = ((0.0, 0.0), (0.1, 0.5), (0.24, 1.0), (0.31, 1.13), (0.24, 1.16), (0.1, 1.0), (-0.06, 0.5), (-0.14, 0.0))
    m = len(prof)
    for i in range(n + 1):
        a = math.radians(90 + 32 + (360 - 64) * i / n)
        edge = min(1.0, 0.55 + 4.5 * min(i, n - i) / n)
        for d, h in prof:
            r = 1.12 + d
            V.append((r * math.cos(a), 0.95 * r * math.sin(a), 3.2 + 0.5 * h * edge))
    for i in range(n):
        for j in range(m):
            F.append((i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j))
    F += [tuple(range(m)), tuple(n * m + j for j in range(m))]
    _smooth(k, V, F, COAT2, 0.85)


def _sleeve(k, s):
    """소매: 원점 = 어깨. 손은 긴 소매 속에 감춰짐."""
    P = _spline([(0, 0, 0.1), (s * 0.38, 0.12, -0.55), (s * 0.5, 0.36, -1.15), (s * 0.42, 0.62, -1.65)], 7)
    n = len(P)
    _tube(k, P, [(0.42 + 0.1 * i / (n - 1)) * q for i, q in enumerate(_taper(n, 0.2, 0.01))], COAT, 28, 0.85)
    _tube(k, P[-5:], [0.5, 0.585, 0.6, 0.6, 0.55], COAT2, 28, 0.85)
    a, b = np.array(P[-1]), np.array(P[-2])
    d = (a - b) / np.linalg.norm(a - b)
    _ball(k, a - 0.02 * d, (0.4, 0.4, 0.4), LINING, 0.95, seg=28)


def _tail_tip(k):
    """외투 뒤로 삐져나온 분홍 꼬리 끝 (통통한 하트)."""
    P = _spline([(0.7, -0.9, 0.36), (1.15, -1.55, 0.34), (1.6, -1.92, 0.38), (2.05, -1.84, 0.6)], 7)
    _tube(k, P, [0.3 - 0.1 * i / (len(P) - 1) for i in range(len(P))], PINK, 24, 0.55)

    def heart(q):
        n, V, F = 56, [], []
        for j in range(n + 1):                                                        # 하트 윤곽을 둥글게 부풀림
            t = TAU * j / n
            V.append((0.052 * 16 * math.sin(t) ** 3 * 0.62, 0.052 * 0.62 * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))))
        R = []
        for h in np.linspace(-1, 1, 15):
            w = math.sqrt(max(0.0, 1 - h * h)) ** 0.8
            R.append([(x * w, 0.25 * h, y * w) for x, y in V[:-1]])
        _rings(q, R, PINK, 0.55)
        del F
    _pivot(k, "udheart", (2.18, -1.8, 0.95), heart, rot=(0, -14, 0))


def _face(k):
    """그늘진 얼굴: 어두운 얼굴에 두 눈만."""
    _ball(k, (0, 0, 0), (0.98, 0.9, 0.86), SHADE, 0.95, seg=48)


def _eye_dot(k):
    _ball(k, (0, 0, 0), (0.19, 0.07, 0.22), EYEW, 0.4, 0.25, seg=28)
    _ball(k, (0, 0.055, -0.03), (0.095, 0.045, 0.12), DARK, 0.4, seg=24)


def _puffs(k, N, run=False):
    """모자 틈에서 새는 작은 회색 연기 덩이 (불투명, 그림자 없음)."""
    M = 3
    for i in range(M):
        p = _pivot(k, "udsm_%d" % i, (0, 0, 0), lambda q: (_ball(q, (0, 0, 0), (1, 0.9, 0.9), "#d5d3d6", 0.95, seg=28), _ball(q, (0.62, 0.1, 0.35), (0.62, 0.6, 0.6), "#d5d3d6", 0.95, seg=24)))
        for o in p.children_recursive:
            o.visible_shadow = False
        lo, sc = [], []
        for f in range(1, N + 2):
            t = ((f - 1) / N + i / M) % 1.0
            r = 0.23 * _e(t / 0.3) * (1 - _e((t - 0.62) / 0.36))
            lo.append((f, (-1.0 - 0.42 * t - 0.1 * math.sin(5 * t), -0.25 - (1.5 * t if run else 0.15 * t), 0.42 + 1.25 * t)))
            sc.append((f, (r, r, r)))
        _keys(p, "location", lo, "LINEAR", cyc=True)
        _keys(p, "scale", sc, "LINEAR", cyc=True)


def _seller(k, run):
    N = 24 if run else 48
    J = {}

    def body(q):
        J["coat"] = _pivot(q, "udcoat", (0, 0, 0), lambda z: (_coat_body(z), _collar(z)))
        J["tail"] = _pivot(q, "udtail", (0, 0, 0), _tail_tip)
        for s in (-1, 1):
            J["arm", s] = _pivot(q, "udarm", (s * 0.98, 0.1, 3.05), lambda z, s=s: _sleeve(z, s))

        def head(z):
            _face(z)
            for s in (-1, 1):
                J["eye", s] = _pivot(z, "udeye", (s * 0.34, 0.86, -0.12), _eye_dot, rot=(0, 0, -s * 14))
            _pivot(z, "udhat", (0, 0.02, 0.18), lambda y: (_hat(y), _puffs(y, N, run)), rot=(-7, 0, 0), scale=0.92)
        J["head"] = _pivot(q, "udhead", (0, 0.05, 3.72), head)
    J["body"] = _pivot(k, "udbody", (0, 0, 0), body)
    ch = {}

    def put(j, at, f, v):
        ch.setdefault((j, at), []).append((f, v))
    for f in range(1, N + 2):
        u = (f - 1) / N
        c, s_ = math.cos(TAU * u), math.sin(TAU * u)
        if not run:
            b = 0.5 - 0.5 * c
            put("coat", "scale", f, (1 + 0.012 * b, 1 + 0.02 * b, 1 + 0.012 * b))
            put("head", "location", f, (0, 0.05, 3.72 + 0.05 * b))
            put("head", "rotation_euler", f, (0, 0, 9 * math.sin(TAU * u) * abs(math.sin(TAU * u)) ** 0.4))            # 두리번
            put("tail", "rotation_euler", f, (0, 0, 2.5 * s_))
            for s in (-1, 1):
                put(("arm", s), "rotation_euler", f, (0, -s * 1.5 * b, 0))
            z = 1 - 0.92 * max(0.0, 1 - abs(f - 37) / 3)
        else:
            hop = abs(math.sin(TAU * u))
            put("body", "location", f, (0.12 * s_, 0, 0.3 * hop))
            put("body", "rotation_euler", f, (-7, 9 * s_, 5 * c))
            put("head", "rotation_euler", f, (5, -5 * s_, -3 * c))
            put("tail", "rotation_euler", f, (0, 0, 7 * math.sin(TAU * u - 0.8)))
            for s in (-1, 1):
                put(("arm", s), "rotation_euler", f, (12 + 26 * s * c, -s * (30 + 8 * hop), 0))
            z = 1.12
        for s in (-1, 1):
            put(("eye", s), "scale", f, (1, 1, z))
    for (j, at), seq in ch.items():
        _keys(J[j], at, seq, "LINEAR", cyc=True, deg=at == "rotation_euler")


def ud_seller(k):
    """수상한 판매자 (숨쉬며 두리번 48)."""
    _seller(k, False)


def ud_seller_run(k):
    """뒤뚱뒤뚱 제자리 달리기 24."""
    _seller(k, True)


def ud_hat(k):
    """바닥에 놓인 중절모."""
    _pivot(k, "udhat", (0, 0, 0.04), _hat)


def ud_coat(k):
    """개어 놓은 외투 (폭 3.2, 깊이 2.3, 높이 1.1)."""
    def slab(z, w, d, h, col, dx=0.0):
        n, R = 72, []
        for t in np.linspace(-math.pi / 2, math.pi / 2, 13):
            q, zz = math.cos(t) ** 0.55 if abs(math.cos(t)) > 1e-9 else 0.0, z + h / 2 * math.sin(t)
            g = 1 - 0.2 * (1 - q)
            R.append([(dx + w / 2 * g * math.copysign(abs(math.cos(a)) ** 0.42, math.cos(a)), d / 2 * g * math.copysign(abs(math.sin(a)) ** 0.42, math.sin(a)), zz) for a in TAU * np.arange(n) / n])
        _rings(k, R, col, 0.85, cap=(True, True))
    slab(0.2, 3.2, 2.3, 0.38, COAT)
    slab(0.53, 3.08, 2.2, 0.36, COAT2)
    slab(0.85, 3.0, 2.12, 0.36, COAT)
    P = _spline([(-0.95, -0.75, 1.06), (-1.0, 0.2, 1.08), (-0.45, 0.62, 1.1), (0.0, 0.3, 1.1)], 7)      # 접힌 깃 두 쪽
    for s in (-1, 1):
        _tube(k, [(s * x, y, z) for x, y, z in P], [0.33 * q for q in _taper(len(P), 0.2, 0.3)], COAT2, 22, 0.85, flat=0.38)
    for y in (0.72,):
        _ball(k, (0, y, 1.06), (0.17, 0.17, 0.09), BTN, 0.35, seg=28)


# ================================================================== 멋진 새 드래곤
#        몸, 배, 날개막, 뼈대·짙은 색, 뿔, 뿔 띠, 홍채
COL = dict(
    gold=dict(body="#f0b02e", belly="#fff1c4", wing="#ffd873", bone="#d58a1c", horn="#fff3d6", ring="#c97b1a", iris="#c2452d", crest="#e0672f", pad="#b8322f"),
    blue=dict(body="#2ea7b3", belly="#dcf5ee", wing="#93e2df", bone="#1c7f92", horn="#f3ead2", ring="#1c7f92", iris="#f0a43a", crest="#1c7f92", pad="#f0883e"),
    green=dict(body="#93c945", belly="#f6f8d2", wing="#d0eb93", bone="#639c2e", horn="#a87647", ring="#8a5c34", iris="#8a5ab0", crest="#4f9a3c", pad="#8a5ab0"),
    white=dict(body="#ecdcbd", belly="#fffaf0", wing="#c9c2e6", bone="#c4b394", horn="#a98f73", ring="#8d735a", iris="#5b8fd0", crest="#d9c8a8", pad="#3f6fae"),
)
SEAT = (0.0, -1.45, 4.3)                             # 안장 윗면 가운데 (기본 자세)
BODY_C = (0.0, -0.9, 3.0)


def _loft(k, P, R, color, n=7, sides=36, off=0.0, scale=1.0, rough=0.5, cap=(0.0, 0.0)):
    """등뼈 곡선을 따라가는 매끈한 몸. off: 배쪽으로 밀기 (반지름 배율)."""
    C = _spline(P, n)
    r = [q[0] for q in _spline([(a, 0, 0) for a in R], n)]
    m = len(C)
    out = []
    for i in range(m):
        a, b = np.array(C[max(0, i - 1)]), np.array(C[min(m - 1, i + 1)])
        d = (b - a) / np.linalg.norm(b - a)
        v = np.array((0, d[2], -d[1]))
        v = v / max(1e-6, np.linalg.norm(v))
        out.append(tuple(np.array(C[i]) + v * off * r[i]))
    q = _taper(m, max(cap[0], 1e-3), max(cap[1], 1e-3))
    _tube(k, out, [max(0.02, a * scale * b) for a, b in zip(r, q)], color, sides, rough, up=(1, 0, 0))


def _fin(k, p, h, w, color, back=0.4, th=0.16, rot=0.0):
    """등 볏 한 장: 뒤로 누운 둥근 잎 모양."""
    P = _spline([(0, 0, -0.15), (0, -0.12 * h, h * 0.4), (0, -back * h * 0.6, h * 0.78), (0, -back * h, h)], 6)
    n = len(P)
    _pivot(k, "udfin", p, lambda q: _tube(q, P, [max(0.03, w * (1 - (i / (n - 1)) ** 2.2) ** 0.6) for i in range(n)], color, 20, 0.55, flat=th / w if w > th else 1.0, up=(1, 0, 0)), rot=(rot, 0, 0))


def _torso(k, kind):
    c = COL[kind]
    P = [(0, -3.35, 2.75), (0, -2.7, 2.8), (0, -1.6, 2.95), (0, -0.4, 3.0), (0, 0.7, 3.1), (0, 1.5, 3.3), (0, 1.95, 3.6)]
    R = [0.75, 0.95, 1.1, 1.17, 1.24, 1.1, 0.8]
    _loft(k, P, R, c["body"], cap=(0.12, 0.12))
    _loft(k, P[1:], R[1:], c["belly"], off=0.3, scale=0.83, cap=(0.2, 0.12))
    for s in (-1, 1):                                                                # 어깨와 엉덩이
        _ball(k, (s * 0.85, 0.75, 3.0), (0.62, 0.85, 0.95), c["body"], 0.5)
        _ball(k, (s * 0.8, -2.35, 2.55), (0.7, 0.95, 1.05), c["body"], 0.5)
    # 안장: 윗면이 평평한 방석 (사람 자리)
    z = SEAT[2]
    _ball(k, (0, SEAT[1], z - 0.28), (1.22, 1.12, 0.5), c["pad"], 0.7, seg=56, top=z)
    _tube(k, _spline([(-1.02, SEAT[1] - 0.78, z - 0.02), (-0.6, SEAT[1] - 1.08, z + 0.2), (0, SEAT[1] - 1.18, z + 0.27), (0.6, SEAT[1] - 1.08, z + 0.2), (1.02, SEAT[1] - 0.78, z - 0.02)], 6), [0.17 * q for q in _taper(25, 0.15, 0.15)], c["bone"], 18, 0.5)
    for y in (0.55, 1.2):
        _fin(k, (0, y, 4.25 if y < 1 else 4.27), 0.62, 0.36, c["crest"])


def _neck_pts(fly):
    if fly:
        return [(0, -0.5, -0.35), (0, 0.4, 0.05), (0, 1.3, 0.5), (0, 2.1, 0.75), (0, 2.75, 0.9)], [0.95, 0.92, 0.66, 0.56, 0.54]
    return [(0, -0.45, -0.55), (0, 0.25, 0.1), (0, 0.62, 1.0), (0, 0.7, 1.9), (0, 0.85, 2.6)], [1.0, 0.95, 0.68, 0.57, 0.55]


NECK = (0.0, 1.45, 3.45)


def _neck(k, kind, fly):
    c = COL[kind]
    P, R = _neck_pts(fly)
    _loft(k, P, R, c["body"], cap=(0.12, 0.08))
    _loft(k, P, R, c["belly"], off=0.32, scale=0.8, cap=(0.15, 0.1))
    C = _spline(P, 7)
    r = [q[0] for q in _spline([(a, 0, 0) for a in R], 7)]
    for t in (0.42, 0.6, 0.78):
        i = int(t * (len(C) - 1))
        d = np.array(C[i + 1]) - np.array(C[i - 1])
        d /= np.linalg.norm(d)
        b = np.array((0, -d[2], d[1]))
        _fin(k, tuple(np.array(C[i]) + b * (r[i] - 0.02)), 0.55, 0.32, c["crest"], rot=math.degrees(math.atan2(d[2], d[1])))
    if kind == "gold":                                                               # 비싼 티 나는 목걸이와 보석
        i = int(0.46 * (len(C) - 1))
        p, d = np.array(C[i]), np.array(C[i + 1]) - np.array(C[i - 1])
        d /= np.linalg.norm(d)
        v = np.array((0, d[2], -d[1]))
        rr = r[i] + 0.12
        ring = [p + (v * math.cos(a) * 1.08 + np.array((1, 0, 0)) * math.sin(a)) * rr + v * 0.08 for a in np.linspace(0, TAU, 49)]
        _tube(k, ring, 0.13, "#fff3d6", 16, 0.35)
        q = p + v * (rr * 1.08 + 0.22)
        _ball(k, q, (0.27, 0.2, 0.31), "#d8343b", 0.2, 0.1, seg=36)


def _lid(k, sg, color):
    n, V = 48, []
    prof = [(1.2 * math.cos(a), 1.2 * math.sin(a)) for a in np.linspace(math.pi / 2, 0, 14)] + [(1.18, -0.05), (1.13, -0.06), (1.09, -0.03)]
    prof += [(1.09 * math.cos(a), 1.09 * math.sin(a)) for a in np.linspace(0.12, math.pi / 2, 6)]
    for r, z in prof:
        V.append([(r * math.cos(TAU * i / n), r * math.sin(TAU * i / n), sg * z) for i in range(n)])
    _rings(k, V, color, 0.5)


def _dhead(k, kind, fly, J):
    """머리: 원점 = 머리뼈 가운데, +y 를 봄. 입은 늘 다물고 있음 (이빨 없음)."""
    c = COL[kind]
    _ball(k, (0, 0, 0), (0.86, 0.98, 0.8), c["body"], 0.5, seg=56)
    mr, mc = {"gold": ((0.6, 1.02, 0.44), (0, 0.98, -0.24)), "blue": ((0.66, 0.9, 0.42), (0, 0.95, -0.26)), "green": ((0.62, 0.84, 0.5), (0, 0.9, -0.24)), "white": ((0.58, 0.94, 0.47), (0, 0.94, -0.25))}[kind]
    _ball(k, mc, mr, c["body"], 0.5, seg=56)
    _ball(k, (0, mc[1] - 0.06, mc[2] - 0.2), (mr[0] * 0.92, mr[1] * 0.97, mr[2] * 0.82), c["belly"], 0.55, seg=56)

    def on(x, z, off=0.03):
        q = 1 - (x / mr[0]) ** 2 - ((z - mc[2]) / mr[2]) ** 2
        q2 = 1 - (x / (mr[0] * 0.92)) ** 2 - ((z - mc[2] + 0.2) / (mr[2] * 0.82)) ** 2
        return (x, max(mc[1] + mr[1] * math.sqrt(max(0, q)), mc[1] - 0.06 + mr[1] * 0.97 * math.sqrt(max(0, q2))) + off, z)
    smug = kind == "gold"
    n, P = 25, []
    for i in range(n):                                                               # 다문 입 (금빛: 한쪽만 씩)
        u = 2 * i / (n - 1) - 1
        P.append(on(0.42 * u, mc[2] - 0.2 + (0.13 * u * u + 0.07 * u if smug else 0.13 * u * u)))
    _tube(k, P, [0.038 * q for q in _taper(n, 0.12, 0.12)], "#5a3733", 12, 0.6)
    for s in (-1, 1):
        _ball(k, on(s * 0.2, mc[2] + 0.16, -0.01), (0.075, 0.05, 0.06), c["bone"], 0.6, seg=20)
        _ball(k, (s * 0.6, 0.5, -0.3), (0.36, 0.42, 0.34), c["body"], 0.5, seg=36)      # 볼

        def eye(q):
            _ball(q, (0, 0, 0), (1, 1, 1), WHITE, 0.25, 0.04, seg=48)

            def iris(z):
                _ball(z, (0, 0.6, 0), (0.66, 0.47, 0.72), c["iris"], 0.3, 0.05, seg=40)
                _ball(z, (0, 0.7, 0), (0.36, 0.43, 0.5), DARK, 0.25, seg=36)
                _ball(z, (0.2, 1.02, 0.28), (0.17, 0.1, 0.18), WHITE, 0.3, 0.7, seg=20)
            J["iris", s] = _pivot(q, "iris", (0, 0, 0), iris)
            J["up", s] = _pivot(q, "lidu", (0, 0, 0), lambda z: _lid(z, 1, c["body"]))
            J["dn", s] = _pivot(q, "lidd", (0, 0, 0), lambda z: _lid(z, -1, c["body"]), scale=0.965)
        _pivot(k, "eye", (s * 0.47, 0.64, 0.24), eye, rot=(0, 0, -s * 18), scale=0.34)
        B = _spline([(-s * 0.42, -0.03, -0.03), (-s * 0.1, 0.05, 0.06), (s * 0.2, 0.04, 0.05), (s * 0.44, -0.06, -0.05)], 6)
        _pivot(k, "brow", (s * 0.5, 0.86, 0.66), lambda q: _tube(q, B, [0.095 * w for w in _taper(len(B), 0.35, 0.35)], c["bone"], 14, 0.6), rot=(0, (-s * 12 if smug else s * 9), -s * 24))
    HORNS[kind](k, c)


def _horn(k, P, r, c, bands=()):
    C = _spline(P, 8)
    n = len(C)
    _tube(k, C, [max(0.03, r * (1 - 0.72 * (i / (n - 1))) * (math.sqrt(max(0.0, 1 - max(0.0, (i / (n - 1) - 0.9) / 0.1) ** 2)))) for i in range(n)], c["horn"], 24, 0.45)
    for t in bands:
        i = int(t * (n - 1))
        rr = r * (1 - 0.72 * t)
        _tube(k, C[i - 1:i + 2], [rr + 0.03, rr + 0.06, rr + 0.03], c["ring"], 24, 0.45)


def _h_gold(k, c):
    for s in (-1, 1):                                                                # 뒤로 길게 뻗다 치켜 올라간 뿔
        _horn(k, [(s * 0.45, -0.2, 0.5), (s * 0.72, -0.65, 1.0), (s * 1.0, -1.15, 1.45), (s * 1.12, -1.35, 2.15)], 0.25, c, (0.25, 0.42))
        P = _spline([(s * 0.72, -0.3, 0.05), (s * 1.15, -0.6, 0.2), (s * 1.6, -0.95, 0.5)], 7)
        _tube(k, P, [0.24 * q for q in _taper(len(P), 0.05, 0.7)], c["body"], 20, 0.5, flat=0.45, up=(0, 1, 0))
    for i, (y, h) in enumerate(((0.45, 0.5), (0.12, 0.72), (-0.25, 0.6))):                # 왕관 같은 볏 셋
        _fin(k, (0, y, 0.68 if i != 1 else 0.76), h, 0.22, c["crest"], back=0.35)


def _h_blue(k, c):
    for s in (-1, 1):                                                                # 짧은 뿔과 지느러미 귀
        _horn(k, [(s * 0.35, -0.15, 0.6), (s * 0.5, -0.4, 1.05), (s * 0.55, -0.8, 1.4)], 0.18, c)
        for j, (a, l) in enumerate(((34, 1.25), (4, 1.15), (-26, 0.9))):
            d = np.array((s * math.cos(math.radians(a)), -0.45, math.sin(math.radians(a))))
            p = np.array((s * 0.62, -0.25 - 0.1 * j, 0.1 - 0.12 * j))
            P = _spline([tuple(p), tuple(p + d * l * 0.5), tuple(p + d * l)], 7)
            _tube(k, P, [0.27 * w for w in _taper(len(P), 0.05, 0.75)], c["wing"] if j == 1 else c["crest"], 20, 0.5, flat=0.4, up=(0, 1, 0))
    for y, h, w in ((0.32, 0.42, 0.3), (-0.12, 0.6, 0.25), (-0.56, 0.5, 0.2)):
        _fin(k, (0, y, 0.72 if y > -0.4 else 0.62), h, w, c["crest"], back=0.8)


def _h_green(k, c):
    for s in (-1, 1):                                                                # 나뭇가지처럼 갈라진 뿔
        _horn(k, [(s * 0.38, -0.15, 0.55), (s * 0.62, -0.35, 1.1), (s * 0.95, -0.45, 1.75)], 0.17, c)
        _horn(k, [(s * 0.6, -0.33, 1.02), (s * 0.95, -0.2, 1.2), (s * 1.3, -0.1, 1.3)], 0.12, c)
        P = _spline([(s * 0.7, -0.2, 0.0), (s * 1.2, -0.35, 0.1), (s * 1.65, -0.5, -0.12)], 7)
        _tube(k, P, [0.3 * q for q in _taper(len(P), 0.1, 0.7)], c["crest"], 20, 0.55, flat=0.42, up=(0, 1, 0))      # 잎사귀 귀
    for a, h in ((-26, 0.6), (0, 0.85), (26, 0.6)):                                     # 새싹 볏
        P = [(0, 0, -0.1), (0.4 * h * math.sin(math.radians(a)), -0.08, 0.5 * h), (1.1 * h * math.sin(math.radians(a)), -0.12, h)]
        C = _spline(P, 7)
        _pivot(k, "udleaf", (0, 0.05 - 0.07 * abs(a) / 26, 0.74), lambda q: _tube(q, C, [0.21 * w for w in _taper(len(C), 0.3, 0.8)], c["crest"] if a else "#6db84a", 18, 0.55, flat=0.45, up=(0, 1, 0)))


def _h_white(k, c):
    for s in (-1, 1):                                                                # 옆으로 돌돌 말린 뿔
        P = []
        for i in range(30):
            t = i / 29
            a = math.radians(70 + 400 * t)
            r = 0.56 * (1 - 0.55 * t)
            P.append((s * (0.66 + 0.5 * t), -0.32 - r * math.cos(a) * 0.95 + 0.1, 0.12 + r * math.sin(a)))
        _tube(k, P, [max(0.04, 0.23 * (1 - 0.62 * i / 29)) * (0.5 if i == 29 else 1) for i in range(30)], c["horn"], 22, 0.5)
    for x, y, z, r in ((0, 0.42, 0.72, 0.27), (-0.26, 0.2, 0.76, 0.27), (0.26, 0.2, 0.76, 0.27), (0, 0.0, 0.9, 0.33), (-0.22, -0.32, 0.76, 0.3), (0.22, -0.32, 0.76, 0.3), (0, -0.6, 0.6, 0.32)):
        _ball(k, (x, y, z), (r, r, r * 0.95), c["belly"], 0.8, seg=28)                      # 몽실몽실한 앞머리


HORNS = dict(gold=_h_gold, blue=_h_blue, green=_h_green, white=_h_white)
NC = {True: (0, 3.05, 1.12), False: (0, 1.0, 2.95)}                                      # 목 마디 기준 머리 자리


def _tail(k, kind, fly):
    """꼬리: 원점 = 엉덩이 끝."""
    c = COL[kind]
    P = [(0, 0.7, 0.1), (0, -0.2, -0.05), (0, -1.2, -0.1), (0, -2.2, 0.0), (0, -3.1, 0.2)] if fly else [(0, 0.7, 0.1), (0.05, -0.2, -0.3), (0.5, -1.1, -1.1), (1.5, -1.6, -1.85), (2.7, -1.3, -1.95)]
    R = [0.8, 0.66, 0.42, 0.27, 0.14]
    _loft(k, P, R, c["body"], cap=(0.1, 0.06))
    C = _spline(P, 7)
    for t in (0.36, 0.55, 0.74):
        i = int(t * (len(C) - 1))
        r = float(np.interp(t * 4, range(5), R))
        _fin(k, (C[i][0], C[i][1], C[i][2] + r - 0.05), 0.5 - 0.15 * t, 0.26 - 0.08 * t, c["crest"], back=0.7)
    e, d = np.array(C[-1]), np.array(C[-1]) - np.array(C[-3])
    d /= np.linalg.norm(d)
    yaw = math.degrees(math.atan2(-d[0], d[1])) + 180                                     # 꼬리 끝 장식이 바깥을 봄

    def tip(q):
        if kind == "gold":                                                           # 마름모 깃
            _ball(q, (0, -0.45, 0), (0.5, 0.75, 0.16), c["crest"], 0.5, fn=lambda u: 1 - 0.28 * abs(math.sin(2 * math.atan2(u[1], u[0]))))
        elif kind == "blue":                                                         # 두 갈래 지느러미
            for s in (-1, 1):
                L = _spline([(0, 0.1, 0), (s * 0.4, -0.5, 0.02), (s * 0.95, -0.95, 0.0)], 7)
                _tube(q, L, [0.27 * w for w in _taper(len(L), 0.1, 0.75)], c["crest"], 20, 0.5, flat=0.42)
        elif kind == "green":                                                        # 잎사귀
            _ball(q, (0, -0.5, 0), (0.42, 0.8, 0.15), c["crest"], 0.55, fn=lambda u: 1 - 0.12 * max(0.0, -u[1]) * (1 - abs(u[1])))
        else:                                                                        # 솜뭉치
            for x, y, z, r in ((0, -0.4, 0, 0.42), (0.26, -0.15, 0.1, 0.3), (-0.26, -0.15, 0.1, 0.3), (0, -0.72, 0.08, 0.3), (0, -0.2, 0.3, 0.28)):
                _ball(q, (x, y, z), (r, r, r), c["belly"], 0.8, seg=28)
    _pivot(k, "udtip", tuple(e), tip, rot=(0, 0, yaw - 180))


def _dleg(k, s, hind, c):
    """다리: 원점 = 어깨/엉덩이 마디, 아래로 뻗음."""
    if hind:
        P, R, zf = [(0, 0.1, 0.1), (s * 0.12, 0.35, -0.75), (s * 0.12, -0.25, -1.5), (s * 0.12, -0.05, -2.2)], [0.66, 0.56, 0.32, 0.3], -2.3
    else:
        P, R, zf = [(0, 0, 0.1), (s * 0.08, -0.12, -0.9), (s * 0.08, 0.08, -1.8), (s * 0.08, 0.1, -2.65)], [0.55, 0.45, 0.31, 0.29], -2.75
    C = _spline(P, 7)
    _tube(k, C, [q[0] for q in _spline([(a, 0, 0) for a in R], 7)], c["body"], 28, 0.5)
    x, y = P[-1][0], P[-1][1] + 0.22
    _ball(k, (x, y, zf), (0.42, 0.6, 0.36), c["body"], 0.5, seg=36, floor=zf - 0.18)
    for t in (-1, 0, 1):
        _ball(k, (x + t * 0.25, y + 0.52 - 0.08 * abs(t), zf - 0.03), (0.14, 0.2, 0.15), c["horn"], 0.45, seg=24, floor=zf - 0.15)


W1 = 3.0                                                                             # 안쪽 날개 길이


def _sheet(k, lead, trail, L, s, color, nu=37, nv=9, th=0.055):
    """얇은 날개막 (가운데가 조금 도톰하고 가장자리는 닫힘)."""
    V, F = [], []
    for sg in (1, -1):
        for i in range(nu):
            u = i / (nu - 1)
            a, b = np.array(lead(u)), np.array(trail(u))
            for j in range(nv):
                v = j / (nv - 1)
                p = a + (b - a) * v
                V.append((s * p[0], p[1], sg * th * math.sin(math.pi * v) ** 0.5 if 0 < j < nv - 1 else 0.0))
    o = nu * nv
    for b, fl in ((0, 0), (o, 1)):
        for i in range(nu - 1):
            for j in range(nv - 1):
                q = (b + i * nv + j, b + (i + 1) * nv + j, b + (i + 1) * nv + j + 1, b + i * nv + j + 1)
                F.append(q[::-1] if fl else q)
    for i in (0, nu - 1):
        for j in range(nv - 1):
            F.append((i * nv + j, i * nv + j + 1, o + i * nv + j + 1, o + i * nv + j))
    del L
    return _smooth(k, V, F, color, 0.6)


def _wing(k, s, kind, J):
    """날개: 원점 = 어깨 날개 마디. 몸 바깥으로 뻗고 뒤쪽이 뒷가장자리. 안쪽·바깥쪽 두 마디."""
    c = COL[kind]
    wl = lambda u: (W1 * u, 0.42 + 0.75 * math.sin(math.pi / 2 * u))
    wt = lambda u: (W1 * u, -0.55 - 1.75 * u + 0.32 * math.sin(math.pi * u))
    _sheet(k, wl, wt, W1, s, c["wing"])
    P = [(s * wl(u)[0], wl(u)[1], 0) for u in np.linspace(-0.12, 1, 16)]
    _tube(k, P, [0.27 - 0.08 * i / 15 for i in range(16)], c["bone"], 20, 0.5)
    _tube(k, [(s * wt(u)[0], wt(u)[1], 0) for u in np.linspace(0, 1, 14)], 0.075, c["wing"], 12, 0.6)
    L2, y0, y1 = 4.6, wl(1)[1], wt(1)[1]
    ends = [(0.0, y1), (1.75, y1 - 0.55), (3.4, y1 - 0.25), (L2, y1 + 1.2)]

    def lead(u):
        return (L2 * u, y0 + (ends[-1][1] - y0) * u ** 2.2 + 0.35 * math.sin(math.pi * u))

    def trail(u):
        x = L2 * u
        for a, b in zip(ends, ends[1:]):
            if x <= b[0] + 1e-9:
                t = (x - a[0]) / (b[0] - a[0])
                return (x, a[1] + (b[1] - a[1]) * t + 0.42 * math.sin(math.pi * t))
        return ends[-1]

    def outer(q):
        _sheet(q, lead, trail, L2, s, c["wing"], nu=61)
        A = [(s * lead(u)[0], lead(u)[1], 0) for u in np.linspace(0, 1, 24)]
        _tube(q, A, [0.19 - 0.12 * i / 23 for i in range(24)], c["bone"], 18, 0.5)
        for x, y in ends[:-1]:
            B = [(s * x * t, y0 + (y - y0) * t, 0) for t in np.linspace(0, 1.02, 10)]
            _tube(q, B, [(0.15 if x else 0.13) - 0.07 * i / 9 for i in range(10)], c["bone"], 16, 0.5)
        _tube(q, [(s * trail(u)[0], trail(u)[1], 0) for u in np.linspace(0, 1, 49)], 0.06, c["wing"], 12, 0.6)
        _ball(q, (0, y0, 0), (0.24, 0.24, 0.24), c["bone"], 0.5, seg=28)
        _horn(q, [(0, y0, 0), (s * 0.05, y0 + 0.35, 0.05), (s * 0.02, y0 + 0.6, 0.2)], 0.13, c)
    J["out", s] = _pivot(k, "udwout", (s * W1, 0, 0), outer)


WR = (0.72, 0.62, 3.75)
BOB = 0.26


def _dpose(kind, fly, f):
    """마디 값 (도 단위)."""
    N = 24 if fly else 48
    u = (f - 1) / N % 1.0
    c, s = math.cos(TAU * u), math.sin(TAU * u)
    if fly:                                                                          # f=1 날개 맨 위 -> 13 맨 아래
        return dict(body=(0, 0, BOB * -math.cos(TAU * u - 0.5)), brot=(1.2 * s, 0, 0), neck=(-1.5 * s, 0, 0), head=(1.5 * math.sin(TAU * u - 0.5), 0, 0), tail=(5 * math.sin(TAU * u - 1.0), 0, 0),
                    win=5 + 25 * c, wout=-2 + 24 * math.cos(TAU * u - 0.95), sweep=-4, lid=(34 if kind == "gold" else 52, -62), bs=1.0)
    b = 0.5 - 0.5 * c
    up = {"gold": 5, "blue": 1, "green": -1, "white": 3}[kind]
    p = dict(body=(0, 0, 0), brot=(0, 0, 0), neck=(up * 0.4 + 1.2 * b, 0, 0), head=(up + 1.5 * b, (4 if kind == "gold" else 3) * s, (9 if kind == "gold" else 6) * s), tail=(0, 0, 4 * s),
             win=52 + 3 * b, wout=-100 - 3 * b, sweep=-24, lid=(16 if kind == "gold" else 50, -58), bs=1 + 0.018 * b)
    d = abs((f - 1) % 48 + 1 - {"gold": 31, "blue": 20, "green": 36, "white": 27}[kind])
    if d < 4:
        t = _e(1 - d / 4)
        p["lid"] = (p["lid"][0] + (-16 - p["lid"][0]) * t, p["lid"][1] + (-20 - p["lid"][1]) * t)
    return p


def _dragon(k, kind, fly):
    c = COL[kind]
    N = 24 if fly else 48
    J = {}

    def body(q):
        J["torso"] = _pivot(q, "udtorso", BODY_C, lambda z: _pivot(z, "udt", tuple(-v for v in BODY_C), lambda y: _torso(y, kind)))

        def neck(z):
            _neck(z, kind, fly)
            J["head"] = _pivot(z, "udhead", NC[fly], lambda y: _dhead(y, kind, fly, J), scale=1.12)
        J["neck"] = _pivot(q, "udneck", NECK, neck)
        J["tail"] = _pivot(q, "udtail", (0, -3.0, 2.75), lambda z: _tail(z, kind, fly))
        for s in (-1, 1):
            _pivot(q, "udlegf", (s * 1.0, 0.85, 2.93), lambda z, s=s: _dleg(z, s, False, c), rot=(-78, 0, 0) if fly else (0, 0, 0))
            _pivot(q, "udlegh", (s * 0.98, -2.35, 2.48), lambda z, s=s: _dleg(z, s, True, c), rot=(-72, 0, 0) if fly else (0, 0, 0))
            J["win", s] = _pivot(q, "udwin", (s * WR[0], WR[1], WR[2]), lambda z, s=s: _wing(z, s, kind, J))
    J["body"] = _pivot(k, "ud_dbody", (0, 0, 0), body)
    ch = {}

    def put(j, at, f, v):
        ch.setdefault((j, at), []).append((f, tuple(v)))
    for f in range(1, N + 2):
        p = _dpose(kind, fly, f)
        put("body", "location", f, p["body"]), put("body", "rotation_euler", f, p["brot"])
        put("torso", "scale", f, (p["bs"], 1, p["bs"]))
        for j in ("neck", "head", "tail"):
            put(j, "rotation_euler", f, p[j])
        for s in (-1, 1):
            put(("win", s), "rotation_euler", f, (0, -s * p["win"], s * p["sweep"]))
            put(("out", s), "rotation_euler", f, (0, -s * p["wout"], 0))
            tl = 12 if kind == "gold" else -6
            put(("up", s), "rotation_euler", f, (p["lid"][0], -s * tl, 0))
            put(("dn", s), "rotation_euler", f, (p["lid"][1], 0, 0))
            put(("iris", s), "rotation_euler", f, (-4 if kind == "gold" else 0, 0, s * 13))
    for (j, at), seq in ch.items():
        rot = at == "rotation_euler"
        if all(max(abs(x - y) for x, y in zip(v, seq[0][1])) < 1e-6 for _, v in seq):
            setattr(J[j], at, tuple(math.radians(x) for x in seq[0][1]) if rot else seq[0][1])
        else:
            _keys(J[j], at, seq, "LINEAR", cyc=True, deg=rot)


def _maker(kind, fly):
    def b(k):
        _dragon(k, kind, fly)
    b.__name__ = "ud_%s_%s" % (kind, "fly" if fly else "stand")
    b.__doc__ = b.__name__
    return b


BUILDERS = dict(ud_seller=ud_seller, ud_seller_run=ud_seller_run, ud_hat=ud_hat, ud_coat=ud_coat)
SIZES = dict(ud_seller=dict(size=(4.8, 4.0, 5.2)), ud_seller_run=dict(size=(4.8, 4.0, 5.5)), ud_hat=dict(size=(3.6, 3.7, 1.6)), ud_coat=dict(size=(3.2, 2.3, 1.2)))
for _k in COL:
    for _f in (False, True):
        _b = _maker(_k, _f)
        BUILDERS[_b.__name__] = _b
        SIZES[_b.__name__] = dict(size=(15.5, 11.5, 7.5) if _f else (9.0, 9.0, 8.0))
NAMES = list(BUILDERS)

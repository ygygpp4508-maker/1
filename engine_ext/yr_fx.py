# -*- coding: utf-8 -*-
"""41편 "범인이 탐정을 고용했다" 효과와 소품 넷(난로, 눈사람, 발 대야, 책상). 전부 직접 모델링 (2026-12, 상업용 OK). 실제 작품의 디자인을 닮지 않은 창작 모양.

kingdom_props 끝에서 BUILDERS / SIZES 에 합쳐 proplib 에서 쓴다 (yr_fx_install.py).
바닥 z = 0, 앞 = +y (카메라 쪽), 캐릭터 키 약 5. 앞에서 보면 +x 가 화면 왼쪽.
키프레임은 장면 첫 프레임 = 1 기준. 늦추려면 props 의 delay.
반투명 재질 없음 (사라짐 = 크기 0), 번쩍임 없음 (밝기는 안 바뀌고 크기만 바뀜), 그림자 없음. 같은 방향 면은 0.08 이상 띄움.
"""
import math
import random

import dr_props as D
import game_props as G
import gp_props as P
import tw_props as T
import yg_props as Y

_prism, _mesh = G._prism, G._mesh
_keys, _pivot = T._keys, T._pivot
_cyc, _sin = D._cyc, D._sin
_ease, _spark_shape = P._ease, P._spark_shape
_curve, _stube, _blob, _bevel, _ramp, _paint = Y._curve, Y._stube, Y._blob, Y._bevel, Y._ramp, Y._paint
TAU = 2 * math.pi

def _s3(s):
    return (s, s, s)


def _cut0(s, lim=0.14):
    """아주 작아지면 아예 안 보이게."""
    return 0.0 if s < lim else s


def _puffy_star(k, R, col, hi, emit=0.6):
    """통통한 다섯 갈래 별 (앞뒤로 볼록, 원점 = 가운데)."""
    n, m = 100, 10
    V, F = [], []

    def edge(a):
        b = (a - math.pi / 2) % (TAU / 5)
        b = abs(b - TAU / 10) / (TAU / 10)                      # 끝 1, 오목한 곳 0
        return R * (0.54 + 0.46 * (0.25 * b + 0.75 * b ** 2.0))
    for sg in (1, -1):
        for j in range(m + 1):
            q = j / m
            for i in range(n):
                a = TAU * i / n
                e = edge(a) * q
                V.append((e * math.cos(a), sg * 0.34 * R * math.sqrt(max(0.0, 1 - q ** 2.2)), e * math.sin(a)))
    o = (m + 1) * n
    for s in (0, o):
        for j in range(m):
            F += [(s + j * n + i, s + j * n + (i + 1) % n, s + (j + 1) * n + (i + 1) % n, s + (j + 1) * n + i) for i in range(n)]
    import bmesh
    bm = bmesh.new()
    vs = [bm.verts.new(v) for v in V]
    for f in F:
        bm.faces.new([vs[j] for j in f])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4 * max(1.0, R))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = k._ob(bm, col, (0, 0, 0), (0, 0, 0), 0.5, emit, 0.0, True)
    return _paint(ob, lambda x, y, z: _ramp([(0.0, hi), (0.25, hi), (0.72, col)], math.hypot(x, z) / R), rough=0.5, emit=emit)


def _rise(k, name, fn, P0, ph, path, size, n=24, rot=None):
    """떠가며 나타났다 사라지는 조각 (P0 반복). path(q) -> 자리, size(q) -> 크기, rot(q) -> 각도 (q 0..1)."""
    p = _pivot(k, name, (0, 0, 0), fn)
    L, S, Q = [], [], []
    for j in range(n + 1):
        q = ((j % n) / n + ph) % 1.0
        f = 1 + j * P0 / n
        L.append((f, path(q)))
        S.append((f, _s3(size(q))))
        if rot:
            Q.append((f, rot(q)))
    _keys(p, "location", L, "LINEAR", cyc=True)
    _keys(p, "scale", S, "LINEAR", cyc=True)
    if rot:
        _keys(p, "rotation_euler", Q, "LINEAR", cyc=True, deg=True)
    return p


def _bump(q, a=0.25, b=0.45):
    """0 -> 1 -> 0 (커지는 구간 a, 사라지는 구간 b)."""
    return _cut0(_ease(min(1.0, q / a, (1 - q) / b)), 0.32)


def _puff(k, R, col, seed=0):
    """통통한 먼지·구름 한 덩이."""
    r = random.Random(seed)
    b = [(0, 0, 0, R)]
    for j in range(5):
        a = TAU * j / 5 + r.uniform(-0.3, 0.3)
        b.append((0.62 * R * math.cos(a), 0.45 * R * r.uniform(-1, 1), 0.50 * R * math.sin(a), R * r.uniform(0.62, 0.76)))
    return _blob(k, b, col, voxel=max(0.03, 0.12 * R), smooth=10, rough=1.0, emit=0.22)


INK = "#3b3560"
SNOW = [(-1.0, "#a9bce0"), (-0.35, "#cddaf1"), (0.35, "#e6eefa"), (1.0, "#f3f7fd")]
STAR = "#e8b53a"


def _tube(kk, P3, rad, col, grow=0.0, y=0.0, n=8, sides=28, **kw):
    """양 끝이 반달로 둥근 관. P3 = [(x, y, z)] (화면을 보는 앞은 +y)."""
    from mathutils import Vector
    P_ = [Vector(p) + Vector((0, y, 0)) for p in P3]
    R_ = [r + grow for r in rad]
    a, b = (P_[0] - P_[1]).normalized(), (P_[-1] - P_[-2]).normalized()
    cap = ((0.38, 0.925), (0.70, 0.714), (0.90, 0.436), (0.985, 0.17))
    pts = [P_[0] + a * R_[0] * u for u, _ in cap[::-1]] + P_ + [P_[-1] + b * R_[-1] * u for u, _ in cap]
    rs = [R_[0] * v for _, v in cap[::-1]] + R_ + [R_[-1] * v for _, v in cap]
    return _stube(kk, [tuple(p) for p in pts], rs, col, n=n, sides=sides, **kw)


def _line(a, b, m=3):
    return [tuple(a[i] + (b[i] - a[i]) * j / m for i in range(3)) for j in range(m + 1)]


def _teardrop(kk, R, col="#8fd3f4", hi="#ffffff"):
    """통통한 물방울 (원점 = 둥근 배 가운데, 끝은 위)."""
    ob = G._lathe(kk, _curve([(0.0, -1.0 * R), (0.62 * R, -0.80 * R), (0.98 * R, -0.18 * R), (0.80 * R, 0.48 * R), (0.36 * R, 1.15 * R), (0.10 * R, 1.62 * R), (0.0, 1.75 * R)], 5), col, sides=36, rough=0.3, emit=0.25)
    _paint(ob, lambda x, y, z: _ramp([(-1.0, "#5fb0e6"), (-0.1, "#8fd3f4"), (1.6, "#d5f1fd")], z / R), rough=0.3, emit=0.25)
    kk.sphere(0.24 * R, (0.34 * R, 0.84 * R, 0.10 * R), hi, scale=(0.8, 0.5, 1.25), rough=0.4, emit=0.4)


# ================================================================== 음표, 잠, 땀, 눈물, 반짝
def yr_note(k):
    """통통한 음표 셋이 살랑이며 떠오름 (48 반복, 폭 5, 높이 4.6, 원점 = 노래가 나오는 자리. 남색 테)."""
    def note(kk, col, two):
        def part(grow, y, c, **kw):
            heads = ((0.0, 0.0), (-0.95, -0.12)) if two else ((0.0, 0.0),)
            for hx, hz in heads:
                _pivot(kk, "nh", (hx, y, hz), lambda q: q.sphere(1.0, (0, 0, 0), c, scale=(0.36 + grow, 0.26 + grow, 0.27 + grow), **kw), rot=(0, 20, 0))
                _tube(kk, _line((hx - 0.27, 0, hz + 0.10), (hx - 0.27, 0, 1.18 + (hz if two else 0))), [0.085] * 4, c, grow, y, **kw)
            if two:
                _tube(kk, _line((-0.27, 0, 1.18), (-1.22, 0, 1.06)), [0.15] * 4, c, grow, y, **kw)
            else:
                _tube(kk, [(-0.27, 0, 1.18), (-0.46, 0, 1.00), (-0.74, 0, 0.80), (-0.76, 0, 0.48)], [0.10, 0.15, 0.12, 0.07], c, grow, y, **kw)
        part(0.10, -0.24, INK, rough=0.7)
        part(0.0, 0.0, col, rough=0.5, emit=0.25)
    for i, (x0, col, two) in enumerate(((1.25, "#ffcf4a", False), (0.12, "#7fd0f0", True), (-1.40, "#ff9aa8", False))):
        _rise(k, "note", lambda kk: note(kk, col, two), 48, i / 3.0,
              lambda q: (x0 * (0.35 + 1.25 * q) + 0.24 * math.sin(TAU * q + 2 * i), 0.55 * (i - 1), 0.2 + 3.3 * q),
              lambda q: 0.95 * _bump(q, 0.22, 0.22), n=48, rot=lambda q: (0, 13 * math.sin(TAU * 2 * q + i), 0))


def _zed(kk, s, col):
    w, h = 0.42 * s, 0.50 * s
    st = [((w, 0, h), (-w, 0, h)), ((-w, 0, h), (w, 0, -h)), ((w, 0, -h), (-w, 0, -h))]
    for g, y, c, kw in ((0.09 * s ** 0.5, -0.22 * s, INK, dict(rough=0.7)), (0.0, 0.0, col, dict(rough=0.5, emit=0.25))):
        for a, b in st:
            _tube(kk, _line(a, b), [0.135 * s] * 4, c, g, y, **kw)


def yr_zzz(k):
    """새근새근 자는 표시: 코끝에서 부풀었다 줄어드는 둥근 잠 방울 하나와 Z 셋이 화면 오른쪽 위로 떠오름 (48 반복, 폭 3.8, 높이 4.2, 원점 = 코끝)."""
    def bub(kk):
        R = 0.42
        kk_ob = _blob(kk, [(0, 0, 0, R)], "#bfe6fb", voxel=0.035, smooth=6, rough=0.3, emit=0.3)
        _paint(kk_ob, lambda x, y, z: _ramp([(-1.0, "#c9b8f2"), (-0.3, "#bcdcfb"), (0.5, "#cdeffc"), (1.0, "#f3fdff")], (z + 0.35 * x) / R), rough=0.3, emit=0.3)
        _stube(kk, [(0.66 * R * math.cos(math.radians(a)), 0.78 * R, 0.66 * R * math.sin(math.radians(a))) for a in (28, 45, 62, 80)], [0.02 * R, 0.10 * R, 0.10 * R, 0.02 * R], "#ffffff", sides=14, rough=0.4, emit=0.45)
    p = _pivot(k, "bub", (0, 0, 0), bub)
    f = lambda u: 0.72 - 0.28 * math.cos(TAU * u)
    _cyc(p, "scale", lambda u: _s3(f(u)), 48)
    _cyc(p, "location", lambda u: (-0.40 * f(u), 0.40 * f(u), -0.10 * f(u)), 48)
    for i in range(3):
        _rise(k, "zed", lambda kk: _zed(kk, 0.85, ("#dfe8ff", "#ffe39a", "#c9f0f6")[i]), 48, i / 3.0,
              lambda q: (-0.65 - 2.2 * q - 0.14 * math.sin(TAU * 1.5 * q), -0.25, 0.55 + 3.1 * q),
              lambda q: (0.52 + 0.44 * q) * _bump(q, 0.18, 0.16), n=48, rot=lambda q: (0, 10 + 9 * math.sin(TAU * q + 1), 0))


def yr_sweat(k):
    """머리 옆에서 톡톡 흐르는 땀방울 셋 (48 반복, 폭 3.8, 높이 1.9, 원점 = 머리 가운데. 얼굴 앞은 비움)."""
    for i, (x, z, R, ph, dx) in enumerate(((-1.02, 0.62, 0.22, 0.0, -0.34), (1.02, 0.50, 0.19, 0.5, 0.34), (-1.70, 0.14, 0.16, 0.45, -0.20))):
        _rise(k, "drop", lambda kk: _teardrop(kk, R), 48, ph,
              lambda q: (x + dx * q, 0.35, z + 0.25 * math.sin(math.pi * min(1.0, 1.6 * q)) - 0.95 * q * q), lambda q: _bump(q, 0.18, 0.18), n=48,
              rot=lambda q: (0, (-32 if x < 0 else 32) * (1 - 0.6 * q), 0))


def yr_tear(k):
    """기쁜 눈물: 두 눈에서 퐁퐁 솟아 뺨 바깥으로 흐르는 물방울 (48 반복, 폭 2.6, 높이 1.7, 원점 = 머리 가운데, 방울은 얼굴 앞 y 0.72)."""
    for i in range(4):
        s = 1 if i % 2 else -1
        R = 0.125 if i < 2 else 0.105
        _rise(k, "drop", lambda kk: _teardrop(kk, R), 48, (0.0, 0.0, 0.5, 0.5)[i] + (0.08 if s > 0 else 0),
              lambda q: (s * (0.40 + 0.72 * q), 0.74 - 0.10 * q, 0.02 + 0.85 * q - 1.75 * q * q), lambda q: _bump(q, 0.16, 0.16), n=48,
              rot=lambda q: (0, s * (52 - 60 * q), 0))


def yr_shine(k):
    """단추가 반짝 (1 -> 12, 13 부터 안 보임. 폭 2.6, 원점 = 반짝이는 자리 가운데, 판은 y 0.1~0.3 앞)."""
    for i, (x, z, R, f0, y, col) in enumerate(((0, 0, 1.25, 1, 0.12, "#ffe08a"), (0, 0, 0.72, 1, 0.24, "#fffbe8"), (-0.95, 0.62, 0.42, 3.5, 0.18, "#fff3c4"), (0.88, -0.58, 0.36, 4.5, 0.18, "#fff3c4"))):
        p = _pivot(k, "shine", (x, y, z), lambda kk: _pivot(kk, "d", (0, 0, 0), lambda c: _spark_shape(c, R, col, 0.55, th=0.13), rot=(0, 45 if i == 1 else 0, 0)))
        S, Q = [], []
        for f in range(1, 14):
            t = (f - f0) / (12.5 - f0)
            s = _ease((f - f0 + 1) / 3.2) * (1 - _ease((t - 0.42) / 0.58)) if t > -0.2 else 0.0
            S.append((f, _s3(_cut0(s, 0.16) if f < 13 else 0.0)))
            Q.append((f, (0, -40 * _ease((f - 1) / 12.0), 0)))
        _keys(p, "scale", S, "LINEAR")
        _keys(p, "rotation_euler", Q, "LINEAR", deg=True)


# ================================================================== 눈
def _flake(kk, R, kind):
    """굵은 눈송이: 0 둥근 눈뭉치, 1 여섯 갈래."""
    if kind == 0:
        _blob(kk, [(0, 0, 0, R), (0.45 * R, 0.1 * R, 0.35 * R, 0.62 * R), (-0.5 * R, 0, 0.2 * R, 0.6 * R), (0.1 * R, -0.1 * R, -0.5 * R, 0.62 * R)], "#eaf1fc", voxel=0.16 * R, smooth=6, rough=0.9, emit=0.2)
        return
    for i in range(3):
        a = math.radians(60 * i + 30)
        d = (1.75 * R * math.cos(a), 0, 1.75 * R * math.sin(a))
        _tube(kk, _line((-d[0], 0, -d[2]), d), [0.27 * R] * 4, "#f2f7ff", 0.0, 0.0, n=3, sides=14, rough=0.8, emit=0.22)
    for i in range(6):
        a = math.radians(60 * i + 30)
        kk.sphere(0.42 * R, (1.62 * R * math.cos(a), 0, 1.62 * R * math.sin(a)), "#f2f7ff", rough=0.8, emit=0.22)
    kk.sphere(0.58 * R, (0, 0, 0), "#f2f7ff", rough=0.8, emit=0.22)


def _snowfall(k, cols, ys, rr, seed, top=13.6, gap=4.6, loops=3):
    """cols = 줄마다 x. 한 줄의 눈송이가 gap 만큼 떨어져 줄지어 내림: 48 프레임에 한 칸이라 이음매가 없음 (48 * loops 프레임까지 이어서 내림)."""
    r = random.Random(seed)
    m = int(math.ceil(top / gap)) + 1
    for c, x0 in enumerate(cols):
        y0, R, kind = r.uniform(*ys), r.uniform(*rr), (0, 1, 0, 0, 1, 0, 1, 0, 0, 0, 1, 0, 0, 1, 1, 0, 0)[c % 17]
        off, ph, sw, sp = (c * 0.7548777 + 0.1) % 1.0, r.uniform(0, TAU), r.uniform(0.25, 0.5), r.choice((-1, 1))
        for j in range(-loops, m):
            def st(u):
                w = j + off + u                                 # 위에서부터 몇 칸 내려왔나
                z = top - gap * w
                s = _ease((top - z) / 0.8) * _ease((z - 0.12) / 0.55) if 0.12 < z < top else 0.0
                return (x0 + sw * math.sin(TAU * w / 2.0 + ph) * 1.0, y0, min(top, max(0.1, z))), _s3(_cut0(s, 0.42)), (12 * math.sin(TAU * w / 2.0 + ph), sp * 60 * w + 30 * c, 0)
            U = [f / 48.0 for f in range(0, 48 * loops + 1, 3)]
            if not any(st(u)[1][0] > 0 for u in U):
                continue
            p = _pivot(k, "flake", (0, 0, 0), lambda kk: _flake(kk, R, kind))
            _keys(p, "location", [(1 + 48 * u, st(u)[0]) for u in U], "LINEAR")
            _keys(p, "scale", [(1 + 48 * u, st(u)[1]) for u in U], "LINEAR")
            _keys(p, "rotation_euler", [(1 + 48 * u, st(u)[2]) for u in U], "LINEAR", deg=True)


def yr_snow(k):
    """굵은 눈송이가 인물 뒤에서 내림 (48 반복, 144 까지 이어짐. 폭 14, z 0~13.6, y -1.8~-5, 원점 = 바닥 가운데)."""
    _snowfall(k, [-6.8 + 13.6 * ((i * 0.5698403 + 0.21) % 1.0) for i in range(17)], (-5.0, -1.9), (0.19, 0.28), 5)


def yr_snowf(k):
    """굵은 눈송이가 인물 앞에서 드문드문 내림 (48 반복, 144 까지 이어짐. 폭 12, 가운데 폭 3 은 비움, z 0~13.6, y 2~4.5, 원점 = 바닥 가운데)."""
    _snowfall(k, [2.3, -2.5, 4.2, -4.4, 5.8, -5.9], (2.0, 4.5), (0.20, 0.27), 8, gap=6.8)


# ================================================================== 아치 창 햇살
def _beam(k, grow):
    """바닥에 드리운 아치 창 모양 햇살 (네 칸, z 0.08)."""
    w0, w1, y0, L, vb, g, vm, dv = 2.7, 3.9, 0.35, 13.5, 0.66, 0.055, 0.45, 0.016

    def pt(u, v):
        return (u * (w0 + (w1 - w0) * v), L * v, 0.08)

    def edge(v):
        return 1.0 if v <= vb else math.sqrt(max(0.0, 1 - ((v - vb) / (1 - vb)) ** 2))

    def b(kk):
        nu, nv = 14, 40
        for sg in (1, -1):
            for a0, a1 in ((0.0, vm - dv), (vm + dv, 1.0)):
                if a1 == 1.0:
                    a1 = vb + (1 - vb) * math.sqrt(1 - g * g)
                V, F = [], []
                for j in range(nv + 1):
                    q = j / nv
                    v = a0 + (a1 - a0) * (1 - (1 - q) ** 1.8 if a1 > vb else q)
                    e = max(g, edge(v))
                    for i in range(nu + 1):
                        V.append(pt(sg * (g + (e - g) * i / nu), v))
                m = nu + 1
                for j in range(nv):
                    for i in range(nu):
                        f = (j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i)
                        F.append(f if sg > 0 else f[::-1])
                ob = _mesh(kk, V, F, "#f7bd84", 0.95, 0.10, smooth=False)
                _paint(ob, lambda x, y, z: _ramp([(0.0, "#fbcb96"), (0.5, "#f6b87f"), (1.0, "#e9a06e")], y / L), rough=0.95, emit=0.10)
    p = _pivot(k, "beam", (0, y0, 0), b)
    if grow:
        S = []
        for f in range(1, grow + 1):
            t = _ease((f - 1.0) / (grow - 1.0))
            S.append((f, (0.80 + 0.20 * t, 0.04 + 0.96 * t, 1) if f > 1 else _s3(0.0)))
        _keys(p, "scale", S, "LINEAR")


def yr_beam(k):
    """아치 창에서 앞바닥으로 뻗는 살구빛 햇살 (1 -> 20 에 앞으로 쭉 뻗고 멈춤. 폭 5.4~7.8, 길이 13.5, z 0.08). 원점 = 창 가운데 아래 바닥 (창 벽 (0, -8, 0) 에 놓음)."""
    _beam(k, 20)


def yr_beam_on(k):
    """yr_beam 이 다 뻗은 채 멈춘 것."""
    _beam(k, 0)


# ================================================================== 무쇠 난로
IRON, IRON_HI, BRASS = "#474c5c", "#5d6478", "#d9a24a"
FIRE = [(0.0, "#fff0a0"), (0.32, "#ffd445"), (0.62, "#ff9a2a"), (0.86, "#f4622a"), (1.0, "#e2401f")]


def _flame(k, r, h, lean=0.18, ph=0.0, emit=0.6, st=FIRE):
    """통통한 불꽃 한 덩이 (원점 = 바닥). 앞뒤에서 보면 속은 노랑, 가장자리와 끝은 붉은 주황."""
    C = _curve([(0.0, 0.0), (0.50, 0.015), (0.86, 0.10), (1.0, 0.26), (0.90, 0.44), (0.64, 0.62), (0.38, 0.78), (0.17, 0.91), (0.0, 1.0)], 6)
    n, V, F, T_ = 40, [], [], []
    for q, w in C:
        q = max(0.004, q)
        sx = r * (0.42 * math.sin(4.6 * w + ph) * w + lean * 2.2 * w * w)
        for i in range(n):
            a = TAU * i / n
            rr = q * r * (1 + 0.07 * math.cos(3 * a + ph) * w)
            V.append((rr * math.cos(a) + sx, 0.88 * rr * math.sin(a), h * w))
            T_.append(min(1.0, 0.62 * abs(math.cos(a)) ** 1.6 * (0.55 + 0.45 * w) + 0.95 * max(0.0, w - 0.16) ** 1.15))
    m = len(C)
    for j in range(m - 1):
        F += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    F += [tuple(range(n))[::-1], tuple(range((m - 1) * n, m * n))]
    ob = _mesh(k, V, F, "#ff9a2e", 0.7, emit)
    it = iter(T_)
    return _paint(ob, lambda x, y, z: _ramp(st, next(it)), rough=0.7, emit=emit)


def _waver(p, P0, amp=1.0, ph=0.0):
    """불꽃이 일렁임 (P0 반복, 부드럽게)."""
    _cyc(p, "scale", lambda u: (1 - 0.05 * amp * _sin(u, 3, ph), 1 - 0.05 * amp * _sin(u, 3, ph), 1 + 0.10 * amp * _sin(u, 3, ph) + 0.04 * amp * _sin(u, 5, ph)), P0)
    _cyc(p, "rotation_euler", lambda u: (2.5 * amp * _sin(u, 2, ph), 6 * amp * _sin(u, 2, ph + 0.3), 0), P0, deg=True)


def yr_stove(k):
    """작은 무쇠 난로 (폭 1.9, 앞뒤 1.8, 높이 2.25, 원점 = 바닥 가운데, 앞에 불구멍. 불꽃과 불티 48 반복)."""
    for a in (45, 135, 225, 315):                               # 통통한 다리
        x, y = 0.60 * math.cos(math.radians(a)), 0.60 * math.sin(math.radians(a))
        _tube(k, [(0.85 * x, 0.85 * y, 0.46), (1.08 * x, 1.08 * y, 0.30), (1.12 * x, 1.12 * y, 0.11)], [0.13, 0.11, 0.105], IRON_HI, n=5, sides=24, rough=0.6)
    G._lathe(k, [(0, 0.30), (0.62, 0.30), (0.74, 0.34), (0.78, 0.42), (0.74, 0.50), (0.70, 0.54)] + _curve([(0.70, 0.54), (0.84, 0.72), (0.88, 0.98), (0.82, 1.24), (0.68, 1.42)], 5)[1:] + [(0.80, 1.46), (0.90, 1.50), (0.92, 1.56), (0.90, 1.62), (0.80, 1.66), (0, 1.66)], IRON, sides=96, rough=0.55)
    G._lathe(k, [(0, 1.62), (0.44, 1.62), (0.46, 1.72), (0.40, 1.78), (0, 1.78)], IRON_HI, center=(0.24, 0.24, 0), sides=56, rough=0.55)       # 위 뚜껑
    k.sphere(0.085, (0.24, 0.24, 1.84), BRASS, rough=0.35)
    # 짧은 굴뚝 (뒤쪽)
    G._lathe(k, [(0, 1.60), (0.24, 1.60), (0.24, 2.04), (0.30, 2.06), (0.31, 2.12), (0.30, 2.18), (0.20, 2.20), (0.18, 2.10), (0, 2.10)], IRON_HI, center=(-0.28, -0.34, 0), sides=48, rough=0.55)
    # 불구멍: 테, 빛나는 속, 불꽃, 살
    O = _round_rect(0.50, 0.36, 0.20, 8)
    _bevel(_prism(k, [(x, z + 0.98) for x, z in O], 0.30, "#ff8a2e", "xz", 0.78, 0.8, 0.75), 0.02)
    from mathutils import Vector
    pts = [Vector((x, 0.96, z + 0.98)) for x, z in _round_rect(0.55, 0.41, 0.24, 8)]
    n, m, V, F = len(pts), 20, [], []
    for i in range(n):
        t = (pts[(i + 1) % n] - pts[i - 1]).normalized()
        o = Vector((t.z, 0, -t.x))
        for j in range(m):
            a = TAU * j / m
            V.append(tuple(pts[i] + o * 0.10 * math.cos(a) + Vector((0, 0.10 * math.sin(a), 0))))
    for i in range(n):
        for j in range(m):
            F.append((i * m + j, i * m + (j + 1) % m, ((i + 1) % n) * m + (j + 1) % m, ((i + 1) % n) * m + j))
    import bmesh
    bm = bmesh.new()
    vs = [bm.verts.new(v) for v in V]
    for f in F:
        bm.faces.new([vs[i] for i in f])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    k._ob(bm, IRON_HI, (0, 0, 0), (0, 0, 0), 0.55, 0.0, 0.0, True)
    for i, (x, r, h, ph) in enumerate(((0.0, 0.20, 0.56, 0.0), (0.27, 0.14, 0.40, 0.35), (-0.27, 0.145, 0.43, 0.7))):
        def fire(kk):
            kk_f = _pivot(kk, "f", (0, 0, 0), lambda q: _flame(q, r, h, (0.05, 0.16, -0.16)[i], 1.4 * i, emit=0.7))
            kk_f.scale = (1, 0.32, 1)
        _waver(_pivot(k, "fire", (x, 0.985 + 0.02 * i, 0.655), fire), 48, 1.2, ph)
    for x in (0.20, -0.20):                                     # 굵은 세로 살
        _tube(k, _line((x, 1.13, 0.60), (x, 1.13, 1.36)), [0.045] * 4, IRON, n=3, sides=18, rough=0.6)
    k.sphere(0.075, (-0.72, 1.00, 0.98), BRASS, rough=0.35)
    for i in range(4):                                          # 굴뚝 위 불티
        _rise(k, "bit", lambda kk: kk.sphere((0.05, 0.065)[i % 2], (0, 0, 0), ("#ffb347", "#ffd76a")[i % 2], rough=0.5, emit=0.7), 48, i / 4.0,
              lambda q: (-0.28 + 0.22 * math.sin(TAU * q + 1.7 * i), -0.34, 2.22 + 1.0 * q), lambda q: _bump(q, 0.2, 0.4))


def _round_rect(w, h, r, n=5):
    O = []
    for cx, cz, a0 in ((w - r, h - r, 0), (-w + r, h - r, 90), (-w + r, -h + r, 180), (w - r, -h + r, 270)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            O.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    return O


# ================================================================== 토끼 귀 눈사람
def _snowball(k, balls, zc, R, voxel=0.07):
    ob = _blob(k, balls, "#e6eefa", voxel=voxel, smooth=8, rough=0.95, emit=0.04)
    return _paint(ob, lambda x, y, z: _ramp(SNOW, (z - zc) / R), rough=0.95, emit=0.04)


def yr_snowman(k):
    """토끼 귀 눈사람 (폭 3.0 나뭇가지 팔까지, 앞뒤 2.2, 높이 3.7, 원점 = 바닥 가운데, 앞을 봄). 머리 z 1.95~3.0, 별 단추 셋은 배 앞."""
    _snowball(k, [(0, 0, 0.94, 1.12, 1.06, 1.02), (0.5, 0.1, 0.45, 0.75, 0.75, 0.55), (-0.5, 0.05, 0.45, 0.76, 0.75, 0.55), (0, -0.1, 0.2, 1.05, 0.95, 0.30)], 0.95, 1.05)
    _snowball(k, [(0, 0, 2.42, 0.80, 0.76, 0.70), (0.1, 0.0, 2.30, 0.80, 0.74, 0.58)], 2.42, 0.72, 0.055)
    for s in (1, -1):                                           # 귀 (화면 오른쪽 귀는 끝이 살짝 접힘)
        P_ = [(0.30 * s, -0.05, 2.90), (0.36 * s, -0.05, 3.25), (0.42 * s, -0.04, 3.58)] if s > 0 else [(-0.30, -0.05, 2.90), (-0.40, -0.04, 3.28), (-0.62, 0.02, 3.50)]
        ear = _pivot(k, "ear", (0, 0, 0), lambda kk: _tube(kk, P_, [0.17, 0.205, 0.15], "#e6eefa", n=8, sides=32, rough=0.95, emit=0.04))
        _tube(k, [(p[0] * (1.0 if i < 2 else 0.985), p[1] + (0.135, 0.15, 0.11)[i], p[2] + (0.12, 0.0, -0.05)[i]) for i, p in enumerate(P_)], [0.075, 0.105, 0.07], "#f2b8c0", n=8, sides=24, rough=0.9)
    for s in (1, -1):
        k.sphere(0.095, (s * 0.27, 0.70, 2.55), "#2c2a3a", scale=(1, 0.6, 1.2), rough=0.5)
        k.sphere(0.12, (s * 0.46, 0.60, 2.32), "#f2b8c0", scale=(1, 0.35, 0.65), rough=0.9)
    _pivot(k, "nose", (0, 0.70, 2.40), lambda kk: G._lathe(kk, _curve([(0, -0.1), (0.13, -0.08), (0.135, 0.04), (0.09, 0.26), (0.04, 0.43), (0, 0.48)], 5), "#f08a3c", sides=28, rough=0.7), rot=(-86, 0, 0))
    _tube(k, [(0.20, 0.735, 2.19), (0.10, 0.775, 2.115), (-0.10, 0.775, 2.115), (-0.20, 0.735, 2.19)], [0.035, 0.04, 0.04, 0.035], "#2c2a3a", n=6, sides=16, rough=0.6)
    for z, y, t in ((1.62, 0.885, -34), (1.22, 1.075, -14), (0.80, 1.105, 6)):
        _pivot(k, "btn", (0, y, z), lambda kk: _puffy_star(kk, 0.21, STAR, "#ffd873", emit=0.12), rot=(-t, 0, 0))
    for s in (1, -1):                                           # 나뭇가지 팔
        _tube(k, [(s * 0.85, 0.10, 1.36), (s * 1.18, 0.16, 1.58), (s * 1.48, 0.20, 1.92)], [0.075, 0.065, 0.055], "#6b4a35", n=6, sides=20, rough=0.9)
        _tube(k, [(s * 1.27, 0.18, 1.68), (s * 1.42, 0.22, 1.70), (s * 1.56, 0.24, 1.76)], [0.05, 0.045, 0.04], "#6b4a35", n=4, sides=16, rough=0.9)


# ================================================================== 발 대야
def yr_basin(k):
    """김 나는 나무 발 대야 (타원, 폭 3.3, 앞뒤 2.5, 높이 0.95, 물 높이 0.66, 안쪽 폭 2.7 x 1.9, 원점 = 바닥 가운데. 김 48 반복, z 2.6 까지)."""
    sc = (1.0, 0.74, 1.0)
    G._lathe(k, [(0, 0.05), (1.30, 0.05), (1.36, 0.10), (1.56, 0.86), (1.55, 0.93), (1.48, 0.95), (1.41, 0.92), (1.36, 0.70), (1.30, 0.40), (0, 0.40)], "#b57a48", sides=96, rough=0.8, scale=sc)
    for z, r in ((0.27, 1.425), (0.68, 1.535)):                 # 굵은 놋쇠 띠
        ob = Y._ring(k, [(r - 0.12, z - 0.075), (r + 0.015, z - 0.075), (r + 0.045, z - 0.04), (r + 0.065, z + 0.04), (r + 0.045, z + 0.075), (r - 0.12, z + 0.075)], BRASS, sides=96, rough=0.4)
        ob.scale = sc
    for s in (1, -1):                                           # 양옆 손잡이
        _tube(k, [(s * 1.52, 0.34, 0.72), (s * 1.72, 0.22, 0.80), (s * 1.72, -0.22, 0.80), (s * 1.52, -0.34, 0.72)], [0.075, 0.085, 0.085, 0.075], "#8a5636", n=7, sides=20, rough=0.8)
    w = G._lathe(k, [(0, 0.66), (0.5, 0.66), (1.0, 0.66), (1.35, 0.66), (1.35, 0.60), (0, 0.60)], "#8fd0ea", sides=96, rough=0.25, scale=sc)
    _paint(w, lambda x, y, z: _ramp([(0.0, "#a9e0f2"), (0.75, "#8ccbe8"), (1.35, "#6fb2da")], math.hypot(x, y / 0.74)), rough=0.25, emit=0.05)
    for i in range(6):
        x0, y0 = (0.75, -0.8, 0.1, 1.0, -0.35, -1.05)[i], (-0.45, -0.35, -0.6, 0.2, -0.55, 0.15)[i]
        R = (0.22, 0.26, 0.28, 0.20, 0.24, 0.20)[i]
        _rise(k, "puff_steam", lambda kk: _puff(kk, R, "#f2f5fb", i), 48, i / 6.0 + 0.04 * (i % 2),
              lambda q: (x0 + 0.14 * math.sin(TAU * q + i), y0, 0.80 + 1.55 * q), lambda q: _bump(q, 0.32, 0.45))


# ================================================================== 탐정 책상
def yr_desk(k):
    """탐정 책상 (폭 4.2, 앞뒤 2.0, 윗면 z 2.10, 등잔까지 높이 3.45, 원점 = 바닥 가운데, 앞(+y)이 손님 쪽). 윗면 가운데 x -0.9~0.95 는 비움. 앉는 사람은 y -1.6 뒤."""
    W, WD, WL = "#8f5a38", "#6d4129", "#a86d45"
    bx = lambda dim, loc, col, b=0.06, rot=(0, 0, 0), rough=0.65: _bevel(k.box(dim, loc, col, rot=rot, rough=rough, bevel=0.0), b)
    bx((4.20, 2.00, 0.20), (0, 0, 2.00), W, 0.07)
    bx((3.86, 1.70, 0.16), (0, 0, 1.84), WD, 0.04)
    for s in (1, -1):                                           # 양쪽 서랍 몸통
        bx((1.10, 1.56, 1.62), (s * 1.32, 0, 0.97), W, 0.05)
        bx((1.24, 1.68, 0.20), (s * 1.32, 0, 0.10), WD, 0.05)
        for z, h in ((1.44, 0.50), (0.72, 0.74)):               # 앞 장식판
            bx((0.82, 0.12, h), (s * 1.32, 0.81, z), WL, 0.05)
            k.sphere(0.085, (s * 1.32, 0.92, z), BRASS, rough=0.35)
    bx((1.62, 0.14, 1.20), (0, 0.52, 1.18), WD, 0.04)           # 가운데 가림판
    # 화면 왼쪽: 꿀빛 등잔
    G._lathe(k, [(0, 2.09), (0.34, 2.09), (0.36, 2.16), (0.28, 2.22), (0.10, 2.27), (0.075, 2.36), (0.075, 2.80), (0, 2.80)], BRASS, center=(1.55, 0.05, 0), sides=48, rough=0.35)
    sh = G._lathe(k, [(0, 3.36), (0.20, 3.36), (0.26, 3.32), (0.50, 2.86), (0.52, 2.80), (0.48, 2.76), (0, 2.76)], "#ffd27a", center=(1.55, 0.05, 0), sides=64, rough=0.7, emit=0.55)
    _paint(sh, lambda x, y, z: _ramp([(2.76, "#ffe3a0"), (3.0, "#ffc95f"), (3.36, "#e79a3c")], z), rough=0.7, emit=0.55)
    k.sphere(0.075, (1.55, 0.05, 3.42), BRASS, rough=0.35)
    # 화면 오른쪽: 책 더미와 잉크병, 깃펜
    for i, (c, w, d, h, a) in enumerate((("#4f7a72", 0.98, 0.72, 0.19, 6), ("#b5493f", 0.88, 0.66, 0.17, -8), ("#e0aa48", 0.76, 0.58, 0.15, 12))):
        z = (2.20, 2.385, 2.55)[i]
        def book(kk):
            _bevel(kk.box((w, d, h), (0, 0, 0), c, rough=0.75, bevel=0.0), 0.04)
            _bevel(kk.box((w - 0.10, 0.10, h - 0.07), (0, d / 2, 0), "#f4e7cc", rough=0.9, bevel=0.0), 0.01) if i == 1 else None
        _pivot(k, "book", (-1.50, -0.20, z), book, rot=(0, 0, a))
    G._lathe(k, [(0, 2.09), (0.17, 2.09), (0.20, 2.13), (0.20, 2.30), (0.12, 2.36), (0.12, 2.42), (0.14, 2.45), (0, 2.45)], "#3d4a7a", center=(-1.12, 0.58, 0), sides=36, rough=0.3)
    _tube(k, [(-1.12, 0.58, 2.40), (-1.18, 0.55, 2.72), (-1.34, 0.50, 3.06)], [0.035, 0.10, 0.045], "#f3ead8", n=8, sides=20, rough=0.9)
    # 앞쪽 가운데 옆: 펼친 쪽지 두 장
    for i, (x, y, a, c) in enumerate(((0.72, 0.52, 14, "#f6ead0"), (-0.52, 0.60, -10, "#efe0c0"))):
        _bevel(k.box((0.58, 0.42, 0.05), (x, y, 2.135), c, rot=(0, 0, a), rough=0.95, bevel=0.0), 0.015)


# ------------------------------------------------------------------ 목록
NAMES = ("yr_note yr_snow yr_snowf yr_zzz yr_beam yr_beam_on yr_sweat yr_shine yr_tear yr_stove yr_snowman yr_basin yr_desk").split()
_SHADOW = ("yr_stove", "yr_snowman", "yr_basin", "yr_desk")      # 서 있는 소품은 그림자가 있어야 함


def _build(name):
    fn = G._clean(globals()[name])

    def b(k):
        fn(k)
        for o in k.root.children_recursive:                      # 빛·눈·물방울·김·불꽃은 그림자를 안 만듦
            q, off = o, name not in _SHADOW
            while q is not None and not off:
                off = q.name.startswith(("puff", "fire", "bit"))
                q = q.parent
            if off:
                o.visible_shadow = False
    b.__doc__ = fn.__doc__
    return b


BUILDERS = {n: _build(n) for n in NAMES}
SIZES = {
    "yr_note": dict(size=(5.0, 1.8, 4.6)), "yr_snow": dict(size=(14.0, 3.6, 13.6)), "yr_snowf": dict(size=(12.6, 3.0, 13.6)), "yr_zzz": dict(size=(3.8, 1.0, 4.2)), "yr_beam": dict(size=(7.8, 13.9, 0.1)),
    "yr_beam_on": dict(size=(7.8, 13.9, 0.1)), "yr_sweat": dict(size=(3.8, 0.6, 1.9)), "yr_shine": dict(size=(2.6, 0.4, 2.6)), "yr_tear": dict(size=(2.6, 0.4, 1.7)), "yr_stove": dict(size=(1.9, 1.9, 2.25)),
    "yr_snowman": dict(size=(3.2, 2.3, 3.75)), "yr_basin": dict(size=(3.6, 2.4, 2.6)), "yr_desk": dict(size=(4.2, 2.0, 3.5)),
}

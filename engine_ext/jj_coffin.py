# -*- coding: utf-8 -*-
"""38편 "죽은 척만 하는 최강 헌터" 관 소품. 전부 직접 모델링 (2026-12, 상업용 OK). 글자·종교 문양 없음.

kingdom_props 끝에서 BUILDERS / SIZES 에 합쳐 proplib 에서 쓴다 (jj_coffin_install.py).
바닥 z = 0, 앞 = +y (카메라 쪽), 앞에서 보면 +x 가 화면 왼쪽. 키프레임은 장면 첫 프레임 = 1.
반짝임 방지: 같은 방향 면은 0.04 이상 띄우거나 둥근 면으로. 가는 선·반투명 없음.
"""
import math
import random

import game_props as G
import tw_props as T
import yg_props as Y

_plate, _prism, _round_rect, _mesh = G._plate, G._prism, G._round_rect, G._mesh
_keys, _pivot = T._keys, T._pivot
_stube, _crisp, _polar = Y._stube, Y._crisp, Y._polar
TAU = 2 * math.pi

WOOD, WOOD_HI, WOOD_DK = "#7d4a2b", "#94603a", "#5a321c"      # 호두나무
CREAM, CREAM_DK = "#f3e4c6", "#e2cda6"                        # 누빔 안감
STONE = "#d9cbb2"
JADE, JADE_DK = "#4fae9b", "#2f8576"
WHITE, YEL = "#fbf6ea", "#efbd55"
LEAF = "#5f9a63"
INK = "#3a2f63"

# 관 치수: 바깥 반길이 A, 반폭 B, 모서리 RR / 안쪽 바닥 FLOOR, 옆면 위 TOP
A, B, RR, FLOOR, TOP = 3.7, 2.8, 1.15, 1.70, 2.90


# ================================================================== 둥근 네모 길을 따라 만드는 도구
def _path(a, b, r, nc=20):
    """둥근 네모 둘레 점들 (개수는 늘 같음, 시계 반대)."""
    na, nb = (150, 104) if a > b else (104, 190)
    r = max(0.05, min(r, a - 0.02, b - 0.02))
    P = []
    for (x0, y0, x1, y1, n), (cx, cy, a0) in zip(
            ((a, -(b - r), a, b - r, nb), (a - r, b, -(a - r), b, na), (-a, b - r, -a, -(b - r), nb), (-(a - r), -b, a - r, -b, na)),
            ((a - r, b - r, 0), (-(a - r), b - r, 90), (-(a - r), -(b - r), 180), (a - r, -(b - r), 270))):
        P += [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n)]
        P += [(cx + r * math.cos(math.radians(a0 + 90.0 * i / nc)), cy + r * math.sin(math.radians(a0 + 90.0 * i / nc))) for i in range(nc)]
    return P


def _off(d, a=A, b=B, r=RR):
    """둘레를 d 만큼 바깥(+)/안(-)으로."""
    return _path(a + d, b + d, max(0.30, r + d))


def _loft(k, rings, color, rough=0.6, close=(True, True), to=None, crisp=0):
    """같은 점 수의 고리들을 이은 덩어리. close: 첫·끝 고리를 가운데 점으로 막음. to: (x,y,z) 를 옮기는 함수."""
    n = len(rings[0])
    V = [p for r in rings for p in r]
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(rings) - 1) for i in range(n)]
    for e, base in ((0, 0), (1, (len(rings) - 1) * n)):
        if close[e]:
            V.append(tuple(sum(V[base + i][c] for i in range(n)) / n for c in range(3)))
            F += [(base + i, base + (i + 1) % n, len(V) - 1) for i in range(n)]
    if to:
        V = [to(*p) for p in V]
    ob = _mesh(k, V, F, color, rough)
    return _crisp(ob, crisp) if crisp else ob


def _shell(k, prof, color, rough=0.6, close=(True, True), to=None, a=A, b=B, r=RR, crisp=40):
    """단면 [(밖으로 d, 높이 z)] 을 둥근 네모 둘레로 돌린 덩어리."""
    return _loft(k, [[(x, y, z) for x, y in _off(d, a, b, r)] for d, z in prof], color, rough, close, to, crisp)


def _arc(P):
    L = [0.0]
    for p, q in zip(P, P[1:] + P[:1]):
        L.append(L[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
    return L


def _puff(u, v):
    """누빔 한 칸의 볼록함 (칸 가장자리 0, 가운데 1). u, v 는 칸 단위."""
    return (abs(math.sin(math.pi * u)) * abs(math.sin(math.pi * v))) ** 0.45


def _wall(k, color, d0, z0, d1, z1, rows, cell=0.95, amp=0.10, to=None, a=A, b=B, r=RR, nv=9, ends=0.10):
    """둘레를 따라 도는 누빔 벽: (d0, z0) 에서 (d1, z1) 까지 rows 줄, 볼록한 쪽은 안."""
    base = _off(d0, a, b, r)
    L = _arc(base)
    m = max(4, round(L[-1] / cell))
    R = []
    for j in range(rows * nv + 1):
        v = j / nv
        t = j / (rows * nv)
        d = d0 + (d1 - d0) * t
        z = z0 + (z1 - z0) * t
        ln = math.hypot(d1 - d0, z1 - z0)
        nd, nz = -abs(z1 - z0) / ln, abs(d1 - d0) / ln                              # 안·위로 볼록
        ring = []
        P = [_off(d + nd * h, a, b, r) for h in (0.0, 1.0)]
        for i in range(len(base)):
            h = amp * _puff(L[i] / L[-1] * m, v)
            ring.append((P[0][i][0] + (P[1][i][0] - P[0][i][0]) * h, P[0][i][1] + (P[1][i][1] - P[0][i][1]) * h, z + nz * h))
        R.append(ring)
    return _loft(k, R, color, 0.85, (False, False), to)


def _bed(k, color, d, z, amp=0.10, cell=1.05, to=None, a=A, b=B, r=RR, dent=None):
    """누빔 바닥 (마름모 누빔, 가장 높은 곳 = z)."""
    aa, bb, r = a + d, b + d, max(0.30, r + d)
    nx, ny = max(8, round(2 * aa / 0.055)), max(8, round(2 * bb / 0.055))

    def h(x, y):
        q = z - amp + amp * _puff((x + y) / cell / 1.414 + 0.5, (x - y) / cell / 1.414 + 0.5)
        return q + (dent(x, y) if dent else 0.0)
    V = []
    for j in range(ny + 1):
        for i in range(nx + 1):
            x, y = aa * (2 * i / nx - 1), bb * (2 * j / ny - 1)
            u, v = (abs(x) - aa + r) / r, (abs(y) - bb + r) / r
            if u > 0 and v > 0:                               # 네모 모서리를 둥글게 오므림
                m = max(u, v) / math.hypot(u, v)
                x, y = math.copysign(aa - r + r * u * m, x), math.copysign(bb - r + r * v * m, y)
            V.append((x, y, h(x, y) - (0.10 if i in (0, nx) or j in (0, ny) else 0.0)))
    F = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]
    return _mesh(k, [to(*p) for p in V] if to else V, F, color, 0.85)


# ================================================================== 꽃
def _flower(k, loc, r, color, nrm=(0, 1, 0), spin=0.0, petals=6, name="fl"):
    """통통한 꽃 한 송이: 꽃잎이 이어진 도톰한 접시 + 노란 가운데. nrm 쪽을 봄."""
    from mathutils import Vector
    q = Vector(nrm).normalized().to_track_quat("Z", "Y")
    n, V, F = petals * 12, [], []
    prof = [(0.0, 0.10), (0.25, 0.13), (0.5, 0.21), (0.75, 0.28), (0.92, 0.27), (1.0, 0.18), (0.9, 0.07), (0.6, 0.0), (0.0, -0.10)]
    for s, h in prof[1:-1]:
        for i in range(n):
            a = TAU * i / n
            w = abs(math.cos(petals * a / 2 + spin)) ** 0.55
            rr = r * s * (1 - 0.34 * min(1, s * 1.2) * (1 - w))
            V.append((rr * math.cos(a), rr * math.sin(a), r * (h - 0.12 * s * (1 - w))))
    m = len(prof) - 2
    for j in range(m - 1):
        F += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    for base, h in ((0, prof[0][1]), ((m - 1) * n, prof[-1][1])):
        V.append((0, 0, r * h))
        F += [(base + i, base + (i + 1) % n, len(V) - 1) for i in range(n)]
    loc = Vector(loc)
    _mesh(k, [tuple(loc + q @ Vector(v)) for v in V], F, color, 0.75)
    c = loc + q @ Vector((0, 0, 0.17 * r))
    k.sphere(0.24 * r, tuple(c), YEL if color == WHITE else CREAM, rough=0.7)


def _leaf(k, loc, d, r, nrm=(0, 1, 0)):
    """도톰한 잎 (loc 에서 d 쪽으로)."""
    from mathutils import Matrix, Vector
    n, d = Vector(nrm).normalized(), Vector(d).normalized()
    x = d.cross(n).normalized()
    n = x.cross(d).normalized()
    loc = Vector(loc)
    V, F, nu, nv = [], [], 16, 10
    for j in range(nv + 1):
        t = j / nv
        w = 0.42 * r * math.sin(math.pi * min(1, t * 0.94 + 0.03)) ** 0.8
        for i in range(nu):
            a = TAU * i / nu
            p = loc + d * (r * 1.5 * t) + x * (w * math.cos(a)) + n * (0.32 * w * math.sin(a) + 0.18 * r * math.sin(math.pi * t))
            V.append(tuple(p))
    for j in range(nv):
        F += [(j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i) for i in range(nu)]
    F += [tuple(range(nu)), tuple(range(nv * nu, (nv + 1) * nu))]
    _mesh(k, V, F, LEAF, 0.75)


def _bunch(k, c, s, nrm=(0, 1, 0), up=(0, 0, 1), flip=1, big=True):
    """꽃 무더기: 흰 꽃 둘, 옥빛 꽃 하나(작으면 흰 하나, 옥빛 하나)와 잎. c 에서 nrm 을 봄."""
    from mathutils import Vector
    n, u = Vector(nrm).normalized(), Vector(up)
    u = (u - n * u.dot(n)).normalized()
    x = u.cross(n) * flip
    c = Vector(c)

    def at(p, q, h):
        return tuple(c + x * (p * s) + u * (q * s) + n * (h * s))
    for p, q in ((-0.55, 0.30), (0.95, 0.42), (0.25, -0.55)) if big else ((-0.4, 0.25), (0.6, -0.3)):
        _leaf(k, at(p * 0.5, q * 0.5, -0.10), tuple(x * p + u * q), 0.62 * s, tuple(n))
    if big:
        _flower(k, at(0, 0, 0.12), 0.56 * s, WHITE, tuple(n + x * -0.15), 0.2)
        _flower(k, at(0.86, -0.12, 0.08), 0.44 * s, JADE, tuple(n + x * 0.35), 0.7, 5)
        _flower(k, at(-0.92, -0.24, 0.02), 0.40 * s, WHITE, tuple(n + x * -0.45), 1.1, 5)
    else:
        _flower(k, at(-0.28, 0.0, 0.10), 0.46 * s, WHITE, tuple(n + x * -0.2), 0.2)
        _flower(k, at(0.50, 0.05, 0.06), 0.36 * s, JADE, tuple(n + x * 0.3), 0.7, 5)


# ================================================================== 관
def _plinth(k):
    _shell(k, [(-0.42, 0.0), (-0.36, 0.05), (-0.36, 0.24), (-0.42, 0.30), (-0.62, 0.34), (-0.80, 0.42), (-0.84, 0.60), (-0.80, 0.86), (-0.62, 1.00), (-0.55, 1.06), (-0.55, 1.22), (-0.70, 1.26)], STONE, 0.7)


def _hull(k, open_=True):
    """호두나무 몸통 + 옥빛 띠."""
    prof = [(-0.62, 1.16), (-0.42, 1.18), (-0.26, 1.28), (-0.15, 1.46), (-0.10, 1.72), (-0.08, 2.10), (-0.08, 2.42), (-0.05, 2.50), (0.02, 2.54), (0.05, 2.60), (0.05, 2.78), (0.02, 2.86), (-0.05, TOP), (-0.20, TOP), (-0.26, 2.87), (-0.29, 2.80)]
    prof += [(-0.29, 1.50)] if open_ else [(-0.40, 2.70)]
    _shell(k, prof, WOOD, 0.45)
    _shell(k, [(-0.16, 1.90), (-0.05, 1.905), (-0.015, 1.94), (-0.005, 2.02), (-0.005, 2.12), (-0.015, 2.20), (-0.05, 2.235), (-0.16, 2.24)], JADE, 0.45, (False, False))


def _pillow(k, c, rx, ry, rz, dent=0.10, to=None):
    """네모지고 폭신한 베개 (가운데가 살짝 꺼짐)."""
    V, F, nu, nv = [], [], 72, 26

    def e(v, p):
        return math.copysign(abs(v) ** p, v)
    for j in range(nv + 1):
        a = -math.pi / 2 + math.pi * j / nv
        for i in range(nu):
            b = TAU * i / nu
            x, y = e(math.cos(b), 0.55) * abs(math.cos(a)) ** 0.75, e(math.sin(b), 0.55) * abs(math.cos(a)) ** 0.75
            z = math.sin(a) * (1 - 0.35 * max(abs(x), abs(y)) ** 3)
            if z > 0:
                z -= dent / rz * math.exp(-(x * x + y * y) * 3.2)
            p = (c[0] + rx * x, c[1] + ry * y, c[2] + rz * z)
            V.append(to(*p) if to else p)
    for j in range(nv):
        F += [(j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i) for i in range(nu)]
    return _mesh(k, V, F, WHITE, 0.85)


def _inside(k):
    """크림색 누빔 안감, 바닥, 베개."""
    _wall(k, CREAM, -0.33, 2.80, -0.46, 1.52, 1, cell=0.92, amp=0.12, nv=16)
    _bed(k, CREAM, -0.40, FLOOR)
    _pillow(k, (2.20, 0, 1.80), 0.92, 1.55, 0.30, 0.14)


def _flowers(k):
    """앞 모서리 두 무더기와 받침 가운데 무더기, 뒤 모서리 작은 꽃."""
    for s in (1, -1):
        _bunch(k, (s * 2.75, 2.83, 2.42), 0.72, (s * 0.12, 1, 0.12), flip=-s)
        _bunch(k, (s * 3.42, -2.42, 2.95), 0.55, (s * 0.2, 0.55, 1), (0, 1, 0), flip=s, big=False)
    _bunch(k, (0, 2.10, 0.84), 0.66, (0, 1, 0.18))


def jj_cof(k):
    """뚜껑 없는 열린 관 (받침대 위, 길이 7.5, 폭 5.7, 안쪽 바닥 z 1.7, 옆면 위 z 2.9, 원점 = 바닥 가운데). 머리는 +x(화면 왼쪽)."""
    _plinth(k)
    _hull(k)
    _inside(k)
    _flowers(k)


def jj_cof_sit(k):
    """jj_cof 와 같은 관. 다리 자리(-x 쪽)를 크림색 이불이 덮고, 윗몸을 일으킨 인물 자리(x -0.2 ~ 2.9)는 비어 있음."""
    _plinth(k)
    _hull(k)
    _wall(k, CREAM, -0.33, 2.80, -0.46, 1.52, 1, cell=0.92, amp=0.12, nv=16)
    _bed(k, CREAM, -0.40, FLOOR)
    # 이불: 다리 두 개가 살짝 불룩한 도톰한 덩어리, 접힌 끝은 옥빛
    nx, ny = 60, 72
    V, F = [], []
    x0, x1, hw = -2.95, -0.40, 2.02

    def H(x, y):
        t = (x - x0) / (x1 - x0)
        ex = min(1.0, max(0.0, t / 0.14)) ** 0.5 * min(1.0, max(0.0, (1 - t) / 0.05)) ** 0.5
        ey = max(0.0, 1 - abs(y / hw) ** 5) ** 0.5
        leg = 0.60 - 0.20 * (0.5 - 0.5 * math.cos(math.pi * min(1.0, max(0.0, (x + 2.1) / 0.9)))) + 0.10 * math.cos(y * 2.9) ** 2 + 0.16 * math.exp(-((x + 2.35) / 0.42) ** 2) * math.exp(-(y / 1.0) ** 4)
        return 1.60 + leg * ex * ey * (1 - 0.35 * abs(y / hw) ** 2) + 0.03 * math.sin(2.3 * x + 1.4 * y) * ex * ey
    for j in range(nx + 1):
        for i in range(ny + 1):
            x, y = x0 + (x1 - x0) * j / nx, -hw + 2 * hw * i / ny
            V.append((x, y, H(x, y)))
    F = [(j * (ny + 1) + i, j * (ny + 1) + i + 1, (j + 1) * (ny + 1) + i + 1, (j + 1) * (ny + 1) + i) for j in range(nx) for i in range(ny)]
    _mesh(k, V, F, WHITE, 0.85)
    ys = [-1.90 + 3.80 * i / 14 for i in range(15)]
    _stube(k, [(-0.46, y, H(-0.75, y) - 0.03) for y in ys], [0.10] + [0.17] * 13 + [0.10], JADE, 6)
    _flowers(k)


# ------------------------------------------------------------------ 뚜껑
HY, HZ = -(B + 0.08), 2.96                                    # 경첩 자리


def _lid(k):
    """둥근 지붕 뚜껑 (닫힌 자리 좌표). 겉은 호두나무와 옥빛 띠, 속은 크림색 누빔."""
    _shell(k, [(-0.24, 2.98), (-0.20, 2.95), (0.02, 2.95), (0.07, 3.00), (0.07, 3.16), (0.02, 3.23), (-0.08, 3.27), (-0.22, 3.38), (-0.38, 3.56), (-0.62, 3.74), (-0.95, 3.86), (-1.40, 3.92), (-1.9, 3.94)], WOOD, 0.45, (False, True))
    _shell(k, [(-0.37, 3.53), (-0.345, 3.60), (-0.39, 3.69), (-0.52, 3.78), (-0.66, 3.83), (-0.76, 3.84), (-0.80, 3.79)], JADE, 0.45, (False, False))
    _wall(k, CREAM, -0.26, 3.00, -0.62, 3.46, 1, cell=0.92, amp=0.07, nv=14)

    def dn(x, y, z):
        return (x, y, 6.92 - z)
    _bed(k, CREAM, -0.50, 3.52, amp=0.09, to=dn)
    _pivot(k, "crest", (0, 0.05, 3.94), _crest, scale=1.45)


def _crest(k):
    """협회 문장: 초승달 위에 감은 눈 (도톰한 옥빛, 눕힌 판, 원점 = 가운데)."""
    out, inn = [], []
    for i in range(41):
        a = math.radians(198 + 144 * i / 40)
        out.append((0.95 * math.cos(a), 0.95 * math.sin(a)))
    for i in range(41):
        a = math.radians(338 - 136 * i / 40)
        inn.append((1.0 * math.cos(a) * 0.93, 0.52 + 1.02 * math.sin(a) * 0.96))
    zt = 0.0
    _crisp(_prism(k, [(-x, 0.30 - y) for x, y in out + inn], 0.16, JADE, "xy", zt + 0.02, 0.45), 40)
    eye = [(-(0.62 * math.sin(t)), 0.10 - 0.02 - 0.26 * math.cos(t) + 0.14, zt + 0.05) for t in [math.radians(-68 + 136 * i / 8) for i in range(9)]]
    eye = [(x, -y - 0.05, z) for x, y, z in eye]
    _stube(k, eye, [0.05] + [0.075] * 7 + [0.05], JADE, 5)
    for d in (-40, 0, 40):                                    # 굵은 속눈썹 셋
        t = math.radians(d)
        x, y = -0.62 * math.sin(t), 0.26 * math.cos(t) - 0.27
        _stube(k, [(x, y + 0.02, zt + 0.05), (x - 0.10 * math.sin(t), y + 0.12, zt + 0.05), (x - 0.17 * math.sin(t), y + 0.21, zt + 0.04)], [0.06, 0.06, 0.035], JADE, 4)


def _lid_at(k, deg):
    return _pivot(k, "lid", (0, HY, HZ), lambda kk: _shift(kk, (0, -HY, -HZ), _lid), rot=(deg, 0, 0))


def _shift(k, d, fn):
    return _pivot(k, "in", d, fn)


OPEN = 104.0                                                 # 열린 각도


def jj_cof_lid(k):
    """jj_cof 와 같은 자리에 놓는 뚜껑: 뒤 경첩으로 1(활짝 열림) -> 24(닫힘) 에 스르르 닫히고 멈춤."""
    p = _lid_at(k, OPEN)
    seq = []
    for f in range(1, 23):
        t = (f - 1) / 21.0
        seq.append((f, (OPEN * (1 - t * t * (3 - 2 * t) * (0.55 + 0.45 * t)), 0, 0)))
    _keys(p, "rotation_euler", seq + [(23, (1.0, 0, 0)), (24, (0, 0, 0))], "LINEAR", deg=True)


def jj_cof_up(k):
    """활짝 열린 채 멈춘 뚜껑 (jj_cof 와 같은 자리)."""
    _lid_at(k, OPEN)


def jj_cof_shut(k):
    """닫힌 관."""
    _plinth(k)
    _hull(k, False)
    _lid(k)
    for s in (1, -1):
        _bunch(k, (s * 2.75, 2.83, 2.42), 0.72, (s * 0.12, 1, 0.12), flip=-s)
    _bunch(k, (0, 2.10, 0.84), 0.66, (0, 1, 0.18))


# ================================================================== 세운 관 속 (배경판)
def jj_cof_in(k):
    """위에서 내려다본 관 속을 세운 배경판 (폭 6, 높이 9.6, 원점 = 바닥 가운데, 앞면은 y 0.25 까지). 인물은 y 1.3, z 1.3 에."""
    CZ, a, b, r = 4.8, 2.94, 4.74, 1.35
    kw = dict(a=a, b=b, r=r)

    def to(x, y, z):                                          # 평면(x, y) + 높이 z -> 세운 판
        return (x, z, CZ + y)
    _shell(k, [(-0.10, -0.95), (0.0, -0.88), (0.06, -0.70), (0.06, 0.02), (0.02, 0.14), (-0.08, 0.20), (-0.26, 0.20), (-0.36, 0.14), (-0.40, 0.04), (-0.40, -0.70)], WOOD, 0.45, (True, False), to, crisp=40, **kw)
    _wall(k, CREAM, -0.44, 0.02, -0.74, -0.46, 1, cell=0.95, amp=0.10, to=to, nv=14, **kw)
    _bed(k, CREAM, -0.60, -0.28, amp=0.12, cell=1.15, to=to, **kw)
    _pillow(k, (0, 1.05, -0.26), 1.95, 1.12, 0.26, 0.10, to)
    for s in (1, -1):
        _bunch(k, (s * 2.24, 0.05, CZ + 3.95), 0.85, (-s * 0.1, 1, 0), flip=s)
        _bunch(k, (s * 2.24, 0.05, CZ - 3.75), 0.85, (-s * 0.1, 1, 0), flip=s)
        _bunch(k, (s * 1.85, -0.12, 2.75), 0.66, (-s * 0.1, 1, 0), flip=s, big=False)
        _bunch(k, (s * 2.68, 0.16, 7.35), 0.50, (0, 1, 0), flip=s, big=False)


def jj_cof_rim(k):
    """관 속에서 올려다보는 화면 테두리 (폭 7.6, 높이 13.4, 안쪽 빈 곳 폭 5.4 높이 9.6, 원점 = 바닥 가운데, 앞면 y 0.55 까지)."""
    CZ = 6.7
    N = 26
    out, inn = _path(3.8, 6.7, 1.5), _path(2.72, 4.82, 1.25)
    X0, Y0 = 1.0, 3.0                                         # 여기까지는 1 간격 곧은 누빔, 그 바깥 모서리는 큰 한 칸

    def even(P, a, b):                                        # 안팎 고리의 점 높이를 맞춰 누빔 골이 곧게 (골이 비스듬하면 거칠어 보임)
        def f(v, end, lim):
            u = abs(v) / end
            return math.copysign(lim * u / 0.88 if u < 0.88 else lim + (end - lim) * (u - 0.88) / 0.12, v)
        ex, ey = max(abs(x) for x, y in P if abs(y) > b - 1e-6), max(abs(y) for x, y in P if abs(x) > a - 1e-6)
        return [(x, f(y, ey, 3.3)) if abs(x) > a - 1e-6 else ((f(x, ex, 1.25), y) if abs(y) > b - 1e-6 else (x, y)) for x, y in P]
    out, inn = even(out, 3.8, 6.7), even(inn, 2.72, 4.82)

    def seam(c, lim):
        return math.sin(math.pi * min(0.5, abs(c) - lim)) if abs(c) > lim else abs(math.sin(math.pi * c))

    def ring(t, y):
        return [(p[0] + (q[0] - p[0]) * t, y, CZ + p[1] + (q[1] - p[1]) * t) for p, q in zip(out, inn)]
    _loft(k, [ring(t, y) for t, y in ((0.30, -0.45), (0.04, -0.45), (0.0, -0.36), (0.0, 0.22), (0.03, 0.34), (0.10, 0.40), (0.20, 0.40), (0.26, 0.34), (0.28, 0.20), (0.30, -0.10))], WOOD, 0.45, (False, False), crisp=40)
    R = []
    for j in range(N + 1):
        a = math.pi * j / N
        t = 0.63 - 0.36 * math.cos(a)
        g = []
        for i, (p, q) in enumerate(zip(out, inn)):
            x_, z_ = p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t
            u = min(seam(x_, X0) if abs(z_) > Y0 else 1.0, seam(z_, Y0) if abs(x_) > X0 else 1.0) ** 0.45
            y = -0.12 + (0.40 + 0.20 * u) * max(0.0, math.sin(a)) ** 0.7
            g.append((p[0] + (q[0] - p[0]) * t, y, CZ + p[1] + (q[1] - p[1]) * t))
        R.append(g)
    R.append(ring(0.97, -0.45))
    _loft(k, R, CREAM, 0.85, (False, False))
    for s in (1, -1):
        _bunch(k, (s * 2.75, 0.44, 12.10), 0.85, (0, 1, 0), flip=s)
        _bunch(k, (s * 2.75, 0.44, 1.25), 0.85, (0, 1, 0), flip=s)


# ================================================================== 줄줄이 놓인 작은 관
def jj_cofs(k):
    """똑같은 작은 닫힌 관이 두 줄로 다섯씩 (폭 9.6, 깊이 13.8, 가운데 길 폭 2.7)."""
    import bpy
    s = 0.44
    src = {}

    def one(kk):
        jj_cof_shut(kk)
    for i in range(5):
        for sx in (1, -1):
            p = _pivot(k, "c%d%d" % (i, sx), (sx * 3.05, -5.5 + 2.75 * i, 0), one if not src else (lambda kk: None), scale=s)
            if not src:
                src["p"] = p
                bpy.context.view_layer.update()
                inv = p.matrix_world.inverted()
                continue
            for o in list(src["p"].children_recursive):       # 같은 모양을 같이 씀 (빠르고 가벼움)
                if o.type != "MESH":
                    continue
                c = o.copy()
                k.root.users_collection[0].objects.link(c)
                c.parent = p
                c.matrix_parent_inverse.identity()
                c.matrix_basis = inv @ o.matrix_world          # 문장처럼 한 겹 더 들어간 부품도 제자리에


# ================================================================== 범인 초상 카드 벽
_FACE = [                                                    # 옆모습 그림자 다섯 (오른쪽을 봄, 폭 1 높이 1 안)
    [(-.42, -.5), (-.36, -.26), (-.12, -.16), (-.16, -.04), (-.28, .10), (-.27, .32), (-.10, .46), (.12, .44), (.22, .28), (.22, .18), (.33, .06), (.22, .02), (.22, -.08), (.08, -.14), (.10, -.20), (.34, -.30), (.40, -.5)],
    [(-.44, -.5), (-.40, -.28), (-.16, -.18), (-.18, .02), (-.38, .16), (-.34, .22), (-.24, .24), (-.20, .48), (.16, .48), (.20, .24), (.36, .20), (.35, .14), (.22, .12), (.30, .02), (.20, -.02), (.18, -.12), (.06, -.16), (.10, -.22), (.36, -.32), (.42, -.5)],
    [(-.46, -.5), (-.44, -.30), (-.34, -.20), (-.40, .04), (-.34, .34), (-.10, .48), (.12, .42), (.21, .26), (.21, .14), (.30, .04), (.20, .00), (.19, -.10), (.07, -.15), (.10, -.22), (.34, -.30), (.42, -.5)],
    [(-.40, -.5), (-.36, -.28), (-.12, -.18), (-.16, -.02), (-.24, .12), (-.22, .30), (-.40, .36), (-.34, .48), (-.18, .42), (-.02, .46), (.14, .42), (.22, .26), (.21, .16), (.34, .08), (.21, .02), (.24, -.12), (.14, -.24), (.36, -.32), (.42, -.5)],
    [(-.44, -.5), (-.38, -.26), (-.14, -.16), (-.18, .00), (-.26, .14), (-.24, .30), (-.06, .40), (.10, .38), (.20, .26), (.20, .16), (.40, .06), (.21, .02), (.21, -.08), (.08, -.14), (.10, -.20), (.36, -.30), (.42, -.5)],
]


def jj_wall46(k):
    """범인 옆모습 카드 마흔여섯 장 판 (폭 7, 높이 8.6, 원점 = 바닥 가운데). 1 -> 40 에 옥빛 도장이 왼쪽 위부터 줄줄이 찍힘."""
    _shell(k, [(-0.2, -0.35), (0.0, -0.30), (0.0, 0.10), (-0.05, 0.16), (-0.18, 0.16), (-0.24, 0.10), (-0.24, -0.05)], WOOD, 0.5, (True, False), lambda x, y, z: (x, z, 4.3 + y), a=3.5, b=4.3, r=0.35)
    _plate(k, 6.60, 8.20, 0.12, "#3f4a63", 0, -0.06, 4.3, 0.2, 0.9)
    rng = random.Random(46)
    cols, n = 7, 46
    pw, ph = 0.90, 1.12
    paper = ("#f5e9cd", "#efe0bf", "#f7eedb")
    ink = (INK, "#6a3f4c", "#39506a", "#5a4630")
    for i in range(n):
        j, c = divmod(i, cols)
        m = min(cols, n - j * cols)
        x, z = ((m - 1) / 2 - c) * pw, 4.3 + (3 - j) * ph
        tilt = rng.uniform(-3.5, 3.5)

        def card(kk, i=i):
            _plate(kk, 0.76, 0.98, 0.08, paper[i % 3], 0, 0.08, 0, 0.07, 0.8)
            f = 1 if (i * 5 + i // 7) % 3 else -1
            q = [(f * -0.60 * px, 0.06 + 0.62 * pz) for px, pz in Y._curve(_FACE[(i * 3 + i // 7) % 5], 3)]
            _prism(kk, q, 0.05, ink[(i * 7 + i // 5) % 4], "xz", 0.155, 0.8)
        _pivot(k, "card%d" % i, (x, 0, z), card, rot=(0, tilt, 0))

        def stamp(kk):
            kk.torus(0.205, 0.045, (0, 0, 0), JADE_DK, rot=(90, 0, 0), seg=40, ring=10, rough=0.6)
            kk.cyl(0.18, 0.05, (0, -0.01, 0), JADE, rot=(90, 0, 0), sides=36, rough=0.6, bevel=0.0)
            a = [math.radians(200 + 140 * t / 12) for t in range(13)]
            _stube(kk, [(0.10 * math.cos(t), 0.035, 0.03 + 0.10 * math.sin(t)) for t in a], [0.012] + [0.03] * 11 + [0.012], CREAM, 3)
        p = _pivot(k, "stamp%d" % i, (x - 0.16, 0.26, z - 0.24), stamp)
        f = 2 + round(i * 35 / (n - 1))
        _keys(p, "scale", [(1, (0,) * 3), (f - 1, (0,) * 3), (f, (1.6,) * 3), (f + 1, (0.94,) * 3), (f + 2, (1,) * 3)] if f > 2 else [(1, (1.6,) * 3), (2, (0.94,) * 3), (3, (1,) * 3)], "LINEAR")


# ------------------------------------------------------------------ 목록
NAMES = "jj_cof jj_cof_sit jj_cof_in jj_cof_rim jj_cof_lid jj_cof_up jj_cof_shut jj_cofs jj_wall46".split()
BUILDERS = {n: G._clean(globals()[n]) for n in NAMES}
SIZES = {
    "jj_cof": dict(size=(7.6, 5.9, 3.0)), "jj_cof_sit": dict(size=(7.6, 5.9, 3.0)), "jj_cof_in": dict(size=(6.0, 1.3, 9.6)),
    "jj_cof_rim": dict(size=(7.6, 1.1, 13.4)), "jj_cof_lid": dict(size=(7.6, 5.9, 4.1)), "jj_cof_up": dict(size=(7.6, 2.0, 8.7)),
    "jj_cof_shut": dict(size=(7.6, 5.9, 4.1)), "jj_cofs": dict(size=(9.6, 13.8, 1.9)), "jj_wall46": dict(size=(7.0, 0.7, 8.6)),
}

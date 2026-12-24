# -*- coding: utf-8 -*-
"""32편 "1분 뒤가 보이는 안경" 소품2: 책상과 의자, 남은 시간 초시계, 교실·축제 소품. 전부 직접 모델링 (2026-12, 상업용 OK).
완전 오리지널. 글씨 없음(직접 그린 숫자만). 실제 학교·상표·게임의 디자인을 닮지 않음.

kingdom_props 끝에서 BUILDERS / SIZES 에 합쳐 proplib 에서 쓴다 (mg_props2_install.py).
바닥 z = 0, 앞 = +y (카메라 쪽), 캐릭터 키 약 5. 앞에서 보면 +x 가 화면 왼쪽. 키프레임은 장면 첫 프레임 = 1 기준.
반짝임(z-fighting) 방지: 같은 방향 면은 0.04 이상 띄움. 가는 선·촘촘한 무늬·반투명 재질 없음.
"""
import json
import math
import os
import random

import game_props as G
import mg_desk_part as MD
import tw_props as T
import yg_props as Y

_tube, _prism, _round_rect, _lathe, _mesh = G._tube, G._prism, G._round_rect, G._lathe, G._mesh
_keys, _pivot = T._keys, T._pivot
_cyc, _sin, _ease = Y._cyc, Y._sin, Y._ease
_stube, _crisp, _bevel = Y._stube, Y._crisp, Y._bevel
TAU = 2 * math.pi

CREAM, MOSS, MOSS_DK, AMBER, GOLD, GOLD_HI, RED = "#f3e9d6", "#4e7a5a", "#3c6248", "#d98a2b", "#f6c445", "#ffe08a", "#e8663c"
INK, PAPER, WOOD, WOOD_DK, CARD, CARD_DK = "#43302b", "#fffaf0", "#c98f4e", "#8f5f35", "#cf9f68", "#a97a48"
SKY, PINK = "#7fb9d6", "#ee9a8c"


# ------------------------------------------------------------------ 책
def _book(k, w, d, h, color):
    """덮인 책 (원점 = 아랫면 가운데, 책등 -x)."""
    c = 0.055
    _bevel(k.box((w, d, c), (0, 0, c / 2), color, rough=0.6, bevel=0), 0.018)
    _bevel(k.box((w, d, c), (0, 0, h - c / 2), color, rough=0.6, bevel=0), 0.018)
    _bevel(k.box((0.07, d - 0.004, h - 0.075), (-w / 2 + 0.045, 0, h / 2), color, rough=0.6, bevel=0), 0.018)
    k.box((w - 0.16, d - 0.12, h - 2 * c + 0.02), (0.0, 0, h / 2), PAPER, rough=0.85, bevel=0)


def _sheet(k, w, d, seed, color=PAPER):
    """살짝 휜 종이 한 장 (도톰, 원점 = 아랫면 가운데)."""
    r = random.Random(seed)
    a, b, n, m, t = r.uniform(0.05, 0.10), r.uniform(-0.5, 0.5), 10, 8, 0.03
    V = []
    for z0 in (t, 0.0):
        for i in range(n + 1):
            for j in range(m + 1):
                u, v = i / n - 0.5, j / m - 0.5
                V.append((w * u, d * v, z0 + 4 * a * (u + b * v) ** 2))
    q, F = (n + 1) * (m + 1), []
    for i in range(n):
        for j in range(m):
            e = i * (m + 1) + j
            F += [(e, e + m + 1, e + m + 2, e + 1), (q + e, q + e + 1, q + e + m + 2, q + e + m + 1)]
    R = [(i, 0) for i in range(n)] + [(n, j) for j in range(m)] + [(i, m) for i in range(n, 0, -1)] + [(0, j) for j in range(m, 0, -1)]
    I = [i * (m + 1) + j for i, j in R]
    F += [(I[i], I[(i + 1) % len(I)], q + I[(i + 1) % len(I)], q + I[i]) for i in range(len(I))]
    return _crisp(_mesh(k, V, F, color, 0.85), 40)


# ================================================================== 책상과 의자
def mg_desk(k):
    """책상 + 의자 한 벌 (원점 = 의자 자리 바닥 가운데, 앉는 면 1.0, 책상 윗면 2.6, 책상 가운데 y 1.7)."""
    MD.pair(parent=k.root)


def mg_desk_only(k):
    """책상만 (원점은 mg_desk 와 같음: 의자 자리 바닥 가운데)."""
    MD.desk(parent=k.root)


def _lying_chair(k, x, y, yaw):
    """뒤로 넘어져 등받이와 뒷다리로 바닥에 누운 의자."""
    a = 90 - math.degrees(math.atan2(0.17, 2.35))
    p = _pivot(k, "chair_down", (x, y, 0.055), lambda q: MD.chair(0, 0.71, 0, q.root), rot=(0, 0, yaw))
    c = p.children[0]
    c.rotation_euler = (math.radians(a), 0, 0)
    c.location = (0, 0.71 * math.cos(math.radians(a)), 0.71 * math.sin(math.radians(a)))
    return p


def mg_desk_empty(k):
    """사라진 자리: 책상은 그대로, 의자는 화면 왼쪽(+x) 통로에 뒤로 넘어져 있고 책과 종이가 화면 오른쪽 바닥에 흩어짐."""
    MD.desk(parent=k.root)
    _lying_chair(k, 2.48, 1.75, 9)
    for x, y, z, w, d, h, c, r in ((-1.95, 2.0, 0.02, 1.0, 1.35, 0.26, RED, 24), (-2.2, 0.2, 0.02, 0.95, 1.25, 0.22, SKY, -38)):
        _pivot(k, "book", (x, y, z), lambda q: _book(q, w, d, h, c), rot=(0, 0, r))
    _pivot(k, "book", (-1.98, 1.96, 0.345), lambda q: _book(q, 0.9, 1.2, 0.2, GOLD), rot=(0, 0, -12))
    for i, (x, y, r) in enumerate(((-1.55, 3.75, 15), (-2.95, 2.95, -30), (0.9, 3.45, 40))):
        _pivot(k, "sheet", (x, y, 0.02), lambda q: _sheet(q, 0.85, 1.1, i + 3), rot=(0, 0, r))


# ================================================================== 숫자
_DIG = None


def _glyph(k, ch, face, x, z, h, thick, color, y=0.0, rough=0.5, emit=0.0, bev=0.02, tilt=0.0):
    """직접 그린 숫자 하나 (왼쪽 아래 (x, z), 높이 h, 앞뒤 y..y+thick). 앞(+y)에서 읽히게 좌우를 뒤집어 놓음."""
    global _DIG
    import bmesh
    import bpy
    if _DIG is None:
        _DIG = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "mg_digits.json")))
    cu = bpy.data.curves.new("mg_dig", "CURVE")
    cu.dimensions, cu.fill_mode, cu.resolution_u = "2D", "BOTH", 1
    cu.extrude, cu.bevel_depth, cu.bevel_resolution, cu.offset = thick / 2 - bev, bev, 2, -bev
    ct, st = math.cos(tilt), math.sin(tilt)
    for o in _DIG[face][ch]:
        sp = cu.splines.new("POLY")
        sp.points.add(len(o) - 1)
        for q, (a, b) in zip(sp.points, o):
            a, b = (a - 0.32) * h, (b - 0.5) * h
            q.co = (a * ct - b * st, a * st + b * ct, 0, 1)
        sp.use_cyclic_u = True
    tmp = bpy.data.objects.new("mg_dig", cu)
    me = bpy.data.meshes.new_from_object(tmp)
    bpy.data.objects.remove(tmp)
    bm = bmesh.new()
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    for v in bm.verts:                                       # 그림면 (a, b, c) -> 앞에서 읽히는 (-a, c, b)
        a, b, c = v.co
        v.co = (-a, c + thick / 2 + y, b)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = k._ob(bm, color, (x - 0.32 * h, 0, z + 0.5 * h), (0, 0, 0), rough, emit, 0.0, True)
    ob.data.materials.clear()
    import proplib
    ob.data.materials.append(proplib._m(color, rough, emit))
    for p in ob.data.polygons:
        p.material_index = 0
    return _crisp(ob, 40)


# ================================================================== 남은 시간 초시계
SR, SZ = 1.30, 1.30                                          # 판 반지름, 가운데 높이


def _annulus(k, r0, r1, a0, a1, y0, y1, color, rough=0.5, emit=0.0, n=20, bev=0.03):
    """앞을 보는 부채꼴 고리 조각 (각도: 12시에서 시계 방향, 도)."""
    O = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        O.append((-r1 * math.sin(a), SZ + r1 * math.cos(a)))
    for i in range(n, -1, -1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        O.append((-r0 * math.sin(a), SZ + r0 * math.cos(a)))
    m = n + 1
    V = [(x, y, z) for y in (y0, y1) for x, z in O]
    q = 2 * m
    F = [(i, i + 1, q - 2 - i, q - 1 - i) for i in range(n)] + [(q + i, q + i + 1, 2 * q - 2 - i, 2 * q - 1 - i) for i in range(n)]
    F += [(i, (i + 1) % q, q + (i + 1) % q, q + i) for i in range(q)]
    return _bevel(_crisp(_mesh(k, V, F, color, rough, emit), 30), bev)


def _watch(k):
    """초시계 몸: 주홍 테, 크림 판, 위에 누르는 꼭지 (앞뒤로 도톰, 뒷면은 주홍)."""
    prof = [(0.0, -0.20), (1.08, -0.20), (1.22, -0.17), (SR, -0.06), (SR, 0.10), (1.26, 0.20), (1.18, 0.24), (1.11, 0.20), (1.09, 0.10), (0.0, 0.10)]
    b = _crisp(_lathe(k, prof[:-1] + [(1.09, 0.04), (0.0, 0.04)], RED, sides=96, rough=0.42), 50)
    f = _lathe(k, [(0.0, 0.0), (1.10, 0.0), (1.10, 0.10), (0.0, 0.10)], CREAM, sides=96, rough=0.75)
    _crisp(f, 40)
    for o in (b, f):
        o.rotation_euler, o.location = (math.radians(-90), 0, 0), (0, 0, SZ)
    _bevel(k.box((0.34, 0.24, 0.30), (0, 0, 2 * SR + 0.08), AMBER, rough=0.4, bevel=0), 0.04)
    _bevel(k.box((0.62, 0.36, 0.24), (0, 0, 2 * SR + 0.30), RED, rough=0.42, bevel=0), 0.08)
    for s in (1, -1):                                       # 옆 꼭지
        c = _pivot(k, "ear", (0, 0, SZ), lambda q: _bevel(q.box((0.30, 0.26, 0.34), (0, 0, SR + 0.06), AMBER, rough=0.4, bevel=0), 0.05))
        c.rotation_euler = (0, math.radians(38 * s), 0)


def _sec(n):
    """남은 시간 표지: 10초마다 한 칸씩 줄어드는 굵은 고리 + 굵은 숫자."""
    def f(k):
        _watch(k)
        left = n // 10
        for i in range(6):                                  # 12시에서 시계 방향으로 여섯 칸, 지난 칸은 옅게
            on = i >= 6 - left
            _annulus(k, 0.89, 1.045, 60 * i + 3.5, 60 * i + 56.5, 0.06, 0.20 if on else 0.15, (RED if n <= 20 else GOLD) if on else "#dccfb8", 0.5, 0.12 if on else 0.0)
        s, h = str(n), 0.98
        col = INK if n > 20 else "#c63f26"
        if len(s) == 1:
            _glyph(k, s, "bold", 0.32 * 1.22, SZ - 0.61, 1.22, 0.20, col, 0.06)
        else:
            for i, c in enumerate(s):
                x = 0.342 - i * 0.684 + 0.32 * h
                _glyph(k, c, "bold", x + (0.03 if c == "1" else 0.0), SZ - h / 2, h, 0.20, col, 0.06)
    f.__doc__ = "남은 시간 %d초 초시계 표지 (폭 2.6, 높이 3.0, 원점 = 판 아래 가운데)." % n
    return f


for _n in (60, 50, 40, 30, 20, 10, 0):
    globals()["mg_sec_%d" % _n] = _sec(_n)


def mg_sec_run(k):
    """숫자 없는 초시계: 굵은 바늘이 48 프레임에 한 바퀴 (반복)."""
    _watch(k)
    for i in range(12):
        big = i % 3 == 0
        w = 5.0 if big else 3.0
        _annulus(k, 0.76 if big else 0.86, 1.00, 30 * i - w, 30 * i + w, 0.06, 0.17, INK if big else AMBER, 0.6, n=6)

    def hand(q):
        _bevel(_prism(q, [(-0.10, -0.28), (0.10, -0.28), (0.075, 0.66), (0.0, 0.80), (-0.075, 0.66)], 0.10, "#c63f26", "xz", 0.25, rough=0.45), 0.02)
        c = _crisp(_lathe(q, [(0.0, 0.0), (0.16, 0.0), (0.16, 0.24), (0.12, 0.28), (0.0, 0.28)], AMBER, sides=40, rough=0.4), 40)
        c.rotation_euler, c.location = (math.radians(-90), 0, 0), (0, 0.09, 0)
    p = _pivot(k, "hand", (0, 0, SZ), hand)
    _keys(p, "rotation_euler", [(1, (0, 0, 0)), (49, (0, -360, 0))], "LINEAR", cyc=True, deg=True)


# ================================================================== 책 쏟아짐
def _fall(p, x0, y0, z0, x1, y1, z1, r0, r1, f0, f1, bounce=0.0):
    """(x0,y0,z0) 에서 f0 에 떨어지기 시작해 f1 에 (x1,y1,z1) 에 닿고, bounce 만큼 한 번 튄 뒤 16 에 멈춤."""
    L, R = [], []
    for f in range(1, 17):
        u = max(0.0, min(1.0, (f - f0) / float(f1 - f0)))
        z = z0 + (z1 - z0) * u * u + 0.9 * math.sin(math.pi * u) * 0.35
        if f > f1 and bounce:
            v = min(1.0, (f - f1) / float(16 - f1))
            z = z1 + bounce * 4 * v * (1 - v)
        L.append((f, (x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, z)))
        w = u ** 0.9
        R.append((f, tuple(a + (b - a) * w for a, b in zip(r0, r1))))
    _keys(p, "location", L, "LINEAR")
    _keys(p, "rotation_euler", R, "LINEAR", deg=True)


def mg_books_fall(k):
    """1->16 책 다섯 권과 종이 여섯 장이 높이 2.6 (책상 위)에서 앞으로 우르르 쏟아져 흩어짐, 뒤로 멈춤. 원점 = 책상 앞 바닥."""
    B = [(1.0, 1.35, 0.26, RED, 0.35, 1.45, 1.15, 20, 0.0), (0.95, 1.25, 0.22, SKY, -0.35, -1.35, 0.95, -28, 0.31), (0.9, 1.2, 0.30, GOLD, 0.1, 0.15, 2.05, 8, 0.58),
         (1.0, 1.3, 0.24, MOSS, -0.2, -1.55, 2.55, 35, 0.93), (0.85, 1.15, 0.22, PINK, 0.25, 1.75, 2.75, -15, 1.22)]
    for i, (w, d, h, c, x0, x1, y1, yaw, dz) in enumerate(B):
        p = _pivot(k, "book", (0, 0, 0), lambda q: _pivot(q, "in", (0, 0, -h / 2), lambda e: _book(e, w, d, h, c)))
        f0 = 1 + i * 1.1
        _fall(p, x0, -0.35, 2.62 + dz + h / 2, x1, y1, 0.02 + h / 2, (0, 0, 4 * (-1) ** i), (360 if i % 2 else -360, 0, yaw), f0, f0 + 8.0, 0.10)
    S = [(-2.6, 1.6, 30), (2.7, 1.9, -20), (-0.6, 3.7, 12), (0.95, 3.95, -35), (2.95, 3.6, 25), (-2.75, 3.55, -10)]
    for i, (x1, y1, yaw) in enumerate(S):
        p = _pivot(k, "sheet", (0, 0, 0), lambda q: _sheet(q, 0.85, 1.1, i + 11))
        _fall(p, (0.3, -0.3, 0.1)[i % 3], -0.3, 4.12 + 0.12 * i, x1, y1, 0.02, (0, 0, 10 * i), (0, 0, yaw), 1.5 + 0.6 * i, 11.0 + 0.8 * i)
        q = p.children[0]                                   # 팔랑임 (닿으면 0)
        f1 = 11.0 + 0.8 * i
        _keys(q, "rotation_euler", [(f, tuple(a * max(0.0, 1 - f / f1) * math.sin(0.9 * f + i + e) for a, e in ((55, 0.0), (40, 1.3))) + (0.0,)) for f in range(1, 17)], "LINEAR", deg=True)


# ================================================================== 축제 소품
def _flag(k, w, h, color):
    """도톰한 삼각 깃발 (원점 = 윗변 가운데)."""
    O = [(-w / 2, 0.0), (w / 2, 0.0)]
    O += [(w / 2 * (1 - u) + 0.0, -h * u) for u in (0.5, 0.93)] + [(0.0, -h)] + [(-w / 2 * (1 - u), -h * u) for u in (0.93, 0.5)]
    return _bevel(_prism(k, O, 0.09, color, "xz", 0.0, rough=0.8), 0.03)


FLAGS = (RED, GOLD, MOSS, CREAM, SKY)


def mg_garland(k):
    """색 삼각 깃발 줄 (폭 12, 원점 = 줄 양 끝 높이의 가운데, 가운데가 1.1 처짐). 48 반복 살랑."""
    def zz(x):
        return -1.1 * (1 - (x / 6.0) ** 2)
    _tube(k, [(6.0 * (i / 20.0 - 1), 0, zz(6.0 * (i / 20.0 - 1))) for i in range(41)], 0.065, WOOD_DK, sides=12, rough=0.8)
    for i in range(9):
        x = -5.1 + 10.2 * i / 8
        sl = math.degrees(math.atan(2.2 * x / 36.0))
        p = _pivot(k, "flag", (x, 0, zz(x) - 0.02), lambda q: _pivot(q, "sl", (0, 0, 0), lambda e: _flag(e, 0.98, 1.25, FLAGS[i % 5]), rot=(0, -sl, 0)))
        _cyc(p, "rotation_euler", lambda u, a=i: (11 * _sin(u, 1, 0.09 * a) + 3 * _sin(u, 2, 0.17 * a), 0, 0), 48, 2, deg=True)
    for s in (1, -1):
        _pivot(k, "bow", (s * 6.0, 0, 0), lambda q: q.sphere(0.17, (0, 0, 0), GOLD, rough=0.45))


def _star(k, r, color, t=0.16):
    O = [((r if i % 2 == 0 else 0.56 * r) * math.sin(TAU * i / 10), (r if i % 2 == 0 else 0.56 * r) * math.cos(TAU * i / 10)) for i in range(10)]
    return _bevel(_prism(k, O, t, color, "xz", 0.0, rough=0.5), 0.045)


def mg_box(k):
    """축제 장식이 담긴 종이 상자 (폭 2.6, 깊이 1.9, 상자 높이 1.6, 장식까지 약 2.7)."""
    w, d, h, t = 2.6, 1.9, 1.6, 0.12
    for s in (1, -1):
        _bevel(k.box((w, t, h), (0, s * (d / 2 - t / 2), h / 2 + 0.01), CARD, rough=0.85, bevel=0), 0.03)
        _bevel(k.box((t, d - 2 * t + 0.02, h - 0.08), (s * (w / 2 - t / 2 - 0.04), 0, h / 2 - 0.02), CARD, rough=0.85, bevel=0), 0.03)
        _pivot(k, "lid", (0, s * (d / 2 - 0.03), h - 0.02), lambda q: _bevel(q.box((w - 0.10, 0.08, 0.70), (0, 0, 0.33), CARD_DK, rough=0.85, bevel=0), 0.025), rot=(-s * 118, 0, 0))
    k.box((w - 0.3, d - 0.3, 0.1), (0, 0, 1.02), CARD_DK, rough=0.9, bevel=0)
    _bevel(k.box((w + 0.10, 0.10, 0.34), (0, d / 2 + 0.02, 0.62), GOLD, rough=0.6, bevel=0), 0.03)        # 앞 띠
    _pivot(k, "st", (0.0, d / 2 + 0.11, 0.62), lambda q: _star(q, 0.44, RED, 0.16))
    _pivot(k, "st", (0.62, -0.10, 1.86), lambda q: _star(q, 0.62, GOLD, 0.22), rot=(-12, 14, 12))
    _pivot(k, "st", (-0.82, 0.30, 1.62), lambda q: _star(q, 0.42, PINK, 0.18), rot=(-18, -20, -10))
    for x, y, z, r, c in ((-0.28, 0.40, 1.46, 0.38, SKY), (0.42, 0.50, 1.36, 0.30, MOSS), (-0.40, -0.42, 1.60, 0.44, RED), (0.96, 0.44, 1.34, 0.27, CREAM), (-0.98, -0.36, 1.34, 0.27, GOLD_HI)):
        _pivot(k, "ball", (x, y, z), lambda q: Y._crisp(_lathe(q, [(r * math.sin(math.pi * i / 18), -r * math.cos(math.pi * i / 18)) for i in range(19)], c, sides=36, rough=0.4), 60))


# ================================================================== 칠판 답
def mg_mathboard(k):
    """칠판에 붙는 분필 답 '7 x 8 = 56' (폭 약 7, 높이 1.75). 원점 = 가운데, 칠판 면이 y = 0. 바탕판 없음, 글자만 0.06 솟음."""
    h, R = 1.75, random.Random(8)
    row = [("7", 0.0), ("x", 1.22), ("8", 2.34), ("=", 3.62), ("5", 4.92), ("6", 5.98)]
    for c, u in row:
        _glyph(k, c, "chalk", 3.55 - u, -h / 2 + R.uniform(-0.05, 0.05), h, 0.07, "#fbf7ea", -0.01, rough=0.95, bev=0.012, tilt=R.uniform(-0.05, 0.05))


# ================================================================== 빗자루
def mg_broom_h(k):
    """손 소품 교실 빗자루 (길이 4.7, 원점 = 손 자리, 자루가 위(+z), 솔이 아래). 팔을 앞으로 45도쯤 들면 똑바로 섬."""
    _crisp(_lathe(k, [(0.0, -1.45), (0.085, -1.45), (0.085, 2.40), (0.06, 2.48), (0.0, 2.50)], WOOD, sides=24, rough=0.55), 40)
    _crisp(_lathe(k, [(0.10, 2.10), (0.125, 2.14), (0.125, 2.40), (0.10, 2.55), (0.0, 2.58)], MOSS, sides=24, rough=0.5), 40)
    _bevel(k.box((0.86, 0.30, 0.30), (0, 0, -1.38), MOSS, rough=0.5, bevel=0), 0.08)
    n = 7                                                   # 굵은 솔 다발
    for i in range(n):
        x = -0.36 + 0.72 * i / (n - 1)
        _tube(k, [(x, 0, -1.46), (x * 1.18, 0.01, -1.80), (x * 1.42, 0.02 * (-1) ** i, -2.20)], [0.075, 0.105, 0.095], "#e2b866" if i % 2 else "#d3a552", sides=12, rough=0.9, flat=1.0)


NAMES = ("mg_desk mg_desk_empty mg_desk_only mg_sec_60 mg_sec_50 mg_sec_40 mg_sec_30 mg_sec_20 mg_sec_10 mg_sec_0 mg_sec_run "
         "mg_books_fall mg_box mg_garland mg_mathboard mg_broom_h").split()
SIZES = {
    "mg_desk": dict(size=(2.7, 3.55, 2.6)), "mg_desk_empty": dict(size=(7.2, 5.15, 2.6)), "mg_desk_only": dict(size=(2.7, 1.9, 2.6)),
    "mg_books_fall": dict(size=(7.0, 5.2, 4.2)), "mg_box": dict(size=(2.7, 3.1, 2.5)), "mg_garland": dict(size=(12.3, 0.6, 2.6)), "mg_mathboard": dict(size=(7.0, 0.07, 1.75)),
    "mg_broom_h": dict(size=(1.2, 0.3, 4.8), hand=True, grip=(0.0, 0.0, -2.0), hold_rot=(-45.0, 0.0, 0.0)),
}
SIZES.update({n: dict(size=(2.6, 0.5, 3.0)) for n in NAMES if n.startswith("mg_sec_")})
BUILDERS = {n: G._clean(globals()[n]) for n in NAMES}

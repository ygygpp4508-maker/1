# -*- coding: utf-8 -*-
"""38편 "죽은 척만 하는 최강 헌터" 소품. 전부 직접 모델링 (2026-12, 상업용 OK).
완전 오리지널: 실제 상표·작품의 디자인을 닮지 않은 창작 소품. 글자("3년 전", "47", "48")는 엔진의 Black Han Sans (OFL).

kingdom_props 끝에서 BUILDERS / SIZES 에 합쳐 proplib 에서 쓴다 (jj_props_install.py).
바닥 z = 0, 앞 = +y (카메라 쪽), 캐릭터 키 약 5. 앞에서 보면 +x 가 화면 왼쪽.
키프레임은 장면 첫 프레임 = 1 기준. 늦추려면 props 의 delay.

반짝임(z-fighting) 방지: 같은 방향 면은 0.04 이상 띄우거나 둥근 면으로. 가는 선·촘촘한 무늬·반투명 재질 없음. 사라짐은 크기 0.
"""
import math
import random

import fk_props as F
import game_props as G

_plate, _prism, _round_rect, _lathe, _mesh = F._plate, F._prism, F._round_rect, F._lathe, F._mesh
_keys, _pivot, _cyc, _ease = F._keys, F._pivot, F._cyc, F._ease
_curve, _stube, _blob, _crisp, _bevel, _ramp, _paint, _polar, _noise = F._curve, F._stube, F._blob, F._crisp, F._bevel, F._ramp, F._paint, F._polar, F._noise
_box_b, _spoon, _drift = F._box_b, F._spoon, F._drift
TAU = 2 * math.pi

# ------------------------------------------------------------------ 색
CREAM, CREAM_DK, WHITE = "#fbf0da", "#e6d3b1", "#fffaf0"
JADE, JADE_DK, JADE_HI = "#4fb8a4", "#2f8f86", "#8fe0cd"
WALNUT, WALNUT_DK, WALNUT_HI = "#7a4a2e", "#573320", "#9a6440"
BRASS = "#d9a441"
PLUM, PLUM_DK = "#7a3558", "#58243f"
VIOLET = "#3a2f63"
SKIN, SKIN_DK = "#f3c6a5", "#dd9c80"
RED, RED_DK, BLUE, BLUE_DK = "#d8433b", "#8f2420", "#2f7fd8", "#1c4c8c"
CUST, CARA, CARA_HI = "#ffd463", "#8f4417", "#b9642a"
LEAF = "#5fa35a"


# ================================================================== 도우미
def _puffy(k, O, c, T, col, rough=0.35, emit=0.0, n=14, y=0.0, sq=1.0):
    """별 모양으로 보이는 외곽선 O [(x, z)] 를 가운데 c 에서 도톰하게 부풀린 덩어리 (앞뒤 대칭, 두께 2T)."""
    m = len(O)
    V, Fc = [(c[0], y + T, c[1]), (c[0], y - T, c[1])], []
    for j in range(1, n + 1):
        a = math.pi / 2 * j / n
        s, h = math.sin(a), T * math.cos(a) ** sq
        for sg in ((1, -1) if j < n else (0,)):
            V += [(c[0] + (x - c[0]) * s, y + sg * h, c[1] + (z - c[1]) * s) for x, z in O]

    def ix(j, side, i):
        i %= m
        return 2 + (2 * n - 2) * m + i if j == n else 2 + (2 * (j - 1) + side) * m + i
    for side in (0, 1):
        Fc += [(side, ix(1, side, i), ix(1, side, i + 1)) for i in range(m)]
        Fc += [(ix(j, side, i), ix(j + 1, side, i), ix(j + 1, side, i + 1), ix(j, side, i + 1)) for j in range(1, n) for i in range(m)]
    return _mesh(k, V, Fc, col, rough, emit)


def _closed(pts, n=8):
    """닫힌 부드러운 외곽선."""
    P = pts[-2:] + pts + pts[:2]
    Q = _curve(P, n)
    return Q[2 * n:-(3 * n) or None][: n * len(pts)]


def _text(k, body, x, y, z, size, col, th=0.05, tr=0.05, rough=0.6, emit=0.1):
    """Black Han Sans 글자. (x, z) = 가운데(숫자·글자 높이의 가운데), 앞면은 y + th."""
    import bpy
    import proplib
    import sets as S
    import os
    font = bpy.data.fonts.load(os.path.join(S.ROOT, "assets", "fonts", "BlackHanSans-Regular.ttf"), check_existing=True)
    L = []
    for ch in body:
        if ch == " ":
            L.append((None, 0, 0.30 * size, 0, 0))
            continue
        cu = bpy.data.curves.new("jj_ch", "FONT")
        cu.body, cu.size, cu.font, cu.extrude, cu.resolution_u = ch, size, font, th, 8
        ob = bpy.data.objects.new("jj_ch", cu)
        bpy.context.scene.collection.objects.link(ob)
        bpy.context.view_layer.update()
        xs, zs = [c[0] for c in ob.bound_box], [c[1] for c in ob.bound_box]
        cu.materials.append(proplib._m(col, rough, emit))
        ob.parent = k.root
        L.append((ob, min(xs), max(xs) - min(xs), min(zs), max(zs)))
    tot = sum(q[2] for q in L) + tr * size * (len(L) - 1)
    lo, hi = min(q[3] for q in L if q[0]), max(q[4] for q in L if q[0])
    u = x + tot / 2
    for ob, a, w, _, _ in L:
        if ob is not None:
            ob.location = (u + a, y, z - (lo + hi) / 2)
            ob.rotation_euler = (math.radians(90), 0, math.radians(180))
        u -= w + tr * size


def _cut(ob, balls):
    """둥근 덩이로 파낸 자국 (한입 먹은 자리). balls = [(x, y, z, r)]."""
    import bmesh
    import bpy
    from mathutils import Matrix
    bm = bmesh.new()
    for b in balls:
        bmesh.ops.create_icosphere(bm, subdivisions=4, radius=b[3], matrix=Matrix.Translation(b[:3]))
    me = bpy.data.meshes.new("cut")
    bm.to_mesh(me)
    bm.free()
    c = bpy.data.objects.new("cut", me)
    bpy.context.scene.collection.objects.link(c)
    c.parent = ob.parent
    md = ob.modifiers.new("cut", "BOOLEAN")
    md.operation, md.object, md.solver, md.use_self = "DIFFERENCE", c, "EXACT", True
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    new = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), depsgraph=dg)
    mat = ob.data.materials[0]
    ob.modifiers.clear()
    ob.data = new
    new.materials.clear()
    new.materials.append(mat)
    for p in new.polygons:
        p.material_index = 0
    bpy.data.objects.remove(c, do_unlink=True)
    return _crisp(ob, 38)


def _wisp(k, name, x, y, z0, h, w, r, col, ph, emit=0.5, rise=0.9):
    """끝이 가는 S자 김 한 줄기가 오르며 피었다 사라짐 (48 반복)."""
    p = _pivot(k, name, (x, y, z0), lambda kk: _stube(kk, [(0, 0, 0), (w, 0, 0.28 * h), (-w, 0, 0.62 * h), (0.6 * w, 0, h)], [0.25 * r, r, 0.9 * r, 0.12 * r], col, n=10, sides=16, rough=0.95, emit=emit))
    L, S = [], []
    for j in range(25):
        q = (j % 24 / 24 + ph) % 1.0
        s = _ease(min(1.0, q / 0.22, (1 - q) / 0.30))
        s = 0.0 if s < 0.08 else s
        L.append((1 + 2 * j, (x + 0.10 * math.sin(TAU * q), y, z0 + rise * q)))
        S.append((1 + 2 * j, (s, s, s * (0.75 + 0.35 * q))))
    _keys(p, "location", L, "LINEAR", cyc=True)
    _keys(p, "scale", S, "LINEAR", cyc=True)


def _pulse(kp, seq, cyc=False):
    """seq = [(프레임, 크기)] -> 통통한 두근."""
    _keys(kp, "scale", [(f, (s, 1 + 1.3 * (s - 1), s)) for f, s in seq], "LINEAR", cyc=cyc)


# ================================================================== 심장 등
def _heart_balls():
    """통통한 하트 덩이 (폭 약 4.5, 높이 약 4.1, 아래 끝 z -2.0)."""
    B = [(0, 0, -0.9 + 0.14 * i, 0.72 + 0.03 * i, 0.80 + 0.012 * i, 0.72) for i in range(9)]
    for s in (1, -1):
        for j in range(19):
            u = j / 18.0
            r = 0.42 + 0.78 * _ease(u) ** 0.9
            B.append((s * (1.08 * u ** 1.15), 0, -1.74 + 2.60 * u ** 0.92, r, 0.96 * r, r))
    return B


HZ = 3.55                                                     # 심장 가운데 높이
CORAL, GREY = ("#c22f3f", "#ff6f62", "#ffb39a"), ("#5e7086", "#8ea3b8", "#c3d0dc")


def _lamp(k):
    """놋쇠 받침과 목 (심장이 얹히는 자리)."""
    _crisp(_lathe(k, [(0, 0), (1.45, 0), (1.55, 0.08), (1.55, 0.26), (1.42, 0.36), (0.95, 0.46), (0.42, 0.62), (0.30, 0.95), (0.34, 1.22), (0.62, 1.42), (0.70, 1.62), (0, 1.62)], BRASS, sides=72, rough=0.35), 40)
    k.torus(1.53, 0.10, (0, 0, 0.17), WALNUT, seg=72, ring=14, rough=0.6)


def _glass(k, mix, emit):
    """심장 모양 유리: mix 0 = 산호색, 1 = 회청색. 원점 = 심장 가운데."""
    def c(i):
        a, b = _ramp([(0, CORAL[i])], 0), _ramp([(0, GREY[i])], 0)
        return tuple(x + (y - x) * mix for x, y in zip(a, b))
    d, m, h = c(0), c(1), c(2)

    def col(x, y, z):
        t = min(1.0, max(0.0, 0.52 + 0.20 * z + 0.30 * (y > 0) * math.exp(-(x * x + (z - 0.1) ** 2) / 1.6)))
        a, b, u = (d, m, t / 0.55) if t < 0.55 else (m, h, (t - 0.55) / 0.45)
        u = _ease(u)
        return tuple(p + (q - p) * u for p, q in zip(a, b))
    _paint(_blob(k, _heart_balls(), "#ff6f62", voxel=0.07, smooth=22), col, rough=0.18, emit=emit)
    for x, y, z, a, b, rt in ((1.42, 0.86, 1.52, 0.34, 0.17, 38), (1.93, 0.72, 0.98, 0.12, 0.12, 60)):              # 유리의 빛 자국
        _pivot(k, "hi", (x, y, z), lambda kk: kk.sphere(1.0, (0, 0, 0), WHITE, scale=(a, 0.09, b), rough=0.25, emit=0.5), rot=(30, rt, -26))


def _heart(k, stages, beat, cyc=False):
    """stages = [(mix, 보이기 시작하는 프레임)], beat = 두근 키."""
    _lamp(k)
    p = _pivot(k, "beat", (0, 0, HZ), lambda kk: None)
    for i, (mix, f0) in enumerate(stages):
        q = _pivot(k, "glass%d" % i, (0, 0, 0), lambda kk: _glass(kk, mix, 0.42 * (1 - mix) + 0.05))
        q.parent = p
        if len(stages) > 1:
            f1 = stages[i + 1][1] if i + 1 < len(stages) else 9999
            K = [(1, (1.0,) * 3 if f0 <= 1 else (0.0,) * 3)]
            if f0 > 1:
                K.append((f0 - 0.5, (1.0,) * 3))
            if f1 < 9999:
                K.append((f1 - 0.5, (0.0,) * 3))
            _keys(q, "scale", K, "CONSTANT")
    _pulse(p, beat, cyc)


def jj_c_heart(k):
    """통통한 심장 모양 유리 등, 콩닥콩닥 (48 반복: 5 와 11 에 콩닥, 29 와 35 에 콩닥. 폭 4.4, 높이 6)."""
    B = [(1, 1.0), (2, 0.985), (3, 0.99), (4, 1.05), (5, 1.085), (6, 1.075), (7, 1.05), (8, 1.035), (9, 1.035), (10, 1.05), (11, 1.058), (12, 1.05), (14, 1.02), (16, 1.0), (19, 0.993), (22, 0.997), (25, 1.0)]
    _heart(k, [(0.0, 1)], B + [(f + 24, s) for f, s in B[1:]], True)


def jj_c_stop(k):
    """콩닥이다 멈추고 회청색이 됨 (1 -> 16, 4 에 콩닥, 9 에 약한 콩, 10 부터 색이 바뀌어 16 에 완전히 회청색)."""
    _heart(k, [(0.0, 1), (0.2, 10), (0.42, 11), (0.62, 12), (0.80, 14), (1.0, 16)], [(1, 1.0), (2, 0.97), (4, 1.09), (6, 0.99), (9, 1.035), (12, 0.985), (16, 0.96), (20, 0.96)])


def jj_c_beat(k):
    """회청색에서 6 에 쿵, 산호색으로 밝아지며 크게 뜀 (1 -> 30, 6 과 17 에 쿵)."""
    _heart(k, [(1.0, 1), (0.60, 4), (0.25, 5), (0.0, 6)], [(1, 0.96), (3, 0.93), (4, 0.95), (5, 1.06), (6, 1.17), (7, 1.165), (8, 1.12), (10, 1.03), (12, 1.0), (15, 0.98), (16, 1.05), (17, 1.12), (18, 1.115), (20, 1.05), (22, 1.0), (24, 1.03), (28, 1.0), (30, 1.0)])


# ================================================================== 눈물
def _drop(k, r, col=("#6fd0e6", "#bff0f7"), emit=0.35):
    """눈물방울 (원점 = 둥근 부분 가운데, 뾰족한 끝이 위)."""
    pr = [(0, -r)] + [(r * math.sin(a), -r * math.cos(a)) for a in [math.pi * j / 24 for j in range(1, 15)]]
    r0, z0 = pr[-1]
    pr += [(r0 * (1 - u) ** 1.35 + 0.02 * r * u * (1 - u), z0 + (2.25 * r - z0) * u) for u in [j / 14 for j in range(1, 14)]] + [(0, 2.25 * r)]
    ob = _lathe(k, pr, col[0], sides=48, rough=0.15, emit=emit)
    _paint(ob, lambda x, y, z: _ramp([(0, "#4fb6d8"), (0.5, col[0]), (1, col[1])], 0.45 + 0.4 * x / r + 0.30 * z / r), rough=0.15, emit=emit)
    _pivot(k, "hi", (0.42 * r, 0.80 * r, 0.22 * r), lambda kk: kk.sphere(1.0, (0, 0, 0), WHITE, scale=(0.17 * r, 0.09 * r, 0.26 * r), rough=0.3, emit=0.6), rot=(0, 20, 0))


def _hand(k, s):
    """무릎 위에 엎어 놓은 손 (손끝 +y, 손등이 위, 원점 = 손등 가운데 바닥). s = 엄지 쪽 (+1 / -1)."""
    B = []
    for j in range(12):                                       # 손등
        y = -1.55 + 1.75 * j / 11
        q = 0.80 + 0.20 * _ease(j / 8.0)
        for i in range(9):
            x = (-1 + 2 * i / 8) * 0.66 * q
            B.append((x, y, 0.62 - 0.10 * (x / 0.66) ** 2, 0.36, 0.34, 0.46))
    for x, L, a in ((0.72, 0.92, 5), (0.245, 1.12, 1.5), (-0.235, 1.05, -1.5), (-0.70, 0.76, -5)):    # 가지런한 네 손가락
        for j in range(16):
            u = j / 15.0
            B.append((s * (x + math.sin(math.radians(a)) * L * u), 0.20 + L * u, 0.60 - 0.26 * u * u, 0.235, 0.25, 0.27))
    for j in range(12):                                       # 엄지
        u = j / 11.0
        B.append((s * (0.78 + 0.34 * math.sin(math.pi * 0.62 * u)), -0.75 + 1.05 * u, 0.42, 0.24, 0.26, 0.26))
    _blob(k, B, SKIN, voxel=0.045, smooth=7, rough=0.6)


def _hands(k):
    """남색 무릎 위에 가지런히 놓인 두 손과 크림색 소매 (폭 5.8, 손등 높이 약 2.35)."""
    _blob(k, [(s * 1.35, -1.6 + 0.42 * j, 0.55, 1.42, 0.9, 0.82) for s in (1, -1) for j in range(9)], "#33406b", voxel=0.11, smooth=8, rough=0.95)
    for s in (1, -1):
        def h(kk, s=s):
            _pivot(kk, "h", (0, 0.1, 0), lambda q: _hand(q, -s))
            _pivot(kk, "sl", (0, -1.45, 0.62), lambda q: (_crisp(_lathe(q, [(0, 0.0), (0.72, 0.0), (0.98, -0.06), (1.05, 0.06), (1.05, 0.38), (0.97, 0.50), (0.90, 0.56), (0.92, 1.9), (0, 1.9)], "#f3e4c6", sides=56, rough=0.9, scale=(1.0, 0.78, 1.0)), 50), ), rot=(90, 0, 0))
        _pivot(k, "hand", (s * 1.28, 0.25, 1.32), h, rot=(0, 0, 5 * s))


def jj_c_tear(k):
    """커다란 눈물 한 방울이 1 -> 14 에 떨어져 가지런한 두 손등에 톡, 옥빛 물결 고리 (14 -> 30). 폭 5.8, 높이 7."""
    _hands(k)
    x, y, top = 1.05, 0.25, 2.42                              # 화면 왼쪽 손등
    d = _pivot(k, "tear", (x, y, 6.2), lambda kk: _drop(kk, 0.66))
    _keys(d, "location", [(f, (x, y, 6.0 - (6.0 - top - 0.55) * ((f - 1) / 13.0) ** 1.9)) for f in range(1, 15)] + [(15, (x, y, top + 0.05)), (16, (x, y, top))], "LINEAR")
    _keys(d, "scale", [(1, (0.92, 0.92, 0.95)), (4, (1, 1, 1)), (13, (0.92, 0.92, 1.12)), (14, (1.05, 1.05, 0.92)), (15, (1.35, 1.35, 0.30)), (16, (0,) * 3)], "LINEAR")
    for i, (f0, R) in enumerate(((14, 2.1), (17, 1.65), (20, 1.15))):
        p = _pivot(k, "ring%d" % i, (x, y, top + 0.20 - 0.05 * i), lambda kk: kk.torus(1.0, 0.075, (0, 0, 0), (JADE, JADE_HI, JADE)[i], seg=72, ring=14, rough=0.5, emit=0.35))
        K = [(1, 0.0), (f0, 0.0)] + [(f0 + 1 + j, R * (0.25 + 0.75 * (1 - (1 - j / 9.0) ** 2))) for j in range(0, 10, 3) if f0 + 1 + j < 28]
        K += [(28 + i, R * 1.07), (29 + i, 0.0)]                # 다 퍼지면 하나씩 톡 사라짐
        _keys(p, "scale", [(f, (s, s, 0.0 if s == 0 else min(1.0, 0.3 + 0.5 * s))) for f, s in K], "LINEAR")
    for i in range(6):                                        # 톡 튀는 작은 방울
        a = TAU * i / 6 + 0.35
        p = _pivot(k, "bit%d" % i, (x, y, top), lambda kk: kk.sphere(0.13 + 0.03 * (i % 2), (0, 0, 0), "#8fdcec", rough=0.2, emit=0.35))
        K = [(1, 0, 0), (14, 0, 0), (15, 0.14, 1), (18, 0.55, 1), (21, 0.86, 0.9), (24, 1.05, 0.5), (26, 1.12, 0)]
        _keys(p, "location", [(f, (x + 1.15 * u * math.cos(a), y + 0.9 * u * math.sin(a), top + 0.12 + 4.0 * u * (1.12 - u) * (0.75 + 0.25 * (i % 2)))) for f, u, s in K], "LINEAR")
        _keys(p, "scale", [(f, (s,) * 3) for f, u, s in K], "LINEAR")


# ================================================================== 푸딩
def _dish(k, R=1.0, smear=False):
    """크림색 접시, 옥빛 테 (지름 2R, 높이 약 0.17R, 놓는 면 z 0.09R)."""
    _crisp(_lathe(k, [(0, 0), (0.50 * R, 0), (0.54 * R, 0.02 * R), (0.62 * R, 0.06 * R), (0.95 * R, 0.14 * R), (0.98 * R, 0.17 * R), (0.93 * R, 0.19 * R), (0.62 * R, 0.10 * R), (0.55 * R, 0.09 * R), (0, 0.09 * R)], CREAM, sides=80, rough=0.35), 50)
    k.torus(0.965 * R, 0.035 * R, (0, 0, 0.168 * R), JADE, seg=80, ring=14, rough=0.4)


def _flan(k, s=1.0, bite=None, cream=True):
    """통통한 캐러멜 푸딩 (원점 = 바닥 가운데, 바닥 지름 2.0 s, 높이 1.35 s)."""
    rows = [(0, 0), (0.93, 0), (0.99, 0.05), (1.0, 0.12), (0.95, 0.42), (0.89, 0.74), (0.835, 0.98), (0.80, 1.05), (0, 1.05)]
    a = _lathe(k, [(r * s, z * s) for r, z in rows], CUST, sides=96, rough=0.32, emit=0.06)
    _crisp(a, 50)
    # 캐러멜 덮개: 가장자리가 물결처럼 흘러내림
    n, V, Fc = 96, [], []
    def low(t):
        return 0.80 - 0.10 * math.sin(3 * t + 0.6) - 0.075 * math.sin(5 * t + 2.0) - 0.04 * math.sin(8 * t)
    prof = [("lo", -0.03), ("lo", 0.028), ("up", 0.045), (0.97, 0.05), (1.06, 0.03), (1.115, -0.05), (1.135, -0.20)]
    for q, o in prof:
        for i in range(n):
            t = TAU * i / n
            z = low(t) if q == "lo" else (low(t) + 0.06 if q == "up" else q)
            r = 0.89 - (z - 0.74) * 0.23 + o + (0.0 if z < 1.0 else 0.0)
            V.append((r * s * math.cos(t), r * s * math.sin(t), z * s))
    m = len(prof)
    V += [(0, 0, 1.135 * s), (0, 0, 0.9 * s)]
    for j in range(m - 1):
        Fc += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    Fc += [((m - 1) * n + i, (m - 1) * n + (i + 1) % n, m * n) for i in range(n)] + [((i + 1) % n, i, m * n + 1) for i in range(n)]
    b = _crisp(_mesh(k, V, Fc, CARA, 0.16, 0.04), 60)
    if bite:
        B = [tuple(v * s for v in q) for q in bite]
        _cut(a, B)
        _cut(b, [(x, y, z, r + 0.035 * s) for x, y, z, r in B])
    k.sphere(1.0, (0.46 * s, 0.36 * s, 1.135 * s), CARA_HI, scale=(0.17 * s, 0.10 * s, 0.018 * s), rough=0.2, emit=0.2)
    if cream:
        _crisp(_lathe(k, [(0, 1.10 * s), (0.27 * s, 1.10 * s), (0.31 * s, 1.17 * s), (0.28 * s, 1.24 * s), (0.20 * s, 1.27 * s), (0.215 * s, 1.32 * s), (0.17 * s, 1.38 * s), (0.10 * s, 1.41 * s), (0.10 * s, 1.45 * s), (0.04 * s, 1.52 * s), (0, 1.54 * s)], WHITE, center=(-0.06 * s, 0, 0), sides=40, rough=0.7, emit=0.08), 70)
        _pivot(k, "leaf", (-0.36 * s, 0.10 * s, 1.24 * s), lambda kk: kk.sphere(1.0, (0, 0, 0), LEAF, scale=(0.20 * s, 0.11 * s, 0.035 * s), rough=0.6), rot=(0, 28, 14))


def _pud(k, s=1.9, bite=None, wob=True):
    _dish(k, 1.50 * s)
    p = _pivot(k, "flan", (0, 0, 0.135 * s), lambda kk: _flan(kk, s, bite))
    if wob:                                                   # 탱글: 바닥은 붙어 있고 윗몸이 살짝 눌렸다 늘어남
        def sc(u):
            a = 0.045 * math.sin(TAU * 4 * u) * (0.35 + 0.65 * abs(math.cos(math.pi * 2 * u)) ** 2)
            return (1 - 0.6 * a, 1 - 0.6 * a, 1 + a)
        _cyc(p, "scale", sc, 48, step=1)
        _cyc(p, "rotation_euler", lambda u: (0, 1.3 * math.sin(TAU * 2 * u), 0), 48, step=1, deg=True)


BITE = [(-0.98, 0.42, 1.04, 0.50), (-0.52, 0.94, 1.06, 0.46)]


def jj_c_pud(k):
    """통통한 캐러멜 푸딩 접시 (48 반복으로 살짝 탱글, 폭 5.7, 높이 3.2)."""
    _pud(k)


def jj_c_pud1(k):
    """한입 먹은 푸딩 (앞 화면 오른쪽 위가 숟가락 자국으로 패임, 움직임 없음, 폭 5.7, 높이 3.2)."""
    _pud(k, bite=BITE, wob=False)


def jj_c_pud0(k):
    """빈 접시와 숟가락, 캐러멜 자국만 남음 (폭 5.7, 높이 1.0)."""
    R = 2.85
    _dish(k, R)
    z = 0.09 * R
    O = _closed([(1.15, 0.15), (0.85, 0.75), (0.1, 0.62), (-0.55, 1.0), (-1.15, 0.45), (-0.8, -0.25), (-1.0, -0.85), (-0.1, -0.75), (0.7, -0.95), (0.95, -0.35)])
    ob = _bevel(_prism(k, O, 0.10, CARA, "xy", z + 0.03, rough=0.16, emit=0.04), 0.04)
    for x, y, r in ((1.38, 0.62, 0.15), (-1.38, -0.30, 0.13), (-1.05, 1.15, 0.11)):
        k.sphere(1.0, (x, y, z + 0.01), CARA, scale=(r, r, 0.07), rough=0.16)
    for x, y, r in ((0.45, 0.10, 0.17), (0.12, -0.18, 0.12)):
        k.sphere(1.0, (x, y, z + 0.15), CUST, scale=(r, 0.85 * r, 0.7 * r), rough=0.4)
    _pivot(k, "sp", (-0.25, 0.65, z + 0.26), lambda kk: _spoon(kk, 3.0, "#d5dae2"), rot=(-90, 0, 0)).rotation_euler = (math.radians(-80), 0, math.radians(125))


def jj_c_label(k):
    """세워 보인 둥근 푸딩 뚜껑: 작게 "유통기한", 크게 "3년 전" (지름 5.9, 원점 = 바닥 가운데)."""
    c = 2.98
    def d(kk):
        n, V = 144, []
        O = [((2.88 + 0.055 * math.cos(24 * TAU * i / n)) * math.cos(TAU * i / n), (2.88 + 0.055 * math.cos(24 * TAU * i / n)) * math.sin(TAU * i / n)) for i in range(n)]
        _bevel(_prism(kk, O, 0.18, JADE, "xz", 0.0, rough=0.4), 0.05)
        _crisp(_lathe_y(kk, [(0, 0.0), (2.55, 0.0), (2.55, 0.15), (2.48, 0.20), (0, 0.20)], CREAM, 96, 0.6), 40)
        _bevel(_plate(kk, 1.05, 0.95, 0.08, JADE_DK, 0, 0.0, 2.95, 0.42, 0.45), 0.04)              # 손잡이 꼬리
    _pivot(k, "lid", (0, 0, c), d)
    _text(k, "유통기한", 0, 0.20, c + 1.30, 0.86, JADE_DK, 0.06)
    _text(k, "3년 전", 0, 0.20, c - 0.12, 1.85, RED, 0.08, tr=0.03)
    for x in (1.1, 0, -1.1):                                  # 아래쪽 작은 푸딩 무늬
        _pivot(k, "mk", (x, 0.18, c - 1.86), lambda kk: (_bevel(_prism(kk, [(-0.30, 0.0), (0.30, 0.0), (0.21, 0.40), (-0.21, 0.40)], 0.12, CUST, "xz", 0.02, rough=0.6), 0.03), _bevel(_plate(kk, 0.50, 0.17, 0.12, CARA, 0, 0.07, 0.40, 0.07, 0.4), 0.02)))


def _lathe_y(k, prof, col, sides=64, rough=0.5, emit=0.0):
    """(r, y) 단면을 y 축으로 돌린 원판 (앞 +y)."""
    ob = _lathe(k, prof, col, sides=sides, rough=rough, emit=emit)
    for v in ob.data.vertices:
        x, y, z = v.co
        v.co = (x, z, -y)
    ob.data.update()
    return ob


# ================================================================== 구두
def _loft(k, secs, col, rough=0.3, n=40, p=2.6, emit=0.0):
    """secs = [(y, 반폭, 아래 z, 위 z)] 를 이은 매끈한 덩어리 (단면은 둥근 네모)."""
    V, Fc = [], []
    for y, w, a, b in secs:
        for i in range(n):
            t = TAU * i / n
            c, s = math.cos(t), math.sin(t)
            V.append((w * math.copysign(abs(c) ** (2 / p), c), y, (a + b) / 2 + (b - a) / 2 * math.copysign(abs(s) ** (2 / p), s)))
    m = len(secs)
    for j in range(m - 1):
        Fc += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    Fc += [tuple(range(n))[::-1], tuple(range((m - 1) * n, m * n))]
    return _crisp(_mesh(k, V, Fc, col, rough, emit), 60)


def _shoe(k, col, dk, leg=3.4):
    """통통한 굽 구두 한 짝과 스타킹 신은 발목 (원점 = 발목 아래 바닥, 앞 +y, 길이 3.1)."""
    def ip_(tab, u):
        for (a, *A), (b, *B) in zip(tab, tab[1:]):
            if u <= b:
                q = (u - a) / (b - a)
                return [x + (y - x) * q for x, y in zip(A, B)]
        return list(tab[-1][1:])
    #      u     반폭   아래   위
    T = [(0.0, 0.46, 0.92, 1.95), (0.22, 0.53, 0.88, 1.88), (0.45, 0.52, 0.55, 1.56), (0.66, 0.66, 0.20, 1.10), (0.82, 0.69, 0.16, 0.92), (1.0, 0.60, 0.17, 0.78)]
    T2 = _curve(T, 10)

    def ip(u):
        return ip_(T2, u)
    S, SO = [], []
    m = 60
    for j in range(m + 1):
        u = 0.5 - 0.5 * math.cos(math.pi * j / m)             # 앞코와 뒤꿈치를 촘촘하게
        w, a, b = ip(u)
        e = min(1.0, u / 0.10)
        f = min(1.0, (1 - u) / 0.24)
        r = math.sqrt(max(0.0, 1 - (1 - e) ** 2)) * math.sqrt(max(0.0, 1 - (1 - f) ** 2.2))
        r = max(r, 0.03)
        q = 0.35 + 0.65 * r
        S.append((-0.95 + 3.1 * u, w * r, a + 0.0, a + (b - a) * q))
        SO.append((-1.00 + 3.2 * u, (w + 0.06) * r, a - 0.16, a + 0.13))
    _loft(k, S, col, 0.22)
    _loft(k, SO, dk, 0.6, p=5.0)
    _crisp(_lathe(k, [(0, 0), (0.40, 0), (0.43, 0.04), (0.41, 0.30), (0.47, 0.70), (0.52, 0.92), (0, 0.92)], dk, center=(0, -0.50, 0), sides=48, rough=0.5), 40)
    _stube(k, [(0, -0.35, 1.45), (0, -0.40, 2.0), (0, -0.42, 2.6), (0, -0.42, leg)], [0.40, 0.375, 0.43, 0.52], "#4a3350", n=8, sides=36, rough=0.9)
    _pivot(k, "strap", (0, -0.36, 2.02), lambda kk: kk.torus(0.42, 0.085, (0, 0, 0), col, seg=56, ring=14, rough=0.25), rot=(-10, 0, 0))
    _pivot(k, "buckle", (0, 0.09, 1.96), lambda kk: kk.sphere(1.0, (0, 0, 0), BRASS, scale=(0.15, 0.08, 0.15), rough=0.3), rot=(-10, 0, 0))
    for s in (1, -1):                                         # 발등의 도톰한 리본
        _pivot(k, "bow", (s * 0.19, 1.02, 1.17), lambda kk: kk.sphere(1.0, (0, 0, 0), dk, scale=(0.23, 0.12, 0.15), rough=0.4), rot=(-28, 14 * s, 0))
    k.sphere(1.0, (0, 1.06, 1.19), BRASS, scale=(0.11, 0.11, 0.12), rough=0.3)


def _hem(k, z0=2.75, z1=5.6):
    """자둣빛 코트 자락 (주름이 넉넉한 치마 모양, 앞에 놋쇠 단추)."""
    n, nz, V, Fc = 144, 22, [], []
    def rr(t, u):                                             # u 0 = 아래 끝
        w = 0.10 * (1 - u) ** 1.2 * math.cos(9 * t) + 0.04 * (1 - u) * math.cos(5 * t + 1)
        return (2.30 - 0.62 * u) * (1 + w)
    for j in range(nz + 1):
        u = j / nz
        for i in range(n):
            t = TAU * i / n
            V.append((rr(t, u) * math.cos(t), 0.80 * rr(t, u) * math.sin(t), z0 + (z1 - z0) * u))
    for i in range(n):                                        # 안쪽으로 말린 아랫단
        t = TAU * i / n
        V.append((0.86 * rr(t, 0) * math.cos(t), 0.69 * rr(t, 0) * math.sin(t), z0 + 0.35))
    V += [(0, 0, z1), (0, 0, z0 + 0.6)]
    for j in range(nz):
        Fc += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    L = (nz + 1) * n
    for i in range(n):
        a = (i + 1) % n
        Fc += [(nz * n + i, nz * n + a, L + n), (a, i, L + i, L + a), (L + a, L + i, L + n + 1)]
    ob = _crisp(_mesh(k, V, Fc, PLUM, 0.9), 70)
    _paint(ob, lambda x, y, z: _ramp([(0, PLUM_DK), (0.55, PLUM), (1, "#8d4468")], 0.5 + 1.8 * (math.hypot(x, y / 0.8) / (2.30 - 0.62 * min(1, max(0, (z - z0) / (z1 - z0)))) - 1) + 0.1 * (z - z0) / (z1 - z0)), rough=0.9)
    F._loop(k, [(1.0 * rr(TAU * i / n, 0) * math.cos(TAU * i / n), 0.80 * rr(TAU * i / n, 0) * math.sin(TAU * i / n), z0 + 0.03) for i in range(n)], 0.13, "#caa15a")
    for z in (4.0, 5.05):
        u = (z - z0) / (z1 - z0)
        k.sphere(1.0, (0.0, 0.80 * rr(math.pi / 2, u) + 0.02, z), BRASS, scale=(0.24, 0.12, 0.24), rough=0.3)


YAW = 24                                                      # 굽이 보이도록 살짝 돌림
FX = 0.92                                                     # 두 발 사이 (왼발 = -x = 화면 오른쪽)


def _shoes(k, go):
    """go(name) -> [(프레임, y, z 들림, 앞꿈치 각)] 또는 None. 왼발 빨강 = -x, 오른발 파랑 = +x."""
    def all_(kk):
        _hem(kk)
        for nm, s, c, d in (("L", -1, RED, RED_DK), ("R", 1, BLUE, BLUE_DK)):
            p = _pivot(kk, "shoe" + nm, (s * FX, -0.55, 0), lambda q: _shoe(q, c, d), rot=(0, 0, -4 * s))
            g = go(nm)
            if g:
                K, cyc = g
                _keys(p, "location", [(f, (s * FX, y, z)) for f, y, z, a in K], "LINEAR", cyc=cyc)
                _keys(p, "rotation_euler", [(f, (a, 0, -4 * s)) for f, y, z, a in K], "LINEAR", cyc=cyc, deg=True)
    _pivot(k, "body", (0, -0.2, 0), all_, rot=(0, 0, YAW), scale=1.25)


STEP = [(1, -0.55, 0.0, 0), (2, -0.50, 0.12, -5), (4, -0.05, 0.62, 4), (6, 0.50, 0.66, 13), (8, 0.86, 0.26, 11), (9, 0.92, 0.07, 7), (10, 0.92, 0.0, 0), (11, 0.92, 0.0, 0)]


def jj_c_shoeL(k):
    """코트 자락과 두 구두, 왼발 빨간 구두가 앞으로 또각 (1 -> 10, 9 에 굽이 닿음. 폭 5.4, 높이 7)."""
    _shoes(k, lambda n: (STEP, False) if n == "L" else None)


def jj_c_shoeR(k):
    """같은 구도, 오른발 파란 구두가 앞으로 또각 (1 -> 10, 9 에 굽이 닿음)."""
    _shoes(k, lambda n: (STEP, False) if n == "R" else None)


def jj_c_shoes(k):
    """두 구두가 번갈아 걷는 48 반복 (제자리걸음. 빨간 왼발이 12, 파란 오른발이 36 에 닿음)."""
    def go(n):
        ph, K = 0.0 if n == "L" else 0.5, []
        for j in range(49):
            u = (j / 48.0 + ph) % 1.0                         # 0 ~ 0.23 앞으로 내딛기 끝, 0.23 ~ 0.75 바닥에서 뒤로, 0.75 ~ 1 들어 올림
            if 0.23 <= u < 0.75:
                q = (u - 0.23) / 0.52
                y, z, a = 0.75 - 1.5 * q, 0.0, 0.0
            else:
                q = ((u - 0.75) % 1.0) / 0.48
                y = -0.75 + 1.5 * _ease(q)
                z = 0.62 * math.sin(math.pi * min(1, q)) ** 1.3
                a = -9 * math.sin(math.pi * min(1.0, q / 0.45)) if q < 0.45 else 11 * math.sin(math.pi * (q - 0.45) / 0.55)
            K.append((1 + j, y, z, a))
        return K, True
    _shoes(k, go)


# ================================================================== 귀
def _quilt(k, W, D, H, cell=1.0, col=(CREAM_DK, CREAM), top=1.0):
    """누빔 이불 언덕 (폭 W, 깊이 D, 높이 H, 원점 = 바닥 가운데)."""
    nx, ny, V, Fc = 200, 120, [], []

    def z_(x, y):
        a, b = 2 * x / W, 2 * y / D
        d = max(0.0, 1 - abs(a) ** 3.2) ** 0.42 * max(0.0, 1 - abs(b) ** 3.2) ** 0.42
        q = abs(math.sin(math.pi * (x + y) / cell / 1.3)) * abs(math.sin(math.pi * (x - y) / cell / 1.3))
        return d, q
    for j in range(ny + 1):
        for i in range(nx + 1):
            x, y = -W / 2 + W * i / nx, -D / 2 + D * j / ny
            d, q = z_(x, y)
            V.append((x, y, H * d * (0.86 + 0.14 * math.sqrt(q * q + 0.03))))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            Fc.append((a, a + 1, a + nx + 2, a + nx + 1))
    ob = _mesh(k, V, Fc, CREAM, 0.95)
    _paint(ob, lambda x, y, z: _ramp([(0, "#cdb68f"), (0.35, col[0]), (1, col[1])], 0.10 + 1.0 * z_(x, y)[1]), rough=0.95)
    return ob


def jj_c_ear(k):
    """이불 위로 쏙 나온 귀 하나가 쫑긋 (48 반복, 9 와 17 에 쫑긋), 옆에서 옥빛 소리 물결이 모여듦. 폭 6, 높이 6.2."""
    _quilt(k, 6.0, 3.6, 2.0)
    O = _closed([(0.0, -0.10), (0.55, 0.05), (0.62, 0.70), (1.02, 1.45), (1.12, 2.30), (0.78, 3.05), (0.05, 3.32), (-0.68, 3.08), (-0.98, 2.35), (-0.78, 1.45), (-0.62, 0.55), (-0.46, 0.02)], 8)

    def ear(kk):
        B = []
        C = (0.08, 1.75)
        m = len(O)
        for q in (0.0, 0.2, 0.4, 0.6, 0.78):                  # 바탕 판
            for i in range(0, m, 4):
                x, z = O[i]
                B.append((C[0] + q * (x - C[0]), -0.02, C[1] + q * (z - C[1]), 0.26, 0.20, 0.26))
        for i in range(int(0.10 * m), int(0.93 * m)):         # 귓바퀴
            x, z = O[i]
            B.append((C[0] + 0.88 * (x - C[0]), 0.20, C[1] + 0.92 * (z - C[1]), 0.20, 0.27, 0.20))
        for x, y, z, r in _curve([(-0.44, 0.10, 2.68, 0.10), (0.16, 0.16, 2.50, 0.15), (0.46, 0.18, 1.98, 0.17), (0.28, 0.18, 1.36, 0.16), (0.02, 0.10, 0.98, 0.12)], 8):
            B.append((x, y, z, r, 1.2 * r, r))
        for j in range(8):                                    # 귓불
            u = j / 7
            B.append((0.06 - 0.04 * u, 0.12, 0.80 - 0.55 * u, 0.44 - 0.03 * u, 0.24, 0.36))
        for j in range(5):                                    # 귀구슬
            B.append((-0.50 + 0.06 * j, 0.16, 1.30 + 0.05 * j, 0.19, 0.24, 0.26))
        ob = _blob(kk, B, SKIN, voxel=0.045, smooth=8, rough=0.6)
        _paint(ob, lambda x, y, z: _ramp([(0, "#cf8a72"), (0.45, "#e9b092"), (1, SKIN)], max((y - 0.06) / 0.40, 2.2 * (((x - 0.05) / 0.80) ** 2 + ((z - 1.85) / 1.28) ** 2 - 0.62), -9 * y - 0.5)), rough=0.6)
    for x, h, w, a, c in ((-1.25, 1.5, 0.42, 26, JADE_DK), (-0.75, 2.1, 0.48, 14, "#2a7f78"), (1.30, 1.35, 0.40, -28, JADE_DK), (0.85, 1.8, 0.46, -14, "#2a7f78"), (0.05, 2.0, 0.5, 0, JADE_DK)):   # 뒤에 비친 옥빛 머리
        _pivot(k, "hair", (x, -0.75, 1.45), lambda kk: _stube(kk, [(0, 0, -0.2), (0.02, 0, 0.35 * h), (-0.02, 0, 0.68 * h), (-0.10 * (1 if x < 0 else -1), 0, h)], [w, 0.92 * w, 0.60 * w, 0.09], c, n=8, sides=24, rough=0.6), rot=(0, -a, 0))
    p = _pivot(k, "ear", (0, 0.10, 1.62), ear)
    E = [(1, 0), (5, 0), (7, -0.4), (9, 1.0), (12, 0.25), (15, -0.2), (17, 1.0), (21, 0.5), (27, 0.5), (33, 0.1), (38, 0), (49, 0)]
    _keys(p, "scale", [(f, (1 - 0.035 * e, 1, 1 + 0.10 * e)) for f, e in E], "LINEAR", cyc=True)
    _keys(p, "rotation_euler", [(f, (0, -6 * e, 0)) for f, e in E], "LINEAR", cyc=True, deg=True)
    for sd in (1, -1):
        for i in range(3):
            arc = [(math.cos(math.radians(a)) * sd, 0, math.sin(math.radians(a))) for a in range(-34, 35, 4)]
            q = _pivot(k, "wave%d" % i, (0, 0.2, 3.45), lambda kk: _stube(kk, arc, [0.045] + [0.062] * (len(arc) - 2) + [0.045], (JADE, JADE_HI, JADE)[i], n=2, sides=14, rough=0.5, emit=0.3))
            S, was = [], None
            for j in range(49):
                u = (j % 48 / 24.0 + i / 3.0) % 1.0
                s = 2.85 - 1.25 * u if u < 0.90 else 0.0      # 안쪽까지 오면 사라지고 바깥에서 다시 나타남
                if was is not None and (was == 0) != (s == 0):
                    S.append((1 + j - 0.02, (was,) * 3))
                S.append((1 + j, (s,) * 3))
                was = s
            _keys(q, "scale", S, "LINEAR", cyc=True)


# ================================================================== 양파
def _onion(k, r=1.0, col=("#b9682a", "#e09a48", "#f2c377")):
    """통통한 양파 (원점 = 바닥, 지름 2r, 높이 약 2.3r)."""
    pr = [(0, 0.03), (0.16, 0.0), (0.30, 0.04), (0.62, 0.20), (0.88, 0.50), (1.0, 0.88), (0.95, 1.24), (0.74, 1.54), (0.44, 1.76), (0.22, 1.94), (0.13, 2.12), (0.16, 2.30), (0, 2.26)]
    Q = _curve(pr, 5)
    ob = _lathe(k, [(max(0.0, a) * r, b * r) for a, b in Q], col[1], sides=72, rough=0.4)
    _paint(ob, lambda x, y, z: _ramp([(0, col[0]), (0.5, col[1]), (1, col[2])], 0.5 + 0.30 * math.sin(9 * math.atan2(y, x) + 0.6 * math.sin(2.2 * z / r)) + 0.14 * math.sin(4 * math.atan2(y, x) + 1) + (0.0 if z < 1.8 * r else -0.35)), rough=0.4)


def _onion_face(k, r, th):
    """썬 면: 굵은 결이 보이는 둥근 조각 (가운데 = 원점, 앞뒤 +-th/2, y 축 방향)."""
    pr, n = [(0, th / 2)], 26
    for j in range(1, n + 1):
        q = j / n
        pr.append((0.95 * r * q, th / 2 + 0.022 * r * math.cos(TAU * 4 * q) * (q < 0.98)))
    pr += [(r, 0.30 * th), (r, -0.30 * th), (0.95 * r, -th / 2), (0, -th / 2)]
    ob = _crisp(_lathe_y(k, pr, WHITE, 72, 0.5), 60)

    def c(x, y, z):
        q = math.hypot(x, z) / r
        return _ramp([(0, "#d9cf8e"), (0.45, "#f4efc9"), (1, "#fffdf0")], 0.5 + 0.5 * math.cos(TAU * 4 * q)) if q < 0.93 else _ramp([(0, "#e8c98f"), (1, "#d89a4c")], (q - 0.93) / 0.07)
    _paint(ob, c, rough=0.45, emit=0.05)


def jj_c_onion(k):
    """도마 위 반쯤 썬 양파와 칼, 매운 연둣빛 김 (48 반복, 폭 6, 높이 5.4)."""
    _bevel(_prism(k, _round_rect(5.9, 3.5, 0.55, 8), 0.42, "#c98f56", "xy", 0.21, rough=0.7), 0.10)
    _pivot(k, "hole", (-2.45, 1.15, 0.40), lambda kk: kk.torus(0.24, 0.07, (0, 0, 0.02), WALNUT_HI, seg=40, ring=12, rough=0.7))
    z = 0.44
    # 남은 반쪽: 화면 왼쪽, 썬 면이 앞·오른쪽을 봄
    R = 1.35

    def half(kk):
        pr = _curve([(0, 0.03), (0.16, 0.0), (0.30, 0.04), (0.62, 0.20), (0.88, 0.50), (1.0, 0.88), (0.95, 1.24), (0.74, 1.54), (0.44, 1.76), (0.22, 1.94), (0.13, 2.12), (0.15, 2.28), (0, 2.25)], 5)
        n, V, Fc = 40, [], []
        for a, b in pr:                                       # 누운 반쪽: 축은 x, 썬 단면은 +x 끝을 자른 원
            for i in range(2 * n):
                t = TAU * i / (2 * n)
                V.append((-(b - 1.0) * R, max(0.0, a) * R * math.cos(t), max(0.0, a) * R * math.sin(t)))
        m = len(pr)
        for j in range(m - 1):
            Fc += [(j * 2 * n + i, j * 2 * n + (i + 1) % (2 * n), (j + 1) * 2 * n + (i + 1) % (2 * n), (j + 1) * 2 * n + i) for i in range(2 * n)]
        V2 = [(-x, y, q) for x, y, q in V]
        keep = [f for f in Fc if all(V2[i][0] > -0.12 for i in f)]
        ob = _mesh(kk, V2, keep, "#e09a48", 0.4)
        _paint(ob, lambda x, y, q: _ramp([(0, "#b9682a"), (0.5, "#e09a48"), (1, "#f2c377")], 0.5 + 0.32 * math.sin(9 * math.atan2(q, y))), rough=0.4)
        _pivot(kk, "cutface", (-0.13, 0, 0), lambda q: _onion_face(q, 0.985 * R, 0.16), rot=(0, 0, 90))
    _pivot(k, "half", (1.05, -0.15, z + 0.98 * R), half, rot=(0, 0, -42))
    for i, (x, y, r, a, t) in enumerate(((-0.95, 0.25, 1.22, 34, 62), (-1.55, 0.45, 1.12, 30, 72), (-2.12, 0.55, 0.96, 26, 80))):    # 비스듬히 누운 조각
        rz = r * math.cos(math.radians(t))
        _pivot(k, "slice", (x, y, z + 0.12 + 0.34 * r * math.sin(math.radians(90 - t)) + rz * 0.62 + 0.03 * i), lambda kk: _onion_face(kk, r, 0.20), rot=(t, 0, 0)).rotation_euler = (math.radians(t), 0, math.radians(a))

    def knife(kk):                                            # 칼날 -z, 손잡이 +x
        B = [(-1.75, 0.10), (-1.45, -0.42), (-0.8, -0.62), (0.95, -0.62), (0.95, 0.42), (-1.2, 0.42)]
        _bevel(_prism(kk, B[::-1], 0.10, "#d5dde6", "xz", 0.0, rough=0.25), 0.03)
        _bevel(_prism(kk, _round_rect(1.75, 0.46, 0.2, 6, 1.75, 0.16), 0.32, WALNUT, "xz", 0.0, rough=0.6), 0.08)
        for x in (1.35, 2.15):
            kk.sphere(1.0, (x, 0.15, 0.16), BRASS, scale=(0.10, 0.06, 0.10), rough=0.3)
    _pivot(k, "knife", (0.0, 0.0, 0.0), knife, scale=0.92).matrix_basis = _mat((0.10, 1.25, z + 0.10), (90, 0, 0), 8, 0.92)
    for i, (x, y, z0, ph) in enumerate(((1.65, 0.0, 3.0, 0.0), (0.75, 0.2, 3.1, 0.40), (-0.35, 0.3, 2.3, 0.72), (-1.35, 0.4, 1.9, 0.20))):
        _wisp(k, "steam%d" % i, x, y, z0, 1.55, 0.20, 0.13, ("#cfe58a", "#e4f0b0")[i % 2], ph)


def _mat(loc, rot, yaw, s=1.0):
    """rot(도)로 눕힌 뒤 z 로 yaw 돌린 자리."""
    from mathutils import Euler, Matrix
    return Matrix.Translation(loc) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4() @ Matrix.Scale(s, 4)


# ================================================================== 숫자 카드
CW, CH = 5.0, 5.6


def _frame(k, O, y, r, col, sides=14):
    """세운 닫힌 테두리 관 (xz 평면, 굵기가 고름)."""
    m, V, Fc = len(O), [], []
    for i in range(m):
        (xa, za), (xb, zb) = O[i - 1], O[(i + 1) % m]
        L = math.hypot(xb - xa, zb - za)
        nx, nz = (zb - za) / L, -(xb - xa) / L
        for s in range(sides):
            a = TAU * s / sides
            V.append((O[i][0] + nx * r * math.cos(a), y + r * math.sin(a), O[i][1] + nz * r * math.cos(a)))
    for i in range(m):
        Fc += [(i * sides + s, i * sides + (s + 1) % sides, (i + 1) % m * sides + (s + 1) % sides, (i + 1) % m * sides + s) for s in range(sides)]
    return _mesh(k, V, Fc, col, 0.7)


def _page(k, txt, back=False):
    """크림색 카드 한 장 (원점 = 위 가운데, 앞면 y 0.08)."""
    _bevel(_plate(k, CW, CH, 0.12, CREAM, 0, 0, -CH / 2 - 0.12, 0.35, 0.8), 0.03)
    O = _round_rect(CW - 0.50, CH - 0.50, 0.28, 6, 0, -CH / 2 - 0.12)
    O = [(a[0] + (b[0] - a[0]) * i / 12, a[1] + (b[1] - a[1]) * i / 12) for a, b in zip(O, O[1:] + O[:1]) for i in range(12 if math.dist(a, b) > 1 else 1)]
    _frame(k, O, 0.05, 0.075, PLUM)
    _text(k, txt, 0, 0.07, -CH / 2 - 0.12, 3.25, PLUM_DK, 0.07, tr=0.02)


def _card(k, base, flip=None):
    """받침이 있는 탁상 달력 모양 카드 (폭 5.6, 높이 6.6)."""
    zt = 6.15
    _bevel(_plate(k, CW + 0.5, CH + 0.45, 0.24, WALNUT, 0, -0.45, zt - CH / 2 - 0.10, 0.4, 0.6), 0.07)
    _bevel(_prism(k, _round_rect(CW + 0.9, 1.9, 0.35, 8), 0.34, WALNUT_DK, "xy", 0.17, rough=0.6), 0.08)
    _pivot(k, "pg", (0, -0.20, zt), lambda kk: _page(kk, base))
    if flip:
        p = _pivot(k, "flip", (0, 0.05, zt), lambda kk: _page(kk, flip))
        A = [(1, 0), (2, 6), (3, 26), (4, 62), (5, 112), (6, 172), (7, 238), (8, 296), (9, 336), (10, 352), (11, 352)]        # 앞으로 들려 위로 넘어가 판 뒤에 걸림
        _keys(p, "rotation_euler", [(f, (a, 0, 0)) for f, a in A], "LINEAR", deg=True)
        _keys(p, "location", [(f, (0, 0.05 - 1.0 * _ease((a - 60) / 150.0), zt + 0.12 * math.sin(math.radians(a / 2)))) for f, a in A], "LINEAR")
    for x in (1.5, -1.5):                                     # 굵은 고리
        _pivot(k, "rg", (x, -0.22, zt), lambda kk: kk.torus(0.36, 0.085, (0, 0, 0), BRASS, seg=48, ring=14, rough=0.3), rot=(0, 90, 0))


def jj_c_48(k):
    """크림색 카드의 큰 숫자가 47 에서 48 로 넘어감 (1 -> 10, 넘어가는 동안 위로 6 솟음. 폭 5.9, 높이 6.6)."""
    _card(k, "48", "47")


def jj_c_47(k):
    """같은 카드, 숫자 47 (움직임 없음)."""
    _card(k, "47")


# ================================================================== 무대 소품
def jj_puds(k):
    """작은 둥근 탁자 위 푸딩 (전체 높이 3, 폭 2.9, 48 반복으로 살짝 탱글)."""
    _crisp(_lathe(k, [(0, 0), (0.80, 0), (0.86, 0.06), (0.82, 0.16), (0.30, 0.30), (0.20, 0.50), (0.20, 1.30), (0.45, 1.52), (0, 1.52)], WALNUT, sides=56, rough=0.6), 40)
    _crisp(_lathe(k, [(0, 1.48), (1.36, 1.48), (1.43, 1.54), (1.43, 1.66), (1.36, 1.72), (0, 1.72)], WALNUT_HI, sides=80, rough=0.6), 40)
    _crisp(_lathe(k, [(0, 1.70), (1.10, 1.70), (1.14, 1.75), (1.10, 1.79), (0, 1.79)], JADE, sides=80, rough=0.9), 40)
    _pivot(k, "p", (0, 0, 1.80), lambda kk: _pud(kk, 0.70))


def jj_onions(k):
    """양파 산더미 (폭 3.2, 깊이 2.4, 높이 2.5)."""
    r = random.Random(4)
    for z, L in ((0.0, [(1.08, 0.25), (0.38, 0.55), (-0.36, 0.52), (-1.08, 0.22), (0.72, -0.50), (0.0, -0.40), (-0.74, -0.50)]), (0.62, [(0.70, 0.12), (-0.02, 0.22), (-0.72, 0.10)]), (1.20, [(0.32, 0.05), (-0.36, 0.02)])):
        for x, y in L:
            s = 0.40 + 0.035 * r.random()
            a, b = r.uniform(-22, 22), r.uniform(-20, 20)
            _pivot(k, "on", (x, y, z + 0.06 + 0.9 * s), lambda kk: _pivot(kk, "o", (0, 0, -0.9 * s), lambda q: _onion(q, s)), rot=(a, b, 0))


def jj_petals(k):
    """천천히 떨어지는 굵은 흰 꽃잎 22장 (48 반복, 폭 12, 깊이 -3 ~ 4, 높이 9.6 -> 0.2)."""
    def petal(kk, i, r):
        s = 0.36 + 0.06 * (i % 3)
        n, V = 20, []
        for sg in (1, -1):
            V.append((0, 0, 0.035 * sg * s))
            for ring in (0.55, 1.0):
                for a in range(n):
                    b = TAU * a / n
                    q = ring * s * (1 - 0.14 * max(0.0, math.cos(b)) ** 10)
                    V.append((1.25 * q * math.cos(b), 0.92 * q * math.sin(b), 0.34 * s * ring ** 2 + (0.13 if ring < 1 else 0.07) * sg * s))
        m = 2 * n + 1
        Fc = []
        for o in (0, m):
            Fc += [(o, o + 1 + a, o + 1 + (a + 1) % n) for a in range(n)] + [(o + 1 + a, o + 1 + n + a, o + 1 + n + (a + 1) % n, o + 1 + (a + 1) % n) for a in range(n)]
        Fc += [(1 + n + a, m + 1 + n + a, m + 1 + n + (a + 1) % n, 1 + n + (a + 1) % n) for a in range(n)]
        _mesh(kk, V, Fc, ("#ffffff", "#fff4e4", "#f3fbf6")[i % 3], 0.85, 0.18)
    _drift(k, 22, 38, petal, lambda r, i: (-5.6 + 11.2 * ((0.3 + i * 0.7548) % 1.0), -3 + 7 * r.random(), r.random(), 0.45 + 0.45 * r.random()),
           lambda q, u: (q[0] + q[3] * math.sin(TAU * (u + q[2])), q[1], 9.6 - 9.4 * u), 1, name="petal")


def jj_stools(k):
    """손님 의자 넷, 한 줄 (폭 9.2, 깊이 1.6, 앉는 면 z 1.35, 가운데 x +-1.3, +-3.9)."""
    for x in (3.9, 1.3, -1.3, -3.9):
        def st(kk):
            for sx in (1, -1):
                for sy in (1, -1):
                    _stube(kk, [(sx * 0.62, sy * 0.52, 0.0), (sx * 0.56, sy * 0.46, 0.55), (sx * 0.50, sy * 0.42, 1.05)], [0.10, 0.115, 0.13], WALNUT, n=6, sides=18, rough=0.6)
            for sy in (1, -1):
                _stube(kk, [(0.58, sy * 0.48, 0.42), (0, sy * 0.48, 0.42), (-0.58, sy * 0.48, 0.42)], 0.065, WALNUT_DK, n=4, sides=14, rough=0.6)
            _bevel(_prism(kk, _round_rect(1.66, 1.42, 0.36, 8), 0.20, WALNUT_HI, "xy", 1.08, rough=0.6), 0.06)
            _bevel(_prism(kk, _round_rect(1.50, 1.26, 0.40, 10), 0.26, JADE_DK, "xy", 1.24, rough=0.95), 0.10)
        _pivot(k, "st", (x, 0, 0), st)


# ================================================================== 손 소품
def jj_hpud(k):
    """푸딩 접시 (손 소품, 지름 1.5, 높이 0.9, 원점 = 바닥, 손 위에 얹힘)."""
    _pud(k, 0.52, wob=False)


def jj_hbook(k):
    """펼친 가죽 공책 (손 소품, 폭 1.9, 깊이 1.3, 책장이 위를 봄, 원점 = 책등 아래)."""
    for s in (1, -1):
        def side(kk):
            _bevel(_prism(kk, _round_rect(0.98, 1.34, 0.10, 5, 0.50, 0), 0.08, "#8a5a34", "xy", 0.04, rough=0.8), 0.025)
            V, Fc, n = [], [], 14                              # 살짝 부푼 책장
            for j in range(n + 1):
                u = j / n
                h = 0.12 + 0.13 * math.sin(math.pi * min(1.0, 0.16 + 0.84 * u)) ** 0.8
                for y in (-0.60, 0.60):
                    V += [(0.055 + 0.865 * u, y, 0.055), (0.055 + 0.865 * u, y, h)]
            for j in range(n):
                a, b = 4 * j, 4 * j + 4
                Fc += [(a + 1, a + 3, b + 3, b + 1), (a, b, b + 2, a + 2), (a, a + 1, b + 1, b), (a + 2, b + 2, b + 3, a + 3)]
            Fc += [(0, 2, 3, 1), (4 * n, 4 * n + 1, 4 * n + 3, 4 * n + 2)]
            _crisp(_mesh(kk, V, Fc, CREAM, 0.9), 40)
            for i, y in enumerate((-0.34, 0.0, 0.34)):         # 굵은 글줄
                L = 0.52 if i < 2 else 0.34
                _stube(kk, [(0.22 + L * q, s * y, 0.13 + 0.13 * math.sin(math.pi * min(1.0, 0.16 + 0.84 * (0.22 + L * q - 0.02) / 0.90)) ** 0.8) for q in (0, 0.33, 0.66, 1)], 0.036, "#6f6a9a", n=4, sides=10, rough=0.8)
        _pivot(k, "sd", (0, 0, 0), side, rot=(0, -9, 0 if s > 0 else 180))
    _stube(k, [(0, -0.64, 0.05), (0, 0, 0.05), (0, 0.64, 0.05)], 0.085, "#6d4426", n=4, sides=16, rough=0.8)
    _stube(k, [(-0.05, 0.40, 0.20), (-0.05, 0.70, 0.17), (-0.07, 0.86, -0.05)], 0.05, JADE, n=6, sides=12, rough=0.8)


def _flower(k, r):
    """흰 꽃 한 송이 머리 (원점 = 꽃 가운데, 앞 +y)."""
    for ring, (m, R, ry, c, y) in enumerate(((6, 1.0, 0.0, "#ffffff", 0.0), (5, 0.62, 36.0, "#fff3e2", 0.20))):
        for i in range(m):
            a = 360 * i / m + ry
            d = _pivot(k, "pt", (0, y * r, 0), lambda kk: _pivot(kk, "q", (0, 0.10 * r, 0.52 * R * r), lambda q: _polar(q, lambda dx, dy, dz: 1 / math.sqrt((dx / (0.42 * R * r)) ** 2 + (dy / (0.13 * r)) ** 2 + (dz / (0.52 * R * r)) ** 2), c, (0, 0, 0), 32, 16, rough=0.8, emit=0.08), rot=(-20, 0, 0)), rot=(0, a, 0))
    k.sphere(1.0, (0, 0.34 * r, 0), "#f4c64e", scale=(0.21 * r, 0.16 * r, 0.21 * r), rough=0.7)


def jj_hflower(k):
    """흰 꽃 한 송이 (손 소품, 길이 1.9, 원점 = 줄기 아래 끝, 꽃은 위에서 앞 +y 를 봄)."""
    _stube(k, [(0, 0, 0), (0.02, 0, 0.6), (-0.03, -0.02, 1.1), (0, 0.0, 1.52)], 0.055, "#4f8f52", n=8, sides=14, rough=0.7)
    for s, z in ((1, 0.92), (-1, 0.72)):
        _pivot(k, "lf", (s * 0.03, 0, z), lambda kk: kk.sphere(1.0, (0, 0, 0.24), LEAF, scale=(0.12, 0.045, 0.27), rough=0.7), rot=(0, 48 * s, 0))
    k.sphere(1.0, (0, 0.01, 1.52), "#4f8f52", scale=(0.12, 0.12, 0.11), rough=0.7)
    _pivot(k, "fl", (0, 0.09, 1.56), lambda kk: _flower(kk, 0.46), rot=(14, 0, 0))


def jj_hladle(k):
    """국자 (손 소품, 길이 2.5, 원점 = 손잡이 끝, 머리가 위, 오목한 쪽이 앞 +y)."""
    _stube(k, [(0, 0, 0.0), (0, 0, 0.5), (0, 0, 0.95)], [0.10, 0.115, 0.095], WALNUT, n=6, sides=18, rough=0.6)
    _stube(k, [(0, 0, 0.85), (0, -0.01, 1.35), (0, -0.12, 1.72), (0, -0.20, 1.98)], [0.062, 0.058, 0.066, 0.085], "#b8c0cb", n=8, sides=16, rough=0.3)
    R = 0.40
    A = [math.pi / 2 * j / 12 for j in range(13)]
    pr = [(0, -R)] + [(R * math.sin(a), -R * math.cos(a)) for a in A[1:]] + [(0.97 * R, 0.05), (0.86 * R, 0.03)] + [(0.86 * R * math.sin(a), -0.86 * R * math.cos(a)) for a in A[-2:0:-1]] + [(0, -0.86 * R)]
    _pivot(k, "cup", (0, 0.12, 2.18), lambda kk: _crisp(_lathe(kk, pr, "#c9d0d9", sides=56, rough=0.28), 45), rot=(-72, 0, 0))


def jj_hkerchief(k):
    """손수건 (손 소품, 폭 1.1, 길이 1.35, 위를 쥐고 아래로 늘어짐, 원점 = 쥐는 자리)."""
    n, m, V, Fc = 96, 20, [], []

    def rr(t, u):
        return (0.10 + 0.44 * _ease(u * 1.05) ** 0.9) * (1 + 0.26 * u * math.cos(4 * t) + 0.10 * u * math.cos(7 * t + 1))

    def zz(t, u):
        return 0.10 - 1.25 * u * (1 + 0.10 * math.cos(4 * t + 0.4) * u)
    for j in range(m + 1):
        u = j / m
        V += [(rr(TAU * i / n, u) * math.cos(TAU * i / n), 0.62 * rr(TAU * i / n, u) * math.sin(TAU * i / n), zz(TAU * i / n, u)) for i in range(n)]
    V += [(0, 0, 0.18), (0, 0, -0.75)]
    for j in range(m):
        Fc += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    Fc += [((i + 1) % n, i, (m + 1) * n) for i in range(n)] + [(m * n + i, m * n + (i + 1) % n, (m + 1) * n + 1) for i in range(n)]
    _crisp(_mesh(k, V, Fc, WHITE, 0.95, 0.05), 70)
    F._loop(k, [(rr(TAU * i / n, 1) * math.cos(TAU * i / n), 0.62 * rr(TAU * i / n, 1) * math.sin(TAU * i / n), zz(TAU * i / n, 1)) for i in range(n)], 0.05, JADE, sides=12)
    for i, (x, a) in enumerate(((0.17, 24), (-0.14, -20), (0.0, 0))):                                       # 손 위로 나온 귀퉁이
        _pivot(k, "tip", (x, -0.03 * i, 0.14), lambda kk: _polar(kk, lambda dx, dy, dz: 1 / (abs(dx / 0.16) ** 1.5 + abs(dy / 0.08) ** 1.5 + abs(dz / 0.30) ** 1.5) ** (1 / 1.5), WHITE, (0, 0, 0.10), 32, 16, rough=0.95, emit=0.05), rot=(0, a, 0))


def jj_honion(k):
    """양파 (손 소품, 지름 0.9, 높이 1.0, 원점 = 바닥, 손 위에 얹힘)."""
    _onion(k, 0.45)


# ------------------------------------------------------------------ 목록
NAMES = ("jj_c_heart jj_c_stop jj_c_beat jj_c_tear jj_c_pud jj_c_pud1 jj_c_pud0 jj_c_label jj_c_shoeL jj_c_shoeR jj_c_shoes jj_c_ear jj_c_onion jj_c_48 jj_c_47 "
         "jj_puds jj_onions jj_petals jj_stools jj_hpud jj_hbook jj_hflower jj_hladle jj_hkerchief jj_honion").split()
_NS_PART = ("steam", "wave", "ring", "petal", "bit")          # 김·물결·꽃잎은 그림자를 안 만듦


def _build(name):
    fn = G._clean(globals()[name])

    def b(k):
        fn(k)
        for o in k.root.children_recursive:
            q, ns = o, False
            while q is not None and not ns:
                ns = q.name.startswith(_NS_PART)
                q = q.parent
            if ns:
                o.visible_shadow = False
    b.__doc__ = fn.__doc__
    return b


BUILDERS = {n: _build(n) for n in NAMES}

_R90 = (-90.0, 0.0, 0.0)
SIZES = {
    "jj_c_heart": dict(size=(4.5, 3.1, 6.2)), "jj_c_stop": dict(size=(4.5, 3.1, 6.2)), "jj_c_beat": dict(size=(4.8, 3.1, 6.4)),
    "jj_c_tear": dict(size=(5.8, 4.6, 7.2)), "jj_c_pud": dict(size=(5.8, 5.8, 3.3)), "jj_c_pud1": dict(size=(5.8, 5.8, 3.3)), "jj_c_pud0": dict(size=(5.8, 5.8, 1.0)),
    "jj_c_label": dict(size=(5.9, 0.5, 6.5)), "jj_c_shoeL": dict(size=(5.4, 5.0, 7.0)), "jj_c_shoeR": dict(size=(5.4, 5.0, 7.0)), "jj_c_shoes": dict(size=(5.4, 5.0, 7.0)),
    "jj_c_ear": dict(size=(6.0, 3.6, 5.6)), "jj_c_onion": dict(size=(6.0, 3.6, 5.4)), "jj_c_48": dict(size=(5.9, 1.9, 6.6)), "jj_c_47": dict(size=(5.9, 1.9, 6.6)),
    "jj_puds": dict(size=(2.9, 2.9, 3.0)), "jj_onions": dict(size=(3.2, 2.4, 2.4)), "jj_petals": dict(size=(12.0, 7.0, 9.8)), "jj_stools": dict(size=(9.4, 1.5, 1.4)),
    "jj_hpud": dict(size=(1.56, 1.56, 0.9), hand=True, grip=(0.0, 0.50, -0.95), hold_rot=_R90),
    "jj_hbook": dict(size=(2.0, 1.4, 0.45), hand=True, grip=(0.0, 0.50, -0.95), hold_rot=_R90),
    "jj_hflower": dict(size=(0.95, 0.4, 2.05), hand=True, grip=(0.0, -0.40, -1.08), hold_rot=_R90),
    "jj_hladle": dict(size=(0.82, 0.7, 2.6), hand=True, grip=(0.0, -0.40, -1.15), hold_rot=_R90),
    "jj_hkerchief": dict(size=(1.2, 0.8, 1.7), hand=True, grip=(0.0, 0.10, -1.05), hold_rot=_R90),
    "jj_honion": dict(size=(0.92, 0.92, 1.05), hand=True, grip=(0.0, 0.50, -0.95), hold_rot=_R90),
}

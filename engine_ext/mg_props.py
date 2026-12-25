# -*- coding: utf-8 -*-
"""32편 "1분 뒤가 보이는 안경" 소품: 안경, 공, 급식, 시험지. 전부 직접 모델링 (2026-12, 상업용 OK).
완전 오리지널: 실제 게임·애니·영화·상표의 디자인을 닮지 않은 창작 소품. 글씨 없음 (숫자 모양도 직접 만듦, 글꼴 안 씀).

kw_props.py 와 같은 방식: kingdom_props 끝에서 BUILDERS / SIZES 에 합쳐 proplib 에서 쓴다 (mg_props_install.py).
바닥 z = 0, 앞 = +y (카메라 쪽), 캐릭터 키 약 5. 앞에서 보면 +x 가 화면 왼쪽.
키프레임은 장면 첫 프레임 = 1 기준. 늦추려면 props 의 delay 또는 shift_keys(root, n).

반짝임(z-fighting) 방지: 겹치는 부품은 0.04 이상 띄우거나 둥근 면으로 만든다. 가는 선·촘촘한 무늬·반투명 재질 없음. 사라짐은 크기 0.
"""
import math
import random

import dr_props as D
import game_props as G
import gp_props as P
import tw_props as T
import yg_props as Y

_tube, _plate, _prism, _round_rect, _lathe, _mesh = G._tube, G._plate, G._prism, G._round_rect, G._lathe, G._mesh
_keys, _pivot = T._keys, T._pivot
_cyc, _sin, _ease, _spark_shape = D._cyc, D._sin, P._ease, P._spark_shape
_curve, _stube, _ring, _blob, _crisp, _bevel, _ramp, _paint, _polar, _steam = Y._curve, Y._stube, Y._ring, Y._blob, Y._crisp, Y._bevel, Y._ramp, Y._paint, Y._polar, Y._steam
shift_keys = T.shift_keys
TAU = 2 * math.pi

# ------------------------------------------------------------------ 색
WHITE, CREAM, CREAM_DK = "#ffffff", "#f3e9d6", "#dccbab"
AMBER, AMBER_HI, AMBER_DK = "#d98a2b", "#f0b257", "#a8611a"
GLASS, GLASS_DK, SHINE = "#cfe6e8", "#587f8b", "#fbffff"
ORANGE, ORANGE_DK = "#e8663c", "#c24c28"
GOLD, GOLD_HI = "#f6c445", "#ffe08a"
RED = "#d3302f"
STEEL, STEEL_DK = "#c3cbd2", "#929ca6"


# ================================================================== 숫자 (직접 만든 둥근 숫자)
def _arc(cx, cz, rx, rz, a0, a1, n=20):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cz + rz * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


# 획의 가운데 선 (높이 1, 오른쪽이 +). 값 = (너비, [획])
_DIGIT = {
    "0": (0.67, [_arc(0, 0.5, 0.215, 0.382, 0, 360, 40)]),
    "1": (0.44, [[(-0.10, 0.72), (0.05, 0.875), (0.05, 0.125)]]),
    "2": (0.64, [_arc(0, 0.675, 0.195, 0.20, 165, -30, 20) + [(-0.19, 0.125), (0.20, 0.125)]]),
    "3": (0.64, [_arc(-0.01, 0.69, 0.185, 0.185, 150, -80, 20), _arc(-0.01, 0.325, 0.205, 0.20, 80, -150, 20)]),
    "5": (0.64, [[(0.17, 0.875), (-0.15, 0.875), (-0.175, 0.54)], [(-0.175, 0.54)] + _arc(-0.01, 0.355, 0.205, 0.23, 125, -145, 24)]),
    "8": (0.66, [_arc(0, 0.69, 0.175, 0.19, 0, 360, 32), _arc(0, 0.315, 0.215, 0.197, 0, 360, 36)]),
    "9": (0.66, [_arc(0, 0.64, 0.20, 0.235, 0, 360, 36), _curve([(0.20, 0.64), (0.195, 0.44), (0.12, 0.235), (-0.05, 0.125)], 6)]),
}
_STROKE = 0.118                                               # 획 굵기의 반 (높이 1 기준)


def _digit(k, ch, H, col, emit, dep=0.8):
    """도톰하고 둥근 숫자 한 자 (원점 = 아래 가운데, 앞에서 볼 때 바로 읽힘: 화면 오른쪽 = -x)."""
    r = _STROKE
    B = []
    for st in _DIGIT[ch][1]:
        for (x0, z0), (x1, z1) in zip(st, st[1:]):
            n = max(1, int(math.hypot(x1 - x0, z1 - z0) / 0.02))
            B += [(-(x0 + (x1 - x0) * i / n), 0.0, z0 + (z1 - z0) * i / n) for i in range(n)]
        B.append((-st[-1][0], 0.0, st[-1][1]))
    return _blob(k, [(x * H, 0, z * H, r * H, dep * r * H, r * H) for x, _, z in B], col, voxel=0.02 * H, smooth=9, rough=0.42, emit=emit)


def _number(k, txt, H, col, emit, cx=0.0, y=0.0, z=0.0, gap=0.03, squash=1.0):
    """숫자 여러 자를 가운데 맞춤으로 늘어놓음."""
    W = [_DIGIT[c][0] * H for c in txt]
    tot = sum(W) + gap * H * (len(txt) - 1)
    x = tot / 2                                               # 화면 왼쪽(+x)부터
    for c, w in zip(txt, W):
        _pivot(k, "d" + c, (cx + (x - w / 2) * squash, y, z), lambda kk, c=c: _digit(kk, c, H, col, emit)).scale = (squash, 1, 1)
        x -= w + gap * H
    return tot * squash


# ================================================================== 안경 (폭 6 기준으로 만들고 줄여 씀)
R_, TB, CX = 1.28, 0.21, 1.52                                 # 테 반지름, 테 굵기, 알 가운데 x
CZ = R_ + TB                                                  # 알 가운데 높이 (원점 = 테 아래)


def _amber(ob, s=1.0):
    """꿀빛 호박색: 부드럽게 번지는 짙고 옅은 결."""
    return _paint(ob, lambda x, y, z: _ramp([(0.0, AMBER_DK), (0.45, AMBER), (1.0, AMBER_HI)], 0.52 + 0.42 * Y._noise(1.1 * x / s, 0.9 * y / s, 1.0 * z / s)), rough=0.28)


def _shines(k, r, y):
    """유리의 밝은 줄 두 개 (비스듬한 둥근 막대, 앞면이 유리보다 0.15 앞: 폭 1.3 으로 줄여도 0.03 넘게 뜸)."""
    for x, w, h in ((0.30, 0.20, 1.05), (-0.04, 0.115, 0.82)):
        _pivot(k, "shine", (x * r, y + 0.11, 0.10 * r), lambda kk: _bevel(_plate(kk, w * r, h * r, 0.22, SHINE, 0, 0, 0, 0.5 * w * r - 0.011, 0.25, 0.12), 0.04), rot=(0, 38, 0))


def _lens(k, r, shine=True):
    """안경알 (원점 = 가운데, 불투명한 옅은 색, 앞면 y = 0.06)."""
    _crisp(_pivot(k, "lens", (0, 0, 0), lambda kk: _lathe(kk, [(0, -0.06), (r, -0.06), (r, 0.06), (0, 0.06)], GLASS, sides=72, rough=0.12), rot=(-90, 0, 0)).children[0], 50)
    if shine:
        _shines(k, r, 0.0)
        _pivot(k, "back", (0, 0, 0), lambda kk: _shines(kk, r, 0.0), rot=(0, 0, 180))


HIT = (0.30, 0.18)                                            # 금이 모이는 자리 (알 반지름 기준)
_CUT = (12, 62, 128, 176, 226, 272, 318)                       # 금이 뻗는 각도


def _shard_polys(r, gap):
    """알을 금 따라 나눈 조각들 (x, z). gap = 금의 폭."""
    out = []
    for i, a in enumerate(_CUT):
        b = _CUT[(i + 1) % len(_CUT)] + (360 if i == len(_CUT) - 1 else 0)
        P_ = [(HIT[0] * r, HIT[1] * r)]
        for j in range(15):
            c = math.radians(a + (b - a) * j / 14)
            P_.append((r * math.cos(c), r * math.sin(c)))
        # 변마다 gap / 2 안으로
        n = len(P_)
        Q = []
        for j in range(n):
            p0, p1, p2 = P_[j - 1], P_[j], P_[(j + 1) % n]

            def nrm(u, v):
                L = math.hypot(v[0] - u[0], v[1] - u[1])
                return (-(v[1] - u[1]) / L, (v[0] - u[0]) / L)
            n1, n2 = nrm(p0, p1), nrm(p1, p2)
            m = (n1[0] + n2[0], n1[1] + n2[1])
            d = max(0.35, 1 + n1[0] * n2[0] + n1[1] * n2[1])
            Q.append((p1[0] + 0.5 * gap * m[0] / d, p1[1] + 0.5 * gap * m[1] / d))
        out.append(Q)
    return out


GONE = 2                                                      # 빠져나간 조각 번호


def _lens_cracked(k, r, gap=0.11):
    """금이 가고 조각 하나가 빠진 알 (원점 = 가운데). 조각은 도톰하고 틈은 짙은 청회색."""
    _crisp(_pivot(k, "bk", (0, -0.10, 0), lambda kk: _lathe(kk, [(0, -0.05), (r, -0.05), (r, 0.03), (0, 0.03)], GLASS_DK, sides=72, rough=0.5), rot=(-90, 0, 0)).children[0], 50)   # 앞면 y -0.07
    for i, Q in enumerate(_shard_polys(r - 0.02, gap)):
        if i == GONE:
            continue
        t = 0.10 + 0.035 * (i % 3)
        _bevel(_prism(k, [(-x, z) for x, z in Q][::-1], t, (GLASS, "#dff0f1", "#bfdbde")[i % 3], "xz", 0.04, rough=0.15), 0.015)


def _temple(k, s):
    """안경다리 한쪽 (경첩에서 뒤(-y)로, 끝은 아래로 휘어 바닥에 닿음)."""
    x, z = s * (CX + R_ + 0.05), CZ + 0.42
    _bevel(k.box((0.34, 0.46, 0.46), (s * (CX + R_ + 0.02), -0.16, z), AMBER_DK, rough=0.3, bevel=0.0), 0.08)
    ob = _stube(k, [(x, -0.2, z), (x + 0.04 * s, -1.6, z + 0.02), (x + 0.02 * s, -3.0, z - 0.02), (x - 0.03 * s, -3.9, z - 0.35), (x - 0.10 * s, -4.55, 0.60), (x - 0.12 * s, -4.75, 0.17)], [0.15, 0.13, 0.135, 0.15, 0.17, 0.15], AMBER, n=10, sides=20, rough=0.28)
    _amber(ob)


def _glasses(k, crack=False, glow=False, name="frame"):
    """안경 한 벌 (폭 6.0, 높이 3, 원점 = 테 아래 가운데, 앞 +y). crack: 화면 왼쪽(+x) 알에 금."""
    for s in (1, -1):
        def eye(kk, s=s):
            _amber(kk.torus(R_, TB, (0, 0, 0), AMBER, rot=(90, 0, 0), seg=96, ring=24, rough=0.28))
            (_lens_cracked if crack and s == 1 else _lens)(kk, R_ - 0.12)
        _pivot(k, "eye", (s * CX, 0, CZ), eye)
        _temple(k, s)
    _amber(_stube(k, [(0.36, 0.0, CZ + 0.38), (0.18, 0.06, CZ + 0.60), (0.0, 0.08, CZ + 0.67), (-0.18, 0.06, CZ + 0.60), (-0.36, 0.0, CZ + 0.38)], [0.15, 0.17, 0.175, 0.17, 0.15], AMBER, n=8, sides=20, rough=0.28))
    for s in (1, -1):                                         # 코받침
        _pivot(k, "pad", (s * 0.30, -0.24, CZ - 0.42), lambda kk: kk.sphere(1.0, (0, 0, 0), AMBER_HI, scale=(0.10, 0.17, 0.25), rough=0.3), rot=(0, 18 * s, 0))


def mg_glass(k):
    """안경 (손에 들거나 상자에 놓는 실제 크기, 폭 1.3, 원점 = 테 아래 가운데, 앞 +y, 다리는 뒤로 1.0)."""
    _pivot(k, "g", (0, 0, 0), _glasses, scale=1.3 / 6.02)


def mg_glass_big(k):
    """안경 클로즈업 (폭 6, 높이 3, 원점 = 테 아래 가운데, 48 반복: 20 프레임쯤 반짝 한 번)."""
    _glasses(k)
    for x, z, R, f0 in ((-CX - 0.86, CZ + 1.02, 0.72, 14), (CX + 0.62, CZ + 1.12, 0.46, 18)):
        p = _pivot(k, "spark_", (x, 0.55, z), lambda kk: _spark_shape(kk, R, "#fffbe8", 1.2, th=0.16))
        S = [(1, 0.0), (f0, 0.0), (f0 + 2, 0.45), (f0 + 4, 0.95), (f0 + 5, 1.0), (f0 + 7, 0.85), (f0 + 10, 0.35), (f0 + 12, 0.0), (49, 0.0)]
        _keys(p, "scale", [(f, (v,) * 3) for f, v in S], "LINEAR", cyc=True)
        _keys(p, "rotation_euler", [(1, (0, -14, 0)), (f0, (0, -14, 0)), (f0 + 12, (0, 26, 0)), (f0 + 13, (0, -14, 0)), (49, (0, -14, 0))], "LINEAR", cyc=True, deg=True)


GS = 2.0 / 6.02                                               # 폭 2
REST = (0.0, 0.0, 14.0)                                       # 놓인 방향 (앞으로 조금 틀어짐)
CHIPS = ((0.62, 0.92, 0.0, 20), (1.05, 0.60, 0.0, 75), (0.25, 1.15, 0.0, 130))              # 바닥에 떨어진 조각 (x, y, z, 돌기)


def _chip(k, i):
    O = [[(-0.17, -0.10), (0.16, -0.12), (0.03, 0.17)], [(-0.12, -0.10), (0.11, -0.07), (0.06, 0.10), (-0.07, 0.09)], [(-0.10, -0.08), (0.12, 0.0), (-0.06, 0.10)]][i]
    _bevel(_prism(k, O, 0.07, "#dff0f1", "xy", 0.0, rough=0.15), 0.015)


def mg_glass_broken(k):
    """바닥에 놓인 깨진 안경 (폭 2, 화면 왼쪽 알에 금, 오른쪽 알은 멀쩡, 앞 바닥에 유리 조각 셋, 원점 = 바닥)."""
    _pivot(k, "g", (0, 0, 0), lambda kk: _glasses(kk, True), rot=REST, scale=GS)
    for i, (x, y, z, a) in enumerate(CHIPS):
        _pivot(k, "chip", (x, y, 0.05), lambda kk, i=i: _chip(kk, i), rot=(0, 0, a))


def mg_glass_fall(k):
    """안경이 바닥에 떨어져 튕기고 화면 왼쪽 알이 깨짐 (1 -> 14, 5 에 바닥에 부딪힘, 끝 모습 = mg_glass_broken, 원점 = 바닥)."""
    H = {}

    def body(kk):
        H["a"] = _pivot(kk, "whole", (0, 0, 0), lambda q: _glasses(q, False))
        H["b"] = _pivot(kk, "crack", (0, 0, 0), lambda q: _glasses(q, True))
    c = CZ * GS                                               # 알 가운데를 축으로 돎
    g = _pivot(k, "g", (0, 0, 0), lambda kk: _pivot(kk, "in", (0, 0, -c), body, scale=GS))
    _keys(H["a"], "scale", [(1, (1,) * 3), (5, (0,) * 3)], "CONSTANT")
    _keys(H["b"], "scale", [(1, (0,) * 3), (5, (1,) * 3)], "CONSTANT")
    import bpy
    import numpy as np
    from mathutils import Euler, Matrix
    bpy.context.view_layer.update()
    inv = g.matrix_world.inverted()
    base = H["a"].parent.matrix_world                         # 크기 0 인 짝은 빼고 온전한 쪽으로 바닥 높이를 잼
    Q = np.array([tuple((inv @ base) @ (H["a"].matrix_world.inverted() @ (o.matrix_world @ v.co))) for o in H["a"].children_recursive if o.type == "MESH" for v in o.data.vertices])
    #    프레임, 기울기 x, y, z, 자리 x, y, 바닥에서 뜬 높이
    K = [(1, 150, 40, -60, 0.5, -0.5, 3.6), (2, 128, 36, -50, 0.42, -0.42, 3.15), (3, 100, 31, -40, 0.33, -0.33, 2.3), (4, 70, 27, -30, 0.24, -0.24, 1.15), (5, 38, 24, -20, 0.16, -0.17, 0.0), (6, 22, 10, -13, 0.12, -0.12, 0.50), (7, 6, -6, -6, 0.08, -0.08, 0.72),
         (8, -6, -14, 0, 0.05, -0.05, 0.60), (9, -10, -12, 6, 0.03, -0.03, 0.22), (10, -7, -6, 10, 0.01, -0.01, 0.0), (11, 5, 4, 12.5, 0.0, 0.0, 0.13), (12, 3, 3, 14, 0, 0, 0.05), (13, 0, 0, 14, 0, 0, 0.0), (14, 0, 0, 14, 0, 0, 0.0)]
    L, S = [], []
    for f, a, b, d, x, y, h in K:
        M = np.array(Euler((math.radians(a), math.radians(b), math.radians(d))).to_matrix())
        low = float((Q @ M.T)[:, 2].min())
        L.append((f, (x, y, h - low)))
        S.append((f, (a, b, d)))
    off = c - (L[-1][1][2])                                   # 끝 높이를 mg_glass_broken 과 똑같이
    L = [(f, (x, y, z + off)) for f, (x, y, z) in L]
    _keys(g, "location", L, "LINEAR")
    _keys(g, "rotation_euler", S, "LINEAR", deg=True)
    for i, (x, y, z, a) in enumerate(CHIPS):
        p = _pivot(k, "chip", (0, 0, 0), lambda kk, i=i: _chip(kk, i))
        n = 6 + i                                             # 5 에 튀어 11 ~ 13 에 멈춤
        A, B_, C = [], [], []
        for f in range(1, 15):
            t = min(1.0, max(0.0, (f - 5) / n))
            A.append((f, (0.42 + (x - 0.42) * t, 0.1 + (y - 0.1) * t, 0.05 + 0.35 * (1 - t) + 4 * (0.75 - 0.15 * i) * t * (1 - t))))
            B_.append((f, ((1 - t) * 420, (1 - t) * 150, a - (1 - t) * 90)))
            C.append((f, (1.0 if f >= 5 else 0.0,) * 3))
        _keys(p, "location", A, "LINEAR")
        _keys(p, "rotation_euler", B_, "LINEAR", deg=True)
        _keys(p, "scale", C, "CONSTANT")


def mg_glass_broken_h(k):
    """깨진 안경 (손 소품, 폭 1.3, 화면 왼쪽 알에 금)."""
    _pivot(k, "g", (0, 0, 0), lambda kk: _glasses(kk, True), scale=1.3 / 6.02)


def mg_lens(k):
    """동그란 안경알 하나 (손 소품, 지름 0.62 = 깨진 안경의 알 하나 크기, 얇은 호박색 테, 원점 = 아래 끝, 앞 +y)."""
    def b(kk):
        _amber(kk.torus(1.16, 0.115, (0, 0, 0), AMBER, rot=(90, 0, 0), seg=72, ring=18, rough=0.28))
        _lens(kk, 1.12)
    _pivot(k, "l", (0, 0, 0.31), b, scale=0.31 / 1.275)


# ================================================================== 공
def _panel_ball(k, R, N=30):
    """흰색과 주홍의 큰 조각 공: 여섯 면마다 조각 셋, 사이는 얕고 둥근 골 (원점 = 가운데)."""
    AX = (((1, 0, 0), (0, 1, 0), (0, 0, 1)), ((-1, 0, 0), (0, 0, 1), (0, 1, 0)), ((0, 1, 0), (0, 0, 1), (1, 0, 0)), ((0, -1, 0), (1, 0, 0), (0, 0, 1)), ((0, 0, 1), (1, 0, 0), (0, 1, 0)), ((0, 0, -1), (0, 1, 0), (1, 0, 0)))
    E = [-1.0, -1 / 3, 1 / 3, 1.0]                            # 조각 경계 (각도 기준)
    M = 3 * N // 3
    V, F, mt = [], [], []
    for fi, (n, u, v) in enumerate(AX):
        o = len(V)
        for j in range(N + 1):
            for i in range(M + 1):
                a, b = -1 + 2 * i / M, -1 + 2 * j / N
                ta, tb = math.tan(a * math.pi / 4), math.tan(b * math.pi / 4)
                d = [n[c] + ta * u[c] + tb * v[c] for c in range(3)]
                L = math.sqrt(sum(c * c for c in d))
                g = min([1 - abs(b)] + [abs(a - e) for e in E])                               # 가까운 골까지 거리
                q = R * (1 - 0.035 * (1 - _ease(g / 0.10)))
                V.append(tuple(q * c / L for c in d))
        for j in range(N):
            for i in range(M):
                F.append((o + j * (M + 1) + i, o + j * (M + 1) + i + 1, o + (j + 1) * (M + 1) + i + 1, o + (j + 1) * (M + 1) + i))
                mt.append(1 if (3 * i // M) == 1 else 0)
    ob = _mesh(k, V, F, "#fbf7ee", 0.5, mats=mt, extra=((ORANGE, 0.5, 0.0),))
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4 * R)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


def _spin(p, P0, axis=0, turn=360.0, base=(0, 0, 0)):
    """P0 프레임에 한 바퀴, 이음매 없이 끝없이 같은 빠르기로 돎."""
    S = []
    for j in range(13):
        e = list(base)
        e[axis] += turn * j / 12
        S.append((1 + P0 * j / 12, tuple(e)))
    _keys(p, "rotation_euler", S, "LINEAR", deg=True)
    for fc in T._fcurves(p):
        fc.extrapolation = "LINEAR"
        for md in list(fc.modifiers):
            fc.modifiers.remove(md)


def mg_ball(k):
    """흰색과 주홍 큰 조각 공 (지름 1.3, 원점 = 가운데, 24 반복으로 앞(+y)으로 구름)."""
    _spin(_pivot(k, "ball", (0, 0, 0), lambda kk: _pivot(kk, "b", (0, 0, 0), lambda q: _panel_ball(q, 0.65), rot=(0, 22, 14))), 24, 0, -360)


def mg_ball_big(k):
    """화면으로 날아오는 큰 공 (지름 5, 원점 = 가운데, 24 반복으로 구름)."""
    _spin(_pivot(k, "ball", (0, 0, 0), lambda kk: _pivot(kk, "b", (0, 0, 0), lambda q: _panel_ball(q, 2.5, 60), rot=(0, 22, 14))), 24, 0, -360)


# ================================================================== 급식
def _leg(k, s=1.0, fine=False):
    """윤기 나는 닭다리 (z 방향, 뼈 끝이 아래, 원점 = 뼈 끝, 길이 2.4 s, 가장 굵은 폭 1.24 s)."""
    n, m = (112, 90) if fine else (56, 46)
    C = _curve([(0.17, 0.62), (0.215, 0.72), (0.23, 0.86), (0.30, 1.05), (0.46, 1.30), (0.60, 1.58), (0.62, 1.84), (0.52, 2.10), (0.32, 2.30), (0.10, 2.39), (0.0, 2.40)], 10)
    V = []
    for j in range(m + 1):
        t = (len(C) - 1) * j / m
        i0 = min(len(C) - 2, int(t))
        r, z = (C[i0][c] + (C[i0 + 1][c] - C[i0][c]) * (t - i0) for c in (0, 1))
        w = _ease((z - 0.75) / 0.6)
        for i in range(n):
            a = TAU * i / n
            q = max(0.004, r) * (1 + w * (0.045 * Y._noise(2.6 * math.cos(a), 2.6 * math.sin(a), 3.2 * z) + 0.05 * math.cos(a)))
            V.append((s * (q * math.cos(a) + 0.05 * w * math.sin(1.6 * z)), s * 0.92 * q * math.sin(a), s * z))
    F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m) for i in range(n)]
    F += [tuple(range(n)), tuple(m * n + i for i in range(n))]
    ob = _mesh(k, V, F, "#b9601f", 0.25)
    _paint(ob, lambda x, y, z: _ramp([(0.0, "#8f4212"), (0.45, "#bd6420"), (0.8, "#dd8a34"), (1.0, "#eda850")], 0.50 + 0.34 * Y._noise(2.3 * x / s, 2.0 * y / s, 1.9 * z / s) - 0.45 * (1 - _ease((z / s - 0.66) / 0.4))), rough=0.24)
    bone = _curve([(0.0, 0.055), (0.10, 0.05), (0.13, 0.12), (0.12, 0.22), (0.105, 0.36), (0.11, 0.70)], 6)
    _lathe(k, [(max(0.0, r) * s if i else 0.0, z * s) for i, (r, z) in enumerate(bone)] + [(0.0, 0.70 * s)], "#fff3dc", sides=32, rough=0.5)
    for sx in (1, -1):
        k.sphere(1.0, (sx * 0.095 * s, 0, 0.10 * s), "#fff3dc", scale=(0.125 * s, 0.12 * s, 0.10 * s), rough=0.5)


def mg_leg_h(k):
    """윤기 나는 닭다리 (손 소품, 길이 1.9, 뼈를 쥠, 원점 = 뼈 끝)."""
    _leg(k, 0.8)


def mg_leg_big(k):
    """닭다리 클로즈업 (폭 4 접시 위, 고기 높이 2.2, 김은 5 까지, 48 반복, 원점 = 접시 바닥 가운데)."""
    _crisp(_lathe(k, [(0, 0), (1.3, 0), (1.5, 0.08), (2.0, 0.34), (2.02, 0.42), (1.94, 0.46), (1.45, 0.24), (1.2, 0.19), (0, 0.19)], "#fbf4e4", sides=96, rough=0.35), 40)
    _pivot(k, "rim", (0, 0, 0.40), lambda kk: kk.torus(1.98, 0.075, (0, 0, 0), "#4e7a5a", seg=96, ring=16, rough=0.4))
    for x, y, a, sc in ((-0.75, 0.62, 200, 1.0), (-0.2, 0.95, 250, 1.0), (0.55, 0.55, 300, 0.95)):
        _pivot(k, "lf", (x, y, 0.38), lambda kk: Y._leaf3(kk, 0.95 * sc, 0.40 * sc, "#6db84a", 0.14), rot=(-12, -14, a))
    _pivot(k, "leg", (1.72, 0.0, 0.50), lambda kk: _leg(kk, 1.5, True), rot=(0, -72, 6))
    _steam(k, ((-1.1, -0.3, 0.0), (0.0, -0.4, 0.36), (-0.6, -0.1, 0.7)), 2.2, 2.3, 0.28)


def mg_tray_h(k):
    """급식판 (손 소품, 폭 2.5, 밥·국·김치·달걀말이와 닭다리, 원점 = 바닥, 손바닥 위에 얹힘)."""
    O = _round_rect(2.5, 1.7, 0.24, 8)
    _bevel(_prism(k, O, 0.12, STEEL, "xy", 0.06, rough=0.35), 0.03)
    m, q = len(O), 12
    V = []
    for i in range(m):
        (xa, ya), (xb, yb) = O[i - 1], O[(i + 1) % m]
        L = math.hypot(xb - xa, yb - ya)
        for j in range(q):
            a = TAU * j / q
            V.append((O[i][0] + 0.07 * math.cos(a) * (yb - ya) / L, O[i][1] - 0.07 * math.cos(a) * (xb - xa) / L, 0.17 + 0.12 * math.sin(a)))
    _mesh(k, V, [(i * q + j, i * q + (j + 1) % q, ((i + 1) % m) * q + (j + 1) % q, ((i + 1) % m) * q + j) for i in range(m) for j in range(q)], STEEL_DK, 0.35)

    def dish(cx, cy, r, fn):
        _pivot(k, "cup", (cx, cy, 0.12), lambda kk: (_crisp(_lathe(kk, [(0, -0.02), (r - 0.03, -0.02), (r, 0.16), (r + 0.03, 0.19), (r - 0.02, 0.21), (r - 0.07, 0.08), (0, 0.08)], "#e3e8ec", sides=48, rough=0.35), 50), fn(kk)))

    def rice(kk):
        _polar(kk, lambda dx, dy, dz: (1 + 0.03 * Y._noise(6 * dx, 6 * dy, 6 * dz)) / math.sqrt((dx / 0.40) ** 2 + (dy / 0.40) ** 2 + (dz / 0.30) ** 2), "#fffaf0", (0, 0, 0.12), 56, 28, rough=0.8)

    def soup(kk):
        kk.cyl(0.40, 0.08, (0, 0, 0.13), "#e0a24a", sides=48, rough=0.25, bevel=0.0)
        for i, (x, y) in enumerate(((0.12, 0.10), (-0.15, 0.04), (0.02, -0.17))):
            kk.box((0.17, 0.17, 0.12), (x, y, 0.21), "#fff6e2", rot=(0, 0, 25 * i), rough=0.6, bevel=0.03)

    def kimchi(kk):
        r = random.Random(3)
        for i in range(7):
            a = i * 2.4
            _pivot(kk, "km", (0.17 * math.cos(a) * (i > 0), 0.17 * math.sin(a) * (i > 0), 0.13 + 0.05 * (i % 3)), lambda q_: q_.sphere(1.0, (0, 0, 0), ("#d8492c", "#ef7a4a", "#f3d9a8")[i % 3], scale=(0.17, 0.11, 0.08), rough=0.4), rot=(r.uniform(-20, 20), r.uniform(-20, 20), r.uniform(0, 180)))
    dish(0.62, -0.36, 0.45, rice)
    dish(-0.62, -0.36, 0.45, soup)
    dish(0.78, 0.46, 0.33, kimchi)
    for i in range(3):                                        # 달걀말이
        _pivot(k, "egg", (0.18 - 0.27 * i, 0.50, 0.30), lambda kk: (kk.cyl(0.19, 0.21, (0, 0, 0), "#f8cf58", rot=(0, 90, 0), sides=32, rough=0.6, bevel=0.04), kk.torus(0.10, 0.028, (0.105, 0, 0), "#e79c3a", rot=(0, 90, 0), seg=28, ring=8, rough=0.6)))
    _pivot(k, "leg", (-0.42, 0.56, 0.32), lambda kk: _leg(kk, 0.36), rot=(0, -82, -14))


# ================================================================== 시험지와 분필
def mg_paper100(k):
    """백 점 시험지 (손 소품, 폭 1.5, 높이 1.95, 붉은 100 과 밑줄 두 개, 글씨 없음, 원점 = 아래 가운데, 앞 +y)."""
    W, H, n = 1.5, 1.95, 24

    def bow(x):
        return 0.09 * (2 * x / W) ** 2                        # 양옆이 살짝 앞으로 휜 종이
    V, F = [], []
    for sg in (1, -1):
        for j in range(3):
            for i in range(n + 1):
                x = -W / 2 + W * i / n
                V.append((x, bow(x) + sg * 0.03, H * j / 2))
    N = n + 1
    for s in (0, 1):
        F += [(s * 3 * N + j * N + i, s * 3 * N + j * N + i + 1, s * 3 * N + (j + 1) * N + i + 1, s * 3 * N + (j + 1) * N + i) for j in range(2) for i in range(n)]
    for j in range(2):
        for i in (0, n):
            F.append((j * N + i, (j + 1) * N + i, 3 * N + (j + 1) * N + i, 3 * N + j * N + i))
    for j in (0, 2):
        F += [(j * N + i, j * N + i + 1, 3 * N + j * N + i + 1, 3 * N + j * N + i) for i in range(n)]
    _crisp(_mesh(k, V, F, "#fffdf6", 0.85), 40)
    _pivot(k, "num", (0, 0.07, 1.06), lambda kk: _number(kk, "100", 0.62, RED, 0.08, gap=0.02), rot=(0, 6, 0))
    for z, w, r in ((0.92, 0.60, 0.042), (0.78, 0.46, 0.038)):
        _stube(k, [(w, 0.075, z - 0.05), (0.1, 0.055, z + 0.01), (-w, 0.075, z + 0.05)], [0.02, r, 0.02], RED, n=10, sides=14, rough=0.5, emit=0.08)
    for z, a, b in ((0.52, 0.52, -0.52), (0.36, 0.52, -0.38), (0.20, 0.52, -0.46)):              # 푼 자리는 도톰한 옅은 띠 (글씨 아님)
        _stube(k, [(a, bow(a) + 0.03, z), ((a + b) / 2, bow((a + b) / 2) + 0.03, z), (b, bow(b) + 0.03, z)], [0.036, 0.036, 0.036], "#b9c6cf", n=10, sides=12, rough=0.8)


def mg_chalk_h(k):
    """분필 (손 소품, 길이 1.0, 원점 = 아래 끝)."""
    _crisp(_lathe(k, [(0, 0), (0.095, 0), (0.105, 0.015), (0.092, 0.94), (0.075, 0.985), (0, 1.0)], "#fffdf4", sides=32, rough=0.9), 50)


# ------------------------------------------------------------------ 목록
NAMES = ("mg_glass mg_glass_big mg_glass_fall mg_glass_broken mg_glass_broken_h mg_lens "
         "mg_ball mg_ball_big mg_tray_h mg_leg_h mg_leg_big mg_paper100 mg_chalk_h").split()
_NS_PART = ("steam", "spark_")                                # 빛·김은 그림자를 안 만듦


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
    "mg_glass": dict(size=(1.3, 1.1, 0.65), hand=True, grip=(0.0, 0.47, -0.92), hold_rot=_R90),
    "mg_glass_broken_h": dict(size=(1.3, 1.1, 0.65), hand=True, grip=(0.0, 0.47, -0.92), hold_rot=_R90),
    "mg_lens": dict(size=(0.62, 0.08, 0.62), hand=True, grip=(0.0, 0.40, -0.86), hold_rot=_R90),
    "mg_glass_big": dict(size=(6.0, 5.2, 3.0)), "mg_glass_fall": dict(size=(2.4, 2.8, 4.6)), "mg_glass_broken": dict(size=(2.1, 2.6, 1.0)),
}
SIZES.update({
    "mg_ball": dict(size=(1.3, 1.3, 1.3)), "mg_ball_big": dict(size=(5.0, 5.0, 5.0)), "mg_leg_big": dict(size=(4.1, 4.1, 5.0)),
    "mg_tray_h": dict(size=(2.65, 1.85, 0.7), hand=True, grip=(0.0, 0.50, -1.05), hold_rot=_R90),
    "mg_leg_h": dict(size=(1.0, 0.95, 1.95), hand=True, grip=(0.0, -0.22, -0.70), hold_rot=_R90),
    "mg_paper100": dict(size=(1.5, 0.2, 1.95), hand=True, grip=(0.0, 0.05, -1.10), hold_rot=_R90),
    "mg_chalk_h": dict(size=(0.21, 0.21, 1.0), hand=True, grip=(0.0, -0.05, -0.75), hold_rot=_R90),
})

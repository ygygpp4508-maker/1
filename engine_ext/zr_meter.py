# -*- coding: utf-8 -*-
"""37편 "측정기가 고장 난 줄 알았다" 측정기와 쏟아지는 0. 전부 직접 모델링 (2026-12, 상업용 OK). 숫자도 직접 만든 획 (글꼴 안 씀).

어디서나 같은 모양: 크림색 도자기 몸통, 놋쇠 테, 둥근 아치 머리, 산호색 유리알, 남색 창 네 칸, 창 아래 둥근 놋쇠 손판.
숫자는 칸마다 굽은 숫자판(원통) 위에 붙어 돌고, 창 밖의 숫자는 몸통 속에 완전히 숨는다 (반투명 없음).
바닥 z = 0, 앞 = +y. 앞에서 보면 +x 가 화면 왼쪽. 첫 프레임 = 1. 설치: zr_meter_install.py
"""
import math
import random

import fk_props as F
import game_props as G
import gp_props as P
import tw_props as T
import yg_props as Y

_plate, _prism, _round_rect, _lathe, _mesh = G._plate, G._prism, G._round_rect, G._lathe, G._mesh
_keys, _pivot, _ease = T._keys, T._pivot, P._ease
_stube, _blob, _crisp, _bevel = Y._stube, Y._blob, Y._crisp, Y._bevel
_arc, _curve = F._arc, F._curve
TAU = 2 * math.pi

CREAM = "#f0d8ac"
BRASS, BRASS_DK, BRASS_HI = "#d19a3e", "#a8742a", "#e7bb62"
CORAL, NAVY, NAVY_DK = "#ff7d66", "#1e2a52", "#141c3a"
GLOW, ZERO = "#ffd062", "#ffbf40"

# ------------------------------------------------------------------ 측정기 치수 (폭 5, 높이 6.4)
W, SPR, TOP = 4.7, 4.25, 5.92                                 # 몸통 폭, 아치 시작, 아치 꼭대기
YF, YB = 0.72, -0.78                                          # 앞면, 뒷면
ZC, CH, CP = 4.40, 1.24, 1.01                                 # 창 가운데, 창 높이, 칸 간격
WW = 4 * CP                                                   # 창 네 칸 폭
DR, DH = 0.95, 1.02                                           # 숫자판 반지름, 숫자 높이
DY = YF - 0.12 - DR                                           # 숫자판 축 y
STEP = 72.0                                                   # 숫자 하나 = 72 도


# ================================================================== 숫자
_D = {                                                        # 높이 1, 오른쪽이 +. 굵고 둥근 획
    0: [_arc(0, 0.5, 0.250, 0.372, 0, 360, 44)],
    1: [[(-0.15, 0.70), (0.05, 0.872), (0.05, 0.128)]],
    2: [_arc(0, 0.655, 0.235, 0.217, 165, -30, 24) + [(-0.225, 0.135)], [(-0.225, 0.128), (0.245, 0.128)]],
    3: [_arc(-0.01, 0.692, 0.215, 0.180, 150, -90, 24), _arc(-0.01, 0.320, 0.240, 0.192, 90, -150, 26)],
    4: [[(0.10, 0.128), (0.10, 0.872), (-0.26, 0.345), (0.265, 0.345)]],
    5: [[(0.215, 0.872), (-0.165, 0.872), (-0.190, 0.49)], _arc(0.0, 0.342, 0.242, 0.218, 137, -150, 28)],
    6: [_arc(0, 0.362, 0.240, 0.234, 0, 360, 36), _curve([(-0.240, 0.362), (-0.215, 0.60), (-0.10, 0.79), (0.10, 0.872)], 6)],
    7: [[(-0.245, 0.872), (0.245, 0.872), (-0.06, 0.128)]],
    8: [_arc(0, 0.690, 0.195, 0.182, 0, 360, 32), _arc(0, 0.318, 0.240, 0.190, 0, 360, 36)],
    9: [_arc(0, 0.638, 0.240, 0.234, 0, 360, 36), _curve([(0.240, 0.638), (0.215, 0.40), (0.10, 0.21), (-0.10, 0.128)], 6)],
}


def _digit_mesh(k, d, H, r):
    """숫자 메시: 반지름 r 원통에 감긴 모양 (원통 축이 원점, 숫자 가운데 = +y)."""
    q, B = {2: 0.118, 3: 0.114, 5: 0.112, 8: 0.114}.get(d, 0.126), []
    for st in _D[d]:
        for (x0, z0), (x1, z1) in zip(st, st[1:]):
            n = max(1, int(math.hypot(x1 - x0, z1 - z0) / 0.022))
            B += [(-(x0 + (x1 - x0) * i / n), z0 + (z1 - z0) * i / n) for i in range(n)]
        B.append((-st[-1][0], st[-1][1]))
    ob = _blob(k, [(x * H, 0, (z - 0.5) * H, q * H, 0.085 * H, q * H) for x, z in B], GLOW, voxel=0.02 * H, smooth=8, rough=0.6, emit=0.42)
    for v in ob.data.vertices:
        a, R = v.co.z / r, r + v.co.y
        v.co.y, v.co.z = R * math.cos(a), R * math.sin(a)
    ob.name = "digit%d" % d
    return ob


def _copy(ob, parent):
    import bpy
    o = bpy.data.objects.new(ob.name, ob.data)
    bpy.context.scene.collection.objects.link(o)
    o.parent = parent
    return o


def _cells(k, vals, cyc=False, pop=None):
    """네 칸 숫자. vals = 칸마다 값(정수) 또는 프레임별 값 목록 [v(1), v(2), ...] (10 을 넘겨도 됨. 줄어들면 거꾸로 셈).
    pop = 칸마다 톡 나타나는 프레임."""
    made = {}

    def mesh(d):
        if d not in made:
            made[d] = _digit_mesh(k, d, DH, DR)
            return made[d], True
        return made[d], False
    for c in range(4):
        x = WW / 2 - CP * (c + 0.5)                           # 화면 왼쪽부터
        v = vals[c]
        seq = [v] if isinstance(v, (int, float)) else v
        for d in range(10):
            A = [((d - q + 5) % 10 - 5) * STEP for q in seq]
            if min(abs(a) for a in A) > 71.5:
                continue
            ob, new = mesh(d)
            rot = _pivot(k, "rotor", (x, DY, ZC), lambda kk: None)
            if new:
                ob.parent = rot
            else:
                ob = _copy(ob, rot)
            if max(A) - min(A) < 1e-6:
                rot.rotation_euler = (math.radians(A[0]), 0, 0)
                if pop:                                       # 톡: 숫자 가운데에서 커짐
                    f = pop[c]
                    S = [(1, 0.0), (f - 1, 0.0), (f, 0.55), (f + 1, 1.12), (f + 2, 1.05), (f + 3, 0.97), (f + 4, 1.0)]
                    _keys(ob, "scale", [(g, (s, 1, s)) if s else (g, (0, 0, 0)) for g, s in S], "LINEAR")
                continue
            _keys(rot, "rotation_euler", [(i + 1, (a, 0, 0)) for i, a in enumerate(A)], "LINEAR", cyc=cyc, deg=True)
            _keys(rot, "scale", [(i + 1, (1 - 0.15 * min(1.0, max(0.0, (abs(a) - 48) / 24)), 1, 1) if abs(a) <= 71.5 else (0, 0, 0)) for i, a in enumerate(A)], "LINEAR", cyc=cyc)


def _go(v0, v1, f0, f1, n, over=0.10):
    """값이 f0 -> f1 에 v0 -> v1 (끝에 살짝 넘쳤다 돌아옴)."""
    s, out = (1 if v1 > v0 else -1), []
    for f in range(1, n + 1):
        u = min(1.0, max(0.0, (f - f0) / float(f1 - f0)))
        e = _ease(u)
        out.append(v0 + (v1 - v0) * e + (over * s * math.sin(math.pi * (u - 0.72) / 0.28) if u > 0.72 else 0.0))
    return out


# ================================================================== 몸통
def _tube_loop(k, pts, r, col, closed=True, sides=18, rough=0.35, up=(0, 1, 0)):
    """x-z 평면 위 (x, y, z) 점들을 잇는 관. closed 면 고리."""
    n, V, Fc = len(pts), [], []
    for i, p in enumerate(pts):
        a = pts[(i - 1) % n] if closed or i > 0 else p
        b = pts[(i + 1) % n] if closed or i < n - 1 else p
        tx, tz = b[0] - a[0], b[2] - a[2]
        L = math.hypot(tx, tz) or 1.0
        nx, nz = tz / L, -tx / L
        for j in range(sides):
            t = TAU * j / sides
            V.append((p[0] + r * math.cos(t) * nx, p[1] + r * math.sin(t), p[2] + r * math.cos(t) * nz))
    for i in range(n if closed else n - 1):
        for j in range(sides):
            Fc.append((i * sides + j, i * sides + (j + 1) % sides, ((i + 1) % n) * sides + (j + 1) % sides, ((i + 1) % n) * sides + j))
    if not closed:
        Fc += [tuple(range(sides))[::-1], tuple(range((n - 1) * sides, n * sides))]
    import bmesh
    ob = _mesh(k, V, Fc, col, rough)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    return ob if closed else _crisp(ob, 50)


def _outline(w, z0, spr, top, n=72, p=2.5):
    """아래는 곧고 머리가 둥근 아치 (+x 아래에서 시작해 위를 지나 -x 아래로)."""
    R = [(w / 2, z0 + (spr - z0) * i / 10.0) for i in range(10)]
    for i in range(n + 1):
        a = math.pi * i / n
        c, s = math.cos(a), math.sin(a)
        R.append((w / 2 * math.copysign(abs(c) ** (2 / p), c), spr + (top - spr) * abs(s) ** (2 / p)))
    return R + [(-w / 2, z0 + (spr - z0) * i / 10.0) for i in range(9, -1, -1)]


HX, HZ, HR = WW / 2 + 0.09, CH / 2 + 0.09, 0.14               # 창 테 가운데선 반폭, 반높이, 굵기


def _frame_pts(n=9, rc=0.20):
    """창 테 가운데선: 화면 왼쪽 위 모서리 아래에서 시작해 왼쪽 -> 아래 -> 오른쪽 -> 위 (닫힌 길)."""
    pts = []
    for cx, cz, a0 in ((HX - rc, -HZ + rc, 0), (-HX + rc, -HZ + rc, -90), (-HX + rc, HZ - rc, -180), (HX - rc, HZ - rc, -270)):
        for i in range(n):
            a = math.radians(a0 - 90 * i / (n - 1))
            pts.append((cx + rc * math.cos(a), YF + 0.04, ZC + cz + rc * math.sin(a)))
    # 왼쪽 옆 (마지막 점 -> 첫 점)을 잘게
    a, b = pts[-1], pts[0]
    return pts + [tuple(a[m] + (b[m] - a[m]) * i / 12.0 for m in range(3)) for i in range(1, 12)]


def _body(k, frame="whole", patch=False, ears=False):
    import bpy
    # 도자기 몸통 (창 자리를 파냄)
    ob = _prism(k, _outline(W, 0.30, SPR, TOP), YF - YB, CREAM, "xz", (YF + YB) / 2, rough=0.28)
    bpy.ops.mesh.primitive_cube_add(size=1.0)
    cu = bpy.context.object
    cu.scale = (WW + 0.04, 1.0, CH + 0.04)
    cu.location = (0, YF, ZC)
    bpy.context.view_layer.update()
    par, ob.parent = ob.parent, None
    md = ob.modifiers.new("hole", "BOOLEAN")
    md.operation, md.object, md.solver = "DIFFERENCE", cu, "EXACT"
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), depsgraph=dg)
    mat = ob.data.materials[0]
    ob.modifiers.clear()
    ob.data = me
    me.materials.clear()
    me.materials.append(mat)
    ob.parent = par
    bpy.data.objects.remove(cu, do_unlink=True)
    _bevel(ob, 0.10).modifiers[-1].segments = 4
    ob.name = "body"
    # 몸통 앞 가장자리 놋쇠 테
    _tube_loop(k, [(x, YF - 0.03, z) for x, z in _outline(W - 0.16, 0.36, SPR, TOP - 0.08)], 0.115, BRASS, closed=False)
    # 받침
    _bevel(_prism(k, _round_rect(5.0, 1.96, 0.24, 8, 0, (YF + YB) / 2), 0.34, BRASS, "xy", 0.17, rough=0.35), 0.07)
    _bevel(_prism(k, _round_rect(4.86, 1.78, 0.2, 8, 0, (YF + YB) / 2), 0.20, BRASS_DK, "xy", 0.42, rough=0.4), 0.05)
    # 꼭대기 산호색 유리알
    yc = (YF + YB) / 2
    _crisp(_lathe(k, [(0, 0), (0.38, 0), (0.38, 0.08), (0.30, 0.15), (0.24, 0.20), (0, 0.20)], BRASS, center=(0, yc, TOP - 0.07), sides=48, rough=0.35), 40)
    k.sphere(0.27, (0, yc, 6.13), CORAL, rough=0.12, emit=0.22)
    k.sphere(1.0, (0.09, yc + 0.215, 6.23), "#ffd9cc", scale=(0.06, 0.04, 0.05), rough=0.3, emit=0.5)          # 도톰한 반짝 점
    # 숫자판 (남색 원통 겉면), 칸막이
    V, n = [], 40
    for i in range(n + 1):
        a = math.radians(-48 + 96 * i / n)
        for sx in (1, -1):
            V.append((sx * (WW / 2 + 0.01), DY + DR * math.cos(a), ZC + DR * math.sin(a)))
    ob = _mesh(k, V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)], NAVY, 0.9, 0.10)
    ob.name = "drum"
    for i in (-1, 0, 1):
        _bevel(k.box((0.11, 0.62, CH + 0.10), (i * CP, YF - 0.27, ZC), BRASS, rough=0.35, bevel=0.0), 0.03)      # 앞면 YF + 0.04
    # 창 테
    pts = _frame_pts()
    out = {}
    if frame == "whole":
        out["frame"] = _tube_loop(k, pts, HR, BRASS)
    else:                                                     # 왼쪽 옆이 세 조각으로 갈라지는 테
        m = 4 * 9
        out["frame"] = _tube_loop(k, pts[2:m - 2], HR, BRASS, closed=False)
        side = pts[m - 3:m] + pts[m:] + pts[:3]               # 위 -> 아래
        cut = [0, 6, 11, len(side) - 1]
        out["chunks"] = []
        for a, b in zip(cut, cut[1:]):
            q = side[a:b + 1]
            c = tuple(sum(p[m_] for p in q) / len(q) for m_ in range(3))
            out["chunks"].append((_pivot(k, "chunk", c, lambda kk: _tube_loop(kk, [tuple(p[m_] - c[m_] for m_ in range(3)) for p in q], HR, BRASS, closed=False)), c))
    # 손판
    def pad(kk):
        _crisp(_lathe(kk, [(0, 0), (0.86, 0), (0.86, 0.12), (0.80, 0.18), (0.70, 0.18), (0.66, 0.11), (0, 0.11)], BRASS, sides=72, rough=0.32), 40)
        _crisp(_lathe(kk, [(0, 0), (0.52, 0), (0.52, 0.15), (0.47, 0.19), (0, 0.19)], BRASS_HI, sides=64, rough=0.35), 40)
    _pivot(k, "pad", (0, YF - 0.02, 2.40), pad, rot=(-90, 0, 0))
    for s in (1, -1):                                         # 손판 옆 둥근 못
        for z in (1.15, 2.40):
            k.sphere(1.0, (s * 1.72, YF, z), BRASS, scale=(0.15, 0.10, 0.15), rough=0.35)
    if patch:                                                 # 헝겊 반창고 (화면 오른쪽 아래)
        def tape(kk):
            _bevel(_plate(kk, 2.0, 0.66, 0.16, "#e9b98f", 0, 0, 0, 0.30, 0.95), 0.05)
            _bevel(_plate(kk, 0.74, 0.50, 0.14, "#f6d9b8", 0, 0.10, 0, 0.10, 0.95), 0.04)
        _pivot(k, "tape", (-1.42, YF + 0.05, 1.52), tape, rot=(0, 38, 0))
    if ears:                                                  # 양옆 놋쇠 손잡이 (손에 드는 작은 측정기)
        for s in (1, -1):
            _pivot(k, "ear", (s * (W / 2 - 0.02), yc, 3.7), lambda kk: _crisp(_lathe(kk, [(0, 0), (0.46, 0), (0.46, 0.10), (0.30, 0.20), (0.30, 0.44), (0.44, 0.56), (0.40, 0.68), (0, 0.72)], BRASS, sides=40, rough=0.35), 40), rot=(0, 90 * s, 0))
    return out


def _spin():
    """48 반복: 칸마다 다른 빠르기로 거꾸로 셈 (화면 오른쪽 칸이 가장 빠름)."""
    ph, turns = (3.3, 7.1, 1.6, 5.2), (10, 10, 20, 20)
    return [[p - t * f / 48.0 for f in range(49)] for p, t in zip(ph, turns)]


def _borrow(f0, n, stag=2, dur=7):
    """0000 -> 9999: 끝자리부터 차례로 굴러 바뀜."""
    return [_go(0, -1, f0 + stag * (3 - c), f0 + stag * (3 - c) + dur, n) for c in range(4)]


# ================================================================== 큰 측정기
def zr_m_blank(k):
    """큰 측정기, 창이 비어 있음 (폭 5, 높이 6.4)."""
    _body(k)


def zr_m_0000(k):
    """큰 측정기 0000."""
    _body(k)
    _cells(k, [0, 0, 0, 0])


def zr_m_9000(k):
    """큰 측정기 9000 (루카)."""
    _body(k)
    _cells(k, [9, 0, 0, 0])


def zr_m_9999(k):
    """큰 측정기 9999."""
    _body(k)
    _cells(k, [9, 9, 9, 9])


def zr_m_roll(k):
    """큰 측정기: 0000 이 1 -> 10 에 끝자리부터 9999 로 데구루루."""
    _body(k)
    _cells(k, _borrow(1, 14, 1, 6))


# ================================================================== 클로즈업
def _sub(k, piv):
    """piv 아래에 바로 붙이는 도우미 (좌표는 piv 기준)."""
    import copy
    q = copy.copy(k)
    q.root = piv
    return q


CS = 1.2                                                      # 폭 6


def _close(k, fn, **kw):
    """같은 측정기를 1.2 배로 (창 가운데 z 3. 몸통은 바닥 아래 -2.3 까지 이어짐)."""
    box = {}

    def b(kk):
        box["o"] = _body(kk, **kw)
        fn(kk)
    _pivot(k, "close", (0, 0, 3.0 - CS * ZC), b, scale=CS)
    return box["o"]


def zr_c_0000(k):
    """클로즈업: 빈 칸에 왼쪽부터 0 이 톡톡 (3, 9, 15, 21 프레임. 24 에 다 참)."""
    _close(k, lambda kk: _cells(kk, [0, 0, 0, 0], pop=(3, 9, 15, 20)))


def zr_c_9000(k):
    """클로즈업 9000 (움직임 없음)."""
    _close(k, lambda kk: _cells(kk, [9, 0, 0, 0]))


def zr_c_9999(k):
    """클로즈업: 0000 이 1 -> 10 에 9999 로 굴러 바뀜 (끝자리부터)."""
    _close(k, lambda kk: _cells(kk, _borrow(1, 14, 1, 6)))


def zr_c_9998(k):
    """클로즈업: 9999 에서 끝자리만 4 -> 12 에 8 로."""
    _close(k, lambda kk: _cells(kk, [9, 9, 9, _go(9, 8, 4, 12, 16)]))


def zr_c_9to0(k):
    """클로즈업: 9000 이 1 -> 20 에 0000 으로 굴러 내려감."""
    _close(k, lambda kk: _cells(kk, [_go(9, 0, 1, 20, 24, 0.12)] + [_go(0, -10, 1, 18 + c, 24, 0.12) for c in range(3)]))


def zr_c_spin(k):
    """클로즈업: 네 칸이 계속 빠르게 돎 (48 반복)."""
    _close(k, lambda kk: _cells(kk, _spin(), cyc=True))


def zr_c_feed(k):
    """클로즈업 1 -> 90: 9999 (1~14), 5000 (28~40), 0000 (52~64), 다시 9999 (78~)."""
    n = 90
    f1, f2 = (14, 28), (40, 52)

    def seq(c):
        a, b = (9, 5) if c == 0 else (9, 0), (5, 0) if c == 0 else (0, 0)
        A, B = _go(a[0], a[1], f1[0], f1[1] - (3 - c), n), _go(b[0], b[1], f2[0], f2[1], n) if b[0] != b[1] else [0] * n
        D = _go(0, -1, 64 + 2 * (3 - c), 72 + 2 * (3 - c), n)
        return [A[i] if i + 1 < f2[0] else (B[i] if i + 1 < 64 else D[i]) for i in range(n)]
    _close(k, lambda kk: _cells(kk, [seq(c) for c in range(4)]))


def zr_c_zero9(k):
    """클로즈업 1 -> 40: 0000 에서 9999 로 천천히 넘어가고 (12 -> 34), 화면 왼쪽 놋쇠 테가 6, 16, 26, 35 에 들썩."""
    o = _close(k, lambda kk: _cells(kk, [_go(0, -1, 12 + 2 * (3 - c), 28 + 2 * (3 - c), 42, 0.05) for c in range(4)]))["frame"]
    pl = [c for c in k.root.children if c.name.startswith("close")][0]
    Q = [(HX - 0.10, ZC - 0.62)] + [(HX + 0.13 * math.exp(-((-0.62 + 1.24 * i / 20) / 0.36) ** 2), ZC - 0.62 + 1.24 * i / 20) for i in range(21)] + [(HX - 0.10, ZC + 0.62)]
    _prism(_sub(k, pl), Q, 0.12, NAVY, "xz", YF - 0.02, rough=0.9)                   # 들린 테 뒤의 남색
    o.shape_key_add(name="b")
    kb = o.shape_key_add(name="bulge")
    for i, v in enumerate(o.data.vertices):
        if v.co.x > HX - 0.25:
            g = math.exp(-((v.co.z - ZC) / 0.36) ** 2)
            kb.data[i].co = (v.co.x + 0.20 * g, v.co.y + 0.05 * g, v.co.z)
    for f, a in ((1, 0), (5, 0), (6, 0.55), (8, 0.1), (10, 0), (15, 0), (16, 0.8), (18, 0.2), (19, 0.45), (22, 0), (25, 0), (26, 1.0), (28, 0.3), (29, 0.65), (32, 0.1), (34, 0.1), (35, 1.0), (37, 0.55), (39, 0.85), (40, 0.7)):
        kb.value = a
        kb.keyframe_insert("value", frame=f)


def zr_c_crack(k):
    """클로즈업 1 -> 30: 5 에 화면 왼쪽 놋쇠 테가 쩍 갈라지고, 8 부터 0 일곱 개가 왼쪽으로 줄줄이 밀려 나옴 (x 약 10 까지)."""
    def ins(kk):
        _cells(kk, [0, 0, 0, 0])
        J = [(-0.10, 0.52), (0.10, 0.60), (0.20, 0.44), (0.33, 0.50), (0.28, 0.25), (0.35, 0.10), (0.27, -0.08), (0.35, -0.26), (0.24, -0.38), (0.30, -0.56), (0.06, -0.50), (-0.10, -0.55)]
        up = [(0.0, 0.0), (-0.12, 0.20), (-0.05, 0.25), (-0.30, 0.52), (-0.22, 0.56), (-0.50, 0.80), (-0.15, 0.60), (-0.23, 0.55), (0.04, 0.27), (-0.03, 0.21), (0.16, 0.0)]
        dn = [(0.0, 0.0), (-0.34, -0.36), (-0.20, -0.46), (-0.66, -0.98), (-0.46, -1.04), (-0.78, -1.56), (-0.28, -1.00), (-0.46, -0.94), (0.0, -0.44), (-0.14, -0.36), (0.18, -0.06)]
        for nm, Q, at, th in (("gap", J, (HX - 0.02, YF + 0.06, ZC), 0.28), ("gap", up, (HX - 0.80, YF - 0.05, ZC + HZ), 0.16), ("gap", dn, (HX - 0.12, YF - 0.05, ZC - HZ), 0.16)):
            p = _pivot(kk, nm, at, lambda q: _prism(q, Q, th, NAVY_DK, "xz", 0.0, rough=1.0))        # 갈라진 틈과 금
            _keys(p, "scale", [(1, (0, 0, 0)), (4, (0, 0, 0)), (5, (0.6, 1, 0.55)), (7, (1.06, 1, 1.04)), (9, (1, 1, 1))], "LINEAR")
        base = _zero_mesh(kk, 1.06)
        n, sp = 7, 0.98
        for i in range(n):
            z = _pivot(kk, "slide", (0, 0, 0), lambda q: None)
            ob = base if i == 0 else _copy(base, z)
            ob.parent = z
            L, S, Rr = [], [], []
            for f in range(1, 33):
                D = ((n - 1) * sp + 0.62) * (0.25 * (u := min(1.0, max(0.0, (f - 7) / 23.0))) + 0.75 * _ease(u))
                x = D - i * sp
                e = _ease(min(1.0, max(0.0, x / 0.75)))
                hop = 0.10 * abs(math.sin(math.pi * x / sp)) * (1 - u)
                L.append((f, (HX + 0.05 + max(0.0, x), YF + 0.10 + 0.34 * e, ZC + hop)))
                S.append((f, (e,) * 3))
                Rr.append((f, (0, 5 * math.sin(2.2 * x + i) * (1 - u), 0)))
            _keys(z, "location", L, "LINEAR")
            _keys(z, "scale", S, "LINEAR")
            _keys(z, "rotation_euler", Rr, "LINEAR", deg=True)
    o = _close(k, ins, frame="split")
    for (p, c), (dx, dy, dz, a, b) in zip(o["chunks"], ((0.50, 0.75, 0.75, 40, -65), (0.95, 1.05, 0.10, -30, 100), (0.45, 0.80, -0.55, 50, 75))):
        L, Rr = [], []
        for f in range(1, 33):
            t = max(0.0, f - 4) / 24.0
            j = 0.03 * math.sin(2.6 * f) if 1 < f < 5 else 0.0
            u = 1 - (1 - min(1.0, t * 2.2)) ** 2
            L.append((f, (c[0] + j + dx * u + 0.4 * t, c[1] + dy * u, c[2] + dz * u + 0.6 * t - 6.5 * t * t)))
            Rr.append((f, (a * 2.2 * t, b * 2.2 * t, 0)))
        _keys(p, "location", L, "LINEAR")
        _keys(p, "rotation_euler", Rr, "LINEAR", deg=True)
        _keys(p, "scale", [(1, (1, 1, 1)), (26, (1, 1, 1)), (31, (0, 0, 0))], "LINEAR")


# ================================================================== 작은 측정기
MS = 0.34                                                     # 폭 1.7 (손잡이까지 2.05), 높이 2.18


def _mini(k, vals, cyc=False):
    _pivot(k, "mini", (0, 0, 0), lambda kk: (_body(kk, patch=True, ears=True), _cells(kk, vals, cyc=cyc)), scale=MS)


def zr_mini_0000(k):
    """낡은 작은 측정기 0000 (폭 1.7, 손잡이까지 2.05, 높이 2.2, 헝겊 반창고)."""
    _mini(k, [0, 0, 0, 0])


def zr_mini_9999(k):
    """낡은 작은 측정기 9999."""
    _mini(k, [9, 9, 9, 9])


def zr_mini_spin(k):
    """낡은 작은 측정기, 숫자가 빙빙 돎 (48 반복)."""
    _mini(k, _spin(), True)


def zr_hmini(k):
    """두 손에 드는 작은 측정기 0000 (오른손 소품. 숫자가 앞을 봄)."""
    _mini(k, [0, 0, 0, 0])


def zr_hmini_spin(k):
    """두 손에 드는 작은 측정기, 숫자가 빙빙 돎 (48 반복)."""
    _mini(k, _spin(), True)


# ================================================================== 쏟아지는 0
def _zero_mesh(k, H=1.1, col=ZERO):
    """통통한 0 (높이 H, 원점 = 가운데, 구멍이 +y 를 봄)."""
    r = 0.155 * H
    pts = [((0.5 * H * 0.88 - r) * math.cos(TAU * i / 56), 0.0, (0.5 * H - r) * math.sin(TAU * i / 56)) for i in range(56)]
    V, Fc, m = [], [], 20
    for i in range(56):
        a, b = pts[i - 1], pts[(i + 1) % 56]
        L = math.hypot(b[0] - a[0], b[2] - a[2])
        nx, nz = (b[2] - a[2]) / L, -(b[0] - a[0]) / L
        for j in range(m):
            t = TAU * j / m
            V.append((pts[i][0] + r * math.cos(t) * nx, 1.12 * r * math.sin(t), pts[i][2] + r * math.cos(t) * nz))
            Fc.append((i * m + j, i * m + (j + 1) % m, ((i + 1) % 56) * m + (j + 1) % m, ((i + 1) % 56) * m + j))
    import bmesh
    ob = _mesh(k, V, Fc, col, 0.45, 0.20)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    ob.name = "zero"
    return ob


def _zeros(k, n):
    base = _zero_mesh(k)
    return [base] + [_copy(base, k.root) for _ in range(n - 1)]


def _heap(rx, ry, layers, seed, sp=1.02):
    """쌓인 더미 자리 [(x, y, z, 기울기, 돌림, 비틀림)]. 아래층은 눕고 위층은 카메라 쪽으로 기대어 0 이 보임."""
    r, out = random.Random(seed), []
    for l in range(layers):
        q = 1 - l / (layers + 0.35)
        ax, ay = rx * q - 0.55, ry * q - 0.45
        rows = max(1, int(2 * ay / (0.86 * sp)) + 1)
        for j in range(rows):
            y = (j - (rows - 1) / 2) * 0.86 * sp
            w = ax * math.sqrt(max(0.0, 1 - (y / (ay + 0.3)) ** 2))
            m = max(1, int(2 * w / sp) + 1)
            for i in range(m):
                x = (i - (m - 1) / 2) * sp + (0.25 * sp if (j + l) % 2 else -0.25 * sp)
                tilt = r.uniform(12, 34) if l == 0 else r.uniform(28, 62)            # 0 = 누움, 90 = 섬
                a = math.radians(tilt)
                out.append((x + r.uniform(-0.12, 0.12), y + r.uniform(-0.12, 0.12), 0.17 * math.cos(a) + 0.50 * math.sin(a) + 0.40 * l, tilt, r.uniform(-32, 32), r.uniform(-60, 60)))
    return out


def _set(o, p):
    x, y, z, tilt, yaw, roll = p
    from mathutils import Euler, Matrix
    M = Matrix.Rotation(math.radians(yaw), 3, "Z") @ Matrix.Rotation(math.radians(90 - tilt), 3, "X") @ Matrix.Rotation(math.radians(roll), 3, "Y")
    return (x, y, z), M.to_quaternion()


def zr_zeros_pile(k):
    """가만히 쌓인 0 더미 (폭 12, 깊이 6, 높이 약 2.2)."""
    H = _heap(6.0, 3.2, 4, 3)
    for o, p in zip(_zeros(k, len(H)), H):
        o.rotation_mode = "QUATERNION"
        o.location, o.rotation_quaternion = _set(o, p)


def zr_zeros_burst(k):
    """1 -> 48: (0, 0, 2) 에서 0 이 위로 솟아 사방으로 떨어져 바닥에 쌓임 (폭 14, 깊이 8). 뒤에는 그대로 있음."""
    from mathutils import Quaternion, Vector
    H = _heap(7.0, 4.0, 2, 8, 1.12)
    r = random.Random(4)
    order = list(range(len(H)))
    r.shuffle(order)
    order.sort(key=lambda i: H[i][2] > 0.9)                    # 아래층부터 떨어짐
    for m, (o, i) in enumerate(zip(_zeros(k, len(H)), order)):
        end, q1 = _set(o, H[i])
        f0 = 1 + 19.0 * m / len(H)
        T1 = 21 + r.uniform(0, 5)
        apex = 6.5 + r.uniform(0, 4.5)
        s = (r.uniform(-0.5, 0.5), r.uniform(-0.3, 0.3), 2.0)
        # 솟았다 떨어지는 포물선: z(u) = s + b u - g u^2
        h1, h2 = apex - s[2], apex - end[2]
        ta = math.sqrt(h1) / (math.sqrt(h1) + math.sqrt(h2))
        g = h1 / ta ** 2
        ax = Vector((r.uniform(-1, 1), r.uniform(-0.4, 0.4), r.uniform(-0.4, 0.4))).normalized()
        turns = r.choice((1, 1.5)) * 360 * r.choice((1, -1))
        L, S, R = [(1, s)], [(1, (0, 0, 0))], []
        o.rotation_mode = "QUATERNION"
        prev = None
        for f in range(1, 50):
            u = min(1.0, max(0.0, (f - f0) / T1))
            z = apex - g * (u - ta) ** 2
            over = f - f0 - T1
            if over > 0:                                      # 콩 하고 한 번 튐
                z = end[2] + (0.32 * 4 * (v := min(1.0, over / 5.0)) * (1 - v))
            L.append((f, (s[0] + (end[0] - s[0]) * u, s[1] + (end[1] - s[1]) * u, z)))
            S.append((f, (_ease(min(1.0, max(0.0, (f - f0) / 3.0))),) * 3))
            q = Quaternion(ax, math.radians(turns * (1 - u))) @ q1
            if prev is not None and prev.dot(q) < 0:
                q = -q
            prev = q
            R.append((f, tuple(q)))
        _keys(o, "location", L[1:], "LINEAR")
        _keys(o, "scale", S[1:], "LINEAR")
        _keys(o, "rotation_quaternion", R, "LINEAR")


def zr_zeros_flow(k):
    """48 반복: 화면 안쪽(-y)에서 앞(+y)으로 굴러 오는 0 의 강 (폭 10, y -12 ~ 12, 높이 약 2)."""
    P0, LEN = 48, 12.0
    J = []
    r = random.Random(12)
    for l, (hw, sp, dy) in enumerate(((4.5, 1.12, 1.2), (3.3, 1.25, 1.5))):
        n = int(2 * hw / sp) + 1
        rows = int(LEN / dy)
        for i in range(n):
            for j in range(rows):
                x = (i - (n - 1) / 2) * sp + r.uniform(-0.45, 0.45)
                J.append((l, x, (j + 0.5 * (i % 2)) * dy + r.uniform(-0.4, 0.4), r.random(), r.random(), r.random() < (0.30 if l else 0.15), r.uniform(-22, 22)))
    obs = iter(_zeros(k, 2 * len(J)))
    for l, x, y0, a, b, roll, yaw in J:
        for half in (0, 1):
            o = next(obs)
            L, R, S = [], [], []
            for i in range(25):
                t = i / 24.0
                y = (y0 + LEN * half + LEN * t) % (2 * LEN) - LEN
                e = _ease(min(1.0, max(0.0, (LEN - abs(y) - 0.9) / 1.5)))                   # 양 끝에서는 바닥 밑으로 잠김
                bob = abs(math.sin(math.pi * (2 * t + a)))
                z = (0.50 if roll else 0.44) + 0.62 * l + 0.22 * bob
                L.append((1 + P0 * t, (x + 0.12 * math.sin(TAU * (t + b)), y, -0.85 + (z + 0.85) * e)))
                S.append((1 + P0 * t, (1.0 if e > 0 else 0.0,) * 3))
                if roll:
                    R.append((1 + P0 * t, (-360 * 2 * t - 360 * a, 0, yaw)))                  # 앞으로 데굴데굴
                else:
                    R.append((1 + P0 * t, (38 + 16 * math.sin(TAU * (t + a)), 26 * math.sin(TAU * (t + b)), yaw)))
            _keys(o, "location", L, "LINEAR", cyc=True)
            _keys(o, "scale", S, "LINEAR", cyc=True)
            _keys(o, "rotation_euler", R, "LINEAR", cyc=True, deg=True)


# 등대 문 앞 -> 오솔길 -> 먼 성문 (세트B zr_cliff 의 오솔길 가운데 점)
LINE = [(-2.6, -4.6), (0.4, -5.2), (2.9, -8.0), (5.1, -13.0), (7.6, -25.0), (12.0, -60.0), (19.5, -110.0), (28.4, -162.0)]


def zr_zeros_line(k):
    """등대(-4, -8) 문 앞에서 멀리 성까지 오솔길을 따라 줄지어 선 0 (zr_cliff 에서 (0, 0) 에 놓음. 멀수록 조금씩 커지고 간격도 벌어짐)."""
    C = [LINE[0]]
    for m in range(len(LINE) - 1):                            # 넘치지 않는 부드러운 길 (이웃 점 기울기를 이음)
        p0, p1, p2, p3 = LINE[max(0, m - 1)], LINE[m], LINE[m + 1], LINE[min(len(LINE) - 1, m + 2)]
        d = math.dist(p1, p2)
        t1 = [(p2[a] - p0[a]) / (math.dist(p0, p1) + d or 1) * d for a in (0, 1)]
        t2 = [(p3[a] - p1[a]) / (math.dist(p2, p3) + d or 1) * d for a in (0, 1)]
        for i in range(1, 41):
            u = i / 40.0
            h = (2 * u ** 3 - 3 * u ** 2 + 1, u ** 3 - 2 * u ** 2 + u, -2 * u ** 3 + 3 * u ** 2, u ** 3 - u ** 2)
            C.append(tuple(h[0] * p1[a] + h[1] * t1[a] + h[2] * p2[a] + h[3] * t2[a] for a in (0, 1)))
    D = [0.0]
    for a, b in zip(C, C[1:]):
        D.append(D[-1] + math.dist(a, b))
    P_, s = [], 0.0
    while s < D[-1]:
        i = max(1, next(j for j, d in enumerate(D) if d >= s))
        u = (s - D[i - 1]) / ((D[i] - D[i - 1]) or 1)
        g = 1.0 + 0.014 * s
        P_.append((C[i - 1][0] + (C[i][0] - C[i - 1][0]) * u, C[i - 1][1] + (C[i][1] - C[i - 1][1]) * u, g))
        s += (1.35 + 0.014 * s) * g
    r = random.Random(2)
    for o, (x, y, g) in zip(_zeros(k, len(P_)), P_):
        o.scale = (g,) * 3
        o.location = (x, y, 0.50 * g)
        o.rotation_euler = (math.radians(r.uniform(6, 16)), math.radians(r.uniform(-9, 9)), math.radians(r.uniform(-14, 14)))


# ------------------------------------------------------------------ 목록
NAMES = ("zr_m_blank zr_m_0000 zr_m_9000 zr_m_9999 zr_m_roll zr_c_0000 zr_c_9000 zr_c_9999 zr_c_9998 zr_c_9to0 zr_c_spin zr_c_feed zr_c_zero9 zr_c_crack "
         "zr_mini_0000 zr_mini_9999 zr_mini_spin zr_hmini zr_hmini_spin zr_zeros_burst zr_zeros_flow zr_zeros_pile zr_zeros_line").split()
BUILDERS = {n: G._clean(globals()[n]) for n in NAMES}

_HM = dict(size=(2.05, 0.68, 2.2), hand=True, grip=(-1.5, -1.13, -1.9), hold_rot=(-70.0, 0.0, 0.0))
SIZES = {n: dict(size=(5.0, 2.0, 6.4)) for n in NAMES if n.startswith("zr_m_")}
SIZES.update({n: dict(size=(6.0, 2.4, 5.4)) for n in NAMES if n.startswith("zr_c_")})
SIZES.update({n: dict(size=(2.05, 0.68, 2.2)) for n in NAMES if n.startswith("zr_mini")})
SIZES.update({"zr_hmini": dict(_HM), "zr_hmini_spin": dict(_HM), "zr_zeros_burst": dict(size=(14.0, 8.0, 11.0)), "zr_zeros_flow": dict(size=(10.0, 24.0, 2.0)),
              "zr_zeros_pile": dict(size=(12.0, 6.4, 2.2)), "zr_zeros_line": dict(size=(32.0, 160.0, 3.6))})

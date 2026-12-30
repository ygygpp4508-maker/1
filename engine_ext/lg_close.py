# -*- coding: utf-8 -*-
"""43편 "레벨 1만 뽑는 길드" 클로즈업 소품. 전부 직접 모델링 (2026-12, 상업용 OK).
완전 오리지널: 실제 상표·작품의 디자인을 닮지 않은 창작 소품. 글자는 엔진의 Black Han Sans (OFL), 한글과 숫자만.

kingdom_props 끝에서 BUILDERS / SIZES 에 합쳐 proplib 에서 쓴다 (lg_close_install.py). vt_close.py (40편) 의 도우미와 lg_mon.py (43편 몬스터) 의 몽실이·떡잎·콩떡을 쓴다.
원점 = 바닥 가운데, 폭 6, 높이 7 안. 앞 = +y (카메라 쪽). 장면 첫 프레임 = 1.
안쪽 도우미의 u 는 화면 가로 (오른쪽이 +), z 는 높이. 실제 x = -u.
반짝임 방지: 같은 방향 면은 0.04 이상 띄우거나 둥근 면으로. 가는 선·촘촘한 무늬·반투명 없음.
"""
import math
import os
import random

import game_props as G
import lg_mon as M
import vt_close as C

_mesh, _lathe, _plate, _keys, _pivot, _ease = C._mesh, C._lathe, C._plate, C._keys, C._pivot, C._ease
_curve, _stube, _blob, _crisp, _bevel, _ramp, _paint = C._curve, C._stube, C._blob, C._crisp, C._bevel, C._ramp, C._paint
_box_b, _extr, _puffy, _closed, _sleeve, _bevel3 = C._box_b, C._extr, C._puffy, C._closed, C._sleeve, C._bevel3
TAU = 2 * math.pi

LEAF, LEAF_HI, STEM = "#8cc63f", "#b4e06a", "#5e9a34"
CREAM, CREAM_DK, NAVY = "#fdf3d8", "#e2cfa0", "#24386e"
GOLD, GOLD_HI, GOLD_DK, CRIM, CRIM_DK = "#e8b53a", "#ffe08a", "#b07f22", "#b8283a", "#84182a"
WOOD, WOOD_DK, WOOD_HI = "#a8754a", "#7d5232", "#c99a68"
FUR, FUR_HI, FUR_DK, AMBER = "#6e63b8", "#9a90dc", "#54499a", "#ffb92e"
SHADE, INK, RED = "#3a3466", "#2d2f45", "#e0322f"
SKIN, SKIN_OLD = "#f6cbab", "#efc09c"
GRASS, GRASS_HI, SKYB = "#8fc25a", "#b2d97a", "#9fd3f0"


# ================================================================== 도우미
def _word(k, text, u, y, z, size, col, th=0.06, tr=0.06, maxw=None, emit=0.1, thin=0.013):
    """굵은 한 줄 글자. (u, z) = 가운데, 앞면 y + th. maxw 보다 넓으면 줄임. 돌려주는 값 = 실제 크기."""
    import bpy
    import proplib
    import sets as S
    font = bpy.data.fonts.load(os.path.join(S.ROOT, "assets", "fonts", "BlackHanSans-Regular.ttf"), check_existing=True)

    def make(s):
        L = []
        for ch in text:
            if ch == " ":
                L.append((None, 0, 0.26 * s, 0, 0))
                continue
            cu = bpy.data.curves.new("lg_ch", "FONT")
            cu.body, cu.size, cu.font, cu.extrude, cu.resolution_u, cu.offset = ch, s, font, th, 8, -thin * s
            ob = bpy.data.objects.new("lg_ch", cu)
            bpy.context.scene.collection.objects.link(ob)
            bpy.context.view_layer.update()
            xs, zs = [c[0] for c in ob.bound_box], [c[1] for c in ob.bound_box]
            L.append((ob, min(xs), max(xs) - min(xs), min(zs), max(zs)))
        return L, sum(q[2] for q in L) + tr * s * (len(L) - 1)
    L, tot = make(size)
    if maxw and tot > maxw:
        for q in L:
            if q[0]:
                bpy.data.objects.remove(q[0])
        size *= maxw / tot
        L, tot = make(size)
    lo, hi = min(q[3] for q in L if q[0]), max(q[4] for q in L if q[0])
    x = -u + tot / 2
    for ob, a, w, _, _ in L:
        if ob is not None:
            ob.data.materials.append(proplib._m(col, 0.6, emit))
            ob.parent = k.root
            ob.location = (x + a, y, z - (lo + hi) / 2)
            ob.rotation_euler = (math.radians(90), 0, math.radians(180))
        x -= w + tr * size
    return size


def _ring(k, pr, col, n=112, rough=0.5):
    """가운데가 뚫린 고리: 닫힌 단면 pr [(반지름, y)] 를 y 축 둘레로 돌림."""
    m = len(pr)
    V = [(r * math.cos(TAU * i / n), y, r * math.sin(TAU * i / n)) for i in range(n) for r, y in pr]
    Fc = [(i * m + j, i * m + (j + 1) % m, ((i + 1) % n) * m + (j + 1) % m, ((i + 1) % n) * m + j) for i in range(n) for j in range(m)]
    import bmesh
    ob = _mesh(k, V, Fc, col, rough)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    return _crisp(ob, 40)


def _sprout(k):
    """그림이나 깃발에 쓰는 떡잎 (몽실이 머리의 잎과 같은 모양, 잎 앞면이 화면을 보게 세움). 원점 = 줄기 밑, 폭 약 1.95, 높이 약 1.2."""
    def b(q):
        M._tube(q, [(0, 0, -0.35), (0.06, 0, 0.2), (0, 0, 0.95)], [0.31, 0.30, 0.28], M.STEM, 18, 0.7)
        M._ball(q, (0, 0, 0.95), (0.36, 0.36, 0.3), M.STEM, 0.7, seg=28)
        for t in (-1, 1):
            _pivot(q, "lfo", (t * 0.10, 0, 0.95), lambda g: _pivot(g, "lfi", (0, 0, 0), lambda e: M._leaf(e, t), rot=(-62, 0, -t * 8)), rot=(0, -t * 30, 0))
    _pivot(k, "s", (0, 0, 0.12), b, scale=0.34)


def _pop(p, f, s1=1.0, big=1.22, x=None):
    """f 에 톡 나타나 f + 5 에 멈춤 (그 앞은 크기 0)."""
    K = [(f, 0.35), (f + 1, 0.85), (f + 2, big), (f + 3, 1.06), (f + 4, 0.96), (f + 5, 1.0), (f + 6, 1.0)]
    if f > 1:
        K = [(1, 0.0)] + ([(f - 1, 0.0)] if f > 2 else []) + K
    _keys(p, "scale", [(g, (s * s1,) * 3) for g, s in K], "LINEAR")


def _pawn(k, col, hi, helm=False):
    """사람 모양 말 (바닥 z 0, 높이 1.62): 곧은 몸과 둥근 머리. helm: 금빛 투구 볏."""
    ob = _lathe(k, [(0, 0), (0.44, 0), (0.48, 0.05), (0.48, 0.16), (0.42, 0.22), (0.34, 0.30), (0.27, 0.62), (0.22, 0.92), (0.30, 0.97), (0.30, 1.04), (0.20, 1.09), (0, 1.10)], col, sides=40, rough=0.45)
    _paint(ob, lambda x, y, z: _ramp([(0, col), (1, hi)], 0.25 + 0.5 * z + 0.5 * y), rough=0.45)
    b = k.sphere(0.31, (0, 0, 1.32), col, rough=0.45)
    _paint(b, lambda x, y, z: _ramp([(0, col), (1, hi)], 0.45 + 1.2 * z + 0.8 * y), rough=0.45)
    if helm:
        _stube(k, [(0, 0.22, 1.60), (0, 0.02, 1.78), (0, -0.24, 1.68), (0, -0.36, 1.42)], [0.08, 0.12, 0.12, 0.07], CRIM, 6, sides=16, rough=0.7)


def _tag(k, text, w, h, size, gold=False):
    """레벨 표지: 둥근 모서리의 도톰한 판과 굵은 글자 (원점 = 가운데, 앞면 y 0.17)."""
    _bevel(_plate(k, w, h, 0.22, GOLD_DK if gold else CREAM_DK, 0, 0, 0, 0.40 * h, 0.8), 0.04)
    _bevel(_plate(k, w - 0.16, h - 0.16, 0.12, GOLD if gold else CREAM, 0, 0.11, 0, 0.36 * h, 0.8), 0.03)
    _word(k, text, 0, 0.20, 0, size, CRIM_DK if gold else NAVY, 0.05, tr=0.10, maxw=w - 0.34, thin=0.024)


# ================================================================== 몽실이
def _mong(k, name="lg_mong", blink=True):
    """몽실이 (몬스터 창 lg_mon.py 그대로, 기본 키 2.0). 따로 만든 뒤 붙임 (입 모양이 형제 물체의 이름 순서를 타므로)."""
    import proplib
    q = proplib.Kit("lgm")
    old = M._blink
    if not blink:                                             # 멈춘 그림이 눈 감은 채로 끝나지 않게
        M._blink = lambda p, f, f0: p
    try:
        M.BUILDERS[name](q)
    finally:
        M._blink = old
    q.root.parent = k.root


def _light(p, ratio):
    """p 아래 무거운 털 물체의 면 수를 ratio 로 줄임 (작게 보이는 괴물용: 셋을 한 화면에 두면 렌더가 꺼짐)."""
    import bpy
    bpy.context.view_layer.update()
    for ob in list(p.children_recursive):
        if ob.type != "MESH" or len(ob.data.polygons) < 2500:
            continue
        md = ob.modifiers.new("dc", "DECIMATE")
        md.ratio = ratio
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        ob.modifiers.remove(md)
        ob.data = me
        for q in me.polygons:
            q.use_smooth = True


def _dim(p, f):
    """p 아래 남보랏빛 재질만 f 배로 어둡게 (그림자 괴물). 눈과 떡잎은 그대로."""
    import bpy
    for ob in p.children_recursive:
        for sl in getattr(ob, "material_slots", ()):
            m = sl.material
            if not m or not m.use_nodes or m.name.startswith("lgdim"):
                continue
            b = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            c = b and b.inputs["Base Color"].default_value
            if not b or not (c[2] > 1.15 * c[0] and c[2] > 1.15 * c[1] and c[2] > 0.12):
                continue
            nm = "lgdim_%s_%.2f" % (m.name, f)
            q = bpy.data.materials.get(nm)
            if q is None:
                q = m.copy()
                q.name = nm
                w = next(n for n in q.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"]
                w.default_value = (c[0] * f, c[1] * f, c[2] * f, 1)
            sl.material = q


# ================================================================== 벽보
def lg_c_poster(k):
    """벽보: 떡잎과 큰 글자 "레벨 1만 / 모집" (움직임 없음)."""
    _bevel(_plate(k, 5.95, 6.9, 0.16, WOOD_DK, 0, -0.10, 3.47, 0.30, 0.85), 0.05)
    _bevel(_plate(k, 5.50, 6.45, 0.14, CREAM, 0, 0.06, 3.47, 0.18, 0.92), 0.03)
    for su in (1, -1):
        for zz in (0.62, 6.32):
            k.sphere(1.0, (su * 2.44, 0.16, zz), GOLD, scale=(0.15, 0.12, 0.15), rough=0.35)
    _pivot(k, "sp", (0, 0.24, 4.95), _sprout, scale=1.02)
    _word(k, "레벨 1만", 0, 0.18, 3.72, 1.9, NAVY, 0.08, maxw=4.9)
    _word(k, "모집", 0, 0.18, 1.62, 2.75, "#d8432f", 0.08, maxw=4.7)


# ================================================================== 레벨이 오름
def lg_c_lv(k):
    """사람 모양 말 셋이 계단에 서고 머리 위 숫자 1, 2, 3 이 차례로 오름 (3, 12, 21 에 톡, 30 에 멈춤)."""
    for i, (col, hi) in enumerate(((LEAF, "#c8ec84"), ("#4fa3dc", "#a5d6f5"), ("#ef7d52", "#ffc09c"))):
        u, h = -1.98 + 1.98 * i, 0.55 + 0.85 * i
        _box_b(k, (1.90, 1.9, h), (-u, 0, h / 2), (WOOD_HI, WOOD, WOOD_HI)[i], 0.07)
        p = _pivot(k, "pawn", (-u, 0.1, h), lambda q: _pawn(q, col, hi), scale=1.30)
        f = 2 + 9 * i
        _keys(p, "scale", [(1, (1.3,) * 3)] + [(f, (1.3, 1.3, 1.3)), (f + 1, (1.40, 1.40, 1.12)), (f + 3, (1.22, 1.22, 1.46)), (f + 5, (1.34, 1.34, 1.24)), (f + 7, (1.3,) * 3), (31, (1.3,) * 3)], "LINEAR")

        def tag(q, n=i + 1):
            _pivot(q, "d", (0, 0, 0), lambda e: _crisp(_lathe(e, [(0, -0.10), (0.78, -0.10), (0.84, -0.04), (0.84, 0.10), (0.78, 0.16), (0, 0.16)], (STEM, "#2f79b4", "#c4552e")[n - 1], sides=64, rough=0.7), 40), rot=(-90, 0, 0))
            _pivot(q, "e", (0, 0, 0), lambda e: _crisp(_lathe(e, [(0, 0.05), (0.66, 0.05), (0.68, 0.18), (0.64, 0.22), (0, 0.22)], CREAM, sides=64, rough=0.8), 40), rot=(-90, 0, 0))
            _word(q, str(n), 0, 0.27, 0, 1.12, NAVY, 0.06)
        zt = h + 1.30 * 1.65 + 1.05
        t = _pivot(k, "tag", (-u, 0.15, zt), tag)
        F = f + 1
        _pop(t, F, 1.0, 1.25)
        _keys(t, "location", [(1, (-u, 0.15, zt - 0.8)), (F, (-u, 0.15, zt - 0.8)), (F + 2, (-u, 0.15, zt + 0.16)), (F + 4, (-u, 0.15, zt - 0.03)), (F + 6, (-u, 0.15, zt)), (31, (-u, 0.15, zt))], "LINEAR")


# ================================================================== 가위바위보
def _hand3(k, kind, s=1, col=SKIN):
    """손바닥이 앞(+y)을 보는 큰 손 (원점 = 손목, 손끝 +z, 엄지는 s x 쪽). kind: rock / scis / paper."""
    B = []
    for j in range(12):
        u = j / 11.0
        w = 0.50 + 0.26 * _ease(u * 1.5)
        B += [((-1 + 2 * i / 8) * w, -0.04, -0.05 + 1.62 * u, 0.30, 0.32, 0.26) for i in range(9)]
    X = [s * x for x in (0.78, 0.27, -0.25, -0.75)]           # 검지 .. 새끼
    up = {"rock": (), "scis": (0, 1), "paper": (0, 1, 2, 3)}[kind]
    A = {"scis": (13, -13), "paper": (12, 4, -4, -13)}.get(kind, ())
    Ln = (1.40, 1.60, 1.48, 1.12) if kind == "paper" else (1.75, 1.85)
    for i in range(4):
        if i in up:
            a = math.radians(s * A[i])
            for j in range(22):
                t = j / 21.0
                B.append((X[i] + math.sin(a) * Ln[i] * t, 0.02 + 0.06 * math.sin(math.pi * t), 1.55 + math.cos(a) * Ln[i] * t, 0.245 - 0.02 * t, 0.25, 0.24))
        else:
            r = (0.42, 0.45, 0.43, 0.38)[i]
            for j in range(20):
                a = math.radians(120 - 215 * j / 19)
                B.append((X[i] * 0.98, 0.26 + r * math.cos(a), 1.52 + r * 0.98 * math.sin(a), 0.232, 0.24, 0.24))
    if kind == "paper":
        T = [(0.55, 0.05, 0.35), (0.98, 0.12, 0.72), (1.32, 0.14, 1.08), (1.52, 0.12, 1.42)]
    elif kind == "rock":
        T = [(0.62, 0.10, 0.30), (0.96, 0.42, 0.62), (0.62, 0.86, 0.86), (0.10, 0.96, 0.96), (-0.12, 0.94, 0.98)]
    else:
        T = [(0.62, 0.10, 0.30), (0.88, 0.40, 0.62), (0.50, 0.80, 0.86), (0.00, 0.94, 1.06), (-0.28, 0.92, 1.12)]
    n = 26
    for j in range(n):
        t = j / (n - 1.0) * (len(T) - 1)
        i = min(int(t), len(T) - 2)
        v = t - i
        P = [T[max(0, i - 1)], T[i], T[i + 1], T[min(len(T) - 1, i + 2)]]
        c = [0.5 * (2 * P[1][m] + (P[2][m] - P[0][m]) * v + (2 * P[0][m] - 5 * P[1][m] + 4 * P[2][m] - P[3][m]) * v * v + (3 * P[1][m] - P[0][m] - 3 * P[2][m] + P[3][m]) * v ** 3) for m in range(3)]
        B.append((s * c[0], c[1], c[2], 0.25, 0.25, 0.25))
    _blob(k, B, col, voxel=0.045, smooth=22, rough=0.6)


def _armup(k, col, trim, L=3.4, r=0.72):
    """손목(원점) 아래로 뻗는 소매."""
    _pivot(k, "arm", (0, 0, -0.10), lambda e: _sleeve(e, L, col, r, None, 1.12), rot=(90, 0, 0))
    _pivot(k, "cu", (0, 0, -0.62), lambda e: _lathe(e, [(0.98 * r, -0.26), (1.13 * r, -0.23), (1.17 * r, 0.0), (1.13 * r, 0.23), (0.98 * r, 0.26)], trim, sides=56, rough=0.85, scale=(1.0, 0.82, 1.0)))


def _rps(k, a, b):
    for u, kind, s, col, trim, skin, win in ((-1.50, a, -1, "#fbf1dc", LEAF, SKIN, True), (1.50, b, 1, "#9ccc5c", CREAM, SKIN_OLD, False)):
        sc = 1.10 if kind == "rock" else 0.98
        p = _pivot(k, "hand", (-u, 0, 2.75), lambda q: (_hand3(q, kind, s, skin), _armup(q, col, trim, 5.6)), scale=sc)
        H = [-6.4, -4.6, -2.6, -0.9, 0.05, 0.42, 0.25, 0.0, -0.05, 0.0, 0.0]
        z1 = 2.75 + (0.10 if win else -0.12)
        _keys(p, "location", [(f + 1, (-u, 0.25 * win, z1 + h)) for f, h in enumerate(H)], "LINEAR")
        E = [1.0, 1.0, 1.0, 1.0, 1.0, 1.03, 1.07, 1.10, 1.08, 1.08, 1.08] if win else [1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 0.97, 0.92, 0.90, 0.91, 0.91]
        _keys(p, "scale", [(f + 1, (sc * e,) * 3) for f, e in enumerate(E)], "LINEAR")
        t = 6 if win else 11
        R = [0, 0, 0, 0, 0, 0.3, 0.8, 1.1, 1.0, 1.0, 1.0]
        _keys(p, "rotation_euler", [(f + 1, (0, -t * e, 0)) for f, e in enumerate(R)], "LINEAR", deg=True)


def lg_c_rps(k):
    """가위바위보: 화면 왼쪽 바위가 오른쪽 가위를 이김 (1 -> 10 뒤 멈춤)."""
    _rps(k, "rock", "scis")


def lg_c_rps2(k):
    """가위바위보: 화면 왼쪽 가위가 오른쪽 보를 이김 (1 -> 10 뒤 멈춤)."""
    _rps(k, "scis", "paper")


# ================================================================== 크기 비교
def lg_c_size(k):
    """레벨 1 옆 강아지만 한, 레벨 99 옆 집만 한, 용사 무리 옆 산만 한 그림자 괴물이 차례로 솟음 (2, 13, 25 에 시작, 36 에 멈춤)."""
    C3 = ((-2.20, 1.50, "레벨 1", False), (-0.43, 1.90, "레벨 99", True), (1.76, 2.34, "용사 백 명", True))
    for u, w, t, g in C3:
        _box_b(k, (w, 1.7, 1.0), (-u, 0.25, 0.50), GRASS, 0.06)
        _pivot(k, "tag", (-u, 1.30, 0.50), lambda q: _tag(q, t, w, 0.92, 0.9, g))
    _pivot(k, "p1", (2.60, 0.55, 1.00), lambda q: _pawn(q, LEAF, "#c8ec84"), scale=0.80)
    _pivot(k, "p2", (1.06, 0.62, 1.00), lambda q: _pawn(q, GOLD, GOLD_HI, True), scale=0.96)
    for i, (u, y) in enumerate(((0.92, 0.70), (1.52, 0.76), (2.12, 0.70), (1.22, 0.22), (1.82, 0.28), (2.42, 0.22))):
        _pivot(k, "p3", (-u, y, 1.00), lambda q: _pawn(q, (GOLD, "#cf5a4a", "#5a8fd0")[i % 3], (GOLD_HI, "#f5a294", "#aed0f5")[i % 3], True), scale=0.66)
    for u, y, s, f, dk in ((-1.86, 0.42, 0.46, 2, 0.50), (-0.24, -0.35, 1.00, 13, 0.50), (0.82, -3.60, 2.52, 25, 0.85)):
        m = _pivot(k, "mon", (-u, y, 0.98), lambda q: _mong(q, "lg_mong_big", False), scale=s)
        _light(m, 0.16 if s < 0.6 else 0.28 if s < 2 else 0.45)
        if dk:
            _dim(m, dk)
        K = [(1, 0.0)] + ([(f - 1, 0.0)] if f > 2 else []) + [(f, 0.12), (f + 2, 0.50), (f + 4, 0.88), (f + 6, 1.05), (f + 8, 0.98), (f + 10, 1.0), (37, 1.0)]
        _keys(m, "scale", [(g, (s * e, s * e, s * e * (1 + 0.10 * math.sin(math.pi * e)))) for g, e in K], "LINEAR")


# ================================================================== 지도
def lg_c_map(k):
    """낡은 지도에 "순이" 글씨, 굵은 X 표가 하나씩 늘어 서른 개 (1 -> 30 뒤 멈춤)."""
    _bevel(_plate(k, 5.9, 6.7, 0.14, "#b98d54", 0, 0, 3.45, 0.22, 0.9), 0.04)
    _bevel(_plate(k, 5.55, 6.35, 0.10, "#f3e2b6", 0, 0.09, 3.45, 0.16, 0.92), 0.03)
    for z in (0.12, 6.80):                                    # 말린 끝
        _pivot(k, "roll", (0, 0.02, z), lambda q: _crisp(_lathe(q, [(0, -2.98), (0.20, -2.98), (0.24, -2.92), (0.24, 2.92), (0.20, 2.98), (0, 2.98)], "#d9b77c", sides=32, rough=0.9), 40), rot=(0, 90, 0))
    for u, z, w, h in ((-1.55, 3.05, 2.0, 1.5), (1.45, 3.35, 2.2, 1.75), (0.0, 1.05, 2.1, 1.45), (-2.0, 0.75, 1.3, 0.9), (2.0, 0.75, 1.3, 1.0)):
        O = _closed([(-u + w / 2, z), (-u + 0.22 * w, z + 0.62 * h), (-u + 0.05 * w, z + h), (-u - 0.07 * w, z + 0.97 * h), (-u - 0.26 * w, z + 0.55 * h), (-u - w / 2, z), (-u, z - 0.05 * h)], 5)
        _extr(k, O, 0.10, 0.20, "#b9b3dc", 0.03, 0.9)
    _word(k, "순이", -1.35, 0.17, 5.72, 1.55, "#4a7f2a", 0.07)
    _pivot(k, "sp", (-1.60, 0.24, 5.10), _sprout, scale=0.74)
    R = random.Random(43)
    P = [(-2.18 + 0.872 * i + R.uniform(-0.10, 0.10), 0.72 + 0.88 * j + R.uniform(-0.10, 0.10), 0.31 + 0.055 * ((i + j) % 2)) for j in range(5) for i in range(6)]
    R.shuffle(P)

    def ex(q):
        w, L = 0.125, 0.36
        O = [(w, 0), (L, L - w), (L - w, L), (0, w), (-L + w, L), (-L, L - w), (-w, 0), (-L, -L + w), (-L + w, -L), (0, -w), (L - w, -L), (L, -L + w)]
        O = [(x * 1.0, z * 1.0) for x, z in O]
        _extr(q, O, -0.05, 0.06, RED, 0.035, 0.6)
    for i, (u, z, y) in enumerate(P):
        p = _pivot(k, "ex", (-u, y, z), ex, rot=(0, R.uniform(-10, 10), 0))
        f = max(1, i - 3)
        K = [(f, 1.45), (f + 1, 1.15), (f + 2, 0.94), (f + 3, 1.0), (31, 1.0)]
        if f > 1:
            K = [(1, 0.0)] + ([(f - 1, 0.0)] if f > 2 else []) + K
        _keys(p, "scale", [(g, (e,) * 3) for g, e in K], "LINEAR")


# ================================================================== 보자기와 콩떡
def _duk(k, t=0):
    """콩떡 (몽실이가 먹는 것과 같은 모양): 폭 1.12, 콩은 앞쪽."""
    _pivot(k, "d", (0, 0, 0), M._tteok, rot=(0, t, 0), scale=0.35)


PINK, PINK_DK, PINK_HI = "#e8607a", "#cf4763", "#f58a9e"


def _cloth(k, w0, w1, h, dots):
    """보자기 한 폭 (접힌 자리 = 원점, 위로 +z, 겉 = +y). 아래 반폭 w0, 위 반폭 w1. 하얀 물방울은 천 양쪽으로 0.045 도드라짐."""
    n, m, t = 20, 16, 0.035

    def fy(x, z):
        w = w0 + (w1 - w0) * z / h
        a = max(-1.0, min(1.0, x / max(0.05, w)))
        return 0.10 * math.cos(math.pi * a / 2) * math.sin(math.pi * z / h)
    V = []
    for sd in (1, -1):
        for j in range(m + 1):
            z = h * j / m
            w = w0 + (w1 - w0) * j / m
            V += [((-1 + 2 * i / n) * w, fy((-1 + 2 * i / n) * w, z) + sd * t, z) for i in range(n + 1)]
    N, Fc = (n + 1) * (m + 1), []
    for sd in (0, 1):
        for j in range(m):
            for i in range(n):
                c = [sd * N + j * (n + 1) + i, sd * N + j * (n + 1) + i + 1, sd * N + (j + 1) * (n + 1) + i + 1, sd * N + (j + 1) * (n + 1) + i]
                Fc.append(tuple(c if sd else c[::-1]))
    E = list(range(n + 1)) + [j * (n + 1) + n for j in range(1, m + 1)] + [m * (n + 1) + i for i in range(n - 1, -1, -1)] + [j * (n + 1) for j in range(m - 1, 0, -1)]
    for a, b in zip(E, E[1:] + E[:1]):
        Fc.append((a, b, N + b, N + a))
    ob = _crisp(_mesh(k, V, Fc, PINK, 0.9), 50)
    _paint(ob, lambda x, y, z: _ramp([(0, PINK_DK), (0.45, PINK), (1, PINK_HI)], 0.42 + 0.14 * math.sin(2.1 * x + 1.2 * z) + 1.2 * (y - 0.03)), rough=0.9)
    for x, z in dots:
        k.sphere(1.0, (x, fy(x, z), z), "#fffaf4", scale=(0.17, t + 0.045, 0.17), rough=0.85)
    for a, b in (((-w0, 0.0), (-w1, h)), ((w0, 0.0), (w1, h)), ((-w0, 0.0), (w0, 0.0))):         # 도톰한 단
        _stube(k, [(a[0], 0, a[1]), ((a[0] + b[0]) / 2, 0, (a[1] + b[1]) / 2), (b[0], 0, b[1])], [0.065] * 3, PINK_DK, 4, sides=14, rough=0.9)


def lg_c_bag(k):
    """네모난 도시락을 싼 분홍 물방울 보자기가 풀리며 (1 -> 14 뒤 멈춤) 콩떡 다섯이 보임."""
    HX, HY, H = 1.72, 1.36, 2.15
    _box_b(k, (2 * HX - 0.10, 2 * HY - 0.10, 0.20), (0, 0, 0.16), PINK_DK, 0.08)
    # 나무 도시락 상자
    _box_b(k, (2 * HX - 0.34, 2 * HY - 0.34, 0.50), (0, 0, 0.50), WOOD, 0.07)
    _box_b(k, (2 * HX - 0.56, 2 * HY - 0.56, 0.20), (0, 0, 0.72), "#f7ecd2", 0.06)
    for sx, sy, dx, dy in ((0, 1, 2 * HX - 0.30, 0.16), (0, -1, 2 * HX - 0.30, 0.16), (1, 0, 0.16, 2 * HY - 0.30), (-1, 0, 0.16, 2 * HY - 0.30)):
        _box_b(k, (dx, dy, 0.30), (sx * (HX - 0.23), sy * (HY - 0.23), 0.80), WOOD_HI, 0.05)
    D = [(-1.02, 0.52, 1.22), (0.0, 0.66, 1.22), (1.02, 0.52, 1.22), (-0.52, 0.22, 1.98), (0.52, 0.22, 1.98)]
    for i, (u, y, z) in enumerate(D):
        d = _pivot(k, "duk", (-u, y, z), lambda q: _duk(q, (0, 188, -8, 10, 172)[i]))
        _keys(d, "scale", [(1, (0.7,) * 3), (5, (0.7,) * 3), (8 + i % 3, (0.92,) * 3), (10 + i % 3, (1.09,) * 3), (12 + i % 3, (1.0,) * 3), (15, (1.0,) * 3)], "LINEAR")
        q0 = (-0.75 * u, 0.4 * y, 1.10 + 0.7 * (z - 1.22))
        _keys(d, "location", [(1, q0), (5, q0), (8 + i % 3, (-u, y, z)), (15, (-u, y, z))], "LINEAR")
    T = [0, 0, 0.04, 0.12, 0.26, 0.45, 0.66, 0.85, 0.98, 1.04, 1.03, 1.0, 0.99, 1.0, 1.0]
    #      방향  반폭  깊이  위길이 처음 접힘  끝 아래각  끝 위각  끝 길이(아래, 위)
    for a, w, r, L, c0, A, C1, s0, s1 in ((0, HX, HY, HY * 1.03, 80, 86, 8, 0.50, 0.95), (180, HX, HY, HY * 1.03, 80, 14, 4, 1.0, 1.0),
                                          (90, HY, HX, HX * 1.03, 82, 80, 48, 0.42, 0.72), (270, HY, HX, HX * 1.03, 82, 80, 48, 0.42, 0.72)):
        dl = [(x * w, z) for z, X in ((0.42, (-0.72, -0.24, 0.24, 0.72)), (1.06, (-0.48, 0.0, 0.48)), (1.70, (-0.72, -0.24, 0.24, 0.72))) for x in X]
        du = [(x * w, z * L) for z, X in ((0.22, (-0.48, 0.0, 0.48)), (0.58, (-0.17, 0.17))) for x in X]
        keep = []

        def fold(q):
            _cloth(q, w, w, H, dl)
            keep.append(_pivot(q, "up", (0, 0, H), lambda e: _cloth(e, w, 0.06, L, du)))
        R = math.radians(a)
        ho = _pivot(k, "fl", (-r * math.sin(R), r * math.cos(R), 0.20), lambda q: keep.append(_pivot(q, "h", (0, 0, 0), fold)), rot=(0, 0, a))
        up, lo = keep
        _keys(lo, "rotation_euler", [(f + 1, (-A * t, 0, 0)) for f, t in enumerate(T)], "LINEAR", deg=True)
        _keys(lo, "scale", [(f + 1, (1, 1, 1 - (1 - s0) * min(1, t))) for f, t in enumerate(T)], "LINEAR")
        # 윗자락이 먼저 풀림
        T2 = [0, 0.03, 0.14, 0.32, 0.54, 0.74, 0.90, 1.0, 1.05, 1.05, 1.02, 1.0, 0.99, 1.0, 1.0]
        _keys(up, "rotation_euler", [(f + 1, (c0 + (C1 - c0) * t, 0, 0)) for f, t in enumerate(T2)], "LINEAR", deg=True)
        _keys(up, "scale", [(f + 1, (1, 1, (1 - (1 - s1) * min(1, t)) / (1 - (1 - s0) * min(1, T[f])))) for f, t in enumerate(T2)], "LINEAR")

    def knot(q):
        q.sphere(1.0, (0, 0, 0), PINK_DK, scale=(0.40, 0.36, 0.30), rough=0.9)
        for s in (1, -1):
            O = _closed([(s * 0.10, 0.0), (s * 0.55, 0.42), (s * 1.10, 0.62), (s * 1.28, 0.30), (s * 0.95, 0.0), (s * 0.45, -0.18)], 6)
            _puffy(q, O, (s * 0.72, 0.18), 0.17, PINK, 0.9)
            for x, z in ((0.62, 0.16), (1.00, 0.34)):
                q.sphere(1.0, (s * x, 0, z), "#fffaf4", scale=(0.12, 0.215 - 0.05 * (x > 0.8), 0.12), rough=0.85)
    kn = _pivot(k, "knot", (0, 0, 2.78), knot)
    _keys(kn, "scale", [(1, (1, 1, 1)), (2, (1.18, 1.1, 0.92)), (3, (0.8, 0.9, 1.1)), (4, (0.35, 0.5, 0.6)), (5, (0, 0, 0)), (15, (0, 0, 0))], "LINEAR")


# ================================================================== 떡잎 나란히
def lg_c_leaf(k):
    """왼쪽 깃발의 떡잎과 오른쪽 몽실이 머리의 떡잎이 다가와 나란히 섬 (1 -> 16 뒤 멈춤, 12 에 둘 다 톡)."""
    T = [0.80, 0.70, 0.59, 0.47, 0.35, 0.24, 0.14, 0.06, 0.01, -0.03, -0.02, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
    B = [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1.0, 1.18, 1.52, 1.48, 1.38, 1.42, 1.42]

    def flag(q):
        _pivot(q, "pole", (1.42, -0.10, 0), lambda e: _crisp(_lathe(e, [(0, -1.0), (0.13, -1.0), (0.13, 6.55), (0, 6.60)], WOOD, sides=28, rough=0.8), 40))
        q.sphere(0.24, (1.42, -0.10, 6.72), GOLD, rough=0.35)
        O = [(1.36 - 2.74 * i / 24, 6.25 + 0.05 * math.sin(TAU * i / 24)) for i in range(25)] + [(-1.38 + 2.74 * i / 24, 2.35 + 0.10 * math.sin(TAU * i / 24)) for i in range(25)]
        _extr(q, O, -0.09, 0.09, CREAM, 0.04, 0.9)
        for a, b in ((6.02, 0.0), (2.62, 0.0)):
            _bevel(_plate(q, 2.62, 0.22, 0.10, LEAF, 0.0, 0.10, a, 0.10, 0.9), 0.03)
    f = _pivot(k, "flag", (1.52, 0, 0), flag)
    _keys(f, "location", [(i + 1, (1.70 + 4.2 * t, 0, 0)) for i, t in enumerate(T)], "LINEAR")
    SM = 2.45
    head = _pivot(k, "head", (-1.42, -0.9, 0), lambda q: _pivot(q, "m", (0, 0, 3.42 - 1.67 * SM), _mong, scale=SM))
    _keys(head, "location", [(i + 1, (-1.52 - 4.6 * t, -0.9, 0.55 * abs(math.sin(math.pi * 2.0 * max(0.0, t))))) for i, t in enumerate(T)], "LINEAR")   # 화면 오른쪽에서 통통 뛰어 들어옴
    sz = 0.1 * SM / 0.34                                     # 몽실이 떡잎과 같은 크기
    s = _pivot(k, "sp", (0, 0.24, 3.42), _sprout, scale=sz)
    s.parent = f
    _keys(s, "scale", [(i + 1, (sz * b,) * 3) for i, b in enumerate(B)], "LINEAR")
    for ob in head.children_recursive:
        if ob.name.startswith("lf"):                          # 깃발 그림처럼 잎 앞면이 보이게
            t = 1 if ob.location.x > 0 else -1
            ob.rotation_mode = "XYZ"
            ob.rotation_euler = [math.radians(a) for a in (-50, -t * 20, -t * 10)]
        if ob.name.startswith("sprout"):
            _keys(ob, "scale", [(i + 1, (b,) * 3) for i, b in enumerate(B)], "LINEAR")


# ================================================================== 맞닿은 손
def _pawarm(k):
    """몽실이 앞발 (발바닥 = 원점, 발끝은 화면 왼쪽 앞, 다리는 오른쪽 위로 길게). 몬스터 창의 발과 털 뭉치를 그대로 씀."""
    def leg(q):
        c, r = (0, 0, 6.6), (2.35, 2.35, 8.0)
        M._ball(q, c, r, M.BASE, 0.95, seg=56)
        M._clumps(q, M._coat(c, r, 2.7, 1.2, lambda u: r[2] * u[2] + c[2] > 2.6, 31, 0.42, (0, 0, -1), step=0.42), seed=32)
    _pivot(k, "paw", (0, 0, 0), lambda q: M._paw(q, 0.45, 1.1), rot=(0, 0, -52), scale=0.52)
    _pivot(k, "leg", (-0.22, 0, 0.66), leg, rot=(4, -36, 0), scale=0.50)


def lg_c_hand(k):
    """할머니 손(화면 왼쪽)과 몽실이 앞발(오른쪽)이 다가와 (9 에 닿음) 살포시 포개짐 (1 -> 14 뒤 멈춤)."""
    def gm(q):                                                # 손바닥이 위를 보는 손: 손끝 -x (화면 오른쪽)
        B = []
        for j in range(13):
            u = j / 12.0
            w = 0.46 + 0.20 * _ease(u * 1.6)
            B += [(1.55 - 1.85 * u, (-1 + 2 * i / 8) * w, -0.05 * math.sin(math.pi * u), 0.32, 0.30, 0.27) for i in range(9)]
        for y, L in ((-0.72, 0.95), (-0.25, 1.22), (0.23, 1.16), (0.68, 0.86)):
            B += [(-0.28 - L * j / 14, y * (1 + 0.05 * j / 14), 0.02 + 0.34 * (j / 14.0) ** 2, 0.22, 0.215, 0.21) for j in range(15)]
        B += [(0.95 - 0.95 * j / 12, -0.62 - 0.40 * math.sin(math.pi * 0.6 * j / 12), 0.10 + 0.62 * _ease(j / 12.0), 0.23, 0.22, 0.22) for j in range(13)]
        _blob(q, B, SKIN_OLD, voxel=0.045, smooth=18, rough=0.65)
        _pivot(q, "w", (1.72, 0, 0), lambda e: _armup(e, "#9ccc5c", CREAM, 4.4, 0.66), rot=(0, -90, 0))
    Zc = 3.35
    a = _pivot(k, "gm", (0, 0, Zc), lambda q: _pivot(q, "t", (0, 0, 0), gm, rot=(20, 6, 0)), scale=1.25)
    b = _pivot(k, "paw", (0, 0, Zc), _pawarm)
    T = [1.0, 0.95, 0.83, 0.67, 0.49, 0.31, 0.16, 0.06, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
    D = [0, 0, 0, 0, 0, 0, 0, 0, 0, -0.10, -0.13, -0.08, -0.05, -0.06, -0.06]
    _keys(a, "location", [(i + 1, (0.30 + 3.6 * t, 0, Zc - 0.30 - 0.5 * t + d)) for i, (t, d) in enumerate(zip(T, D))], "LINEAR")
    _keys(b, "location", [(i + 1, (0.52 - 3.9 * t, 0.10, Zc + 0.06 + 1.3 * math.sin(math.pi * min(1, t)) * 0.8 + 0.5 * t + 1.25 * d)) for i, (t, d) in enumerate(zip(T, D))], "LINEAR")


# ================================================================== 망원경
def lg_c_scope(k):
    """망원경 둥근 시야 속에서 멀리 몽실이가 앞발을 흔듦 (48 반복)."""
    Zc, R = 3.50, 2.72

    def rim(q):
        _ring(q, [(R + 0.02, -0.5), (R + 0.26, -0.5), (R + 0.30, -0.42), (R + 0.30, 0.95), (R + 0.22, 1.06), (R + 0.06, 1.06), (R + 0.02, 0.98)], GOLD, rough=0.35)
        _pivot(q, "band", (0, 0.20, 0), lambda e: e.torus(R + 0.29, 0.11, (0, 0, 0), GOLD_DK, seg=112, ring=14, rough=0.35), rot=(90, 0, 0))
        _ring(q, [(R - 0.18, -0.40), (R + 0.06, -0.40), (R + 0.06, 0.72), (R - 0.06, 0.78), (R - 0.18, 0.66)], "#4a3226", rough=0.7)
        _pivot(q, "sky", (0, 0, 0), lambda e: _crisp(_lathe(e, [(0, -0.80), (R + 0.1, -0.80), (R + 0.1, -0.46), (0, -0.46)], SKYB, sides=112, rough=0.95, emit=0.25), 40), rot=(-90, 0, 0))
    _pivot(k, "rim", (0, 0, Zc), rim)
    r = R - 0.10

    def seg(fz, y0, y1, col):                                 # 원 안의 언덕
        U = [-r + 2 * r * i / 60 for i in range(61)]
        top, bot = [], []
        for u in U:
            c = math.sqrt(max(0.0, r * r - u * u))
            t = min(c, fz(u))
            if t > -c + 0.02:
                top.append((-u, Zc + t))
                bot.append((-u, Zc - c))
        _extr(k, top + bot[::-1], y0, y1, col, 0.02, 0.95)
    seg(lambda u: 0.35 + 0.50 * math.cos(1.1 * u + 1.0), -0.44, -0.32, "#cfcaf0")
    seg(lambda u: -0.45 + 0.22 * math.sin(1.5 * u), -0.26, -0.14, "#a9d66f")
    seg(lambda u: -1.25 + 0.12 * math.cos(1.7 * u + 0.5), -0.08, 0.04, "#8cc152")
    for u, z in ((-1.65, 1.35), (1.50, 1.62)):                # 구름
        _pivot(k, "cl", (-u, -0.30, Zc + z), lambda q: _blob(q, [(0, 0, 0, 0.36, 0.08, 0.22), (0.34, 0, -0.06, 0.26, 0.07, 0.16), (-0.34, 0, -0.06, 0.26, 0.07, 0.16)], "#ffffff", voxel=0.03, smooth=5, rough=0.95, emit=0.15))
    m = _pivot(k, "mong", (0, 0.55, Zc - 1.75), lambda q: _mong(q, "lg_mong_wave"), scale=1.22)


# ================================================================== 하늘에서 본 줄
def lg_c_line(k):
    """하늘에서 본 길드 집과 굽이굽이 줄. 사람이 하나씩 늘어 길어짐 (1 -> 40 뒤 멈춤)."""
    _bevel(_plate(k, 5.95, 6.95, 0.30, "#7fb24a", 0, -0.10, 3.50, 0.34, 0.95), 0.06)
    _bevel(_plate(k, 5.70, 6.70, 0.10, "#a5d468", 0, 0.09, 3.50, 0.26, 0.95), 0.03)
    # 굽은 길 (u, z): 집 앞에서 아래로
    W = [(0.0, 5.00)]
    rows = (4.35, 3.32, 2.29, 1.26)
    for i, z in enumerate(rows):
        s = 1 if i % 2 == 0 else -1
        if i == 0:
            W += [(0.35, 4.45), (1.0, z)]
        W += [(s * 1.75, z), (s * 2.28, z - 0.50), (s * 1.75, z - 1.03)] if i < 3 else [(-1.0, z), (-2.2, z - 0.12)]
    W = [(0.0, 5.05), (0.05, 4.62), (0.55, 4.36), (1.75, 4.32), (2.28, 3.82), (1.75, 3.32), (0, 3.32), (-1.75, 3.32), (-2.28, 2.80), (-1.75, 2.29), (0, 2.29), (1.75, 2.29), (2.28, 1.78), (1.75, 1.26), (0, 1.26), (-1.60, 1.26), (-2.30, 0.95), (-2.36, 0.42)]
    P = _curve([(u, 0.0, z) for u, z in W], 14)
    ob = _stube(k, [(-u, 0, z) for u, z in W], [0.40] * len(W), "#f2dfae", 14, sides=24, rough=0.95)
    ob.scale = (1, 0.52, 1)
    # 위에서 본 집: 지붕 두 면, 떡잎 깃발
    _box_b(k, (2.5, 0.8, 1.55), (0, 0.45, 5.86), WOOD_DK, 0.06)
    for s, c in ((1, "#c98a4c"), (-1, "#b0733a")):
        _pivot(k, "roof", (0, 1.20, 5.90), lambda q: _box_b(q, (2.95, 0.16, 1.05), (0, 0, s * 0.52), c, 0.05), rot=(s * 24, 0, 0))
    _stube(k, [(1.5, 1.22, 5.90), (0, 1.24, 5.90), (-1.5, 1.22, 5.90)], [0.12] * 3, WOOD_DK, 4, sides=18, rough=0.8)
    _pivot(k, "sp", (0, 1.52, 5.42), _sprout, scale=0.60)
    for u, z, r in ((-2.35, 6.15, 0.46), (2.32, 6.25, 0.50), (-2.30, 4.60, 0.40), (2.42, 5.15, 0.32)):
        _pivot(k, "tree", (-u, 0.35, z), lambda q: _blob(q, [(0, 0, 0, r, 0.36, r)] + [(0.62 * r * math.cos(TAU * i / 6), 0, 0.62 * r * math.sin(TAU * i / 6), 0.52 * r, 0.26, 0.52 * r) for i in range(6)], "#5f9a3a", voxel=0.045, smooth=5, rough=0.95))
    # 줄 선 사람 (위에서 본 어깨와 머리)
    D = [0.0]
    for a, b in zip(P, P[1:]):
        D.append(D[-1] + math.hypot(b[0] - a[0], b[2] - a[2]))
    N, st = 41, 0.10
    gap = (D[-1] - st - 0.12) / (N - 1)
    CL = ("#e0634f", "#4f8fd0", "#f0b83e", "#9a6fc8", "#3fa58c", "#ef8fb0", "#f3f0e6")
    HR = ("#4a3226", "#2d2a3a", "#8a5a34", "#c9a24a", "#6b3a2a")
    for i in range(N):
        d = st + gap * i
        j = max(1, next((q for q, v in enumerate(D) if v >= d), len(D) - 1))
        t = (d - D[j - 1]) / max(1e-6, D[j] - D[j - 1])
        a, b = P[j - 1], P[j]
        u, z = a[0] + (b[0] - a[0]) * t, a[2] + (b[2] - a[2]) * t
        an = math.degrees(math.atan2(-(b[2] - a[2]), -(b[0] - a[0])))      # 앞사람 쪽

        def man(q, i=i):
            q.sphere(1.0, (0, 0, 0), CL[i * 3 % 7], scale=(0.145, 0.15, 0.235), rough=0.8)
            q.sphere(1.0, (0, 0.17, 0), HR[i * 2 % 5], scale=(0.150, 0.14, 0.150), rough=0.8)
        p = _pivot(k, "man", (-u, 0.34, z), man, rot=(0, an, 0))
        f = round(i * 37 / 40)
        if f >= 1:
            _keys(p, "scale", [(1, (0.0,) * 3)] + ([(f, (0.0,) * 3)] if f > 1 else []) + [(f + 1, (0.7,) * 3), (f + 2, (1.22,) * 3), (f + 3, (1.0,) * 3), (45, (1.0,) * 3)], "LINEAR")


# ================================================================== 건초 더미에 거꾸로
def lg_c_fall(k):
    """건초 더미에 거꾸로 박혀 버둥거리는 황금 길드장의 두 다리, 앞에 떨어진 금빛 투구 (48 반복)."""
    R = random.Random(5)
    B = [(0, -0.2, 0.55, 2.55, 1.6, 0.95), (0, -0.2, 1.35, 1.95, 1.3, 0.95), (0.1, -0.2, 2.05, 1.30, 1.0, 0.75)]
    B += [(2.3 * math.cos(a), 0.9 * math.sin(a) - 0.2, 0.35, 0.55, 0.5, 0.42) for a in [TAU * i / 14 for i in range(14)]]
    ob = _blob(k, B, "#eec65a", voxel=0.08, smooth=5, rough=0.95)
    _paint(ob, lambda x, y, z: _ramp([(0, "#c4933a"), (0.5, "#eec65a"), (1, "#ffe596")], 0.25 + 0.20 * z + 0.16 * math.sin(6 * x + 9 * z) * math.cos(4 * x - 5 * z)), rough=0.95)
    for i in range(46):                                       # 굵은 지푸라기
        a, h = R.uniform(-1.25, 1.25), R.uniform(0.15, 2.35)
        w = 2.65 * math.sqrt(max(0.05, 1 - (h / 2.95) ** 2))
        x, y = w * math.sin(a), 1.62 * (w / 2.65) * math.cos(a) - 0.28
        t, L = R.uniform(-70, 70), R.uniform(0.35, 0.60)
        _pivot(k, "st", (x, y, h), lambda q: _stube(q, [(0, 0, -L), (0, 0.10, 0), (0, 0, L)], [0.055, 0.075, 0.055], R.choice(("#ffe08a", "#d9a945", "#f6d470")), 4, sides=12, rough=0.95), rot=(0, t, -math.degrees(a)))

    def leg(q, s):                                            # 엉덩이 = 원점, 위로 뻗은 다리
        _pivot(q, "th", (0, 0, 0), lambda e: _lathe(e, [(0, -0.6), (0.44, -0.6), (0.47, 0.1), (0.43, 1.05), (0.30, 1.22), (0, 1.25)], CRIM, sides=40, rough=0.85))
        kn = _pivot(q, "kn", (0, 0, 1.22), lambda e: (
            e.sphere(1.0, (0, 0.05, 0), GOLD_HI, scale=(0.44, 0.44, 0.40), rough=0.3),
            _lathe(e, [(0, 0.05), (0.33, 0.10), (0.44, 0.30), (0.45, 0.62), (0.38, 1.02), (0.40, 1.12), (0.47, 1.16), (0.47, 1.30), (0.38, 1.34), (0, 1.36)], GOLD, sides=44, rough=0.3),
            _blob(e, [(0, 0.02 + 0.62 * j / 7, 1.55 + 0.03 * j, 0.37 - 0.004 * j * j, 0.30, 0.27) for j in range(8)] + [(0, -0.12, 1.50, 0.36, 0.30, 0.30)], GOLD_DK, voxel=0.045, smooth=6, rough=0.35)))
        return kn
    for s in (1, -1):
        keep = []
        h = _pivot(k, "leg", (s * 0.62, -0.05, 2.45), lambda q: keep.append(leg(q, s)))
        ph = 0.0 if s > 0 else math.pi
        _keys(h, "rotation_euler", [(1 + 2 * i, (-14 + 20 * math.sin(TAU * i / 8 + ph), s * (13 + 5 * math.sin(TAU * i / 12)), 0)) for i in range(25)], "LINEAR", cyc=True, deg=True)
        _keys(keep[0], "rotation_euler", [(1 + 2 * i, (28 + 26 * math.sin(TAU * i / 8 + ph + 1.1), 0, -s * 32)) for i in range(25)], "LINEAR", cyc=True, deg=True)

    def helm(q):                                              # 금빛 투구 (앞 = +y)
        _crisp(_lathe(q, [(0.80, 0), (0.86, 0.0), (0.88, 0.10), (0.84, 0.18), (0.82, 0.55), (0.70, 0.95), (0.42, 1.24), (0, 1.34)], GOLD, sides=56, rough=0.3), 50)
        _crisp(_lathe(q, [(0, 0.06), (0.80, 0.06), (0.80, 0.02), (0, 0.02)], "#5a3a1a", sides=56, rough=0.9), 40)
        _stube(q, [(0.83 * math.sin(a), 0.83 * math.cos(a), 0.52) for a in [math.radians(-42 + 7 * i) for i in range(13)]], [0.125] * 13, "#4a2f18", 4, sides=24, rough=0.8)   # 둥근 면을 따라 휜 눈구멍
        _stube(q, [(0, 0.45, 1.20), (0, 0.15, 1.62), (0, -0.45, 1.66), (0, -1.0, 1.20), (0, -1.15, 0.60)], [0.12, 0.22, 0.25, 0.20, 0.08], CRIM, 8, sides=22, rough=0.85)
    p = _pivot(k, "helm", (1.62, 1.80, 0.10), helm, rot=(0, 14, 24))
    _keys(p, "rotation_euler", [(1 + 4 * i, (0, 14 + 4 * math.sin(TAU * i / 6), 24)) for i in range(13)], "LINEAR", cyc=True, deg=True)


# ------------------------------------------------------------------ 목록
NAMES = ("lg_c_size lg_c_rps lg_c_rps2 lg_c_poster lg_c_bag lg_c_leaf lg_c_lv lg_c_map lg_c_hand lg_c_scope lg_c_line lg_c_fall").split()


def _build(name):
    fn = G._clean(globals()[name])

    def b(k):
        fn(k)
    b.__doc__ = fn.__doc__
    return b


BUILDERS = {n: _build(n) for n in NAMES}
SIZES = {n: dict(size=(6.0, 4.0, 7.0)) for n in NAMES}

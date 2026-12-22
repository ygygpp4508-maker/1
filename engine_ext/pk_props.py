# -*- coding: utf-8 -*-
"""28편 "해적왕의 보물 상자" 소품. 전부 직접 모델링 (2026-12, 상업용 OK).
완전 오리지널: 실제 게임·애니·영화·상표의 해적, 깃발, 로고를 닮지 않은 창작 소품 (무늬는 직접 만든 파도와 별). 쪽지 글씨는 Nanum Pen Script (OFL).

gp_props.py 와 같은 방식: kingdom_props 끝에서 BUILDERS / SIZES 에 합쳐 proplib 에서 쓴다 (pk_props_install.py).
바닥 z = 0, 앞 = +y (카메라 쪽), 캐릭터 키 약 5. 앞에서 보면 +x 가 화면 왼쪽.
키프레임은 장면 첫 프레임 = 1 기준. 늦추려면 props 의 delay 또는 shift_keys(root, n).

반짝임(z-fighting) 방지: 겹치는 부품은 0.04 이상 띄우거나 둥근 면으로 만든다. 쪽지 글씨는 종이 그림에 함께 그려 겹칠 면이 없다.
가는 선·촘촘한 무늬·반투명 재질 없음. 사라짐은 크기 0.
"""
import math
import os
import random

import gp_props as P
import mu_raft as MU
import tw_props as T

_tube, _plate, _prism, _lathe, _mesh, _round_rect = P._tube, P._plate, P._prism, P._lathe, P._mesh, P._round_rect
_keys, _pivot, _cyc, _sin, _ease = P._keys, P._pivot, P._cyc, P._sin, P._ease
_puff_star, _spark_shape, _spline = P._puff_star, P._spark_shape, MU._spline
shift_keys = T.shift_keys
TAU = 2 * math.pi
HERE = os.path.dirname(os.path.abspath(__file__))

# ------------------------------------------------------------------ 색
NAVY, NAVY_LT, NAVY_DK = "#27446e", "#32568a", "#1a2f50"
GOLD, GOLD_HI, GOLD_DK = "#f2b63a", "#ffe08a", "#c98a24"
WAVE, FOAM = "#86d3df", "#f4fbff"
WOOD, WOOD_LT, WOOD_DK, WOOD_IN = "#9c6638", "#b98149", "#70452a", "#52331f"
PAPER, PAPER_EDGE = "#ecd097", "#c79a56"
STONE, STONE_LT, STONE_DK = "#66788c", "#7f93a6", "#4a5a6d"
SEA, SEA_LT, SEA_DK = "#1f6f9c", "#3f9cc4", "#0f3f63"
CREAM = "#fff0d2"
IRON = "#59606e"


# ------------------------------------------------------------------ 도우미
def _crisp(ob, deg=40):
    """매끈한 면은 부드럽게, 꺾인 모서리는 또렷하게."""
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(0.0) < math.radians(deg)
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def _bevel(ob, w=0.03):
    md = ob.modifiers.new("bevel", "BEVEL")
    md.width, md.segments, md.limit_method, md.angle_limit = w, 2, "ANGLE", math.radians(40)
    md.harden_normals = True
    return ob


def _arch(k, a, b, a2, b2, x0, x1, color, cy=0.0, t0=0.0, t1=math.pi, n=40, rough=0.6, bevel=0.03):
    """x 방향으로 뻗은 반원통 껍질 조각. (a, b) = 바깥 반지름(y, z), (a2, b2) = 안쪽."""
    m = max(3, int(n * (t1 - t0) / math.pi))
    V, F = [], []
    for x in (x0, x1):
        for p, q in ((a, b), (a2, b2)):
            for i in range(m + 1):
                t = t0 + (t1 - t0) * i / m
                V.append((x, cy + p * math.cos(t), q * math.sin(t)))
    s = m + 1
    O0, I0, O1, I1 = 0, s, 2 * s, 3 * s
    for i in range(m):
        F += [(O0 + i, O0 + i + 1, O1 + i + 1, O1 + i), (I0 + i, I0 + i + 1, I1 + i + 1, I1 + i),
              (O0 + i, O0 + i + 1, I0 + i + 1, I0 + i), (O1 + i, O1 + i + 1, I1 + i + 1, I1 + i)]
    for i in (0, m):
        F.append((O0 + i, O1 + i, I1 + i, I0 + i))
    ob = _crisp(_mesh(k, V, F, color, rough))
    return _bevel(ob, bevel) if bevel else ob


def _curl(k, x, y, z, s, color, r=0.085):
    """도톰한 파도 무늬 하나 (폭 약 1.6 s, 높이 0.8 s, 정면)."""
    pts = [(-0.86, 0.0), (-0.5, 0.1), (-0.18, 0.38), (0.12, 0.66), (0.45, 0.72), (0.68, 0.5), (0.6, 0.24), (0.38, 0.22), (0.32, 0.4)]
    C = _spline([(x - s * a, y, z + s * b) for a, b in pts], 6)
    n = len(C) - 1
    _tube(k, C, [r * s * (0.35 + 0.65 * min(1, i / (0.3 * n), (n - i) / (0.18 * n))) for i in range(n + 1)], color, sides=14, rough=0.45)


def _img_mat(name):
    def make(nt):
        import bpy
        bs = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        im = nt.nodes.new("ShaderNodeTexImage")
        im.image = bpy.data.images.load(os.path.join(HERE, "pk_tex", name + ".png"), check_existing=True)
        im.interpolation, im.extension = "Cubic", "EXTEND"
        nt.links.new(im.outputs["Color"], bs.inputs["Base Color"])
        bs.inputs["Roughness"].default_value = 0.9
        bs.inputs["Specular IOR Level"].default_value = 0.1
    return MU._nodemat(("pk", "tex_" + name), make)


def _paper(k, W, H, front, back, amp=0.1, th=0.08, z0=0.0, nx=72, seed=4, bend=0.0):
    """구김 있는 종이 한 장 (아래 가운데 원점, 앞 +y). front / back = pk_tex 그림 이름. 양쪽 다 그쪽에서 바로 읽힘."""
    r = random.Random(seed)
    nz = max(6, int(nx * H / W))
    folds = []
    for i in range(6):
        a = TAU * (i + r.random() * 0.8) / 12
        folds.append((math.cos(a), math.sin(a), W * r.uniform(0.3, 0.62), r.random(), r.uniform(0.4, 1.0)))
    sm = sum(f[4] for f in folds)

    def hgt(x, z):
        h = 0.0
        for c, s, L, ph, w in folds:
            q = ((x * c + z * s) / L + ph) % 1.0
            h += w * (abs(2 * q - 1) * 2 - 1)
        return amp * h / sm * 1.6 + bend * (x / W * 2) ** 2

    def rim(t, sd):
        return 0.008 * W * (math.sin(5.1 * t + sd) + 0.6 * math.sin(11.7 * t + 2.3 * sd))
    V, F, M, UV = [], [], [], []
    for sg in (1, -1):
        for j in range(nz + 1):
            for i in range(nx + 1):
                u, v = i / nx * 2 - 1, j / nz * 2 - 1
                g = 1 - 0.035 * (abs(u) ** 10) * (abs(v) ** 10) * 2                        # 네 귀는 살짝 둥글게
                x = W / 2 * u * g + (rim(v * 3, 1.0 if u > 0 else 3.0) * abs(u) ** 6)
                z = H / 2 * v * g + (rim(u * 3, 5.0 if v > 0 else 7.0) * abs(v) ** 6)
                V.append((x, hgt(x, z) + sg * th / 2, z0 + H / 2 + z))
                UV.append((0.5 - sg * u / 2, 0.5 + v / 2))
    s, B = nx + 1, (nx + 1) * (nz + 1)
    for j in range(nz):
        for i in range(nx):
            a = j * s + i
            F += [(a, a + 1, a + s + 1, a + s), (B + a, B + a + s, B + a + s + 1, B + a + 1)]
            M += [1, 2]
    for i in range(nx):
        for a in (i, nz * s + i):
            F.append((a, a + 1, B + a + 1, B + a))
            M.append(0)
    for j in range(nz):
        for a in (j * s, j * s + nx):
            F.append((a, a + s, B + a + s, B + a))
            M.append(0)
    ob = _mesh(k, V, F, PAPER_EDGE, 0.9, mats=M, extra=[(PAPER, 0.9, 0.0), (PAPER, 0.9, 0.0)])
    _crisp(ob, 60)
    ob.data.materials[1], ob.data.materials[2] = _img_mat(front), _img_mat(back)
    lay = ob.data.uv_layers.new(name="uv")
    for lp in ob.data.loops:
        lay.data[lp.index].uv = UV[lp.vertex_index]
    return ob


# ================================================================== 해적왕의 상자
CW, CD, CB = 5.0, 3.0, 1.95                     # 폭, 깊이, 몸통 높이 (뚜껑까지 3.2)
CC = CD / 2


def _chest_body(k):
    k.box((CW - 0.6, CD - 0.7, 0.2), (0, 0, 0.15), NAVY_DK, bevel=0.0, rough=0.9)
    for s in (-1, 1):
        k.box((CW - 0.5, 0.12, CB - 0.3), (0, s * (CC - 0.21), CB / 2 + 0.02), WOOD_IN, rough=0.9, bevel=0.0)
        k.box((0.12, CD - 0.56, CB - 0.36), (s * (CW / 2 - 0.21), 0, CB / 2 + 0.03), WOOD_IN, rough=0.9, bevel=0.0)
        k.box((CW - 0.36, 0.18, CB - 0.44), (0, s * (CC - 0.09), CB / 2), NAVY, rough=0.6, bevel=0.03)                 # 남색 앞뒤 판
        k.box((0.18, CD - 0.32, CB - 0.44), (s * (CW / 2 - 0.09), 0, CB / 2), NAVY, rough=0.6, bevel=0.03)
        for z, h in ((0.19, 0.3), (CB - 0.18, 0.26)):                                                          # 위아래 나무 테
            k.box((CW - 0.2, 0.3, h), (0, s * (CC - 0.08), z), WOOD_LT if z > 1 else WOOD, rough=0.7, bevel=0.05)
            k.box((0.3, CD - 0.44, h), (s * (CW / 2 - 0.08), 0, z), WOOD_LT if z > 1 else WOOD, rough=0.7, bevel=0.05)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.box((0.44, 0.44, CB + 0.02), (sx * (CW / 2 - 0.1), sy * (CC - 0.1), CB / 2 + 0.01), GOLD_DK, rough=0.35, bevel=0.06)
            for z in (0.36, CB - 0.36):
                k.sphere(1.0, (sx * (CW / 2 - 0.1), sy * (CC + 0.12), z), GOLD_HI, scale=(0.11, 0.06, 0.11), rough=0.3)
    for x in (1.42, 0.0, -1.42):                                                                              # 파도 무늬 셋
        _curl(k, x + 0.04, CC + 0.02, 0.56, 0.86, WAVE, 0.115)


def _chest_lid(k):
    """원점 = 뒤쪽 아래 경첩, 앞(+y)으로 CD."""
    a, b = CC, 1.16
    n = 6
    for i in range(n):                                                                                       # 둥근 널 여섯 장
        g = 0.012
        _arch(k, a, b, a - 0.245, b - 0.245, -CW / 2 + 0.12, CW / 2 - 0.12, (NAVY, NAVY_LT)[i % 2], CC, math.pi * i / n + g, math.pi * (i + 1) / n - g, n=48, bevel=0.025)
    _arch(k, a - 0.09, b - 0.09, a - 0.32, b - 0.32, -CW / 2 + 0.28, CW / 2 - 0.28, WOOD_IN, CC, 0.055, math.pi - 0.055, bevel=0)
    for s in (-1, 1):
        O = [(CC + (a - 0.165) * math.cos(math.pi * i / 40), max(0.13, (b - 0.165) * math.sin(math.pi * i / 40))) for i in range(41)]
        _prism(k, O, 0.2, NAVY, "yz", s * (CW / 2 - 0.27), rough=0.6)                                              # 옆 막음
        _arch(k, a + 0.09, b + 0.09, a - 0.04, b - 0.04, *sorted((s * (CW / 2 - 0.45), s * (CW / 2 + 0.05))), GOLD_DK, CC, 0.0, math.pi, n=56, rough=0.35, bevel=0.05)
        _arch(k, a + 0.07, b + 0.07, a - 0.04, b - 0.04, *sorted((s * 0.98, s * 1.36)), GOLD_DK, CC, 0.0, math.pi, n=56, rough=0.35, bevel=0.05)
    _pivot(k, "chest_star", (0, CD + 0.12, 0.12), lambda kk: (
        kk.cyl(0.6, 0.2, (0, 0, 0), GOLD_DK, rot=(90, 0, 0), sides=48, rough=0.35, bevel=0.05), _puff_star(kk, 0.5, 0.13, GOLD_HI, y=0.12, back=0.1, rough=0.3, emit=0.1)))


def _chest(k, note=False, ang=0.0):
    _chest_body(k)
    if ang or note:
        k.sphere(1.0, (0, 0, 0.42), "#7d2f45", scale=(2.1, 1.12, 0.5), rough=0.95)                                # 안에 깐 천
        for x, y, r in ((1.35, 0.3, 0.6), (-1.35, 0.35, 0.6), (1.2, -0.5, 0.6), (-1.25, -0.5, 0.6), (0, 0.5, 0.55)):
            k.sphere(1.0, (x, y, 0.62), "#69243a", scale=(r, r * 0.8, 0.42), rough=0.95)
    lid = _pivot(k, "chest_lid", (0, -CC, CB + 0.03), _chest_lid, rot=(ang, 0, 0))
    if note:
        _pivot(k, "chest_note", (0, -0.05, 1.02), lambda kk: _paper(kk, 1.75, 1.3, "note_plain_s", "note_plain_s", amp=0.05, th=0.05, nx=30, seed=8), rot=(38, 0, 6))
    return lid


OPEN = 104


def pk_chest(k):
    """해적왕의 상자 (폭 5, 깊이 3, 높이 3.2, 닫힘). 남색 판에 파도, 금빛 띠와 별 자물쇠."""
    _chest(k)


def pk_chest_open(k):
    """뚜껑이 삐걱 열림 (1->20, 뒤로 104도). 안에는 쪽지 하나뿐."""
    p = _chest(k, note=True)
    R = []
    for f in range(1, 28):
        t = (f - 1) / 19.0
        a = 7 * _ease(t / 0.28) + (OPEN - 7) * _ease((t - 0.22) / 0.78) if t <= 1 else OPEN + 2.6 * math.sin((f - 20) / 7.0 * math.pi) * (1 - (f - 20) / 7.0)
        R.append((f, (a, 0, 0)))
    _keys(p, "rotation_euler", R, "LINEAR", deg=True)


def pk_chest_opened(k):
    """열려 있는 빈 상자 (쪽지 없음, 멈춤)."""
    _chest(k, ang=OPEN)


def _kick(k, ang):
    st = {}

    def b(kk):
        def c(q):
            st["lid"] = _chest(q, ang=ang)
        _pivot(kk, "chest_in", (0, CC + 0.12, 0), c)
    p = _pivot(k, "chest_tip", (0, -CC - 0.12, 0), b)                                                         # 뒤쪽 아래 모서리를 축으로
    A = {1: 0, 2: 5.5, 3: 11, 4: 14.5, 5: 15.5, 6: 14, 7: 10, 8: 4.5, 9: 0, 10: 2.6, 11: 3.2, 12: 2.2, 13: 0.6, 14: 0}
    _keys(p, "rotation_euler", [(f, (a, 0, 0)) for f, a in A.items()], "LINEAR", deg=True)
    Y = {1: 0, 2: -0.1, 3: -0.22, 4: -0.3, 5: -0.33, 7: -0.33, 9: -0.3, 14: 0.0}
    _keys(p, "location", [(f, (0, -CC - 0.12 + y, 0)) for f, y in Y.items()], "LINEAR")
    if ang:
        L = {1: 0, 3: -7, 5: -10, 7: -4, 9: 5, 11: -3, 13: 1.5, 15: 0}
    else:
        L = {1: 0, 4: 0, 6: 6, 8: 11, 10: 3, 11: 0, 12: 2, 14: 0}
    _keys(st["lid"], "rotation_euler", [(f, (ang + a, 0, 0)) for f, a in L.items()], "LINEAR", deg=True)


def pk_chest_kick(k):
    """열린 빈 상자가 앞에서 걷어차여 덜컹 뒤로 기울었다 돌아옴 (1->14)."""
    _kick(k, OPEN)


def pk_chest_kick_closed(k):
    """닫힌 상자가 걷어차여 기울었다 돌아옴 (1->14, 뚜껑도 덜컹)."""
    _kick(k, 0.0)


# ================================================================== 함정
TW, TD = 8.0, 4.8


def _leaf(k, sg):
    """함정 덮개 한 짝: 원점 = 바깥쪽 끝 (경첩), 가운데로 뻗음. 윗면 z 0."""
    w = TW / 2 - 0.012
    k.box((w, TD - 0.1, 0.16), (-sg * w / 2, 0, -0.08), STONE, rough=0.85, bevel=0.03)
    for y in (-1, 1):
        k.box((w - 0.4, TD / 2 - 0.4, 0.12), (-sg * w / 2, y * (TD / 4 - 0.02), 0.0), STONE_LT, rough=0.85, bevel=0.04)          # 윗면 0.06


def _rim(k, h):
    for s in (-1, 1):
        k.box((TW + 1.1, 0.55, h), (0, s * (TD / 2 + 0.275), h / 2), STONE_DK, rough=0.85, bevel=0.06)
        k.box((0.55, TD + 0.02, h - 0.05), (s * (TW / 2 + 0.275), 0, (h - 0.05) / 2), STONE_DK, rough=0.85, bevel=0.06)
        for t in (-1, 1):
            k.sphere(1.0, (s * (TW / 2 + 0.27), t * (TD / 2 + 0.27), h), GOLD, scale=(0.17, 0.17, 0.08), rough=0.35)


def _whirl(k, rx, ry):
    """소용돌이 치는 물 (굵은 물거품 나선 셋, 48프레임에 한 바퀴)."""
    _lathe(k, [(0, -0.05), (0.97, -0.05), (1.0, 0.0), (0.97, 0.03), (0, 0.05)], SEA_DK, sides=96, rough=0.25, scale=(rx, ry, 1.0))

    def arms(kk):
        for i in range(3):
            C = [(q * math.cos(TAU * i / 3 + 2.6 * q), q * math.sin(TAU * i / 3 + 2.6 * q), 0.03) for q in (0.2 + 0.68 * j / 22 for j in range(23))]
            _tube(kk, C, [0.012 + 0.036 * math.sin(math.pi * j / 22) ** 0.7 for j in range(23)], (SEA_LT, FOAM, WAVE)[i], sides=12, rough=0.4, emit=0.1)
        kk.sphere(1.0, (0, 0, 0.06), "#04121f", scale=(0.16, 0.16, 0.06), rough=0.4)
    p = _pivot(k, "whirl_scale", (0, 0, 0), lambda kk: _pivot(kk, "whirl", (0, 0, 0), arms))
    p.scale = (rx, ry, 1.0)
    w = [o for o in k.root.children_recursive if o.name.startswith("whirl") and not o.name.startswith("whirl_scale")][-1]
    _keys(w, "rotation_euler", [(1, (0, 0, 0)), (49, (0, 0, 360))], "LINEAR", deg=True, cyc=True)


def pk_trap(k):
    """상자 앞 바닥의 함정 (폭 8, 깊이 4.8): 1->10 돌 덮개 두 짝이 양옆으로 확 열리고 어두운 구멍과 소용돌이 물. 바닥에 구멍을 뚫지 않아도 됨 (높이 0.34 돌 테 안에 구멍을 보여 줌)."""
    _rim(k, 0.34)
    k.box((TW + 0.1, TD + 0.1, 0.05), (0, 0, 0.03), "#06131f", rough=1.0, bevel=0.0)
    _pivot(k, "trap_water", (0, 0, 0.1), lambda kk: _whirl(kk, TW / 2 - 0.35, TD / 2 - 0.3))
    for sg in (1, -1):
        p = _pivot(k, "trap_leaf", (sg * (TW / 2 + 0.02), 0, 0.27), lambda kk, sg=sg: _leaf(kk, sg))
        S = []
        for f in range(1, 12):
            t = 0.0 if f < 3 else (f - 2) / 8.0
            s = max(0.0, 1 - min(1.0, t) ** 1.7)
            S.append((f, (s, 1, 1) if f < 10 else (0, 0, 0)))
        _keys(p, "scale", S, "LINEAR")
        _keys(p, "location", [(f, (sg * (TW / 2 + 0.02), 0, 0.27 + dz)) for f, dz in ((1, 0), (2, 0.05), (3, 0))], "LINEAR")


def pk_trap_deep(k):
    """진짜로 깊은 함정: 1->10 덮개 두 짝이 아래로 떨어지듯 열림, 물은 z -3.6. 세트 바닥에 8 x 4.8 구멍이 있을 때만 씀."""
    _rim(k, 0.2)
    for s in (-1, 1):
        k.box((TW + 0.6, 0.3, 5.0), (0, s * (TD / 2 + 0.16), -2.52), "#24384d", rough=0.95, bevel=0.0)
        k.box((0.3, TD + 0.02, 5.0), (s * (TW / 2 + 0.16), 0, -2.56), "#2b4259", rough=0.95, bevel=0.0)
    k.box((TW + 0.2, TD + 0.2, 0.2), (0, 0, -4.6), "#06131f", rough=1.0, bevel=0.0)
    _pivot(k, "trap_water", (0, 0, -3.6), lambda kk: _whirl(kk, TW / 2 + 0.05, TD / 2 + 0.05))
    for sg in (1, -1):
        p = _pivot(k, "trap_leaf", (sg * (TW / 2 - 0.02), 0, 0.06), lambda kk, sg=sg: _leaf(kk, sg))
        R = [(1, 0), (2, 1.5), (3, 0)] + [(3 + j, 97 * (j / 7.0) ** 1.8) for j in range(1, 8)] + [(12, 90), (14, 94), (16, 92)]
        _keys(p, "rotation_euler", [(f, (0, -sg * a, 0)) for f, a in R], "LINEAR", deg=True)


# ================================================================== 쪽지
def pk_note_big(k):
    """쪽지 클로즈업 판 (폭 8, 높이 6, 아래 가운데 원점, +y 를 봄): 굵은 붓글씨 "뒤를 봐"."""
    _paper(k, 8.0, 6.0, "note_front", "note_back", amp=0.16, th=0.1, nx=112)


def pk_note_back(k):
    """쪽지 뒷면 클로즈업 (폭 8, 높이 6, +y 를 봄): "돌아봐 줘서, / 고맙다" 두 줄."""
    _paper(k, 8.0, 6.0, "note_back", "note_front", amp=0.16, th=0.1, nx=112, seed=11)


def pk_note(k):
    """펼친 쪽지 (손 소품, 폭 1.6, 높이 1.2). 글씨 "뒤를 봐" 는 든 사람 쪽(-y), 바깥쪽(+y)은 빈 종이."""
    _paper(k, 1.6, 1.2, "note_plain_s", "note_front_s", amp=0.04, th=0.05, nx=32)


def pk_note_out(k):
    """펼친 쪽지 (손 소품): 글씨가 바깥쪽(+y, 카메라 쪽)을 봄. 카메라에 보여 줄 때."""
    _paper(k, 1.6, 1.2, "note_front_s", "note_plain_s", amp=0.04, th=0.05, nx=32)


def _ball(k, R, cz):
    import bmesh
    from mathutils import Vector
    r = random.Random(21)
    pl = [(Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized(), r.uniform(0.8, 0.95)) for _ in range(26)]
    cr = [(Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized(), r.uniform(2.2, 3.6), r.random()) for _ in range(4)]
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=5, radius=1.0)
    for v in bm.verts:
        d = v.co.normalized()
        q = min([1.0] + [h / d.dot(n) for n, h in pl if d.dot(n) > 0.05])                          # 여러 평면으로 깎은 덩어리
        q -= 0.05 * sum(abs(((d.dot(n) * f + p) % 1.0) * 2 - 1) for n, f, p in cr) / 2                # 접힌 골
        v.co = d * q * R + Vector((0, 0, cz))
    ob = k._ob(bm, PAPER, (0, 0, 0), (0, 0, 0), 0.9, 0.0, 0.0, True)
    return ob


def pk_note_ball(k):
    """구겨진 쪽지 뭉치 (지름 0.9). 바닥에 놓거나 손에 쥠."""
    _ball(k, 0.48, 0.42)


# ================================================================== 손 소품
def pk_torch(k):
    """횃불 (손 소품, 길이 약 3.2, 원점 = 자루 아래 끝, 불꽃 48프레임 안에 두 번 반복, 불투명, 따뜻한 불빛 포함)."""
    import bpy
    _tube(k, [(0, 0, 0), (0, 0, 0.05), (0.02, 0, 0.7), (0, 0, 1.6)], [0.1, 0.135, 0.13, 0.16], WOOD, sides=20, rough=0.85)
    _lathe(k, [(0, 1.4), (0.17, 1.4), (0.27, 1.55), (0.3, 1.78), (0.25, 1.98), (0.1, 2.05), (0, 2.05)], "#6a4a34", sides=32, rough=0.95)
    k.torus(0.25, 0.075, (0, 0, 1.52), GOLD_DK, seg=36, ring=12, rough=0.4)
    k.torus(0.285, 0.075, (0, 0, 1.8), GOLD_DK, seg=36, ring=12, rough=0.4)

    def fl(kk):
        for i, (x, y, r, h, a, ph, c) in enumerate(((0, 0, 0.36, 1.25, 0.15, 0.0, 1), (0.17, 0.06, 0.22, 0.82, 0.11, 0.4, 1), (-0.17, 0.03, 0.23, 0.9, 0.11, 0.7, 1))):
            o = MU._flame(kk, r, h, a, ph, cycles=c)
            o.location = (x, y, -0.07 * i)
        for x, y, z in ((0.0, 0.27, 0.07), (0.0, -0.27, 0.13)):
            o = MU._flame(kk, 0.17, 0.5, 0.06, 0.2, core=True, name="core")
            o.location = (x, y, z)
    p = _pivot(k, "torch_fire", (0, 0, 1.93), fl)
    _cyc(p, "scale", lambda u: (1 + 0.04 * _sin(u, 1, 0.2), 1 + 0.04 * _sin(u, 1, 0.2), 1 + 0.07 * _sin(u, 2)), 48)
    for o in p.children_recursive:
        o.visible_shadow = False
    li = bpy.data.lights.new("pk_torchlight", "POINT")
    li.color, li.energy, li.shadow_soft_size, li.use_shadow = (1.0, 0.6, 0.26), 130.0, 0.5, False
    lo = bpy.data.objects.new("pk_torchlight", li)
    bpy.context.scene.collection.objects.link(lo)
    lo.parent, lo.location = k.root, (0, 0, 2.6)


def pk_bread(k):
    """반으로 나눈 빵 한 쪽 (손 소품, 폭 1.25). 뜯은 속살이 +x 쪽."""
    n, m = 40, 14
    prof = [(-0.78 + 0.0, 0.0)] + [(-0.78 + 0.78 * (1 - math.cos(math.pi / 2 * j / m)), 0.44 * math.sin(math.pi / 2 * j / m) ** 0.8) for j in range(1, m + 1)] + [(0.2, 0.45), (0.3, 0.42), (0.34, 0.36)]
    V, F, st = [], [], []
    for x, r in prof:
        st.append(len(V))
        V += [(x + (0.05 * math.sin(3 * TAU * i / n + 1) if x > 0.15 else 0), r * math.cos(TAU * i / n) * 1.05, 0.44 + r * math.sin(TAU * i / n) * (0.95 if math.sin(TAU * i / n) > 0 else 0.82)) for i in range(n)]
    for a, b in zip(st, st[1:]):
        F += [(a + i, a + (i + 1) % n, b + (i + 1) % n, b + i) for i in range(n)]
    F.append(tuple(st[-1] + i for i in range(n)))
    _crisp(_mesh(k, V, F, "#c98038", 0.75), 60)
    V, F, m2 = [(0.52, 0, 0.45)], [], 12                                                                        # 폭신하게 뜯긴 속살 (울퉁불퉁한 한 덩어리)
    for j in range(1, m2 + 1):
        q = j / m2
        for i in range(n):
            a = TAU * i / n
            b = (0.022 * math.sin(3 * a + 5 * q) + 0.013 * math.sin(5 * a - 6 * q + 1)) * min(1.0, 2.5 * q)
            V.append((0.52 - 0.24 * q ** 2.6 + b * q * (1.25 - q) * 2.2, 0.4 * q * math.cos(a), 0.45 + 0.365 * q * math.sin(a)))
    F += [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    for j in range(m2 - 1):
        F += [(1 + j * n + i, 1 + j * n + (i + 1) % n, 1 + (j + 1) * n + (i + 1) % n, 1 + (j + 1) * n + i) for i in range(n)]
    _mesh(k, V, F, "#fbe6b8", 0.95)
    for x in (-0.38, 0.0):                                                                                  # 굵은 칼집 두 줄
        w = 0.34 if x < 0 else 0.4
        _tube(k, [(x - 0.06, -w * 0.8, 0.44 + 0.27), (x, -w * 0.35, 0.44 + 0.385 * (1 if x == 0 else 0.93)), (x + 0.04, w * 0.35, 0.44 + 0.385 * (1 if x == 0 else 0.93)), (x + 0.08, w * 0.8, 0.44 + 0.27)],
              [0.03, 0.07, 0.07, 0.03], "#efbf75", sides=12, rough=0.85)


def pk_bucket(k):
    """물통 (손 소품, 손잡이까지 높이 2, 지름 1.3, 물이 담김, 원점 = 바닥)."""
    _lathe(k, [(0, 0.0), (0.5, 0.0), (0.53, 0.04), (0.64, 1.1), (0.62, 1.14), (0.55, 1.14), (0.53, 1.1), (0.46, 0.2), (0, 0.2)], WOOD_LT, sides=40, rough=0.8)
    for z, r in ((0.26, 0.558), (0.9, 0.624)):
        _lathe(k, [(r - 0.06, z - 0.1), (r + 0.05, z - 0.1), (r + 0.065, z), (r + 0.06, z + 0.1), (r - 0.06, z + 0.1)], IRON, sides=40, rough=0.45)
    k.sphere(1.0, (0, 0, 0.9), SEA_LT, scale=(0.535, 0.535, 0.06), rough=0.2, emit=0.1)
    H = [(0.68 * math.cos(math.pi * i / 16), 0, 1.02 + 0.95 * math.sin(math.pi * i / 16)) for i in range(17)]
    _tube(k, H, 0.055, IRON, sides=14, rough=0.45, up=(0, 1, 0))
    _tube(k, [(-0.24, 0, 1.94), (-0.2, 0, 1.95), (0, 0, 1.97), (0.2, 0, 1.95), (0.24, 0, 1.94)], [0.07, 0.1, 0.11, 0.1, 0.07], WOOD_DK, sides=16, rough=0.8, up=(0, 1, 0))
    for s in (-1, 1):
        k.sphere(0.11, (s * 0.68, 0, 1.02), IRON, rough=0.45)


def pk_ladle(k):
    """국자 (손 소품, 길이 2.6, 원점 = 국자 바닥, 자루가 위로)."""
    _lathe(k, [(0, 0.0)] + [(0.42 * math.sin(math.pi / 2 * j / 9), 0.4 - 0.4 * math.cos(math.pi / 2 * j / 9)) for j in range(1, 10)] + [(0.4, 0.44), (0.36, 0.43)]
           + [(0.34 * math.sin(math.pi / 2 * j / 8), 0.4 - 0.32 * math.cos(math.pi / 2 * j / 8)) for j in range(8, 0, -1)] + [(0, 0.08)], "#a9b3c0", sides=40, rough=0.3)
    _tube(k, _spline([(0, -0.36, 0.3), (0, -0.46, 0.55), (0, -0.44, 1.1), (0, -0.42, 1.7)], 5), 0.065, "#a9b3c0", sides=14, rough=0.3)
    _tube(k, [(0, -0.42, 1.5), (0, -0.42, 1.55), (0, -0.42, 2.0), (0, -0.42, 2.5), (0, -0.42, 2.58)], [0.08, 0.115, 0.105, 0.13, 0.07], WOOD, sides=18, rough=0.8)


def _tricorn(k, W):
    """해적왕의 삼각 모자, 폭 W. 28편 인물 창의 pk_maru_king 이 쓰는 모자(pk_cast.tricorn)와 똑같은 메시 (pk_tex/hat.json). 원점 = 아래 가운데, 별이 +y."""
    import json
    H = json.load(open(os.path.join(HERE, "pk_tex", "hat.json")))
    s = W / H["width"]
    for p in H["parts"]:
        _mesh(k, [tuple(c * s for c in v) for v in (p.get("v_small", p["v"]) if W < 4 else p["v"])], p["f"], p["color"].lower(), 0.4 if p["color"].upper() in ("#F2B63A", "#FFE08A") else 0.9)


def _ring(k, C, r, color, rough=0.5, sides=12):
    """닫힌 고리 관 (이음매 없음)."""
    from mathutils import Vector
    n = len(C)
    Q = [Vector(c) for c in C]
    V, F = [], []
    for i in range(n):
        d = (Q[(i + 1) % n] - Q[i - 1]).normalized()
        out = Vector((Q[i].x, Q[i].y, 0)).normalized()
        a = (out - d * out.dot(d)).normalized()
        b = d.cross(a)
        V += [tuple(Q[i] + (a * math.cos(TAU * j / sides) + b * math.sin(TAU * j / sides)) * r) for j in range(sides)]
    for i in range(n):
        for j in range(sides):
            p, q = i * sides, ((i + 1) % n) * sides
            F.append((p + j, p + (j + 1) % sides, q + (j + 1) % sides, q + j))
    return _mesh(k, V, F, color, rough)


def pk_hat(k):
    """낡은 삼각 모자 (손 소품, 폭 2.6, 앞 +y 에 별)."""
    _tricorn(k, 2.6)


def pk_hat_big(k):
    """해적왕의 삼각 모자 클로즈업 (폭 6, 높이 1.4, 원점 = 바닥 가운데, 별이 +y). 크기 0.42 로 줄이면 머리에 쓰는 크기."""
    _tricorn(k, 6.0)


def pk_soup(k):
    """수프 그릇 (손 소품, 지름 1.4, 원점 = 바닥)."""
    _lathe(k, [(0, 0.0), (0.34, 0.0), (0.37, 0.05), (0.36, 0.1), (0.56, 0.26), (0.68, 0.48), (0.72, 0.68), (0.69, 0.72), (0.63, 0.7), (0.58, 0.5), (0.46, 0.32), (0, 0.24)], "#b9743c", sides=48, rough=0.6)
    _lathe(k, [(0.62, 0.42), (0.705, 0.42), (0.745, 0.52), (0.745, 0.6), (0.65, 0.6)], CREAM, sides=48, rough=0.6)
    k.sphere(1.0, (0, 0, 0.56), "#f09a3e", scale=(0.62, 0.62, 0.055), rough=0.35)
    for x, y, r, c in ((0.24, 0.16, 0.14, "#e8622c"), (-0.22, 0.2, 0.13, "#ffe2a0"), (-0.08, -0.26, 0.14, "#e8622c"), (0.3, -0.2, 0.12, "#ffe2a0"), (-0.36, -0.1, 0.09, "#6fae4a"), (0.04, 0.02, 0.09, "#6fae4a"), (0.08, 0.4, 0.09, "#6fae4a")):
        k.sphere(1.0, (x, y, 0.6), c, scale=(r, r, 0.08), rough=0.5)


# ================================================================== 배
def _hull(k, L, W, H, zk, col, col_in, col_rim, th=0.12, depth=None, sheer=0.5, stern=0.0, rim=0.1):
    """앞(-x)이 뾰족한 배 몸통. depth = 갑판까지 깊이 (None 이면 속이 빔)."""
    nt, ns = 44, 18
    V, F, M = [], [], []

    def hw(t):                                                                     # t 0 = 뱃머리(-x), 1 = 뱃고물
        a = math.sin(math.pi / 2 * min(1.0, t / 0.62)) ** 0.72 if t < 0.62 else 1 - (1 - stern) * ((t - 0.62) / 0.38) ** 2.2
        return max(0.05, W / 2 * a)

    def top(t):
        return H + sheer * abs(2 * t - 1) ** 2.4
    for side in (0, 1):
        for i in range(nt + 1):
            t = i / nt
            w, zt = hw(t) - side * th, top(t)
            kz = zk + 0.35 * (H - zk) * abs(2 * t - 1) ** 5
            if side:
                w, kz = max(0.012, w), (kz + th if depth is None else zt - depth)
            for j in range(ns + 1):
                a = math.pi * j / ns
                c = math.cos(a)
                V.append((L * (t - 0.5), w * math.copysign(abs(c) ** (0.75 if not side or depth is None else 0.35), c), zt - (zt - kz) * math.sin(a) ** (0.85 if not side or depth is None else 0.3)))
    s, B = ns + 1, (nt + 1) * (ns + 1)
    for i in range(nt):
        for j in range(ns):
            a = i * s + j
            F += [(a, a + 1, a + s + 1, a + s), (B + a, B + a + s, B + a + s + 1, B + a + 1)]
            M += [0, 1]
        for a in (i * s, i * s + ns):
            F.append((a, a + s, B + a + s, B + a))
            M.append(0)
    for i in (0, nt):
        for j in range(ns):
            a = i * s + j
            F.append((a, a + 1, B + a + 1, B + a))
            M.append(0)
    F += [tuple(nt * s + j for j in range(s)), tuple(B + (nt - 1) * s + j for j in range(s))]        # 뱃고물 막음 판 (겉, 안)
    M += [0, 1]
    _crisp(_mesh(k, V, F, col, 0.75, mats=M, extra=[(col_in, 0.85, 0.0)]), 50)
    E = [(L * (i / nt - 0.5), hw(i / nt) - th / 2, top(i / nt) + 0.02) for i in range(nt + 1)]
    E += [(x, -y, z) for x, y, z in reversed(E)]
    out = [E[0]]
    for e in E[1:]:
        if math.dist(e, out[-1]) > 0.06:
            out.append(e)
    if math.dist(out[0], out[-1]) < 0.06:
        out.pop()
    _ring(k, out, rim, col_rim, rough=0.5)
    return hw, top


def _sail(k, x, z, w, h, puff, star=0.0):
    nx, nz, th = 24, 18, 0.09
    V, F = [], []

    def Y(u, v):
        return puff * (math.cos(math.pi / 2 * u) * math.cos(math.pi / 2 * v * 0.9)) ** 0.8
    for sg in (1, -1):
        for j in range(nz + 1):
            for i in range(nx + 1):
                u, v = i / nx * 2 - 1, j / nz * 2 - 1
                ww = w / 2 * (1 - 0.08 * v)
                V.append((x + ww * u, 0.24 + Y(u, v) + sg * th / 2, z + h / 2 * v + (0.16 * (1 - u * u) if v < 0 else 0.0) * -v))
    s, B = nx + 1, (nx + 1) * (nz + 1)
    for j in range(nz):
        for i in range(nx):
            a = j * s + i
            F += [(a, a + 1, a + s + 1, a + s), (B + a, B + a + s, B + a + s + 1, B + a + 1)]
    for i in range(nx):
        F += [(a, a + 1, B + a + 1, B + a) for a in (i, nz * s + i)]
    for j in range(nz):
        F += [(a, a + s, B + a + s, B + a) for a in (j * s, j * s + nx)]
    _crisp(_mesh(k, V, F, CREAM, 0.85), 60)
    _tube(k, [(x - w * 0.52, 0.1, z + h / 2 + 0.03), (x - w * 0.48, 0.1, z + h / 2 + 0.03), (x + w * 0.48, 0.1, z + h / 2 + 0.03), (x + w * 0.52, 0.1, z + h / 2 + 0.03)], [0.05, 0.1, 0.1, 0.05], WOOD_DK, sides=14, rough=0.8)
    if star:
        _puff_star(k, star, 0.1, GOLD, y=0.24 + puff + 0.06, back=0.3, rough=0.5, cx=x, cz=z + 0.12)


def pk_ship(k):
    """먼바다의 해적선 모형 (폭 9, 높이 약 8, 뱃머리가 화면 오른쪽 -x, 48프레임 흔들림 반복). 원점 = 물 면: 배 밑은 z -0.7 까지 잠김."""
    def b(kk):
        _hull(kk, 8.0, 2.7, 1.5, -0.7, NAVY, WOOD_LT, GOLD_DK, depth=0.3, sheer=0.75, stern=0.62, rim=0.12)
        kk.box((1.7, 1.55, 1.0), (2.75, 0, 1.95), WOOD, rough=0.8, bevel=0.08)                                        # 뒤 선실
        kk.box((1.95, 1.8, 0.2), (2.75, 0, 2.52), GOLD_DK, rough=0.5, bevel=0.05)
        for x in (3.15, 2.35):
            kk.sphere(1.0, (x, 0.775, 2.08), "#ffd879", scale=(0.24, 0.08, 0.24), rough=0.4, emit=0.8)
        for x in (1.3, 0.0, -1.3):                                                                             # 파도 무늬
            _curl(kk, x, 1.36, 0.42, 0.72, WAVE, 0.12)
        _tube(kk, [(-3.7, 0, 1.75), (-4.3, 0, 2.15), (-4.85, 0, 2.5), (-4.95, 0, 2.56)], [0.16, 0.13, 0.1, 0.05], WOOD_DK, sides=14, rough=0.8)      # 앞 돛대
        for x, h in ((-1.75, 6.7), (0.95, 7.6)):
            _tube(kk, [(x, 0, 0.9), (x, 0, 3.0), (x, 0, h - 0.1), (x, 0, h)], [0.17, 0.15, 0.11, 0.06], WOOD_DK, sides=16, rough=0.8)
        _sail(kk, -1.75, 3.3, 2.3, 1.9, 0.42)
        _sail(kk, -1.75, 5.3, 1.8, 1.5, 0.34)
        _sail(kk, 0.95, 3.5, 2.7, 2.2, 0.5, star=0.62)
        _sail(kk, 0.95, 5.85, 2.1, 1.7, 0.4)
        f = _pivot(kk, "ship_flag", (0.86, 0, 7.3), lambda q: MU._flag(q, 1.3, 0.7, 0.12, P=48, col=NAVY_LT, thick=0.08))
    p = _pivot(k, "ship_sway", (0, 0, 0), b)
    _cyc(p, "location", lambda u: (0, 0, 0.12 * _sin(u)), 48)
    _cyc(p, "rotation_euler", lambda u: (1.6 * _sin(u, 1, 0.3), 2.6 * _sin(u, 1, 0.12), 0), 48, deg=True)


def _boat(k):
    _hull(k, 6.4, 2.9, 1.15, 0.0, WOOD, WOOD_LT, WOOD_DK, th=0.14, sheer=0.55, stern=0.5, rim=0.11)
    for x, w in ((1.35, 2.4), (-0.75, 2.2)):                                                               # 앉는 널
        k.box((0.6, w, 0.14), (x, 0, 0.82), WOOD_LT if x > 0 else "#ad7541", rough=0.8, bevel=0.04)
    for s in (-1, 1):
        k.sphere(0.13, (0.25, s * 1.4, 1.26), IRON, rough=0.45)


def pk_boat(k):
    """작은 나무배 (길이 6.4, 폭 2.9, 뱃머리 화면 오른쪽 -x, 속이 빔, 안바닥 z 0.14, 앉는 널 윗면 z 0.89). 멈춘 모습."""
    _boat(k)


def pk_boat_sway(k):
    """작은 나무배가 물결에 흔들림 (48프레임 반복, 사람은 태우지 않고 멀리 보일 때)."""
    p = _pivot(k, "boat_sway", (0, 0, 0), _boat)
    _cyc(p, "location", lambda u: (0.08 * _sin(u, 1, 0.3), 0, 0.2 * _sin(u)), 48)
    _cyc(p, "rotation_euler", lambda u: (3.0 * _sin(u, 1, 0.3), 6.0 * _sin(u, 1, 0.12), 0), 48, deg=True)


# ================================================================== 비·물보라·반짝
def pk_rain(k):
    """굵은 빗줄기 34개 (폭 26, 높이 19, 48프레임 반복). 전부 y -9 ~ -2.5 에 있어 y -2 보다 앞에 선 인물 앞을 지나지 않음."""
    r = random.Random(17)
    N, zt, zb = 34, 19.0, -0.6
    for i in range(N):
        x, y = -13 + 26 * (i * 0.618 % 1.0), -2.5 - 6.5 * r.random()
        n = 3 + i % 2                                                                    # 48프레임에 떨어지는 횟수 (3 또는 4)
        per, ph = 48 // n, r.random()
        ln = r.uniform(1.3, 1.9)
        p = _pivot(k, "rain_%02d" % i, (0, 0, 0), lambda kk: _tube(kk, [(0.16 * ln * t, 0, ln * t) for t in (0, 0.12, 0.4, 0.75, 1.0)], [0.04, 0.1, 0.11, 0.075, 0.015], "#a9d4ee", sides=10, rough=0.3, emit=0.35))
        LL, S = [], []
        for f in range(49):
            t = (f % per + round(ph * per)) % per / (per - 1.0)
            z = zt + (zb - zt) * t
            LL.append((1 + f, (x + 0.16 * (z - 9), y, z)))
            S.append((1 + f, (0, 0, 0) if t > 0.999 or t < 0.001 else (1, 1, 1)))
        _keys(p, "location", LL, "LINEAR", cyc=True)
        _keys(p, "scale", S, "CONSTANT", cyc=True)


def pk_splash(k):
    """물보라 (1->16, 폭 약 7, 높이 약 4.5): 물기둥과 굵은 물방울이 솟았다 떨어짐. 원점 = 물 면."""
    r = random.Random(9)
    for i in range(22):
        ring = i % 2
        a = TAU * i / 22 + r.uniform(-0.12, 0.12)
        v, up = (1.9 + 1.3 * r.random(), 3.4 + 1.6 * r.random()) if ring else (0.9 + 0.8 * r.random(), 4.4 + 1.8 * r.random())
        rad = r.uniform(0.24, 0.4)
        c = (FOAM, WAVE, "#c9edf5")[i % 3]
        p = _pivot(k, "drop_%02d" % i, (0, 0, 0), lambda kk: _lathe(kk, [(0, -rad)] + [(rad * math.sin(q), -rad * math.cos(q)) for q in (math.pi * 0.62 * j / 10 for j in range(1, 11))] + [(rad * 0.45, rad * 1.0), (0.0, rad * 1.7)], c, sides=20, rough=0.25, emit=0.2))
        L, S, R = [], [], []
        for f in range(1, 18):
            t = (f - 1) / 15.0
            z = up * (4 * t * (1 - t)) * 0.86 - 0.1
            d = 0.7 + v * t
            L.append((f, (d * math.cos(a), d * math.sin(a), z)))
            s = _ease(t / 0.16) * (1 - _ease((t - 0.72) / 0.28)) if f < 16 else 0.0
            S.append((f, (s, s, s)))
            tilt = 60 * (t - 0.0) + 10 if t < 0.5 else 40 + 200 * (t - 0.5)
            R.append((f, (0, tilt, math.degrees(a))))
        _keys(p, "location", L, "LINEAR")
        _keys(p, "scale", S, "LINEAR")
        _keys(p, "rotation_euler", R, "LINEAR", deg=True)

    def crown(kk):                                                                       # 물 왕관
        n, V, F = 96, [], []
        prof = ((0.95, 0.0, 0), (1.02, 0.5, 0.3), (1.22, 0.95, 1.0), (1.16, 0.97, 1.0), (0.93, 0.5, 0.3), (0.8, 0.0, 0))
        for q, z, w in prof:
            for i in range(n):
                b = TAU * i / n
                h = z * (1 + 0.42 * w * math.sin(9 * b))
                V.append((q * math.cos(b), q * math.sin(b), h))
        for j in range(5):
            F += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
        _mesh(kk, V, F, WAVE, 0.25, 0.15)
    p = _pivot(k, "crown", (0, 0, -0.05), crown)
    _keys(p, "scale", [(1, (1.5, 1.5, 0.05)), (3, (1.6, 1.6, 1.1)), (5, (1.75, 1.75, 1.6)), (8, (2.0, 2.0, 1.4)), (11, (2.35, 2.35, 0.7)), (14, (2.7, 2.7, 0.12)), (15, (0, 0, 0))], "LINEAR")
    _keys(p, "location", [(1, (0, 0, -0.05)), (10, (0, 0, -0.05)), (14, (0, 0, -0.3))], "LINEAR")
    p = _pivot(k, "ripple", (0, 0, 0.03), lambda kk: kk.torus(1.0, 0.1, (0, 0, 0), FOAM, seg=72, ring=12, rough=0.4, emit=0.2))
    _keys(p, "scale", [(1, (1.45, 1.45, 0.6)), (5, (2.0, 2.0, 1.2)), (10, (2.8, 2.8, 0.9)), (15, (3.4, 3.4, 0.5)), (16, (0, 0, 0))], "LINEAR")
    _keys(p, "location", [(1, (0, 0, 0.03)), (8, (0, 0, 0.03)), (15, (0, 0, -0.22))], "LINEAR")        # 뚝 사라지지 않고 물 밑으로 가늘어지며 잠김


def pk_spark(k):
    """황금 반짝 큰 별 10개 (폭 11, 높이 9, 48프레임 반복). 원점 = 아래 가운데."""
    r = random.Random(3)
    pos = ((-4.6, 1.2), (-2.4, 3.4), (-4.9, 5.4), (-1.5, 6.9), (-3.6, 8.3), (4.5, 1.6), (2.3, 3.0), (4.9, 4.8), (1.7, 5.4), (3.4, 7.9))
    for i, (x, z) in enumerate(pos):
        y, R, ph = r.uniform(-0.9, 0.9), r.uniform(0.95, 1.35), i * 0.3 % 1.0
        s = _pivot(k, "spark_%d" % i, (x, y, z), lambda kk: _spark_shape(kk, R, (GOLD_HI, "#ffd45a")[i % 2], 1.3))
        _cyc(s, "scale", lambda u, ph=ph: (max(0.0, _sin(u, 1, ph)) ** 1.3,) * 3, 48)
        _cyc(s, "rotation_euler", lambda u, ph=ph: (0, 20 * _sin(u, 1, ph + 0.25), 0), 48, deg=True)


# ------------------------------------------------------------------ 목록
NAMES = ("pk_chest pk_chest_open pk_chest_opened pk_chest_kick pk_chest_kick_closed pk_trap pk_trap_deep pk_note_big pk_note_back pk_note pk_note_out pk_note_ball "
         "pk_torch pk_bread pk_bucket pk_ladle pk_hat pk_hat_big pk_soup pk_ship pk_boat pk_boat_sway pk_rain pk_splash pk_spark").split()
_NOSHADOW = {"pk_rain", "pk_splash", "pk_spark"}


def _build(name):
    fn = P.G._clean(globals()[name])

    def b(k):
        fn(k)
        if name in _NOSHADOW:
            for o in k.root.children_recursive:
                o.visible_shadow = False
    b.__doc__ = fn.__doc__
    return b


BUILDERS = {n: _build(n) for n in NAMES}

_R90 = (-90.0, 0.0, 0.0)
_CH, _BIG, _BT = dict(size=(5.2, 3.4, 3.3)), dict(size=(8.1, 0.5, 6.1)), dict(size=(6.6, 3.0, 1.9))
SIZES = {
    "pk_chest": dict(_CH), "pk_chest_open": dict(size=(5.2, 4.2, 5.0)), "pk_chest_opened": dict(size=(5.2, 4.2, 5.0)), "pk_chest_kick": dict(size=(5.2, 4.8, 5.2)),
    "pk_chest_kick_closed": dict(size=(5.2, 4.0, 4.0)), "pk_trap": dict(size=(9.1, 5.9, 0.4)), "pk_trap_deep": dict(size=(9.1, 5.9, 0.4)),
    "pk_note_big": dict(_BIG), "pk_note_back": dict(_BIG),
    "pk_note": dict(size=(1.6, 0.2, 1.2), hand=True, grip=(0.0, 0.32, -1.32), hold_rot=_R90), "pk_note_out": dict(size=(1.6, 0.2, 1.2), hand=True, grip=(0.0, 0.32, -1.32), hold_rot=_R90),
    "pk_note_ball": dict(size=(0.95, 0.95, 0.9), hand=True, grip=(0.0, 0.38, -1.3), hold_rot=_R90),
    "pk_torch": dict(size=(0.7, 0.7, 3.2), hand=True, grip=(0.0, -0.6, -0.85), hold_rot=_R90), "pk_bread": dict(size=(1.25, 0.95, 0.9), hand=True, grip=(0.0, 0.4, -1.3), hold_rot=_R90),
    "pk_bucket": dict(size=(1.4, 1.4, 2.1), hand=True, grip=(0.0, -1.97, -0.85), hold_rot=_R90), "pk_ladle": dict(size=(0.9, 1.0, 2.6), hand=True, grip=(0.0, -2.05, -1.27), hold_rot=_R90),
    "pk_hat": dict(size=(2.6, 2.4, 0.65), hand=True, grip=(0.0, 0.42, -1.5), hold_rot=_R90), "pk_soup": dict(size=(1.5, 1.5, 0.75), hand=True, grip=(0.0, 0.46, -1.35), hold_rot=_R90),
    "pk_hat_big": dict(size=(6.0, 5.4, 1.45)),
    "pk_ship": dict(size=(9.0, 2.9, 8.0)), "pk_boat": dict(_BT), "pk_boat_sway": dict(_BT), "pk_rain": dict(size=(29.0, 7.0, 21.0)), "pk_splash": dict(size=(7.5, 7.5, 5.5)), "pk_spark": dict(size=(11.0, 2.0, 9.5)),
}

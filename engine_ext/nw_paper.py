# -*- coding: utf-8 -*-
"""25편 "하루 먼저 오는 신문" 신문·전단·손 소품·이불. 전부 직접 모델링·직접 그림 (2026-12, 상업용 OK). 글꼴 Black Han Sans (OFL).

mu_raft.py 방식: kingdom_props 끝에서 BUILDERS / SIZES 에 합침 (nw_paper_install.py).
바닥 z = 0, 앞 = +y, 앞에서 보면 +x 가 화면 왼쪽. 키프레임은 장면 첫 프레임 = 1 (늦추려면 delay / shift_keys).
사진: nw_paper_art/nw_photo.png, nw_photo_empty.png, nw_photo2.png (4:3) 를 바꾸고 `python nw_paper_layout.py <nw_paper_art>` 로 손 소품 그림을 다시 만듦.
반짝임 방지: 같은 방향 면 0.04 이상 띄움, 작은 글씨 없음, 반투명 없음, 사라짐은 크기 0.
"""
import json
import math
import os
import random

import game_props as G
import nw_paper_layout as L
import tw_props as T
from nw_paper_text import layout

_tube, _prism, _plate, _round_rect, _lathe, _mesh = G._tube, G._prism, G._plate, G._round_rect, G._lathe, G._mesh
_keys, _pivot = T._keys, T._pivot
shift_keys = T.shift_keys
TAU = 2 * math.pi
HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.join(HERE, "nw_paper_art")

PAPER, PAPER_DK, INK, TORN, RED = "#efe8d6", "#d9d0ba", "#23252b", "#fffdf6", "#c4352f"
FLYER = "#fffaf0"
YEL, YEL_DK = "#ffcf33", "#f0b41f"
WOOD, STEEL = "#8a5a34", "#c9d0da"
BLK, BLK2 = "#24262c", "#3a3d46"
QUILT, QUILT_IN, TRIM = "#8db4ea", "#5f82bd", "#fdf3dc"


def _smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def _imgmat(name, rough=0.9):
    """그림 재질 (Linear = 밉맵이 있어 멀리서도 안 깜빡임)."""
    import bpy
    import proplib
    key = ("nw", name)
    if key not in proplib._MATS:
        m = bpy.data.materials.new("nw_" + name)
        m.use_nodes = True
        nt = m.node_tree
        b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        tx = nt.nodes.new("ShaderNodeTexImage")
        tx.image = bpy.data.images.load(os.path.join(ART, name + ".png"), check_existing=True)
        tx.interpolation, tx.extension = "Linear", "EXTEND"
        nt.links.new(tx.outputs["Color"], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = rough
        b.inputs["Specular IOR Level"].default_value = 0.15
        proplib._MATS[key] = m
    return proplib._MATS[key]


def _lerp_line(P, x):
    for (x0, z0), (x1, z1) in zip(P, P[1:]):
        if x <= x1:
            return z0 + (z1 - z0) * (x - x0) / (x1 - x0)
    return P[-1][1]


def _loop(k, P, r, color, sides=14, rough=0.9):
    """닫힌 고리 관 (이음매 없음)."""
    from mathutils import Vector
    Q = [Vector(p) for p in P]
    n = len(Q)
    c = sum(Q, Vector()) / n
    V, F = [], []
    for i in range(n):
        t = (Q[(i + 1) % n] - Q[i - 1]).normalized()
        a = (Q[i] - c)
        a = (a - t * a.dot(t)).normalized()
        b = t.cross(a)
        V += [tuple(Q[i] + (a * math.cos(TAU * j / sides) + b * math.sin(TAU * j / sides)) * r) for j in range(sides)]
    for i in range(n):
        for j in range(sides):
            i2, j2 = (i + 1) % n, (j + 1) % sides
            F.append((i * sides + j, i * sides + j2, i2 * sides + j2, i2 * sides + j))
    return _mesh(k, V, F, color, rough)


def _sheet(k, W, H, front, back, th=0.12, s=1.0, lo=None, hi=None, dz=0.0, bend=None, edge=PAPER, nx=None, ny=1):
    """종이 한 장. 지면 좌표 (0..W, 0..H) 를 가운데 x 0 으로 세움. lo/hi = 찢긴 선이면 그쪽 가장자리가 그 선을 따름.
    front/back = 그림 이름, s = 크기, dz = 세로 이동(지면 단위), bend(x, z) -> y (결과 단위)."""
    line = lo or hi
    xs = [p[0] for p in line] if line else [W * i / (nx or 1) for i in range((nx or 1) + 1)]
    band = 0.2
    V, F, M, U = [], [], [], []
    rows = []
    for x in xs:
        a, b = (_lerp_line(lo, x) if lo else 0.0), (_lerp_line(hi, x) if hi else H)
        z = [a + (b - a) * j / ny for j in range(ny + 1)]
        if lo:
            z = [a, a + band * (1 + 0.35 * math.sin(x * 5))] + z[1:]
        if hi:
            z = z[:-1] + [b - band * (1 + 0.35 * math.sin(x * 4)), b]
        rows.append(z)
    m = len(rows[0])
    for sd in (1, -1):
        for x, z in zip(xs, rows):
            for q in z:
                X, Z = (W / 2 - x) * s, (q + dz) * s
                V.append((X, (bend(X, Z) if bend else 0.0) + sd * th / 2, Z))
                U.append((x / W, q / H) if sd > 0 else (1 - x / W, q / H))
    B = len(xs) * m
    for i in range(len(xs) - 1):
        for j in range(m - 1):
            a = i * m + j
            torn = (lo and j == 0) or (hi and j == m - 2)
            F += [(a, a + 1, a + m + 1, a + m), (B + a, B + a + m, B + a + m + 1, B + a + 1)]
            M += [3, 3] if torn else [1, 2]
        for j in (0, m - 1):
            a = i * m + j
            F.append((a, a + m, B + a + m, B + a))
            M.append(3 if (lo and j == 0) or (hi and j) else 0)
    for i in (0, len(xs) - 1):
        for j in range(m - 1):
            a = i * m + j
            F.append((a, a + 1, B + a + 1, B + a))
            M.append(0)
    ob = _mesh(k, V, F, edge, 0.9, smooth=False, mats=M, extra=((edge, 0.9, 0.0), (edge, 0.9, 0.0), (TORN, 0.95, 0.0)))
    me = ob.data
    me.materials[1], me.materials[2] = _imgmat(front), _imgmat(back)
    uv = me.uv_layers.new(name="uv")
    for p in me.polygons:
        if p.material_index in (1, 2):
            p.use_smooth = bend is not None
        for li in p.loop_indices:
            uv.data[li].uv = U[me.loops[li].vertex_index]
    return ob


# ================================================================== 3D 제목 글자
_GL = {}


def _glyphs():
    if not _GL:
        _GL.update(json.load(open(os.path.join(HERE, "nw_paper_letters.json"), encoding="utf8")))
    return _GL


def _letter(k, ch, sx, sz, col=INK, depth=0.1):
    """도톰한 글자 하나 (가운데 = 원점, 뒷면 y 0, 앞면 y depth)."""
    import bpy
    import proplib
    g = _glyphs()[ch]
    b = g["b"]
    cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
    cu = bpy.data.curves.new("nw_ch", "CURVE")
    cu.dimensions, cu.fill_mode = "2D", "BOTH"
    bev = 0.012
    cu.extrude, cu.bevel_depth, cu.bevel_resolution, cu.offset = depth / 2 - bev, bev, 1, -bev
    for lp in g["loops"]:
        sp = cu.splines.new("POLY")
        sp.points.add(len(lp) - 1)
        for q, (x, y) in zip(sp.points, lp):
            q.co = ((x - cx) * sx, (y - cy) * sz, 0, 1)
        sp.use_cyclic_u = True
    tmp = bpy.data.objects.new("nw_ch_cu", cu)
    bpy.context.scene.collection.objects.link(tmp)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(tmp)
    ob = bpy.data.objects.new("nw_ch", me)
    bpy.context.scene.collection.objects.link(ob)
    ob.parent = k.root
    ob.rotation_euler = (math.radians(90), 0, math.radians(180))
    ob.location = (0, depth / 2, 0)
    me.materials.clear()
    me.materials.append(proplib._m(col, 0.85))
    for p in me.polygons:
        p.use_smooth, p.material_index = False, 0
    return ob


def _title(k, body, x0, x1, z01, y, W=L.W, dz=0.0, col=INK, name="ch"):
    """제목 한 줄. 글자마다 가운데가 원점인 축(pivot)을 돌려줌."""
    out = []
    Gx = _glyphs()
    for i, (c, ox, sx, oz, sz) in enumerate(layout(Gx, body, x0, x1, z01[0], z01[1])):
        b = Gx[c]["b"]
        x, z = ox + (b[0] + b[2]) / 2 * sx, oz + (b[1] + b[3]) / 2 * sz
        out.append(_pivot(k, "nw_%s%d" % (name, i), (W / 2 - x, y, z + dz), lambda kk: _letter(kk, c, sx, sz, col)))
    return out


def _quad(k, x0, x1, z0, z1, y, th, img, uv, side=INK):
    """그림 붙은 얇은 판 (지면 좌표가 아닌 결과 좌표, x0 = 화면 왼쪽 = 큰 x). uv = (u0, u1)."""
    V = [(x, yy, z) for yy in (y + th / 2, y - th / 2) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]
    ob = _mesh(k, V, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], side, 0.9, smooth=False,
               mats=[1, 0, 0, 0, 0, 0], extra=((side, 0.9, 0.0),))
    ob.data.materials[1] = _imgmat(img)
    u = ob.data.uv_layers.new(name="uv")
    for p in ob.data.polygons:
        for li in p.loop_indices:
            v = ob.data.vertices[ob.data.loops[li].vertex_index].co
            u.data[li].uv = (uv[0] + (uv[1] - uv[0]) * (v.x - x0) / (x1 - x0), (v.z - z0) / (z1 - z0))
    return ob


FY = 0.06                       # 종이 앞면


def _photo(k, img, box, dz=0.0, old=None):
    """검은 테 + 사진. old 가 있으면 앞에 그 사진이 세로 띠 8개로 덮여 있음 (돌려준 축들의 x 크기를 0 으로 하면 걷힘)."""
    x, z, w, h = box
    X0, X1 = L.W / 2 - x, L.W / 2 - x - w
    k.box((w + 0.16, 0.1, h + 0.16), ((X0 + X1) / 2, FY, z + h / 2 + dz), INK, rough=0.9, bevel=0.0)      # 앞면 0.11
    _quad(k, X0, X1, z + dz, z + h + dz, FY + 0.05, 0.1, img, (0, 1))                                    # 앞면 0.16
    P = []
    if old:
        n = 8
        for i in range(n):
            a, g = X0 + 0.04 + (X1 - X0 - 0.08) * i / n, 0.04                  # 사진보다 사방 0.04 크게 (옆면이 안 겹치게)
            P.append(_pivot(k, "nw_slat%d" % i, (a, 0, z + dz), lambda kk: _quad(kk, 0, (X1 - X0 - 2 * g) / n, -g, h + g, FY + 0.11, 0.1, old, (i / n, (i + 1) / n), "#a8a497")))   # 앞면 0.22
    return P


T1 = ("도시를 구하고", "사라진 소년")
T2 = ("아무도 구하지", "못했다")


def _top_parts(k, dz, title=T1, photo="nw_photo", old=None):
    A = _title(k, title[0], 0.4, 8.6, L.TITLE[0], FY, dz=dz, name="a")
    B = _title(k, title[1], 0.4, 8.6, L.TITLE[1], FY, dz=dz, name="b", col=INK)
    return A, B, _photo(k, photo, L.PHOTO, dz, old)


def _bottom_parts(k, dz=0.0):
    _title(k, "지하에서 무사히 발견", 0.4, 8.6, L.TITLE2[0], FY, dz=dz, name="c")
    _photo(k, "nw_photo2", L.PHOTO2, dz)


def nw_page_top(k):
    """신문 위쪽 절반 (폭 9, 높이 약 8.9, 아래가 찢긴 가장자리). 제목 "도시를 구하고 사라진 소년"."""
    dz = -L.TEAR0
    _sheet(k, L.W, L.H, "nw_page_torn", "nw_hand_full", lo=L.tear(), dz=dz)
    _top_parts(k, dz)


def nw_page_bad(k):
    """바뀐 뒤의 위쪽 절반: "아무도 구하지 못했다" + 빈 광장 사진."""
    dz = -L.TEAR0
    _sheet(k, L.W, L.H, "nw_page_torn", "nw_page_torn", lo=L.tear(), dz=dz)
    _top_parts(k, dz, T2, "nw_photo_empty")


def nw_page_change(k):
    """1->24: 글자가 하나씩 납작하게 뒤집혀 "아무도 구하지 못했다" 로, 사진은 띠가 걷히며 빈 광장으로."""
    dz = -L.TEAR0
    _sheet(k, L.W, L.H, "nw_page_torn", "nw_page_torn", lo=L.tear(), dz=dz)
    A, B, S = _top_parts(k, dz, T1, "nw_photo_empty", old="nw_photo")
    A2 = _title(k, T2[0], 0.4, 8.6, L.TITLE[0], FY, dz=dz, name="d")
    B2 = _title(k, T2[1], 0.4, 8.6, L.TITLE[1], FY, dz=dz, name="e")

    def flip(p, f0, out):
        """3프레임 동안 폭이 0 이 되거나(out) 0 에서 펴짐. 뒤집히는 동안 살짝 앞으로."""
        x, y, z = p.location
        seq = [(f0 + j, (math.cos(math.pi / 2 * j / 3) if out else math.sin(math.pi / 2 * j / 3))) for j in range(4)]
        ks = [(f, ((max(w, 0.02),) + (1, 1)) if w > 1e-3 else (0, 0, 0)) for f, w in seq]
        ls = [(f, (x, y + 0.3 * (1 - w), z)) for f, w in seq]
        if f0 > 1:
            ks = [(1, (1, 1, 1) if out else (0, 0, 0))] + ks
            ls = [(1, (x, y if out else y + 0.3, z))] + ls
        _keys(p, "scale", ks, "LINEAR")
        _keys(p, "location", ls, "LINEAR")
    for i, (o, n) in enumerate(zip(A, A2)):
        flip(o, 1 + 2 * i, True)
        flip(n, 4 + 2 * i, False)
    for i, o in enumerate(B):
        flip(o, 9 + 2 * i, True)
    for i, n in enumerate(B2):
        flip(n, 17 + 2 * i, False)
    for i, p in enumerate(S):
        f0 = 5 + 1.75 * i
        _keys(p, "scale", [(1, (1, 1, 1))] + [(f0 + j * 1.5, (max(0.0, 1 - _smooth(j / 4)), 1, 1)) for j in range(5)] + [(f0 + 6.02, (0, 0, 0))], "LINEAR")


def nw_page_full(k):
    """위아래 다 있는 신문 (9 x 14.4). 아래: "지하에서 무사히 발견" + 사진 nw_photo2."""
    _sheet(k, L.W, L.H, "nw_page", "nw_hand_full")
    _top_parts(k, 0.0)
    _bottom_parts(k)


def nw_page_tear(k):
    """1->20: 가운데가 화면 왼쪽부터 찢어져 벌어지고, 아래 절반이 떨어져 내려감. 위쪽은 제자리 (z 를 nw_paper_layout.TEAR0 만큼 내리면 nw_page_top 과 같음)."""
    ln = L.tear()

    def top(kk):
        _sheet(kk, L.W, L.H, "nw_page_torn", "nw_hand_full", lo=ln)
        _top_parts(kk, 0.0)
    _pivot(k, "tear_top", (0, 0, 0), top)
    hx, hz = -L.W / 2, ln[-1][1]                                   # 경첩 = 화면 오른쪽 끝

    def bot(kk):
        def b2(k3):
            _sheet(k3, L.W, L.H, "nw_page_torn", "nw_hand_full", hi=ln)
            _bottom_parts(k3)
        _pivot(kk, "tear_in", (-hx, 0, -hz), b2)
    p = _pivot(k, "tear_bottom", (hx, 0, hz), bot)
    R, C = [], []
    for f in range(1, 21):
        t = (f - 1) / 19.0
        a = 13.0 * _smooth(t / 0.62) ** 1.15
        d = _smooth((t - 0.55) / 0.45)
        R.append((f, (0, a * (1 - 0.45 * d), 0)))
        C.append((f, (hx, -0.2 * _smooth(t / 0.12), hz - 1.7 * d)))
    _keys(p, "rotation_euler", R, "LINEAR", deg=True)
    _keys(p, "location", C, "LINEAR")


def nw_page_corner(k):
    """신문 구석 작은 기사 확대 (9 x 10): "5시 정각, 시장님 머리에 비둘기 똥" + 비둘기 그림."""
    _sheet(k, L.CW, L.CH, "nw_corner", "nw_corner")
    for i, (t, z) in enumerate(zip(("5시 정각,", "시장님 머리에", "비둘기 똥"), L.CTITLE)):
        _title(k, t, 0.95, 8.05, z, FY, W=L.CW, name="k%d_" % i, col=RED if i == 2 else INK)


# ================================================================== 손 소품: 신문·전단
HS = 2.1 / L.W


def _bow(x, z):
    return -0.10 * x * x + 0.03 * math.sin(z * 2.2)


def nw_hand_top(k):
    """손에 든 찢긴 신문 위쪽 (2.1 x 2.1). 앞뒤 모두 1면."""
    _sheet(k, L.W, L.H, "nw_hand_full", "nw_hand_full", th=0.06, s=HS, lo=L.tear(), dz=-L.TEAR0, bend=_bow, ny=8)


def nw_hand_full(k):
    """손에 든 온전한 신문 (2.1 x 3.36)."""
    _sheet(k, L.W, L.H, "nw_hand_full", "nw_hand_full", th=0.06, s=HS, bend=_bow, nx=14, ny=12)


def nw_hand_old(k):
    """지난주 온전한 신문 (소나기 예보, 2.1 x 3.36)."""
    _sheet(k, L.W, L.H, "nw_hand_old", "nw_hand_old", th=0.06, s=HS, bend=_bow, nx=14, ny=12)


def _land(k, fn, a=66.0):
    """바닥에 툭 떨어진 신문: 뒤로 많이 기울여 눕힘 (카메라에서 제목이 읽힐 만큼만)."""
    _pivot(k, "nw_land", (0.0, 0.6, 0.06), fn).rotation_euler[0] = math.radians(a)


def nw_land_old(k):
    """바닥에 떨어진 지난주 신문."""
    _land(k, nw_hand_old)


def nw_land_top(k):
    """바닥에 떨어진 찢긴 신문 위쪽."""
    _land(k, nw_hand_top)


def nw_hand_half(k):
    """손에 든 아래쪽 절반 (2.1 x 1.35, 위가 찢김)."""
    _sheet(k, L.W, L.H, "nw_hand_full", "nw_hand_full", th=0.06, s=HS, hi=L.tear(), bend=_bow, ny=6)


FW, FH = 1.5, 2.0


def _flyer(k, bend=0.06, th=0.05, cz=0.0):
    _sheet(k, FW, FH, "nw_flyer", "nw_flyer", th=th, dz=cz, bend=lambda x, z: bend * (1 - (x / 0.75) ** 2) if bend else 0.0, edge=FLYER, nx=8, ny=2)


def nw_hand_flyer(k):
    """비둘기 전단 (손 소품 1.5 x 2)."""
    _flyer(k)


def nw_flyer(k):
    """전단 한 장 (세워서 +y, 바닥 가운데 원점, path 용)."""
    _flyer(k)


def _folded(k, w, d, h, z, yaw=0.0, x=0.0, y=0.0, top=None):
    """접은 신문 한 부 (눕힌 도톰한 판). top 이 있으면 윗면에 1면 위쪽 그림."""
    def b(kk):
        _prism(kk, _round_rect(w, d, 0.07, 4), h, PAPER, "xy", h / 2, rough=0.9)
        if top:
            _lay(kk, w - 0.12, d - 0.1, h + 0.045, top)
    _pivot(k, "folded", (x, y, z), b, rot=(0, 0, yaw))


def _lay(k, w, d, z, img, v=(0.58, 1.0), th=0.06):
    """눕힌 그림판 (윗면 z, 글이 +y 쪽에서 바르게 읽힘)."""
    V = [(x, y, zz) for zz in (z, z - th) for x, y in ((w / 2, d / 2), (-w / 2, d / 2), (-w / 2, -d / 2), (w / 2, -d / 2))]
    ob = _mesh(k, V, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], PAPER, 0.9, smooth=False,
               mats=[1, 0, 0, 0, 0, 0], extra=((PAPER, 0.9, 0.0),))
    ob.data.materials[1] = _imgmat(img)
    u = ob.data.uv_layers.new(name="uv")
    for p in ob.data.polygons:
        for li in p.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            u.data[li].uv = (0.5 - c.x / w, v[0] + (v[1] - v[0]) * (0.5 - c.y / d))
    return ob


def nw_hand_bundle(k):
    """끈으로 묶은 신문 묶음 (2.1 x 1.6, 높이 1.1 + 손잡이 고리). 고리를 쥐면 손 아래로 늘어짐."""
    r = random.Random(4)
    for i in range(5):
        _folded(k, 2.1, 1.6, 0.17, 0.21 * i, x=r.uniform(-0.03, 0.03), y=r.uniform(-0.03, 0.03), yaw=r.uniform(-2, 2), top="nw_hand_full" if i == 4 else None)
        if i < 4:                                                       # 부수 사이 그늘진 속
            _prism(k, _round_rect(1.9, 1.4, 0.05, 3), 0.14, PAPER_DK, "xy", 0.21 * i + 0.19, rough=0.9)
    zt = 1.13
    for ax in (0, 1):
        a = (1.085 if ax == 0 else 0.835)
        q = 0.0 if ax == 0 else 0.05
        P = [(-a, 0.06), (-a, zt * 0.5), (-a, zt), (-a + 0.06, zt + 0.04 + q), (0, zt + 0.05 + q), (a - 0.06, zt + 0.04 + q), (a, zt), (a, zt * 0.5), (a, 0.06)]
        _tube(k, [(p, 0, z) if ax == 0 else (0, p, z) for p, z in P], 0.055, "#b8874d", sides=12, rough=0.9)
    _tube(k, [(0.34 * math.cos(t), 0, 1.2 + 0.42 * math.sin(t)) for t in [math.pi * i / 16 for i in range(17)]], 0.065, "#b8874d", sides=14, rough=0.9)
    k.sphere(0.13, (0, 0, 1.24), "#a5753e", scale=(1.3, 1.1, 0.8), rough=0.9)


# ================================================================== 우산·식판·카메라
def nw_umbrella(k):
    """펴진 노란 우산 (지름 4.4, 손잡이 갈고리 z 0, 끝 z 4.3). 여덟 폭, 안쪽은 진한 노랑."""
    R, zr, zt, n, m = 2.2, 2.75, 3.85, 8, 6
    seg = n * m

    def dome(kk, off, col, rv):
        V, F = [(0, 0, zt + off)], []
        rings = 9
        for i in range(1, rings + 1):
            t = i / rings
            for j in range(seg):
                a = TAU * j / seg
                u = abs(math.sin(a * n / 2))                      # 살 사이에서 1
                rr = R * t * (1 - 0.075 * u * t ** 2) + off * 0.3 * t
                z = zt - (zt - zr) * t ** 2.1 + 0.16 * u * t ** 2 + off
                V.append((rr * math.cos(a), rr * math.sin(a), z))
        for j in range(seg):
            F.append((0, 1 + j, 1 + (j + 1) % seg))
        for i in range(rings - 1):
            for j in range(seg):
                a, b = 1 + i * seg + j, 1 + i * seg + (j + 1) % seg
                F.append((a, a + seg, b + seg, b))
        return V, F
    V1, F1 = dome(k, 0.0, YEL, 0)
    V2, F2 = dome(k, -0.08, YEL_DK, 1)
    b = len(V1)
    F = F1 + [tuple(b + i for i in f[::-1]) for f in F2]
    M = [0] * len(F1) + [1] * len(F2)
    e = b - seg
    for j in range(seg):
        F.append((e + j, e + (j + 1) % seg, b + e + (j + 1) % seg, b + e + j))
        M.append(0)
    _mesh(k, V1 + V2, F, YEL, 0.45, mats=M, extra=((YEL_DK, 0.6, 0.0),))
    for i in range(n):                                            # 우산살 (천 안쪽에 반쯤 묻힘) + 끝 구슬
        a = TAU * i / n
        P = [(R * t * math.cos(a), R * t * math.sin(a), zt - (zt - zr) * t ** 2.1 - 0.11) for t in (0.05, 0.25, 0.45, 0.65, 0.82, 0.96)]
        _tube(k, P, 0.045, STEEL, sides=10, rough=0.35)
        k.sphere(0.075, (R * 1.005 * math.cos(a), R * 1.005 * math.sin(a), zr - 0.04), "#fff3c4", rough=0.4)
    _tube(k, [(0, 0, 0.75), (0, 0, 2.2), (0, 0, zt + 0.02)], 0.065, STEEL, sides=16, rough=0.3)
    _lathe(k, [(0, zt - 0.05), (0.17, zt - 0.02), (0.13, zt + 0.1), (0.05, zt + 0.42), (0, zt + 0.45)], YEL_DK, sides=20, rough=0.45)
    hook = [(0, 0, 1.0), (0, 0, 0.6), (0, 0, 0.3)] + [(0, 0.24 - 0.24 * math.cos(t), 0.3 - 0.24 * math.sin(t)) for t in [math.pi * i / 10 for i in range(1, 11)]] + [(0, 0.48, 0.42)]
    _tube(k, hook, 0.1, WOOD, sides=16, rough=0.5)


def nw_tray(k):
    """돈가스 식판 (2.8 x 1.9): 돈가스, 밥, 국, 양배추, 방울토마토. 판 윗면 z 0.1."""
    _prism(k, _round_rect(2.8, 1.9, 0.22, 6), 0.1, "#d3dae3", "xy", 0.05, rough=0.35)
    P = _round_rect(2.74, 1.84, 0.2, 6)
    _loop(k, [(x, y, 0.12) for x, y in P], 0.075, "#e6ebf1", sides=12, rough=0.3)
    _prism(k, _round_rect(1.45, 0.98, 0.14, 5, -0.52, 0.34), 0.08, "#ffffff", "xy", 0.17, rough=0.35)       # 접시 0.21
    for i in range(5):                                             # 썬 돈가스
        x = -0.98 + 0.225 * i
        k.box((0.19, 0.78 - 0.06 * abs(i - 2), 0.2), (x, 0.38, 0.33 + 0.012 * (i % 2)), "#c98336", rot=(0, 0, 3 * (i - 2)), rough=0.95, bevel=0.06)
    _tube(k, [(-1.02, 0.42, 0.45), (-0.75, 0.32, 0.465), (-0.52, 0.45, 0.47), (-0.25, 0.33, 0.465), (-0.05, 0.4, 0.45)], [0.05, 0.085, 0.09, 0.085, 0.05], "#6b2f16", sides=12, rough=0.25)
    for i, (x, y, c) in enumerate(((0.06, 0.52, "#cfe8a0"), (0.09, 0.22, "#b5da7c"), (-0.02, 0.08, "#cfe8a0"))):
        k.sphere(0.17, (x, y, 0.27), c, scale=(0.85, 1.0, 0.75), rough=0.8)
    for x, c, z, dome in ((0.78, "#ffffff", 0.11, True), (0.78, "#c98a3a", 0.11, False)):
        y = 0.43 if dome else -0.45
        _lathe(k, [(0, z), (0.26, z), (0.38, z + 0.2), (0.42, z + 0.36), (0.37, z + 0.36), (0.33, z + 0.26), (0, z + 0.26)], "#f4f6f8" if dome else "#3f4a5c", center=(x, y, 0), sides=32, rough=0.35)
        if dome:
            k.sphere(0.36, (x, y, z + 0.3), "#fffdf5", scale=(1, 1, 0.62), rough=0.9)
        else:
            _lathe(k, [(0, z + 0.2), (0.345, z + 0.2), (0.345, z + 0.3), (0, z + 0.3)], c, center=(x, y, 0), sides=32, rough=0.25)
            for a in (0.4, 2.4, 4.4):
                k.sphere(0.08, (x + 0.17 * math.cos(a), y + 0.17 * math.sin(a), z + 0.32), "#6fae4a", scale=(1, 1, 0.6), rough=0.6)
    _prism(k, _round_rect(1.2, 0.55, 0.1, 5, -0.5, -0.55), 0.08, "#ffffff", "xy", 0.17, rough=0.35)          # 반찬 칸
    for x, c in ((-0.86, "#e2413a"), (-0.62, "#e2413a"), (-0.36, "#ffd24a"), (-0.13, "#ffd24a")):
        k.sphere(0.115, (x, -0.55, 0.3), c, rough=0.35)


def nw_camera(k):
    """검은 카메라 (손 소품, 폭 1.15, 렌즈 +y, 상표·글씨 없음)."""
    _plate(k, 1.15, 0.72, 0.42, BLK, cz=0.38, r=0.12, rough=0.45)
    _plate(k, 1.25, 0.3, 0.52, BLK2, cz=0.36, r=0.05, rough=0.85)
    _plate(k, 0.44, 0.26, 0.32, BLK, cz=0.8, r=0.1, rough=0.45)
    _plate(k, 0.3, 0.13, 0.1, "#fff6d6", y=0.16, cz=0.82, r=0.05, rough=0.3, emit=0.5)
    for r, y0, y1, c in ((0.33, 0.15, 0.36, BLK), (0.285, 0.2, 0.56, BLK2), (0.32, 0.5, 0.62, "#aeb6c2")):
        k.cyl(r, y1 - y0, (0, (y0 + y1) / 2, 0.38), c, rot=(-90, 0, 0), sides=36, rough=0.4, bevel=0.02)
    k.sphere(0.235, (0, 0.6, 0.38), "#2d4f86", scale=(1, 0.42, 1), rough=0.12)
    k.sphere(0.055, (0.08, 0.69, 0.47), "#ffffff", scale=(1, 0.5, 1), rough=0.3, emit=0.4)
    k.cyl(0.09, 0.12, (-0.4, 0, 0.78), "#d5463c", sides=20, rough=0.4, bevel=0.02)
    k.cyl(0.12, 0.1, (0.4, 0, 0.77), "#aeb6c2", sides=24, rough=0.35, bevel=0.02)
    _plate(k, 0.62, 0.4, 0.06, "#8fb7d9", y=-0.29, cz=0.38, r=0.05, rough=0.25)


# ================================================================== 전단 무리
def nw_flyers(k):
    """전단 16장이 팔랑팔랑 떨어짐 (48프레임 이음매 없는 반복, x -10..10, y -6..10, z 0..14)."""
    r = random.Random(12)
    for i in range(16):
        x = -8.6 + 17.2 * ((i * 7) % 16) / 15 + r.uniform(-0.4, 0.4)
        y = -4.8 + 13.4 * ((i * 5) % 16) / 15
        ph, sw, a0, dr = i * 3, r.uniform(0.7, 1.2), r.uniform(0, TAU), r.choice((-1, 1))
        p = _pivot(k, "fly%02d" % i, (0, 0, 0), lambda kk: _flyer(kk, cz=-FH / 2))
        P, R, S = [], [], []
        for f in range(49):
            q = (f + ph) % 48
            if f == 48:
                q = ph % 48
            t = q / 47.0
            w = TAU * 1.5 * t + a0
            P.append((1 + f, (x + sw * math.sin(w), y + 0.5 * math.cos(w * 0.8), 13.6 - 13.1 * t)))
            R.append((1 + f, (-38 + 26 * math.sin(w + 0.9), 30 * math.cos(w), dr * (70 * t - 35) + 14 * math.sin(w))))
            s = min(1.0, t / 0.08, (1 - t) / 0.08)
            S.append((1 + f, (max(0.0, s),) * 3))
        _keys(p, "location", P, "LINEAR", cyc=True)
        _keys(p, "rotation_euler", R, "LINEAR", cyc=True, deg=True)
        _keys(p, "scale", S, "LINEAR", cyc=True)


def nw_flyer_shot(k):
    """전단 한 장이 1->14 에 (0,0,3.6) 에서 앞(+y)으로 날아가 (0,9) 바닥에 납작하게 닿음. 그 뒤 그대로."""
    p = _pivot(k, "shot", (0, 0, 3.6), lambda kk: _flyer(kk, bend=0.0, th=0.06, cz=-FH / 2))
    P, R = [], []
    for f in range(1, 15):
        t = (f - 1) / 13.0
        e = 1 - (1 - t) ** 1.5
        P.append((f, (0.35 * math.sin(math.pi * t), 9 * e, 0.09 + 3.51 * (1 - t ** 2.2) + 0.9 * math.sin(math.pi * t) * (1 - t))))
        R.append((f, (90 * _smooth(t / 0.92) + 14 * math.sin(TAU * t) * (1 - t), 18 * math.sin(TAU * 1.2 * t) * (1 - t), 20 * _smooth(t))))
    _keys(p, "location", P, "LINEAR")
    _keys(p, "rotation_euler", R, "LINEAR", deg=True)


COPY_MOUTH_Z = 2.2              # 복사기 종이 입구 높이 (세트에 맞춰 props 의 z 로 옮기거나 이 값을 바꿈)
COPY_PILE_Z = 0.85


def _pile(k, h, seed, w=FW, d=FH, step=0.16, top=True, jit=0.07):
    r = random.Random(seed)
    n = max(1, int(round(h / step)))
    for i in range(n):
        g = h / n
        def b(kk):
            _prism(kk, _round_rect(w, d, 0.05, 3), g - 0.05, FLYER, "xy", (g - 0.05) / 2, rough=0.9)
            if i < n - 1:
                _prism(kk, _round_rect(w - 0.2, d - 0.2, 0.05, 3), 0.13, "#cfc6b2", "xy", g - 0.03, rough=0.9)
            elif top:
                _lay(kk, w - 0.08, d - 0.08, g, "nw_flyer", v=(0.0, 1.0))
        _pivot(k, "pile%d" % i, (r.uniform(-jit, jit), r.uniform(-jit, jit), g * i), b, rot=(0, 0, r.uniform(-5, 5)))


def nw_copystream(k):
    """복사기 입구 (0,0,COPY_MOUTH_Z = 2.2) 에서 전단이 12프레임마다 한 장씩 나와 앞 더미 (0,1.75) 에 쌓임 (48프레임 반복)."""
    def pile(kk):
        _pile(kk, COPY_PILE_Z, 3, top=False, jit=0.04)
    yp = 1.75
    _pivot(k, "copy_pile", (0, yp, 0), pile)
    zt = COPY_PILE_Z
    for i in range(4):
        yaw = 3                                                    # 모두 같은 각도 = 덮인 장이 사라질 때 티가 안 남
        p = _pivot(k, "copy%d" % i, (0, 0, 0), lambda kk: _pivot(kk, "lay", (0, 0, 0), lambda k3: _flyer(k3, bend=0.0, th=0.05, cz=-FH / 2), rot=(90, 0, 0)))
        P, R, S = [], [], []
        for f in range(49):
            q = (f - 12 * i) % 48
            if q <= 9:                                              # 입구에서 밀려 나옴
                t = q / 9.0
                pos, rx, rz, s = (0, -1.0 + 1.75 * t, COPY_MOUTH_Z), 0.0, 0.0, 1.0 if q else 0.0
            elif q <= 20:                                           # 포물선으로 떨어짐
                t = (q - 9) / 11.0
                pos = (0, 0.75 + (yp - 0.75) * (1 - (1 - t) ** 1.6), COPY_MOUTH_Z - (COPY_MOUTH_Z - zt - 0.13) * t ** 1.8)
                rx, rz, s = -16 * math.sin(math.pi * t), yaw * _smooth(t), 1.0
            else:                                                   # 다음 장들이 덮는 동안 더미 속으로 서서히 가라앉음
                t = min(1.0, (q - 20) / 24.0)
                pos, rx, rz, s = (0, yp, zt + 0.13 - 0.20 * t), 0.0, yaw, 1.0 if q <= 34 else 0.0
            P.append((1 + f, pos))
            R.append((1 + f, (rx, 0, rz)))
            S.append((1 + f, (s,) * 3))
        _keys(p, "location", P, "LINEAR", cyc=True)
        _keys(p, "rotation_euler", R, "LINEAR", cyc=True, deg=True)
        _keys(p, "scale", S, "CONSTANT", cyc=True)


def nw_stack(k):
    """전단 더미 (1.5 x 2, 높이 1.6)."""
    _pile(k, 1.6, 9)


# ================================================================== 이불
def _blanket(k, H, hz, hr=0.88):
    """이불 덩어리 (폭 5, 높이 H). 앞(+y)에 얼굴 구멍 (가운데 높이 hz, 반지름 hr). 인물은 (0,0) 에 앉음. 속은 빈 껍질."""
    seg, rings = 72, 26
    rx, rb, rf = 2.42, 1.75, 0.95                                   # 옆, 뒤, 앞 반지름
    e = math.asin(max(-0.9, min(0.9, (hz - 0.42 * H) / (0.58 * H))))  # 구멍 방향의 올림각

    def shell(sc, a0):
        V = []
        for i in range(rings + 1):
            a = a0 + (math.pi - a0) * (i / rings) ** 1.15
            for j in range(seg):
                p = TAU * j / seg
                dx, dy, dz = math.sin(a) * math.cos(p), math.cos(a), math.sin(a) * math.sin(p)
                dy, dz = dy * math.cos(e) - dz * math.sin(e), dy * math.sin(e) + dz * math.cos(e)
                if dz < 0:                                             # 아래쪽은 오므라들지 않고 곧게 내려옴
                    g = min(1.22, 1 / max(0.05, math.hypot(dx, dy)))
                    dx, dy = dx * g, dy * g
                fold = 1 + 0.022 * math.sin(a) ** 2 * math.sin(9 * p + 2.0 * a) + 0.02 * math.sin(3 * p - 4 * a)
                q = sc * fold
                x, y = rx * dx * q, (rf if dy > 0 else rb) * dy * q
                z = 0.42 * H + (0.58 * H * dz * q)
                if z < 0.03:                                          # 바닥에서는 옆으로 퍼짐
                    g = 1 + 0.10 * min(1.0, (0.03 - z) / (0.4 * H))
                    x, y, z = x * g, y * g, 0.03 if sc == 1 else 0.08
                zl = 1.2 if H > 3 else 0.45
                low = _smooth(1 - (z - zl) / max(0.4, hz - hr - zl))         # 다리를 덮는 앞자락
                y += (1.9 if H > 3 else 1.3) * low * min(1.0, max(0.0, dy) * 1.6) ** 0.6 * _smooth(i / 5.0)
                V.append((x, y, z))
        return V
    a0 = 0.52
    from mathutils import Vector
    A = shell(1.0, a0)
    m = len(A)
    Q = [Vector(v) for v in A]
    B = []
    for i in range(rings + 1):                                        # 안쪽 껍질 = 겉면을 법선 방향으로 0.13 들임 (겉과 겹치지 않게)
        for j in range(seg):
            c = i * seg + j
            u = Q[i * seg + (j + 1) % seg] - Q[i * seg + j - 1 + (seg if j == 0 else 0)]
            w = Q[min(i + 1, rings) * seg + j] - Q[max(i - 1, 0) * seg + j]
            nn = w.cross(u)
            nn = nn.normalized() if nn.length > 1e-7 else Vector((0, 0, 0))
            q = Q[c] + nn * 0.13 * 1
            B.append((q.x, q.y, max(q.z, 0.08)))
    F, M = [], []
    for i in range(rings):
        for j in range(seg):
            a, b = i * seg + j, i * seg + (j + 1) % seg
            F += [(a, b, b + seg, a + seg), (m + a, m + a + seg, m + b + seg, m + b)]
            M += [0, 1]
    for j in range(seg):
        F.append((j, (j + 1) % seg, m + (j + 1) % seg, m + j))
        M.append(0)
    ob = _mesh(k, A + B, F, QUILT, 0.9, mats=M, extra=((QUILT_IN, 0.95, 0.0),))
    ring = [tuple((A[j][c] + B[j][c]) / 2 for c in range(3)) for j in range(seg)]
    _loop(k, ring, 0.17, TRIM, sides=16)       # 얼굴 둘레 도톰한 단
    return ob


def nw_blanket(k):
    """침대 위 이불 덩어리 (폭 5, 높이 2.6, 앞 구멍 가운데 z 1.45). 웅크리거나 엎드린 인물용."""
    _blanket(k, 2.6, 1.45)


def _duvet(k):
    """침대에 앉은 은찬이 턱까지 끌어올린 진짜 이불: 몸 앞에서 다리를 덮고 침대 앞으로 늘어짐.
    원점 = 매트리스 윗면의 앉은 자리. 위쪽 끝은 하얀 단을 접어 내림."""
    from mathutils import Vector
    X0, X1, nx, ns = -2.6, 2.6, 80, 64
    # 옆에서 본 길 (y, z): 몸이 있는 가운데 / 몸 바깥 (매트리스에 납작)
    C = [(0.86, 2.04), (1.02, 1.98), (1.16, 1.66), (1.42, 1.36), (1.9, 1.24), (2.4, 1.2), (2.78, 1.0), (2.9, 0.5), (2.92, -0.1), (2.95, -0.75)]
    S = [(0.55, 0.3), (0.75, 0.33), (1.0, 0.34), (1.3, 0.34), (1.62, 0.33), (1.95, 0.3), (2.3, 0.2), (2.5, -0.05), (2.58, -0.4), (2.62, -0.8)]

    def cr(P, u):                                                   # 부드러운 곡선 (캣멀롬)
        q = u * (len(P) - 1)
        a = min(len(P) - 2, int(q))
        f = q - a
        g = lambda n: P[max(0, min(len(P) - 1, n))]
        return [0.5 * (2 * g(a)[c] + (g(a + 1)[c] - g(a - 1)[c]) * f + (2 * g(a - 1)[c] - 5 * g(a)[c] + 4 * g(a + 1)[c] - g(a + 2)[c]) * f * f
                       + (3 * g(a)[c] - g(a - 1)[c] - 3 * g(a + 1)[c] + g(a + 2)[c]) * f ** 3) for c in (0, 1)]

    def base(x, u):
        w = 1 - _smooth((abs(x) - (1.72 - 0.1 * u)) / 0.95)
        a, b = cr(C, u), cr(S, u)
        y, z = b[0] + (a[0] - b[0]) * w, b[1] + (a[1] - b[1]) * w
        z += 0.12 * w * (1 - _smooth(u / 0.25)) * min(1.0, abs(x) / 1.2) ** 2       # 어깨 쪽이 살짝 높음
        r = _smooth((u - 0.12) / 0.15)
        y += 0.055 * r * math.sin(2.6 * x + 1.0 + 1.5 * u) * _smooth((u - 0.55) / 0.3)   # 늘어진 앞자락 주름
        z += 0.05 * r * w * math.sin(3.1 * x + 5.0 * u) * (1 - _smooth((u - 0.55) / 0.2))
        return Vector((x, y, z))

    def normal(x, u):
        e = 0.01
        a = base(x + e, u) - base(x - e, u)
        b = base(x, min(1, u + e)) - base(x, max(0, u - e))
        n = a.cross(b)
        n.normalize()
        return n if n.y + n.z > 0 else -n

    def sheet(xa, xb, ua, ub, mx, ms, th, lift, col, puff):
        T, Bt = [], []
        for i in range(mx + 1):
            fx = i / mx
            x = xa + (xb - xa) * fx
            for q in range(ms + 1):
                fu = q / ms
                u = ua + (ub - ua) * fu
                n = normal(x, u)
                ed = min(1.0, min(fx, 1 - fx) * (xb - xa) / 0.16, min(fu, 1 - fu) * (ub - ua) * 6.0 / 0.16)   # 가장자리는 둥글게
                rd = math.sqrt(max(0.0, 1 - (1 - ed) ** 2))
                pf = puff * abs(math.sin(math.pi * (x - X0) / 0.9)) ** 0.5 * abs(math.sin(math.pi * u * 6.0 / 0.95)) ** 0.5 if puff else 0.0
                c = base(x, u) + n * lift
                T.append(tuple(c + n * (th / 2 * rd + pf * rd)))
                Bt.append(tuple(c - n * (th / 2 * rd)))
        m, w = len(T), ms + 1
        F = []
        for i in range(mx):
            for q in range(ms):
                a, b, c, d = i * w + q, (i + 1) * w + q, (i + 1) * w + q + 1, i * w + q + 1
                F += [(a, b, c, d), (m + a, m + d, m + c, m + b)]
        for q in range(ms):
            for i, s in ((0, 1), (mx, -1)):
                a, b = i * w + q, i * w + q + 1
                F.append((a, b, m + b, m + a) if s > 0 else (b, a, m + a, m + b))
        for i in range(mx):
            for q, s in ((0, -1), (ms, 1)):
                a, b = i * w + q, (i + 1) * w + q
                F.append((a, b, m + b, m + a) if s < 0 else (b, a, m + a, m + b))
        return _mesh(k, T + Bt, F, col, 0.9)
    obs = [sheet(X0, X1, 0.02, 1.0, nx, ns, 0.2, 0.0, QUILT, 0.075)]
    obs.append(sheet(X0 - 0.05, X1 + 0.05, 0.0, 0.2, nx, 18, 0.12, 0.2, TRIM, 0.0))       # 접어 내린 하얀 단
    return obs


def nw_blanket_sit(k):
    """앉은 은찬이 턱까지 끌어올린 이불."""
    _duvet(k)


def _flutter(k):
    """날아가는 이불: 앉은 모양이 펴지면서 천처럼 물결침 (1->14 프레임 모양 키)."""
    for ob in _duvet(k):
        co = [tuple(v.co) for v in ob.data.vertices]
        ob.shape_key_add(name="Basis")
        for f in range(2, 15):
            a = _smooth((f - 1) / 8.0)
            sk = ob.shape_key_add(name="f%02d" % f)
            for q, (x, y, z) in zip(sk.data, co):
                g = (x + 2.6) / 5.2                                         # 앞서 가는 쪽(+x) 0.6, 뒤따르는 쪽 1.0
                w = a * (1.0 - 0.4 * max(0.0, min(1.0, g)))
                h = max(0.0, min(1.0, (2.1 - z) / 2.8))                      # 아래 자락일수록 크게
                y2 = y + 0.45 * min(1.0, (f - 1) / 2.0) + w * (0.28 + 0.62 * h) * math.sin(1.5 * x + 1.1 * z + 0.95 * f)
                z2 = z + w * (0.42 * math.sin(1.35 * x + 0.95 * f + 0.6) + 0.55 * h * math.sin(0.9 * x - 0.8 * f))
                x2 = x - a * 0.7 * h * (0.6 + 0.4 * math.sin(0.8 * f)) + a * 0.12 * x
                q.co = (x2, y2, z2)
            for n, v in ((f - 1, 0.0), (f, 1.0), (f + 1, 0.0)):
                if n <= 14:
                    sk.value = v
                    sk.keyframe_insert("value", frame=n)
        T._interp(ob.data.shape_keys, "LINEAR")


def _blanket_off(k, H, hz, fn=None):
    fn = fn or (lambda k3: _blanket(k3, H, hz))
    p = _pivot(k, "blanket_fly", (0, 0, 0), lambda kk: _pivot(kk, "blanket_c", (0, 0, -H / 2), fn))
    P, R, S = [], [], []
    for f in range(1, 15):
        t = (f - 1) / 13.0
        up = math.sin(math.pi * min(1.0, t * 0.8 + 0.0)) if t < 1 else math.sin(math.pi * 0.8)
        P.append((f, (12.5 * _smooth(max(0.0, t - 0.16) / 0.84) ** 1.1, -0.8 * t, H / 2 + (H + 2.0) * up)))
        R.append((f, (-22 * math.sin(math.pi * t), 150 * _smooth(t) * t, 25 * t)))
        q = math.sin(math.pi * t)
        S.append((f, (1 + 0.16 * q, 1 + 0.05 * q, 1 - 0.32 * q)))
    S.append((15, (0, 0, 0)))
    _keys(p, "location", P, "LINEAR")
    _keys(p, "rotation_euler", R, "LINEAR", deg=True)
    _keys(p, "scale", S, "LINEAR")


def nw_blanket_off(k):
    """1->14: 이불(높이 2.6)이 위로 걷혀 화면 왼쪽(+x) 밖으로 날아감, 15 에 사라짐."""
    _blanket_off(k, 2.6, 1.45)


def nw_blanket_sit_off(k):
    """1->14: 높은 이불(nw_blanket_sit)이 걷혀 날아감."""
    _blanket_off(k, 2.2, 0.0, _flutter)


# ------------------------------------------------------------------ 목록
NAMES = ("nw_page_top nw_page_change nw_page_bad nw_page_full nw_page_tear nw_page_corner nw_hand_top nw_hand_full nw_hand_old nw_land_old nw_land_top nw_hand_half nw_hand_flyer nw_hand_bundle "
         "nw_umbrella nw_tray nw_camera nw_flyers nw_flyer nw_flyer_shot nw_copystream nw_stack nw_blanket nw_blanket_sit nw_blanket_off nw_blanket_sit_off").split()


def _build(name):
    raw = globals()[name]
    fn = G._clean(raw)

    def b(k):
        fn(k)
    b.__doc__ = raw.__doc__
    return b


BUILDERS = {n: _build(n) for n in NAMES}

_R = (-90.0, 0.0, 0.0)
_TOP = dict(size=(9.0, 0.4, 9.1))
_BL, _BS = dict(size=(5.2, 4.6, 2.7)), dict(size=(5.2, 5.0, 4.0))
SIZES = {
    "nw_page_top": dict(_TOP), "nw_page_change": dict(_TOP), "nw_page_bad": dict(_TOP), "nw_page_full": dict(size=(9.0, 0.4, 14.4)),
    "nw_page_tear": dict(size=(9.0, 0.4, 14.4)), "nw_page_corner": dict(size=(9.0, 0.4, 10.0)),
    "nw_hand_top": dict(size=(2.1, 0.2, 2.1), hand=True, grip=(0.0, -0.55, -1.2), hold_rot=_R),
    "nw_hand_full": dict(size=(2.1, 0.2, 3.36), hand=True, grip=(0.0, -1.2, -1.2), hold_rot=_R),
    "nw_hand_old": dict(size=(2.1, 0.2, 3.36), hand=True, grip=(0.0, -1.2, -1.2), hold_rot=_R),
    "nw_land_old": dict(size=(2.1, 3.2, 1.5)), "nw_land_top": dict(size=(2.1, 2.1, 1.0)),
    "nw_hand_half": dict(size=(2.1, 0.2, 1.4), hand=True, grip=(0.0, -0.5, -1.2), hold_rot=_R),
    "nw_hand_flyer": dict(size=(1.5, 0.15, 2.0), hand=True, grip=(0.0, -0.55, -1.12), hold_rot=_R),
    "nw_hand_bundle": dict(size=(2.3, 1.8, 1.7), hand=True, grip=(0.0, -2.0, -0.75), hold_rot=_R),
    "nw_umbrella": dict(size=(4.5, 4.5, 4.3), hand=True, grip=(0.0, -0.75, -1.1), hold_rot=(-90.0, 0.0, 42.0)),
    "nw_tray": dict(size=(2.9, 2.0, 0.65), hand=True, grip=(-0.8, -0.05, -1.9), hold_rot=_R),
    "nw_camera": dict(size=(1.2, 0.95, 0.95), hand=True, grip=(0.0, -0.35, -1.22), hold_rot=_R),
    "nw_flyers": dict(size=(20.0, 16.0, 14.0)), "nw_flyer": dict(size=(1.5, 0.15, 2.0)), "nw_flyer_shot": dict(size=(1.6, 11.0, 4.8)),
    "nw_copystream": dict(size=(1.7, 4.8, 2.4)), "nw_stack": dict(size=(1.7, 2.2, 1.6)),
    "nw_blanket": dict(_BL), "nw_blanket_off": dict(_BL), "nw_blanket_sit": dict(_BS), "nw_blanket_sit_off": dict(_BS),
}

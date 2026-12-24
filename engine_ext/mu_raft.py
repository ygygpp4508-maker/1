# -*- coding: utf-8 -*-
"""24편 "무인도에 라이벌과 단둘이 떨어졌다" 뗏목·나무 글씨·모래 선·모닥불·손 소품. 전부 직접 모델링 (2026-12, 상업용 OK).
완전 오리지널. 글씨는 Black Han Sans, Nanum Pen Script (둘 다 OFL, 상업용 가능) 윤곽선을 다듬은 mu_raft_letters.json.

dr_props.py 와 같은 방식: kingdom_props 끝에서 BUILDERS / SIZES 에 합쳐 proplib 에서 쓴다 (mu_raft_install.py).
바닥 z = 0, 앞 = +y (카메라 쪽), 캐릭터 키 약 5. 앞에서 보면 +x 가 화면 왼쪽.
키프레임은 장면 첫 프레임 = 1 기준. 늦추려면 props 의 delay 또는 shift_keys(root, n).

반짝임(z-fighting) 방지: 부품끼리 같은 방향 면은 0.04 이상 띄움. 가는 선·촘촘한 무늬·반투명 재질 없음. 사라짐은 크기 0.
"""
import math
import os
import random

import game_props as G
import tw_props as T

_tube, _prism, _plate, _round_rect, _lathe, _mesh = G._tube, G._prism, G._plate, G._round_rect, G._lathe, G._mesh
_keys, _pivot = T._keys, T._pivot
shift_keys = T.shift_keys
TAU = 2 * math.pi

# ------------------------------------------------------------------ 색
BARK = ("#9a6a3f", "#a87648", "#8f6039", "#a26f43", "#946540")
BARK_FAR = "#9a6a3f"
CUT = "#e8c48c"           # 통나무 자른 면
CUT_DK = "#d0a263"
VINE = "#5f9a3c"
VINE_DK = "#4a7f30"
RED = "#e2383f"
WOOD_FACE = ("#d9ab6d", "#c8955a")
CARVE_DK = "#5a3820"
SAND_LT = "#f3d9a2"
SAND_DK = "#b98f55"
WATER = "#7fdcea"
FOAM = "#ffffff"
STONE = "#8d95a3"
STONE_DK = "#6f7787"
FISH = "#5fa9d8"
FISH_BELLY = "#eaf6ff"
FISH_FIN = "#3f82b8"
ROAST = "#c9803c"
ROAST_DK = "#8f5426"
BLUE = "#2f6fe0"
BLUE_DK = "#2456b4"
PAPER = "#f6e7c1"
WHITE = "#ffffff"
EYE = "#1c2130"


def _cyc(p, attr, fn, P, step=2, deg=False):
    """fn(위상 0..1) 을 1 ~ P+1 프레임에 찍어 이음매 없이 반복."""
    n = P // step
    _keys(p, attr, [(1 + j * step, fn((j % n) / n)) for j in range(n + 1)], "LINEAR", cyc=True, deg=deg)


def _sin(u, k=1, ph=0.0):
    return math.sin(TAU * (k * u + ph))


def _smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------ 재질
def _lin(c):
    v = [int(c[i:i + 2], 16) / 255.0 for i in (1, 3, 5)]
    return tuple(q / 12.92 if q <= 0.04045 else ((q + 0.055) / 1.055) ** 2.4 for q in v) + (1.0,)


def _nodemat(key, make):
    """proplib 재질 창고를 같이 씀 (장면을 새로 열면 같이 비워짐)."""
    import bpy
    import proplib
    if key not in proplib._MATS:
        m = bpy.data.materials.new("mu_" + str(key[1]))
        m.use_nodes = True
        make(m.node_tree)
        proplib._MATS[key] = m
    return proplib._MATS[key]


def _ramp(nt, stops):
    r = nt.nodes.new("ShaderNodeValToRGB")
    el = r.color_ramp.elements
    while len(el) < len(stops):
        el.new(0.5)
    for e, (p, c) in zip(el, stops):
        e.position, e.color = p, _lin(c)
    return r


def _wood(axis, a, b, scale=1.0):
    """넓고 부드러운 나뭇결 (axis 방향으로 길게 늘인 부드러운 얼룩, 가는 선 없음)."""
    def make(nt):
        bs = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        tc, mp, nz = (nt.nodes.new(t) for t in ("ShaderNodeTexCoord", "ShaderNodeMapping", "ShaderNodeTexNoise"))
        mp.inputs["Scale"].default_value = tuple(scale * (0.16 if i == axis else 1.15) for i in range(3))
        nz.inputs["Scale"].default_value = 1.0
        nz.inputs["Detail"].default_value = 0.0
        rp = _ramp(nt, [(0.36, b), (0.64, a)])
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], nz.inputs["Vector"])
        nt.links.new(nz.outputs[0], rp.inputs["Fac"])
        nt.links.new(rp.outputs["Color"], bs.inputs["Base Color"])
        bs.inputs["Roughness"].default_value = 0.85
        bs.inputs["Specular IOR Level"].default_value = 0.2
    return _nodemat(("mu", "wood%d%s%s%.2f" % (axis, a, b, scale)), make)


def _glow(tag, h, stops, strength):
    """물체 높이(z 0..h)에 따라 색이 부드럽게 바뀌는 불빛 재질."""
    def make(nt):
        out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
        tc, sp, mr, em = (nt.nodes.new(t) for t in ("ShaderNodeTexCoord", "ShaderNodeSeparateXYZ", "ShaderNodeMapRange", "ShaderNodeEmission"))
        mr.inputs["From Max"].default_value = h
        rp = _ramp(nt, stops)
        nt.links.new(tc.outputs["Object"], sp.inputs[0])
        nt.links.new(sp.outputs["Z"], mr.inputs["Value"])
        nt.links.new(mr.outputs[0], rp.inputs["Fac"])
        nt.links.new(rp.outputs["Color"], em.inputs["Color"])
        em.inputs["Strength"].default_value = strength
        nt.links.new(em.outputs[0], out.inputs["Surface"])
    return _nodemat(("mu", "glow" + tag), make)


def _setmat(ob, m, slot=0):
    ob.data.materials[slot] = m
    return ob


def _shade(c, f):
    return "#%02x%02x%02x" % tuple(max(0, min(255, int(round(int(c[i:i + 2], 16) * f)))) for i in (1, 3, 5))


# ================================================================== 통나무·뗏목
def _log(k, R, L, col, seed=0, sides=28, ends=True):
    """통나무 (가운데 = 원점, 길이 방향 y). 자른 면은 두 단으로 도톰하게."""
    r = random.Random(seed)

    def b(kk):
        n = 12
        prof = [(0.0, -L / 2), (R * 0.9, -L / 2), (R * 0.985, -L / 2 + 0.07)]
        for i in range(1, n):
            prof.append((R * (1.0 - 0.035 * r.random()), -L / 2 + 0.07 + (L - 0.14) * i / n))
        prof += [(R * 0.985, L / 2 - 0.07), (R * 0.9, L / 2), (0.0, L / 2)]
        _setmat(_lathe(kk, prof, col, sides=sides), _wood(2, col, _shade(col, 0.84), 1.0))
        if ends:
            for s in (-1, 1):
                for rr, h, c, q in ((0.78, 0.06, CUT, 0.05), (0.46, 0.115, CUT_DK, 0.1), (0.22, 0.165, CUT, 0.15)):
                    z = s * L / 2
                    _lathe(kk, [(0.0, z - s * q), (R * rr, z - s * q), (R * rr, z + s * (h - 0.025)), (R * rr - 0.025, z + s * h), (0.0, z + s * h)],
                           c, sides=sides, rough=0.85)
    return b


def _put_log(k, x, y, z, R, L, col, seed=0, rot=(90, 0, 0), **kw):
    return _pivot(k, "mu_log", (x, y, z), _log(k, R, L, col, seed, **kw), rot=rot)


LOG_R, LOG_GAP = 0.4, 0.82


def _raft_logs(k, idx, vines=(-2.5, 2.5), stagger=True, far=False):
    dy = (0.12, -0.1, 0.06, -0.14, 0.1)
    ln = (6.8, 7.0, 6.9, 7.0, 6.75)
    x0 = -(len(idx) - 1) / 2.0
    for j, i in enumerate(idx):
        x = (x0 + j) * LOG_GAP
        _put_log(k, x, dy[i] if stagger else 0, LOG_R, LOG_R, ln[i] - 0.33, BARK[i], 10 + i, sides=20 if far else 28, ends=not far or True)
        for y in vines:
            for q, t in enumerate((-0.17, 0.0, 0.17) if not far else (0.0,)):              # 덩굴 세 겹: 통나무마다 한 바퀴
                k.torus(LOG_R + 0.015, 0.085 if not far else 0.16, (x, y + t, LOG_R), (VINE, VINE_DK, VINE)[q], rot=(90, 0, 4 * (1 if j % 2 else -1)),
                        seg=28, ring=10, rough=0.75)
    return x0 * LOG_GAP


def _vine_knot(k, x, y, z=0.86):
    k.sphere(0.19, (x, y, z), VINE_DK, scale=(1.2, 1.0, 0.62), rough=0.75)
    for s, a in ((-1, 0.5), (1, 0.35)):
        k.sphere(1.0, (x + s * 0.27, y + a * 0.3, z + 0.02), VINE, scale=(0.21, 0.12, 0.055), rough=0.7)


def _flag(k, w=2.0, h=1.35, amp=0.2, P=24, col=RED, thick=0.07):
    """바람에 나부끼는 빨간 천 (원점 = 깃대 쪽 위아래 가운데, -x = 화면 오른쪽으로 뻗음, P프레임 반복)."""
    nx, nz = 20, 8

    def off(t, u):
        return amp * t ** 0.8 * math.sin(TAU * (0.95 * t - u))
    V, F = [], []
    for s in (-1, 1):
        for i in range(nx + 1):
            t = i / nx
            for j in range(nz + 1):
                v = j / nz - 0.5
                V.append((-w * t, s * thick / 2, v * h * (1 - 0.1 * t) - 0.1 * t * t))
    m = nz + 1
    B = (nx + 1) * m
    for i in range(nx):
        for j in range(nz):
            a = i * m + j
            F += [(a, a + m, a + m + 1, a + 1), (B + a, B + a + 1, B + a + m + 1, B + a + m)]
    for i in range(nx):
        for j in (0, nz):
            a, b = i * m + j, (i + 1) * m + j
            F.append((a, b, B + b, B + a))
    for j in range(nz):
        for i in (0, nx):
            a, b = i * m + j, i * m + j + 1
            F.append((a, b, B + b, B + a))
    ob = _mesh(k, V, F, col, 0.8)
    for e in ob.data.edges:                                       # 천 테두리는 또렷하게
        pass
    _wave_keys(ob, lambda co, u: (0, off(min(1, max(0, -co.x / w)), u), 0), P)
    return ob


def _wave_keys(ob, fn, P, ph=0.0, cycles=1):
    """fn(co, u) = 흐르는 사인 모양의 어긋남. 사인·코사인 모양 키 두 개로 P프레임 이음매 없이 반복."""
    ob.shape_key_add(name="Basis")
    for nm, u in (("a", 0.0), ("b", -0.25)):
        sk = ob.shape_key_add(name=nm)
        sk.slider_min, sk.slider_max = -1.0, 1.0
        for v in sk.data:
            d = fn(v.co.copy(), u)
            v.co.x += d[0]
            v.co.y += d[1]
            v.co.z += d[2]
    kb = ob.data.shape_keys
    n = 24 * cycles if 24 * cycles <= P else P
    for nm, g in (("a", math.cos), ("b", lambda a: -math.sin(a))):
        for j in range(n + 1):
            kb.key_blocks[nm].value = g(TAU * (cycles * j / n + ph))
            kb.key_blocks[nm].keyframe_insert("value", frame=1 + P * j / n)
    T._interp(kb, "LINEAR", True)


def _mast(k, y=-2.35, H=5.4, far=False):
    _tube(k, [(0, y, 0.5), (0.03, y, 2.0), (-0.02, y, 3.8), (0, y, H)], [0.17, 0.155, 0.14, 0.12], BARK[2], sides=18, rough=0.85)
    k.sphere(0.15, (0, y, H), CUT, scale=(1, 1, 0.7), rough=0.85)
    for z in (0.92, 1.08):
        k.torus(0.2, 0.085, (0, y, z), VINE if z < 1 else VINE_DK, seg=24, ring=10, rough=0.75)
    f = _pivot(k, "mu_flag", (-0.1, y, H - 0.95), lambda kk: _flag(kk, *((2.0, 1.35) if not far else (2.9, 1.9)), P=24 if not far else 48))
    for dz in (0.52, -0.52):
        k.torus(0.15, 0.06, (0, y, H - 0.95 + dz), VINE_DK, seg=20, ring=8, rough=0.75)
    return f


def _raft(k):
    _raft_logs(k, range(5))
    for x, y in ((-0.82, 2.5), (0.82, -2.5)):
        _vine_knot(k, x, y, 0.89)
    _mast(k)


def mu_raft(k):
    """통나무 5개를 덩굴로 묶은 뗏목 (폭 4.2, 길이 7, 윗면 z 0.8, 앞 +y). 돛대에 빨간 천 깃발 (24프레임 나부낌)."""
    _raft(k)


def mu_raft_float(k):
    """물 위에서 천천히 흔들리는 뗏목 (48프레임 반복). 원점 z = 바닥: 물 면 z 0.55 에 띄우려면 z 0.15 쯤에 놓기."""
    p = _pivot(k, "raft_float", (0, 0, 0), _raft)
    _cyc(p, "location", lambda u: (0.05 * _sin(u, 1, 0.2), 0, 0.08 * _sin(u)), 48)
    _cyc(p, "rotation_euler", lambda u: (2.2 * _sin(u, 1, 0.12), 2.6 * _sin(u, 1, 0.4), 0.8 * _sin(u, 1, 0.65)), 48, deg=True)


def mu_raft_far(k):
    """멀리서 보이는 단순한 뗏목 (같은 색, 깃발을 크게, 48프레임 흔들림)."""
    def b(kk):
        _raft_logs(kk, range(5), far=True)
        _mast(kk, far=True)
    p = _pivot(k, "raft_far", (0, 0, 0), b)
    _cyc(p, "location", lambda u: (0, 0, 0.12 * _sin(u)), 48)
    _cyc(p, "rotation_euler", lambda u: (2.5 * _sin(u, 1, 0.12), 3.5 * _sin(u, 1, 0.4), 0), 48, deg=True)


def mu_raft_part1(k):
    """만드는 중 1: 나란히 놓은 통나무 2개."""
    _raft_logs(k, (1, 2), vines=())


def mu_raft_part2(k):
    """만드는 중 2: 통나무 4개, 뒤쪽만 덩굴로 묶음 + 앞에 풀린 덩굴 한 가닥."""
    x0 = _raft_logs(k, (0, 1, 2, 3), vines=(-2.5,))
    _vine_knot(k, 0.0, -2.5, 0.9)
    pts = [(x0 - 0.75, 2.75, 0.09), (x0 - 0.5, 2.55, 0.4), (x0 - 0.2, 2.45, 0.86), (x0 + 0.5, 2.4, 0.9), (x0 + 1.25, 2.6, 0.9), (x0 + 1.7, 2.35, 0.9), (x0 + 1.95, 2.0, 0.9)]
    _tube(k, _spline(pts, 6), 0.085, VINE, sides=12, rough=0.75)


def _spline(P, n=6):
    """점들을 지나는 부드러운 곡선 (Catmull-Rom)."""
    out = []
    Q = [P[0]] + list(P) + [P[-1]]
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1], Q[i], Q[i + 1], Q[i + 2]
        for j in range(n):
            t = j / n
            out.append(tuple(0.5 * (2 * b[m] + (c[m] - a[m]) * t + (2 * a[m] - 5 * b[m] + 4 * c[m] - d[m]) * t * t + (3 * b[m] - a[m] - 3 * c[m] + d[m]) * t ** 3) for m in range(3)))
    out.append(tuple(P[-1]))
    return out


# ================================================================== 새긴 글씨
def _letters(key):
    """미리 다듬어 둔 글씨 윤곽선 (make_mu_letters.py 가 만듦)."""
    import json
    return json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "mu_raft_letters.json")))[key]


FACE_Y, DEEP = 0.3, 0.17


def _carved_board(k, lines):
    """다듬은 통나무 판 (폭 9, 높이 6, 바닥 z 0, 앞면 y 0.30). 글씨는 진짜로 0.17 깊이로 파임."""
    import bpy
    W, H = 9.0, 6.0
    # 뒤판 (나무껍질 테두리) + 파인 바닥(어두운 색)
    ob = _plate(k, W, H, 0.5, BARK[0], y=-0.12, cz=H / 2, r=0.55, rough=0.9)                       # 앞면 0.13 = 파인 바닥
    _setmat(ob, _wood(0, CARVE_DK, _shade(CARVE_DK, 0.9), 0.5))
    rim = _round_rect(W, H, 0.55, 6, 0, H / 2)
    pts = [(p[0] * 0.985, 0.1, H / 2 + (p[1] - H / 2) * 0.98) for p in rim]
    i0 = max(range(len(pts)), key=lambda i: (pts[i][2] < 1, pts[i][0]))                          # 이음매는 아래 모서리에서 한 번만 맞닿게
    pts = pts[i0:] + pts[:i0]
    m0 = tuple((a + b) / 2 for a, b in zip(pts[-1], pts[0]))
    _setmat(_tube(k, [m0] + pts + [m0], 0.26, BARK[0], sides=16, rough=0.9), _wood(0, BARK[1], BARK[2], 0.6))
    # 앞판: 글씨 구멍이 뚫린 평평한 판 (2D 커브 채우기 = 짝홀 규칙)
    cu = bpy.data.curves.new("mu_carve", "CURVE")
    cu.dimensions, cu.fill_mode = "2D", "BOTH"
    bev = 0.012
    th = FACE_Y - 0.09                                                                          # 뒤는 바닥판 속(0.09)에 묻힘
    cu.extrude, cu.bevel_depth, cu.bevel_resolution = th / 2 - bev, bev, 2
    cu.offset = -bev
    face = [(p[0], p[1]) for p in _round_rect(W - 0.3, H - 0.3, 0.45, 6, 0, H / 2)]
    for lp in [face] + [l for ln in lines for l in ln]:
        sp = cu.splines.new("POLY")
        sp.points.add(len(lp) - 1)
        for q, (x, z) in zip(sp.points, lp):
            q.co = (-x, z, 0, 1)                                                                # 물체를 yaw 180 으로 돌려 세우므로 x 뒤집음
        sp.use_cyclic_u = True
    ob = bpy.data.objects.new("carve_face_cu", cu)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.update()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(ob)
    face_ob = bpy.data.objects.new("carve_face", me)
    bpy.context.scene.collection.objects.link(face_ob)
    face_ob.parent = k.root
    face_ob.rotation_euler = (math.radians(90), 0, math.radians(180))
    face_ob.location = (0, 0.09 + th / 2, 0)
    me.materials.clear()
    me.materials.append(_wood(0, WOOD_FACE[0], WOOD_FACE[1], 0.55))
    for p in me.polygons:
        p.use_smooth = False
        p.material_index = 0
    # 양 끝을 감은 덩굴
    for x in (-4.02, 4.02):
        for i, dx in enumerate((-0.13, 0.13)):
            _tube(k, [(x + dx, 0.2, 0.0), (x + dx, 0.36, 0.1), (x + dx * 1.2, 0.38, 1.5), (x + dx * 0.8, 0.38, 3.0), (x + dx * 1.2, 0.38, 4.5), (x + dx, 0.36, 5.9), (x + dx, 0.2, 6.02)],
                  0.11, (VINE, VINE_DK)[i], sides=14, rough=0.75)


def mu_carve1(k):
    """통나무 판 클로즈업 (폭 9, 높이 6): 새긴 글씨 한 줄 "강두를 구해 주세요" (또박또박 굵은 글씨)."""
    _carved_board(k, [_letters("line1")])


def mu_carve2(k):
    """같은 판, 두 줄: 아래에 다른 글씨체(삐뚤빼뚤 손글씨)로 "서준이를 구해 주세요"."""
    _carved_board(k, [_letters("line1"), _letters("line2")])


def mu_carve2_b(k):
    """두 줄 판. 처음엔 아래 절반을 바닷물이 덮고 있다가 1->20 프레임에 위에서부터 걷히며 둘째 줄이 드러남."""
    mu_carve2(k)
    W, top, zb = 8.3, 3.05, 0.2
    n = 60
    up = []
    for i in range(n + 1):
        x = -W / 2 + W * i / n
        up.append((x, top - zb + 0.13 * math.sin(x * 1.9) + 0.07 * math.sin(x * 3.7 + 1)))

    def sheet(kk):
        V, F = [], []
        prof = ((-0.12, 0.0), (0.0, 0.0), (0.05, -0.05), (0.07, -0.16))                            # (y, 위 가장자리에서 내려온 양): 도톰한 물
        for y, d in prof:
            V += [(x, y, z + d) for x, z in up]
        V += [(x, 0.07, 0.0) for x, z in up]
        V += [(x, -0.12, 0.0) for x, z in up]
        m = n + 1
        for r in range(5):
            for i in range(n):
                F.append((r * m + i, r * m + i + 1, (r + 1) * m + i + 1, (r + 1) * m + i))
        for i in (0, n):
            F.append(tuple(r * m + i for r in range(6)))
        _mesh(kk, V, F, WATER, 0.25, 0.15)
    p = _pivot(k, "carve_water", (0, FACE_Y + 0.08, zb), sheet)
    foam = _pivot(k, "carve_foam", (0, FACE_Y + 0.1, zb), lambda kk: _tube(kk, [(x, 0, z) for x, z in up], [0.04] + [0.12 + 0.035 * math.sin(i * 0.7) for i in range(n - 1)] + [0.04], FOAM, sides=12, rough=0.6, emit=0.25))
    S, S2, L2_ = [], [], []
    for f in range(1, 22):
        t = _smooth((f - 1) / 19.0)
        s = max(0.0, 1 - t)
        hide = 0.0 if f >= 20 else 1.0
        S.append((f, (hide, hide, s * hide)))
        q = min(1.0, s / 0.12)
        S2.append((f, (hide, q * hide, max(s, 0.0) * hide)))
    _keys(p, "scale", S, "LINEAR")
    _keys(foam, "scale", S2, "LINEAR")
    r = random.Random(3)
    for i in range(7):                                             # 뒤따라 흘러내리는 굵은 물방울
        x = -3.5 + 7.0 * i / 6 + r.uniform(-0.3, 0.3)
        d = _pivot(k, "carve_drop%d" % i, (x, FACE_Y + 0.03, 2.6), lambda kk: kk.sphere(1.0, (0, 0, 0), WATER, scale=(0.12, 0.08, 0.17), rough=0.2, emit=0.2))
        f0 = 5 + i % 4
        z0 = r.uniform(1.9, 2.7)
        LL, SS = [(1, (x, FACE_Y + 0.03, z0))], [(1, (0, 0, 0)), (f0, (0, 0, 0))]
        for j in range(13):
            t = j / 12
            LL.append((f0 + j, (x, FACE_Y + 0.03, z0 - (z0 - 0.5) * t * t)))
            s = min(1, t / 0.2, (1 - t) / 0.25)
            SS.append((f0 + j, (s, s, s)) if j else (f0, (0, 0, 0)))
        _keys(d, "location", LL, "LINEAR")
        _keys(d, "scale", SS, "LINEAR")


# ================================================================== 모래 위 선
def _sand_line(k):
    """y -5 .. 14, 가운데 파인 홈(폭 0.35, z 0.03) 양옆에 밀려난 모래 둔덕."""
    n = 76
    y0, y1 = -5.0, 14.0
    xs = ((-0.40, -0.05, 0), (-0.33, 0.06, 0), (-0.25, 0.10, 0), (-0.175, 0.05, 0), (-0.10, 0.03, 1), (0.10, 0.03, 1), (0.175, 0.05, 1), (0.25, 0.10, 0), (0.33, 0.06, 0), (0.40, -0.05, 0))
    V, F, M = [], [], []
    for i in range(n + 1):
        t = i / n
        y = y0 + (y1 - y0) * t
        w = 0.03 * math.sin(y * 0.9) + 0.015 * math.sin(y * 2.3 + 1)
        e = _smooth(min(1, t / 0.015, (1 - t) / 0.015)) * 0.96 + 0.04
        for j, (x, z, _) in enumerate(xs):
            g = 1 + 0.13 * math.sin(y * 1.7 + j) if j in (1, 2, 7, 8) else 1
            V.append((w + x * (0.4 + 0.6 * e), y, z * g * e - 0.05 * (1 - e)))
    m = len(xs)
    for i in range(n):
        for j in range(m - 1):
            a = i * m + j
            F.append((a, a + 1, a + m + 1, a + m))
            M.append(1 if 3 <= j <= 5 else 0)
    return _mesh(k, V, F, SAND_LT, 0.95, mats=M, extra=((SAND_DK, 0.95, 0.0),))


def mu_line(k):
    """모래 위에 쭉 그은 굵은 선 (x 0, y -5 .. 14, 파인 폭 0.35)."""
    _sand_line(k)


def mu_line_wash(k):
    """얕은 물결이 바다(-y)에서 밀려와 선을 지우고 물러남 (1->40). 물결은 해변 물 면(z 0.55, y < -6) 밑에서 나와 밑으로 들어감."""
    ln = _pivot(k, "wash_line", (0, 0, 0), _sand_line)
    _keys(ln, "scale", [(1, (1, 1, 1)), (20, (1, 1, 1)), (21, (0, 0, 0))], "CONSTANT")
    n, X = 120, 30.0

    def edge(x):
        return 0.7 * math.sin(x * 0.42 + 0.6) + 0.35 * math.sin(x * 0.95 + 2)

    def sheet(kk):
        prof = ((0.0, -0.06), (-0.10, 0.06), (-0.35, 0.13), (-1.2, 0.16), (-24.0, 0.16), (-24.0, -0.06))
        V, F = [], []
        for d, z in prof:
            for i in range(n + 1):
                x = -X + 2 * X * i / n
                V.append((x, (edge(x) if d > -20 else 0) + d, z))
        m = n + 1
        for r in range(len(prof) - 1):
            for i in range(n):
                F.append((r * m + i, r * m + i + 1, (r + 1) * m + i + 1, (r + 1) * m + i))
        _mesh(kk, V, F, WATER, 0.25, 0.08)
        for d, z, rr, fl in ((-0.16, 0.05, 0.27, 0.6), (-1.9, 0.13, 0.2, 0.5)):                     # 앞 거품, 뒤따르는 거품 띠
            P = [(-X + 2 * X * i / n, edge(-X + 2 * X * i / n) + d + (0.35 * math.sin(i * 0.33) if d < -1 else 0), z) for i in range(n + 1)]
            _tube(kk, P, [rr * (0.8 + 0.3 * math.sin(i * 0.9) * math.sin(i * 0.37 + 1)) for i in range(n + 1)], FOAM, sides=12, rough=0.7, emit=0.15, flat=fl)
    p = _pivot(k, "wash_wave", (0, -8, 0), sheet)
    L = []
    for f in range(1, 41):
        if f <= 20:
            t = (f - 1) / 19.0
            y = -8.0 + 23.6 * (1 - (1 - t) ** 1.8)
        else:
            t = (f - 20) / 20.0
            y = 15.6 - 23.6 * _smooth(t) ** 1.15
        L.append((f, (0, y, 0)))
    _keys(p, "location", L, "LINEAR")


# ================================================================== 모닥불
FIRE_STOPS = [(0.0, "#fff3a0"), (0.22, "#ffd23a"), (0.52, "#ff9a1f"), (0.82, "#ff5a1c"), (1.0, "#f23a1a")]
CORE_STOPS = [(0.0, "#fffbe0"), (0.45, "#fff0a0"), (1.0, "#ffd040")]


def _flame(k, r, h, amp, ph, P=24, cycles=1, core=False, name="flame"):
    """불꽃 혀 하나 (바닥 = 원점): 물방울 꼴 덩어리가 위로 갈수록 크게 일렁임."""
    prof = [(0.0, 0.0), (0.55, 0.03), (0.86, 0.12), (1.0, 0.25), (0.94, 0.38), (0.76, 0.53), (0.52, 0.68), (0.3, 0.82), (0.13, 0.93), (0.0, 1.0)]
    # 단면을 촘촘히 (부드러운 곡선)
    P3 = _spline([(a, b, 0) for a, b in prof], 4)
    ob = _lathe(k, [(max(0.0, a) * r if 0 < i < len(P3) - 1 else 0.0, b * h) for i, (a, b, _) in enumerate(P3)], "#ffa020", sides=24)
    ob.name = name
    _setmat(ob, _glow("%s%.2f" % ("c" if core else "f", h), h, CORE_STOPS if core else FIRE_STOPS, 1.5 if core else 1.25))

    def off(co, u):
        t = max(0.0, min(1.0, co.z / h))
        a = amp * t ** 1.5
        return (a * math.sin(TAU * (0.8 * t - u)), 0.6 * a * math.sin(TAU * (0.8 * t - u) + 1.3), 0.05 * h * t * math.sin(TAU * (0.3 - u)))
    _wave_keys(ob, off, P, ph, cycles)
    return ob


FLAMES = ((0.0, -0.05, 0.50, 2.0, 0.22, 0.0, 1), (0.42, 0.08, 0.33, 1.35, 0.2, 0.37, 1), (-0.42, 0.05, 0.35, 1.5, 0.2, 0.68, 1),
          (0.16, 0.40, 0.29, 1.12, 0.15, 0.2, 2), (-0.18, -0.42, 0.31, 1.2, 0.16, 0.55, 2), (-0.2, 0.42, 0.24, 0.85, 0.12, 0.85, 2), (0.3, -0.38, 0.25, 0.95, 0.12, 0.1, 2))


def _flames(k):
    """불꽃 뭉치 (높이 2, 24프레임 이음매 없는 반복) + 튀어 오르는 굵은 불티 + 주황 불빛."""
    import bpy
    for i, (x, y, r, h, a, ph, c) in enumerate(FLAMES):
        p = _pivot(k, "flame_%d" % i, (x, y, 0.16), lambda kk: _flame(kk, r, h - 0.16, a, ph, cycles=c))
        _cyc(p, "scale", lambda u, ph=ph: (1 + 0.05 * _sin(u, 1, ph), 1 + 0.05 * _sin(u, 1, ph), 1 + 0.07 * _sin(u, 1, ph + 0.4)), 24, 1)
    for i, (x, y, r, h, ph) in enumerate(((0.2, 0.62, 0.19, 0.55, 0.3), (-0.42, 0.42, 0.16, 0.45, 0.75), (0.60, -0.24, 0.15, 0.42, 0.05), (0.0, -0.66, 0.18, 0.5, 0.5))):
        _pivot(k, "core_%d" % i, (x, y, 0.16), lambda kk: _flame(kk, r, h, 0.07, ph, core=True, cycles=2, name="core"))
    for i in range(6):                                                                  # 불티
        a = TAU * i / 6 + 0.4
        p = _pivot(k, "ember_%d" % i, (0, 0, 0), lambda kk: kk.sphere(0.065, (0, 0, 0), "#ffb02e", rough=0.6, emit=2.0))
        L, S = [], []
        for f in range(25):
            t = ((f + 4 * i) % 24) / 23.0
            L.append((1 + f, (0.35 * math.cos(a) * (1 + 0.8 * t) + 0.12 * math.sin(TAU * t + i), 0.35 * math.sin(a) * (1 + 0.8 * t), 1.0 + 1.7 * t)))
            s = max(0.0, min(1.0, t / 0.2, (1 - t) / 0.5))
            S.append((1 + f, (s, s, s)))
        _keys(p, "location", L, "LINEAR", cyc=True)
        _keys(p, "scale", S, "LINEAR", cyc=True)
    for o in k.root.children_recursive:
        if o.name.split(".")[0] in ("flame", "core") or o.name.startswith("ember") or (o.parent and o.parent.name.startswith("ember")):
            o.visible_shadow = False
    li = bpy.data.lights.new("mu_firelight", "POINT")
    li.color, li.energy, li.shadow_soft_size = (1.0, 0.52, 0.18), 260.0, 0.6
    li.use_shadow = False
    lo = bpy.data.objects.new("mu_firelight", li)
    bpy.context.scene.collection.objects.link(lo)
    lo.parent, lo.location = k.root, (0, 0, 1.5)
    return lo


def _firewood(k, burnt=True):
    """서로 기댄 통나무 4개 + 둘레 돌."""
    for i in range(4):
        a = 90 * i + 28
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        z = 0.30 + 0.035 * (i % 2)
        _pivot(k, "firelog", (0.66 * c, 0.66 * s, z), _log(k, 0.185, 1.5, _shade(BARK[i], 0.82 if burnt else 1.0), 40 + i, sides=20), rot=(90, 0, a + 90 + 0), scale=1.0).rotation_euler = \
            (math.radians(90 - 12), 0, math.radians(a - 90))
    for i in range(9):
        a = TAU * i / 9 + 0.1
        r = 0.25 + 0.04 * ((i * 7) % 3)
        k.sphere(1.0, (1.72 * math.cos(a), 1.72 * math.sin(a), r * 0.42), (STONE, STONE_DK, "#9da4b0")[i % 3], scale=(r * 1.25, r * 1.1, r), rough=0.9)


def mu_firewood(k):
    """불 없는 장작 (통나무 4개 + 둘레 돌, 지름 4)."""
    _firewood(k, burnt=False)


def mu_fire(k):
    """모닥불 (불꽃 높이 2 남짓, 24프레임 이음매 없는 반복, 주황 불빛 포함)."""
    _firewood(k)
    _pivot(k, "fire", (0, 0, 0.12), _flames)


def mu_fire_grow(k):
    """불이 확 붙음: 1->16 작은 불씨에서 크게 솟았다가 제 크기로, 그 뒤 mu_fire 와 같은 반복."""
    _firewood(k)
    st = {}

    def b(kk):
        st["l"] = _flames(kk)
    p = _pivot(k, "fire", (0, 0, 0.12), b)
    _keys(p, "scale", [(1, (0.10, 0.10, 0.14)), (4, (0.3, 0.3, 0.22)), (7, (0.75, 0.75, 0.85)), (10, (1.18, 1.18, 1.42)), (13, (1.07, 1.07, 1.1)), (16, (1, 1, 1))], "BEZIER")
    li = st["l"].data
    for f, e in ((1, 10.0), (4, 40.0), (10, 420.0), (16, 260.0)):
        li.energy = e
        li.keyframe_insert("energy", frame=f)


def mu_smoke_fail(k):
    """불 붙이기 실패: 작은 연기 한 줄이 꼬불꼬불 올라감 (48프레임 반복, 높이 약 3.2). 장작 위 (z 0.4) 에 놓기."""
    N = 16
    for i in range(N):
        p = _pivot(k, "smoke_%02d" % i, (0, 0, 0), lambda kk: kk.sphere(0.2, (0, 0, 0), "#e6e9ef", rough=0.95, emit=0.45))
        L, S = [], []
        off = i / N
        for f in range(49):
            t = (f / 48.0 + off) % 1.0
            if f == 48:
                t = off
            L.append((1 + f, (0.34 * t * math.sin(TAU * (0.9 * t - f / 48.0) + 0.5), 0.12 * t * math.sin(TAU * (t - f / 48.0)), 0.1 + 3.1 * t)))
            s = min(1.0, t / 0.12) * (0.55 + 1.1 * t) * min(1.0, (1 - t) / 0.35)
            S.append((1 + f, (max(0.0, s),) * 3))
        _keys(p, "location", L, "LINEAR", cyc=True)
        _keys(p, "scale", S, "LINEAR", cyc=True)


# ================================================================== 손 소품
def mu_stick(k):
    """불 피우는 막대 (세워 쥠, 길이 2.6, 아래 끝이 그을림)."""
    _setmat(_tube(k, [(0, 0, 0.0), (0, 0, 0.12), (0.02, 0, 0.9), (-0.02, 0.01, 1.8), (0, 0, 2.52), (0, 0, 2.6)], [0.05, 0.11, 0.135, 0.13, 0.12, 0.07], BARK[1], sides=18, rough=0.85),
            _wood(2, BARK[1], BARK[2], 1.0))
    _tube(k, [(0, 0, -0.06), (0, 0, 0.03), (0, 0, 0.3), (0.005, 0, 0.36)], [0.04, 0.125, 0.165, 0.1], "#4a3427", sides=18, rough=0.95)


def mu_spear(k):
    """긴 나무 작살 (길이 5, 뾰족한 끝 +y 3.3, 뒤 -y 1.7, 원점 = 쥐는 자리)."""
    _setmat(_tube(k, [(0, -1.7, 0), (0, -1.62, 0), (0.02, -0.4, 0.01), (-0.02, 1.0, 0), (0, 2.45, 0)], [0.07, 0.115, 0.125, 0.12, 0.11], BARK[1], sides=18, rough=0.85),
            _wood(1, BARK[1], BARK[2], 1.0))
    _tube(k, [(0, 2.3, 0), (0, 2.42, 0), (0, 2.75, 0), (0, 3.3, 0)], [0.09, 0.15, 0.105, 0.012], CUT, sides=18, rough=0.8)
    for i, y in enumerate((2.02, 2.17, 2.32)):
        k.torus(0.125, 0.06, (0, y, 0), (VINE, VINE_DK, VINE)[i], rot=(90, 0, 0), seg=20, ring=10, rough=0.75)


def _fish_body(k, col, belly, fin, eye=True, L=2.0):
    """물고기 (머리 -z, 꼬리 +z 쪽 0, 옆면이 ±y 를 봄, 두께 y). 몸 길이 L, 원점 = 꼬리 자루."""
    prof = [(0.0, 0.0), (0.05, 0.13), (0.2, 0.2), (0.42, 0.36), (0.62, 0.42), (0.8, 0.36), (0.92, 0.22), (0.98, 0.1), (1.0, 0.0)]
    P3 = _spline([(a, b, 0) for a, b in prof], 4)
    seg = 32
    V, F, M = [], [], []
    for a, b, _ in P3:
        b = max(b, 0.004)
        for j in range(seg):
            t = TAU * j / seg
            V.append((b * L * 0.5 * math.cos(t) * 1.12, b * L * 0.5 * math.sin(t) * 0.62, -a * L))
    for i in range(len(P3) - 1):
        for j in range(seg):
            j2 = (j + 1) % seg
            F.append((i * seg + j, i * seg + j2, (i + 1) * seg + j2, (i + 1) * seg + j))
            M.append(1 if math.cos(TAU * (j + 0.5) / seg) > 0.35 else 0)                      # 배 = +x
    _mesh(k, V, F, col, 0.35, mats=M, extra=((belly, 0.4, 0.0),))

    def fan(pts, th):
        _prism(k, pts, th, fin, "xz", 0.0, rough=0.5)
    fan([(-0.09, -0.12), (-0.62, 0.55), (-0.5, 0.68), (0.0, 0.36), (0.5, 0.68), (0.62, 0.55), (0.09, -0.12)], 0.16)        # 꼬리지느러미
    fan([(-0.2, -0.62 * L), (-0.62, -0.46 * L), (-0.56, -0.34 * L), (-0.2, -0.28 * L)], 0.15)                           # 등지느러미
    for s in (-1, 1):
        k.sphere(1.0, (0.08, s * 0.245, -0.56 * L), fin, scale=(0.2, 0.07, 0.13), rough=0.5)
        if eye:
            k.sphere(1.0, (-0.1, s * 0.175, -0.83 * L), WHITE, scale=(0.14, 0.09, 0.14), rough=0.3)
            k.sphere(1.0, (-0.09, s * 0.235, -0.84 * L), EYE, scale=(0.08, 0.06, 0.08), rough=0.2)


def mu_fishhand(k):
    """팔뚝만 한 물고기 (꼬리 자루를 쥠, 머리가 아래로 늘어짐, 16프레임 파닥 반복). 몸 길이 2.3."""
    p = _pivot(k, "fish_flap", (0, 0, 0.42), lambda kk: _fish_body(kk, FISH, FISH_BELLY, FISH_FIN, L=2.3))
    p.scale = (1.15, 1.15, 1.0)
    _cyc(p, "rotation_euler", lambda u: (3 * _sin(u, 1, 0.25), 9 * _sin(u), 0), 16, 1, deg=True)


def mu_fishstick(k):
    """구운 물고기 꼬치 (세워 쥠, 높이 3.8)."""
    _tube(k, [(0, 0, 0.0), (0, 0, 0.06), (0, 0, 3.6), (0, 0, 3.8)], [0.05, 0.085, 0.08, 0.015], CUT, sides=16, rough=0.8)
    _pivot(k, "roast", (0, 0, 1.98), lambda kk: _fish_body(kk, ROAST, "#e0a25c", ROAST_DK, L=1.55), rot=(180, 0, 0))
    for s in (-1, 1):                                                                       # 구운 자국 세 줄 (굵고 도톰하게)
        for i, (z, w, y) in enumerate(((2.58, 0.18, 0.2), (2.85, 0.21, 0.235), (3.09, 0.18, 0.2))):
            o = k.sphere(1.0, (-0.05, s * y, z), ROAST_DK, scale=(w, 0.05, 0.06), rough=0.9)
            o.rotation_euler = (0, math.radians(24), 0)


def mu_map(k):
    """손으로 그린 섬 지도 (종이 2.0 x 1.5, 앞뒤 모두 그림)."""
    W, H, cz = 2.0, 1.5, 0.85
    r = random.Random(8)
    out = []
    for (x, z) in _round_rect(W, H, 0.1, 3, 0, cz):
        out.append((x, z))
    # 가장자리를 조금 물결치게
    pts = []
    for i in range(len(out)):
        (x0, z0), (x1, z1) = out[i], out[(i + 1) % len(out)]
        m = max(1, int(math.hypot(x1 - x0, z1 - z0) / 0.2))
        for j in range(m):
            t = j / m
            pts.append((x0 + (x1 - x0) * t + r.uniform(-0.018, 0.018), z0 + (z1 - z0) * t + r.uniform(-0.018, 0.018)))
    _prism(k, pts, 0.06, PAPER, "xz", 0.0, rough=0.9)

    def blob(cx, z, rx, rz, th, y, col, seed, n=40):
        q = random.Random(seed)
        a1, a2 = q.uniform(0, 6), q.uniform(0, 6)
        P = []
        for i in range(n):
            t = TAU * i / n
            g = 1 + 0.1 * math.sin(2 * t + a1) + 0.07 * math.sin(3 * t + a2)
            P.append((cx + rx * g * math.cos(t), z + rz * g * math.sin(t)))
        _prism(k, P, th, col, "xz", y, rough=0.9)
    for s in (-1, 1):                                        # s=+1: 앞면, -1: 뒷면 (같은 그림)
        blob(0.0 * s, cz, 0.74, 0.52, 0.05, s * 0.045, "#7cc7d9", 2)                       # 얕은 바다   바깥면 0.07
        blob(0.0, cz, 0.62, 0.42, 0.05, s * 0.085, "#efcf8a", 2)                           # 모래         0.11
        blob(0.03, cz + 0.03, 0.47, 0.3, 0.05, s * 0.125, "#6fae52", 2)                    # 숲           0.15
        _prism(k, [(0.02, cz + 0.0), (0.2, cz + 0.27), (0.38, cz + 0.0)], 0.05, "#8a6a4a", "xz", s * 0.165, rough=0.9)      # 산 0.19
        for a in (45, -45):                                  # 빨간 X
            k.box((0.3, 0.05, 0.075), (-0.25, s * (0.172 if a > 0 else 0.215), cz - 0.03), RED, rot=(0, a, 0), rough=0.8, bevel=0.01)


def mu_rope(k):
    """둥글게 감은 덩굴 뭉치 (세워 쥠, 지름 1.8)."""
    for i, (y, R, a) in enumerate(((-0.16, 0.66, 5), (0.0, 0.73, -4), (0.16, 0.66, 7), (-0.08, 0.5, -8), (0.09, 0.51, 3))):
        k.torus(R, 0.105, (0, y, 0.75), (VINE, VINE_DK)[i % 2], rot=(90, 0, a), seg=40, ring=12, rough=0.75)
    for x in (-0.09, 0.09):                                    # 가운데를 묶은 매듭
        k.torus(0.27, 0.07, (x, 0, 1.36), "#7fb04f", rot=(0, 90, 0), seg=24, ring=10, rough=0.75)
    _tube(k, _spline([(0.6, 0.16, 0.45), (0.82, 0.2, 0.2), (0.78, 0.22, -0.1), (0.9, 0.22, -0.35)], 5), [0.1] * 15 + [0.05], VINE, sides=12, rough=0.75)
    for x, z in ((0.95, -0.12), (-0.66, 1.25), (0.6, 1.3)):
        k.sphere(1.0, (x, 0.16, z), "#7fb04f", scale=(0.2, 0.06, 0.12), rough=0.7)


def mu_logcarry(k):
    """어깨에 멘 통나무 (길이 5.4, 굵기 0.8). 팔을 앞으로 든 자세에서 팔 위·어깨 위에 얹힘."""
    _put_log(k, 0, 0, 0, 0.4, 5.1, BARK[1], 77)
    for y in (-1.5, 1.7):
        for d in (-0.1, 0.1):
            k.torus(0.405, 0.08, (0, y + d, 0), VINE if d < 0 else VINE_DK, rot=(90, 0, 0), seg=28, ring=10, rough=0.75)


def _notebook(k, w=1.15, h=1.5, t=0.24):
    _plate(k, w, h, t, BLUE, cz=h / 2, r=0.09, rough=0.5)
    _prism(k, _round_rect(w - 0.1, h - 0.12, 0.05, 3, -0.09, h / 2), t - 0.1, "#fbf8ee", "xz", 0.0, rough=0.9)           # 속지 (화면 오른쪽으로 살짝 보임)
    _plate(k, 0.17, h + 0.03, t + 0.09, BLUE_DK, cx=w / 2 - 0.035, cz=h / 2, r=0.06, rough=0.5)                          # 책등
    for s in (-1, 1):
        _plate(k, 0.66, 0.4, 0.05, "#fdfaf0", cx=-0.06, y=s * (t / 2 + 0.03), cz=h * 0.68, r=0.06, rough=0.8)           # 이름표 (글씨 없음)
        _plate(k, 0.4, 0.09, 0.05, "#8fb4f2", cx=-0.06, y=s * (t / 2 + 0.075), cz=h * 0.68, r=0.03, rough=0.8)


def mu_notebook(k):
    """파란 요약 노트 (손 소품, 1.15 x 1.5). 앞뒤 모두 표지."""
    _notebook(k)


def mu_knife_stone(k):
    """뾰족하게 깬 돌칼 (손 소품, 끝 +y 1.35): 돌날 + 덩굴 감은 손잡이."""
    prof = ((-0.55, 0.13, 0.12), (-0.1, 0.17, 0.14), (0.15, 0.3, 0.15), (0.6, 0.33, 0.14), (1.0, 0.2, 0.09), (1.35, 0.012, 0.01))
    V, F = [], []
    for i, (y, w, h) in enumerate(prof):
        for x, z in ((1, 0.0), (0.45, 1), (-0.55, 0.9), (-1, 0.05), (-0.4, -1), (0.5, -0.9)):
            V.append((x * w + 0.02 * math.sin(i * 2.1), y, z * h))
    for i in range(len(prof) - 1):
        for j in range(6):
            F.append((i * 6 + j, i * 6 + (j + 1) % 6, i * 6 + 6 + (j + 1) % 6, i * 6 + 6 + j))
    F += [tuple(range(6)), tuple(range(30, 36))]
    ob = _mesh(k, V, F, STONE, 0.7, smooth=False)
    for i, y in enumerate((-0.42, -0.28, -0.14, 0.0)):
        k.torus(0.17, 0.07, (0, y, 0), (VINE, VINE_DK)[i % 2], rot=(90, 0, 0), seg=20, ring=10, rough=0.75)


# ================================================================== 사물함·분필 선
LK, LK_DK, LK_IN = "#3f7fd6", "#2f63ae", "#27508c"


def mu_locker(k):
    """열린 사물함 (폭 3, 높이 5, 바닥 가운데 원점) + 안에 파란 노트 한 권. 문은 화면 왼쪽(+x)으로 활짝 열림."""
    W, H, D, t = 3.0, 5.0, 1.5, 0.16
    k.box((W - 0.29, 0.16, H - 0.28), (0, -D / 2 + 0.16, H / 2 + 0.01), LK_IN, rough=0.6, bevel=0.0)                  # 뒤판
    for s in (-1, 1):
        k.box((t, D, H), (s * (W / 2 - t / 2), 0, H / 2), LK, rough=0.45, bevel=0.04)
    k.box((W - 0.08, D - 0.08, t), (0, 0, H - t / 2 - 0.045), LK, rough=0.45, bevel=0.03)
    k.box((W - 0.08, D - 0.08, 0.3), (0, 0, 0.2), LK_DK, rough=0.45, bevel=0.03)
    k.box((W - 0.2, D - 0.24, 0.14), (0, 0.0, 2.1), LK, rough=0.45, bevel=0.03)                             # 선반 (윗면 2.17)
    k.cyl(0.07, W - 0.2, (0, -0.1, 4.35), "#cfd8e6", rot=(0, 90, 0), sides=18, rough=0.3, bevel=0.0)          # 옷걸이 봉
    _pivot(k, "locker_note", (-0.1, -0.02, 2.18), lambda kk: _notebook(kk), rot=(9, 0, 7), scale=1.12)

    def door(kk):                                                                                         # 경첩 = 원점, 닫히면 -x 로 뻗음
        w = W - 0.12
        _plate(kk, w, H - 0.16, 0.14, LK, cx=-w / 2, cz=H / 2, r=0.08, rough=0.45)
        for s in (-1, 1):
            _plate(kk, w - 0.5, H - 0.75, 0.07, LK_DK, cx=-w / 2, y=s * 0.085, cz=H / 2, r=0.12, rough=0.5)     # 바깥면 0.12
            for z in (4.05, 3.72, 3.39):
                _plate(kk, 1.3, 0.14, 0.09, LK_IN, cx=-w / 2, y=s * 0.13, cz=z, r=0.06, rough=0.6)               # 굵은 숨구멍 셋 0.175
        _plate(kk, 0.2, 0.62, 0.2, "#d8e0ec", cx=-w + 0.42, y=0.2, cz=2.45, r=0.08, rough=0.3)
    _pivot(k, "locker_door", (W / 2 - 0.02, D / 2 + 0.12, 0), door, rot=(0, 0, -112))


def mu_chalkline(k):
    """책상 윗면에 분필로 그은 흰 선 (길이 2.2 (y), 폭 0.14, 책상 윗면 z 에 놓기)."""
    n = 44
    r = random.Random(6)
    P = [(0.012 * math.sin(i * 0.5), -1.1 + 2.2 * i / n) for i in range(n + 1)]
    V, F = [], []
    for i, (x, y) in enumerate(P):
        e = min(1.0, 0.45 + min(i, n - i) * 0.28)
        a, b = 0.07 * e * r.uniform(0.86, 1.1), 0.07 * e * r.uniform(0.86, 1.1)
        V += [(x - a, y, -0.02), (x - a * 0.8, y, 0.05), (x + b * 0.8, y, 0.05), (x + b, y, -0.02)]
    for i in range(n):
        for j in range(3):
            F.append((i * 4 + j, i * 4 + j + 1, i * 4 + j + 5, i * 4 + j + 4))
    F += [(0, 1, 2, 3), tuple(n * 4 + j for j in range(4))]
    _mesh(k, V, F, "#fdfdfa", 0.95, 0.15, smooth=False)


# ------------------------------------------------------------------ 목록
NAMES = ("mu_raft mu_raft_float mu_raft_far mu_raft_part1 mu_raft_part2 mu_carve1 mu_carve2 mu_carve2_b mu_line mu_line_wash mu_fire mu_fire_grow "
         "mu_firewood mu_smoke_fail mu_stick mu_spear mu_fishhand mu_fishstick mu_map mu_rope mu_logcarry mu_notebook mu_knife_stone mu_locker mu_chalkline").split()
_NOSHADOW = {"mu_smoke_fail"}


def _build(name):
    fn = G._clean(globals()[name])

    def b(k):
        fn(k)
        if name in _NOSHADOW:
            for o in k.root.children_recursive:
                o.visible_shadow = False
    b.__doc__ = fn.__doc__
    return b


BUILDERS = {n: _build(n) for n in NAMES}

_RF = dict(size=(4.3, 7.2, 5.5))
_CV = dict(size=(9.4, 1.2, 6.2))
_R90 = (-90.0, 0.0, 0.0)
SIZES = {
    "mu_raft": dict(_RF), "mu_raft_float": dict(_RF), "mu_raft_far": dict(_RF), "mu_raft_part1": dict(size=(1.7, 7.2, 0.8)), "mu_raft_part2": dict(size=(4.0, 7.2, 1.0)),
    "mu_carve1": dict(_CV), "mu_carve2": dict(_CV), "mu_carve2_b": dict(_CV), "mu_line": dict(size=(0.8, 19.0, 0.1)), "mu_line_wash": dict(size=(60.0, 40.0, 0.4)),
    "mu_fire": dict(size=(4.0, 4.0, 2.4)), "mu_fire_grow": dict(size=(4.0, 4.0, 3.0)), "mu_firewood": dict(size=(4.0, 4.0, 0.8)), "mu_smoke_fail": dict(size=(1.0, 0.8, 3.4)),
    "mu_stick": dict(size=(0.35, 0.35, 2.6), hand=True, grip=(0.0, -1.05, -0.8), hold_rot=_R90), "mu_spear": dict(size=(0.4, 5.0, 0.4), hand=True, grip=(0.0, 0.0, -0.85), hold_rot=(-102.0, 0.0, 0.0)),
    "mu_fishhand": dict(size=(1.4, 0.8, 3.0), hand=True, grip=(0.0, 0.0, -0.72), hold_rot=_R90),
    "mu_fishstick": dict(size=(1.2, 0.6, 3.8), hand=True, grip=(0.0, -0.75, -0.8), hold_rot=_R90),
    "mu_map": dict(size=(2.0, 0.4, 1.6), hand=True, grip=(0.0, -0.6, -1.25), hold_rot=_R90), "mu_rope": dict(size=(1.8, 0.6, 1.7), hand=True, grip=(0.0, -1.3, -1.17), hold_rot=_R90),
    "mu_logcarry": dict(size=(0.9, 5.4, 0.9), hand=True, grip=(0.14, 1.0, 0.0), hold_rot=_R90),
    "mu_notebook": dict(size=(1.2, 0.35, 1.5), hand=True, grip=(0.0, -0.6, -1.23), hold_rot=_R90),
    "mu_knife_stone": dict(size=(0.7, 1.9, 0.4), hand=True, grip=(0.0, 0.0, -1.0), hold_rot=_R90),
    "mu_locker": dict(size=(3.0, 1.5, 5.0)), "mu_chalkline": dict(size=(0.16, 2.2, 0.05)),
}

# -*- coding: utf-8 -*-
"""29편 "으르렁산의 전설의 열매" 소품. 전부 직접 모델링 (2026-12, 상업용 OK).
완전 오리지널: 실제 게임·애니·만화·상표의 인물, 식재료, 로고를 닮지 않은 창작 소품. 글자 없음.

pk_props.py 와 같은 방식: kingdom_props 끝에서 BUILDERS / SIZES 에 합쳐 proplib 에서 쓴다 (yg_props_install.py).
바닥 z = 0, 앞 = +y (카메라 쪽), 캐릭터 키 약 5. 앞에서 보면 +x 가 화면 왼쪽.
키프레임은 장면 첫 프레임 = 1 기준. 늦추려면 props 의 delay 또는 shift_keys(root, n).

반짝임(z-fighting) 방지: 겹치는 부품은 0.04 이상 띄우거나 둥근 면으로 만든다. 주먹밥·열매의 색 번짐은 점 색(vertex color) 하나로 칠해 겹칠 면이 없다.
가는 선·촘촘한 무늬·반투명 재질 없음. 사라짐은 크기 0.
"""
import math
import random

import dr_props as D
import game_props as G
import gp_props as P
import tw_props as T

_tube, _plate, _prism, _round_rect, _lathe, _mesh = G._tube, G._plate, G._prism, G._round_rect, G._lathe, G._mesh
_keys, _pivot = T._keys, T._pivot
_cyc, _sin = D._cyc, D._sin
_ease, _sheet, _spark_shape = P._ease, P._sheet, P._spark_shape
shift_keys = T.shift_keys
TAU = 2 * math.pi

# ------------------------------------------------------------------ 색
WHITE, CREAM = "#ffffff", "#fff0d2"
RICE, TOAST, BROWN, CHAR, NORI = "#fff9ec", "#e0a458", "#7a4526", "#2c2322", "#24452f"
PINK, PINK_HI, PINK_DK, GOLD_F, FLESH, CORE = "#ff7f9b", "#ffb0bd", "#ec5a80", "#ffc64d", "#ffd658", "#fff3b8"
LEAF, LEAF_DK = "#5fb348", "#3f8a37"
GOLD, GOLD_HI, GOLD_DK = "#f4b93a", "#ffe08a", "#c68a22"
PURPLE, PURPLE_LT, PURPLE_DK = "#6a4a9c", "#8a68bd", "#48316e"
WOOD, WOOD_LT, WOOD_DK = "#a86f3f", "#c58b55", "#7a4c2b"
STEEL, STEEL_LT = "#aab4c2", "#d3dae3"
CHILI, CHILI_DK = "#e6322c", "#b51f22"


# ------------------------------------------------------------------ 도우미
def _curve(pts, n=6):
    """점들을 부드럽게 잇기 (Catmull-Rom). 점의 성분 수는 자유."""
    m = len(pts) - 1
    out = []
    for i in range(n * m + 1):
        a = min(m - 1, i // n)
        t = i / n - a
        p = [pts[max(0, min(m, a + d))] for d in (-1, 0, 1, 2)]
        out.append(tuple(0.5 * (2 * p[1][c] + (p[2][c] - p[0][c]) * t + (2 * p[0][c] - 5 * p[1][c] + 4 * p[2][c] - p[3][c]) * t * t + (3 * p[1][c] - p[0][c] - 3 * p[2][c] + p[3][c]) * t ** 3)
                         for c in range(len(pts[0]))))
    return out


def _stube(k, pts, radii, color, n=6, **kw):
    """매끈한 곡선 관 (점과 굵기를 함께 부드럽게 이음)."""
    if isinstance(radii, (int, float)):
        radii = [radii] * len(pts)
    Q = _curve([tuple(p) + (r,) for p, r in zip(pts, radii)], n)
    return _tube(k, [q[:3] for q in Q], [max(0.004, q[3]) for q in Q], color, **kw)


def _ring(k, prof, color, sides=64, rough=0.6, deg=40):
    """(r, z) 닫힌 단면을 돌린 고리 (가운데가 뚫림)."""
    m = len(prof)
    V = [(q * math.cos(TAU * i / sides), q * math.sin(TAU * i / sides), z) for i in range(sides) for q, z in prof]
    F = [(i * m + j, ((i + 1) % sides) * m + j, ((i + 1) % sides) * m + (j + 1) % m, i * m + (j + 1) % m) for i in range(sides) for j in range(m)]
    return _crisp(_mesh(k, V, F, color, rough), deg)


def _blob(k, balls, color, voxel=0.06, smooth=5, rough=0.9, emit=0.0):
    """둥근 덩이 [(x, y, z, r) 또는 (x, y, z, rx, ry, rz)] 를 이음매 없는 한 덩어리로 녹여 붙임."""
    import bmesh
    import bpy
    from mathutils import Matrix
    bm = bmesh.new()
    for b in balls:
        rx, ry, rz = b[3:] if len(b) == 6 else (b[3],) * 3
        bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0, matrix=Matrix.Translation(b[:3]) @ Matrix.Diagonal((rx, ry, rz, 1.0)))
    ob = k._ob(bm, color, (0, 0, 0), (0, 0, 0), rough, emit, 0.0, True)
    md = ob.modifiers.new("melt", "REMESH")
    md.mode, md.voxel_size, md.use_smooth_shade = "VOXEL", voxel, True
    ms = ob.modifiers.new("soft", "SMOOTH")
    ms.factor, ms.iterations = 0.5, smooth
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), depsgraph=dg)
    mat = ob.data.materials[0]
    ob.modifiers.clear()
    ob.data = me
    if not me.materials:
        me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = True
    return ob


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


def _bevel(ob, w=0.04):
    md = ob.modifiers.new("bevel", "BEVEL")
    md.width, md.segments, md.limit_method, md.angle_limit = w, 2, "ANGLE", math.radians(40)
    md.harden_normals = True
    return ob


def _rgb(h):
    """#rrggbb -> 선형 색."""
    c = [int(h[i:i + 2], 16) / 255.0 for i in (1, 3, 5)]
    return tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c)


def _ramp(stops, t):
    """[(자리, 색)] 사이를 부드럽게 섞은 선형 색."""
    if t <= stops[0][0]:
        return _rgb(stops[0][1])
    for (a, ca), (b, cb) in zip(stops, stops[1:]):
        if t <= b:
            u = _ease((t - a) / (b - a))
            return tuple(x + (y - x) * u for x, y in zip(_rgb(ca), _rgb(cb)))
    return _rgb(stops[-1][1])


def _paint(ob, fn, rough=0.6, emit=0.0):
    """점마다 fn(x, y, z) -> 선형 색을 칠함 (번지는 색을 면 하나로)."""
    import bpy
    me = ob.data
    at = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
    for i, v in enumerate(me.vertices):
        at.data[i].color = (*fn(*v.co), 1.0)
    nm = "yg_vcol_%.2f_%.2f" % (rough, emit)
    m = bpy.data.materials.get(nm)
    if m is None:
        m = bpy.data.materials.new(nm)
        m.use_nodes = True
        nt = m.node_tree
        b = nt.nodes["Principled BSDF"]
        a = nt.nodes.new("ShaderNodeVertexColor")
        a.layer_name = "Col"
        nt.links.new(a.outputs["Color"], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = rough
        if "Specular IOR Level" in b.inputs:
            b.inputs["Specular IOR Level"].default_value = 0.35
        if emit:
            nt.links.new(a.outputs["Color"], b.inputs["Emission Color"])
            b.inputs["Emission Strength"].default_value = emit
    me.materials.clear()
    me.materials.append(m)
    return ob


def _polar(k, rad, color, c=(0, 0, 0), nu=128, nv=56, rough=0.6, emit=0.0):
    """앞뒤(y)가 극인 매끈한 덩어리: rad(방향 dx, dy, dz) = 가운데에서 겉면까지 거리."""
    V, F = [], []
    for j in range(nv + 1):
        a = math.pi * j / nv
        if j in (0, nv):
            d = (0.0, math.cos(a), 0.0)
            V.append(tuple(c[m] + rad(*d) * d[m] for m in range(3)))
            continue
        for i in range(nu):
            b = TAU * i / nu
            d = (math.sin(a) * math.cos(b), math.cos(a), math.sin(a) * math.sin(b))
            r = rad(*d)
            V.append(tuple(c[m] + r * d[m] for m in range(3)))

    def ix(j, i):
        return 0 if j == 0 else (len(V) - 1 if j == nv else 1 + (j - 1) * nu + i % nu)
    for j in range(nv):
        for i in range(nu):
            q = []
            for v in (ix(j, i), ix(j, i + 1), ix(j + 1, i + 1), ix(j + 1, i)):
                if v not in q:
                    q.append(v)
            F.append(tuple(q))
    return _mesh(k, V, F, color, rough, emit)


def _cut(ob, side, x=0.0, cap=True):
    """물체를 평면 x 에서 잘라 side(+1/-1) 쪽만 남기고, cap 이면 자른 곳을 막음."""
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    g = bm.verts[:] + bm.edges[:] + bm.faces[:]
    bmesh.ops.bisect_plane(bm, geom=g, plane_co=(x, 0, 0), plane_no=(1, 0, 0), dist=1e-4, clear_inner=side > 0, clear_outer=side < 0)
    es = [e for e in bm.edges if len(e.link_faces) == 1]
    if es and cap:
        r = bmesh.ops.holes_fill(bm, edges=es, sides=0)
        for f in r["faces"]:
            f.smooth = False
        bmesh.ops.triangulate(bm, faces=r["faces"])
        for e in es:
            if e.is_valid:
                e.smooth = False
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def _noise(x, y, z):
    return (math.sin(3.1 * x + 1.3 * z + 0.7) + math.sin(2.7 * z - 1.9 * y + 2.1) + math.sin(3.7 * y + 2.2 * x + 4.0)) / 3.0


def _steam(k, spots, z0, h, r, P0=48):
    """불투명한 하얀 김 덩이가 솟았다 사라짐 (P0 반복). spots = [(x, y, 위상)]."""
    for i, (x, y, ph) in enumerate(spots):
        def puff(kk, i=i):
            _blob(kk, [(0, 0, 0, r), (0.55 * r, 0.1 * r, 0.5 * r, 0.72 * r), (-0.5 * r, 0, 0.75 * r, 0.62 * r), (0.12 * r, 0, 1.25 * r, 0.5 * r)], WHITE, voxel=max(0.02, r * 0.16), smooth=3, rough=1.0, emit=0.3)
        p = _pivot(k, "steam%d" % i, (x, y, z0), puff)

        def u_(u, ph=ph):
            return (u + ph) % 1.0
        n = 24
        L, S = [], []
        for j in range(n + 1):
            q = u_((j % n) / n)
            L.append((1 + j * P0 / n, (x + 0.5 * r * math.sin(TAU * q + i), y, z0 + h * q)))
            s = _ease(min(1.0, q / 0.25, (1 - q) / 0.35)) * (0.7 + 0.5 * q)
            s = 0.0 if s < 0.2 else s
            S.append((1 + j * P0 / n, (s, s, s)))
        _keys(p, "location", L, "LINEAR", cyc=True)
        _keys(p, "scale", S, "LINEAR", cyc=True)


# ================================================================== 주먹밥
_TRI = [(math.cos(math.radians(a)), math.sin(math.radians(a))) for a in (30, 150, 270)]


def _rice_f(x, y, z, a=0.3345, h=0.235, q=4.2, p=3.0):
    """둥근 세모 주먹밥의 겉면 함수 (=1 이 겉면, 폭 1). 가운데가 원점."""
    t = sum(max(0.0, nx * x + nz * z) ** q for nx, nz in _TRI) ** (1 / q) / a
    return (t ** p + abs(y / h) ** p) ** (1 / p)


def _burn(x, y, z):
    """탄 정도 0..1 (폭 1 기준 자리)."""
    return (-0.80 * x + 0.42 * z + 0.05 * _noise(9 * x, 9 * y, 9 * z) - 0.10) / 0.24


def _rice_body(k, S, cz):
    def rad(dx, dy, dz):
        n = 1 + 0.012 * _noise(8 * dx, 8 * dy, 8 * dz)
        return S * n / _rice_f(dx, dy, dz)
    ob = _polar(k, rad, RICE, (0, 0, cz), 144, 64)
    st = [(-0.35, RICE), (0.12, "#f6d9a0"), (0.32, TOAST), (0.58, BROWN), (0.88, CHAR)]
    return _paint(ob, lambda x, y, z: _ramp(st, _burn(x / S, y / S, (z - cz) / S)), rough=0.85)


def _nori(k, S, cz, w=0.36, up=0.02):
    """아래를 감싼 김 한 장 (앞 -> 바닥 -> 뒤)."""
    nx, nt = 24, 48
    top = cz + up * S

    def surf(x, a, g):                                                                          # 옆에서 본 각도 a 쪽 겉면
        lo, hi = 0.0, 1.0
        dy, dz = math.cos(a), math.sin(a)
        for _ in range(30):
            m = (lo + hi) / 2
            if _rice_f(x, m * dy, m * dz) < g:
                lo = m
            else:
                hi = m
        return lo * dy, lo * dz
    V = []
    for g in (0.93, 1.055 if S > 3 else 1.035 + 0.17 / S):
        for i in range(nx + 1):
            x = w * (-0.5 + i / nx)
            for j in range(nt + 1):
                a = math.radians(7 - 194.0 * j / nt)
                y, z = surf(x, a, g)
                V.append((x * S, y * S, cz + z * S))
    m, n = nt + 1, (nx + 1) * (nt + 1)
    F = []
    for b in (0, n):
        F += [(b + i * m + j, b + i * m + j + 1, b + (i + 1) * m + j + 1, b + (i + 1) * m + j) for i in range(nx) for j in range(nt)]
    for i in range(nx):
        F += [(i * m, (i + 1) * m, n + (i + 1) * m, n + i * m), (i * m + nt, (i + 1) * m + nt, n + (i + 1) * m + nt, n + i * m + nt)]
    for j in range(nt):
        F += [(j, j + 1, n + j + 1, n + j), (nx * m + j, nx * m + j + 1, n + nx * m + j + 1, n + nx * m + j)]
    return _crisp(_mesh(k, V, F, NORI, 0.7), 50)


def _grains(k, S, cz, side=0, gap=0.0):
    """도톰한 밥알 (큰 주먹밥에만, 흰 자리에만). side: 한쪽 절반만."""
    r = random.Random(11)
    done = []
    for _ in range(2600):
        a, b = r.uniform(0, TAU), math.acos(r.uniform(0.05, 1.0))
        d = (math.sin(b) * math.cos(a), math.cos(b), math.sin(b) * math.sin(a))
        t = 1 / _rice_f(*d)
        x, y, z = (t * c for c in d)
        if _burn(x, y, z) > 0.0 or (abs(x) < 0.26 and z < 0.08) or any((x - p[0]) ** 2 + (y - p[1]) ** 2 + (z - p[2]) ** 2 < 0.092 ** 2 for p in done) or abs(x) < 0.05 + gap:
            continue
        done.append((x, y, z))
        if side and x * side < 0:
            continue
        e = 1e-3
        g = [(_rice_f(x + e * (i == 0), y + e * (i == 1), z + e * (i == 2)) - 1) / e for i in range(3)]
        from mathutils import Vector
        q = Vector(g).to_track_quat("Z", "Y").to_euler()
        rot = tuple(math.degrees(c) for c in q)
        _pivot(k, "grain", (x * S, y * S, cz + z * S), lambda kk: _pivot(kk, "g", (0, 0, 0), lambda q2: q2.sphere(1.0, (0, 0, -0.004 * S), "#fffaf0", scale=(0.046 * S, 0.027 * S, 0.015 * S), rough=0.8), rot=(0, 0, r.uniform(0, 180))), rot=rot)


RICE_CZ = 0.337


def yg_rice(k):
    """한쪽이 까맣게 탄 둥근 세모 주먹밥 (손 소품, 폭 1.3, 원점 = 바닥)."""
    S = 1.3
    _rice_body(k, S, RICE_CZ * S)
    _nori(k, S, RICE_CZ * S)


def _rice_dome(q, y, z):
    """쪼갠 속의 볼록한 정도 (q: 가운데 0, 가장자리 1)."""
    return 0.045 * (1 - q ** 5) + 0.007 * (1 - q ** 4) * (math.sin(19 * y + 2 * math.sin(11 * z)) + math.sin(17 * z + 1.7 * math.sin(13 * y)))


def _rice_side(k, S, side, grains):
    """주먹밥 절반 (자른 면 x = 0, side 쪽이 남음)."""
    cz = RICE_CZ * S
    _cut(_rice_body(k, S, cz), side, cap=False)
    _cut(_nori(k, S, cz), side)
    if grains:
        _grains(k, S, cz, side, 0.05)
    n, m = 72, 14                                                                               # 폭신하게 뜯긴 속 (울퉁불퉁한 한 덩어리)
    V, F = [], []
    for j in range(m + 1):
        q = j / m
        for i in range(n):
            a = TAU * i / n
            dy, dz = math.cos(a), math.sin(a)
            r = q * (1 + 0.012 * _noise(0, 8 * dy, 8 * dz)) / _rice_f(0, dy, dz)
            y, z = r * dy, r * dz
            b = _rice_dome(q, y, z)
            V.append((-side * b * S, y * S, cz + z * S))
    for j in range(m):
        F += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    ob = _mesh(k, V, F, "#fffaf0", 0.9)
    st = [(0.0, "#fffaf0"), (0.6, "#f8e3b8"), (1.0, TOAST)]
    _paint(ob, lambda x, y, z: _ramp(st, (_rice_f(0, y / S, (z - cz) / S) - 0.86) / 0.2 + (z - cz) / S * 0.8), rough=0.9)
    if grains:                                                                                 # 속의 도톰한 밥알
        g = random.Random(5)
        done = []
        for _ in range(1500):
            y, z = g.uniform(-0.24, 0.24), g.uniform(-0.34, 0.6)
            q = _rice_f(0, y, z)
            if q > 0.86 or any((y - a) ** 2 + (z - b) ** 2 < 0.078 ** 2 for a, b in done):
                continue
            done.append((y, z))
            _pivot(k, "grain", (-side * (_rice_dome(q, y, z) - 0.002) * S, y * S, cz + z * S), lambda kk: kk.sphere(1.0, (0, 0, 0), "#fffaf0", scale=(0.014 * S, 0.026 * S, 0.043 * S), rough=0.8), rot=(g.uniform(0, 180), 0, 0))


def yg_rice_half(k):
    """반으로 쪼갠 주먹밥 한 쪽 (손 소품, 원점 = 바닥). 하얀 속이 앞(+y)을 비스듬히 봄."""
    S = 1.3
    _pivot(k, "half", (-0.02, 0, 0), lambda kk: _pivot(kk, "h", (0, 0, 0), lambda q: _rice_side(q, S, -1, False)), rot=(0, 0, 50))


def yg_rice_big(k):
    """주먹밥 클로즈업 (폭 6, 높이 5.3, 원점 = 바닥 가운데)."""
    S = 6.0
    _rice_body(k, S, RICE_CZ * S)
    _nori(k, S, RICE_CZ * S)
    _grains(k, S, RICE_CZ * S)


def _split_keys(p, side, spread, yaw):
    """1->16 : 살짝 눌렸다가 톡 갈라져 속이 앞을 보게 벌어짐."""
    L, R, S = [], [], []
    for f in range(1, 17):
        t = max(0.0, (f - 5) / 9.0)
        e = 1 - (1 - min(1.0, t)) ** 2.4
        b = math.sin(math.pi * min(1.0, max(0.0, (f - 1) / 4.0)))
        ov = 0.05 * math.sin(math.pi * min(1.0, max(0.0, (f - 11) / 5.0)))
        L.append((f, (side * spread * (e + ov), 0, 0.22 * math.sin(math.pi * min(1.0, t)))))
        R.append((f, (0, side * 5 * math.sin(math.pi * min(1.0, t)), -side * yaw * (e + ov))))
        S.append((f, (1 - 0.03 * b, 1, 1 + 0.035 * b)))
    _keys(p, "location", L, "LINEAR")
    _keys(p, "rotation_euler", R, "LINEAR", deg=True)
    _keys(p, "scale", S, "LINEAR")


def yg_rice_split(k):
    """주먹밥이 반으로 갈라짐 (1->16, 뒤로 멈춤. 벌어진 폭 약 7). 속은 하얗고 김이 모락."""
    S = 5.6
    for s in (1, -1):
        p = _pivot(k, "rice_%s" % ("l" if s > 0 else "r"), (0, 0, 0), lambda kk, s=s: _rice_side(kk, S, s, True))
        _split_keys(p, s, 1.85, 50)


# ================================================================== 첫맛 열매 (복숭아 + 별)
def _fruit_r(dx, dy, dz):
    """둥근 별 모양 겉면까지 거리 (폭 1 기준, 앞에서 보면 끝이 둥근 다섯 갈래 별)."""
    a = math.atan2(dz, dx)
    s = math.hypot(dx, dz)
    c = math.cos(5 * (a - math.pi / 2))
    R = 0.425 * (1 + 0.15 * c + 0.035 * c * c)                                                        # 앞에서 본 윤곽
    h = 0.315
    p = 2.25
    r = ((s / R) ** p + abs(dy / h) ** p) ** (-1 / p)
    g = 1 - 0.035 * math.exp(-((math.cos(a - math.pi / 2) - 1) / 0.02) ** 2) * s ** 2                        # 꼭지 자리가 살짝 들어감
    return r * g


FRUIT_CZ = 0.40


def _fruit_body(k, S, cz, emit):
    ob = _polar(k, lambda *d: S * _fruit_r(*d), PINK, (0, 0, cz), 160, 64)
    st = [(-0.42, "#ffcf52"), (-0.16, "#ffa878"), (0.10, "#ff86a0"), (0.42, "#ee5c86")]

    def col(x, y, z):
        z_ = (z - cz) / S
        c = _ramp(st, z_ + 0.05 * _noise(6 * x / S, 5 * y / S, 5 * z / S))
        w = 0.30 * math.exp(-(((x / S - 0.13) / 0.11) ** 2 + ((z_ - 0.13) / 0.12) ** 2)) * (y > 0)               # 화면 왼쪽 위의 부드러운 볼빛
        return tuple(a + (b - a) * w for a, b in zip(c, _rgb("#ffe3dc")))
    return _paint(ob, col, rough=0.42, emit=emit)


def _leaf3(k, L, W, col, th=0.12, curl=0.35):
    """도톰한 잎 (원점 = 잎자루, +x 로 뻗어 끝이 처짐, 가운데가 살짝 접힘)."""
    n, m = 24, 10
    V = []
    for sg in (1, -1):
        for i in range(n + 1):
            u = i / n
            w = W * math.sin(math.pi * min(1.0, u ** 0.8)) ** 0.75 * (1 - 0.15 * u) + 0.002
            for j in range(m + 1):
                v = -1 + 2 * j / m
                t = th * (1 - v * v) * math.sin(math.pi * (0.06 + 0.88 * u)) ** 0.5
                V.append((L * u, w * v, curl * L * (u * 0.9 - 1.15 * u * u) + 0.28 * w * abs(v) + sg * t * 0.5))
    a, b = m + 1, (n + 1) * (m + 1)
    F = []
    for o in (0, b):
        F += [(o + i * a + j, o + i * a + j + 1, o + (i + 1) * a + j + 1, o + (i + 1) * a + j) for i in range(n) for j in range(m)]
    F += [(i * a + e, (i + 1) * a + e, b + (i + 1) * a + e, b + i * a + e) for i in range(n) for e in (0, m)]
    F += [(e * a + j, e * a + j + 1, b + e * a + j + 1, b + e * a + j) for j in range(m) for e in (0, n)]
    return _mesh(k, V, F, col, 0.55)


def _fruit_top(k, S, cz, emit=0.0):
    """꼭지와 초록 잎 두 장."""
    z = cz + S * _fruit_r(0, 0, 1) - 0.03 * S
    _stube(k, [(0, 0, z - 0.06 * S), (0, 0, z + 0.03 * S), (0.015 * S, 0, z + 0.1 * S), (0.045 * S, 0, z + 0.16 * S)], [0.034 * S, 0.027 * S, 0.024 * S, 0.03 * S], "#7d5a2e", sides=16, rough=0.8)
    for s, L, yw, c in ((1, 0.36, 18, LEAF), (-1, 0.31, 162, LEAF_DK)):
        _pivot(k, "leaf", (s * 0.012 * S, 0.01 * S, z + 0.055 * S), lambda kk, L=L, c=c: _leaf3(kk, L * S, 0.105 * S, c, 0.035 * S), rot=(0, 0, yw))


def yg_fruit(k):
    """첫맛 열매 (손 소품, 폭 1.15, 원점 = 바닥): 끝이 둥근 별 모양 복숭아, 금분홍빛, 초록 잎 두 장."""
    S = 1.2
    _fruit_body(k, S, FRUIT_CZ * S, 0.22)
    _fruit_top(k, S, FRUIT_CZ * S)


def _fruit_side(k, S, side, emit):
    cz = FRUIT_CZ * S
    _cut(_fruit_body(k, S, cz, emit), side, cap=False)
    n, m = 96, 20
    V, F = [], []
    for j in range(m + 1):
        q = j / m
        for i in range(n):
            a = TAU * i / n
            dy, dz = math.cos(a), math.sin(a)
            r = q * _fruit_r(0, dy, dz)
            b = 0.03 * (1 - q ** 6) - 0.05 * math.exp(-(q / 0.36) ** 4)                         # 가운데 씨방이 살짝 들어감
            V.append((side * -b * S, r * dy * S, cz + r * dz * S))
    for j in range(m):
        F += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    st = [(0.0, "#fff2b0"), (0.36, "#ffe27a"), (0.46, "#ffc93f"), (0.82, "#ffd75e"), (0.93, "#ffb59a"), (1.0, "#ff93a0")]
    ob = _mesh(k, V, F, FLESH, 0.5)
    _paint(ob, lambda x, y, z: _ramp(st, math.hypot(y, z - cz) / (S * _fruit_r(0, *(lambda h: (y / h, (z - cz) / h))(max(1e-6, math.hypot(y, z - cz)))))), rough=0.4, emit=emit + 0.12)
    k.sphere(1.0, (side * 0.012 * S, 0, cz - 0.01 * S), "#fff6cf", scale=(0.05 * S, 0.055 * S, 0.085 * S), rough=0.35, emit=0.7)             # 빛나는 씨


def yg_fruit_half(k):
    """반으로 쪼갠 첫맛 열매 (손 소품, 원점 = 바닥). 노란 금빛 속이 앞(+y)을 비스듬히 봄."""
    S = 1.2

    def half(kk):
        _fruit_side(kk, S, -1, 0.2)
        z = FRUIT_CZ * S + S * 0.42
        _pivot(kk, "leaf", (-0.06 * S, 0, z), lambda q: _leaf3(q, 0.3 * S, 0.1 * S, LEAF, 0.035 * S), rot=(0, 0, 175))
    _pivot(k, "half", (0, 0, 0), half, rot=(0, 0, 52))


def _twinkle(k, pos, seed=3, P0=48, emit=1.3, y=(0, 0), cols=(GOLD_HI, "#ffd45a")):
    r = random.Random(seed)
    for i, (x, z, R) in enumerate(pos):
        ph = (i * 0.382) % 1.0
        s = _pivot(k, "spark_%d" % i, (x, r.uniform(*y), z), lambda kk, R=R, i=i: _spark_shape(kk, R, cols[i % 2], emit))
        _cyc(s, "scale", lambda u, ph=ph: (max(0.0, (_sin(u, 1, ph) - 0.12) / 0.88),) * 3, P0)
        _cyc(s, "rotation_euler", lambda u, ph=ph: (0, 20 * _sin(u, 1, ph + 0.25), 0), P0, deg=True)


def yg_fruit_big(k):
    """첫맛 열매 클로즈업 (폭 6, 높이 약 6.3, 원점 = 바닥 가운데). 은은히 빛나며 살짝 까딱 (48 반복), 둘레에 금빛 별."""
    S = 6.3

    def b(kk):
        _fruit_body(kk, S, FRUIT_CZ * S, 0.3)
        _fruit_top(kk, S, FRUIT_CZ * S)
    p = _pivot(k, "fruit", (0, 0, 0), b)
    _cyc(p, "rotation_euler", lambda u: (0, 4 * _sin(u), 5 * _sin(u, 1, 0.25)), 48, deg=True)
    _cyc(p, "location", lambda u: (0, 0, 0.1 + 0.1 * _sin(u, 2, 0.75)), 48)
    _twinkle(k, [(3.5, 4.6, 0.8), (-3.6, 3.9, 0.7), (3.3, 1.0, 0.6), (-3.2, 0.9, 0.75), (-2.5, 6.0, 0.6), (2.4, 6.2, 0.55)], y=(1.2, 1.6))


def yg_fruit_split(k):
    """첫맛 열매가 반으로 갈라짐 (1->16, 뒤로 멈춤. 벌어진 폭 약 7). 속은 노란 금빛."""
    S = 5.6
    for s in (1, -1):
        def h(kk, s=s):
            _fruit_side(kk, S, s, 0.26)
            z = FRUIT_CZ * S + S * _fruit_r(0, 0, 1)
            _pivot(kk, "leaf", (s * 0.05 * S, 0, z - 0.005 * S), lambda q: _leaf3(q, 0.32 * S, 0.1 * S, LEAF if s > 0 else LEAF_DK, 0.035 * S), rot=(0, 0, 0 if s > 0 else 180))
            if s > 0:                                                                          # 꼭지는 한쪽에 남음
                _stube(kk, [(0.036 * S, 0, z - 0.08 * S), (0.036 * S, 0, z + 0.01 * S), (0.045 * S, 0, z + 0.07 * S), (0.07 * S, 0, z + 0.13 * S)], [0.034 * S, 0.027 * S, 0.024 * S, 0.03 * S], "#7d5a2e", sides=16, rough=0.8)
        p = _pivot(k, "fruit_%s" % ("l" if s > 0 else "r"), (0, 0, 0), h)
        _split_keys(p, s, 1.85, 52)


# ================================================================== 구름버섯
def _mush_cap(k, R, z, seed=2):
    """구름처럼 몽글몽글한 갓 (z = 갓 아래 테 높이) 과 아래쪽 주름."""
    r = random.Random(seed)
    b = [(0, 0, z + 0.32 * R, 0.86 * R, 0.86 * R, 0.42 * R)]
    for i in range(9):
        a = TAU * i / 9 + 0.17
        q = R * r.uniform(0.30, 0.36)
        b.append((0.72 * R * math.cos(a), 0.72 * R * math.sin(a), z + 0.17 * R, q, q, q * 0.92))
    for i in range(6):
        a = TAU * i / 6 + 0.5
        q = R * r.uniform(0.31, 0.37)
        b.append((0.42 * R * math.cos(a), 0.42 * R * math.sin(a), z + 0.47 * R, q, q, q))
    b.append((0.03 * R, 0, z + 0.62 * R, 0.4 * R, 0.4 * R, 0.36 * R))
    ob = _blob(k, b, "#f3f4ff", voxel=0.034 * R, smooth=6)
    st = [(-0.16, "#c9b9ea"), (0.12, "#dfe0fb"), (0.42, "#f4f6ff"), (0.9, "#ffffff")]
    _paint(ob, lambda x, y, w: _ramp(st, (w - z) / R), rough=0.9)
    n, m = 160, 8                                                                               # 갓 아래: 굵은 주름 20 줄
    V, F = [], []
    for j in range(m + 1):
        q = 0.16 + 0.66 * j / m
        for i in range(n):
            a = TAU * i / n
            V.append((R * q * math.cos(a), R * q * math.sin(a), z - R * (0.27 - 0.11 * (j / m)) - 0.022 * R * math.sin(20 * a) * math.sin(math.pi * min(1, j / m * 1.1 + 0.05))))
    for j in range(m):
        F += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    V += [(R * 0.72 * math.cos(TAU * i / n), R * 0.72 * math.sin(TAU * i / n), z + 0.12 * R) for i in range(n)]
    o = (m + 1) * n
    F += [(m * n + i, m * n + (i + 1) % n, o + (i + 1) % n, o + i) for i in range(n)]
    _mesh(k, V, F, "#ffdcae", 0.85)


def _mush_stem(k, R, z0, z1, base=True, top=True):
    """통통한 자루 (z0 -> z1). 아래쪽이 더 굵음."""
    H = z1 - z0
    pr = [(0, 0.0)] + ([(0.30, 0.0), (0.37, 0.03), (0.395, 0.1)] if base else [(0.36, 0.0), (0.375, 0.012)]) + [(0.37, 0.25), (0.31, 0.48), (0.27, 0.72), (0.28, 1.0), (0, 1.0)]
    Q = [(r * R, z0 + h * H) for r, h in pr]
    C = _curve(Q[1:-1], 5)
    _crisp(_lathe(k, [Q[0]] + C + [Q[-1]], "#fff3dc", sides=56, rough=0.85), 50)


def yg_mush(k):
    """집채만 한 구름버섯을 어깨에 멘 크기 (손 소품, 갓 지름 약 3.6, 길이 4.6, 자루를 쥠)."""
    _mush_stem(k, 1.25, 0.0, 3.05)
    _mush_cap(k, 1.62, 3.15)


def yg_mush_big(k):
    """집채만 한 구름빛 버섯 (높이 9, 갓 지름 약 9.5, 원점 = 바닥)."""
    _mush_stem(k, 3.6, -0.15, 5.0)
    _mush_cap(k, 4.4, 4.75)


CUT_Z = 1.15


def yg_mush_cut(k):
    """버섯 밑동이 싹둑 잘려 화면 오른쪽(-x)으로 기움 (1->14, 뒤로 멈춤). 1프레임 모습은 yg_mush_big 과 거의 같음."""
    R = 3.6
    H = 5.15                                                                                   # yg_mush_big 자루와 같은 곡선을 CUT_Z 에서 나눔
    pr = [(0.30, 0.0), (0.37, 0.03), (0.395, 0.1), (0.37, 0.25), (0.31, 0.48), (0.27, 0.72), (0.28, 1.0)]
    C = _curve([(r * R, -0.15 + h * H) for r, h in pr], 8)
    lo = [c for c in C if c[1] < CUT_Z - 0.02]
    hi = [c for c in C if c[1] > CUT_Z + 0.02]
    rc = next(a[0] + (b[0] - a[0]) * (CUT_Z - a[1]) / (b[1] - a[1]) for a, b in zip(C, C[1:]) if a[1] <= CUT_Z < b[1])
    _crisp(_lathe(k, [(0, -0.15)] + lo + [(rc, CUT_Z - 0.01), (0, CUT_Z - 0.01)], "#fff3dc", sides=56, rough=0.85), 50)
    _lathe(k, [(0, CUT_Z - 0.3), (rc * 0.8, CUT_Z - 0.3), (rc * 0.8, CUT_Z + 0.02), (rc * 0.72, CUT_Z + 0.05), (0, CUT_Z + 0.075)], "#ffe2b4", sides=56, rough=0.8)       # 잘린 속살

    def top(kk):                                                                              # 원점 = 잘린 자리 오른쪽 끝
        def b(q):
            _crisp(_lathe(q, [(0, CUT_Z + 0.01), (rc, CUT_Z + 0.01)] + hi + [(0, 5.0)], "#fff3dc", sides=56, rough=0.85), 50)
            _mush_cap(q, 4.4, 4.75)
        _pivot(kk, "mush_in", (rc, 0, -CUT_Z), b)
    p = _pivot(k, "mush_top", (-rc, 0, CUT_Z), top)
    R_, L = [], []
    for f in range(1, 15):
        t = max(0.0, (f - 3) / 9.0)
        e = min(1.0, t) ** 2.0
        wob = 1.6 * math.sin(math.pi * max(0.0, (f - 12) / 2.0)) if f > 12 else 0.0
        R_.append((f, (0, -(24 * e - wob), 0)))
        L.append((f, (-rc - 0.25 * e, 0, CUT_Z + (0.12 * math.sin(math.pi * min(1.0, t))))))
    for f in range(15, 61):                                                                   # 딱 멈추지 않게: 살짝 출렁이며 아주 천천히 더 기욺
        u = f - 14
        R_.append((f, (0, -(24 + 3.0 * (1 - math.exp(-u / 22.0)) - 1.1 * math.exp(-u / 7.0) * math.sin(u * 0.75)), 0)))
    _keys(p, "rotation_euler", R_, "LINEAR", deg=True)
    _keys(p, "location", L, "LINEAR")


# ================================================================== 불꽃 고추
def _flame(k, r, h, emit=0.75):
    """통통한 불꽃 한 덩이 (원점 = 아래, 색은 노랑 -> 주황 -> 빨강으로 번짐)."""
    pr = [(0, 0), (0.55, 0.04), (0.92, 0.18), (1.0, 0.34), (0.86, 0.52), (0.56, 0.72), (0.26, 0.88), (0.05, 1.0)]
    C = _curve(pr, 6)
    n = 32
    V, F = [], []
    for q, w in C:
        for i in range(n):
            a = TAU * i / n
            rr = max(0.004, q * r) * (1 + 0.10 * math.cos(5 * a + 2) * w)
            V.append((rr * math.cos(a) + 0.16 * r * math.sin(5.0 * w) * w, rr * math.sin(a), h * w))
    for j in range(len(C) - 1):
        F += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    F += [tuple(range(n)), tuple(range((len(C) - 1) * n, len(C) * n))]
    ob = _mesh(k, V, F, "#ff9a2e", 0.6, emit)
    st = [(0.0, "#f4511e"), (0.18, "#ff8a22"), (0.42, "#ffc733"), (0.7, "#ff9a26"), (1.0, "#f0481c")]
    return _paint(ob, lambda x, y, z: _ramp(st, z / h), rough=0.6, emit=emit)


def _flicker(p, P0, amp=1.0, ph=0.0):
    _cyc(p, "scale", lambda u: (1 + 0.07 * amp * _sin(u, 4, ph + 0.5), 1 + 0.07 * amp * _sin(u, 4, ph + 0.5), 1 + 0.13 * amp * _sin(u, 4, ph) + 0.05 * _sin(u, 6, ph)), P0)
    _cyc(p, "rotation_euler", lambda u: (4 * amp * _sin(u, 2, ph), 7 * amp * _sin(u, 2, ph + 0.3), 0), P0, deg=True)


def yg_chili(k):
    """불꽃 달린 빨간 고추 (손 소품, 고추 길이 1.5, 불꽃까지 2.5, 꼭지를 쥐고 끝이 위, 48 반복)."""
    _stube(k, [(0, 0, -0.02), (0, 0, 0.14), (0.0, 0, 0.34), (0, 0, 0.44)], [0.085, 0.075, 0.08, 0.14], "#4f9a3a", sides=20, rough=0.6)
    _lathe(k, [(0, 0.38), (0.2, 0.36), (0.285, 0.42), (0.27, 0.5), (0, 0.54)], "#5fb045", sides=40, rough=0.55)
    ob = _stube(k, [(0, 0, 0.42), (0, 0, 0.55), (0, 0, 0.85), (0.03, 0, 1.2), (0.1, 0, 1.5), (0.2, 0, 1.72), (0.27, 0, 1.8)], [0.17, 0.27, 0.315, 0.27, 0.18, 0.09, 0.03], CHILI, n=8, sides=40, rough=0.25)
    _paint(ob, lambda x, y, z: _ramp([(0.4, "#c9262a"), (0.9, "#ea352c"), (1.7, "#ff6a2a")], z), rough=0.25)
    p = _pivot(k, "flame", (0.13, 0, 1.36), lambda kk: _flame(kk, 0.42, 1.25))
    _flicker(p, 48)
    q = _pivot(k, "flame_s", (0.42, 0.06, 1.5), lambda kk: _pivot(kk, "f", (0, 0, 0), lambda c: _flame(c, 0.2, 0.62), rot=(0, 16, 0)))
    _flicker(q, 48, 1.0, 0.3)


# ================================================================== 국자·숟가락·그릇
def _ladle(k, r=0.46, L=2.5, metal=STEEL, grip=WOOD, s=1.0):
    n = 10
    pr = [(0, 0.0)] + [(r * math.sin(math.pi / 2 * j / n), r - r * math.cos(math.pi / 2 * j / n)) for j in range(1, n + 1)] + [(r * 1.04, r * 1.06), (r * 0.98, r * 1.12), (r * 0.9, r * 1.06)]
    pr += [(r * 0.86 * math.sin(math.pi / 2 * j / n), r - r * 0.82 * math.cos(math.pi / 2 * j / n)) for j in range(n, 0, -1)] + [(0, r * 0.18)]
    _lathe(k, pr, metal, sides=48, rough=0.28)
    _stube(k, [(0, -r * 0.86, r * 0.75), (0, -r * 1.08, r * 1.25), (0, -r * 1.08, L * 0.45), (0, -r * 0.98, L * 0.66)], r * 0.155, metal, sides=16, rough=0.28)
    _stube(k, [(0, -r * 1.0, L * 0.6), (0, -r * 0.98, L * 0.64), (0, -r * 0.96, L * 0.8), (0, -r * 0.94, L * 0.96), (0, -r * 0.94, L)], [r * 0.2, r * 0.27, r * 0.23, r * 0.29, r * 0.14], grip, sides=20, rough=0.7)


def yg_ladle(k):
    """국자 (손 소품, 길이 2.5, 원점 = 국자 바닥, 자루가 위로)."""
    _ladle(k)


def yg_spoon(k):
    """둥근 나무 숟가락 (손 소품, 길이 1.9, 자루를 쥐고 넓은 쪽이 위, 오목한 면 +y)."""
    _stube(k, [(0, 0, 0), (0, 0, 0.1), (0, -0.02, 0.7), (0, -0.04, 1.1), (0, -0.06, 1.27)], [0.06, 0.1, 0.075, 0.075, 0.07], WOOD_LT, sides=18, rough=0.6)
    n, m = 48, 10
    V, F = [], []
    for sg in (0, 1):
        for j in range(m + 1):
            q = j / m
            for i in range(n):
                a = TAU * i / n
                d = 0.13 * (1 - q * q)
                V.append((0.29 * q * math.cos(a), -d + (0.0 if sg else 0.075) * (1 - 0.0 * q), 1.58 + 0.38 * q * math.sin(a)))
    o = (m + 1) * n
    for b in (0, o):
        F += [(b + j * n + i, b + j * n + (i + 1) % n, b + (j + 1) * n + (i + 1) % n, b + (j + 1) * n + i) for j in range(m) for i in range(n)]
    F += [(m * n + i, m * n + (i + 1) % n, o + m * n + (i + 1) % n, o + m * n + i) for i in range(n)]
    _crisp(_mesh(k, V, F, WOOD_LT, 0.6), 50)


def _bowl(k, R, H, col, rim, y=0.0, sides=56):
    _crisp(_lathe(k, [(0, 0), (0.46 * R, 0), (0.5 * R, 0.05 * H), (0.48 * R, 0.12 * H), (0.76 * R, 0.36 * H), (0.94 * R, 0.68 * H), (R, 0.98 * H), (0.965 * R, 1.03 * H), (0.9 * R, 0.98 * H), (0.82 * R, 0.68 * H), (0.6 * R, 0.4 * H), (0, 0.32 * H)], col, sides=sides, rough=0.5), 60)
    _ring(k, [(0.9 * R, 0.6 * H), (0.965 * R, 0.6 * H), (1.03 * R, 0.68 * H), (1.045 * R, 0.8 * H), (0.98 * R, 0.86 * H), (0.93 * R, 0.86 * H)], rim, sides=sides, rough=0.5, deg=70)


def _soup_top(k, R, z, col="#f3a53f", seed=1, g=1.0):
    k.sphere(1.0, (0, 0, z), col, scale=(0.9 * R, 0.9 * R, 0.07 * R), rough=0.35)
    r = random.Random(seed)
    for i in range(7):
        a = TAU * i / 7 + r.uniform(-0.2, 0.2)
        q = R * (0.52 if i % 2 else 0.3) * g
        c = ("#e8622c", "#6fb04c", "#fff0c4")[i % 3]
        k.sphere(1.0, (q * math.cos(a), q * math.sin(a), z + 0.05 * R), c, scale=(0.155 * R, 0.155 * R, 0.1 * R), rough=0.5)


def yg_bowl(k):
    """김이 나는 그릇 (손 소품, 지름 1.45, 원점 = 바닥, 김 48 반복)."""
    _bowl(k, 0.7, 0.72, "#d9743c", CREAM)
    _soup_top(k, 0.7, 0.56)
    _steam(k, ((0.2, 0, 0.0), (-0.22, 0.05, 0.36), (0.02, -0.05, 0.7)), 0.7, 1.0, 0.15)


# ================================================================== 황금 국자 대포
def _wheel(k, R, w=0.42):
    """둥근 나무 바퀴 (축 = x). 금테와 굵은 살 여섯."""
    def b(kk):                                                                                # 축 = z 로 만들고 눕힘
        _ring(kk, [(0.80 * R, -w * 0.5), (0.98 * R, -w * 0.5), (R, -w * 0.42), (R, w * 0.42), (0.98 * R, w * 0.5), (0.80 * R, w * 0.5), (0.78 * R, w * 0.42), (0.78 * R, -w * 0.42)], GOLD, sides=64, rough=0.35)
        _crisp(_lathe(kk, [(0, -w * 0.62), (0.2 * R, -w * 0.62), (0.26 * R, -w * 0.5), (0.26 * R, w * 0.5), (0.2 * R, w * 0.62), (0, w * 0.62)], GOLD, sides=40, rough=0.35), 40)
        for i in range(6):
            a = math.radians(60 * i + 30)
            kk.box((0.62 * R, 0.2 * R, w * 0.6), (0.52 * R * math.cos(a), 0.52 * R * math.sin(a), 0), WOOD, rot=(0, 0, math.degrees(a)), rough=0.7, bevel=0.05)
    return _pivot(k, "wheel", (0, 0, 0), b, rot=(0, 90, 0))


def yg_cannon(k):
    """황금 냄비단의 대포 (폭 4, 길이 약 5.6, 국자까지 높이 4.7). 앞(+y)으로 쏨: 포구 끝 약 (0, 3.0, 2.75). 위에 커다란 황금 국자 장식."""
    for s in (1, -1):
        _pivot(k, "wheel_at", (s * 1.72, 0.1, 1.15), lambda kk: _wheel(kk, 1.15))
    k.cyl(0.17, 3.5, (0, 0.1, 1.15), GOLD_DK, rot=(0, 90, 0), sides=28, rough=0.4)
    for s in (1, -1):                                                                         # 받침 다리
        ob = _prism(k, [(-2.6, 0.12), (-2.15, 0.1), (0.9, 1.12), (0.95, 1.62), (0.5, 1.75), (-0.4, 1.55)], 0.42, WOOD, "yz", s * 0.98, rough=0.7)
        _bevel(ob, 0.05)
    k.box((1.6, 0.46, 0.4), (0, -1.72, 0.62), WOOD_DK, rough=0.7, bevel=0.07)

    def barrel(kk):                                                                            # 축 = z, 원점 = 포신 가운데
        pr = [(0, -1.95), (0.5, -1.92), (0.86, -1.72), (1.0, -1.35), (0.98, -0.6), (0.86, 0.6), (0.78, 1.7), (0.8, 1.9), (0.98, 2.05), (1.05, 2.2), (1.05, 2.42), (0.96, 2.52), (0.7, 2.52), (0.62, 2.42), (0.62, 1.2), (0, 1.2)]
        _crisp(_lathe(kk, pr, PURPLE, sides=64, rough=0.4), 35)
        _lathe(kk, [(0, 1.24), (0.575, 1.24), (0.575, 2.3), (0.535, 2.3), (0.535, 1.3), (0, 1.3)], "#241a33", sides=48, rough=0.9)            # 어두운 포구 속
        for z, r in ((-1.2, 1.0), (0.15, 0.915), (1.62, 0.79)):
            _ring(kk, [(r - 0.12, z - 0.15), (r + 0.06, z - 0.15), (r + 0.1, z - 0.09), (r + 0.1, z + 0.09), (r + 0.06, z + 0.15), (r - 0.12, z + 0.15)], GOLD, sides=64, rough=0.3, deg=70)
        kk.sphere(0.3, (0, 0, -2.08), GOLD, rough=0.3)
        for s in (1, -1):                                                                      # 냄비 손잡이처럼 생긴 고리
            _stube(kk, [(s * 0.84, 0, 0.62), (s * 1.12, 0, 0.62), (s * 1.24, 0, 0.88), (s * 1.12, 0, 1.14), (s * 0.78, 0, 1.14)], 0.095, GOLD, sides=16, rough=0.3)

        def deco(q):                                                                           # 황금 국자 (자루는 포신 위에 눕고 국자는 포구 위에서 위를 봄)
            _stube(q, [(0, 0, -1.7), (0, 0, -1.5), (0, 0, -0.3), (0, 0, 0.9), (0, 0.04, 1.5), (0, 0.3, 1.86)], [0.09, 0.16, 0.12, 0.12, 0.13, 0.13], GOLD, sides=20, rough=0.25)
            q.sphere(0.21, (0, 0, -1.72), GOLD_HI, rough=0.3)

            def cup(c):
                r, n = 0.62, 10
                p = [(0, 0.0)] + [(r * math.sin(math.pi / 2 * j / n), r - r * math.cos(math.pi / 2 * j / n)) for j in range(1, n + 1)] + [(r * 1.05, r * 1.06), (r * 0.98, r * 1.13), (r * 0.88, r * 1.06)]
                p += [(r * 0.84 * math.sin(math.pi / 2 * j / n), r - r * 0.8 * math.cos(math.pi / 2 * j / n)) for j in range(n, 0, -1)] + [(0, r * 0.2)]
                _lathe(c, p, GOLD, sides=52, rough=0.25)
            _pivot(q, "deco_cup", (0, 0.06, 2.42), cup, rot=(-90, 0, 0))
        _pivot(kk, "deco", (0, -1.17, 0), lambda q: _pivot(q, "deco_f", (0, 0, 0), deco, rot=(0, 0, 180)))
    _pivot(k, "barrel", (0, 0.55, 2.05), barrel, rot=(-74, 0, 0))


def yg_shot(k):
    """토마토 모양 대포알 (지름 1.3, 원점 = 가운데)."""
    def rad(dx, dy, dz):                                                                       # y 를 위로 두고 만들어 눕힘
        a = math.atan2(dz, dx)
        s = math.hypot(dx, dz)
        return 0.65 * (1 - 0.13 * abs(dy) ** 3 + 0.035 * s ** 2 * math.cos(6 * a) - 0.12 * math.exp(-((1 - dy) / 0.05) ** 1.0) * (dy > 0))
    _pivot(k, "tomato", (0, 0, 0), lambda kk: _polar(kk, rad, "#ea3b2e", nu=120, nv=48, rough=0.25), rot=(90, 0, 0))

    def top(kk):
        for i in range(5):
            _pivot(kk, "sepal", (0, 0, 0), lambda q: _leaf3(q, 0.42, 0.11, "#56a33e", 0.05, 0.25), rot=(0, 0, 72 * i + 10))
        _stube(kk, [(0, 0, -0.08), (0, 0, 0.05), (0.02, 0, 0.14), (0.05, 0, 0.21)], [0.075, 0.06, 0.05, 0.06], LEAF_DK, sides=16, rough=0.6)
    _pivot(k, "tomato_top", (0, 0, 0.545), top)


def yg_boom(k):
    """대포 연기가 펑 (1->16, 17부터 안 보임, 불투명). 원점 = 터지는 자리, 지름 약 6 까지."""
    r = random.Random(6)
    n = 13
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n
        a = i * 2.39996
        s = math.sqrt(1 - z * z)
        d = (s * math.cos(a), s * math.sin(a) * 0.8, z)
        R = r.uniform(0.8, 1.15)
        c = ("#fff4e2", "#ffe1bd", "#f3ead9")[i % 3]

        def puff(kk):
            b = [(0, 0, 0, R)]
            for j in range(6):
                e = TAU * j / 6 + r.uniform(-0.3, 0.3)
                b.append((0.62 * R * math.cos(e), 0.5 * R * r.uniform(-1, 1), 0.62 * R * math.sin(e), R * r.uniform(0.5, 0.68)))
            _blob(kk, b, c, voxel=0.1, smooth=4, rough=1.0, emit=0.12)
        p = _pivot(k, "boom_%d" % i, (0, 0, 0), puff)
        L, S = [], []
        t0 = r.uniform(0.0, 0.12)
        for f in range(1, 18):
            t = min(1.0, max(0.0, (f - 1) / 15.0))
            e = 1 - (1 - t) ** 2.8
            q = 0.25 + 1.95 * e
            L.append((f, (q * d[0], q * d[1], q * d[2] + 0.5 * t * t)))
            w = 0.0 if t >= 1 else (0.35 + 0.75 * _ease(t / 0.28)) * (1 - _ease((t - 0.45 - t0) / (0.55 - t0)))
            S.append((f, (w, w, w)))
        _keys(p, "location", L, "LINEAR")
        _keys(p, "scale", S, "LINEAR")
    for i in range(9):                                                                         # 처음에 번쩍 튀는 노란 불티
        a, el = TAU * i / 9 + 0.2, r.uniform(-0.5, 0.7)
        d = (math.cos(a) * math.cos(el), 0.5 * math.sin(3 * a), math.sin(a) * math.cos(el))
        p = _pivot(k, "ember_%d" % i, (0, 0, 0), lambda kk: kk.sphere(0.2, (0, 0, 0), "#ffc23a", rough=0.6, emit=1.2))
        L, S = [], []
        for f in range(1, 18):
            t = min(1.0, (f - 1) / 11.0)
            q = 0.4 + 3.2 * (1 - (1 - t) ** 2.2)
            L.append((f, (q * d[0], q * d[1], q * d[2] - 0.8 * t * t)))
            w = 1 - _ease((t - 0.35) / 0.65)
            w = 0.0 if w < 0.2 else w
            S.append((f, (w, w, w)))
        _keys(p, "location", L, "LINEAR")
        _keys(p, "scale", S, "LINEAR")


# ================================================================== 콧김 바람
def yg_wind(k):
    """앞(+y)으로 몰아치는 굵은 바람 줄기, 바람 덩이, 나뭇잎 (1->24, 25부터 안 보임). 괴물 코(0, -20, 4)에서 부채꼴로 퍼짐.
    원점 = 바닥 가운데, 지나가는 곳 y -12 -> 11, x -9..9, z 0.6..9."""
    from mathutils import Vector
    r = random.Random(9)
    src = Vector((0, -20, 4.2))
    pos = [(-5.4, 1.5), (5.2, 1.3), (-3.0, 3.4), (2.6, 2.4), (6.0, 4.4), (-6.2, 5.2), (1.2, 6.2), (4.0, 7.2), (-3.6, 7.4), (-1.6, 1.2)]            # y = 0 에서 지나는 자리
    for i, (x, z) in enumerate(pos):
        d = (Vector((x, 0, z)) - src).normalized()
        Ln, R = r.uniform(7.5, 10.0), r.uniform(0.34, 0.48)
        sg = 1 if i % 2 else -1

        def streak(kk):
            _stube(kk, [(0, 0, -Ln), (0.1 * sg, 0, -0.72 * Ln), (0.22 * sg, 0, -0.4 * Ln), (0.1 * sg, 0, -0.14 * Ln), (0, 0, 0)], [0.02, 0.5 * R, R, 0.8 * R, 0.03], ("#ffffff", "#e3f1ff")[i % 2], n=10, sides=20, rough=0.8, emit=0.25)
        rot = tuple(math.degrees(a) for a in d.to_track_quat("Z", "Y").to_euler())
        p = _pivot(k, "gust_%d" % i, (0, 0, 0), streak, rot=rot)
        f0 = (i * 5) % 11
        L, S = [], []
        for f in range(1, 26):
            t = min(1.0, max(0.0, (f - f0) / 13.0))
            c = src + d * (9 + 25 * t)
            L.append((f, tuple(c)))
            w = 0.0 if t <= 0 or t >= 1 else _ease(min(1.0, t / 0.3, (1 - t) / 0.3))
            S.append((f, (w, w, w)))
        _keys(p, "location", L, "LINEAR")
        _keys(p, "scale", S, "LINEAR")
    for i in range(7):                                                                         # 굴러오는 바람 덩이
        x, z = -5.5 + 11 * ((i * 0.618 + 0.2) % 1.0), 1.2 + 5.6 * ((i * 0.41 + 0.15) % 1.0)
        d = (Vector((x, 0, z)) - src).normalized()
        R = r.uniform(0.75, 1.05)
        p = _pivot(k, "gustball_%d" % i, (0, 0, 0), lambda kk: _blob(kk, [(0, 0, 0, R), (0.6 * R, 0, 0.35 * R, 0.7 * R), (-0.55 * R, 0.1 * R, 0.4 * R, 0.68 * R), (0.1 * R, 0, -0.55 * R, 0.66 * R), (0, -0.7 * R, 0.1 * R, 0.6 * R)], WHITE, voxel=0.1, smooth=4, rough=1.0, emit=0.2))
        f0 = 1 + (i * 3) % 9
        L, S, Q = [], [], []
        for f in range(1, 26):
            t = min(1.0, max(0.0, (f - f0) / 14.0))
            L.append((f, tuple(src + d * (8 + 21 * t))))
            w = 0.0 if t <= 0 or t >= 1 else _ease(min(1.0, t / 0.35, (1 - t) / 0.4)) * (0.7 + 0.5 * t)
            w = 0.0 if w < 0.15 else w
            S.append((f, (w, w, w)))
            Q.append((f, (0, 160 * t * (1 if x > 0 else -1), 0)))
        _keys(p, "location", L, "LINEAR")
        _keys(p, "scale", S, "LINEAR")
        _keys(p, "rotation_euler", Q, "LINEAR", deg=True)
    for i in range(12):
        x, z = -7 + 14 * ((i * 0.618 + 0.1) % 1.0), 1.0 + 6.4 * ((i * 0.38 + 0.3) % 1.0)
        c = (LEAF, "#8bc34a", "#f0a63a", LEAF_DK)[i % 4]
        p = _pivot(k, "leaf_%d" % i, (0, 0, 0), lambda kk: _pivot(kk, "lf", (-0.5, 0, 0), lambda q: _leaf3(q, 1.05, 0.33, c, 0.1)))
        f0 = 1 + (i * 3) % 10
        a0, sp, b0 = r.uniform(0, 360), r.uniform(200, 380) * r.choice((-1, 1)), r.uniform(-40, 40)
        L, S, Q = [], [], []
        for f in range(1, 26):
            t = min(1.0, max(0.0, (f - f0) / 14.0))
            y = -7 + 17 * t
            L.append((f, (x * (1 + 0.04 * (y + 7)), y, z + 0.7 * math.sin(5 * t + i))))
            w = 0.0 if t <= 0 or t >= 1 else _ease(min(1.0, t / 0.2, (1 - t) / 0.2))
            S.append((f, (w, w, w)))
            Q.append((f, (60 + b0 + 0.5 * sp * t, sp * t, a0 + 0.6 * sp * t)))
        _keys(p, "location", L, "LINEAR")
        _keys(p, "scale", S, "LINEAR")
        _keys(p, "rotation_euler", Q, "LINEAR", deg=True)


# ================================================================== 굴러떨어지는 바위
def yg_rocks(k):
    """바위 일곱 개가 위에서 떨어져 튕기고 굴러 멈춤 (1->30, 뒤로 멈춤). 원점 = 바닥 가운데. 처음엔 z 15 위 (화면 밖), 멈춘 자리는 x -7..7, y -4..1.5, 가운데(|x| < 2)는 비움."""
    # 멈춘 x, y, 반지름, 떨어지기 시작 프레임, 떨어진 x
    items = ((4.4, -1.0, 1.15, 1, 3.2), (-4.8, -1.8, 1.3, 3, -3.4), (6.7, 0.6, 0.75, 6, 5.0), (-6.6, 0.9, 0.85, 5, -5.2), (2.9, 1.2, 0.6, 9, 2.3), (-3.0, 0.9, 0.62, 10, -2.4), (6.4, -3.2, 1.0, 8, 5.3))
    for i, (x1, y1, R, f0, x0) in enumerate(items):
        def rock(kk):
            ob = T._rock(kk, R, (0, 0, 0), ("#a3917c", "#8f8274", "#b09b80")[i % 3], 20 + i, rough=0.95, sub=2)
            _bevel(ob, 0.05 * R)
        p = _pivot(k, "rock_%d" % i, (0, 0, 0), rock)
        z0, zf = 15.5 + i * 0.4, R * 0.93
        ta = 7.0                                                                              # 떨어지는 데 걸리는 프레임
        L, Q = [], []
        dirx = 1 if x1 > x0 else -1
        for f in range(1, 31):
            t = f - f0
            if t < ta:
                u = max(0.0, t / ta)
                x, z = x0, z0 + (zf - z0) * u * u
                h = 0.0
            else:
                h = min(1.0, (t - ta) / max(1.0, 29 - f0 - ta))
                e = 1 - (1 - h) ** 2
                x = x0 + (x1 - x0) * e
                z = zf
                a, b = 5.0, 8.0                                                                # 두 번 튕김
                v = t - ta
                if v < a:
                    z += 1.25 * R ** 0.3 * 4 * (v / a) * (1 - v / a)
                elif v < b:
                    w = (v - a) / (b - a)
                    z += 0.35 * 4 * w * (1 - w)
            L.append((f, (x, y1 - 0.8 * (1 - (1 - (1 - h) ** 2)), z)))
            Q.append((f, (25 * i + 14 * max(0.0, min(t, ta)), math.degrees((x - x0) / R) + dirx * 6 * max(0.0, min(t, ta)), 40 * i)))
        _keys(p, "location", L, "LINEAR")
        _keys(p, "rotation_euler", Q, "LINEAR", deg=True)


# ================================================================== 고기와 생선 더미
MEAT, MEAT_DK, FAT, BONE = "#c8603c", "#9d4529", "#ffd9bd", "#fff3dd"


def _bone_end(k, x, r=0.2, s=1):
    for q in (1, -1):
        k.sphere(r, (x + s * 0.08, 0, q * r * 0.72), BONE, rough=0.5)


def _m_bone(k):
    """양쪽에 뼈가 나온 통고기 (길이 3.2, 축 x)."""
    C = _curve([(0.0, -0.98), (0.34, -0.97), (0.62, -0.8), (0.8, -0.35), (0.82, 0.2), (0.66, 0.75), (0.36, 0.97), (0.0, 0.98)], 6)
    ob = _lathe(k, [(max(0.0, r), z) for r, z in C], MEAT, sides=48, rough=0.45)
    _paint(ob, lambda x, y, z: _ramp([(-0.6, "#a94d2c"), (0.2, "#cd6a3e"), (0.9, "#e08a50")], 0.8 * x + 0.35 * _noise(2.2 * x, 2.2 * y, 2.2 * z)), rough=0.4)
    k.cyl(0.17, 3.0, (0, 0, 0), BONE, sides=24, rough=0.5)
    for s in (1, -1):
        for q in (1, -1):
            k.sphere(0.24, (q * 0.17, 0, s * 1.5), BONE, rough=0.5)


def _m_leg(k):
    """닭다리꼴 고기 (길이 2.6, 축 z)."""
    C = _curve([(0.0, 1.35), (0.45, 1.25), (0.72, 0.85), (0.74, 0.35), (0.5, -0.2), (0.27, -0.55), (0.2, -0.7), (0.0, -0.72)], 6)
    ob = _lathe(k, [(max(0.0, r), z) for r, z in C], MEAT, sides=48, rough=0.4)
    _paint(ob, lambda x, y, z: _ramp([(-0.7, "#8e4124"), (0.1, "#c4683a"), (1.0, "#dc9150")], 0.9 * x + 0.3 * _noise(2 * x, 2 * y, 2 * z)), rough=0.4)
    k.cyl(0.13, 0.8, (0, 0, -0.95), BONE, sides=20, rough=0.5)
    for q in (1, -1):
        k.sphere(0.19, (q * 0.14, 0, -1.36), BONE, rough=0.5)


def _m_steak(k):
    """도톰한 생고기 (폭 2.4, 정면 +y): 흰 기름 테와 붉은 살."""
    O = _curve([(1.15, 0.1), (0.8, 0.75), (0.0, 0.85), (-0.9, 0.7), (-1.2, 0.0), (-0.8, -0.75), (0.1, -0.7), (0.85, -0.6), (1.15, 0.1)], 8)[:-1]
    _bevel(_prism(k, O, 0.5, FAT, "xz", 0, rough=0.5), 0.09)
    _bevel(_prism(k, [(x * 0.84, z * 0.8) for x, z in O], 0.62, "#dc4a45", "xz", 0, rough=0.4), 0.05)
    k.cyl(0.2, 0.74, (0.55, 0, 0.12), BONE, rot=(90, 0, 0), sides=28, rough=0.5, bevel=0.05)


def _m_fish(k, col="#5f9fc4", belly="#eaf3f5"):
    """통통한 생선 (길이 3.4, 머리 +x, 옆면 +y)."""
    n, m = 40, 48
    V, F = [], []
    for j in range(m + 1):
        u = j / m
        h = 0.72 * math.sin(math.pi * min(1.0, 0.03 + 0.97 * u ** 0.85)) ** 0.8 * (1 - 0.12 * u) + 0.015
        x = 1.5 - 2.65 * u
        h = max(h, 0.17 * (u > 0.85))
        for i in range(n):
            a = TAU * i / n
            V.append((x, 0.52 * h * math.cos(a), h * math.sin(a)))
    for j in range(m):
        F += [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for i in range(n)]
    F += [tuple(range(n)), tuple(range(m * n, (m + 1) * n))]
    ob = _mesh(k, V, F, col, 0.3)
    _paint(ob, lambda x, y, z: _ramp([(-0.3, belly), (0.12, col)], z + 0.05 * math.sin(3 * x)), rough=0.3)
    tail = _curve([(-1.0, 0.12), (-1.35, 0.3), (-1.85, 0.75), (-1.95, 0.7), (-1.72, 0.0), (-1.95, -0.7), (-1.85, -0.75), (-1.35, -0.3), (-1.0, -0.12)], 6)
    _bevel(_prism(k, tail, 0.16, col, "xz", 0, rough=0.4), 0.05)
    _bevel(_prism(k, _curve([(0.5, 0.55), (0.25, 0.98), (-0.35, 0.92), (-0.75, 0.45)], 8), 0.15, col, "xz", 0, rough=0.4), 0.05)
    for s in (1, -1):
        k.sphere(1.0, (1.0, s * 0.27, 0.14), WHITE, scale=(0.18, 0.09, 0.18), rough=0.2)
        k.sphere(1.0, (1.03, s * 0.36, 0.14), "#2a2230", scale=(0.1, 0.05, 0.1), rough=0.15)
        _pivot(k, "fin", (0.35, s * 0.33, -0.12), lambda kk: kk.sphere(1.0, (-0.28, 0, 0), col, scale=(0.32, 0.055, 0.17), rough=0.4), rot=(0, -20, s * -16))


def _m_sausage(k):
    """굵은 소시지 (길이 2.4)."""
    _stube(k, [(-1.15, 0, 0.12), (-1.1, 0, 0.1), (-0.6, 0, -0.04), (0, 0, -0.1), (0.6, 0, -0.04), (1.1, 0, 0.1), (1.15, 0, 0.12)], [0.1, 0.28, 0.35, 0.35, 0.35, 0.28, 0.1], "#b8432e", sides=28, rough=0.35)
    for x in (-0.5, 0.0, 0.5):
        _stube(k, [(x - 0.14, 0.24, 0.1), (x - 0.04, 0.29, 0.02), (x + 0.04, 0.29, -0.12), (x + 0.14, 0.24, -0.2)], [0.02, 0.06, 0.06, 0.02], "#7f2a1e", sides=12, rough=0.5)


def yg_meatpile(k):
    """사냥꾼들이 던져 둔 고기와 생선 더미 (폭 9, 깊이 약 5, 높이 4, 원점 = 바닥)."""
    k.sphere(1.0, (0, -0.4, 0.1), MEAT_DK, scale=(3.4, 1.7, 2.3), rough=0.6)                                                  # 속을 채운 덩어리 (겉에서는 거의 안 보임)
    A = ((_m_bone, (-2.9, 1.0, 0.85), (90, 78, 20), 1.0), (_m_fish, (2.9, 1.35, 0.6), (-62, 0, 14), 1.0), (_m_leg, (0.2, 1.75, 0.72), (68, 20, -35), 0.95),
         (_m_steak, (-1.0, 1.75, 1.05), (-22, 12, 6), 1.0), (_m_fish, (-3.2, -0.4, 1.6), (-40, 14, 200), 0.95), (_m_bone, (2.6, -0.2, 1.65), (90, 70, -18), 1.0),
         (_m_sausage, (1.6, 1.95, 0.36), (-20, 0, 12), 0.95), (_m_leg, (3.7, 0.2, 0.75), (75, 70, 30), 0.95), (_m_leg, (-1.7, 0.85, 2.2), (50, -40, 20), 0.95),
         (_m_steak, (1.05, 1.15, 2.15), (-30, -14, -8), 1.0), (_m_bone, (-0.5, -0.1, 2.85), (90, 98, 12), 0.95), (_m_fish, (1.6, -0.3, 2.95), (-30, -16, -10), 0.9),
         (_m_sausage, (-2.7, 0.75, 2.05), (0, -28, -10), 0.9), (_m_leg, (0.45, 0.1, 3.3), (30, 25, 0), 0.75), (_m_sausage, (-3.6, 1.9, 0.33), (-15, 0, -24), 0.95),
         (_m_bone, (0.2, -1.9, 1.2), (90, 90, 0), 1.0), (_m_fish, (-1.9, -1.7, 1.6), (30, 10, 10), 0.95), (_m_leg, (2.2, -1.7, 1.5), (-60, 30, 20), 1.0))
    for i, (fn, p, rot, s) in enumerate(A):
        if fn is _m_fish and i in (4, 11):
            _pivot(k, "food", p, lambda kk: _m_fish(kk, "#e08a5a", "#fff0dc"), rot=rot, scale=s)
        else:
            _pivot(k, "food", p, fn, rot=rot, scale=s)


# ================================================================== 접시와 긴 식탁
def _dish(k, R=1.0, col="#fdf6ea", rim="#7fb7c9"):
    """둥근 접시 (지름 2R, 높이 0.2)."""
    _lathe(k, [(0, 0), (0.55 * R, 0), (0.62 * R, 0.03), (0.92 * R, 0.15), (R, 0.19), (0.985 * R, 0.235), (0.9 * R, 0.215), (0.64 * R, 0.1), (0, 0.085)], col, sides=64, rough=0.35)
    k.torus(0.955 * R, 0.045, (0, 0, 0.215), rim, seg=72, ring=12, rough=0.4)


def yg_dish0(k):
    """빈 접시 (지름 2.1)."""
    _dish(k, 1.05)


def yg_dish1(k):
    """수프 접시 (지름 1.9, 높이 0.8, 김 48 반복)."""
    _bowl(k, 0.92, 0.72, "#4f9a8c", CREAM)
    _soup_top(k, 0.92, 0.56, "#f6c65a", 4)
    _steam(k, ((0.26, 0, 0.1), (-0.28, 0.05, 0.45), (0.02, -0.05, 0.8)), 0.72, 1.1, 0.17)


def _rmush(k, s=1.0):
    """구운 버섯 하나 (원점 = 바닥, 높이 0.75)."""
    _lathe(k, [(0, 0), (0.17 * s, 0), (0.2 * s, 0.06 * s), (0.16 * s, 0.32 * s), (0, 0.36 * s)], "#f3d6a2", sides=28, rough=0.7)
    C = _curve([(0.0, 0.76), (0.2, 0.73), (0.38, 0.58), (0.44, 0.4), (0.38, 0.29), (0.15, 0.31), (0.0, 0.32)], 5)
    ob = _lathe(k, [(max(0, r) * s, z * s) for r, z in C], "#b06a34", sides=40, rough=0.45)
    _paint(ob, lambda x, y, z: _ramp([(0.3, "#e0ab66"), (0.5, "#b8703a"), (0.76, "#8d4d26")], z / s), rough=0.45)


def yg_dish2(k):
    """구운 버섯 접시 (지름 2.1, 높이 약 1.1)."""
    _dish(k, 1.05, rim="#e39a4a")
    for x, y, s, rx, ry in ((0.42, 0.18, 0.95, -8, 8), (-0.4, 0.26, 0.9, -10, -10), (0.02, -0.36, 1.1, 6, 0), (0.03, 0.52, 0.62, -14, 0)):
        _pivot(k, "rm", (x, y, 0.1), lambda kk: _rmush(kk, s), rot=(rx, ry, 0))
    for x, y, yw in ((0.78, -0.18, 20), (-0.78, -0.16, 160)):
        _pivot(k, "herb", (x * 0.62, y, 0.2), lambda kk: _leaf3(kk, 0.42, 0.13, LEAF, 0.06, 0.25), rot=(0, 0, yw))


def _t_rice(k):
    _dish(k, 0.95, rim="#8cc06a")
    for x, y, yw in ((0.4, -0.1, 14), (-0.42, -0.1, -12), (0.0, 0.42, 4)):
        def o(kk):
            S = 0.72
            ob = _polar(kk, lambda *d: S / _rice_f(*d), RICE, (0, 0, RICE_CZ * S), 64, 28, rough=0.85)
            _nori(kk, S, RICE_CZ * S)
        _pivot(k, "o", (x, y, 0.15), o, rot=(0, 0, yw))


def _t_fruit(k):
    _bowl(k, 0.95, 0.62, "#b9743c", WOOD_LT)
    for i, (x, y, z, r, c) in enumerate(((0.36, 0.2, 0.72, 0.34, "#f0503c"), (-0.36, 0.22, 0.72, 0.34, "#ffb52e"), (0, -0.36, 0.74, 0.36, "#8cc43e"), (0.0, 0.05, 1.08, 0.33, "#ff8b3a"))):
        k.sphere(1.0, (x, y, z), c, scale=(r, r, r * 0.94), rough=0.35)
        _stube(k, [(x, y, z + r * 0.86), (x, y, z + r * 1.0), (x + 0.03, y, z + r * 1.25)], [0.035, 0.03, 0.035], WOOD_DK, sides=10, rough=0.8)


def _t_bread(k):
    k.box((1.9, 1.15, 0.14), (0, 0, 0.09), WOOD_DK, rough=0.7, bevel=0.05)
    for y, x in ((0.26, 0.08), (-0.26, -0.06)):
        C = _curve([(-0.78, 0.0), (-0.74, 0.13), (-0.5, 0.25), (0, 0.29), (0.5, 0.25), (0.74, 0.13), (0.78, 0.0)], 5)
        _pivot(k, "loaf", (x, y, 0.4), lambda kk: _lathe(kk, [(max(0.0, r), z) for z, r in C], "#d8923f", sides=36, rough=0.7), rot=(0, 90, 4 if y > 0 else -5))
        for q in (-0.36, 0.0, 0.36):
            _stube(k, [(x + q - 0.1, y - 0.14, 0.645), (x + q, y, 0.695), (x + q + 0.1, y + 0.14, 0.645)], [0.02, 0.055, 0.02], "#f8d596", sides=12, rough=0.8)


def _t_roast(k):
    _dish(k, 1.25, rim=GOLD)
    _pivot(k, "roast", (0, 0, 0.78), lambda kk: _m_bone(kk), rot=(0, 90, 0), scale=0.82)
    for x, y, yw in ((0.6, 0.62, 30), (-0.6, 0.62, 150), (0.55, -0.62, -30), (-0.55, -0.62, 210)):
        _pivot(k, "herb", (x, y, 0.22), lambda kk: _leaf3(kk, 0.5, 0.17, LEAF, 0.07, 0.25), rot=(0, 0, yw))


def _t_pot(k):
    """황금 냄비 수프."""
    _lathe(k, [(0, 0), (0.86, 0), (0.98, 0.08), (1.02, 0.3), (1.02, 0.86), (1.1, 0.9), (1.1, 0.99), (0.92, 0.99), (0.92, 0.55), (0, 0.5)], GOLD, sides=64, rough=0.3)
    for s in (1, -1):
        _stube(k, [(s * 0.98, 0.24, 0.62), (s * 1.24, 0.22, 0.66), (s * 1.32, 0, 0.68), (s * 1.24, -0.22, 0.66), (s * 0.98, -0.24, 0.62)], 0.085, GOLD_DK, sides=16, rough=0.4)
    _soup_top(k, 0.98, 0.8, "#f08c3c", 7)


BENCH_X, BENCH_Z, TABLE_L = 3.2, 0.8, 24.0


def yg_table_long(k):
    """세상에서 제일 긴 식탁 (y 방향 길이 24, 폭 4, 윗면 z 2.0, 원점 = 바닥 가운데 = 식탁 한가운데). 음식 가득.
    양옆 긴 의자: x ±3.2 (폭 1.2), 앉는 면 z 0.8. 상판 아래 z 1.8 까지 비어 있어 다리가 들어감."""
    k.box((4.0, TABLE_L, 0.2), (0, 0, 1.9), WOOD_LT, rough=0.65, bevel=0.06)
    k.box((1.5, TABLE_L + 0.1, 0.1), (0, 0, 2.0), "#fff2d8", rough=0.9, bevel=0.03)                                          # 가운데 천 (윗면 2.05)
    for y in (-10.2, -3.4, 3.4, 10.2):
        for s in (1, -1):
            k.box((0.36, 0.5, 1.7), (s * 0.75, y, 0.93), WOOD, rough=0.7, bevel=0.06)
        k.box((2.3, 0.62, 0.2), (0, y, 0.12), WOOD_DK, rough=0.7, bevel=0.05)
    k.box((0.3, 20.0, 0.26), (0, 0, 0.62), WOOD_DK, rough=0.7, bevel=0.05)
    for s in (1, -1):
        k.box((1.2, TABLE_L - 0.6, 0.2), (s * BENCH_X, 0, BENCH_Z - 0.1), WOOD_LT, rough=0.65, bevel=0.06)
        for y in (-10.4, -3.5, 3.5, 10.4):
            k.box((0.9, 0.4, BENCH_Z - 0.16), (s * BENCH_X, y, (BENCH_Z - 0.16) / 2), WOOD, rough=0.7, bevel=0.05)
    food = (_t_pot, _t_rice, _t_roast, yg_dish2, _t_bread, _t_fruit)
    for i in range(9):                                                                         # 가운데 줄
        _pivot(k, "food", (0, -10.4 + 2.6 * i, 2.06), food[(i * 5 + 5) % 6], rot=(0, 0, (0, 8, -6, 12, -10)[i % 5]))
    r = random.Random(3)
    for i in range(9):                                                                         # 양옆 작은 그릇
        for s in (1, -1):
            if i == 8:
                continue
            y = -10.4 + 2.6 * i + 1.3 * (1 if s > 0 else 0.96)
            j = (i + (s > 0)) % 3
            if j == 0:
                _pivot(k, "small", (s * 1.42, y, 2.005), lambda kk: (_bowl(kk, 0.42, 0.42, "#d9743c", CREAM, sides=36), _soup_top(kk, 0.42, 0.33, "#f6c65a", i)))
            elif j == 1:
                _pivot(k, "small", (s * 1.42, y, 2.005), lambda kk: _dish(kk, 0.48))
            else:
                _pivot(k, "small", (s * 1.42, y, 2.005), lambda kk: (_dish(kk, 0.48, rim="#e39a4a"), _pivot(kk, "m", (0, 0, 0.06), lambda q: _rmush(q, 0.62))))


CHAIR_Z = 0.8


def yg_chair(k):
    """빈 나무 의자 (폭 1.9, 깊이 1.8, 앉는 면 z 0.8, 등받이 높이 3.0, 앉으면 +y 를 봄, 원점 = 바닥 가운데)."""
    k.box((1.9, 1.8, 0.2), (0, 0, CHAIR_Z - 0.1), WOOD_LT, rough=0.65, bevel=0.07)
    for sx in (1, -1):
        k.cyl(0.13, CHAIR_Z - 0.14, (sx * 0.72, 0.66, (CHAIR_Z - 0.14) / 2), WOOD, sides=24, rough=0.7)
        k.box((0.25, 0.25, 2.98), (sx * 0.76, -0.74, 1.49), WOOD, rough=0.7, bevel=0.07)
    for z, h in ((1.45, 0.3), (2.05, 0.3), (2.68, 0.44)):
        k.box((1.5, 0.14, h), (0, -0.74, z), WOOD_LT, rough=0.65, bevel=0.05)
    k.sphere(1.0, (0, -0.655, 2.7), "#f5a08a", scale=(0.13, 0.05, 0.13), rough=0.6)                                          # 작은 복숭앗빛 단추


# ================================================================== 꽃잎·반짝·그림 판
def yg_petal(k):
    """큰 꽃잎 12장이 흩날려 내려옴 (48 반복, x -6..6, z 0.4..9, 원점 = 바닥 가운데)."""
    r = random.Random(12)
    for i in range(12):
        R = r.uniform(0.6, 0.85)
        c = ("#ff9fbd", "#9fd6ff", "#ffc3d6", "#c4e6ff")[i % 4]

        def pet(kk):
            _pivot(kk, "pt", (-R, 0, 0), lambda q: _leaf3(q, 2 * R, 0.72 * R, c, 0.16 * R, 0.3))
        p = _pivot(k, "petal_%d" % i, (0, 0, 0), pet)
        x, y = -5.6 + 11.2 * ((i * 0.618 + 0.05) % 1.0), r.uniform(-1.8, 1.8)
        ph, a0, tw = i / 12.0, r.uniform(0, 360), r.choice((-1, 1))
        n = 24
        L, S, Q = [], [], []
        for j in range(n + 1):
            f = 1 + 2 * j
            u = ((j % n) / n + ph) % 1.0
            L.append((f, (x + 0.8 * math.sin(TAU * u + i), y, 9.0 - 8.5 * u)))
            w = _ease(min(1.0, u / 0.12, (1 - u) / 0.12))
            S.append((f, (w, w, w)))
            v = j / n
            Q.append((f, (55 + 28 * math.sin(TAU * v * 2 + i), 24 * math.sin(TAU * v + 2 * i), a0 + tw * 360 * v)))
        _keys(p, "location", L, "LINEAR", cyc=True)
        _keys(p, "scale", S, "LINEAR", cyc=True)
        _keys(p, "rotation_euler", Q, "LINEAR", cyc=True, deg=True)


def yg_spark(k):
    """금빛 반짝 별 10개 (폭 11, 높이 9, 48 반복, 가운데는 비움). 원점 = 아래 가운데."""
    pos = ((-4.6, 1.2, 1.1), (-2.5, 3.4, 0.95), (-4.9, 5.4, 1.25), (-1.6, 6.9, 1.0), (-3.7, 8.3, 1.2), (4.5, 1.6, 1.2), (2.5, 3.0, 0.95), (4.9, 4.8, 1.3), (2.0, 5.6, 1.0), (3.4, 7.9, 1.15))
    _twinkle(k, pos, y=(-0.9, 0.9))


def _star_line(R, n=100, a=0.15, b=0.035):
    O = []
    for i in range(n):
        t = TAU * i / n
        c = math.cos(5 * (t - math.pi / 2))
        O.append((R * (1 + a * c + b * c * c) * math.cos(t), R * (1 + a * c + b * c * c) * math.sin(t)))
    return O


def yg_map(k):
    """전설의 열매가 그려진 낡은 그림 판 (폭 8, 높이 6, 원점 = 아래 가운데, 세워서 +y 를 봄, 글자 없음)."""
    k.box((7.7, 0.3, 5.8), (0, -0.1, 3.0), WOOD_DK, rough=0.8, bevel=0.1)                                                    # 나무 뒤판 앞면 0.05
    for s in (1, -1):
        k.box((7.4, 0.3, 0.42), (0, 0.02, 3.0 + s * 2.8), WOOD, rough=0.75, bevel=0.1)
        k.box((0.42, 0.42, 6.1), (s * 3.8, 0.04, 3.0), WOOD, rough=0.75, bevel=0.1)
    _sheet(k, 7.0, 5.0, 0.03, 0.12, "#c99c55", 3.0, 2, y=0.04)                                                            # 앞면 0.10
    _sheet(k, 7.0, 5.0, 0.03, 0.12, "#f0d79c", 3.0, 5, y=0.09, inset=0.13)                                                   # 앞면 0.15
    FY = 3.55
    for i in range(12):                                                                        # 굵은 빛살 (길고 짧게)
        a = TAU * i / 12 + TAU / 24
        r0, r1, w = 1.62, 2.3 if i % 2 else 2.0, 0.13
        d, e = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
        if FY + r1 * d[1] > 5.3:
            r1 = (5.3 - FY) / d[1]
        if FY + r1 * d[1] < 2.0:
            continue
        O = [(d[0] * r0 + e[0] * w * 0.6, FY + d[1] * r0 + e[1] * w * 0.6), (d[0] * r1 + e[0] * w, FY + d[1] * r1 + e[1] * w), (d[0] * r1 - e[0] * w, FY + d[1] * r1 - e[1] * w), (d[0] * r0 - e[0] * w * 0.6, FY + d[1] * r0 - e[1] * w * 0.6)]
        _prism(k, O, 0.1, "#e3a63c", "xz", 0.15, rough=0.9)                                                              # 앞면 0.20
    n = 60                                                                                     # 아래: 등에 숲이 있는 산 (괴물 산의 뒷모습 같은 둥근 산)
    for col, hh, x0, w, y in (("#8fae6a", 1.55, 1.7, 1.75, 0.15), ("#7a9c5b", 1.35, -1.9, 1.5, 0.15), ("#5f8a4c", 1.05, 0.0, 2.6, 0.20)):
        O = [(x0 + w * math.cos(math.pi * i / n), (0.72 if y < 0.18 else 0.66) + hh * math.sin(math.pi * i / n) ** 0.8) for i in range(n + 1)]
        _prism(k, O, 0.1, col, "xz", y, rough=0.9)                                                                        # 앞면 0.20, 0.25
    for x, z, r in ((-1.2, 1.62, 0.24), (0.0, 1.78, 0.28), (1.15, 1.62, 0.24)):
        k.cyl(r, 0.12, (x, 0.24, z), "#3f6b3a", rot=(90, 0, 0), sides=36, rough=0.9, bevel=0.03)                                  # 앞면 0.30
    S = 1.22                                                                                  # 가운데 큰 열매
    _prism(k, [(x, FY + z) for x, z in _star_line(S * 1.1)], 0.1, "#8a4b38", "xz", 0.20, rough=0.9)                                # 앞면 0.25
    ob = _polar(k, lambda dx, dy, dz: 1 / ((math.hypot(dx, dz) / (S * 0.97 * (1 + 0.15 * math.cos(5 * (math.atan2(dz, dx) - math.pi / 2)) + 0.035 * math.cos(5 * (math.atan2(dz, dx) - math.pi / 2)) ** 2))) ** 4 + (abs(dy) / 0.2) ** 4) ** 0.25, PINK, (0, 0.2, FY), 160, 40)
    _paint(ob, lambda x, y, z: _ramp([(-0.9, "#f7bf4e"), (0.0, "#f58f7c"), (0.9, "#dd5f7d")], z - FY), rough=0.85)
    for s, L, a in ((1, 0.95, -24), (-1, 0.8, 24)):
        _pivot(k, "leaf", (s * 0.04, 0.38, FY + S * 1.1), lambda kk: _pivot(kk, "l", (0, 0, 0), lambda q: _leaf3(q, L, 0.24, "#5d9a48", 0.1, 0.1), rot=(90, 0, 0 if s > 0 else 180)), rot=(0, a, 0))
    for x, z in ((-2.75, 4.7), (2.75, 4.7)):                                                                            # 작은 구름
        for dx, dz, r in ((-0.32, 0, 0.22), (0.02, 0.1, 0.3), (0.36, 0, 0.22)):
            k.sphere(1.0, (x + dx, 0.15, z + dz), "#fff6dc", scale=(r * 1.15, 0.1, r), rough=0.9)


# ------------------------------------------------------------------ 목록
NAMES = ("yg_rice yg_rice_half yg_fruit yg_fruit_half yg_mush yg_chili yg_ladle yg_spoon yg_bowl yg_rice_big yg_rice_split yg_fruit_big yg_fruit_split "
         "yg_mush_big yg_mush_cut yg_cannon yg_shot yg_boom yg_wind yg_rocks yg_meatpile yg_table_long yg_dish0 yg_dish1 yg_dish2 yg_petal yg_spark yg_chair yg_map").split()
_NOSHADOW = {"yg_boom", "yg_wind", "yg_petal", "yg_spark"}
_NS_PART = ("steam", "spark_")                                 # 김·반짝 별은 그림자를 안 만듦


def _build(name):
    fn = G._clean(globals()[name])

    def b(k):
        fn(k)
        for o in k.root.children_recursive:
            q, ns = o, name in _NOSHADOW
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
    "yg_rice": dict(size=(1.3, 0.65, 1.15), hand=True, grip=(0.0, 0.42, -1.3), hold_rot=_R90), "yg_rice_half": dict(size=(0.9, 0.9, 1.15), hand=True, grip=(0.0, 0.42, -1.3), hold_rot=_R90),
    "yg_fruit": dict(size=(1.2, 0.75, 1.25), hand=True, grip=(0.0, 0.42, -1.3), hold_rot=_R90), "yg_fruit_half": dict(size=(0.9, 0.9, 1.15), hand=True, grip=(0.0, 0.42, -1.3), hold_rot=_R90),
    "yg_mush": dict(size=(3.6, 3.6, 4.6), hand=True, grip=(0.0, -0.4, -1.4), hold_rot=(-66.0, 0.0, 0.0)),
    "yg_chili": dict(size=(0.8, 0.7, 2.6), hand=True, grip=(0.0, 0.3, -1.3), hold_rot=_R90),
    "yg_ladle": dict(size=(1.0, 1.0, 2.5), hand=True, grip=(0.0, -2.0, -1.27), hold_rot=_R90), "yg_spoon": dict(size=(0.6, 0.35, 2.0), hand=True, grip=(0.0, -0.15, -1.3), hold_rot=_R90),
    "yg_bowl": dict(size=(1.45, 1.45, 0.75), hand=True, grip=(0.0, 0.46, -1.35), hold_rot=_R90),
    "yg_rice_big": dict(size=(6.0, 2.9, 5.3)), "yg_rice_split": dict(size=(7.0, 4.0, 5.1)), "yg_fruit_big": dict(size=(6.0, 3.9, 6.4)), "yg_fruit_split": dict(size=(7.0, 4.0, 5.2)),
    "yg_mush_big": dict(size=(9.5, 9.5, 9.0)), "yg_mush_cut": dict(size=(11.0, 9.5, 9.0)), "yg_cannon": dict(size=(4.0, 5.8, 4.7)), "yg_shot": dict(size=(1.3, 1.3, 1.4)),
    "yg_boom": dict(size=(6.0, 5.0, 6.0)), "yg_wind": dict(size=(18.0, 23.0, 9.0)), "yg_rocks": dict(size=(15.0, 6.0, 3.0)), "yg_meatpile": dict(size=(9.0, 5.0, 4.0)),
    "yg_table_long": dict(size=(7.6, 24.0, 3.4)), "yg_dish0": dict(size=(2.1, 2.1, 0.26)), "yg_dish1": dict(size=(1.95, 1.95, 0.76)), "yg_dish2": dict(size=(2.1, 2.1, 1.0)),
    "yg_petal": dict(size=(13.0, 4.0, 9.5)), "yg_spark": dict(size=(11.0, 2.0, 9.5)), "yg_chair": dict(size=(1.9, 1.8, 3.0)), "yg_map": dict(size=(8.1, 0.7, 6.1)),
}

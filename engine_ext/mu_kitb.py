# -*- coding: utf-8 -*-
"""24편 "무인도에 라이벌과 단둘이 떨어졌다" 세트B 공용 부품 + 룩 (engine_ext, 2026-12). 전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음).

완전 오리지널. 실제 게임·애니·영화의 장소를 따르지 않음. 글씨 없음.
render/ 에 복사해서 setlib/mu_jungle.py, mu_fall.py, mu_cave.py 가 import 한다. import 되면 LOOKS 에 아래 룩을 등록한다.

룩
- mu_jungle_day / mu_jungle_night   정글 길 (낮 / 달빛)
- mu_fall_day                       폭포와 웅덩이
- mu_cave_dusk / mu_cave_storm      산 위 동굴 (입구 밖 보랏빛 저녁 / 어두운 폭풍)

움직임은 모두 '프레임 번호' 드라이버라서 어느 장면에서 몇 프레임을 렌더해도 이어진다 (48프레임 반복).
반짝임 방지: 붙는 부품은 0.04 이상 띄우거나 파묻음, 가는 선·작은 점 무늬·반투명 재질 없음. 잎은 넓은 한 장짜리.
"""
import math

import bpy

import cl_kit as C
import dr_kitb as D
import sets as S

M, glow, ball, cyl, area, light, loft, rock = D.M, D.glow, D.ball, D.cyl, D.area, D.light, D.loft, D.rock
SB, Batch, Nodes, drive, grid_mesh, steps, smooth01 = D.SB, D.Batch, D.Nodes, D.drive, D.grid_mesh, D.steps, D.smooth01

_DOF = ((18.0, 0.0), (10.0, 2.5), (5.5, 5.0))

S.LOOKS["mu_jungle_day"] = dict(
    exposure=0.12, sat=1.1, contrast=0.06, lift=(0.0, 0.004, 0.0),
    bloom=0.32, bloom_threshold=0.9, bloom_size=0.6,
    haze=dict(color="#cdeab0", start=28.0, scale=80.0, max=0.78), dof=_DOF,
    sun=dict(energy=3.0, elev=54.0, az=32.0, color="#fff0c8", angle=2.5),
    ambient=dict(color="#b2d2b4", strength=0.72), jungle="day",
    sky=[(0.0, "#e4f5c8"), (0.12, "#d2f0d4"), (0.35, "#92d8ee"), (0.9, "#4ea6ea")],
    clouds=[(0.5, "#e0f0e4"), (0.75, "#ffffff")])
S.LOOKS["mu_jungle_night"] = dict(
    exposure=0.36, sat=1.08, contrast=0.06, lift=(0.0, 0.004, 0.014),
    bloom=0.44, bloom_threshold=0.86, bloom_size=0.6,
    haze=dict(color="#2c5c84", start=22.0, scale=66.0, max=0.84), dof=_DOF,
    sun=dict(energy=1.9, elev=50.0, az=30.0, color="#cfe0ff", angle=3.0),
    ambient=dict(color="#5a80b4", strength=0.74), jungle="night", night=True, no_stars=True,
    sky=[(-0.2, "#2c5c84"), (0.0, "#2c5c84"), (0.12, "#214a7a"), (0.4, "#152f62"), (1.0, "#0b1a44")],
    clouds=[(0.5, "#1c3c6e"), (0.75, "#28508a")])
S.LOOKS["mu_fall_day"] = dict(
    exposure=0.06, sat=1.1, contrast=0.05, lift=(0.0, 0.0, 0.0),
    bloom=0.28, bloom_threshold=0.93, bloom_size=0.55,
    haze=dict(color="#d6eef0", start=42.0, scale=120.0, max=0.72), dof=_DOF,
    sun=dict(energy=2.8, elev=52.0, az=36.0, color="#fff2d4", angle=2.0),
    ambient=dict(color="#b0d0e4", strength=0.72),
    sky=[(0.0, "#def4f4"), (0.1, "#b4e2f6"), (0.35, "#66b8f0"), (0.9, "#348ce2")],
    clouds=[(0.5, "#dcecf4"), (0.75, "#ffffff")])
S.LOOKS["mu_cave_dusk"] = dict(
    exposure=0.24, sat=1.08, contrast=0.06, lift=(0.006, 0.0, 0.01),
    bloom=0.4, bloom_threshold=0.88, bloom_size=0.62,
    haze=dict(color="#e8a0b4", start=70.0, scale=420.0, max=0.62), dof=_DOF,
    sun=dict(energy=1.7, elev=17.0, az=166.0, color="#ffb49a", angle=3.0),
    ambient=dict(color="#a690c8", strength=0.62), cave="dusk",
    sky=[(0.0, "#ffc09c"), (0.06, "#f79aa6"), (0.18, "#c676bc"), (0.42, "#7c58b4"), (1.0, "#3c3480")],
    clouds=[(0.5, "#b06cb0"), (0.75, "#ffb8b0")])
S.LOOKS["mu_cave_storm"] = dict(
    exposure=0.24, sat=1.05, contrast=0.07, lift=(0.0, 0.003, 0.01),
    bloom=0.3, bloom_threshold=0.9, bloom_size=0.6,
    haze=dict(color="#4c6478", start=70.0, scale=260.0, max=0.8), dof=_DOF,
    sun=dict(energy=0.5, elev=26.0, az=170.0, color="#a8c4e0", angle=5.0),
    ambient=dict(color="#7488a8", strength=0.66), cave="storm",
    sky=[(0.0, "#5c7488"), (0.08, "#4a6076"), (0.3, "#34465c"), (1.0, "#1e2a3e")],
    clouds=[(0.5, "#2a3a4e"), (0.75, "#5a6c80")])


# ------------------------------------------------------------------ 재질
def ramp01(n, v, a, b):
    r = n.nt.nodes.new("ShaderNodeMapRange")
    r.interpolation_type = "SMOOTHSTEP"
    r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = a, b
    n.nt.links.new(v, r.inputs["Value"])
    return r.outputs["Result"]


def noise01(n, scale, vec=None, detail=1.0):
    nz = n.nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value, nz.inputs["Detail"].default_value = scale, detail
    n.nt.links.new(vec or n.pos, nz.inputs["Vector"])
    return nz.outputs["Fac"]


def cached(name, make):
    m = bpy.data.materials.get(name)
    return m if m is not None else make(name)


LEAF = (("#2f8a45", "#5cba50"), ("#3f9c48", "#86cc54"), ("#22774a", "#46a862"), ("#5aa83e", "#a6d856"))


def leaf_mat(i):
    """잎: 큰 얼룩으로만 색이 달라짐 (작은 무늬 없음)."""
    def make(name):
        n = Nodes(name, 0.62, 0.22)
        return n.done(n.blotch(LEAF[i][0], LEAF[i][1], 0.33))
    return cached("mu_leaf%d" % i, make)


def rib_mat():
    return M("mu_leaf_rib", "#b4dc74", 0.6)


def core_mat(i=0):
    return M("mu_leaf_core%d" % i, ("#1f6b3c", "#2a7a40")[i], 0.9, spec=0.05)


def bark_mat():
    def make(name):
        n = Nodes(name, 0.9, 0.1)
        return n.done(n.mix(ramp01(n, n.z, 6.0, -0.5), n.blotch("#8a6448", "#a27a56", 0.3), "#6a7a44"))      # 밑동엔 이끼빛
    return cached("mu_bark", make)


def strata_mat(name, cols, period, rough=0.9, moss=None, warp=2.6):
    """바위: 넓고 부드러운 가로 결 (폭 period, 큰 굽이)."""
    def make(nm):
        n = Nodes(nm, rough, 0.15)
        w = n.math("MULTIPLY", noise01(n, 0.09), warp * period)
        s = n.math("SINE", n.math("MULTIPLY", n.math("ADD", n.z, w), 2 * math.pi / period))
        col = n.mix(ramp01(n, s, -0.7, 0.7), cols[0], cols[1])
        col = n.mix(ramp01(n, noise01(n, 0.13), 0.5, 0.68), col, cols[2])
        if moss:
            geo = n.nt.nodes.new("ShaderNodeNewGeometry")
            sp = n.nt.nodes.new("ShaderNodeSeparateXYZ")
            n.nt.links.new(geo.outputs["Normal"], sp.inputs[0])
            col = n.mix(ramp01(n, sp.outputs["Z"], 0.35, 0.65), col, moss)                 # 위를 보는 면은 이끼
        return n.done(col)
    return cached(name, make)


# ------------------------------------------------------------------ 식물 (메시 하나를 여러 번 놓음)
class Geo:
    def __init__(self):
        self.v, self.f, self.mi, self.mats = [], [], [], []

    def add(self, vs, fs, m):
        if m not in self.mats:
            self.mats.append(m)
        o, k = len(self.v), self.mats.index(m)
        self.v += vs
        self.f += [tuple(o + i for i in f) for f in fs]
        self.mi += [k] * len(fs)

    def mesh(self, name):
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.v, [], self.f)
        for m in self.mats:
            me.materials.append(m)
        me.polygons.foreach_set("material_index", self.mi)
        me.polygons.foreach_set("use_smooth", [True] * len(self.f))
        me.update()
        return me


def put(me, x, y, z=0.0, yaw=0.0, s=1.0, shadow=True, sz=None):
    ob = S._link(bpy.data.objects.new(me.name, me))
    ob.location, ob.scale = (x, y, z), (s, s, sz or s)
    ob.rotation_euler = (0.0, 0.0, yaw)
    if not shadow:
        ob.visible_shadow = False
    return ob


def leaf(G, base, yaw, L, W, p0, p1, m, rib=None, fold=0.25, n=8, twist=0.0, lite=False):
    """넓은 잎 한 장. p0→p1: 뿌리와 끝의 기울기(도, 위가 +). 가운데 띠는 잎맥 (같은 면, 겹침 없음)."""
    cols = (-1.0, 0.0, 1.0) if lite else (-1.0, -0.55, -0.1, 0.1, 0.55, 1.0)          # lite: 수풀용 가벼운 잎 (잎맥 띠 없음)
    r, z = 0.0, 0.0
    ca, sa = math.cos(yaw), math.sin(yaw)
    vs = []
    for i in range(n + 1):
        t = i / n
        p = math.radians(p0 + (p1 - p0) * t)
        if i:
            r += L / n * math.cos(p)
            z += L / n * math.sin(p)
        w = W * (0.05 + math.sin(math.pi * min(1.0, 0.04 + 0.96 * t) ** 0.8) ** 0.85 * 0.95) if t < 1 else W * 0.03
        for c in cols:
            up = abs(c) * w * fold
            side = c * w
            rr = r - up * math.sin(p)
            zz = z + up * math.cos(p) + twist * side
            vs.append((base[0] + rr * ca - side * sa, base[1] + rr * sa + side * ca, base[2] + zz))
    k = len(cols)
    q = lambda i, j: (i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j)                       # noqa: E731
    if lite:
        G.add(vs, [q(i, j) for i in range(n) for j in (0, 1)], m)
        return
    v2 = [vs[a] for i in range(n) for j in (2,) for a in q(i, j)]
    G.add(vs, [q(i, j) for i in range(n) for j in (0, 1, 3, 4)], m)
    G.add(v2, [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(n)], rib or m)


def tube(G, pts, rad, m, sides=10):
    """점들을 잇는 굵은 관. rad: 숫자 또는 t(0..1)의 함수."""
    from mathutils import Vector
    P = [Vector(p) for p in pts]
    vs, n = [], len(P)
    ref = Vector((0.31, 0.87, 0.38)).normalized()
    for i, p in enumerate(P):
        d = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized()
        u = d.cross(ref).normalized()
        v = d.cross(u)
        r = rad(i / (n - 1)) if callable(rad) else rad
        vs += [tuple(p + (u * math.cos(2 * math.pi * k / sides) + v * math.sin(2 * math.pi * k / sides)) * r) for k in range(sides)]
    fs = [(i * sides + k, i * sides + (k + 1) % sides, (i + 1) * sides + (k + 1) % sides, (i + 1) * sides + k) for i in range(n - 1) for k in range(sides)]
    fs += [tuple(reversed(range(sides))), tuple((n - 1) * sides + k for k in range(sides))]
    G.add(vs, fs, m)


def orb(G, c, rx, ry, rz, m, seg=18, rings=10):
    vs = [(c[0], c[1], c[2] + rz)]
    for i in range(1, rings):
        a = math.pi * i / rings
        vs += [(c[0] + rx * math.sin(a) * math.cos(2 * math.pi * k / seg), c[1] + ry * math.sin(a) * math.sin(2 * math.pi * k / seg), c[2] + rz * math.cos(a)) for k in range(seg)]
    vs.append((c[0], c[1], c[2] - rz))
    e = len(vs) - 1
    fs = [(0, 1 + k, 1 + (k + 1) % seg) for k in range(seg)]
    for i in range(rings - 2):
        a, b = 1 + i * seg, 1 + (i + 1) * seg
        fs += [(a + k, b + k, b + (k + 1) % seg, a + (k + 1) % seg) for k in range(seg)]
    a = 1 + (rings - 2) * seg
    fs += [(a + k, e, a + (k + 1) % seg) for k in range(seg)]
    G.add(vs, fs, m)


def taro(name, rng, i, n=9, L=3.0, W=0.85, flower=None):
    """바닥에서 솟는 넓은 잎 무더기 (높이 약 L*0.75)."""
    G = Geo()
    a0 = rng.uniform(0, 6.28)
    for k in range(n):
        inner = k >= n * 0.62
        a = a0 + k * 2.399
        l = L * rng.uniform(0.82, 1.08) * (0.9 if inner else 1.0)
        leaf(G, (0.12 * math.cos(a), 0.12 * math.sin(a), -0.15), a, l, W * rng.uniform(0.85, 1.1), rng.uniform(78, 88) if inner else rng.uniform(56, 68),
             rng.uniform(10, 30) if inner else rng.uniform(-52, -34), leaf_mat(i if k % 3 else (i + 1) % 4), rib_mat())
    if flower:
        pm, cm = M("mu_petal_" + flower[1:], flower, 0.6), M("mu_flower_c", "#ffd95a", 0.6)
        for k in range(2):
            a = a0 + 1.0 + k * 2.6
            c = (0.75 * math.cos(a), 0.75 * math.sin(a), L * (0.74 + 0.12 * k))
            tube(G, [(0.1 * math.cos(a), 0.1 * math.sin(a), 0.0), (0.4 * math.cos(a), 0.4 * math.sin(a), c[2] * 0.55), c], 0.09, leaf_mat(0), 8)
            for j in range(6):
                leaf(G, c, a + j * math.pi / 3, 0.85, 0.36, 42, -12, pm, n=5, fold=0.2)
            orb(G, (c[0], c[1], c[2] + 0.12), 0.22, 0.22, 0.2, cm, 12, 7)
    return G.mesh(name)


def banana(name, rng, i, h=4.6, n=9, L=5.0, W=0.95):
    """굵은 줄기 위로 크게 휘는 잎."""
    G = Geo()
    lx = rng.uniform(-0.4, 0.4)
    tube(G, [(lx * (t / 5) ** 2, 0.0, -0.3 + (h + 0.3) * t / 5) for t in range(6)], lambda t: 0.46 - 0.2 * t, M("mu_stem", "#8fae52", 0.7), 14)
    a0 = rng.uniform(0, 6.28)
    for k in range(n):
        a = a0 + k * 2.399
        up = k / (n - 1)
        leaf(G, (lx + 0.08 * math.cos(a), 0.08 * math.sin(a), h - 0.25 + 0.2 * up), a, L * rng.uniform(0.85, 1.05), W * rng.uniform(0.9, 1.1),
             40 + 42 * up, -62 + 52 * up, leaf_mat((i + k % 2) % 4), rib_mat(), n=10)
    return G.mesh(name)


def clump(name, rng, i, n=96, L=0.62, flat=0.8):
    """잎이 겉을 덮은 둥근 수풀 (반지름 약 1.2, 놓을 때 키움)."""
    G = Geo()
    orb(G, (0, 0, 0), 0.9, 0.9, 0.9 * flat, core_mat(i % 2), 20, 12)
    for k in range(n):
        z = 1 - 1.94 * (k + 0.5) / n                       # 위에서 밑면까지 고르게 (아래에서 봐도 잎)
        a = k * 2.39996 + rng.uniform(-0.15, 0.15)
        r = math.sqrt(max(0.0, 1 - z * z))
        el = math.degrees(math.asin(z))
        leaf(G, (0.78 * r * math.cos(a), 0.78 * r * math.sin(a), 0.78 * z * flat), a + rng.uniform(-0.3, 0.3), L * rng.uniform(0.85, 1.15), L * 0.36,
             max(-32, min(82, el * 0.55 + 28)), max(-68, el * 0.4 - 48), leaf_mat((i + (1 if k % 4 == 0 else 0)) % 4), n=4, fold=0.18, lite=True)
    return G.mesh(name)


def trunk(name, rng, h=26.0, r=0.95, vine=True):
    """굵은 나무: 밑동 뿌리가 벌어지고 살짝 휨. 덩굴이 감김."""
    G = Geo()
    ph, lx, ly = rng.uniform(0, 6.28), rng.uniform(-1.2, 1.2), rng.uniform(-1.2, 1.2)
    seg, zs = 40, [-0.4, 0.0, 0.35, 0.8, 1.4, 2.2, 3.4, 5.0, 8.0, 12.0, 17.0, 22.0, h]
    cen = lambda z: (lx * (max(0.0, z) / h) ** 1.6, ly * (max(0.0, z) / h) ** 1.6)                          # noqa: E731
    rad = lambda z: r * (1 - 0.42 * max(0.0, z) / h)                                                      # noqa: E731
    vs = []
    for z in zs:
        e = math.exp(-max(0.0, z) / 1.5)
        cx, cy = cen(z)
        for k in range(seg):
            a = 2 * math.pi * k / seg
            rr = rad(z) * (1 + 0.35 * e + 1.15 * e * max(0.0, math.cos(2.5 * a + ph) ** 2 - 0.25) + 0.04 * math.sin(3 * a + z * 0.3))
            vs.append((cx + rr * math.cos(a), cy + rr * math.sin(a), z))
    fs = [(i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k) for i in range(len(zs) - 1) for k in range(seg)]
    G.add(vs, fs + [tuple((len(zs) - 1) * seg + k for k in range(seg))], bark_mat())
    if vine:
        pts, a0 = [], rng.uniform(0, 6.28)
        for k in range(60):
            z = 0.6 + (h - 6) * k / 59
            a = a0 + z * 0.42
            e = math.exp(-z / 1.5)
            rr = rad(z) * (1.03 + 0.35 * e + 1.15 * e * max(0.0, math.cos(2.5 * a + ph) ** 2 - 0.25))
            cx, cy = cen(z)
            pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a), z))
        tube(G, pts, 0.17, M("mu_vine", "#5f9a40", 0.8), 8)
        for k in range(3, 58, 4):
            p = pts[k]
            cx, cy = cen(p[2])
            leaf(G, p, math.atan2(p[1] - cy, p[0] - cx) + rng.uniform(-0.4, 0.4), 1.15, 0.42, 30, -65, leaf_mat(3), rib_mat(), n=5)
    return G.mesh(name)


def vine_swag(name, rng, a, b, sag, r=0.15, step=3, L=1.0, wig=0.0):
    """두 점 사이에 늘어진 굵은 덩굴 + 넓은 잎."""
    G = Geo()
    n = 26
    w0 = rng.uniform(0, 6.28)
    pts = [tuple(a[i] + (b[i] - a[i]) * t / n - (sag * 4 * (t / n) * (1 - t / n) if i == 2 else 0.0) + (wig * math.sin(w0 + t * 0.42) * t / n if i == 0 else 0.0)
                 for i in range(3)) for t in range(n + 1)]
    tube(G, pts, (lambda t: r * (1 - 0.55 * t)) if wig else r, M("mu_vine", "#5f9a40", 0.8), 8)
    for k in range(2, n - 1, step):
        leaf(G, pts[k], rng.uniform(0, 6.28), L * rng.uniform(0.85, 1.15), L * 0.38, 5, -80, leaf_mat(k % 4), rib_mat(), n=5)
    return G.mesh(name)


def flora(rng):
    """정글·폭포가 함께 쓰는 식물 메시 묶음."""
    return dict(
        taro=[taro("mu_taro%d" % i, rng, i, n=9 + i % 2, L=2.9 + 0.25 * i) for i in range(4)],
        flower=[taro("mu_flower%d" % i, rng, i, n=8, L=2.7, flower=c) for i, c in enumerate(("#ff6b5a", "#ff9a3c", "#f56fa8"))],
        banana=[banana("mu_banana%d" % i, rng, i, h=3.6 + 1.1 * i) for i in range(3)],
        clump=[clump("mu_clump%d" % i, rng, i) for i in range(4)],
        far=[clump("mu_clumpf%d" % i, rng, i, n=62, L=0.8) for i in range(3)],
        tree=[trunk("mu_tree%d" % i, rng, r=0.9 + 0.16 * i, vine=i != 1) for i in range(3)])


def bush(F, x, y, s, rng, z=0.0, kind="clump", shadow=True):
    """수풀 덩어리 2~3개가 붙은 떨기."""
    out = []
    for k in range(3):
        a = rng.uniform(0, 6.28)
        d = 0.0 if k == 0 else s * 0.85
        q = s * (1.0 if k == 0 else rng.uniform(0.62, 0.8))
        out.append(put(F[kind][rng.randrange(len(F[kind]))], x + d * math.cos(a), y + d * math.sin(a), z + q * 0.5, rng.uniform(0, 6.28), q, shadow))
    return out


def canopy(F, x, y, z, s, rng, n=5, kind="clump"):
    """나무 꼭대기 잎 지붕 (그림자 없음: 길과 인물이 어두워지지 않게)."""
    out = [put(F[kind][rng.randrange(len(F[kind]))], x, y, z + s * 0.3, rng.uniform(0, 6.28), s * 1.1, False)]
    for k in range(n):
        a = 2 * math.pi * k / n + rng.uniform(-0.3, 0.3)
        q = s * rng.uniform(0.75, 0.95)
        out.append(put(F[kind][rng.randrange(len(F[kind]))], x + math.cos(a) * s * 1.1, y + math.sin(a) * s * 1.1, z + rng.uniform(-0.35, 0.15) * s, rng.uniform(0, 6.28), q, False))
    return out


# ------------------------------------------------------------------ 물
def foam_balls(pts, rng, name="mu_foam", col="#ffffff"):
    """둥근 물거품 덩어리: 48프레임 반복으로 부풀었다 가라앉음."""
    m = M(name, col, 0.8, spec=0.1)
    G = Geo()
    orb(G, (0, 0, 0), 1, 1, 1, m, 22, 12)
    me = G.mesh(name)
    for k, (x, y, z, r) in enumerate(pts):
        ob = put(me, x, y, z, 0, r, shadow=False)
        ph = rng.uniform(0, 6.28)
        for i in range(3):
            drive(ob, "scale", "%.3f*(1+0.13*sin(frame*2*pi*2/48+%.3f))" % (r * (0.72 if i == 2 else 1.0), ph), i)
        drive(ob, "location", "%.3f+%.3f*sin(frame*2*pi*2/48+%.3f)" % (z, r * 0.14, ph + 0.9), 2)


def open_sea(name, z0, ys, cols, amp, crest_at):
    """멀리 내려다보는 바다 한 장: 물결 48프레임 반복 (모양 키 cos/sin 두 벌)."""
    xs = steps((-1600, -400, 200), (-400, -150, 25), (-150, 150, 3.0), (150, 400, 25), (400, 1600, 200))
    n = Nodes(name, 0.75, 0.1)
    col = n.mix(ramp01(n, n.y, -320.0, -40.0), cols[0], cols[1])
    cr = n.math("MULTIPLY", ramp01(n, n.z, z0 + crest_at, z0 + crest_at + amp * 0.3), ramp01(n, n.y, -170.0, -110.0))
    col = n.mix(cr, col, cols[2])
    ob = grid_mesh(name, xs, ys, lambda x, y: z0, n.done(col))
    env = lambda x, y: (1 - smooth01((-y - 130.0) / 90.0)) * (1 - smooth01((abs(x) - 100.0) / 48.0))              # noqa: E731
    main = lambda x, y: 2 * math.pi * y / 21.0 + 1.3 * math.sin(x * 0.045 + 0.4) + 0.5 * math.sin(x * 0.1 + 2)  # noqa: E731
    big = lambda x, y: amp * (0.62 + 0.3 * math.sin(x * 0.11 + y * 0.06) + 0.15 * math.sin(x * 0.2 - y * 0.1))  # noqa: E731
    waves = ((1, big, main), (2, lambda x, y: 0.26 * big(x, y), lambda x, y: 2 * main(x, y)), (1, lambda x, y: 0.2 * amp, lambda x, y: 0.2 * y + 0.24 * x))
    ob.shape_key_add(name="Basis")
    base = [tuple(v.co) for v in ob.data.vertices]
    for i, (h, a, ph) in enumerate(waves):
        for fn in ("cos", "sin"):
            sk = ob.shape_key_add(name="%s%d" % (fn, i))
            sk.slider_min = -1.0
            g, co = getattr(math, fn), []
            for (x, y, z) in base:
                e = env(x, y)
                co += [x, y, z + (e * a(x, y) * g(ph(x, y)) if e > 0 else 0.0)]
            sk.data.foreach_set("co", co)
            drive(sk, "value", "%s(frame*2*pi*%d/48)" % (fn, h))
    return ob

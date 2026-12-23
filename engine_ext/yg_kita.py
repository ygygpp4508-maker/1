# -*- coding: utf-8 -*-
"""29편 "으르렁산의 전설의 열매" 세트A 공용 부품 + 룩 (engine_ext, 2026-12). 전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음).

완전 오리지널. 실제 만화·게임의 장소·괴물·식재료를 따르지 않음. 글씨·로고 없음. 24편 엔진(mu_kita, mu_kitb, mu_kitc, dr_kitb) 위에 얹음.
render/ 에 복사해서 setlib/yg_broth.py, yg_pepper.py 가 import 한다. import 되면 LOOKS 에 룩을 등록한다.

룩: yg_broth_day(맑고 신비로운 아침) yg_broth_sun(노을) yg_pepper_hot(고추 화산)
반투명 재질·가는 선·작은 점 없음. 흐르는 국물·용암은 재질 안의 색만 움직임 (48프레임 반복).
"""
import math

import bpy
from mathutils import Vector

import dr_kitb as D
import mu_kita as MU
import mu_kitb as U
import mu_kitc as K
import sets as S

M, glow, ball, cyl, loft, rbox, oval, Batch, SB, Nodes = K.M, K.glow, K.ball, K.cyl, K.loft, K.rbox, K.oval, K.Batch, K.SB, K.Nodes
Shape, ss, drive, grid_mesh, steps, front_fill, cached = D._Door, D.smooth01, D.drive, D.grid_mesh, D.steps, K.front_fill, K.cached
ramp01, sky_glow, no_haze = MU.ramp01, MU.sky_glow, MU.no_haze
_DOF = ((18.0, 0.0), (10.0, 2.5), (5.5, 5.0))

S.LOOKS["yg_broth_day"] = dict(
    exposure=0.04, sat=1.08, contrast=0.05, lift=(0.004, 0.002, 0.0),
    bloom=0.28, bloom_threshold=0.93, bloom_size=0.55,
    haze=dict(color="#f2ecd2", start=48.0, scale=190.0, max=0.72), dof=_DOF,
    sun=dict(energy=2.8, elev=46.0, az=36.0, color="#fff0d0", angle=2.0),
    ambient=dict(color="#c2d2ec", strength=0.74), broth="day",
    sky=[(0.0, "#fdf4d8"), (0.08, "#d4eee8"), (0.3, "#86cdec"), (0.8, "#4c9ce0")],
    clouds=[(0.6, "#f2f2ea"), (0.85, "#ffffff")])
S.LOOKS["yg_broth_sun"] = dict(
    exposure=0.12, sat=1.08, contrast=0.05, lift=(0.008, 0.002, 0.002),
    bloom=0.4, bloom_threshold=0.88, bloom_size=0.6,
    haze=dict(color="#ffc898", start=48.0, scale=190.0, max=0.70), dof=_DOF,
    sun=dict(energy=2.5, elev=30.0, az=50.0, color="#ffd49c", angle=2.5),
    ambient=dict(color="#c8b0d0", strength=0.78), broth="sun",
    sky=[(0.0, "#ffe49a"), (0.07, "#ffc27e"), (0.2, "#fa9a8c"), (0.45, "#cc7cac"), (1.0, "#745cac")],
    clouds=[(0.6, "#f6a698"), (0.85, "#ffe0b0")])
S.LOOKS["yg_pepper_hot"] = dict(
    exposure=0.12, sat=1.08, contrast=0.06, lift=(0.010, 0.002, 0.0),
    bloom=0.42, bloom_threshold=0.86, bloom_size=0.6,
    haze=dict(color="#ff9a5c", start=50.0, scale=200.0, max=0.66), dof=_DOF,
    sun=dict(energy=2.6, elev=40.0, az=38.0, color="#ffe0b8", angle=2.5),
    ambient=dict(color="#d0a0a4", strength=0.78), no_stars=True,
    sky=[(0.0, "#ffd070"), (0.08, "#ffa850"), (0.24, "#ee7448"), (0.5, "#b04c5c"), (1.0, "#5c3460")],
    clouds=[(0.6, "#c86458"), (0.85, "#f8a070")])


def P(name, color, rough=0.85, spec=0.12):
    return M(name, color, rough, spec=spec)


# ------------------------------------------------------------------ 복사본 (같은 모양을 여러 곳에)
class Stamp:
    """SB 하나를 원점에 만들어 두고 place() 로 복사해서 놓는다 (메시 공유). 원본은 지움."""

    def __init__(self, name, fn):
        B = SB(name)
        fn(B)
        self.obs, self.name, self.n = B.build(), name, 0

    def place(self, x, y, z, s=1.0, yaw=0.0, sway=None):
        root = S._link(bpy.data.objects.new("%s_%d" % (self.name, self.n), None))
        self.n += 1
        root.location, root.scale, root.rotation_euler = (x, y, z), (s, s, s), (0, 0, yaw)
        for o in self.obs:
            c = S._link(o.copy())
            c.parent = root
        if sway:                                                           # (각도, 위상): 48프레임 반복으로 살랑
            drive(root, "rotation_euler", "%.4f*sin(frame*2*pi/48+%.3f)" % (math.radians(sway[0]), sway[1]), 1)
            drive(root, "rotation_euler", "%.4f*sin(frame*2*pi/48+%.3f)" % (math.radians(sway[0] * 0.5), sway[1] + 1.2), 0)
        return root

    def close(self):
        for o in self.obs:
            bpy.data.objects.remove(o, do_unlink=True)


# ------------------------------------------------------------------ 풀·꽃
GRASS = ("#86b84e", "#9cc85c", "#74aa48")


def blade(B, x, y, a, L, w, lean, m):
    """굵은 풀잎 하나: 끝이 휘어 넘어가는 도톰한 잎."""
    out, side = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
    rings = []
    for t, q in ((0.0, 0.85), (0.3, 1.0), (0.6, 0.82), (0.85, 0.45), (1.0, 0.10)):
        c = Vector((x, y, -0.08)) + out * (lean * L * t * t) + Vector((0, 0, L * (t - 0.18 * lean * t * t)))
        rings.append([tuple(c + side * (math.cos(p) * w * q) + out * (math.sin(p) * w * 0.5 * q)) for p in (2 * math.pi * j / 10 for j in range(10))])
    loft(B, rings, m)


def tuft(B, x, y, s, rng, m, n=7):
    for k in range(n):
        a = 2 * math.pi * k / n + rng.uniform(-0.3, 0.3)
        blade(B, x + 0.16 * s * math.cos(a), y + 0.16 * s * math.sin(a), a, s * rng.uniform(0.7, 1.1), 0.12 * s, rng.uniform(0.35, 0.75), m)


# ------------------------------------------------------------------ 나무
def broccoli(seed, cols=("#4f9e46", "#5eae50", "#458f40")):
    """브로콜리 나무 (높이 약 11): 연둣빛 굵은 줄기가 갈라지고, 위는 몽글몽글한 송이."""
    import random

    def fn(B):
        rng = random.Random(seed)
        st = P("yg_stalk", "#b9d684", 0.8)
        cyl(B, (0, 0, -0.5), (0.03, 0.02, 1.0), 1.15, 4.9, st, sides=20, r1=0.85)
        ball(B, (0.13, 0.08, 4.3), 0.95, 0.95, 0.9, st, 20, 11)
        a0, cl = rng.uniform(0, 6.28), [(0.1, 0.0, 9.0, 2.5)]
        for k in range(5):
            a = a0 + 2 * math.pi * k / 5
            d = Vector((math.cos(a) * 0.8, math.sin(a) * 0.8, 1.0)).normalized()
            cyl(B, (0.12, 0.08, 4.0), tuple(d), 0.55, 3.6, st, sides=14, r1=0.42)
            cl.append((2.6 * math.cos(a), 2.5 * math.sin(a), 7.4 + rng.uniform(-0.3, 0.5), rng.uniform(1.8, 2.15)))
        ms = [P("yg_floret%d" % i, c, 0.95, 0.04) for i, c in enumerate(cols)]
        cs = [Vector(c[:3]) for c in cl]
        for i, (x, y, z, r) in enumerate(cl):
            ball(B, (x, y, z), r, r, r * 0.82, ms[2], 24, 13)
            for j in range(30):
                zz = 1 - 1.55 * (j + 0.5) / 30
                a = j * 2.39996 + i
                q = math.sqrt(max(0.0, 1 - zz * zz))
                p = cs[i] + Vector((math.cos(a) * q, math.sin(a) * q, zz * 0.82)) * (r * 0.88)
                if any(k != i and (p - cs[k]).length < cl[k][3] * 0.8 for k in range(len(cl))):
                    continue
                e = r * rng.uniform(0.24, 0.32)
                ball(B, tuple(p), e, e, e * 0.92, ms[(i + j) % 2], 14, 8)
    return fn


# ------------------------------------------------------------------ 빵
def toast_mat(name="yg_crumb"):
    """식빵 속살: 크림색에 노릇하게 구워진 큰 얼룩."""
    def mk(nm):
        n = Nodes(nm, 0.95, 0.05)
        return n.done(n.mix(0.55, n.blotch("#fbe6b4", "#f0c67c", 0.13), n.blotch("#fbe9c0", "#f4d294", 0.3)))
    return cached(name, mk)


def crust_mat(name="yg_crust", c1="#c98540", c2="#b06c30"):
    def mk(nm):
        n = Nodes(nm, 0.7, 0.22)
        return n.done(n.blotch(c1, c2, 0.16))
    return cached(name, mk)


def bread_outline(w, h, k=0.0):
    """식빵 모양 외곽 (바닥 가운데 원점): 네모난 몸 + 위쪽만 살짝 부푼 어깨. k 만큼 안으로 줄임."""
    hw, r, lob = w / 2 - k, 0.07 * w, 0.20 * w
    s, cz = 0.045 * w, h - k - lob * 0.95                                     # 허리는 어깨보다 살짝 안쪽
    right = [(hw - s - r + r * math.sin(a), k + r - r * math.cos(a)) for a in (math.pi / 2 * i / 5 for i in range(6))]
    right += [(hw - s, cz - lob * 1.15), (hw - s * 0.75, cz - lob * 0.85)]
    right += [(hw - lob + lob * math.cos(a), cz + lob * 0.80 * math.sin(a)) for a in (-0.55 + (math.pi / 2 + 0.55) * i / 11 for i in range(12))]
    e = hw - lob
    right += [(e * q, cz + lob * 0.80 + 0.15 * lob * (1 - q * q)) for q in (0.75, 0.5, 0.25, 0.0)]
    return right + [(-x, z) for x, z in reversed(right[:-1])]


def toast(name, x, y, z, w, h, d, yaw=0.0, lean=0.0, tone=0):
    """서 있는 거대한 식빵 (앞면 y 쪽). 껍질 + 앞뒤로 도톰하게 나온 속살."""
    sh = Shape()
    cr = crust_mat() if tone == 0 else crust_mat("yg_crust2", "#d99a50", "#c07c3a")
    sh.prism(bread_outline(w, h), -d / 2, d / 2, cr, bevel=0.35)
    sh.prism(bread_outline(w, h, 0.065 * w), -d / 2 - 0.3, d / 2 + 0.3, toast_mat(), bevel=0.22)
    ob = S._link(bpy.data.objects.new(name, sh.done(name)))
    ob.location, ob.rotation_euler = (x, y, z), (math.radians(lean), 0.0, math.radians(yaw))
    for p in ob.data.polygons:                                               # 옆 껍질을 매끈하게, 앞뒤 모서리는 또렷하게
        p.use_smooth = True
    ob.modifiers.new("es", "EDGE_SPLIT").split_angle = math.radians(38)
    return ob


def baguette(B, p, d, L, r, cr=None):
    """바게트 바위: 통통한 막대에 굵은 칼집 (칼집은 연한 색 도톰한 타원)."""
    d = Vector(d).normalized()
    u = d.cross(Vector((0, 1, 0))).normalized()
    v = u.cross(d)                                                          # 앞(+y) 쪽
    if v.y < 0:
        v = -v
    p, cr = Vector(p), cr or crust_mat("yg_crust2", "#d99a50", "#c07c3a")
    prof = [(0.0, 0.05), (0.015, 0.42), (0.05, 0.72), (0.12, 0.92), (0.3, 1.0), (0.5, 1.02), (0.7, 1.0), (0.88, 0.92), (0.95, 0.72), (0.985, 0.42), (1.0, 0.05)]
    loft(B, [[tuple(p + d * (L * t) + (u * math.cos(a) + v * math.sin(a)) * (r * q)) for a in (2 * math.pi * j / 28 for j in range(28))] for t, q in prof], cr)
    n = max(3, int(L / (r * 1.5)))
    for k in range(n):                                                       # 칼집
        c = p + d * (L * (0.13 + 0.74 * (k + 0.5) / n))
        s = (u * 0.86 + d * 0.5).normalized()
        rings = []
        for t in (-1.0, -0.8, -0.45, 0.0, 0.45, 0.8, 1.0):
            a = t * 0.62
            o = c + d * (t * 0.42 * r) + (u * math.sin(a) + v * math.cos(a)) * r
            nn = (u * math.sin(a) + v * math.cos(a))
            w = 0.30 * r * math.sqrt(max(0.004, 1 - t * t))
            rings.append([tuple(o + d * (math.cos(b) * w) + nn * (math.sin(b) * w * 0.30)) for b in (2 * math.pi * j / 14 for j in range(14))])
        loft(B, rings, P("yg_score", "#f6dba0", 0.9))


def bun(B, x, y, z, r, m=None):
    """둥근 빵 바위."""
    m = m or crust_mat()
    prof = [(0.0, 0.62), (0.05, 0.86), (0.2, 1.0), (0.42, 0.97), (0.66, 0.82), (0.84, 0.57), (0.95, 0.31), (1.0, 0.04)]
    loft(B, [oval(x, y, z - 0.25 * r + 1.35 * r * t, r * q, r * 0.94 * q, 32) for t, q in prof], m)


# ------------------------------------------------------------------ 흐르는 것 (48프레임 반복)
def frame01(n):
    t = n.nt.nodes.new("ShaderNodeValue")
    drive(t.outputs[0], "default_value", "frame/48")
    return t.outputs[0]


def pour_mat(name, cols, foot, foam):
    """떨어지는 국물: 길쭉한 결이 아래로. foot = 거품으로 하얘지는 (위 z, 아래 z)."""
    def mk(nm):
        n = Nodes(nm, 0.42, 0.35)
        ph = n.math("MULTIPLY", n.math("ADD", n.math("DIVIDE", n.z, 13.0), n.math("MULTIPLY", frame01(n), 2.0)), 2 * math.pi)
        cv = n.nt.nodes.new("ShaderNodeCombineXYZ")                          # 높이를 원 둘레로 감은 노이즈: 이음매 없음
        for i, q in enumerate((n.math("MULTIPLY", n.x, 1.35), n.math("MULTIPLY", n.math("COSINE", ph), 0.42), n.math("MULTIPLY", n.math("SINE", ph), 0.42))):
            n.nt.links.new(q, cv.inputs[i])
        s = U.noise01(n, 1.0, cv.outputs[0], 0.6)
        col = n.mix(ramp01(n, s, 0.32, 0.52), cols[0], cols[1])
        col = n.mix(ramp01(n, s, 0.5, 0.66), col, cols[2])
        return n.done(n.mix(ramp01(n, n.z, *foot), col, foam))
    return cached(name, mk)


def pour(name, strands, path, m, seg=20):
    """굵은 가닥 여럿으로 된 폭포. strands (x, 폭, 앞뒤 dy, 위아래 dz), path [(y, z)]."""
    G = U.Geo()
    z1 = path[0][1]
    for k, (x, w, dy, dz) in enumerate(strands):
        rows = []
        for i, (y, z) in enumerate(path):
            a, b = path[max(0, i - 1)], path[min(len(path) - 1, i + 1)]
            L = math.hypot(b[0] - a[0], b[1] - a[1])
            ny, nz = -(b[1] - a[1]) / L, (b[0] - a[0]) / L
            ft = max(0.0, (z1 - 2 - z) / z1)
            ww, th = w * (1 + 0.28 * ft), 0.62 + 0.15 * ft
            xx = x * (1 + 0.1 * ft) + 0.1 * math.sin(z * 0.3 + k)
            for j in range(seg):
                t = 2 * math.pi * j / seg
                o = dy + th * math.sin(t)
                rows.append((xx + ww * math.cos(t), y + ny * o, z + dz + nz * o))
        G.add(rows, [(i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for i in range(len(path) - 1) for j in range(seg)], m)
    return U.put(G.mesh(name), 0, 0, shadow=False)


def bob(obs, dz, ph, turns=1, x=0.0):
    """물체들을 48프레임 반복으로 천천히 위아래로."""
    root = S._link(bpy.data.objects.new("yg_bob", None))
    for o in obs:
        o.parent = root
    drive(root, "location", "%.3f*sin(frame*2*pi*%d/48+%.3f)" % (dz, turns, ph), 2)
    if x:
        drive(root, "location", "%.3f*sin(frame*2*pi*%d/48+%.3f)" % (x, turns, ph + 1.4), 0)
    return root


# ------------------------------------------------------------------ 고추
def chili(B, p, L, r, yaw, m, cap, down=True, bend=0.25):
    """큰 고추: 꼭지 p 에서 아래(또는 위)로 휘어 뾰족해짐."""
    s = -1.0 if down else 1.0
    out = Vector((math.cos(yaw), math.sin(yaw), 0))
    side = Vector((-math.sin(yaw), math.cos(yaw), 0))
    p, rings = Vector(p), []
    for t, q in ((0.0, 0.45), (0.03, 0.82), (0.1, 1.0), (0.3, 0.98), (0.5, 0.82), (0.7, 0.58), (0.86, 0.33), (0.96, 0.14), (1.0, 0.03)):
        c = p + Vector((0, 0, s * L * t)) + out * (bend * L * t * t)
        rings.append([tuple(c + (out * math.cos(a) + side * math.sin(a)) * (r * q)) for a in (s * 2 * math.pi * j / 20 for j in range(20))])
    loft(B, rings, m)
    ball(B, tuple(p + Vector((0, 0, -s * 0.05))), r * 0.72, r * 0.72, r * 0.34, cap, 18, 10)
    cyl(B, tuple(p), (0.15, 0.0, -s), r * 0.2, r * 1.5, cap, sides=10)




def cloud_mat(name, top, low):
    """구름: 빛나는 재질, 아래를 보는 면만 부드럽게 어두운 색 (안개를 먹지 않음)."""
    old = bpy.data.materials.get(name)
    if old:
        return old
    m = sky_glow(name, top, 0.97)
    nt = m.node_tree
    g, sp, r, mx = (nt.nodes.new(k) for k in ("ShaderNodeNewGeometry", "ShaderNodeSeparateXYZ", "ShaderNodeMapRange", "ShaderNodeMix"))
    r.interpolation_type, mx.data_type = "SMOOTHSTEP", "RGBA"
    r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = -0.75, 0.55
    nt.links.new(g.outputs["Normal"], sp.inputs[0])
    nt.links.new(sp.outputs["Z"], r.inputs["Value"])
    nt.links.new(r.outputs["Result"], mx.inputs[0])
    mx.inputs[6].default_value, mx.inputs[7].default_value = S.hexcol(low), S.hexcol(top)
    em = next(n for n in nt.nodes if n.type in ("EMISSION", "BSDF_PRINCIPLED"))
    nt.links.new(mx.outputs[2], em.inputs["Color" if em.type == "EMISSION" else "Emission Color"])
    return m


def cloud(B, x, y, z, s, m, rng):
    """먼 하늘의 뭉게구름: 아래는 납작하고 위로 몽글몽글."""
    for u, v, q in ((0, 0.30, 1.0), (-1.05, 0.10, 0.74), (1.1, 0.12, 0.78), (-1.95, -0.08, 0.5), (2.0, -0.06, 0.52), (-0.5, 0.72, 0.68), (0.55, 0.62, 0.72)):
        q *= rng.uniform(0.92, 1.08)
        ball(B, (x + u * s, y + rng.uniform(-0.2, 0.2) * s, z + v * s), q * s, q * s * 0.7, q * s * 0.78, m, 32, 18)
    ball(B, (x, y, z - 0.18 * s), 2.3 * s, 0.8 * s, 0.34 * s, m, 36, 14)


def ridge(name, y, h0, amp, seed, m, x0=-700.0, x1=700.0, depth=70.0, back=1.0):
    """겹겹이 선 먼 산줄기 한 장 (부드러운 능선). back=-1 이면 반대쪽(+y) 배경."""
    f = lambda x: h0 + amp * (0.55 * math.sin(x * 0.0135 + seed) + 0.32 * math.sin(x * 0.031 + 2.1 * seed) + 0.13 * math.sin(x * 0.067 + 3.7 * seed))     # noqa: E731
    grid_mesh(name, steps((x0, x1, 7.0)), sorted(y + back * depth * t for t in (0.5, 0.36, 0.22, 0.1, 0.0, -0.12, -0.3, -0.5)),
              lambda x, yy: -16.0 + (f(x) + 16.0) * max(0.0, math.cos((yy - y) / depth * math.pi)) ** 0.9, m)

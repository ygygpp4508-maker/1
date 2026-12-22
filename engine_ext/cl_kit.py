# -*- coding: utf-8 -*-
"""22편 "스킬이 '청소'뿐인 헌터" 공용 부품 + 룩 (engine_ext, 2026-12). 전부 코드로 직접 모델링 (상업용 OK, 외부 에셋 없음).

완전 오리지널 도시·헌터 협회. 실제 게임·애니·웹툰·상표의 건물·로고·문양을 따르지 않음. 글씨 없음.
render/ 에 복사해서 setlib/cl_*.py 가 import 한다. import 되면 LOOKS 에 cl_ 룩을 등록한다 (tw_kit·hp_kit 부품 재사용).

룩
- cl_street_day    맑은 낮, 하늘 멀리 검은 문 (키 no_gate 로 끔)
- cl_street_night  먹물왕의 밤: 짙은 남보라 하늘, 달·별 없음, 가로등·창 빛 + 카메라 쪽 부드러운 빛으로 인물 밝게
- cl_street_stars  보스가 씻긴 뒤: 깨끗한 남색 하늘 가득 굵은 별, 은은한 푸른 빛
- cl_street_dawn   다음 날 아침 금빛
- cl_hall_day      헌터 협회 로비 낮
- cl_cave          검은 문 안쪽 동굴 (푸른 수정 빛, 인물 또렷)
- cl_toilet        협회 화장실 (밝고 깨끗)

반짝임 방지: 바닥 표시(횡단보도·타일)는 겹친 판이 아니라 바닥 재질 안에서 색만 바꿈. 붙는 부품은 0.04 이상 띄우거나 파묻음.
반투명 재질 없음 (유리·거울도 불투명 판).
"""
import math

import bpy

import sets as S
import hp_kit as H
import tw_kit as K
from sets import Batch  # noqa: F401

_DOF = ((18.0, 0.0), (10.0, 2.5), (5.5, 5.0))

S.LOOKS["cl_street_day"] = dict(
    exposure=0.1, sat=1.08, contrast=0.05, lift=(0.0, 0.0, 0.0),
    bloom=0.26, bloom_threshold=0.92, bloom_size=0.5,
    haze=dict(color="#cfe4f2", start=60.0, scale=170.0, max=0.72), dof=_DOF,
    sun=dict(energy=3.0, elev=48.0, az=36.0, color="#fff2dc", angle=2.0),
    ambient=dict(color="#b4c2ec", strength=0.7), street="day",
    sky=[(0.0, "#d8edf8"), (0.08, "#aedaf6"), (0.3, "#64aeee"), (0.8, "#3580dc")],
    clouds=[(0.5, "#d4e2f0"), (0.75, "#ffffff")])
S.LOOKS["cl_street_night"] = dict(
    exposure=0.35, sat=1.1, contrast=0.07, lift=(0.006, 0.0, 0.016),
    bloom=0.42, bloom_threshold=0.86, bloom_size=0.6,
    haze=dict(color="#3a2c62", start=45.0, scale=130.0, max=0.7), dof=_DOF,
    sun=dict(energy=1.9, elev=44.0, az=28.0, color="#e6def4", angle=4.0),
    ambient=dict(color="#7a74b0", strength=0.75), street="night", night=True, no_stars=True, lights=1.0,
    sky=[(-0.2, "#5a4090"), (0.0, "#50387e"), (0.12, "#38286a"), (0.4, "#241a4e"), (1.0, "#150f36")],
    clouds=[(0.5, "#2e2258"), (0.75, "#3c2c6c")])
S.LOOKS["cl_street_stars"] = dict(
    exposure=0.35, sat=1.08, contrast=0.05, lift=(0.0, 0.004, 0.014),
    bloom=0.5, bloom_threshold=0.84, bloom_size=0.6,
    haze=dict(color="#28487e", start=50.0, scale=150.0, max=0.65), dof=_DOF,
    sun=dict(energy=1.9, elev=46.0, az=30.0, color="#c4dcff", angle=3.0),
    ambient=dict(color="#5c80c8", strength=0.8), street="stars", night=True, no_stars=True, lights=1.0,
    sky=[(-0.2, "#4a7cc0"), (0.0, "#3c6cb2"), (0.12, "#234a8e"), (0.4, "#142e6c"), (1.0, "#0b1c4c")],
    clouds=[(0.5, "#1a3878"), (0.75, "#20428a")])
S.LOOKS["cl_street_dawn"] = dict(
    exposure=0.1, sat=1.1, contrast=0.05, lift=(0.01, 0.004, 0.0),
    bloom=0.4, bloom_threshold=0.86, bloom_size=0.62,
    haze=dict(color="#fbd9ac", start=55.0, scale=170.0, max=0.7), dof=_DOF,
    sun=dict(energy=3.0, elev=36.0, az=14.0, color="#ffd49a", angle=2.5),
    ambient=dict(color="#c4b4d4", strength=0.72), street="dawn",
    sky=[(-0.2, "#fff0c8"), (0.0, "#ffe6b0"), (0.08, "#ffd096"), (0.25, "#f6b49a"), (0.55, "#a8b0dc"), (1.0, "#6c94d4")],
    clouds=[(0.5, "#ffd0a4"), (0.75, "#fff4dc")])
S.LOOKS["cl_hall_day"] = dict(
    exposure=0.12, sat=1.06, contrast=0.06, lift=(0.0, 0.002, 0.004),
    bloom=0.3, bloom_threshold=0.92, bloom_size=0.55, haze=None, dof=_DOF,
    sun=dict(energy=1.8, elev=44.0, az=142.0, color="#fff2dc", angle=2.0),
    ambient=dict(color="#ccd6ea", strength=0.8),
    sky=[(0.0, "#dcf0fa"), (0.08, "#b8def6"), (0.3, "#72b6ee"), (0.8, "#4088de")],
    clouds=[(0.5, "#dce8f2"), (0.75, "#ffffff")])
S.LOOKS["cl_cave"] = dict(
    exposure=0.5, sat=1.08, contrast=0.07, lift=(0.0, 0.004, 0.014),
    bloom=0.42, bloom_threshold=0.85, bloom_size=0.6, haze=None, dof=_DOF,
    sun=dict(energy=0.0, elev=60.0, az=-30.0, color="#ffffff", angle=1.0, shadow=False),
    ambient=dict(color="#7084ac", strength=0.75), lights=1.0, night=True, no_stars=True,
    sky=[(0.0, "#0a1226"), (1.0, "#0a1226")], clouds=[(0.5, "#0a1226"), (0.75, "#0a1226")])
S.LOOKS["cl_toilet"] = dict(
    exposure=0.34, sat=1.06, contrast=0.04, lift=(0.0, 0.0, 0.0),
    bloom=0.26, bloom_threshold=0.94, bloom_size=0.5, haze=None, dof=_DOF,
    sun=dict(energy=0.0, elev=60.0, az=-30.0, color="#ffffff", angle=1.0, shadow=False),
    ambient=dict(color="#dce8f4", strength=0.62),
    sky=[(0.0, "#e0f2fc"), (0.3, "#9cd0f4"), (0.8, "#62aeea")], clouds=[(0.5, "#e6f0f8"), (0.75, "#ffffff")])

M = K.M
glow = K.glow
noise = K.noise
cyl = K.cyl
ball = K.ball
light = K.light
area = H.area
SB = K.SB


# ------------------------------------------------------------------ 재질 (위치로 색을 바꿈: 겹친 판 없음)
class _Nodes:
    def __init__(self, name, rough, spec=0.35):
        self.m = bpy.data.materials.new(name)
        self.m.use_nodes = True
        self.nt = self.m.node_tree
        self.b = self.nt.nodes["Principled BSDF"]
        self.b.inputs["Roughness"].default_value = rough
        self.b.inputs["Specular IOR Level"].default_value = spec
        geo = self.nt.nodes.new("ShaderNodeNewGeometry")
        sp = self.nt.nodes.new("ShaderNodeSeparateXYZ")
        self.nt.links.new(geo.outputs["Position"], sp.inputs[0])
        self.pos = geo.outputs["Position"]
        self.x, self.y, self.z = sp.outputs["X"], sp.outputs["Y"], sp.outputs["Z"]

    def math(self, op, a, b=0.0):
        n = self.nt.nodes.new("ShaderNodeMath")
        n.operation = op
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                self.nt.links.new(v, n.inputs[i])
        return n.outputs[0]

    def between(self, v, a, b):
        return self.math("MULTIPLY", self.math("GREATER_THAN", v, a), self.math("LESS_THAN", v, b))

    def rect(self, x0, x1, y0, y1):
        return self.math("MULTIPLY", self.between(self.x, x0, x1), self.between(self.y, y0, y1))

    def stripes(self, v, off, pitch, duty=0.5):
        fr = self.math("FLOORED_MODULO", self.math("SUBTRACT", v, off), pitch)
        return self.math("LESS_THAN", fr, pitch * duty)

    def mix(self, fac, a, b):
        n = self.nt.nodes.new("ShaderNodeMix")
        n.data_type = "RGBA"
        for i, v in ((0, fac), (6, a), (7, b)):
            if isinstance(v, str):
                n.inputs[i].default_value = S.hexcol(v)
            elif isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                self.nt.links.new(v, n.inputs[i])
        return n.outputs[2]

    def blotch(self, c1, c2, scale):
        """아주 큰 부드러운 얼룩 (작은 점 없음)."""
        nz = self.nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = scale
        nz.inputs["Detail"].default_value = 1.5
        self.nt.links.new(self.pos, nz.inputs["Vector"])
        r = self.nt.nodes.new("ShaderNodeMapRange")
        r.inputs["From Min"].default_value, r.inputs["From Max"].default_value = 0.35, 0.65
        self.nt.links.new(nz.outputs["Fac"], r.inputs["Value"])
        return self.mix(r.outputs["Result"], c1, c2)

    def done(self, col):
        self.nt.links.new(col, self.b.inputs["Base Color"])
        return self.m


def road_mat(name, c1, c2, paint, yellow, rects, dashes):
    """아스팔트 + 굵은 칠. rects: [(x0,x1,y0,y1, 줄무늬축 'x'|'y', 시작, 간격)], dashes: [(x0,x1,y0,y1)] 노란 굵은 선."""
    n = _Nodes(name, 0.82, 0.25)
    col = n.blotch(c1, c2, 0.11)
    for (x0, x1, y0, y1, ax, off, pitch) in rects:
        msk = n.math("MULTIPLY", n.rect(x0, x1, y0, y1), n.stripes(n.x if ax == "x" else n.y, off, pitch))
        col = n.mix(msk, col, paint)
    for r in dashes:
        col = n.mix(n.rect(*r), col, yellow)
    return n.done(col)


def tile_mat(name, c1, c2, grout, tile=2.5, axes="xy", gw=0.14, off=(0.0, 0.0), rough=0.3, blotch=None):
    """큰 타일 바둑판 + 굵은 줄눈 (재질 안에서만, 면 겹침 없음). axes: 'xy' 바닥, 'xz' / 'yz' 벽."""
    old = bpy.data.materials.get(name)
    if old is not None:
        return old
    n = _Nodes(name, rough, 0.4)
    ax = {"x": n.x, "y": n.y, "z": n.z}
    u, v = (n.math("DIVIDE", n.math("SUBTRACT", ax[axes[i]], off[i]), tile) for i in (0, 1))
    par = n.math("FLOORED_MODULO", n.math("ADD", n.math("FLOOR", u), n.math("FLOOR", v)), 2.0)
    col = n.mix(n.math("GREATER_THAN", par, 0.5), c1, c2)
    g = gw / tile / 2
    for w in (u, v):
        f = n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FLOORED_MODULO", w, 1.0), 0.5))
        col = n.mix(n.math("GREATER_THAN", f, 0.5 - g), col, grout)
    return n.done(col)


def crystal_mat(name, color, emit=0.9):
    old = bpy.data.materials.get(name)
    return old if old is not None else S.mat(name, color, 0.25, emit=emit, spec=0.6)


# ------------------------------------------------------------------ 모양
def loft(B, rings, material, cap0=True, cap1=True):
    """고리(같은 점 수, 반시계) 여러 개를 이어 매끈한 덩어리."""
    vs, fs = B.parts.setdefault(material, ([], []))
    o, n = len(vs), len(rings[0])
    for r in rings:
        vs.extend(r)
    for i in range(len(rings) - 1):
        a, b = o + i * n, o + (i + 1) * n
        for k in range(n):
            k2 = (k + 1) % n
            fs.append((a + k, a + k2, b + k2, b + k))
    if cap0:
        fs.append(tuple(o + k for k in reversed(range(n))))
    if cap1:
        fs.append(tuple(o + (len(rings) - 1) * n + k for k in range(n)))


def oval(cx, cy, z, rx, ry, n=32, sq=2.0):
    """타원(초타원) 고리. sq 가 크면 네모에 가까움."""
    out = []
    for k in range(n):
        a = 2 * math.pi * k / n
        c, s = math.cos(a), math.sin(a)
        out.append((cx + rx * math.copysign(abs(c) ** (2 / sq), c), cy + ry * math.copysign(abs(s) ** (2 / sq), s), z))
    return out


def rbox(name, loc, size, material, bevel=0.12, yaw=0.0, seg=3, parent=None, rot=None):
    """모서리 둥근 상자 (오브젝트)."""
    ob = S.box(name, loc, size, material, yaw, bevel=bevel)
    ob.modifiers["bevel"].segments = seg
    if rot:
        ob.rotation_euler = rot
    if parent:
        ob.parent = parent
    return ob


def profile(name, pts, width, material, bevel=0.14, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    """옆모습 다각형 (x, z) 을 y 로 width 만큼 밀어낸 덩어리 (차 몸통)."""
    me = bpy.data.meshes.new(name)
    n, w = len(pts), width / 2
    v = [(x, -w, z) for x, z in pts] + [(x, w, z) for x, z in pts]
    f = [tuple(range(n)), tuple(reversed(range(n, 2 * n)))] + [(i + n, (i + 1) % n + n, (i + 1) % n, i) for i in range(n)]
    me.from_pydata(v, [], f)
    me.materials.append(material)
    ob = S._link(bpy.data.objects.new(name, me))
    ob.location, ob.rotation_euler = loc, rot
    if parent:
        ob.parent = parent
    md = ob.modifiers.new("bevel", "BEVEL")
    md.width, md.segments = bevel, 3
    return ob


def star(B, c, r, material, inner=0.42, face=(0.0, 0.0, 0.0), rot=0.0):
    """굵은 5각 별 (face 자리를 향한 납작한 두께 있는 판). 하늘 별용."""
    from mathutils import Vector
    c = Vector(c)
    d = (Vector(face) - c).normalized()
    u = d.cross(Vector((0, 0, 1))).normalized()
    v = u.cross(d).normalized()
    vs, fs = B.parts.setdefault(material, ([], []))
    o = len(vs)
    vs.append(tuple(c + d * r * 0.2))
    for k in range(10):
        a = rot + math.pi * k / 5 + math.pi / 2
        q = r if k % 2 == 0 else r * inner
        vs.append(tuple(c + u * math.cos(a) * q + v * math.sin(a) * q))
    for k in range(10):
        fs.append((o, o + 1 + k, o + 1 + (k + 1) % 10))


def lamp(B, x, y, on, h=9.0, arm=(0.0, 1.0), color="#ffe0a0"):
    """가로등: 굵은 기둥 + 짧은 팔 + 둥근 등. 빛은 부르는 쪽에서. 등 자리를 돌려줌."""
    pm = M("cl_lamp_post", "#3c4454", 0.45)
    B.cone((x, y, 0.1), 0.55, 0.4, 0.7, pm, sides=16)
    B.cone((x, y, 0.5), 0.2, 0.16, h - 0.4, pm, sides=12)
    hx, hy = x + arm[0] * 1.5, y + arm[1] * 1.5
    cyl(B, (x - arm[0] * 0.1, y - arm[1] * 0.1, h - 0.05), (arm[0], arm[1], 0.0), 0.15, 1.7, pm, sides=12)
    B.cone((hx, hy, h - 0.25), 0.75, 0.28, 0.5, pm, sides=20)
    ball(B, (hx, hy, h - 0.34), 0.55, 0.55, 0.45, glow(color, 5.0) if on else M("cl_lamp_off", "#f4f0e4", 0.4), 20, 10)
    return hx, hy, h - 1.0


def planter(B, x, y, sx, sy, rng, tree=False, z0=0.0):
    """화단: 굵은 돌 테 + 흙 + 둥근 수풀·꽃 덩어리."""
    st = M("cl_planter", "#c4bcae", 0.8)
    B.box((x, y, z0 + 0.45), (sx, sy, 1.1), st)
    B.box((x, y, z0 + 0.98), (sx - 0.5, sy - 0.5, 0.2), M("cl_soil", "#5a4434", 0.95))
    leaf = [M("cl_leaf%d" % i, c, 0.9, spec=0.1) for i, c in enumerate(("#4f9a4c", "#62ac54", "#418844"))]
    fl = [M("cl_flower%d" % i, c, 0.8, spec=0.1) for i, c in enumerate(("#f4b23c", "#ee6f7c", "#f4efe2"))]
    n = max(2, int(max(sx, sy) / 1.1))
    for k in range(n):
        t = (k + 0.5) / n - 0.5
        px = x + (t * (sx - 1.0) if sx >= sy else rng.uniform(-0.1, 0.1))
        py = y + (t * (sy - 1.0) if sy > sx else rng.uniform(-0.1, 0.1))
        r = rng.uniform(0.62, 0.8)
        ball(B, (px, py, z0 + 1.2), r, r, r * 0.9, leaf[k % 3], 16, 9)
        if k % 2 == 0:
            ball(B, (px + 0.1, py + 0.3, z0 + 1.2 + r * 0.8), 0.27, 0.27, 0.25, fl[(k // 2) % 3], 12, 7)
    if tree:
        cyl(B, (x, y, z0 + 0.8), (0, 0, 1), 0.3, 4.4, M("cl_bark", "#6a4e3a", 0.9), sides=12, r1=0.22)
        for (dx, dy, dz, r) in ((0, 0, 6.6, 1.9), (0.9, 0.5, 5.7, 1.4), (-0.95, 0.2, 5.8, 1.45), (0.1, -0.8, 5.6, 1.4)):
            ball(B, (x + dx, y + dy, z0 + dz), r, r, r * 0.92, leaf[int(r * 10) % 3], 20, 11)

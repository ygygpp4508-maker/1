# -*- coding: utf-8 -*-
"""7편 "모래시계 안의 마을" 공통 부품. 전부 코드로 직접 모델링한 자체 제작 (상업용 OK).

코르소 요청: 지형지물이 각지지 않고 디테일하게, 현실감 있게.
-> 상자 대신 회전체(선반으로 깎은 모양), 노이즈로 흔든 정점, 서브디비전 + 큰 베벨, 절차적 PBR 재질
   (모래 물결, 흙벽 갈라짐, 나무 결, 황동 긁힘, 자갈).

render/ 에 복사해서 setlib/sand_*.py 가 불러 쓴다. 1 스터드 = 캐릭터 키의 약 1/5.
모래시계 아래칸 중심 = BULB (0, -30), 바닥 z=0. 카메라 기본 위치는 +y 쪽.
"""
import math
import os
import random

import bmesh
import bpy
from mathutils import Vector, noise

import sets as S
from sets import hexcol, emit_mat

FONT = os.path.join(S.ROOT, "assets", "fonts", "BlackHanSans-Regular.ttf")
BULB = (0.0, -30.0)
NECK_Z = 118.0


def _link(ob):
    bpy.context.scene.collection.objects.link(ob)
    return ob


def _mesh_ob(name, verts, faces, material, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.materials.append(material)
    me.update()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    return _link(bpy.data.objects.new(name, me))


def subsurf(ob, levels=1):
    md = ob.modifiers.new("sub", "SUBSURF")
    md.levels = md.render_levels = levels
    return md


def bevel(ob, width=0.15, seg=3):
    md = ob.modifiers.new("bev", "BEVEL")
    md.width = width
    md.segments = seg
    md.limit_method = "ANGLE"
    return md


# ------------------------------------------------------------------ materials (절차적 PBR)
def _principled(name, rough=0.7):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    try:
        b.inputs["Specular IOR Level"].default_value = 0.3
    except KeyError:
        pass
    return m, m.node_tree, b


def _ramp(nt, fac, stops):
    r = nt.nodes.new("ShaderNodeValToRGB")
    els = r.color_ramp.elements
    while len(els) < len(stops):
        els.new(0.5)
    for e, (p, c) in zip(els, stops):
        e.position = p
        e.color = hexcol(c)
    nt.links.new(fac, r.inputs[0])
    return r.outputs[0]


def _coord(nt, kind="Object"):
    return nt.nodes.new("ShaderNodeTexCoord").outputs[kind]


def _noise(nt, vec, scale, detail=4.0, rough=0.55):
    n = nt.nodes.new("ShaderNodeTexNoise")
    n.inputs["Scale"].default_value = scale
    n.inputs["Detail"].default_value = detail
    n.inputs["Roughness"].default_value = rough
    nt.links.new(vec, n.inputs["Vector"])
    return n.outputs["Fac"]


def _math(nt, op, a, b=None, clamp=False):
    n = nt.nodes.new("ShaderNodeMath")
    n.operation = op
    n.use_clamp = clamp
    for i, v in enumerate((a, b)):
        if v is None:
            continue
        if isinstance(v, (int, float)):
            n.inputs[i].default_value = v
        else:
            nt.links.new(v, n.inputs[i])
    return n.outputs[0]


def _bump(nt, b, height, strength, dist=0.05, normal=None):
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = strength
    bp.inputs["Distance"].default_value = dist
    nt.links.new(height, bp.inputs["Height"])
    if normal is not None:
        nt.links.new(normal, bp.inputs["Normal"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    return bp.outputs["Normal"]


def sand_mat(name="sd_sand", c1="#d9b27a", c2="#e9c891", ripple=True):
    """사막 모래: 큰 얼룩 + 바람 물결(wave) 요철 + 고운 알갱이."""
    m, nt, b = _principled(name, 0.92)
    co = _coord(nt)
    big = _noise(nt, co, 0.04, 3.0)
    col = _ramp(nt, big, [(0.3, c1), (0.7, c2)])
    grain = _noise(nt, co, 9.0, 2.0)
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    mx.blend_type = "MULTIPLY"
    mx.inputs[0].default_value = 0.18
    nt.links.new(col, mx.inputs[6])
    nt.links.new(_ramp(nt, grain, [(0.35, "#b8b0a0"), (0.65, "#ffffff")]), mx.inputs[7])
    nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    h = grain
    if ripple:
        wv = nt.nodes.new("ShaderNodeTexWave")
        wv.inputs["Scale"].default_value = 0.35
        wv.inputs["Distortion"].default_value = 6.0
        wv.inputs["Detail"].default_value = 2.0
        wv.inputs["Detail Scale"].default_value = 0.6
        nt.links.new(co, wv.inputs["Vector"])
        h = _math(nt, "ADD", _math(nt, "MULTIPLY", wv.outputs["Fac"], 0.8), _math(nt, "MULTIPLY", grain, 0.2))
    _bump(nt, b, h, 0.35, 0.08)
    return m


def adobe_mat(name="sd_adobe", c1="#c98f5d", c2="#dcae7e"):
    """흙벽(어도비): 손으로 바른 얼룩 + 잔금(보로노이 가장자리) + 아래쪽 흙때."""
    m, nt, b = _principled(name, 0.88)
    co = _coord(nt)
    blot = _noise(nt, co, 0.35, 5.0, 0.6)
    col = _ramp(nt, blot, [(0.35, c1), (0.68, c2)])
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.feature = "DISTANCE_TO_EDGE"
    vor.inputs["Scale"].default_value = 0.9
    dist = nt.nodes.new("ShaderNodeTexNoise")
    dist.inputs["Scale"].default_value = 2.0
    nt.links.new(co, dist.inputs["Vector"])
    vm = nt.nodes.new("ShaderNodeVectorMath")
    vm.operation = "ADD"
    nt.links.new(co, vm.inputs[0])
    sc = nt.nodes.new("ShaderNodeVectorMath")
    sc.operation = "SCALE"
    nt.links.new(dist.outputs["Color"], sc.inputs[0])
    sc.inputs["Scale"].default_value = 0.6
    nt.links.new(sc.outputs[0], vm.inputs[1])
    nt.links.new(vm.outputs[0], vor.inputs["Vector"])
    crack = _math(nt, "LESS_THAN", vor.outputs["Distance"], 0.012)
    mask = _math(nt, "GREATER_THAN", _noise(nt, co, 0.6, 2.0), 0.62)
    crack = _math(nt, "MULTIPLY", crack, mask)
    mx = nt.nodes.new("ShaderNodeMix")
    mx.data_type = "RGBA"
    nt.links.new(crack, mx.inputs[0])
    nt.links.new(col, mx.inputs[6])
    mx.inputs[7].default_value = hexcol("#8a5e3e")
    # 아래쪽 흙때 (z 0~1.2)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(_coord(nt, "Object"), sep.inputs[0])
    dirt = _math(nt, "SUBTRACT", 1.0, _math(nt, "MULTIPLY", sep.outputs["Z"], 0.8), clamp=True)
    mx2 = nt.nodes.new("ShaderNodeMix")
    mx2.data_type = "RGBA"
    nt.links.new(_math(nt, "MULTIPLY", dirt, 0.45), mx2.inputs[0])
    nt.links.new(mx.outputs[2], mx2.inputs[6])
    mx2.inputs[7].default_value = hexcol("#8d6440")
    nt.links.new(mx2.outputs[2], b.inputs["Base Color"])
    fine = _noise(nt, co, 6.0, 6.0, 0.7)
    h = _math(nt, "SUBTRACT", _math(nt, "ADD", _math(nt, "MULTIPLY", blot, 0.5), _math(nt, "MULTIPLY", fine, 0.5)),
              _math(nt, "MULTIPLY", crack, 0.6))
    _bump(nt, b, h, 0.45, 0.06)
    return m


def wood_mat(name="sd_wood", c1="#6b4528", c2="#8c5f39", scale=1.2):
    """나무: 결(wave 링) + 옹이 얼룩 + 거칠기 변화."""
    m, nt, b = _principled(name, 0.7)
    co = _coord(nt)
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale, scale, scale * 0.12)
    nt.links.new(co, mp.inputs["Vector"])
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.wave_type = "RINGS"
    wv.inputs["Scale"].default_value = 2.0
    wv.inputs["Distortion"].default_value = 8.0
    wv.inputs["Detail"].default_value = 3.0
    nt.links.new(mp.outputs[0], wv.inputs["Vector"])
    col = _ramp(nt, wv.outputs["Fac"], [(0.2, c1), (0.8, c2)])
    nt.links.new(col, b.inputs["Base Color"])
    _bump(nt, b, wv.outputs["Fac"], 0.2, 0.03)
    return m


def brass_mat(name="sd_brass", c="#c9a24a"):
    m, nt, b = _principled(name, 0.32)
    b.inputs["Metallic"].default_value = 1.0
    co = _coord(nt)
    n = _noise(nt, co, 3.0, 6.0)
    nt.links.new(_ramp(nt, n, [(0.3, "#9a7a34"), (0.7, c)]), b.inputs["Base Color"])
    nt.links.new(_ramp(nt, _noise(nt, co, 12.0, 3.0), [(0.3, "#4d4d4d"), (0.7, "#7a7a7a")]), b.inputs["Roughness"])
    return m


def stone_mat(name="sd_stone", c1="#9c8a74", c2="#b9a68c", bump=0.5):
    m, nt, b = _principled(name, 0.85)
    co = _coord(nt)
    n = _noise(nt, co, 1.6, 6.0, 0.65)
    nt.links.new(_ramp(nt, n, [(0.3, c1), (0.7, c2)]), b.inputs["Base Color"])
    _bump(nt, b, _noise(nt, co, 5.0, 8.0, 0.7), bump, 0.05)
    return m


def cloth_mat(name, c, c2=None):
    """천(차양, 두건): 단색 + 짜임 요철. 무지개 띠 같은 여러 색 걸이는 쓰지 않음 (코르소 4편 요청)."""
    m, nt, b = _principled(name, 0.9)
    try:
        b.inputs["Sheen Weight"].default_value = 0.4
    except KeyError:
        pass
    co = _coord(nt)
    n = _noise(nt, co, 2.0, 3.0)
    nt.links.new(_ramp(nt, n, [(0.3, c2 or c), (0.7, c)]), b.inputs["Base Color"])
    wv = nt.nodes.new("ShaderNodeTexWave")
    wv.inputs["Scale"].default_value = 30.0
    nt.links.new(co, wv.inputs["Vector"])
    _bump(nt, b, wv.outputs["Fac"], 0.08, 0.01)
    return m


def clay_mat(name="sd_clay", c="#b5643c"):
    m, nt, b = _principled(name, 0.75)
    co = _coord(nt)
    nt.links.new(_ramp(nt, _noise(nt, co, 3.0, 4.0), [(0.3, "#8f4a2c"), (0.7, c)]), b.inputs["Base Color"])
    _bump(nt, b, _noise(nt, co, 8.0, 4.0), 0.15, 0.02)
    return m


def leaf_mat(name="sd_leaf", c1="#3f6b2a", c2="#6d9640"):
    m, nt, b = _principled(name, 0.6)
    try:
        b.inputs["Subsurface Weight"].default_value = 0.0
    except KeyError:
        pass
    co = _coord(nt, "Generated")
    nt.links.new(_ramp(nt, _noise(nt, _coord(nt), 0.8, 3.0), [(0.3, c1), (0.7, c2)]), b.inputs["Base Color"])
    return m


def glass_mat(name="sd_glass", tint="#f2f7ff", edge=0.7):
    """두꺼운 유리: 투명 + 가장자리 반사(fresnel). 그림자는 안 만듦 (빛이 그대로 통과)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    tr.inputs["Color"].default_value = hexcol(tint)
    gl = nt.nodes.new("ShaderNodeBsdfGlossy")
    gl.inputs["Roughness"].default_value = 0.02
    gl.inputs["Color"].default_value = (1, 1, 1, 1)
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = edge
    mix = nt.nodes.new("ShaderNodeMixShader")
    # 손때·먼지 얼룩: 정면에서도 유리가 있다는 게 보이게 (얼룩 부분만 살짝 반사)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sm = nt.nodes.new("ShaderNodeTexNoise")
    sm.inputs["Scale"].default_value = 0.08
    sm.inputs["Detail"].default_value = 6.0
    nt.links.new(tc.outputs["Object"], sm.inputs["Vector"])
    smr = nt.nodes.new("ShaderNodeMapRange")
    smr.inputs["From Min"].default_value = 0.5
    smr.inputs["From Max"].default_value = 0.75
    smr.inputs["To Max"].default_value = 0.22
    nt.links.new(sm.outputs["Fac"], smr.inputs["Value"])
    fsum = nt.nodes.new("ShaderNodeMath")
    fsum.operation = "ADD"
    fsum.use_clamp = True
    nt.links.new(lw.outputs["Facing"], fsum.inputs[0])
    nt.links.new(smr.outputs["Result"], fsum.inputs[1])
    nt.links.new(fsum.outputs[0], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(gl.outputs[0], mix.inputs[2])
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = hexcol("#fff6e8")
    em.inputs["Strength"].default_value = 0.35
    rim = nt.nodes.new("ShaderNodeMath")
    rim.operation = "POWER"
    nt.links.new(lw.outputs["Facing"], rim.inputs[0])
    rim.inputs[1].default_value = 3.0
    add = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(rim.outputs[0], add.inputs[0])
    nt.links.new(mix.outputs[0], add.inputs[1])
    nt.links.new(em.outputs[0], add.inputs[2])
    nt.links.new(add.outputs[0], out.inputs["Surface"])
    for attr, val in (("surface_render_method", "BLENDED"), ("blend_method", "BLEND")):
        try:
            setattr(m, attr, val)
            break
        except Exception:
            continue
    try:
        m.use_backface_culling = False
    except Exception:
        pass
    m["no_haze"] = True
    return m


def falling_sand_mat(name="sd_fall", c="#f2d29c"):
    """떨어지는 모래 줄기: 아래로 흐르는 줄무늬 (프레임마다 위치가 바뀌도록 드라이버)."""
    m, nt, b = _principled(name, 0.95)
    co = _coord(nt)
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (3.0, 3.0, 0.25)
    nt.links.new(co, mp.inputs["Vector"])
    try:
        fc = mp.inputs["Location"].driver_add("default_value", 2)
        fc.driver.expression = "frame*0.9"
    except Exception:
        pass
    n = _noise(nt, mp.outputs[0], 4.0, 3.0)
    col = _ramp(nt, n, [(0.35, "#d9b07a"), (0.7, c)])
    nt.links.new(col, b.inputs["Base Color"])
    nt.links.new(col, b.inputs["Emission Color"])
    b.inputs["Emission Strength"].default_value = 0.25
    _bump(nt, b, n, 0.6, 0.05)
    return m


# ------------------------------------------------------------------ geometry helpers
def lathe(name, profile, material, sides=48, loc=(0, 0, 0), wobble=0.0, seed=0, cap_top=True, cap_bottom=True,
          smooth=True):
    """회전체 (선반으로 깎은 모양). profile = [(r, z), ...] 아래->위. wobble: 손으로 빚은 듯한 흔들림 (스터드)."""
    verts, faces = [], []
    n = len(profile)
    for i, (r, z) in enumerate(profile):
        for k in range(sides):
            a = 2 * math.pi * k / sides
            rr = r
            if wobble and r > 0:
                rr += wobble * noise.noise(Vector((math.cos(a) * 1.7 + seed, math.sin(a) * 1.7, z * 0.35)))
            verts.append((loc[0] + rr * math.cos(a), loc[1] + rr * math.sin(a), loc[2] + z))
    for i in range(n - 1):
        for k in range(sides):
            k2 = (k + 1) % sides
            faces.append((i * sides + k, i * sides + k2, (i + 1) * sides + k2, (i + 1) * sides + k))
    if cap_bottom:
        faces.append(tuple(reversed(range(sides))))
    if cap_top:
        faces.append(tuple((n - 1) * sides + k for k in range(sides)))
    return _mesh_ob(name, verts, faces, material, smooth)


def blob_box(name, loc, size, material, yaw=0.0, round_=0.35, wobble=0.12, seed=0, levels=2):
    """둥근 모서리 상자 (흙벽 집, 계단): 큰 베벨 + 서브디비전 + 노이즈 흔들림."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(round_, min(size) * 0.45), segments=3, affect="EDGES",
                    profile=0.5)
    bmesh.ops.subdivide_edges(bm, edges=list(bm.edges), cuts=2, use_grid_fill=True)
    if wobble:
        for v in bm.verts:
            p = v.co
            d = noise.noise(Vector((p.x * 0.5 + seed * 3.1, p.y * 0.5, p.z * 0.5)))
            v.co = p + v.normal * d * wobble
    bm.to_mesh(me)
    bm.free()
    me.materials.append(material)
    for p in me.polygons:
        p.use_smooth = True
    ob = _link(bpy.data.objects.new(name, me))
    ob.location = loc
    ob.rotation_euler = (0, 0, math.radians(yaw))
    if levels:
        subsurf(ob, 1)
    return ob


class Merge:
    """작은 조각 수백 개를 재질별 한 메시로 (자갈, 알갱이, 잎)."""

    def __init__(self, name):
        self.name, self.parts = name, {}

    def add(self, verts, faces, material):
        vs, fs = self.parts.setdefault(material, ([], []))
        o = len(vs)
        vs.extend(verts)
        fs.extend(tuple(o + i for i in f) for f in faces)

    def pebble(self, c, r, material, squash=0.45, seed=0, yaw=0.0):
        """둥근 자갈 (찌그러진 구, 8x5)."""
        vs, fs = [], []
        rng = random.Random(seed)
        sx, sy = r * rng.uniform(0.8, 1.25), r * rng.uniform(0.8, 1.2)
        cy, sy_ = math.cos(yaw), math.sin(yaw)
        nu, nv = 8, 5
        for j in range(nv + 1):
            t = math.pi * j / nv - math.pi / 2
            for i in range(nu):
                a = 2 * math.pi * i / nu
                x, y, z = sx * math.cos(t) * math.cos(a), sy * math.cos(t) * math.sin(a), r * squash * math.sin(t)
                vs.append((c[0] + x * cy - y * sy_, c[1] + x * sy_ + y * cy, c[2] + z))
        for j in range(nv):
            for i in range(nu):
                i2 = (i + 1) % nu
                fs.append((j * nu + i, j * nu + i2, (j + 1) * nu + i2, (j + 1) * nu + i))
        self.add(vs, fs, material)

    def build(self, shadows=True, smooth=True):
        obs = []
        for m, (vs, fs) in self.parts.items():
            ob = _mesh_ob(self.name, vs, fs, m, smooth)
            ob.visible_shadow = shadows
            obs.append(ob)
        return obs


def text(body, loc, size, material, rot=(90, 0, 180), extrude=0.06):
    cu = bpy.data.curves.new("sd_txt", "FONT")
    cu.body = body
    cu.size = size
    cu.extrude = extrude
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    try:
        cu.font = bpy.data.fonts.load(FONT, check_existing=True)
    except Exception:
        pass
    ob = _link(bpy.data.objects.new("sd_txt", cu))
    ob.location = loc
    ob.rotation_euler = tuple(math.radians(v) for v in rot)
    ob.data.materials.append(material)
    return ob


def light(loc, color, energy, radius=1.0, shadow=False, kind="POINT"):
    L = bpy.data.lights.new("sd_light", kind)
    L.energy = energy
    L.color = tuple(hexcol(color)[:3])
    L.shadow_soft_size = radius
    L.use_shadow = shadow
    return _link_light(L, loc)


def _link_light(L, loc):
    ob = bpy.data.objects.new("sd_light", L)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    return ob


# ------------------------------------------------------------------ 지형
def terrain(name, half, res, height_fn, material):
    """height_fn(x, y) -> z. 격자 지형 (부드러운 모래 언덕)."""
    verts, faces = [], []
    step = 2 * half / res
    for j in range(res + 1):
        for i in range(res + 1):
            x, y = -half + i * step, -half + j * step
            verts.append((x, y, height_fn(x, y)))
    w = res + 1
    for j in range(res):
        for i in range(res):
            faces.append((j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i))
    ob = _mesh_ob(name, verts, faces, material)
    return ob


def bulb_radius(z):
    """모래시계 아래칸 유리 반지름 (z 높이). 바닥 z=0 에서 74, z=26 에서 최대 80, 목(NECK_Z)에서 3."""
    if z <= 26.0:
        return 74.0 + 6.0 * math.sin(max(z, -4.0) / 26.0 * math.pi / 2)
    u = min(1.0, (z - 26.0) / (NECK_Z - 26.0))
    return 3.0 + 77.0 * (math.cos(u * math.pi / 2) ** 1.6)


def hourglass_glass(cx, cy, mat_glass, top=True):
    prof = [(bulb_radius(z), z) for z in [-4.0] + [i * 4.0 for i in range(0, int(NECK_Z / 4) + 1)]]
    prof[-1] = (3.0, NECK_Z)
    if top:     # 윗칸 (거울 대칭)
        prof += [(bulb_radius(2 * NECK_Z - z), 2 * NECK_Z - z) for _, z in reversed(prof[:-1])]
    g = lathe("sd_glass", prof, mat_glass, sides=96, loc=(cx, cy, 0), cap_top=False, cap_bottom=False)
    g.visible_shadow = False
    try:
        g.visible_volume_scatter = False
    except Exception:
        pass
    return g


def hourglass_frame(cx, cy, m, R=90.0):
    """모래시계 바깥 나무 틀: 선반으로 깎은 기둥 4개 + 위아래 둥근 판 (안에서 유리 너머로 보임)."""
    top = 2 * NECK_Z
    prof = [(3.2, -6), (3.6, -4), (3.0, -2)]
    for i in range(0, 13):
        z = i * top / 12
        bead = 0.6 if i % 3 == 0 else 0.0
        prof.append((2.6 + bead + 0.5 * math.sin(i / 12 * math.pi), z))
    prof += [(3.6, top + 2), (3.2, top + 4)]
    for k in range(4):
        a = math.pi / 4 + k * math.pi / 2
        lathe("sd_pillar", prof, m["wood"], sides=24, loc=(cx + R * math.cos(a), cy + R * math.sin(a), 0))
    for z0, s in ((-10.0, 1), (top + 4.0, -1)):
        d = lathe("sd_disc", [(0, 0), (R + 8, 0), (R + 9, 1.5 * s), (R + 8, 3 * s), (R + 6, 6 * s), (0, 6 * s)],
                  m["wood"], sides=96, loc=(cx, cy, z0), cap_top=False, cap_bottom=False)
        d.visible_shadow = False
        lathe("sd_ring", [(R - 4, 0), (R + 2, 0), (R + 2, 1.2 * s), (R - 4, 1.2 * s)], m["brass"], sides=96,
              loc=(cx, cy, z0 + 6 * s)).visible_shadow = False


def palm(M, x, y, h, rng, trunk_m, leaf_m, lean=(0.0, 0.0)):
    """야자수: 마디 있는 휜 줄기 + 잎 8장 (잎마다 작은 잎사귀 줄)."""
    seg, sides = 14, 10
    pts = []
    for i in range(seg + 1):
        t = i / seg
        bend = t * t
        pts.append((x + lean[0] * bend * h, y + lean[1] * bend * h, t * h))
    vs, fs = [], []
    for i, (px, py, pz) in enumerate(pts):
        r = 0.55 * (1.0 - 0.35 * i / seg) * (1.06 if i % 2 else 0.94)     # 마디
        for k in range(sides):
            a = 2 * math.pi * k / sides
            vs.append((px + r * math.cos(a), py + r * math.sin(a), pz))
    for i in range(seg):
        for k in range(sides):
            k2 = (k + 1) % sides
            fs.append((i * sides + k, i * sides + k2, (i + 1) * sides + k2, (i + 1) * sides + k))
    M.add(vs, fs, trunk_m)
    tx, ty, tz = pts[-1]
    nfr = 13
    for f in range(nfr):
        a = 2 * math.pi * f / nfr + rng.uniform(-0.2, 0.2)
        L = h * rng.uniform(0.42, 0.55)
        droop = rng.uniform(0.9, 1.4)
        ca, sa = math.cos(a), math.sin(a)
        n = 12
        spine = []
        for i in range(n + 1):
            t = i / n
            d = L * t
            spine.append((tx + ca * d, ty + sa * d, tz + 0.6 + L * (0.35 * t - droop * 0.55 * t * t)))
        vs, fs = [], []
        for i, (sx, sy, sz) in enumerate(spine[1:], 1):
            t = i / n
            w = L * 0.28 * math.sin(math.pi * min(1.0, t * 1.1)) + 0.05
            for side in (-1, 1):
                o = len(vs)
                px, py = -sa * side, ca * side
                vs += [(sx, sy, sz), (spine[i - 1][0], spine[i - 1][1], spine[i - 1][2]),
                       (sx + px * w + ca * 0.25, sy + py * w + sa * 0.25, sz - w * 0.55)]
                fs.append((o, o + 1, o + 2))
        M.add(vs, fs, leaf_m)


# ------------------------------------------------------------------ 집 / 소품
def _M(cache, key, fn):
    if key not in cache:
        cache[key] = fn()
    return cache[key]


def mats():
    c = {}
    return dict(
        sand=sand_mat(), sand_dark=sand_mat("sd_sand2", "#c49a62", "#d6ad73"),
        adobe=[adobe_mat("sd_adobe0"), adobe_mat("sd_adobe1", "#d3a06c", "#e6bd8f"),
               adobe_mat("sd_adobe2", "#b97f52", "#cf9a6b"), adobe_mat("sd_adobe3", "#d9b48a", "#e8c9a2")],
        wood=wood_mat(), wood_dark=wood_mat("sd_wood2", "#4a2f1c", "#61402a", 1.6),
        brass=brass_mat(), stone=stone_mat(), cobble=stone_mat("sd_cobble", "#a08568", "#c4a884", 0.8),
        clay=clay_mat(), leaf=leaf_mat(), trunk=wood_mat("sd_trunk", "#6e5638", "#8f7453", 4.0),
        glass=glass_mat(), fall=falling_sand_mat(),
        dark=S.mat("sd_doorhole", "#1c120c", 0.9),
        cloth=[cloth_mat("sd_cloth0", "#b8463a", "#9c3a30"), cloth_mat("sd_cloth1", "#2f6f8f", "#28607b"),
               cloth_mat("sd_cloth2", "#e8dcc4", "#d6c8ae"), cloth_mat("sd_cloth3", "#c7902f", "#aa7a26")],
        fire=emit_mat("sd_fire", "#ffb25a", 6.0),
        lampglass=emit_mat("sd_lampglass", "#ffcf8a", 3.0),
    )


def round_house(m, x, y, r, h, yaw, rng, idx=0, door=True):
    """둥근 흙집: 손으로 빚은 원통 벽 + 낮은 돔 지붕 + 지붕 테두리 + 아치 문 + 나무 창틀 + 서까래."""
    ad = m["adobe"][idx % len(m["adobe"])]
    prof = [(r * 1.04, -0.3), (r * 1.03, 0.0), (r, 0.6), (r * 0.985, h * 0.5), (r * 0.97, h - 0.6), (r * 1.0, h - 0.2),
            (r * 1.06, h), (r * 1.05, h + 0.45), (r * 0.9, h + 0.5)]
    dome_h = r * 0.55
    for i in range(1, 8):
        t = i / 8
        prof.append((r * 0.9 * math.cos(t * math.pi / 2), h + 0.5 + dome_h * math.sin(t * math.pi / 2)))
    w = lathe("sd_house", prof, ad, sides=40, loc=(x, y, 0), wobble=0.12, seed=idx * 7.3, cap_top=True)
    subsurf(w, 1)
    a = math.radians(yaw)
    ca, sa = math.cos(a), math.sin(a)

    def on_wall(rr, ang, z):
        return (x + rr * math.cos(a + ang), y + rr * math.sin(a + ang), z)
    if door:      # 아치형 문: 어두운 홈 + 나무 문짝 + 문틀
        p = on_wall(r * 0.99, 0, 0)
        hole = blob_box("sd_doorway", (p[0], p[1], 1.9), (1.0, 2.6, 3.8), m["dark"], yaw=yaw, round_=0.4, wobble=0.0)
        dp = on_wall(r * 1.02, 0, 0)
        blob_box("sd_door", (dp[0], dp[1], 1.75), (0.22, 2.2, 3.5), m["wood_dark"], yaw=yaw, round_=0.08, wobble=0.0,
                 levels=0)
        for s in (-1, 1):
            fp = (dp[0] - sa * s * 1.3, dp[1] + ca * s * 1.3)
            blob_box("sd_doorframe", (fp[0], fp[1], 1.95), (0.5, 0.36, 3.9), m["wood"], yaw=yaw, round_=0.1,
                     wobble=0.03, seed=idx, levels=0)
        blob_box("sd_lintel", (dp[0], dp[1], 4.05), (0.55, 3.3, 0.45), m["wood"], yaw=yaw, round_=0.12, wobble=0.03,
                 seed=idx, levels=0)
    for wa in (-0.9, 0.95):     # 창문 2개
        wp = on_wall(r * 0.995, wa, h * 0.58)
        wy = yaw + math.degrees(wa)
        blob_box("sd_win", wp, (0.6, 1.3, 1.4), m["dark"], yaw=wy, round_=0.3, wobble=0.0, levels=0)
        fp = on_wall(r * 1.02, wa, h * 0.58)
        blob_box("sd_winsill", (fp[0], fp[1], fp[2] - 0.8), (0.5, 1.8, 0.22), m["wood"], yaw=wy, round_=0.08,
                 wobble=0.02, levels=0)
        blob_box("sd_wintop", (fp[0], fp[1], fp[2] + 0.8), (0.5, 1.8, 0.22), m["wood"], yaw=wy, round_=0.08,
                 wobble=0.02, levels=0)
    for k in range(6):          # 지붕 아래 튀어나온 서까래 (비가스)
        ang = 2 * math.pi * k / 6 + 0.3
        p0 = on_wall(r * 1.0, ang, h - 1.0)
        p1 = on_wall(r * 1.0 + 0.9, ang, h - 1.0)
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        c = lathe("sd_viga", [(0.2, 0), (0.22, 0.2), (0.2, 1.6), (0.17, 1.7)], m["wood"], sides=10,
                  loc=(0, 0, 0))
        c.location = (p0[0] - dx * 0.6, p0[1] - dy * 0.6, p0[2])
        c.rotation_euler = (math.radians(90), 0, math.atan2(dy, dx) - math.pi / 2)
    return w


def flat_house(m, x, y, sx, sy, h, yaw, rng, idx=0):
    """네모지만 모서리가 둥근 흙집 (2층 느낌, 지붕 테두리 + 서까래 + 차양)."""
    ad = m["adobe"][(idx + 1) % len(m["adobe"])]
    blob_box("sd_fhouse", (x, y, h / 2 - 0.3), (sx, sy, h + 0.6), ad, yaw=yaw, round_=0.9, wobble=0.18, seed=idx)
    blob_box("sd_fparapet", (x, y, h + 0.35), (sx + 0.3, sy + 0.3, 0.7), ad, yaw=yaw, round_=0.3, wobble=0.1,
             seed=idx + 1)
    a = math.radians(yaw)
    ca, sa = math.cos(a), math.sin(a)
    fx, fy = x + ca * (sx / 2), y + sa * (sx / 2)      # 정면 = 로컬 +x
    blob_box("sd_doorway", (fx, fy, 1.9), (0.7, 2.4, 3.8), m["dark"], yaw=yaw, round_=0.4, wobble=0.0, levels=1)
    blob_box("sd_door", (fx + ca * 0.12, fy + sa * 0.12, 1.75), (0.2, 2.0, 3.4), m["wood_dark"], yaw=yaw,
             round_=0.08, wobble=0.0, levels=0)
    # 천 차양 (늘어진 천: 가운데가 처짐)
    cl = m["cloth"][idx % len(m["cloth"])]
    vs, fs = [], []
    nx, ny = 6, 8
    for j in range(ny + 1):
        for i in range(nx + 1):
            u, v = i / nx, j / ny
            lx = 0.2 + u * 2.6
            ly = (v - 0.5) * 4.2
            lz = 4.8 - u * 0.9 - 0.35 * math.sin(math.pi * v) * u
            vs.append((fx + ca * lx - sa * ly, fy + sa * lx + ca * ly, lz))
    for j in range(ny):
        for i in range(nx):
            w = nx + 1
            fs.append((j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i))
    aw = _mesh_ob("sd_awning", vs, fs, cl)
    sol = aw.modifiers.new("sol", "SOLIDIFY")
    sol.thickness = 0.06
    for s in (-1, 1):           # 차양 받침 막대
        px, py = fx + ca * 2.7 - sa * s * 2.0, fy + sa * 2.7 + ca * s * 2.0
        lathe("sd_pole", [(0.12, 0), (0.1, 3.9), (0.13, 4.0)], m["wood"], sides=8, loc=(px, py, 0))
    for k in range(4):
        ly = (k - 1.5) * (sy / 4)
        px, py = fx - ca * 0.2 - sa * ly, fy - sa * 0.2 + ca * ly
        c = lathe("sd_viga", [(0.18, 0), (0.2, 0.2), (0.18, 1.4)], m["wood"], sides=10)
        c.location = (px, py, h - 0.9)
        c.rotation_euler = (math.radians(90), 0, a - math.pi / 2)


def pot(m, x, y, s=1.0, mat=None):
    """물 항아리 (선반으로 빚은 모양)."""
    prof = [(0.35, 0), (0.6, 0.15), (0.8, 0.6), (0.78, 1.0), (0.5, 1.35), (0.32, 1.5), (0.38, 1.62), (0.3, 1.65)]
    return lathe("sd_pot", [(r * s, z * s) for r, z in prof], mat or m["clay"], sides=24, loc=(x, y, 0),
                 wobble=0.03 * s, seed=x, cap_top=True)


def lamp_post(m, x, y, h=5.5, light_on=True, energy=120.0):
    """나무 기둥 + 황동 등불 (따뜻한 불빛)."""
    lathe("sd_lpost", [(0.28, 0), (0.24, 0.3), (0.18, h - 0.2), (0.22, h)], m["wood_dark"], sides=10, loc=(x, y, 0))
    lathe("sd_lamp", [(0.0, h), (0.35, h + 0.05), (0.42, h + 0.4), (0.38, h + 1.0), (0.2, h + 1.25),
                      (0.05, h + 1.45)], m["brass"], sides=16, loc=(x, y, 0))
    lathe("sd_lampg", [(0.3, h + 0.35), (0.33, h + 0.65), (0.3, h + 0.95)], m["lampglass"], sides=16, loc=(x, y, 0))
    if light_on:
        light((x, y, h + 0.7), "#ffb868", energy, radius=0.4)


def monument(m, x, y, label, yaw=0.0):
    """둥근 돌 기념비: 받침 + 둥근 돌판 + 새긴 글씨."""
    lathe("sd_mbase", [(2.4, 0), (2.4, 0.5), (2.1, 0.6), (2.0, 1.1), (1.7, 1.2)], m["stone"], sides=40,
          loc=(x, y, 0), wobble=0.04)
    disc = lathe("sd_mdisc", [(0.0, -0.45), (2.0, -0.45), (2.15, -0.3), (2.15, 0.3), (2.0, 0.45), (0.0, 0.45)],
                 m["stone"], sides=48, wobble=0.05)
    disc.location = (x, y, 3.4)
    disc.rotation_euler = (math.radians(90), 0, math.radians(yaw))
    a = math.radians(yaw)
    nx, ny = -math.sin(a), math.cos(a)
    carve = S.mat("sd_carve", "#4a3b2c", 0.95)
    for i, line in enumerate(label.split("\n")):
        text(line, (x + nx * 0.46, y + ny * 0.46, 3.85 - i * 0.95), 0.62, carve, rot=(90, 0, yaw + 180), extrude=0.03)

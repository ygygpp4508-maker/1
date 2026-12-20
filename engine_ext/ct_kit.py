# -*- coding: utf-8 -*-
"""16편 "저주로 고양이가 된 전설의 검사" 세트 공용 부품 (engine_ext, 2026-12). 전부 코드로 직접 모델링 (상업용 OK).

산골 대장간 마을: 돌길, 회벽 + 짙은 나무 뼈대 집, 짙은 청회색 판 지붕, 천막 노점, 물레방아, 뒤로 겹겹이 산과 눈 덮인
북쪽 봉우리. 실존 작품(영화·애니·게임)의 마을·건물 모양을 따르지 않은 오리지널 구성.
render/ 에 복사해서 setlib/ct_*.py 가 import 한다. import 되면 LOOKS 에 ct_ 룩을 등록한다.

반짝임(깜빡임) 방지 규칙 (코르소 12편~ 지시):
- 면이 같은 평면에서 겹치는 곳 없음: 붙이는 부품은 0.04 이상 띄우거나 몸통 안으로 파묻어 교차시킨다.
- 바닥에 놓는 판(웅덩이, 깔판)은 바닥보다 0.03~0.05 위, 아랫면은 바닥 아래로 파묻음.
- 박공 지붕은 판 두 장을 겹치지 않고 한 덩어리 프리즘으로 만든다 (끝면이 같은 평면에서 겹치지 않게).
- 가는 선·촘촘한 격자 무늬 없음 (돌길 이음매는 넓고 부드러운 어둠으로만). 반투명 재질 없음.
- 산의 눈은 따로 덮는 판이 아니라 재질 안에서 높이로 칠한다 (겹치는 면 없음).
그림자 가장자리 또렷하게 (해 각도 0.8도), 배경 흐림 최소, 블룸 낮게.
"""
import math
import os

import bpy
from mathutils import Euler, Vector

import sets as S
from sets import Batch, emit_mat, hexcol

FONT = os.path.join(S.ROOT, "assets", "fonts", "BlackHanSans-Regular.ttf")   # OFL
_DOF = ((18.0, 0.0), (10.0, 0.6), (5.5, 1.2))

# ------------------------------------------------------------------ looks
S.LOOKS["ct_day"] = dict(          # 맑은 산골 낮: 높은 파란 하늘, 흰 구름, 따뜻한 해
    exposure=0.1, sat=1.05, contrast=0.06, lift=(0.006, 0.006, 0.01),
    bloom=0.18, bloom_threshold=0.92, bloom_size=0.5,
    haze=dict(color="#c4d8ee", start=80.0, scale=320.0, max=0.5), dof=_DOF,
    sun=dict(energy=3.6, elev=46.0, az=-32.0, color="#fff2dc", angle=0.8),
    ambient=dict(color="#b8c8e2", strength=0.78),
    sky=[(0.0, "#e6f0f8"), (0.14, "#b8d8f4"), (0.5, "#6aaeea"), (1.0, "#3a7cd4")],
    clouds=[(0.4, "#e8eef6"), (0.8, "#ffffff")])
S.LOOKS["ct_rain"] = dict(         # 비 오는 저녁 (회상): 납빛 하늘, 차갑고 어둑, 처마 등불만 따뜻하게
    exposure=0.55, sat=0.82, contrast=0.08, lift=(0.004, 0.008, 0.018),
    bloom=0.26, bloom_threshold=0.86, bloom_size=0.5,
    haze=dict(color="#4a5466", start=18.0, scale=90.0, max=0.75), dof=_DOF,
    sun=dict(energy=0.9, elev=38.0, az=-20.0, color="#a8b4c8", angle=0.8),
    ambient=dict(color="#6a7488", strength=0.9), lights=1.0, night=True, rain=True, no_stars=True,
    sky=[(0.0, "#5a6274"), (0.3, "#3c4456"), (1.0, "#22283a")], clouds=[(0.4, "#3a4254"), (0.8, "#566074")])
S.LOOKS["ct_night_red"] = dict(    # 마왕의 밤: 핏빛 붉은 하늘, 붉은 달빛, 횃불
    exposure=0.5, sat=1.02, contrast=0.08, lift=(0.016, 0.0, 0.008),
    bloom=0.3, bloom_threshold=0.86, bloom_size=0.55,
    haze=dict(color="#3a1218", start=40.0, scale=170.0, max=0.68), dof=_DOF,
    sun=dict(energy=1.7, elev=36.0, az=20.0, color="#ff8a7a", angle=0.8),
    ambient=dict(color="#7a4a5a", strength=0.85), lights=1.0, night=True, red=True, no_stars=True,
    sky=[(0.0, "#c8402a"), (0.12, "#8a1e22"), (0.4, "#4a0e1a"), (1.0, "#180610")],
    clouds=[(0.4, "#5a1420"), (0.8, "#a8302a")])
S.LOOKS["ct_forge_night"] = dict(  # 대장간 안 밤: 화덕 주황 불빛 + 창으로 드는 푸른 달빛
    exposure=0.55, sat=1.04, contrast=0.07, lift=(0.008, 0.004, 0.012),
    bloom=0.3, bloom_threshold=0.86, bloom_size=0.5, haze=None, dof=_DOF,
    sun=dict(energy=0.0, elev=50.0, az=-30.0, color="#ffffff", angle=0.8, shadow=False),
    ambient=dict(color="#6a5a6a", strength=0.75), lights=1.0, night=True, forge=True, no_stars=True,
    sky=[(0.0, "#141420"), (1.0, "#0a0a14")], clouds=[(0.5, "#141420"), (0.75, "#141420")])
S.LOOKS["ct_forge_day"] = dict(S.LOOKS["ct_forge_night"], night=False,   # 대장간 안 낮 (창으로 드는 햇빛 + 화덕)
                               exposure=0.4, ambient=dict(color="#d8c8b4", strength=0.85))
S.LOOKS["ct_dawn"] = dict(         # 새벽 햇살 (결말): 분홍-금빛 하늘, 낮고 따뜻한 해, 긴 그림자
    exposure=0.18, sat=1.04, contrast=0.06, lift=(0.01, 0.004, 0.008),
    bloom=0.26, bloom_threshold=0.88, bloom_size=0.55,
    haze=dict(color="#f0c8a8", start=50.0, scale=200.0, max=0.66), dof=_DOF,
    sun=dict(energy=3.0, elev=12.0, az=-62.0, color="#ffc890", angle=0.8),
    ambient=dict(color="#b0a0c0", strength=0.76),
    sky=[(0.0, "#ffd8a0"), (0.1, "#f8b49a"), (0.32, "#b8a0c8"), (0.7, "#6a88c4"), (1.0, "#3a5aa0")],
    clouds=[(0.4, "#e8a898"), (0.8, "#fff0d8")])

CT_LOOKS = ("ct_day", "ct_rain", "ct_night_red", "ct_forge_night", "ct_forge_day", "ct_dawn")


# ------------------------------------------------------------------ materials (이름으로 한 번만 만듦)
def _c(name, fn):
    m = bpy.data.materials.get(name)
    return m if m is not None else fn()


def M(name, color, rough=0.7, spec=0.3):
    return _c(name, lambda: S.mat(name, color, rough, spec=spec))


def N(name, c1, c2, scale=8.0, rough=0.85, bump=0.04, detail=2.0):
    return _c(name, lambda: S._noise_mat(name, c1, c2, scale=scale, rough=rough, bump=bump, detail=detail))


def glow(color, strength=3.0):
    n = "ct_glow_%s_%d" % (color.strip("#"), int(strength * 10))
    return _c(n, lambda: emit_mat(n, color, strength))


def lamp(lk, color="#ffc878", strength=4.0):
    """밤에는 빛나는 등, 낮에는 꺼진 등 (같은 모양)."""
    if lk.get("night"):
        return glow(color, strength)
    return M("ct_lamp_off_%s" % color.strip("#"), color, 0.4)


def cobble(name="ct_cobble", c1="#a09a90", c2="#b6b0a4", edge="#847e76", cell=1.15, rough=0.85, wet=False):
    """돌길: 돌 하나하나 색이 조금씩 다르고, 이음매는 넓고 부드러운 어둠 (가는 선 없음 -> 반짝임 없음)."""
    def mk():
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        b = nt.nodes["Principled BSDF"]
        b.inputs["Roughness"].default_value = rough
        try:
            b.inputs["Specular IOR Level"].default_value = 0.5 if wet else 0.25
        except KeyError:
            pass
        L = nt.links.new
        tc = nt.nodes.new("ShaderNodeTexCoord")
        vo = nt.nodes.new("ShaderNodeTexVoronoi")
        vo.inputs["Scale"].default_value = 1.0 / cell
        vo.inputs["Randomness"].default_value = 0.85
        L(tc.outputs["Object"], vo.inputs["Vector"])
        ve = nt.nodes.new("ShaderNodeTexVoronoi")
        ve.feature = "DISTANCE_TO_EDGE"
        ve.inputs["Scale"].default_value = 1.0 / cell
        ve.inputs["Randomness"].default_value = 0.85
        L(tc.outputs["Object"], ve.inputs["Vector"])
        r1 = nt.nodes.new("ShaderNodeValToRGB")          # 돌마다 색
        r1.color_ramp.elements[0].color = hexcol(c1)
        r1.color_ramp.elements[1].color = hexcol(c2)
        sep = nt.nodes.new("ShaderNodeSeparateColor")
        L(vo.outputs["Color"], sep.inputs[0])
        L(sep.outputs[0], r1.inputs[0])
        r2 = nt.nodes.new("ShaderNodeValToRGB")          # 이음매: 넓고 부드러운 어둠
        r2.color_ramp.elements[0].position = 0.0
        r2.color_ramp.elements[0].color = (1, 1, 1, 1)
        r2.color_ramp.elements[1].position = 0.12
        r2.color_ramp.elements[1].color = (0, 0, 0, 1)
        L(ve.outputs["Distance"], r2.inputs[0])
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.inputs[0].default_value = 0.5
        L(r2.outputs[0], mix.inputs[0])
        L(r1.outputs[0], mix.inputs[6])
        mix.inputs[7].default_value = hexcol(edge)
        L(mix.outputs[2], b.inputs["Base Color"])
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = 0.15
        bp.inputs["Distance"].default_value = 0.05
        bp.invert = True
        L(r2.outputs[0], bp.inputs["Height"])
        L(bp.outputs["Normal"], b.inputs["Normal"])
        return m
    return _c(name, mk)


def mountain_mat(name="ct_mount", low="#4e6a48", mid="#6a6a70", snow="#eef2f8", z_rock=40.0, z_snow=95.0):
    """산: 아래 초록 숲빛 -> 바위 회색 -> 높은 곳 눈 (높이로 칠함, 덮는 판 없음)."""
    def mk():
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        b = nt.nodes["Principled BSDF"]
        b.inputs["Roughness"].default_value = 0.95
        L = nt.links.new
        geo = nt.nodes.new("ShaderNodeNewGeometry")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        L(geo.outputs["Position"], sep.inputs[0])
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 0.05
        nz.inputs["Detail"].default_value = 3.0
        L(geo.outputs["Position"], nz.inputs["Vector"])
        mn = nt.nodes.new("ShaderNodeMath")
        mn.operation = "MULTIPLY_ADD"
        L(nz.outputs["Fac"], mn.inputs[0])
        mn.inputs[1].default_value = 30.0
        L(sep.outputs["Z"], mn.inputs[2])
        mr = nt.nodes.new("ShaderNodeMapRange")
        mr.inputs["From Min"].default_value = 0.0
        mr.inputs["From Max"].default_value = z_snow + 15.0
        L(mn.outputs[0], mr.inputs["Value"])
        rp = nt.nodes.new("ShaderNodeValToRGB")
        cr = rp.color_ramp
        cr.elements[0].position = 0.0
        cr.elements[0].color = hexcol(low)
        cr.elements[1].position = min(0.98, (z_snow + 15.0 - 4.0) / (z_snow + 15.0))
        cr.elements[1].color = hexcol(snow)
        e = cr.elements.new(min(0.9, (z_rock + 15.0) / (z_snow + 15.0)))
        e.color = hexcol(mid)
        e = cr.elements.new(min(0.95, (z_snow + 15.0 - 6.0) / (z_snow + 15.0)))
        e.color = hexcol(mid)
        L(mr.outputs[0], rp.inputs[0])
        L(rp.outputs[0], b.inputs["Base Color"])
        return m
    return _c(name, mk)


def mats():
    return dict(
        wood=N("ct_wood", "#7a5234", "#86603e", 10.0, 0.75, 0.05),
        wood_dark=N("ct_woodd", "#4a3022", "#54382a", 10.0, 0.8, 0.04),
        wood_old=N("ct_woodo", "#6a5444", "#786252", 9.0, 0.85, 0.05),
        plaster=N("ct_plaster", "#e8dcc4", "#ded0b6", 5.0, 0.9, 0.02),
        stone=N("ct_stone", "#8a8680", "#9a958c", 4.0, 0.9, 0.1, 3.0),
        stone_dark=N("ct_stoned", "#4e4c50", "#5a585c", 4.0, 0.9, 0.12, 3.0),
        roof=N("ct_roof", "#3e4a58", "#465464", 6.0, 0.7, 0.03),
        roof_brown=N("ct_roofb", "#6a4232", "#744a38", 6.0, 0.75, 0.03),
        iron=M("ct_iron", "#3e4048", 0.35, 0.5),
        iron_dark=M("ct_irond", "#26272c", 0.45, 0.45),
        brass=M("ct_brass", "#b08a40", 0.35, 0.5),
        rock=N("ct_rock", "#6e6a68", "#7c7874", 4.0, 0.92, 0.12, 3.0),
        rock_dark=N("ct_rockd", "#3a383e", "#44424a", 4.0, 0.92, 0.14, 3.0),
        grass=N("ct_grass", "#5a8a42", "#68984c", 10.0, 0.95, 0.05),
        dirt=N("ct_dirt", "#8a6c4c", "#967858", 8.0, 0.95, 0.04),
        leaf=M("ct_pine", "#2e5a3a", 0.9),
        leaf2=M("ct_pine2", "#386a42", 0.9),
        trunk=M("ct_trunk", "#5a3e2a", 0.9),
    )


# ------------------------------------------------------------------ geometry helpers
def ball(B, c, rx, ry, rz, material, seg=16, rings=9, jitter=0.0, seed=0):
    """둥근 덩어리 (타원체). jitter: 울퉁불퉁 (바위)."""
    import random
    rnd = random.Random(seed)
    vs, fs = B.parts.setdefault(material, ([], []))
    o = len(vs)
    vs.append((c[0], c[1], c[2] - rz))
    for i in range(1, rings):
        th = math.pi * i / rings
        z, r = -math.cos(th), math.sin(th)
        for k in range(seg):
            a = 2 * math.pi * k / seg
            j = 1.0 + (rnd.uniform(-jitter, jitter) if jitter else 0.0)
            vs.append((c[0] + rx * r * math.cos(a) * j, c[1] + ry * r * math.sin(a) * j, c[2] + rz * z * j))
    vs.append((c[0], c[1], c[2] + rz))
    top = len(vs) - 1
    for k in range(seg):
        fs.append((o, o + 1 + (k + 1) % seg, o + 1 + k))
    for i in range(rings - 2):
        b0 = o + 1 + i * seg
        b1 = b0 + seg
        for k in range(seg):
            k2 = (k + 1) % seg
            fs.append((b0 + k, b0 + k2, b1 + k2, b1 + k))
    last = o + 1 + (rings - 2) * seg
    for k in range(seg):
        fs.append((last + k, last + (k + 1) % seg, top))


def obox(B, center, size, material, rot=(0.0, 0.0, 0.0)):
    """아무 방향으로나 돌린 상자 (rot: 도 단위 XYZ 오일러)."""
    R = Euler(tuple(math.radians(a) for a in rot), "XYZ").to_matrix()
    sx, sy, sz = size[0] / 2, size[1] / 2, size[2] / 2
    vs, fs = B.parts.setdefault(material, ([], []))
    o = len(vs)
    for p in ((-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz),
              (-sx, -sy, sz), (sx, -sy, sz), (sx, sy, sz), (-sx, sy, sz)):
        v = R @ Vector(p)
        vs.append((center[0] + v.x, center[1] + v.y, center[2] + v.z))
    for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
        fs.append(tuple(o + i for i in f))


def ocyl(B, center, r, length, material, rot=(0.0, 0.0, 0.0), sides=12, r1=None):
    """아무 방향 원기둥 (가운데 기준, 길이는 local z)."""
    R = Euler(tuple(math.radians(a) for a in rot), "XYZ").to_matrix()
    r1 = r if r1 is None else r1
    vs, fs = B.parts.setdefault(material, ([], []))
    o = len(vs)
    for (rr, z) in ((r, -length / 2), (r1, length / 2)):
        for k in range(sides):
            a = 2 * math.pi * k / sides
            v = R @ Vector((rr * math.cos(a), rr * math.sin(a), z))
            vs.append((center[0] + v.x, center[1] + v.y, center[2] + v.z))
    for k in range(sides):
        k2 = (k + 1) % sides
        fs.append((o + k, o + k2, o + sides + k2, o + sides + k))
    fs.append(tuple(o + sides + k for k in range(sides)))
    fs.append(tuple(o + k for k in reversed(range(sides))))


def prism(B, x, y, yaw, prof, b0, b1, material, z0=0.0):
    """옆모습 다각형 prof [(a, z), ...] (반시계) 를 local b 축으로 b0..b1 밀어낸 덩어리. a = 집 폭 방향, b = 깊이."""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    vs, fs = B.parts.setdefault(material, ([], []))
    o = len(vs)
    n = len(prof)
    for bb in (b0, b1):
        for (a, z) in prof:
            vs.append((x + a * c - bb * s, y + a * s + bb * c, z0 + z))
    fs.append(tuple(o + k for k in range(n)))
    fs.append(tuple(o + n + k for k in reversed(range(n))))
    for k in range(n):
        k2 = (k + 1) % n
        fs.append((o + k2, o + k, o + n + k, o + n + k2))


def mountain(B, x, y, r, h, material, rng, sides=11, rings=5, rough=0.18, sharp=1.15):
    """울퉁불퉁한 산 하나 (밑면은 땅 아래)."""
    vs, fs = B.parts.setdefault(material, ([], []))
    o = len(vs)
    ph = [rng.uniform(0, 6.28) for _ in range(3)]
    for i in range(rings):
        t = i / rings
        z = -h * 0.08 + (h * 1.08) * t
        rr = r * (1 - t) ** sharp
        for k in range(sides):
            a = 2 * math.pi * k / sides
            w = 1.0 + rough * (math.sin(3 * a + ph[0] + i) * 0.6 + math.sin(5 * a + ph[1]) * 0.4) + rng.uniform(-rough, rough) * 0.5
            vs.append((x + rr * w * math.cos(a), y + rr * w * math.sin(a), z))
    vs.append((x + rng.uniform(-r, r) * 0.06, y, h))
    top = len(vs) - 1
    for i in range(rings - 1):
        for k in range(sides):
            k2 = (k + 1) % sides
            a0, a1 = o + i * sides, o + (i + 1) * sides
            fs.append((a0 + k, a0 + k2, a1 + k2, a1 + k))
    last = o + (rings - 1) * sides
    for k in range(sides):
        fs.append((last + k, last + (k + 1) % sides, top))
    fs.append(tuple(o + k for k in reversed(range(sides))))


def text(body, loc, size, color, emit=0.0, yaw=0.0, extrude=0.05, name="ct_txt"):
    """한글 글씨 (Black Han Sans, OFL). 기본은 +y(카메라) 쪽을 봄. 판 앞면에서 0.06 이상 띄워 놓을 것."""
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.size = size
    cu.extrude = extrude
    cu.align_x = "CENTER"
    cu.align_y = "CENTER"
    try:
        cu.font = bpy.data.fonts.load(FONT, check_existing=True)
    except Exception:
        pass
    ob = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = (math.radians(90), 0, math.radians(180 + yaw))
    mn = "ct_txt_%s_%d" % (color.strip("#"), int(emit * 10))
    ob.data.materials.append(glow(color, emit) if emit else M(mn, color, 0.6))
    return ob


def build(B, shadows=True):
    """Batch.build + 면 방향 바로잡기 (직접 만든 프리즘·산의 면이 뒤집혀 어둡게 보이지 않게)."""
    import bmesh
    obs = B.build(shadows=shadows)
    for ob in obs:
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(ob.data)
        bm.free()
    return obs


def lights(pts, color=(1.0, 0.66, 0.36), radius=0.3, shadow=False):
    out = []
    for p in pts:
        L = bpy.data.lights.new("ct_light", "POINT")
        L.energy = p[3] if len(p) > 3 else 150.0
        L.color = color
        L.shadow_soft_size = radius
        L.use_shadow = shadow
        ob = S._link(bpy.data.objects.new("ct_light", L))
        ob.location = p[:3]
        out.append(ob)
    return out


def spot(loc, target, color, energy, size=45.0, radius=0.3, shadow=True):
    L = bpy.data.lights.new("ct_spot", "SPOT")
    L.energy = energy
    L.spot_size = math.radians(size)
    L.spot_blend = 0.4
    L.color = color
    L.shadow_soft_size = radius
    L.use_shadow = shadow
    ob = S._link(bpy.data.objects.new("ct_spot", L))
    ob.location = loc
    ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return ob


# ------------------------------------------------------------------ 마을 부품
def house(B, x, y, yaw, w=8.0, d=6.5, h=4.4, roof="roof", lk=None, lp=None, door=True, m=None, pitch=0.55,
          chimney=False):
    """산골 집: 돌 밑단 + 회벽 + 짙은 나무 뼈대, 박공 지붕(한 덩어리 프리즘, 처마 길게), 덧창, 나무 문.
    정면(창·문)은 local +b: yaw=0 이면 +y 를 봄, yaw=90 이면 -x, yaw=-90 이면 +x, yaw=180 이면 -y."""
    lk = lk or {}
    m = m or mats()
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

    def P(a, b, z):
        return (x + a * c - b * s, y + a * s + b * c, z)
    rise = w / 2 * pitch
    # 돌 밑단 (0.9), 벽 (밑단 위), 박공벽 (벽 위 삼각, 지붕 판 속으로 0.15 파묻힘)
    B.box(P(0, 0, 0.4), (w + 0.3, d + 0.3, 1.0), m["stone"], yaw)
    B.box(P(0, 0, (h + 0.9) / 2), (w, d, h - 0.9 + 0.02), m["plaster"], yaw)
    prism(B, x, y, yaw, [(-w / 2, h + 0.01), (w / 2, h + 0.01), (0.0, h + rise + 0.12)], -d / 2, d / 2, m["plaster"])
    # 지붕: 두께 0.35 의 ∧ 프리즘 (처마 0.8, 앞뒤 0.6 더 나옴)
    ov, t = 0.8, 0.35
    ax = w / 2 + ov
    zl = h - ov * pitch
    prof = [(-ax, zl), (0.0, h + rise), (ax, zl), (ax, zl + t), (0.0, h + rise + t / math.cos(math.atan(pitch))),
            (-ax, zl + t)]
    prism(B, x, y, yaw, [(a, z) for (a, z) in prof], -d / 2 - 0.6, d / 2 + 0.6, m[roof])
    # 용마루 (지붕 꼭대기 위로 0.1 솟음, 지붕 면과 교차)
    B.box(P(0, 0, h + rise + t + 0.05), (0.5, d + 1.3, 0.3), m["wood_dark"], yaw)
    # 나무 뼈대: 모서리 기둥(벽 밖으로 0.06), 가운데 가로대 (벽 앞 0.06)
    for sa in (-1, 1):
        for sb in (-1, 1):
            B.box(P(sa * (w / 2 - 0.12), sb * (d / 2 - 0.12), (h + 0.7) / 2), (0.36, 0.36, h - 0.7), m["wood_dark"], yaw)
    for sb in (-1, 1):
        B.box(P(0, sb * (d / 2 + 0.06), h - 0.15), (w - 0.1, 0.24, 0.3), m["wood_dark"], yaw)
    # 창 + 덧창 (정면 = +b 쪽)
    win = lamp(lk, "#ffc878", 2.2) if lk.get("night") else M("ct_win", "#3a4656", 0.3)
    fb = d / 2
    big = w > 6.5
    for a in ((-w * 0.3, w * 0.3) if big else (-w * 0.3,)):
        B.box(P(a, fb + 0.04, 3.4), (1.2, 0.2, 1.0), win, yaw)                  # 창 (벽 앞 0.06)
        for sd in (-1, 1):
            B.box(P(a + sd * 0.95, fb + 0.1, 3.4), (0.62, 0.16, 1.2), m["wood"], yaw)   # 덧창 (창보다 앞)
        B.box(P(a, fb + 0.14, 2.78), (1.6, 0.3, 0.16), m["wood_dark"], yaw)     # 창턱
        if lp is not None and lk.get("night"):
            lp.append(P(a, fb + 1.2, 3.4) + (30.0,))
    if door:
        dx = 0.0 if big else w * 0.2
        B.box(P(dx, fb + 0.04, 1.6), (1.5, 0.2, 2.4), m["wood_dark"], yaw)
        B.box(P(dx, fb + 0.1, 2.9), (1.9, 0.2, 0.22), m["wood"], yaw)
        B.box(P(dx + 0.45, fb + 0.18, 1.5), (0.14, 0.1, 0.14), m["brass"], yaw)
    if chimney:
        B.box(P(w * 0.25, -d * 0.15, h + rise * 0.6), (0.9, 0.9, rise + 1.8), m["stone"], yaw)


def pine(B, x, y, s, m, rot=0.0, z0=0.0):
    """산골 소나무 (층층 원뿔 3단, 각 단은 아래 단 속에서 시작). z0: 비탈 위 밑동 높이."""
    B.cone((x, y, z0 - 0.1 - (1.2 if z0 else 0.0)), 0.35 * s, 0.25 * s, 2.4 * s + (1.2 if z0 else 0.0), m["trunk"], sides=7, rot=rot)
    lf = m["leaf"] if int(abs(x * 3 + y)) % 2 else m["leaf2"]
    for (z, r, hh) in ((1.6, 2.3, 3.0), (3.2, 1.8, 2.6), (4.6, 1.2, 2.2)):
        B.cone((x, y, z0 + z * s), r * s, 0.0, hh * s, lf, sides=8, rot=rot + z)


def rock(B, x, y, r, m, z=0.0, seed=0, flat=0.7, dark=False):
    ball(B, (x, y, z + r * flat * 0.35), r, r * 0.85, r * flat, m["rock_dark" if dark else "rock"], seg=9, rings=6,
         jitter=0.12, seed=seed)


def fence(B, x0, y0, x1, y1, m, h=1.4, step=2.0):
    L = math.hypot(x1 - x0, y1 - y0)
    n = max(1, int(L / step))
    yaw = math.degrees(math.atan2(y1 - y0, x1 - x0))
    for k in range(n + 1):
        t = k / n
        B.box((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, h / 2 - 0.1), (0.28, 0.28, h + 0.2), m["wood_dark"])
    for z in (h * 0.45, h * 0.85):
        B.box(((x0 + x1) / 2, (y0 + y1) / 2, z), (L, 0.14, 0.18), m["wood"], yaw)   # 가로대는 기둥(0.28) 속을 지남


def palisade(B, x0, y0, x1, y1, m, h=5.0, r=0.36, rng=None):
    """통나무 울타리: 끝이 뾰족한 통나무를 촘촘히 (서로 0.04 겹쳐 교차)."""
    L = math.hypot(x1 - x0, y1 - y0)
    n = max(1, int(L / (2 * r - 0.04)))
    for k in range(n + 1):
        t = k / n
        hh = h + (rng.uniform(-0.35, 0.35) if rng else 0.0)
        px, py = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
        B.cone((px, py, -0.2), r, r * 0.96, hh, m["wood_old"] if k % 3 else m["wood"], sides=8, rot=k * 0.7)
        B.cone((px, py, hh - 0.21), r * 0.96, 0.0, 0.9, m["wood_old"] if k % 3 else m["wood"], sides=8, rot=k * 0.7)
    yaw = math.degrees(math.atan2(y1 - y0, x1 - x0))
    for z in (1.2, h - 1.0):   # 가로 묶음대 (통나무 앞 +, 통나무 속을 지남)
        nx, ny = -math.sin(math.radians(yaw)), math.cos(math.radians(yaw))
        B.box(((x0 + x1) / 2 + nx * r * 0.7, (y0 + y1) / 2 + ny * r * 0.7, z), (L, 0.3, 0.3), m["wood_dark"], yaw)


def torch_post(B, x, y, lk, lp=None, h=3.4, m=None):
    """세워 두는 횃불 (나무 기둥 + 쇠 바구니 + 불꽃). 불꽃은 단단한 발광 덩어리 (반투명 없음)."""
    m = m or mats()
    B.cone((x, y, -0.1), 0.2, 0.15, h, m["wood_dark"], sides=8)
    B.cone((x, y, h - 0.1), 0.24, 0.42, 0.5, m["iron_dark"], sides=8)
    fl = glow("#ffa040", 5.0) if lk.get("night") or lk.get("torch") else glow("#ffb050", 3.0)
    B.cone((x, y, h + 0.25), 0.34, 0.0, 0.9, fl, sides=8)
    B.cone((x, y, h + 0.35), 0.2, 0.0, 1.05, glow("#ffe090", 6.0), sides=6, rot=0.3)
    if lp is not None:
        lp.append((x, y, h + 1.2, 160.0))


def wall_torch(B, x, y, z, nx, ny, lk, lp=None, m=None):
    """벽에 붙은 횃불 (벽 면에서 0.06 이상 띄운 받침)."""
    m = m or mats()
    B.box((x + nx * 0.1, y + ny * 0.1, z - 0.3), (0.2 + abs(ny) * 0.2, 0.2 + abs(nx) * 0.2, 0.5), m["iron_dark"])
    B.box((x + nx * 0.4, y + ny * 0.4, z), (0.16, 0.16, 0.7), m["wood_dark"])
    B.cone((x + nx * 0.4, y + ny * 0.4, z + 0.32), 0.18, 0.0, 0.6, glow("#ffa040", 5.0), sides=7)
    if lp is not None:
        lp.append((x + nx * 1.0, y + ny * 1.0, z + 0.6, 110.0))


def crate(B, x, y, s, m, yaw=0.0, z=0.0):
    B.box((x, y, z + s / 2 - 0.05), (s, s, s), m["wood"], yaw)
    B.box((x, y, z + s / 2 - 0.05), (s + 0.08, s * 0.22, s + 0.08), m["wood_dark"], yaw)


def barrel(B, x, y, m, r=0.6, h=1.4, z=0.0):
    B.cone((x, y, z - 0.05), r, r, h, m["wood"], sides=14)
    for zz in (0.25, h - 0.35):
        B.cone((x, y, z + zz), r + 0.05, r + 0.05, 0.12, m["iron_dark"], sides=14)


def sack(B, x, y, m, s=1.0, col="#c8b088"):
    mm = M("ct_sack_%s" % col.strip("#"), col, 0.95)
    ball(B, (x, y, 0.45 * s), 0.55 * s, 0.5 * s, 0.55 * s, mm, seg=10, rings=7)
    ball(B, (x, y, 0.98 * s), 0.18 * s, 0.18 * s, 0.14 * s, mm, seg=8, rings=5)


def pot(B, x, y, m, s=1.0, col="#8a5a3a", z=0.0):
    mm = M("ct_pot_%s" % col.strip("#"), col, 0.6)
    ball(B, (x, y, z + 0.5 * s), 0.5 * s, 0.5 * s, 0.52 * s, mm, seg=12, rings=8)
    B.cone((x, y, z + 0.9 * s), 0.26 * s, 0.32 * s, 0.25 * s, mm, sides=12)


def stall(B, x, y, yaw, m, cloth="#c84a3a", cloth2="#f0e4c8", goods="veg", w=4.2, d=1.8, top=2.4, rng=None):
    """천막 노점: 나무 매대 + 네 기둥 + 기울어진 줄무늬 천막 (줄은 굵게 0.7) + 앞 늘어진 천 + 물건."""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

    def P(a, b, z):
        return (x + a * c - b * s, y + a * s + b * c, z)
    B.box(P(0, 0, (top - 0.12) / 2 - 0.05), (w - 0.2, d - 0.2, top - 0.12 + 0.1), m["wood"], yaw)
    B.box(P(0, 0, top - 0.06), (w, d, 0.12), m["wood_dark"], yaw)                     # 윗판 (윗면 = top)
    for (sa, sb) in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        hh = 4.66 if sb < 0 else 4.15         # 기둥 끝은 천막 판 두께 속에 묻힘
        B.box(P(sa * (w / 2 + 0.15), sb * (d / 2 + 0.5), hh / 2 - 0.1), (0.22, 0.22, hh + 0.2), m["wood_dark"], yaw)
    # 천막: 줄 하나하나 기울어진 판 (서로 옆면만 닿음 -> 0.02 겹쳐 교차, 윗면 같은 평면 아님: 번갈아 0.04 높낮이)
    n = max(3, int((w + 0.8) / 0.7))
    sw = (w + 0.8) / n
    ang = math.degrees(math.atan2(0.6, d + 1.4))
    for k in range(n):
        a = -(w + 0.8) / 2 + sw * (k + 0.5)
        col = cloth if k % 2 == 0 else cloth2
        mm = M("ct_cloth_%s" % col.strip("#"), col, 0.8)
        dz = 0.04 if k % 2 else 0.0
        obox(B, P(a, 0, 4.4 + dz), (sw, d + 1.6, 0.12), mm, rot=(-ang, 0, yaw))
        obox(B, P(a, d / 2 + 0.78 + dz, 3.95), (sw, 0.1, 0.55), mm, rot=(0, 0, yaw))  # 앞 늘어진 천 (번갈아 0.04 앞뒤)
    # 물건
    if rng is None:
        import random
        rng = random.Random(int(x * 13 + y * 7))
    if goods == "veg":
        for k in range(6):
            col = ("#d86a2a", "#8ab43a", "#c8382a", "#e8c040")[k % 4]
            ball(B, P(-w / 2 + 0.6 + k * (w - 1.2) / 5, rng.uniform(-0.3, 0.3), top + 0.22), 0.26, 0.26, 0.22,
                 M("ct_veg_%s" % col.strip("#"), col, 0.6), seg=10, rings=6)
        B.box(P(-w / 4, -0.2, top + 0.2), (1.2, 0.8, 0.3), m["wood_old"], yaw)
    elif goods == "cloth":
        for k in range(4):
            col = ("#5a7ac8", "#c86aa0", "#e8c060", "#6aa878")[k]
            ocyl(B, P(-w / 2 + 0.7 + k * (w - 1.4) / 3, 0, top + 0.3), 0.28, d - 0.4, M("ct_bolt_%s" % col.strip("#"), col, 0.8),
                 rot=(90, 0, yaw), sides=10)
    elif goods == "pots":
        for k in range(4):
            pot(B, *P(-w / 2 + 0.7 + k * (w - 1.4) / 3, 0, 0)[:2], m, 0.55, ("#8a5a3a", "#5a6a8a", "#a8744a", "#6a4a3a")[k], z=top)
    elif goods == "bread":
        for k in range(7):
            ball(B, P(-w / 2 + 0.5 + k * (w - 1.0) / 6, rng.uniform(-0.3, 0.3), top + 0.16), 0.32, 0.22, 0.18,
                 M("ct_bread", "#c88a48", 0.8), seg=10, rings=6)


def waterwheel(B, x, y, yaw, m, r=3.4, wdt=1.2, rot=8.0):
    """물레방아 바퀴: 굵은 테 두 개 + 바큇살 + 물받이 판 (축은 local a 방향, yaw 로 돌림)."""
    hub = (x, y, r + 0.3)
    # 테: 짧은 상자들을 둥글게
    n = 16
    for side in (-1, 1):
        for k in range(n):
            a = 360.0 * k / n + rot
            ar = math.radians(a)
            off = side * wdt / 2
            cx = x + off * math.cos(math.radians(yaw))
            cy = y + off * math.sin(math.radians(yaw))
            # 바퀴 평면은 local (b, z): b = (-sin yaw, cos yaw)
            bx, by = -math.sin(math.radians(yaw)), math.cos(math.radians(yaw))
            px, py, pz = cx + bx * r * math.cos(ar), cy + by * r * math.cos(ar), hub[2] + r * math.sin(ar)
            obox(B, (px, py, pz), (0.22, 2 * math.pi * r / n + 0.06, 0.32), m["wood_dark"], rot=(a + 90, 0, yaw))
            if k % 2 == 0:   # 바큇살 (테 안쪽으로)
                qx, qy, qz = cx + bx * r * 0.5 * math.cos(ar), cy + by * r * 0.5 * math.cos(ar), hub[2] + r * 0.5 * math.sin(ar)
                obox(B, (qx, qy, qz), (0.16, 0.18, r), m["wood"], rot=(a - 90, 0, yaw))
    # 물받이 판 (두 테 사이를 가로지름, 테 바깥쪽)
    bx, by = -math.sin(math.radians(yaw)), math.cos(math.radians(yaw))
    for k in range(n):
        a = 360.0 * (k + 0.5) / n + rot
        ar = math.radians(a)
        px, py, pz = x + bx * (r + 0.1) * math.cos(ar), y + by * (r + 0.1) * math.cos(ar), hub[2] + (r + 0.1) * math.sin(ar)
        obox(B, (px, py, pz), (wdt + 0.3, 0.8, 0.12), m["wood"], rot=(a, 0, yaw))
    ocyl(B, hub, 0.45, wdt + 1.6, m["iron_dark"], rot=(0, 90, yaw), sides=12)


def far_mountains(B, rng, m_far, y0=-160.0, span=600.0, n=14, rmin=60, rmax=95, hmin=45, hmax=85, x0=0.0):
    for k in range(n):
        x = x0 - span / 2 + k * span / (n - 1) + rng.uniform(-12, 12)
        r = rng.uniform(rmin, rmax)
        mountain(B, x, y0 - rng.uniform(0, 60), r, rng.uniform(hmin, hmax), m_far, rng)

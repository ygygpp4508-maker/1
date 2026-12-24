# -*- coding: utf-8 -*-
"""17편 "들어온 손님은 7명, 나간 손님은 6명 (편의점 알바의 밤샘 추리)" 공용 부품 (engine_ext, 2026-12). 전부 코드로 직접 모델링 (상업용 OK).

가상의 작은 편의점 "24 밤별마트": 남색 + 크림 + 별빛 노랑 (실제 편의점 브랜드의 색 조합·로고·간판·유니폼과 닮지 않게).
render/ 에 복사해서 setlib/cv_*.py 가 import 한다. import 되면 LOOKS 에 cv_ 룩을 등록한다.

룩
- cv_store      형광등 밝은 새벽 실내. 창밖은 어두운 남색 비 오는 밤 (젖은 길 반사).
- cv_store_dim  비상벨 뒤 긴장: 천장 등 일부만, 조금 어둡고 차갑게.
- cv_cold       냉장 창고: 하얀 푸른 빛.
- cv_rain       비 오는 밤 골목: 젖은 바닥 반사, 간판·네온.
- cv_police     경찰차 도착: 빨강·파랑 빛이 부드럽게 번갈아 비침 (깜빡임 아님, 1.2초 주기 사인 곡선). 실내·골목 모두 씀.
- cv_clear      비 갠 다음 날 밤: 마른 길, 맑은 남색 하늘과 큰 별.
- 키: wet(젖은 바닥), police(경광 빛), dim(어둡게). 룩 이름 + 키 로 켤 수 있음 (예: cv_store+police).

반짝임(깜빡임) 방지 규칙:
- 면이 같은 평면에서 겹치는 곳 없음: 붙이는 부품은 0.04 이상 띄우거나, 아예 몸통 안으로 파묻어 교차시킨다.
- 바닥에 서는 것은 z -0.1 부터 시작해 바닥면과 겹치는 아랫면이 없게 한다.
- 가는 선·촘촘한 격자 무늬·아주 작은 점 없음. 물웅덩이는 지오메트리가 아닌 바닥 재질의 큰 얼룩(거칠기)으로만.
- 반투명 재질 없음: 유리는 틀만 있고 비어 있음 (유리 너머가 그대로 보임).
"""
import math

import bpy

import sets as S
from sets import Batch

_DOF = ((18.0, 0.0), (10.0, 0.6), (5.5, 1.2))
_NIGHT_SKY = [(0.0, "#1a2244"), (0.12, "#121a38"), (0.4, "#0b1128"), (1.0, "#060a1a")]
_NIGHT_CL = [(0.5, "#141c3a"), (0.75, "#1c2648")]
_SUN_OFF = dict(energy=0.0, elev=60.0, az=-30.0, color="#ffffff", angle=0.8, shadow=False)

S.LOOKS["cv_store"] = dict(        # 새벽 3시 편의점: 밝고 고른 형광등, 창밖은 남색 비 오는 밤
    exposure=0.05, sat=1.04, contrast=0.06, lift=(0.0, 0.0, 0.004),
    bloom=0.22, bloom_threshold=0.92, bloom_size=0.5, haze=None, dof=_DOF,
    sun=dict(_SUN_OFF), ambient=dict(color="#c8d0e0", strength=0.32), lights=1.0, wet=True, night=True,
    no_stars=True, sky=_NIGHT_SKY, clouds=_NIGHT_CL)
S.LOOKS["cv_store_dim"] = dict(    # 비상벨 뒤: 천장 등 절반, 차갑고 어둡게
    exposure=0.12, sat=0.96, contrast=0.1, lift=(0.0, 0.002, 0.012),
    bloom=0.26, bloom_threshold=0.88, bloom_size=0.5, haze=None, dof=_DOF,
    sun=dict(_SUN_OFF), ambient=dict(color="#7a88a8", strength=0.26), lights=0.45, dim=True, wet=True, night=True,
    no_stars=True, sky=_NIGHT_SKY, clouds=_NIGHT_CL)
S.LOOKS["cv_cold"] = dict(         # 냉장 창고: 하얀 푸른 빛
    exposure=0.1, sat=0.98, contrast=0.07, lift=(0.0, 0.004, 0.014),
    bloom=0.24, bloom_threshold=0.9, bloom_size=0.5, haze=None, dof=_DOF,
    sun=dict(_SUN_OFF), ambient=dict(color="#b8d4f0", strength=0.34), lights=1.0, cold=True, night=True,
    no_stars=True, sky=_NIGHT_SKY, clouds=_NIGHT_CL)
S.LOOKS["cv_rain"] = dict(         # 비 오는 새벽 골목: 젖은 아스팔트, 간판 반사
    exposure=0.35, sat=1.06, contrast=0.08, lift=(0.002, 0.004, 0.016),
    bloom=0.3, bloom_threshold=0.86, bloom_size=0.55,
    haze=dict(color="#141c34", start=40.0, scale=110.0, max=0.7), dof=_DOF,
    sun=dict(energy=0.35, elev=55.0, az=25.0, color="#8a9ad0", angle=1.0),
    ambient=dict(color="#3a4870", strength=0.42), lights=1.0, wet=True, night=True,
    no_stars=True, sky=_NIGHT_SKY, clouds=_NIGHT_CL)
S.LOOKS["cv_police"] = dict(S.LOOKS["cv_rain"], police=True)            # 골목 + 경광 빛
S.LOOKS["cv_store_police"] = dict(S.LOOKS["cv_store"], police=True)     # 가게 안 + 창밖 경광 빛
S.LOOKS["cv_clear"] = dict(        # 비 갠 다음 날 밤: 마른 길, 맑은 하늘, 큰 별
    exposure=0.35, sat=1.05, contrast=0.07, lift=(0.002, 0.002, 0.012),
    bloom=0.28, bloom_threshold=0.86, bloom_size=0.55,
    haze=dict(color="#1a2448", start=50.0, scale=160.0, max=0.6), dof=_DOF,
    sun=dict(energy=0.5, elev=50.0, az=30.0, color="#b0bcff", angle=1.0),
    ambient=dict(color="#465884", strength=0.5), lights=1.0, wet=False, night=True,
    sky=[(0.0, "#24305a"), (0.15, "#18224a"), (1.0, "#080c22")], clouds=[(0.5, "#141c3e"), (0.75, "#1e2a52")])
S.LOOKS["cv_clear_store"] = dict(S.LOOKS["cv_store"], wet=False, no_stars=False,
                                 sky=S.LOOKS["cv_clear"]["sky"], clouds=S.LOOKS["cv_clear"]["clouds"])

# 가게 색 (가상의 "24 밤별마트": 남색 + 크림 + 별빛 노랑)
NAVY = "#24305e"
CREAM = "#f4efe2"
STAR = "#ffd45a"


def M(name, color, rough=0.6, spec=0.35):
    m = bpy.data.materials.get(name)
    return m if m is not None else S.mat(name, color, rough, spec=spec)


def _cached(name, fn):
    m = bpy.data.materials.get(name)
    return m if m is not None else fn()


def glow(color, strength=3.0):
    return _cached("cv_glow_%s_%d" % (color.strip("#"), int(strength * 10)), lambda: S.emit_mat(
        "cv_glow_%s_%d" % (color.strip("#"), int(strength * 10)), color, strength))


def noise(name, c1, c2, scale=6.0, rough=0.7, bump=0.02, detail=2.0):
    return _cached(name, lambda: S._noise_mat(name, c1, c2, scale=scale, rough=rough, bump=bump, detail=detail))


def checker(name, c1, c2, tile, rough=0.3):
    def mk():
        import sets_school as SS
        return SS.checker_mat(name, c1, c2, tile, rough)
    return _cached(name, mk)


def wet_ground(name, c_dry, c_wet, rough_dry=0.55, rough_wet=0.06, scale=0.055, wet=True, cover=0.5):
    """젖은 바닥: 아주 큰 노이즈 얼룩으로 물웅덩이(어둡고 매끈 -> 간판·가로등 반사)를 만든다. 지오메트리 겹침 없음.
    wet=False 면 마른 거친 바닥 (비 갠 다음 날)."""
    key = "%s_%s" % (name, "w" if wet else "d")
    m = bpy.data.materials.get(key)
    if m is not None:
        return m
    m = bpy.data.materials.new(key)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    try:
        b.inputs["Specular IOR Level"].default_value = 0.5 if wet else 0.25
    except KeyError:
        pass
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = 1.5
    nz.inputs["Roughness"].default_value = 0.45
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    rp = nt.nodes.new("ShaderNodeValToRGB")                 # 웅덩이 가장자리는 부드럽게 (0.08 폭)
    rp.color_ramp.elements[0].position = cover - 0.04
    rp.color_ramp.elements[0].color = (0, 0, 0, 1)
    rp.color_ramp.elements[1].position = cover + 0.04
    rp.color_ramp.elements[1].color = (1, 1, 1, 1)
    nt.links.new(nz.outputs["Fac"], rp.inputs[0])
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(rp.outputs[0], sep.inputs[0])
    puddle = sep.outputs[0]
    # 색: 마른 곳 -> 젖은 곳 (아주 부드러운 큰 얼룩 색 변화만)
    nz2 = nt.nodes.new("ShaderNodeTexNoise")
    nz2.inputs["Scale"].default_value = scale * 6.0
    nz2.inputs["Detail"].default_value = 2.0
    nt.links.new(tc.outputs["Object"], nz2.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.35
    cr.color_ramp.elements[0].color = S.hexcol(c_dry)
    cr.color_ramp.elements[1].position = 0.65
    cr.color_ramp.elements[1].color = S.hexcol(c_dry if not wet else _mix_hex(c_dry, c_wet, 0.35))
    nt.links.new(nz2.outputs["Fac"], cr.inputs[0])
    if wet:
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        nt.links.new(puddle, mx.inputs[0])
        nt.links.new(cr.outputs[0], mx.inputs[6])
        mx.inputs[7].default_value = S.hexcol(c_wet)
        nt.links.new(mx.outputs[2], b.inputs["Base Color"])
        rm = nt.nodes.new("ShaderNodeMapRange")
        nt.links.new(puddle, rm.inputs[0])
        rm.inputs[3].default_value = rough_dry * 0.55     # 비에 젖은 바닥 전체가 살짝 반들
        rm.inputs[4].default_value = rough_wet
        nt.links.new(rm.outputs[0], b.inputs["Roughness"])
    else:
        nt.links.new(cr.outputs[0], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = rough_dry
    return m


def _mix_hex(a, b, t):
    a, b = a.lstrip("#"), b.lstrip("#")
    c = [int(int(a[i:i + 2], 16) * (1 - t) + int(b[i:i + 2], 16) * t) for i in (0, 2, 4)]
    return "#%02x%02x%02x" % tuple(c)


def ball(B, c, rx, ry, rz, material, seg=16, rings=9):
    import gm_kit as G
    G.ball(B, c, rx, ry, rz, material, seg, rings)


def text(body, loc, size, color, emit=3.0, yaw=0.0, extrude=0.04, align="CENTER"):
    """Black Han Sans (OFL) 글씨. 기본은 +y(카메라) 쪽을 봄. yaw 90 -> -x 쪽, -90 -> +x 쪽을 봄."""
    import cyber_kit as C
    return C.text(body, loc, size, color, emit=emit, yaw=yaw, extrude=extrude, align=align)


def light(loc, color, energy, radius=0.6, shadow=True):
    L = bpy.data.lights.new("cv_light", "POINT")
    L.energy = energy
    L.color = S.hexcol(color)[:3] if isinstance(color, str) else color
    L.shadow_soft_size = radius
    L.use_shadow = shadow
    ob = bpy.data.objects.new("cv_light", L)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    return ob


def area(loc, size, energy, color="#f4f8ff", shadow=True, rot=(0.0, 0.0, 0.0)):
    import sets_school as SS
    return SS.area_light(loc, size, energy, color, shadow=shadow, rot=rot)


def spot(loc, target, color, energy, angle=60.0, blend=0.6, radius=0.4, shadow=True):
    from mathutils import Vector
    L = bpy.data.lights.new("cv_spot", "SPOT")
    L.energy = energy
    L.color = S.hexcol(color)[:3]
    L.spot_size = math.radians(angle)
    L.spot_blend = blend
    L.shadow_soft_size = radius
    L.use_shadow = shadow
    ob = bpy.data.objects.new("cv_spot", L)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y")
    return ob


# ------------------------------------------------------------------ 경광 빛 (빨강·파랑 부드러운 교차)
POLICE = []          # (light_object, base_energy, phase)
POLICE_PERIOD = 1.2  # 초 (한 번 빨강 -> 파랑 -> 빨강)
FPS = 24.0


def police_lights(pts, energy=2200.0, radius=1.5):
    """pts: 경광 빛을 놓을 자리 (보통 경찰차 지붕 근처). 빨강·파랑 한 쌍씩 두고 사인 곡선으로 엇갈려 밝기를 바꾼다.
    밝기는 0 까지 꺼지지 않고 25~100 % 사이를 오가서 '깜빡' 대신 부드럽게 번갈아 비친다."""
    for (x, y, z) in pts:
        r = light((x - 1.2, y, z), "#ff2a30", energy, radius, shadow=True)
        b = light((x + 1.2, y, z), "#2a5aff", energy * 2.0, radius, shadow=True)
        POLICE.append((r, energy, 0.0))
        POLICE.append((b, energy * 2.0, math.pi))
    _police_apply(bpy.context.scene)
    if _police_handler not in bpy.app.handlers.frame_change_pre:
        bpy.app.handlers.frame_change_pre.append(_police_handler)


def _police_apply(scene):
    t = (scene.frame_current - 1) / FPS
    for (ob, e, ph) in POLICE:
        try:
            w = 0.5 + 0.5 * math.sin(2 * math.pi * t / POLICE_PERIOD + ph)
            ob.data.energy = e * (0.25 + 0.75 * w * w * (3 - 2 * w))
        except ReferenceError:
            pass


def _police_handler(scene, *a):
    _police_apply(scene)


# ------------------------------------------------------------------ 공통 소품 (세트용)
def bottle(B, x, y, z, col, r=0.2, h=0.95, sides=8):
    """음료병 (몸통 + 어깨 + 뚜껑). 뚜껑 색은 흰색. z 는 선반 윗면 (병 아랫면은 0.02 파묻음)."""
    body = M("cv_btl_%s" % col.strip("#"), col, 0.3, spec=0.5)
    B.cone((x, y, z - 0.02), r, r, h * 0.62, body, sides=sides)
    B.cone((x, y, z - 0.02 + h * 0.62), r, r * 0.45, h * 0.22, body, sides=sides)
    B.cone((x, y, z - 0.02 + h * 0.82), r * 0.48, r * 0.48, h * 0.2, M("cv_cap", "#f2f2ee", 0.5), sides=sides)


def can(B, x, y, z, col, r=0.17, h=0.5):
    B.cone((x, y, z - 0.02), r, r, h, M("cv_can_%s" % col.strip("#"), col, 0.25, spec=0.6), sides=10)


def snack(B, x, y, z, w, d, h, col, yaw=0.0):
    """과자 봉지·상자: 둥글게 부푼 덩어리 (모서리 각지지 않게) + 가운데 큰 색 띠."""
    m = M("cv_snk_%s" % col.strip("#"), col, 0.45, spec=0.5)
    B.box((x, y, z + h / 2 - 0.02), (w, d, h), m, yaw)


def box_stack(B, x, y, n, s=1.2, yaw=0.0, z0=0.0, col="#c89a62", twist=6.0):
    """골판지 상자 더미. 위 상자는 아래 상자에 0.05 파묻혀 겹친 면이 없다. 테이프는 상자 면에서 0.04 밖으로 감싼다.
    돌려 받는 값: 맨 위 상자 윗면 높이."""
    cb = noise("cv_cardboard_%s" % col.strip("#"), col, _mix_hex(col, "#000000", 0.08), scale=8.0, rough=0.9, bump=0.03)
    tape = M("cv_tape", "#e6d2a0", 0.5)
    z = z0 - 0.05
    h = s * 0.8
    for k in range(n):
        yy = yaw + (twist if k % 2 else -twist * 0.7)
        B.box((x, y, z + h / 2), (s, s * 0.85, h), cb, yy)
        B.box((x, y, z + h - 0.14), (s * 0.22, s * 0.85 + 0.08, 0.36), tape, yy)
        z += h - 0.05
    return z + 0.05


def fluo(B, x, y, z, L=4.0, W=0.9, yaw=0.0, lk=None, mat_on=None):
    """천장 형광등 패널: 흰 테두리 + 발광 면 (테두리 아랫면보다 0.04 아래로 내려와 겹침 없음)."""
    on = lk.get("lights", 1.0) if lk else 1.0
    B.box((x, y, z + 0.1), (L + 0.3, W + 0.3, 0.22), M("cv_fluo_frame", "#e8ecf0", 0.5), yaw)
    B.box((x, y, z - 0.05), (L, W, 0.12), mat_on or glow("#f4f8ff", 3.2 * max(0.15, on)), yaw)


def cyl(B, p0, d, r, L, material, sides=12, r1=None):
    """임의 방향 원기둥 (p0 에서 방향 d 로 길이 L). r1 을 주면 끝 반지름이 다른 원뿔대."""
    from mathutils import Vector
    d = Vector(d).normalized()
    a = Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))
    u = d.cross(a).normalized()
    v = d.cross(u).normalized()
    r1 = r if r1 is None else r1
    vs, fs = B.parts.setdefault(material, ([], []))
    o = len(vs)
    p0 = Vector(p0)
    for (rr, off) in ((r, 0.0), (r1, L)):
        for k in range(sides):
            t = 2 * math.pi * k / sides
            q = p0 + d * off + (u * math.cos(t) + v * math.sin(t)) * rr
            vs.append(tuple(q))
    for k in range(sides):
        k2 = (k + 1) % sides
        fs.append((o + k, o + k2, o + sides + k2, o + sides + k))
    fs.append(tuple(o + k for k in reversed(range(sides))))
    fs.append(tuple(o + sides + k for k in range(sides)))


def star(B, x, y, z, R, material, axis="y", depth=0.12, sign=1):
    """다섯 꼭짓점 별 (가게 로고 대신 쓰는 단순한 별, 판 모양). axis: 판이 바라보는 축 ('y' -> +y/-y, 'x' -> +x/-x)."""
    vs, fs = B.parts.setdefault(material, ([], []))
    o = len(vs)
    pts = []
    for k in range(10):
        rr = R if k % 2 == 0 else R * 0.45
        t = math.pi / 2 + k * math.pi / 5
        pts.append((rr * math.cos(t), rr * math.sin(t)))
    for off in (-depth / 2, depth / 2):
        for (a, b) in pts:
            if axis == "y":
                vs.append((x + a * sign, y + off, z + b))
            else:
                vs.append((x + off, y + a * sign, z + b))
    vs.append((x, y, z) if axis == "y" else (x, y, z))
    n = 10
    # 앞뒤 면 (부채꼴 삼각형), 옆면
    cf = len(vs)
    vs.append((x, y - depth / 2, z) if axis == "y" else (x - depth / 2, y, z))
    vs.append((x, y + depth / 2, z) if axis == "y" else (x + depth / 2, y, z))
    for k in range(n):
        k2 = (k + 1) % n
        fs.append((cf, o + k2, o + k))
        fs.append((cf + 1, o + n + k, o + n + k2))
        fs.append((o + k, o + k2, o + n + k2, o + n + k))

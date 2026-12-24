# -*- coding: utf-8 -*-
"""18편 "사형수 100명이 풀섬에 보내졌다" 공용 부품 (engine_ext, 2026-12). 전부 코드로 직접 모델링 (상업용 OK).

완전 오리지널 동양풍 가상 왕국. 실제 궁궐·휘장·특정 작품 디자인을 따르지 않음.
render/ 에 복사해서 setlib/gr_*.py 가 import 한다. import 되면 LOOKS 에 gr_ 룩을 등록한다.

룩
- gr_court   흐린 낮 처형장 (회청색 구름 하늘, 부드러운 그림자)
- gr_fog     안개 바다 (짙은 회백 안개, 낮은 대비)
- gr_meadow  눈부신 초록 낮 (밝은 햇살 + 엷은 안개)
- gr_night   달빛 푸른 밤
- gr_eerie   섬 한가운데 어스름 초록빛
- gr_heart   거대 나무 아래 씨앗 금빛
- gr_wither  풀이 누렇게 시든 저녁빛 (키 wither=True: 풀 재질이 누런 색으로 바뀜)
- gr_dawn    마지막 새벽 해돋이
키: wither(시든 풀), night(밤). 룩 이름 + 키로 켤 수 있음 (예: gr_meadow+wither).

반짝임(깜빡임) 방지 규칙
- 면이 같은 평면에서 겹치는 곳 없음: 붙이는 부품은 0.04 이상 띄우거나 몸통 안으로 파묻어 교차시킨다.
- 바닥은 한 장(지형 메시 하나)이고 풀밭·모래·흙길은 재질 안에서 부드럽게 섞는다 (겹친 바닥 판 없음).
- 풀은 가는 풀잎 없이 굵고 둥근 덩어리(타원체 여러 개)만. 바닥 결은 크고 부드러운 노이즈.
- 반투명 재질 없음 (안개는 룩의 거리 안개 haze 로만).
"""
import math

import bpy

import sets as S
from sets import Batch

_DOF = ((18.0, 0.0), (10.0, 2.5), (5.5, 5.0))

S.LOOKS["gr_court"] = dict(        # 흐린 낮 처형장: 회청 구름, 부드러운 그림자
    exposure=0.12, sat=0.98, contrast=0.06, lift=(0.0, 0.002, 0.006),
    bloom=0.22, bloom_threshold=0.92, bloom_size=0.55,
    haze=dict(color="#b8c2c8", start=45.0, scale=140.0, max=0.75), dof=_DOF,
    sun=dict(energy=1.6, elev=58.0, az=-30.0, color="#f2f0ea", angle=8.0),
    ambient=dict(color="#b4c0d0", strength=0.62),
    sky=[(0.0, "#c8d0d4"), (0.08, "#b2bcc4"), (0.35, "#8e9aa8"), (1.0, "#6e7a8a")],
    clouds=[(0.5, "#9aa4ae"), (0.75, "#c4cacf")])
S.LOOKS["gr_fog"] = dict(          # 안개 바다
    exposure=0.18, sat=0.86, contrast=0.02, lift=(0.01, 0.012, 0.014),
    bloom=0.2, bloom_threshold=0.92, bloom_size=0.6,
    haze=dict(color="#c4ccce", start=14.0, scale=42.0, max=0.92), dof=_DOF,
    sun=dict(energy=0.9, elev=60.0, az=-20.0, color="#eef0ee", angle=12.0),
    ambient=dict(color="#c8d0d4", strength=0.75),
    sky=[(0.0, "#c6cecf"), (0.2, "#bcc4c8"), (1.0, "#a4aeb4")],
    clouds=[(0.5, "#bcc4c8"), (0.75, "#ccd2d4")])
S.LOOKS["gr_meadow"] = dict(       # 눈부신 초록 낮: 밝은 햇살 + 엷은 안개
    exposure=0.05, sat=1.1, contrast=0.05, lift=(0.0, 0.0, 0.0),
    bloom=0.32, bloom_threshold=0.88, bloom_size=0.6,
    haze=dict(color="#dcecdc", start=35.0, scale=120.0, max=0.7), dof=_DOF,
    sun=dict(energy=3.0, elev=55.0, az=-35.0, color="#fff4dc", angle=3.0),
    ambient=dict(color="#b8d0e8", strength=0.6),
    sky=[(0.0, "#e4f2ee"), (0.06, "#bfe2f0"), (0.28, "#78bcec"), (0.75, "#3e8ee0")],
    clouds=[(0.5, "#dce8f0"), (0.75, "#ffffff")])
S.LOOKS["gr_night"] = dict(        # 달빛 푸른 밤
    exposure=0.3, sat=1.02, contrast=0.08, lift=(0.0, 0.004, 0.018),
    bloom=0.4, bloom_threshold=0.85, bloom_size=0.6,
    haze=dict(color="#162438", start=30.0, scale=90.0, max=0.8), dof=_DOF,
    sun=dict(energy=1.3, elev=48.0, az=30.0, color="#aac0ff", angle=1.5),
    ambient=dict(color="#3e5684", strength=0.55), night=True)
S.LOOKS["gr_eerie"] = dict(        # 섬 한가운데 어스름 초록빛
    exposure=0.25, sat=1.04, contrast=0.1, lift=(0.0, 0.008, 0.004),
    bloom=0.38, bloom_threshold=0.85, bloom_size=0.6,
    haze=dict(color="#4e6e56", start=28.0, scale=80.0, max=0.7), dof=_DOF,
    sun=dict(energy=1.6, elev=24.0, az=40.0, color="#d0ecb0", angle=4.0),
    ambient=dict(color="#7a9a88", strength=0.6),
    sky=[(0.0, "#7a9a78"), (0.1, "#5a7a64"), (0.4, "#3a5248"), (1.0, "#22302c")],
    clouds=[(0.5, "#4a6450"), (0.75, "#6a8468")])
S.LOOKS["gr_heart"] = dict(        # 거대 나무 아래 씨앗 금빛
    exposure=0.18, sat=1.08, contrast=0.07, lift=(0.008, 0.004, 0.0),
    bloom=0.45, bloom_threshold=0.82, bloom_size=0.65,
    haze=dict(color="#c8b878", start=30.0, scale=100.0, max=0.72), dof=_DOF,
    sun=dict(energy=2.2, elev=30.0, az=-25.0, color="#ffd890", angle=3.0),
    ambient=dict(color="#a8b890", strength=0.55), seed_glow=True,
    sky=[(0.0, "#f4e2a8"), (0.08, "#e0cc8c"), (0.35, "#a0b07a"), (1.0, "#5a7050")],
    clouds=[(0.5, "#d8c890"), (0.75, "#f6e8bc")])
S.LOOKS["gr_wither"] = dict(       # 풀이 누렇게 시든 저녁빛
    exposure=0.32, sat=1.02, contrast=0.07, lift=(0.01, 0.002, 0.0),
    bloom=0.4, bloom_threshold=0.85, bloom_size=0.6,
    haze=dict(color="#d8a878", start=35.0, scale=120.0, max=0.72), dof=_DOF,
    sun=dict(energy=3.0, elev=18.0, az=-60.0, color="#ffbc80", angle=2.5),
    ambient=dict(color="#b8a0b0", strength=0.62), wither=True,
    sky=[(0.0, "#ffd08a"), (0.05, "#f0a070"), (0.22, "#c07878"), (0.6, "#6a5490"), (1.0, "#34305e")],
    clouds=[(0.5, "#c88a84"), (0.75, "#ffcca0")])
S.LOOKS["gr_dawn"] = dict(         # 마지막 새벽 해돋이 (해는 +y 바다 쪽 낮게)
    exposure=0.08, sat=1.12, contrast=0.05, lift=(0.006, 0.0, 0.006),
    bloom=0.45, bloom_threshold=0.84, bloom_size=0.65,
    haze=dict(color="#f0c0a8", start=40.0, scale=130.0, max=0.68), dof=_DOF,
    sun=dict(energy=2.4, elev=9.0, az=10.0, color="#ffc890", angle=2.5),
    ambient=dict(color="#b0a0d0", strength=0.58),
    sky=[(0.0, "#ffe0a8"), (0.04, "#ffb890"), (0.16, "#f090a0"), (0.45, "#8a7ac0"), (1.0, "#3a4a8a")],
    clouds=[(0.5, "#f0a0a0"), (0.75, "#ffe0c0")])

# 색
GRASS = ("#4f8f3a", "#5fa244", "#467f35")          # 싱싱한 풀 (덩어리 3색)
GRASS_W = ("#b49a48", "#c8ac58", "#9a8440")        # 시든 풀
GROUND = ("#5a9442", "#4c8438")                     # 바닥 풀
GROUND_W = ("#bea456", "#ae9448")
RED = "#a8322a"                                     # 문 기둥 붉은 칠 (오리지널 톤)
WOOD = "#7a5838"
WOOD_D = "#4e3826"
STONE = "#9a9a92"


def M(name, color, rough=0.6, spec=0.35):
    m = bpy.data.materials.get(name)
    return m if m is not None else S.mat(name, color, rough, spec=spec)


def _cached(name, fn):
    m = bpy.data.materials.get(name)
    return m if m is not None else fn()


def glow(color, strength=3.0):
    nm = "gr_glow_%s_%d" % (color.strip("#"), int(strength * 10))
    return _cached(nm, lambda: S.emit_mat(nm, color, strength))


def noise(name, c1, c2, scale=6.0, rough=0.7, bump=0.02, detail=2.0):
    return _cached(name, lambda: S._noise_mat(name, c1, c2, scale=scale, rough=rough, bump=bump, detail=detail))


def grass_cols(lk):
    return GRASS_W if lk.get("wither") else GRASS


def _hx(c):
    return S.hexcol(c)


def ground_mat(name, c1, c2, zones=(), scale=0.08, rough=0.9, streak=3.0):
    """한 장 바닥 재질: 두 색 큰 노이즈 얼룩(바람 결처럼 x 로 살짝 늘림) + 구역 색을 오브젝트 좌표로 부드럽게 섞음.
    zones: ("y_gt", a, b, color) -> y 가 a..b 에서 0->1, ("absx_lt", a, b, color) -> |x| 가 b..a 에서 0->1 (길),
           ("r_lt", cx, cy, r0, r1, color) -> 중심에서 r0 안은 1, r1 밖은 0."""
    m = bpy.data.materials.get(name)
    if m is not None:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    L = nt.links.new
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    try:
        b.inputs["Specular IOR Level"].default_value = 0.2
    except KeyError:
        pass
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0, streak, 1.0)       # 결: y 쪽으로 촘촘 -> x 로 늘어난 얼룩
    L(tc.outputs["Object"], mp.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = scale
    nz.inputs["Detail"].default_value = 2.0
    nz.inputs["Roughness"].default_value = 0.5
    L(mp.outputs[0], nz.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position = 0.3
    cr.color_ramp.elements[0].color = _hx(c1)
    cr.color_ramp.elements[1].position = 0.7
    cr.color_ramp.elements[1].color = _hx(c2)
    L(nz.outputs["Fac"], cr.inputs[0])
    col = cr.outputs[0]
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    L(tc.outputs["Object"], sep.inputs[0])
    nz2 = nt.nodes.new("ShaderNodeTexNoise")                     # 구역 경계도 살짝 구불구불
    nz2.inputs["Scale"].default_value = 0.15
    L(tc.outputs["Object"], nz2.inputs["Vector"])

    def mrange(v, a, b):
        r = nt.nodes.new("ShaderNodeMapRange")
        r.interpolation_type = "SMOOTHSTEP"
        r.clamp = True
        L(v, r.inputs[0])
        r.inputs[1].default_value = a
        r.inputs[2].default_value = b
        return r.outputs[0]

    def wob(v, amt):
        a = nt.nodes.new("ShaderNodeMath")
        a.operation = "MULTIPLY_ADD"
        L(nz2.outputs["Fac"], a.inputs[0])
        a.inputs[1].default_value = amt
        a.inputs[2].default_value = -amt / 2
        s = nt.nodes.new("ShaderNodeMath")
        s.operation = "ADD"
        L(v, s.inputs[0])
        L(a.outputs[0], s.inputs[1])
        return s.outputs[0]

    for z in zones:
        kind = z[0]
        if kind == "y_gt":
            f = mrange(wob(sep.outputs["Y"], 2.0), z[1], z[2])
            zc = z[3]
        elif kind == "y_lt":
            f = mrange(wob(sep.outputs["Y"], 2.0), z[1], z[2])
            zc = z[3]
        elif kind == "absx_lt":
            ab = nt.nodes.new("ShaderNodeMath")
            ab.operation = "ABSOLUTE"
            L(sep.outputs["X"], ab.inputs[0])
            f = mrange(wob(ab.outputs[0], 1.2), z[2], z[1])
            zc = z[3]
        else:  # r_lt
            cx, cy, r0, r1, zc = z[1:]
            vm = nt.nodes.new("ShaderNodeVectorMath")
            vm.operation = "DISTANCE"
            L(tc.outputs["Object"], vm.inputs[0])
            vm.inputs[1].default_value = (cx, cy, 0.0)
            f = mrange(wob(vm.outputs["Value"], 1.5), r1, r0)
        # 구역 색도 큰 얼룩 두 톤
        zr = nt.nodes.new("ShaderNodeValToRGB")
        zr.color_ramp.elements[0].position = 0.3
        zr.color_ramp.elements[0].color = _hx(zc[0])
        zr.color_ramp.elements[1].position = 0.7
        zr.color_ramp.elements[1].color = _hx(zc[1])
        L(nz.outputs["Fac"], zr.inputs[0])
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        L(f, mx.inputs[0])
        L(col, mx.inputs[6])
        L(zr.outputs[0], mx.inputs[7])
        col = mx.outputs[2]
    L(col, b.inputs["Base Color"])
    bm = nt.nodes.new("ShaderNodeBump")                          # 아주 약한 큰 결 (작은 점 무늬 없음)
    bm.inputs["Strength"].default_value = 0.08
    L(nz.outputs["Fac"], bm.inputs["Height"])
    L(bm.outputs["Normal"], b.inputs["Normal"])
    return m


def water_mat(name="gr_water", c1="#2e5a66", c2="#3a6e78", rough=0.32):
    """불투명 바다: 큰 물결 얼룩 + 약한 범프 (반투명 없음)."""
    m = bpy.data.materials.get(name)
    if m is not None:
        return m
    m = noise(name, c1, c2, scale=0.05, rough=rough, bump=0.0, detail=1.5)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.35, 1.0, 1.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 0.35
    nz.inputs["Detail"].default_value = 1.0
    nt.links.new(mp.outputs[0], nz.inputs["Vector"])
    bm = nt.nodes.new("ShaderNodeBump")
    bm.inputs["Strength"].default_value = 0.12
    nt.links.new(nz.outputs["Fac"], bm.inputs["Height"])
    nt.links.new(bm.outputs["Normal"], b.inputs["Normal"])
    try:
        b.inputs["Specular IOR Level"].default_value = 0.4
    except KeyError:
        pass
    return m


class SB(Batch):
    """매끈하게 보이는 Batch (둥근 풀 덩어리·바위·지형용)."""

    def build(self, shadows=True):
        obs = super().build(shadows)
        for ob in obs:
            try:
                ob.data.shade_smooth()
            except Exception:
                for p in ob.data.polygons:
                    p.use_smooth = True
        return obs


def ball(B, c, rx, ry, rz, material, seg=16, rings=9):
    import gm_kit as G
    G.ball(B, c, rx, ry, rz, material, seg, rings)


def lump(B, c, rx, ry, rz, material, rng, seg=12, rings=8, jit=0.12):
    """울퉁불퉁 바위 덩어리: 타원체 꼭짓점을 낮은 주파수로 살짝 밀고 당김 (작은 요철 없음)."""
    vs, fs = B.parts.setdefault(material, ([], []))
    o = len(vs)
    ph = [rng.uniform(0, 6.28) for _ in range(4)]

    def k(a, th):
        return 1.0 + jit * (math.sin(2 * a + ph[0]) * 0.6 + math.sin(3 * a + ph[1] + th * 2) * 0.4 + math.cos(th * 3 + ph[2]) * 0.3)

    vs.append((c[0], c[1], c[2] - rz))
    for i in range(1, rings):
        th = math.pi * i / rings
        z, r = -math.cos(th), math.sin(th)
        for j in range(seg):
            a = 2 * math.pi * j / seg
            s = k(a, th)
            vs.append((c[0] + rx * r * math.cos(a) * s, c[1] + ry * r * math.sin(a) * s, c[2] + rz * z * (0.85 + 0.15 * s)))
    vs.append((c[0], c[1], c[2] + rz))
    top = len(vs) - 1
    for j in range(seg):
        fs.append((o, o + 1 + (j + 1) % seg, o + 1 + j))
    for i in range(rings - 2):
        b0 = o + 1 + i * seg
        b1 = b0 + seg
        for j in range(seg):
            j2 = (j + 1) % seg
            fs.append((b0 + j, b0 + j2, b1 + j2, b1 + j))
    last = o + 1 + (rings - 2) * seg
    for j in range(seg):
        fs.append((last + j, last + (j + 1) % seg, top))


def cyl(B, p0, d, r, L, material, sides=12, r1=None):
    """임의 방향 원기둥/원뿔대 (cv_kit.cyl 과 같음)."""
    import cv_kit as CV
    CV.cyl(B, p0, d, r, L, material, sides, r1)


def text(body, loc, size, color, emit=0.0, yaw=0.0, extrude=0.04, align="CENTER"):
    import cyber_kit as C
    return C.text(body, loc, size, color, emit=emit, yaw=yaw, extrude=extrude, align=align)


def light(loc, color, energy, radius=0.6, shadow=True):
    L = bpy.data.lights.new("gr_light", "POINT")
    L.energy = energy
    L.color = S.hexcol(color)[:3]
    L.shadow_soft_size = radius
    L.use_shadow = shadow
    ob = bpy.data.objects.new("gr_light", L)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    return ob


# ------------------------------------------------------------------ 지형
def terrain(name, x0, x1, y0, y1, step, hfn, material):
    """격자 지형 한 장 (매끈 음영). hfn(x, y) -> z."""
    nx = int(round((x1 - x0) / step))
    ny = int(round((y1 - y0) / step))
    vs = []
    for j in range(ny + 1):
        y = y0 + (y1 - y0) * j / ny
        for i in range(nx + 1):
            x = x0 + (x1 - x0) * i / nx
            vs.append((x, y, hfn(x, y)))
    fs = []
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            fs.append((a, a + 1, a + nx + 2, a + nx + 1))
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    me.materials.append(material)
    me.update()
    try:
        me.shade_smooth()
    except Exception:
        pass
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def smooth01(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def flat_box_hills(x0, x1, y0, y1, margin, hill):
    """(x0..x1, y0..y1) 안은 z=0 평지, margin 에 걸쳐 hill(x, y) 로 부드럽게 올라감."""
    def h(x, y):
        dx = max(x0 - x, 0.0, x - x1)
        dy = max(y0 - y, 0.0, y - y1)
        d = math.hypot(dx, dy)
        if d <= 0.0:
            return 0.0
        return hill(x, y) * smooth01(d / margin)
    return h


def rolling(amp=6.0, seed=0.0):
    def f(x, y):
        return amp * (0.55 + 0.25 * math.sin(x * 0.045 + seed) + 0.2 * math.sin(y * 0.06 + x * 0.02 + seed * 1.7)
                      + 0.15 * math.sin(x * 0.11 - y * 0.08 + seed * 0.3))
    return f


# ------------------------------------------------------------------ 풀·덤불·바위·나무
def grass_mats(lk):
    c = grass_cols(lk)
    tag = "w" if lk.get("wither") else "g"
    return [M("gr_grass_%s%d" % (tag, i), col, 0.85, spec=0.15) for i, col in enumerate(c)]


def bush(B, rng, x, y, z, s, mats, tall=1.0):
    """굵고 둥근 풀 덩어리(덤불). s=1 이면 지름 약 3, 높이 약 3*tall (가슴 높이 = s 1.15, tall 1.1).
    타원체 5~7개가 서로 파묻혀 교차 (같은 평면 겹침 없음). 아래는 z-0.3 까지 땅에 파묻음."""
    n = rng.randint(5, 7)
    for k in range(n):
        a = rng.uniform(0, 6.28)
        r = rng.uniform(0.2, 0.75) * s
        rx = rng.uniform(0.8, 1.15) * s
        rz = rng.uniform(0.9, 1.3) * s * tall
        cz = z + rz * rng.uniform(0.45, 0.85) - 0.3 * s
        ball(B, (x + r * math.cos(a), y + r * math.sin(a), cz), rx, rx * rng.uniform(0.85, 1.1), rz,
             mats[k % len(mats)], 14, 8)
    ball(B, (x, y, z + 1.35 * s * tall), 0.75 * s, 0.75 * s, 0.85 * s * tall, mats[rng.randint(0, len(mats) - 1)], 14, 8)


def tuft(B, rng, x, y, z, s, mats):
    """발목 높이 풀 포기: 굵고 끝이 뾰족한 잎 7~9개가 밑동에서 바깥으로 휘어 퍼짐 (가는 풀잎 아님, 잎 밑 지름 0.36*s), 높이 약 0.8*s."""
    import cv_kit as CV
    m = mats[int(abs(x * 7 + y * 3)) % len(mats)]
    n = rng.randint(7, 9)
    for k in range(n):
        a = 2 * math.pi * k / n + rng.uniform(-0.25, 0.25)
        tilt = rng.uniform(0.45, 1.0)
        L = rng.uniform(0.7, 1.05) * s
        CV.cyl(B, (x + math.cos(a) * 0.1 * s, y + math.sin(a) * 0.1 * s, z - 0.12), (math.cos(a) * tilt, math.sin(a) * tilt, 1.0),
               0.18 * s, L, m, sides=6, r1=0.015 * s)
    ball(B, (x, y, z - 0.08), 0.36 * s, 0.36 * s, 0.22 * s, m, 10, 6)


def flat_rock(B, rng, x, y, top, rx, ry, material):
    """윗면이 평평한 큰 바위 (올라설 수 있음): 울퉁불퉁 타원체를 만들고 top 높이 위 꼭짓점을 top 으로 눌러 평평하게."""
    vs, fs = B.parts.setdefault(material, ([], []))
    o = len(vs)
    lump(B, (x, y, top - 1.3), rx, ry, 2.0 + 0.3, material, rng, 18, 10, 0.08)
    for i in range(o, len(vs)):
        vx, vy, vz = vs[i]
        if vz > top:
            vs[i] = (vx, vy, top)


def rock(B, rng, x, y, z, s, material, flat=1.0):
    lump(B, (x, y, z + 0.45 * s * flat - 0.25), 1.2 * s, 1.0 * s, 0.9 * s * flat, material, rng, 12, 8, 0.14)


def rock_mat(lk=None):
    return noise("gr_rock", "#7e807c", "#93948e", scale=1.2, rough=0.85, bump=0.04)


def lathe(B, x, y, z0, z1, rfn, material, sides=20, rings=16):
    """세로 회전체 (반지름 함수 rfn(u), u 0..1 = 아래..위). 매끈한 밑동 퍼짐 줄기용 (겹친 원뿔 주름 없음)."""
    vs, fs = B.parts.setdefault(material, ([], []))
    o = len(vs)
    for i in range(rings + 1):
        u = i / rings
        zz = z0 + (z1 - z0) * u
        r = rfn(u)
        for k in range(sides):
            a = 2 * math.pi * k / sides
            vs.append((x + r * math.cos(a), y + r * math.sin(a), zz))
    for i in range(rings):
        for k in range(sides):
            k2 = (k + 1) % sides
            a0, a1 = o + i * sides, o + (i + 1) * sides
            fs.append((a0 + k, a0 + k2, a1 + k2, a1 + k))
    fs.append(tuple(o + k for k in reversed(range(sides))))
    fs.append(tuple(o + rings * sides + k for k in range(sides)))


def tree_big(B, x, y, z, s, bark, leaf, rng, roots=True, flare=0.0):
    """거대한 고목 (멀리 실루엣용도 같이 씀): 굵은 줄기 + 굵은 가지 + 큰 잎 덩어리 무리.
    flare > 0 이면 밑동이 매끈하게 퍼지는 회전체 줄기 (가까이 보는 섬의 심장용)."""
    if flare > 0:
        H = 27.0 * s
        lathe(B, x, y, z - 1.0 * s, z - 1.0 * s + H,
              lambda u: (4.0 - 1.7 * u) * s + flare * s * math.exp(-u * H / (2.6 * s)), bark, 22, 18)
    else:
        cyl(B, (x, y, z - 1.0 * s), (0, 0, 1), 4.0 * s, 26.0 * s, bark, sides=18, r1=2.3 * s)
    for k in range(6):
        a = k * math.pi / 3 + 0.3
        d = (math.cos(a) * 0.75, math.sin(a) * 0.75, 0.66)
        cyl(B, (x, y, z + 18.0 * s), d, 1.4 * s, 14.0 * s, bark, sides=10, r1=0.6 * s)
    for k in range(14):
        a = rng.uniform(0, 6.28)
        r = rng.uniform(4.0, 15.0) * s
        cz = z + rng.uniform(26.0, 36.0) * s
        rr = rng.uniform(6.0, 9.0) * s
        ball(B, (x + r * math.cos(a), y + r * math.sin(a), cz), rr, rr * 0.9, rr * 0.7, leaf[k % len(leaf)], 16, 9)
    if roots:
        for k in range(7):
            a = k * 2 * math.pi / 7 + 0.2
            p0 = (x + math.cos(a) * 2.6 * s, y + math.sin(a) * 2.6 * s, z + 3.0 * s)
            cyl(B, p0, (math.cos(a), math.sin(a), -0.42), 1.5 * s, 9.0 * s, bark, sides=10, r1=0.5 * s)


# ------------------------------------------------------------------ 배 (처형장 나루와 해안에서 같은 디자인)
def boat(B, x, y, deck, yaw_bow_negx=True, s=1.0, depth=2.4):
    """나무 배 (오리지널): 길이 약 10, 폭 3.4. 뱃머리는 -x (yaw_bow_negx). deck = 갑판 윗면 높이.
    depth = 갑판에서 배 밑바닥까지 깊이 (물에 잠기게 맞춤).
    선체는 단면을 여러 개 이은 로프트 (뱃머리·고물로 갈수록 좁고 높아짐). 돛 하나 (불투명 두꺼운 천 판)."""
    hull = noise("gr_hull", "#6a4a30", "#5e422a", scale=2.0, rough=0.75, bump=0.02)
    plank = noise("gr_deck", "#9a7a54", "#8e7048", scale=2.5, rough=0.7, bump=0.02)
    trim = M("gr_boat_trim", "#3e2c20", 0.6)
    sail = M("gr_sail", "#d8ccb0", 0.9, spec=0.1)
    sgn = 1.0 if yaw_bow_negx else -1.0
    Lh = 10.0 * s
    secs = []
    N = 9
    for i in range(N + 1):
        u = i / N                       # 0 = 뱃머리, 1 = 고물
        xx = x + sgn * (-Lh / 2 + Lh * u)
        w = 1.7 * s * (math.sin(math.pi * (0.1 + 0.85 * u)) ** 0.6)
        w = max(w, 0.12 * s)
        top = deck + 0.5 * s + 0.9 * s * ((1 - u) ** 3) + 0.5 * s * (u ** 4)
        bot = deck - depth * s + (depth * 0.5) * s * ((2 * u - 1) ** 4)
        secs.append((xx, w, top, bot))
    vs, fs = B.parts.setdefault(hull, ([], []))
    o = len(vs)
    for (xx, w, top, bot) in secs:   # 단면: 윗 왼, 허리 왼, 바닥, 허리 오, 윗 오
        vs += [(xx, y - w, top), (xx, y - w * 0.85, (top + bot) / 2 - 0.2 * s), (xx, y, bot),
               (xx, y + w * 0.85, (top + bot) / 2 - 0.2 * s), (xx, y + w, top)]
    for i in range(N):
        a, b = o + i * 5, o + (i + 1) * 5
        for k in range(4):
            fs.append((a + k, a + k + 1, b + k + 1, b + k) if sgn > 0 else (a + k, b + k, b + k + 1, a + k + 1))
    fs.append(tuple(o + k for k in range(5)))
    fs.append(tuple(o + N * 5 + k for k in reversed(range(5))))
    # 갑판 (선체 안쪽, 테두리보다 아래)
    for i in range(1, N - 1):
        xx, w, top, bot = secs[i]
        xn, wn = secs[i + 1][0], secs[i + 1][1]
        B.box(((xx + xn) / 2, y, deck - 0.15 * s), (abs(xn - xx), 2 * min(w, wn) * 0.8, 0.3 * s), plank)   # 맞닿기만 (윗면 겹침 없음)
    # 뱃전 테두리 (선체 위 가장자리를 따라 굵은 띠, 선체 면에서 0.06 밖)
    for i in range(N):
        x0_, w0, t0, _ = secs[i]
        x1_, w1, t1, _ = secs[i + 1]
        for sd in (-1, 1):
            cyl(B, (x0_, y + sd * (w0 + 0.06), t0 + 0.02), (x1_ - x0_, sd * (w1 - w0), t1 - t0), 0.14 * s,
                math.sqrt((x1_ - x0_) ** 2 + (w1 - w0) ** 2 + (t1 - t0) ** 2), trim, sides=6)
    # 돛대 + 활대 + 돛 (갑판 가운데보다 뱃머리 쪽)
    mx = x + sgn * (-0.8 * s)
    cyl(B, (mx, y, deck - 0.3 * s), (0, 0, 1), 0.22 * s, 10.5 * s, trim, sides=10, r1=0.14 * s)
    cyl(B, (mx - 3.0 * s, y + 0.3 * s, 9.6 * s + deck), (1, 0, 0), 0.12 * s, 6.0 * s, trim, sides=8)
    cyl(B, (mx - 2.6 * s, y + 0.3 * s, 3.2 * s + deck), (1, 0, 0), 0.1 * s, 5.2 * s, trim, sides=8)
    # 돛: 두께 0.12 판, 아래로 살짝 부푼 3조각 (돛대·활대와 교차, 평행 겹침 없음)
    for k, (z0, z1, bulge) in enumerate(((3.4, 5.5, 0.32), (5.5, 7.6, 0.42), (7.6, 9.45, 0.32))):
        B.box((mx, y + 0.3 * s + bulge * s + 0.12, deck + (z0 + z1) / 2 * s), (5.2 * s - k * 0.3, 0.12, (z1 - z0) * s + 0.06), sail)
    # 고물 쪽 작은 지붕 칸 (선실)
    cx = x + sgn * 2.8 * s
    B.box((cx, y, deck + 0.9 * s), (2.2 * s, 2.0 * s, 1.8 * s), hull)
    B.box((cx, y, deck + 1.95 * s), (2.6 * s, 2.5 * s, 0.3 * s), trim)
    # 노 (뱃전 밖으로 비스듬히 두 개)
    for sd in (-1, 1):
        cyl(B, (cx + sgn * 0.8, y + sd * 1.0 * s, deck + 0.7 * s), (sgn * 0.6, sd * 0.8, -0.55), 0.09 * s, 4.0 * s, trim, sides=6)


def hip_roof(B, cx, cy, z, w, d, h, material, top_w=None, top_d=0.8, lift=0.6):
    """우진각 지붕 (오리지널 동양풍): 아래 w x d 직사각형에서 위 top_w x top_d 용마루로 좁아짐.
    네 귀퉁이 처마 끝이 lift 만큼 들려 살짝 휜 느낌. 닫힌 덩어리 메시."""
    top_w = w * 0.6 if top_w is None else top_w
    vs, fs = B.parts.setdefault(material, ([], []))
    o = len(vs)
    hw, hd, tw, td = w / 2, d / 2, top_w / 2, top_d / 2
    # 아래 고리: 모서리 4 + 변 가운데 4 (가운데는 처지고 귀퉁이는 들림)
    ring = [(-hw, -hd, lift), (0, -hd, 0.0), (hw, -hd, lift), (hw, 0, lift * 0.3), (hw, hd, lift), (0, hd, 0.0),
            (-hw, hd, lift), (-hw, 0, lift * 0.3)]
    top = [(-tw, -td, h), (0, -td, h), (tw, -td, h), (tw, 0, h), (tw, td, h), (0, td, h), (-tw, td, h), (-tw, 0, h)]
    for (x, y, zz) in ring:
        vs.append((cx + x, cy + y, z + zz))
    for (x, y, zz) in top:
        vs.append((cx + x, cy + y, z + zz))
    # 아래 판 (두께 0.4)
    for (x, y, zz) in ring:
        vs.append((cx + x * 0.97, cy + y * 0.97, z + zz - 0.4))
    n = 8
    for k in range(n):
        k2 = (k + 1) % n
        fs.append((o + k, o + k2, o + n + k2, o + n + k))
        fs.append((o + 2 * n + k2, o + 2 * n + k, o + k, o + k2))
    fs.append(tuple(o + n + k for k in range(n)))
    fs.append(tuple(o + 2 * n + k for k in reversed(range(n))))

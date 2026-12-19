# -*- coding: utf-8 -*-
"""11편 "매일 밤 지도가 바뀌는 성" 공용 부품 (engine_ext, 2026-12). 전부 코드로 직접 모델링·그림 (상업용 OK).

눈 덮인 숲 속 오래된 석조 성: 아치 기둥, 붉은 카펫, 촛대, 철 샹들리에, 양피지 지도, 초상화.
render/ 에 복사해서 setlib/cs_*.py 가 import 한다. import 되면 LOOKS 에 cs_ 룩을 등록한다.
그림자 가장자리 또렷하게 (해/달 각도 0.8도), 배경 흐림 최소, 블룸 낮게 (코르소 규칙).
텍스처(지도·초상화·골목 그림)는 PIL 로 직접 그려 /tmp/cs_tex 에 캐시.
"""
import math
import os

import bpy

import sets as S
from sets import Batch, emit_mat, mat

_DOF = ((18.0, 0.0), (10.0, 0.6), (5.5, 1.2))
TEX = os.environ.get("CS_TEX", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "cs_tex"))

S.LOOKS["cs_hall"] = dict(        # 성 큰 홀 밤: 촛불 + 높은 창으로 드는 푸른 달빛
    exposure=0.55, sat=1.0, contrast=0.07, lift=(0.008, 0.004, 0.012),
    bloom=0.3, bloom_threshold=0.88, bloom_size=0.5, haze=None, dof=_DOF,
    sun=dict(energy=1.8, elev=38.0, az=35.0, color="#b8c4ff", angle=0.8),
    ambient=dict(color="#6a5a6a", strength=0.62), lights=1.0, night=True, no_stars=True,
    sky=[(0.0, "#1a1714"), (1.0, "#0c0a09")], clouds=[(0.4, "#161310"), (0.8, "#1a1714")])   # 성 안: 바깥 하늘이 안 보이게 어두운 돌빛
S.LOOKS["cs_morning"] = dict(     # 성 안 아침: 높은 창으로 들어오는 하얀 겨울 햇빛
    exposure=0.35, sat=1.0, contrast=0.06, lift=(0.006, 0.006, 0.008),
    bloom=0.25, bloom_threshold=0.9, bloom_size=0.5, haze=None, dof=_DOF,
    sun=dict(energy=3.2, elev=30.0, az=-40.0, color="#fff0dc", angle=0.8),
    ambient=dict(color="#b0b4c8", strength=0.7), lights=0.6,
    sky=[(0.0, "#1a1714"), (1.0, "#0c0a09")], clouds=[(0.4, "#161310"), (0.8, "#1a1714")])   # 성 안: 바깥 하늘이 안 보이게 어두운 돌빛
S.LOOKS["cs_midnight"] = dict(    # 자정: 촛불이 낮아지고 푸른 어둠 (그림자 등장)
    exposure=0.75, sat=0.92, contrast=0.09, lift=(0.0, 0.004, 0.02),
    bloom=0.32, bloom_threshold=0.86, bloom_size=0.55, haze=None, dof=_DOF,
    sun=dict(energy=1.4, elev=40.0, az=30.0, color="#9aa8ff", angle=0.8),
    ambient=dict(color="#3e4478", strength=0.62), lights=0.7, night=True, no_stars=True,
    sky=[(0.0, "#1a1714"), (1.0, "#0c0a09")], clouds=[(0.4, "#161310"), (0.8, "#1a1714")])   # 성 안: 바깥 하늘이 안 보이게 어두운 돌빛
S.LOOKS["cs_blizzard"] = dict(    # 눈보라 치는 밤 숲 (회상)
    exposure=0.7, sat=0.85, contrast=0.07, lift=(0.004, 0.008, 0.02),
    bloom=0.28, bloom_threshold=0.9, bloom_size=0.5,
    haze=dict(color="#5a6888", start=10.0, scale=55.0, max=0.9), dof=_DOF,
    sun=dict(energy=1.5, elev=36.0, az=30.0, color="#c4d0ff", angle=0.8),
    ambient=dict(color="#56628e", strength=0.7), night=True, no_stars=True,
    sky=[(0.0, "#4a5878"), (0.4, "#2e3a5a"), (1.0, "#141a30")], clouds=[(0.4, "#3a4664"), (0.8, "#56627e")])
S.LOOKS["cs_snowdawn"] = dict(    # 마지막 아침: 눈 덮인 숲, 맑은 분홍빛 해돋이
    exposure=0.2, sat=1.0, contrast=0.06, lift=(0.008, 0.006, 0.008),
    bloom=0.25, bloom_threshold=0.9, bloom_size=0.5,
    haze=dict(color="#e8d8e0", start=30.0, scale=140.0, max=0.7), dof=_DOF,
    sun=dict(energy=3.0, elev=14.0, az=-50.0, color="#ffd8b8", angle=0.8),
    ambient=dict(color="#b8c4e0", strength=0.8),
    sky=[(0.0, "#ffd0b0"), (0.12, "#f0c8d0"), (0.45, "#a8bce8"), (1.0, "#6a8ad0")], clouds=[(0.4, "#f0e0e8"), (0.8, "#ffffff")])
S.LOOKS["cs_clock"] = dict(       # 시계탑 안: 시계 판 뒤에서 드는 노란 빛 + 톱니
    exposure=0.5, sat=1.0, contrast=0.08, lift=(0.01, 0.006, 0.0),
    bloom=0.3, bloom_threshold=0.86, bloom_size=0.5, haze=None, dof=_DOF,
    sun=dict(energy=1.6, elev=40.0, az=10.0, color="#ffe0a8", angle=0.8),
    ambient=dict(color="#6a5a48", strength=0.6), lights=1.0, night=True, no_stars=True,
    sky=[(0.0, "#2a2418"), (1.0, "#0a0806")], clouds=[(0.4, "#1a1610"), (0.8, "#2a2418")])

M = S.mat


def stone():
    return S._noise_mat("cs_stone", "#7c7570", "#8c857e", scale=7.0, rough=0.95, bump=0.25)


def stone_dark():
    return S._noise_mat("cs_stone_d", "#55504c", "#625c57", scale=7.0, rough=0.95, bump=0.25)


def floor_tiles():
    return S._brick_mat("cs_floor", "#6e6862", "#7a736c", "#3e3a36", scale=0.3)


def wall_brick():
    return S._brick_mat("cs_wallb", "#857c74", "#93897f", "#5a544e", scale=0.22)


def wood():
    return S._noise_mat("cs_wood", "#5a3a24", "#6a4630", scale=10.0, rough=0.7, bump=0.1)


def carpet():
    return S._noise_mat("cs_carpet", "#7a1e26", "#8a2630", scale=30.0, rough=0.95, bump=0.05)


def snow():
    return S._noise_mat("cs_snow", "#eef2fa", "#dfe6f2", scale=9.0, rough=0.85, bump=0.15)


def flame():
    return emit_mat("cs_flame", "#ffb050", 8.0)


GOLD = "#b8964a"
IRON = "#2e2c30"


def image_mat(name, path, emit=0.0, rough=0.8, alpha=False):
    """이미지 텍스처 재질 (emit > 0 이면 그림 자체가 약하게 빛남: 뒤 배경 그림용)."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = bpy.data.images.load(path, check_existing=True)
    tx.interpolation = "Cubic"
    nt.links.new(tx.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    if emit:
        nt.links.new(tx.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = emit
    if alpha:
        nt.links.new(tx.outputs["Alpha"], b.inputs["Alpha"])
        try:
            m.surface_render_method = "BLENDED"
        except Exception:
            pass
    return m


def panel(name, material, loc, w, h, yaw=0.0, parent=None):
    """세운 그림 판 (앞면 -y 쪽에서 읽힘, 가운데 loc)."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for li, (u, v) in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))):
        uv.data[li].uv = (u, v)
    me.materials.append(material)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    if parent is not None:
        ob.parent = parent
    ob.location = loc
    ob.rotation_euler = (0, 0, math.radians(yaw))
    return ob


def sconce(B, x, y, z, yaw, lights=None, energy=60.0):
    """벽 촛대 (벽에서 +y(로컬) 쪽으로 튀어나옴)."""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

    def P(lx, ly, lz):
        return (x + lx * c - ly * s, y + lx * s + ly * c, z + lz)
    iron = M("cs_iron", IRON, 0.5)
    B.box(P(0, 0.1, 0), (0.35, 0.2, 0.8), iron, yaw)
    B.box(P(0, 0.4, -0.2), (0.12, 0.6, 0.12), iron, yaw)
    B.cone(P(0, 0.7, -0.25), 0.25, 0.3, 0.15, M("cs_gold", GOLD, 0.4), sides=8)
    B.cone(P(0, 0.7, -0.1), 0.1, 0.1, 0.5, M("cs_wax", "#f2e8d4", 0.8), sides=8)
    B.cone(P(0, 0.7, 0.4), 0.07, 0.0, 0.24, flame(), sides=6)
    if lights is not None:
        lights.append(P(0, 1.1, 0.7) + (energy,))


def chandelier(B, x, y, z, r=3.0, n=10, lights=None, energy=90.0):
    iron = M("cs_iron", IRON, 0.5)
    B.box((x, y, z + 6), (0.15, 0.15, 12.0), iron)
    for k in range(n * 3):
        a = 2 * math.pi * k / (n * 3)
        B.box((x + math.cos(a) * r, y + math.sin(a) * r, z), (2 * math.pi * r / (n * 3) + 0.05, 0.18, 0.18), iron,
              math.degrees(a) + 90)
    for k in range(4):
        a = math.pi * k / 4
        B.box((x, y, z + 0.6), (2 * r, 0.12, 0.12), iron, math.degrees(a))
    for k in range(n):
        a = 2 * math.pi * k / n
        cx, cy = x + math.cos(a) * r, y + math.sin(a) * r
        B.cone((cx, cy, z + 0.1), 0.12, 0.12, 0.5, M("cs_wax", "#f2e8d4", 0.8), sides=8)
        B.cone((cx, cy, z + 0.6), 0.08, 0.0, 0.26, flame(), sides=6)
    if lights is not None:
        lights.append((x, y, z - 0.5, energy * n / 4))


def arch_window(B, x, y, z, w, h, yaw, glow="#9fb4ff", strength=1.2):
    """좁고 긴 아치 창 (빛나는 유리 + 돌 테두리 + 십자 창살)."""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))

    def P(lx, ly, lz):
        return (x + lx * c - ly * s, y + lx * s + ly * c, z + lz)
    g = emit_mat("cs_glass_%s" % glow.strip("#"), glow, strength)
    st = stone()
    B.box(P(0, 0, 0), (w, 0.2, h), g, yaw)
    B.cone(P(0, 0, h / 2), w / 2, 0.0, w * 0.6, g, sides=12, rot=math.radians(yaw))
    for bx in (-w / 3, 0.0, w / 3):                                                     # 쇠창살 (갇힌 성)
        B.box(P(bx, 0.12, 0), (0.15, 0.1, h - 0.03), M("cs_iron", IRON, 0.5), yaw)
    B.box(P(0, 0.125, h * 0.1), (w - 0.03, 0.13, 0.15), M("cs_iron", IRON, 0.5), yaw)   # 세로 창살과 면이 겹치지 않게
    B.box(P(-w / 2 - 0.3, 0.1, 0), (0.6, 0.5, h + 0.6), st, yaw)
    B.box(P(w / 2 + 0.3, 0.1, 0), (0.6, 0.5, h + 0.6), st, yaw)
    B.box(P(0, 0.1, -h / 2 - 0.3), (w + 1.2, 0.7, 0.4), st, yaw)


def pillar(B, x, y, h, r=0.9):
    st = stone()
    B.box((x, y, 0.4), (r * 2.6, r * 2.6, 0.8), stone_dark())
    B.cone((x, y, 0.8), r, r, h - 1.6, st, sides=12)
    B.box((x, y, h - 0.4), (r * 2.6, r * 2.6, 0.8), stone_dark())


def banner(B, x, y, z, yaw, col="#6a1e2a", w=2.2, h=5.0):
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    m = M("cs_banner_%s" % col.strip("#"), col, 0.9)
    B.box((x, y, z), (w, 0.1, h), m, yaw)
    B.box((x - s * 0.06, y + c * 0.06, z), (w * 0.3, 0.1, h * 0.6), M("cs_banner_g", "#c9a24a", 0.5), yaw)
    B.box((x, y, z + h / 2 + 0.1), (w + 0.6, 0.18, 0.18), M("cs_gold", GOLD, 0.4), yaw)


def lights(pts, color=(1.0, 0.68, 0.36), radius=0.25, shadow=False):
    import ng_kit as N
    N.lights(pts, color=color, radius=radius, shadow=shadow)

# -*- coding: utf-8 -*-
"""왕국 전투 영상용 소품 (proplib 확장, 전부 직접 모델링).

엔진의 bounce/render/ 에 복사하면 proplib.py 끝의 훅이 BUILDERS 에 더하고, core/propinfo.py 훅이 SIZES 를 더한다.
손에 드는 소품은 앞(+y)이 몸에서 멀어지는 방향 (Roblox 도구 잡기 = 검이 앞을 향함).
"""
import math

GOLD = "#e8b83a"
STEEL = "#d7dde4"
IRON = "#3a3f47"
WOOD = "#7a4f2c"
STONE = "#a9a39a"
STONE2 = "#bdb7ad"
FLAME = "#ff4a1c"


def _blade(k, length, y0, color, edge=None, emit=0.0, width=0.34):
    k.box((width, length, 0.08), (0, y0 + length / 2, 0.0), color, rough=0.2, emit=emit, bevel=0.02)
    k.box((width * 0.55, width * 0.9, 0.08), (0, y0 + length + width * 0.2, 0.0), color, rot=(0, 0, 45), rough=0.2,
          emit=emit, bevel=0.02)                                                     # 끝
    if edge:
        for sx in (-1, 1):
            k.box((0.05, length * 0.96, 0.1), (sx * width / 2, y0 + length / 2, 0.0), edge, emit=6.0, rough=0.3,
                  bevel=0.0)


def sword(k):
    """청람 기사 장검 (은색 날, 파란 손잡이, 금 가드)."""
    k.box((0.2, 0.9, 0.2), (0, -0.35, 0), "#1f3f8a", bevel=0.05)                    # 손잡이
    k.box((0.3, 0.3, 0.3), (0, -0.85, 0), GOLD, bevel=0.08)                         # 폼멜
    k.box((1.1, 0.2, 0.22), (0, 0.15, 0), GOLD, bevel=0.05)                         # 가드
    _blade(k, 3.0, 0.25, STEEL)


def heukyeom(k):
    """흑염: 검은 날에 붉은 불꽃이 흐르는 최강의 검 (날 가장자리와 가운데 홈이 빛남)."""
    k.box((0.22, 1.0, 0.22), (0, -0.4, 0), "#1a1a1e", bevel=0.05)
    k.box((0.34, 0.34, 0.34), (0, -0.95, 0), FLAME, emit=4.0, bevel=0.08)
    k.box((1.3, 0.22, 0.26), (0, 0.15, 0), "#2a2a30", bevel=0.05)
    for sx in (-1, 1):
        k.box((0.3, 0.3, 0.3), (sx * 0.72, 0.15, 0), FLAME, emit=4.0, rot=(0, 0, 45), bevel=0.05)
    _blade(k, 3.4, 0.26, "#1c1c22", edge=FLAME, width=0.42)
    k.box((0.08, 3.0, 0.1), (0, 0.26 + 1.6, 0.0), "#ff8a3a", emit=8.0, rough=0.3, bevel=0.0)    # 가운데 불꽃 홈


def heukyeom_half(k):
    """반으로 갈라진 흑염 (손잡이 + 날 절반, 잘린 면이 빛남)."""
    k.box((0.22, 1.0, 0.22), (0, -0.4, 0), "#1a1a1e", bevel=0.05)
    k.box((0.34, 0.34, 0.34), (0, -0.95, 0), FLAME, emit=4.0, bevel=0.08)
    k.box((1.3, 0.22, 0.26), (0, 0.15, 0), "#2a2a30", bevel=0.05)
    k.box((0.21, 3.2, 0.08), (0.1, 0.26 + 1.6, 0), "#1c1c22", rough=0.2, bevel=0.02)
    k.box((0.05, 3.1, 0.1), (0.21, 0.26 + 1.6, 0), FLAME, emit=6.0, bevel=0.0)
    k.box((0.04, 3.1, 0.1), (0.0, 0.26 + 1.6, 0), "#ffd27a", emit=10.0, bevel=0.0)          # 갈라진 면


def _upright(k, fn, scale=1.0):
    """손 소품을 세워 놓는 버전: 땅에 꽂히거나 하늘에 떠 있는 검 (날이 위, z 위로)."""
    import bpy
    piv = bpy.data.objects.new(k.name + "_up", None)
    bpy.context.scene.collection.objects.link(piv)
    piv.parent = k.root
    piv.location = (0, 0, 1.2 * scale)
    piv.rotation_euler = (math.radians(90), 0, 0)
    piv.scale = (scale, scale, scale)
    before = set(o.name for o in bpy.data.objects)
    fn(k)
    for o in bpy.data.objects:
        if o.name not in before and o.parent == k.root:
            o.parent = piv


def sword_stand(k):
    """하늘에 떠 있거나 땅에 꽂힌 장검 (세로, 날이 위). path 의 pitch 로 기울이고 회전."""
    _upright(k, sword)


def heukyeom_stand(k):
    _upright(k, heukyeom)


def heukyeom_big(k):
    """클로즈업용 흑염 (2.5배, 세로)."""
    _upright(k, heukyeom, 2.5)


def heukyeom_half_stand(k):
    _upright(k, heukyeom_half)


def helmet_drop(k):
    """바닥에 떨어진 형의 투구 (붉은 깃털)."""
    k.box((1.36, 1.36, 1.36), (0, 0, 0.68), "#2c2c33", rough=0.4, bevel=0.12)
    k.box((1.1, 0.2, 1.1), (0, 0, 1.46), "#2c2c33", rough=0.4, bevel=0.06)
    for sx in (-0.3, 0.3):
        k.box((0.42, 0.06, 0.1), (sx, 0.7, 0.86), "#0a0a0a", bevel=0.0)
    for (y, z, h) in ((0.1, 1.7, 0.3), (-0.2, 1.8, 0.3), (-0.5, 1.7, 0.35)):
        k.box((0.18, 0.5, h), (0, y, z), "#c8303a", bevel=0.04)


def cage_cart(k):
    """포로 감옥 마차: 나무 바퀴, 쇠창살 우리 (앞 +y 가 열린 듯 보이지 않게 창살 4면)."""
    k.box((6.0, 4.0, 0.3), (0, 0, 0.15), WOOD, rough=0.8, bevel=0.08)       # 낮은 바닥 (사람이 땅에 섬)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.cyl(0.7, 0.35, (sx * 2.2, sy * 2.2, 0.7), "#5a3a1e", rot=(90, 0, 0), sides=16, rough=0.8)
    for x in [i * 0.75 - 2.65 for i in range(8)]:
        for y in (-1.85, 1.85):
            k.box((0.16, 0.16, 5.4), (x, y, 3.0), IRON, rough=0.4, bevel=0.03)
    for y in [i * 0.75 - 1.5 for i in range(5)]:
        for x in (-2.85, 2.85):
            k.box((0.16, 0.16, 5.4), (x, y, 3.0), IRON, rough=0.4, bevel=0.03)
    k.box((6.0, 4.0, 0.35), (0, 0, 5.9), WOOD, rough=0.8, bevel=0.08)
    k.box((6.2, 0.25, 0.25), (0, -1.9, 3.0), IRON, rough=0.4, bevel=0.03)
    k.box((6.2, 0.25, 0.25), (0, 1.9, 3.0), IRON, rough=0.4, bevel=0.03)


def cage_cut(k):
    """베어진 감옥 마차: 창살이 사선으로 잘려 쓰러짐, 잘린 자리가 빛남."""
    k.box((6.0, 4.0, 0.3), (0, 0, 0.15), WOOD, rough=0.8, bevel=0.08)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.cyl(0.7, 0.35, (sx * 2.2, sy * 2.2, 0.7), "#5a3a1e", rot=(90, 0, 0), sides=16, rough=0.8)
    for i, x in enumerate([i * 0.75 - 2.65 for i in range(8)]):
        h = 1.2 + 0.25 * i
        k.box((0.16, 0.16, h), (x, -1.85, 0.3 + h / 2), IRON, rough=0.4, bevel=0.03)
        k.box((0.2, 0.2, 0.08), (x, -1.85, 0.3 + h), FLAME, emit=8.0, bevel=0.0)
        k.box((0.16, 0.16, 4.2 - h), (x + 0.3, 2.6 + 0.2 * i, 0.15), IRON, rot=(90, 0, 10), rough=0.4, bevel=0.03)
    k.box((6.0, 4.0, 0.35), (1.5, 3.2, 0.4), WOOD, rot=(0, 25, 0), rough=0.8, bevel=0.08)


def cut_line(k):
    """빛나는 베인 선 (가로 10, 얇음). path 의 pitch/yaw 로 기울여 벽 앞에 붙인다."""
    k.box((10.0, 0.12, 0.22), (0, 0, 0), FLAME, emit=12.0, rough=0.3, bevel=0.0)
    k.box((10.4, 0.06, 0.5), (0, -0.04, 0), "#ffb35a", emit=3.0, rough=0.3, bevel=0.0)


def cut_diag(k):
    """벽에 붙는 사선 베인 선 (/ 방향, 길이 14)."""
    k.box((14.0, 0.12, 0.3), (0, 0, 0), FLAME, rot=(0, 32, 0), emit=12.0, rough=0.3, bevel=0.0)
    k.box((14.4, 0.06, 0.7), (0, -0.04, 0), "#ffb35a", rot=(0, 32, 0), emit=3.0, rough=0.3, bevel=0.0)


def cut_diag2(k):
    """\\ 방향 사선 베인 선."""
    k.box((14.0, 0.12, 0.3), (0, 0, 0), FLAME, rot=(0, -32, 0), emit=12.0, rough=0.3, bevel=0.0)
    k.box((14.4, 0.06, 0.7), (0, -0.04, 0), "#ffb35a", rot=(0, -32, 0), emit=3.0, rough=0.3, bevel=0.0)


def wall_chunk(k):
    """성벽 조각 (6x3x5): 무너질 때 path 로 떨어뜨린다."""
    k.box((6.0, 3.0, 5.0), (0, 0, 2.5), STONE, rough=0.9, bevel=0.12)
    for z in (1.6, 3.3):
        k.box((6.05, 3.05, 0.14), (0, 0, z), "#8a847b", rough=0.9, bevel=0.0)
    k.box((0.14, 3.05, 1.6), (1.2, 0, 0.8), "#8a847b", rough=0.9, bevel=0.0)
    k.box((6.0, 0.1, 0.2), (0, -1.5, 4.9), FLAME, emit=6.0, bevel=0.0)


def rubble(k):
    """무너진 성벽 잔해 더미."""
    import random
    r = random.Random(4)
    for i in range(16):
        s = r.uniform(0.8, 2.4)
        k.box((s, s * r.uniform(0.7, 1.2), s * 0.8), (r.uniform(-5, 5), r.uniform(-2.5, 2.5), s * 0.35),
              STONE if i % 2 else STONE2, rot=(r.uniform(-20, 20), r.uniform(-20, 20), r.uniform(0, 90)), rough=0.9,
              bevel=0.1)


def banner_blue(k):
    """청람 깃발 장대 (파란 바탕, 흰 검)."""
    k.cyl(0.14, 9.0, (0, 0, 4.5), WOOD, sides=10)
    k.box((2.4, 0.08, 3.4), (1.3, 0, 7.0), "#2e6fd0", rough=0.7, bevel=0.02)
    k.box((0.25, 0.1, 2.2), (1.3, 0, 7.1), "#f4f4f4", bevel=0.0)
    k.box((1.0, 0.1, 0.22), (1.3, 0, 7.5), "#f4f4f4", bevel=0.0)
    k.sphere(0.25, (0, 0, 9.1), GOLD)


def banner_red(k):
    """적국 깃발 장대 (검붉은 바탕, 주황 불꽃)."""
    k.cyl(0.14, 9.0, (0, 0, 4.5), "#2a1a12", sides=10)
    k.box((2.4, 0.08, 3.4), (1.3, 0, 7.0), "#8e1b24", rough=0.7, bevel=0.02)
    k.box((0.9, 0.1, 1.1), (1.3, 0, 6.8), "#f2a33a", rot=(0, 45, 0), bevel=0.0)
    k.box((0.5, 0.1, 0.9), (1.3, 0, 7.5), FLAME, bevel=0.0)
    k.sphere(0.25, (0, 0, 9.1), "#55555e")


def baby(k):
    """포대기에 싸인 아기 (회상, 손에 안음)."""
    k.box((0.9, 1.4, 0.7), (0, 0, 0.0), "#f4efe2", rough=0.9, bevel=0.25)
    k.box((0.62, 0.5, 0.5), (0, 0.6, 0.12), "#f2c9a0", rough=0.8, bevel=0.15)
    for sx in (-0.13, 0.13):
        k.box((0.08, 0.04, 0.08), (sx, 0.86, 0.2), "#222222", bevel=0.0)


def flag_wave(k):
    """성인식 광장의 장식 깃발 줄 (가로 30, 높이 9)."""
    cols = ("#2e6fd0", "#f2d16b", "#f4f4f4", "#c8303a", "#3e7a3a")
    k.box((30.0, 0.06, 0.06), (0, 0, 9.0), "#3a2a20", bevel=0.0)
    for i in range(20):
        x = -14.25 + i * 1.5
        sag = 0.9 * (1 - ((x / 15.0) ** 2))
        k.box((0.9, 0.05, 1.1), (x, 0, 9.0 - sag - 0.55), cols[i % len(cols)], rot=(0, 0, 0), rough=0.8, bevel=0.0)


BUILDERS = {n: globals()[n] for n in (
    "sword heukyeom heukyeom_half sword_stand heukyeom_stand heukyeom_big heukyeom_half_stand helmet_drop cage_cart "
    "cage_cut cut_line cut_diag cut_diag2 wall_chunk rubble banner_blue banner_red baby flag_wave").split()}

SIZES = {
    "sword": dict(size=(0.3, 3.6, 0.3), hand=True, grip=(0.0, 0.0, -2.25), hold_rot=(-90.0, 0.0, 0.0)),
    "heukyeom": dict(size=(0.4, 4.0, 0.3), hand=True, grip=(0.0, 0.0, -2.25), hold_rot=(-90.0, 0.0, 0.0)),
    "heukyeom_half": dict(size=(0.4, 4.0, 0.3), hand=True, grip=(0.0, 0.0, -2.25), hold_rot=(-90.0, 0.0, 0.0)),
    "baby": dict(size=(0.9, 1.6, 0.7), hand=True),
    "sword_stand": dict(size=(1.1, 0.3, 4.6)),
    "heukyeom_stand": dict(size=(1.3, 0.3, 5.0)),
    "heukyeom_big": dict(size=(3.3, 0.8, 12.5)),
    "heukyeom_half_stand": dict(size=(1.3, 0.3, 5.0)),
    "helmet_drop": dict(size=(1.4, 1.4, 2.0)),
    "cage_cart": dict(size=(6.2, 4.8, 6.1)),
    "cage_cut": dict(size=(7.0, 8.0, 5.0)),
    "cut_line": dict(size=(10.4, 0.2, 0.5)),
    "wall_chunk": dict(size=(6.0, 3.0, 5.0)),
    "cut_diag": dict(size=(12.0, 0.2, 7.5)),
    "cut_diag2": dict(size=(12.0, 0.2, 7.5)),
    "rubble": dict(size=(12.0, 6.0, 2.0)),
    "banner_blue": dict(size=(2.6, 0.3, 9.4)),
    "banner_red": dict(size=(2.6, 0.3, 9.4)),
    "flag_wave": dict(size=(30.0, 0.2, 9.0)),
}

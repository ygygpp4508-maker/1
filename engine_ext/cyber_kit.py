# -*- coding: utf-8 -*-
"""사이버네틱 미래 도시 세트 공통 부품 (6편). 전부 직접 모델링 (상자/원기둥 조합, 발광 재질).

render/ 에 복사해서 setlib/neon_*.py, capsule_room.py, sewer.py, server_room.py, penthouse.py 가 불러 쓴다.
카메라는 +y 에서 원점 쪽을 본다: +y 쪽은 비워 둔다. 1 스터드 = 캐릭터 키의 약 1/5.
"""
import math
import os

import bpy

import sets as S
from sets import Batch, mat, emit_mat, plane

NEON = ("#ff3fa4", "#2ef2ff", "#a45bff", "#ffd23f", "#5bff9a", "#ff6a3d")
FONT = os.path.join(S.ROOT, "assets", "fonts", "BlackHanSans-Regular.ttf")


def text(body, loc, size, color, emit=4.0, yaw=0.0, extrude=0.05, align="CENTER", parent=None):
    """한글 발광 글씨 (Black Han Sans, OFL). 기본은 +y(카메라) 쪽을 바라봄."""
    cu = bpy.data.curves.new("cy_txt", "FONT")
    cu.body = body
    cu.size = size
    cu.extrude = extrude
    cu.align_x = align
    cu.align_y = "CENTER"
    try:
        cu.font = bpy.data.fonts.load(FONT, check_existing=True)
    except Exception:
        pass
    ob = bpy.data.objects.new("cy_txt", cu)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = (math.radians(90), 0, math.radians(180 + yaw))
    ob.data.materials.append(emit_mat("cy_txt_" + color.strip("#"), color, emit) if emit else mat("cy_txtm", color, 0.5))
    if parent is not None:
        ob.parent = parent
    return ob


def light(loc, color, energy, radius=1.0, shadow=False, kind="POINT"):
    L = bpy.data.lights.new("cy_light", kind)
    L.energy = energy
    L.color = tuple(S.hexcol(color)[:3]) if isinstance(color, str) else color
    L.shadow_soft_size = radius
    L.use_shadow = shadow
    ob = bpy.data.objects.new("cy_light", L)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    return ob


def wet_asphalt(name="cy_wet"):
    """비에 젖은 아스팔트: 어둡고 매끈해서 네온이 비침 (레이트레이싱 반사)."""
    m = S._noise_mat(name, "#1a1b24", "#22232e", scale=30.0, rough=0.22, bump=0.02, detail=3.0)
    return m


def mats(lk):
    dark = lk.get("name") != "neon_day"
    return dict(
        wet=wet_asphalt(),
        walk=S._noise_mat("cy_walk", "#3a3d4a", "#43465a", scale=20.0, rough=0.35, bump=0.01, detail=2.0),
        bld=[mat("cy_b%d" % i, c, 0.55) for i, c in enumerate(("#1c2030", "#262a3d", "#2e2a40", "#1a2230", "#33384a"))],
        trim=mat("cy_trim", "#5a6278", 0.35),
        metal=mat("cy_metal", "#8a93a6", 0.25),
        black=mat("cy_black", "#0c0d12", 0.4),
        white=mat("cy_white", "#e9edf3", 0.3),
        glass=mat("cy_glass", "#3a5a78", 0.05),
        win=[emit_mat("cy_w%d" % i, c, s) for i, (c, s) in
             enumerate((("#9fd8ff", 1.1), ("#ffd9a0", 1.0), ("#ff9bd0", 1.2), ("#7ef7ff", 1.3)))],
        neon=[emit_mat("cy_n%d" % i, c, 5.0) for i, c in enumerate(NEON)],
        dark=dark,
    )


def building(B, m, rng, x, y, w, d, h, face=1, windows=True):
    """네온 고층 빌딩: 몸통, 층마다 발광 창문 줄, 꼭대기 안테나/띠. face: 창문이 보이는 쪽 (+1 = +y)."""
    body = m["bld"][rng.randrange(len(m["bld"]))]
    B.box((x, y, h / 2), (w, d, h), body)
    B.box((x, y, h + 0.4), (w + 0.6, d + 0.6, 0.8), m["trim"])
    if windows:
        win = m["win"][rng.randrange(len(m["win"]))]
        fy = y + face * (d / 2 + 0.06)
        cols = max(1, int(w / 2.6))
        for z in range(4, int(h) - 2, 4):
            if rng.random() < 0.12:
                continue
            for c in range(cols):
                if rng.random() < 0.3:
                    continue
                xx = x - w / 2 + (c + 0.5) * w / cols
                B.box((xx, fy, z), (w / cols * 0.45, 0.12, 1.1), win)
    if rng.random() < 0.6:                                   # 꼭대기 발광 띠
        B.box((x, y + face * (d / 2 + 0.1), h - 1.2), (w * 0.96, 0.15, 0.35), m["neon"][rng.randrange(len(NEON))])
    if rng.random() < 0.4:
        B.box((x + rng.uniform(-w / 4, w / 4), y, h + 4.0), (0.4, 0.4, 8.0), m["metal"])
        B.box((x, y, h + 8.2), (0.8, 0.8, 0.8), m["neon"][0])


def city_block(B, m, rng, x0, x1, y, depth=(10, 18), height=(30, 90), face=1, gap=1.5):
    x = x0
    while x < x1:
        w = rng.uniform(9, 18)
        d = rng.uniform(*depth)
        h = rng.uniform(*height)
        building(B, m, rng, x + w / 2, y - face * d / 2, w, d, h, face)
        x += w + gap


def neon_sign(B, m, x, y, z, w, h, color_i, face=1, frame=True):
    """세로/가로 네온 간판 (발광 판 + 검은 테두리)."""
    if frame:
        B.box((x, y, z), (w + 0.4, 0.3, h + 0.4), m["black"])
    B.box((x, y + face * 0.2, z), (w, 0.12, h), m["neon"][color_i % len(NEON)])


def rail(B, m, y, z, x0=-260, x1=260, pillar_every=40):
    """공중 자기부상 레일 (x 방향)."""
    B.box(((x0 + x1) / 2, y, z), (x1 - x0, 3.2, 1.0), m["trim"])
    B.box(((x0 + x1) / 2, y, z + 0.55), (x1 - x0, 0.6, 0.15), m["neon"][1])
    for x in range(int(x0), int(x1), pillar_every):
        B.box((x, y, z / 2), (1.6, 1.6, z), m["metal"])
        B.box((x, y, z - 1.2), (3.6, 3.6, 1.2), m["trim"])


def belora_tower(B, m, x, y, h=260.0):
    """벨로라 타워: 도시 한가운데 가장 높은 금빛 탑 (어느 세트에서나 멀리 보임)."""
    gold = emit_mat("cy_gold", "#ffcf5a", 3.0)
    body = mat("cy_tower", "#232634", 0.3)
    for k, (w, z0, z1) in enumerate(((38, 0, h * 0.45), (30, h * 0.45, h * 0.75), (20, h * 0.75, h * 0.95))):
        B.box((x, y, (z0 + z1) / 2), (w, w, z1 - z0), body)
        B.box((x, y, z1), (w + 2, w + 2, 1.5), gold)
        for z in range(int(z0) + 6, int(z1) - 2, 6):
            B.box((x, y + w / 2 + 0.1, z), (w * 0.9, 0.2, 0.6), m["win"][1])
    B.box((x, y, h * 0.95 + 18), (2.0, 2.0, 36), gold)
    B.box((x, y + 20, h * 0.5), (34, 1.0, 50), emit_mat("cy_tower_ad", "#ffd86a", 1.6))      # 대형 전광판 면


def street_lamp(B, m, x, y, face=1):
    B.box((x, y, 5.0), (0.35, 0.35, 10.0), m["metal"])
    B.box((x, y + face * 1.2, 10.0), (0.3, 2.6, 0.3), m["metal"])
    B.box((x, y + face * 2.3, 9.75), (1.4, 0.8, 0.25), emit_mat("cy_lamp", "#c9f6ff", 8.0))


def drones_far(B, m, rng, n=14, y0=-80, y1=-30, z0=26, z1=60, x0=-80, x1=80):
    """하늘길을 떠다니는 작은 드론 불빛 (정지, 배경용)."""
    for _ in range(n):
        x, y, z = rng.uniform(x0, x1), rng.uniform(y0, y1), rng.uniform(z0, z1)
        B.box((x, y, z), (1.4, 1.4, 0.35), m["black"])
        B.box((x, y, z - 0.25), (0.4, 0.4, 0.15), m["neon"][rng.choice((0, 1))])


def holo_billboard(B, m, x, y, z, w, h, color_i, face=1):
    """반투명 홀로그램 광고판 (가로 줄무늬)."""
    for k in range(int(h / 0.8)):
        B.box((x, y, z - h / 2 + k * 0.8 + 0.4), (w, 0.06, 0.5), m["neon"][color_i % len(NEON)])


def backdrop(rng, lk, front_y=-16.0, far=True, tower=(40.0, -260.0)):
    """거리 뒤(-y)로 빌딩 숲 + 레일 + 타워 + 앞(+y) 먼 빌딩 (역방향 샷용)."""
    m = mats(lk)
    B = Batch("cy_city")
    city_block(B, m, rng, -150, 150, front_y, depth=(10, 16), height=(28, 70))
    city_block(B, m, rng, -220, 220, front_y - 40, depth=(14, 22), height=(60, 140))
    if far:
        city_block(B, m, rng, -320, 320, front_y - 110, depth=(18, 26), height=(90, 200))
        city_block(B, m, rng, -200, 200, 120, depth=(12, 18), height=(40, 110), face=-1)
    if tower:
        belora_tower(B, m, tower[0], tower[1])
    drones_far(B, m, rng)
    B.build()
    return m


def neon_fills(points, color=(0.75, 0.7, 1.0)):
    """얼굴이 읽히게 하는 그림자 없는 보조광 (x, y, z, energy)."""
    for (x, y, z, e) in points:
        L = bpy.data.lights.new("cy_fill", "POINT")
        L.energy = e
        L.color = color
        L.shadow_soft_size = 6.0
        L.use_shadow = False
        ob = bpy.data.objects.new("cy_fill", L)
        bpy.context.scene.collection.objects.link(ob)
        ob.location = (x, y, z)


def room_shell(name, w, d, h, floor_m, wall_m, ceil_m=None):
    """실내 방: 바닥 + 뒤/옆 벽 (+y 앞은 열림, cutaway 로 카메라 쪽 벽 숨김)."""
    obs = []
    obs.append(S.box(name + "_floor", (0, 0, -0.05), (w, d, 0.1), floor_m, bevel=0))
    back = S.box(name + "_back", (0, -d / 2, h / 2), (w, 0.6, h), wall_m, bevel=0)
    left = S.box(name + "_left", (-w / 2, 0, h / 2), (0.6, d, h), wall_m, bevel=0)
    right = S.box(name + "_right", (w / 2, 0, h / 2), (0.6, d, h), wall_m, bevel=0)
    S.cutaway([back], (0, -d / 2, 0), (0, 1, 0))
    S.cutaway([left], (-w / 2, 0, 0), (1, 0, 0))
    S.cutaway([right], (w / 2, 0, 0), (-1, 0, 0))
    if ceil_m is not None:
        c = S.box(name + "_ceil", (0, 0, h), (w, d, 0.3), ceil_m, bevel=0)
        S.cutaway([c], (0, 0, h), (0, 0, -1))
    return back, left, right


def window_city(x, y, z, w, h, rng, face=1):
    """창밖 야경 (실내 세트용): 보랏빛 하늘 위에 높이가 다른 빌딩 실루엣, 빌딩마다 격자 창문 불빛."""
    B = Batch("cy_winview")
    sky = emit_mat("cy_winsky", "#2a1650", 1.0)
    B.box((x, y, z), (w, 0.1, h), sky)
    bl = mat("cy_winbld", "#0c0e1a", 0.6)
    cols = [emit_mat("cy_wv%d" % i, c, 2.2) for i, c in enumerate(("#9fd8ff", "#ffd9a0", "#ff9bd0", "#7ef7ff"))]
    bx = x - w / 2
    while bx < x + w / 2:
        bw = min(rng.uniform(2.5, 6.0), x + w / 2 - bx)
        bh = rng.uniform(0.35, 0.95) * h
        z0 = z - h / 2
        B.box((bx + bw / 2, y + face * 0.04, z0 + bh / 2), (bw * 0.94, 0.05, bh), bl)
        c = cols[rng.randrange(4)]
        nx, nz = max(1, int(bw / 0.7)), max(1, int(bh / 0.9))
        for i in range(nx):
            for j in range(nz):
                if rng.random() < 0.55:
                    B.box((bx + (i + 0.5) * bw / nx, y + face * 0.08, z0 + (j + 0.5) * bh / nz), (0.22, 0.04, 0.3), c)
        bx += bw
    B.build(shadows=False)

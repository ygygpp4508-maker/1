"""cs_clock: 11편 시계탑 안. 방 x -14..14, y -14..10, 높이 34.
뒤 벽(y -14) 가운데 높이 16에 지름 18 둥근 시계 판 (뒤에서 비치는 크림색 빛, 눈금만 있고 글자 없음).
바늘은 소품 clock_hands_1159 / clock_hands_1200 을 (0, -13.2, 16) 에. 큰 종은 소품 bell 을 (0, -2, 30) 에 매달아 흔든다.
나무 바닥 + 난간, 양옆 벽의 큰 톱니바퀴(소품 gear 를 yaw 로 돌림), 나무 들보.
"""
import math

import castle_kit as CK
from sets import Batch, emit_mat, mat, plane, cutaway

X0, X1, Y0, Y1, H = -14.0, 14.0, -14.0, 10.0, 34.0
CZ, CR = 16.0, 9.0


def build(rng, lk):
    plane("csk_floor", X0 - 30, Y0 - 30, X1 + 30, Y1 + 30, 0.0, CK.wood())
    lp = []
    wall = CK.wall_brick()
    B = Batch("csk_back")
    B.box((0, Y0 - 0.5, H / 2), (X1 - X0, 1.0, H), wall)
    cutaway(B.build(), (0, Y0, 0), (0, 1, 0))
    import bpy
    D = Batch("csk_dial")                                                     # 시계 판 (세운 원판: y 축으로 세운 실린더)
    face = emit_mat("csk_face", "#f4e6c0", 0.55)
    ink = mat("csk_tick", "#2a2018", 0.5)
    n = 96
    for k in range(n):                                                         # 원판을 얇은 띠들로 (세운 원)
        a0 = 2 * math.pi * k / n
        x0, z0 = math.cos(a0) * CR, math.sin(a0) * CR
        w = 2 * math.pi * CR / n + 0.05
    bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=CR, depth=0.2, location=(0, Y0 + 0.4, CZ),
                                        rotation=(math.pi / 2, 0, 0))           # 원판: 매끈한 원 (가장자리 계단 없음)
    _dial = bpy.context.active_object
    bpy.ops.mesh.primitive_cylinder_add(vertices=128, radius=CR + 0.9, depth=0.5, location=(0, Y0 + 0.05, CZ),
                                        rotation=(math.pi / 2, 0, 0))           # 돌 테두리 (세운 원판)
    bpy.context.active_object.name = "csk_dial_stone"
    bpy.context.active_object.data.materials.append(CK.stone_dark())
    _dial.name = "csk_dial_face"
    _dial.data.materials.append(face)
    for _p in _dial.data.polygons:
        _p.use_smooth = False
    for k in range(60):                                                        # 눈금 (5분마다 굵게)
        a = 2 * math.pi * k / 60
        big = k % 5 == 0
        r0 = CR - (1.4 if big else 0.7)
        cx, cz = math.cos(a) * (r0 + CR) / 2, math.sin(a) * (r0 + CR) / 2
        s = 0.55 if big else 0.25
        D.box((cx, Y0 + 0.6, CZ + cz), (s, 0.1, s), ink)
    D.build()
    # 눈금이 반지름 방향을 향하도록 회전 (Batch 는 yaw 만 되므로 오브젝트로 따로)
    for ob in list(bpy.data.objects):
        pass
    bpy.ops.mesh.primitive_torus_add(major_radius=CR + 0.3, minor_radius=0.45, major_segments=128, minor_segments=12,
                                     location=(0, Y0 + 0.5, CZ), rotation=(math.pi / 2, 0, 0))   # 금테: 매끈한 고리
    _ring = bpy.context.active_object
    _ring.name = "csk_ring"
    _ring.data.materials.append(mat("cs_gold", CK.GOLD, 0.4))
    for _p in _ring.data.polygons:
        _p.use_smooth = True
    for side, xw in ((1, X0), (-1, X1)):
        W = Batch("csk_side%d" % side)
        W.box((xw - side * 0.5, (Y0 + Y1) / 2, H / 2), (1.0, Y1 - Y0, H), wall)
        for z in (5.0, 14.0, 23.0):
            CK.sconce(W, xw, -4.0, z, -90 * side, lp)
        cutaway(W.build(), (xw, 0, 0), (side, 0, 0))
    F = Batch("csk_front")
    F.box((0, Y1 + 0.5, H / 2), (X1 - X0, 1.0, H), wall)
    cutaway(F.build(), (0, Y1, 0), (0, -1, 0))
    Cg = Batch("csk_ceil")
    Cg.box((0, (Y0 + Y1) / 2, H + 0.5), (X1 - X0 + 2, Y1 - Y0 + 2, 1.0), CK.wood())
    cutaway(Cg.build(), (0, 0, H), (0, 0, -1))
    Bm = Batch("csk_beams")                                                    # 나무 들보와 기둥, 난간
    wd = CK.wood()
    for x in (-10.0, 10.0):
        Bm.box((x, -9.0, H / 2), (1.0, 1.0, H), wd)
        Bm.box((x, 6.0, H / 2), (1.0, 1.0, H), wd)
    for z in (11.0, 26.0):
        for sx in (-1, 1):
            Bm.box((sx * 12.0, -9.0, z), (4.0, 0.9, 0.9), wd)
    Bm.box((0, -2.0, 31.0), (X1 - X0, 0.8, 0.8), wd)
    Bm.build()
    CK.lights(lp, color=(1.0, 0.68, 0.36), radius=0.3)
    CK.lights([(0, Y0 + 3.0, CZ, 1400), (0, 2.0, 8.0, 600)], color=(1.0, 0.86, 0.6), radius=4.0)

# -*- coding: utf-8 -*-
"""ud_barn: 30편 나래네 작은 헛간 안, 밤 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 방 [-8..8, -7..19]. 옆벽 높이 8, 박공지붕 꼭대기 12.6. 옆벽·바닥·지붕은 y 46 까지 뻗음 (앞 벽 y=19 는 카메라가 밖이면 숨음).
- 상자 자리: 가운데 (0, 0), 폭 6 x 깊이 5 (x -3.3..3.3, y -3..3 은 천장까지 비움).
- 뒤 벽 (y=-7): 화면 오른쪽 위 둥근 창 (x -2.0, z 8.3, 달이 보임), 화면 왼쪽 도구 선반 (x 2.3), 건초 묶음 (x 5.9).
- 화면 오른쪽 안쪽: 건초 다락 (x -8..-4.2, z 6.3) 과 기댄 사다리 (x -5.4).
- 옆벽: 화면 왼쪽 (x=8) 걸린 도구, 화면 오른쪽 (x=-8) 헛간 문 (y 9).
- 등불: 들보에 걸린 큰 등 (3.9, -1.2) 화면 왼쪽.
  카메라 뒤쪽 (6.4, 12) 등은 늘 켜져 있고, (-6.4, 6.8) 등은 warm 에서만 켜짐.
룩: ud_barn_night(달빛 + 등불) / ud_barn_warm(온통 따뜻한 등불).
"""
import math
import random

import gp_kitb as GB
import pk_kita as P
import sets as S
import ud_kitc as U
import yg_kitb as Y

K, M = U.K, U.M
X, YB, YF, YE, EAVE, RIDGE = 8.0, -7.0, 19.0, 46.0, 8.0, 12.6
WX, WZ, WR = -2.0, 8.3, 1.35                                    # 둥근 창
BAYS = (-1.2, 6.8, 12.0, 17.2, 24.0, 32.0, 40.0)                 # 기둥과 들보의 y


def roof_z(x):
    return RIDGE - (RIDGE - EAVE) * abs(x) / X


def build(rng, lk):
    warm = lk.get("ud") == "warm"
    rng = random.Random(3003)
    dark, mid, light = U.wood("dark"), U.wood("mid"), U.wood("light")
    F = K.Batch("ud_floor")
    F.box((0.0, (YE + YB - 0.6) / 2, -0.5), (2 * X + 17.0, YE - YB + 0.6, 1.0), U.barn_floor())
    F.build()
    back_wall(dark, mid, light, rng)
    loft_side(dark, mid, light, rng)
    left_wall(dark, mid, light, rng)
    right_wall(dark, mid, light)
    front_wall(dark, mid, light)
    roof(dark, mid)
    # ---------------- 창 밖: 달과 별, 땅
    Y.heaven("night", random.Random(29), moon=(-86.0, 118.0, 34.0))
    S.plane("ud_ground", -200.0, -300.0, 200.0, YB - 1.2, -1.0, M("ud_grass", "#4f7f7c", 0.95, spec=0.05))
    # ---------------- 등불과 빛
    with K.cut((0.0, 0.0, 10.0), (0.0, 0.0, -1.0)):
        U.lamp(3.9, -1.2, 7.4, 9.6, 1.3, True, 380.0 if warm else 620.0, "#ffcc96" if warm else "#ffb866")
        U.lamp(-6.4, 6.8, 7.3, 8.4, 1.1, warm, 260.0, "#ffcc96")
        U.lamp(6.4, 12.0, 7.3, 8.4, 1.1, True, 260.0 if warm else 320.0, "#ffcc96" if warm else "#ffb866")
    if warm:
        for x, y, e, z in ((0.3, 3.5, 560.0, 6.6), (0.0, 13.5, 460.0, 6.6), (0.0, 32.0, 460.0, 6.6)):
            K.area((x, y, 9.3), "#ffeedd", e, size=z).data.use_shadow = y < 10
        K.front_fill("#fff0de", 1.0)
        S.sun(0.5, 14.0, 180.0, "#ffe2c0", 20.0, False).data.specular_factor = 0.0
    else:
        for x, y, e, z in ((-1.6, 2.0, 640.0, 6.4), (0.0, 13.5, 480.0, 6.6), (0.0, 32.0, 480.0, 6.6)):
            K.area((x, y, 9.3), "#9cbcff", e, size=z).data.use_shadow = y < 10
        S.point((WX, YB + 2.0, WZ), "#8fb4ff", 420.0, 0.9).data.use_shadow = False                        # 창에서 번지는 달빛
        K.front_fill("#e8ecff", 1.1)
        S.sun(0.5, 14.0, 180.0, "#bcd0ff", 20.0, False).data.specular_factor = 0.0


def gable(name, y0, y1, m, hole=None):
    """박공벽 한 장 (hole = (x, z, 반쪽 크기) 네모 구멍). 면은 이어 붙이고 겹치지 않음."""
    xs = [-X - 0.5, 0.0, X + 0.5]
    if hole:
        xs += [hole[0] - hole[2], hole[0] + hole[2]]
    xs = sorted(xs)
    B = K.Batch(name)
    vs, fs = B.parts.setdefault(m, ([], []))

    def prism(a, b, za, zb, ta, tb):
        o = len(vs)
        for y in (y0, y1):
            vs.extend([(a, y, za), (b, y, zb), (b, y, tb), (a, y, ta)])
        fs.extend([tuple(o + i for i in f) for f in ((0, 1, 2, 3), (7, 6, 5, 4), (4, 5, 1, 0), (3, 2, 6, 7))])
    for a, b in zip(xs, xs[1:]):
        ta, tb = roof_z(a) + 0.35, roof_z(b) + 0.35
        if hole and a >= hole[0] - hole[2] - 1e-6 and b <= hole[0] + hole[2] + 1e-6:
            zc, h = hole[1], hole[2]
            prism(a, b, -0.3, -0.3, zc - h, zc - h)
            prism(a, b, zc + h, zc + h, ta, tb)
        else:
            prism(a, b, -0.3, -0.3, ta, tb)
    obs = B.build()
    import bpy
    import bmesh
    for ob in (obs if isinstance(obs, (list, tuple)) else [obs]):
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(ob.data)
        bm.free()
    bpy.context.view_layer.update()


def back_wall(dark, mid, light, rng):
    with K.cut((0.0, YB + 0.3, 0.0), (0.0, 1.0, 0.0)):
        gable("ud_back", YB - 0.7, YB, U.plank_mat("x"), (WX, WZ, WR + 0.12))
        U.round_frame(WX, YB - 0.02, WZ, WR, WR + 0.72, 0.66, light)
        G = K.SB("ud_bars")                                                                            # 굵은 십자 창살
        K.capsule(G, (WX, YB - 0.1, WZ - WR - 0.1), (WX, YB - 0.1, WZ + WR + 0.1), 0.12, light, 16)
        K.capsule(G, (WX - WR - 0.1, YB - 0.1, WZ), (WX + WR + 0.1, YB - 0.1, WZ), 0.11, light, 16)
        G.build()
        B = K.Batch("ud_back2")
        B.box((0.0, YB + 0.04, 0.4), (2 * X, 0.3, 0.86), mid)
        for x in (-7.7, 0.0, 4.35, 7.7):
            B.box((x, YB + 0.1, (roof_z(x) + 0.1) / 2), (0.62, 0.5, roof_z(x) + 0.2), dark)
        B.box((0.0, YB + 0.16, 5.6), (2 * X, 0.5, 0.56), dark)
        K.bev(B.build(), 0.06)
        # 도구 선반 (가로대 위쪽, 상자 위로 보이는 높이)
        G = K.SB("ud_shelfg")
        for z in (6.25, 7.75):
            K.rbox("ud_shelf", (2.2, YB + 0.72, z), (3.0, 1.2, 0.22), light, bevel=0.07)
            for s in (-1, 1):
                K.rbox("ud_brk", (2.2 + s * 1.05, YB + 0.5, z - 0.32), (0.24, 0.76, 0.5), mid, bevel=0.06)
        jar = lambda x, z, s, c: P.lathe(G, x, YB + 0.76, [(0.3 * s, z), (0.44 * s, z + 0.1 * s), (0.5 * s, z + 0.5 * s), (0.38 * s, z + 0.84 * s), (0.32 * s, z + 0.92 * s), (0.4 * s, z + 1.04 * s), (0.34 * s, z + 1.08 * s), (0.02, z + 1.06 * s)], M("ud_jar" + c[1:], c, 0.6), 32)  # noqa: E731
        jar(1.25, 6.34, 0.9, "#7fb8a4")
        jar(3.2, 6.34, 0.78, "#e07a62")
        jar(1.35, 7.84, 0.72, "#f0b45c")
        P.lathe(G, 2.25, YB + 0.76, [(0.36, 6.34), (0.5, 7.0), (0.54, 7.02), (0.54, 7.12), (0.44, 7.12), (0.4, 6.9), (0.02, 6.88)], M("ud_pail", "#8a97b0", 0.45, spec=0.4), 36)
        K.rbox("ud_tbox", (2.85, YB + 0.76, 8.14), (1.3, 0.76, 0.6), M("ud_tbox", "#5f8fc0", 0.6), bevel=0.1)
        G.build()
    # 건초 묶음 더미 (화면 왼쪽 안쪽)
    U.bale(5.0, -5.6, 0.0, 0.0, 0)
    U.bale(7.0 - 0.35, -3.6, 0.0, 90.0, 1)
    U.bale(5.75, -5.62, 1.28, 0.0, 1)
    U.bale(5.3, -5.66, 2.56, 0.0, 0, (2.3, 1.5, 1.2))
    G = K.SB("ud_heap0")
    U.heap(G, 6.6, -1.2, 0.0, 1.15, 0.95, rng)
    G.build()


def loft_side(dark, mid, light, rng):
    """화면 오른쪽 안쪽의 건초 다락, 사다리, 통."""
    z = 6.3
    B = K.Batch("ud_loft")
    B.box((-6.05, -5.4, z - 0.16), (3.7, 3.0, 0.32), mid)
    B.box((-6.05, -3.98, z - 0.42), (3.8, 0.42, 0.62), dark)
    B.box((-4.3, -3.98, z / 2 - 0.3), (0.5, 0.5, z - 0.5), dark)
    K.bev(B.build(), 0.06)
    G = K.SB("ud_loft_hay")
    U.heap(G, -6.2, -5.5, z, 1.45, 1.3, rng, 1)
    U.heap(G, -6.4, -5.6, 0.0, 1.2, 1.0, rng, 0)
    G.build()
    U.ladder(-5.7, -2.2, 0.0, -3.62, 7.5)
    G = K.SB("ud_barrel")
    P.barrel(G, -6.95, 0.4, 0.0, 0.8, 2.0, 40, U.wood("mid"), M("ud_iron", "#5b6476", 0.5, spec=0.4))
    G.build()


def side_common(sx, dark, mid, name):
    B = K.Batch(name)
    B.box((sx * (X + 0.4), (YB + YE) / 2 - 0.3, 4.1), (0.8, YE - YB + 0.8, 8.8), U.plank_mat("y"))
    B.build()
    B = K.Batch(name + "2")
    for y in BAYS:
        B.box((sx * (X - 0.08), y, 4.1), (0.5, 0.62, 8.3), dark)
    B.box((sx * (X - 0.12), (YB + YE) / 2, 7.75), (0.56, YE - YB - 0.1, 0.6), dark)
    return B


def left_wall(dark, mid, light, rng):
    with K.cut((X - 0.3, 0.0, 0.0), (-1.0, 0.0, 0.0)):
        B = side_common(1, dark, mid, "ud_left")
        B.box((X - 0.02, (YB + YE) / 2, 0.4), (0.3, YE - YB - 0.1, 0.86), mid)
        K.bev(B.build(), 0.06)
        K.rbox("ud_peg", (X - 0.12, 4.2, 6.3), (0.36, 4.2, 0.44), light, bevel=0.07)
        G, st, h = K.SB("ud_tools"), M("ud_steel", "#93a0b8", 0.45, spec=0.4), U.wood("pale")
        px = X - 0.62
        for y in (2.9, 4.2, 5.5):
            K.capsule(G, (X - 0.2, y, 6.2), (X - 0.72, y, 6.34), 0.1, dark, 14)
            K.capsule(G, (px, y, 2.6), (px, y, 6.6), 0.12, h, 16)
        K.rbox("ud_shovel", (px, 2.9, 2.1), (0.2, 1.0, 1.3), st, bevel=0.09, seg=4)                     # 삽
        K.capsule(G, (px, 3.72, 2.6), (px, 4.68, 2.6), 0.12, st, 16)                                      # 쇠스랑
        for q in (3.76, 4.2, 4.64):
            K.capsule(G, (px, q, 2.6), (px, q, 1.5), 0.1, st, 14)
        K.loft(G, [K.oval(px, 5.5, zz, a, b, 28) for a, b, zz in ((0.14, 0.2, 2.75), (0.22, 0.42, 2.5), (0.24, 0.6, 1.5), (0.2, 0.56, 1.44))], U.hay(0))   # 빗자루
        G.build()
        U.bale(6.75, 9.4, 0.0, 90.0, 0)
        U.bale(6.75, 14.6, 0.0, 90.0, 1)
        U.bale(6.8, 14.4, 1.28, 90.0, 0)


def right_wall(dark, mid, light):
    with K.cut((-X + 0.3, 0.0, 0.0), (1.0, 0.0, 0.0)):
        B = side_common(-1, dark, mid, "ud_right")
        for y0, y1 in ((YB, 6.9), (11.9, YE)):
            B.box((-X + 0.02, (y0 + y1) / 2, 0.4), (0.3, y1 - y0 - 0.1, 0.86), mid)
        B.box((-X + 0.14, 9.4, 7.0), (0.6, 5.3, 0.6), dark)
        K.bev(B.build(), 0.06)
        K.rbox("ud_door", (-X + 0.1, 9.4, 3.35), (0.4, 4.5, 6.7), light, bevel=0.08)                     # 큰 널문 + Z 버팀대
        for z in (0.95, 5.75):
            K.rbox("ud_doorb", (-X + 0.34, 9.4, z), (0.24, 4.2, 0.62), mid, bevel=0.06)
        B = K.Batch("ud_doorz")
        GB.beam(B, (-X + 0.32, 7.55, 1.2), (-X + 0.32, 11.25, 5.5), 0.2, 0.56, mid)
        K.bev(B.build(), 0.05)
        K.rbox("ud_latch", (-X + 0.5, 7.7, 3.35), (0.26, 0.9, 0.3), M("ud_iron", "#5b6476", 0.5, spec=0.4), bevel=0.08)


def front_wall(dark, mid, light):
    """반대 샷에서 보이는 앞 벽."""
    with K.cut((0.0, YF - 1.9, 0.0), (0.0, -1.0, 0.0)):
        gable("ud_front", YF, YF + 0.7, U.plank_mat("x"))
        B = K.Batch("ud_front2")
        for x in (-4.6, 0.0, 4.6):
            B.box((x, YF - 0.08, (roof_z(x) + 0.1) / 2), (0.62, 0.5, roof_z(x) + 0.2), dark)
        B.box((0.0, YF - 0.14, 5.6), (2 * X, 0.5, 0.56), dark)
        B.box((0.0, YF - 0.02, 0.4), (2 * X, 0.3, 0.86), mid)
        K.bev(B.build(), 0.06)
        U.bale(-5.6, YF - 1.15, 0.0, 0.0, 1)
        U.bale(-2.7, YF - 1.15, 0.0, 0.0, 0)
        U.bale(-4.2, YF - 1.12, 1.28, 0.0, 0)
        G = K.SB("ud_front_b")
        P.barrel(G, 3.2, YF - 1.2, 0.0, 0.85, 2.2, 40, U.wood("mid"), M("ud_iron", "#5b6476", 0.5, spec=0.4))
        P.barrel(G, 5.3, YF - 1.25, 0.0, 0.95, 2.6, 40, U.wood("mid"), M("ud_iron", "#5b6476", 0.5, spec=0.4))
        G.build()


def roof(dark, mid):
    """박공지붕 두 장 + 서까래 + 가로 들보."""
    a = math.atan2(RIDGE - EAVE, X)
    n = (math.sin(a), math.cos(a))
    for s in (-1, 1):
        with K.cut((0.0, 0.0, RIDGE + 0.5), (-s * n[0], 0.0, -n[1])):
            B = K.Batch("ud_roof")
            vs, fs = B.parts.setdefault(U.plank_mat("y"), ([], []))
            e = X + 0.9
            for y in (YB - 0.7, YE):
                vs.extend([(0.0, y, RIDGE), (s * e, y, roof_z(e)), (s * e, y, roof_z(e) + 0.6), (0.0, y, RIDGE + 0.6)])
            fs.extend([(0, 1, 5, 4), (3, 7, 6, 2), (0, 3, 2, 1), (4, 5, 6, 7), (1, 2, 6, 5), (0, 4, 7, 3)] if s > 0 else
                      [(4, 5, 1, 0), (2, 6, 7, 3), (1, 2, 3, 0), (7, 6, 5, 4), (5, 6, 2, 1), (3, 7, 4, 0)])
            B.build()
            B = K.Batch("ud_rafter")
            for y in BAYS:
                x1 = s * (X + 0.1)
                GB.beam(B, (s * 0.02, y, RIDGE - 0.24), (x1, y, roof_z(x1) - 0.24), 0.6, 0.7, dark)
            K.bev(B.build(), 0.06)
    with K.cut((0.0, 0.0, 10.2), (0.0, 0.0, -1.0)):
        B = K.Batch("ud_tie")
        for y in BAYS:
            B.box((0.0, y, 9.75), (9.4, 0.5, 0.56), dark)
        B.box((0.0, (YB + YE) / 2, RIDGE - 0.5), (0.56, YE - YB - 0.1, 0.76), dark)
        K.bev(B.build(), 0.06)

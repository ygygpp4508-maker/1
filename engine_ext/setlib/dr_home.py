# -*- coding: utf-8 -*-
"""dr_home: 23편 지오네 아파트 거실 겸 주방 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 바닥 [-10..10, -8..8], 천장 9.6. 뒤 벽 안쪽 면 y=-6.95 (두께 0.5), 옆 벽 x=±10, 앞 벽 y=8.
  바닥·천장·옆벽은 카메라가 앞 벽 밖으로 나가는 넓은 장면용으로 y=45 까지 뻗음. 천장은 카메라 z 9.6 아래면 늘 보임.
- 문 자리: 뒤 벽 구멍 x -2.1..2.1, z 0..7.2. dr_door_* 를 (0,-7,0) 에 세움. 구멍 뒤는 비어 있음 (문 소품이 반드시 막아야 함).
- 냉장고 자리 (6.6,-5.6,0) 폭 3.4. 주방 조리대: 왼쪽 벽 x 8.45..10 (y -6.9..2.6, 윗면 3.05), 뒤 벽 작은 조리대 x 2.75..4.6.
- TV 장: 가운데 (-6.4,-5.8), x -9.1..-3.7, 윗면 z 1.5. TV 는 (-6.4,-5.6,1.5) 에 놓음.
- 소파: 오른쪽 벽 (-8.4,0.8), +x 를 봄, 앉는 면 1.35. 창: x=-10, y -1.9..3.5, z 3.6..7.8. 화분 (-8.5,5.7).
- 둥근 깔개 가운데 (0,1.4) 반지름 4.2 (바닥 재질 안, 두께 0).
룩: dr_home_day, dr_home_eve. 카메라가 벽 밖이면 그 벽과 붙은 것이 숨는다.
"""
import math
import random

import cl_kit as C
import dr_kita as D
import sets as S

X, YB, YF, CEIL = 10.0, -6.95, 8.0, 9.6
YE = 45.0            # 바닥·천장·옆벽이 앞으로 뻗는 끝 (9:16 넓은 장면에서 빈 곳이 안 보이게)


def floor_mat(name):
    n = D.Nodes(name, 0.48, 0.3)
    idx = n.math("FLOOR", n.math("DIVIDE", n.x, 1.7))
    a = n.math("GREATER_THAN", n.math("FLOORED_MODULO", idx, 2.0), 0.5)
    b = n.math("GREATER_THAN", n.math("FLOORED_MODULO", idx, 3.0), 1.5)
    col = n.mix(b, n.mix(a, "#dcb68a", "#d3aa7c"), "#e2c097")
    dx, dy = n.x, n.math("SUBTRACT", n.y, 1.4)
    r = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", dx, dx), n.math("MULTIPLY", dy, dy)))
    for rad, c in ((4.2, "#4f9a94"), (3.65, "#f7ecd6"), (2.2, "#f0b978")):
        col = n.mix(n.math("LESS_THAN", r, rad), col, c)
    return n.done(col)


def build(rng, lk):
    rng = random.Random(2301)
    eve = lk.get("home") == "eve"
    wall = D.M("dr_hm_wall", "#f1e4cc", 0.9, spec=0.15)
    white = D.M("dr_hm_white", "#fbf8f1", 0.55)
    wood = D.M("dr_hm_wood", "#c08a56", 0.55)
    sage, sage2 = D.M("dr_hm_sage", "#86b7a2", 0.5), D.M("dr_hm_sage2", "#97c5b1", 0.48)
    top = D.M("dr_hm_top", "#f4efe6", 0.35)
    gold = D.M("dr_hm_gold", "#dcb050", 0.35, spec=0.6)
    dark = D.M("dr_hm_dark", "#3c434c", 0.4)
    F = C.Batch("dr_hm_floor")
    F.box((0.0, 0.0, -0.5), (21.2, 16.9, 1.0), D.cached("dr_hm_floor", floor_mat))
    F.box((0.0, (8.45 + YE) / 2, -0.5), (21.0, YE - 8.45, 1.0), D.cached("dr_hm_floor", floor_mat))      # 카메라가 벽 밖일 때 앞바닥이 끊겨 보이지 않게
    F.box((16.3, (YE - 8.4) / 2, -0.5), (11.4, YE + 8.4, 1.0), D.cached("dr_hm_floor", floor_mat))
    F.build()
    # ---------------- 뒤 벽: 문 구멍, TV 장, 작은 조리대, 액자
    with D.cut((0.0, YB + 0.3, 0.0), (0.0, 1.0, 0.0)):
        B = C.Batch("dr_hm_back")
        D.wall_open(B, "x", YB, 1, -10.5, 10.5, CEIL, [(0.0, 4.2, 0.0, 7.2)], wall)
        for a, b in ((-9.95, -2.3), (2.3, 9.95)):
            B.box(((a + b) / 2, YB + 0.02, 0.3), (b - a, 0.24, 0.72), white)
        D.picture(B, -5.0, YB, 7.6, 2.6, 1.7, "ice")
        D.picture(B, -7.9, YB, 7.5, 1.7, 2.0, "hill")
        B.build()
        C.rbox("dr_tvb", (-6.4, -5.9, 0.85), (5.4, 1.9, 1.3), wood, bevel=0.14)
        C.rbox("dr_tvk", (-6.4, -5.9, 0.12), (4.9, 1.5, 0.3), dark, bevel=0.05)
        for k in (-1, 1):
            C.rbox("dr_tvd", (-6.4 + k * 1.28, -4.98, 0.85), (2.3, 0.2, 0.92), white, bevel=0.07)
            C.S.box("dr_tvh", (-6.4 + k * 0.42, -4.84, 0.85), (0.16, 0.16, 0.5), gold, bevel=0.05)
        C.rbox("dr_bc", (3.68, -6.05, 1.42), (1.86, 1.7, 2.84), sage, bevel=0.08)
        C.rbox("dr_bct", (3.68, -6.0, 2.92), (2.0, 1.95, 0.26), top, bevel=0.08)
        C.rbox("dr_bcd", (3.68, -5.16, 1.5), (1.5, 0.2, 2.3), sage2, bevel=0.08)
        C.rbox("dr_bu", (3.68, -6.4, 7.0), (1.86, 1.1, 2.5), sage, bevel=0.08)
        C.rbox("dr_bud", (3.68, -5.82, 7.0), (1.5, 0.2, 2.1), sage2, bevel=0.08)
        G = D.SB("dr_hm_kn")
        D.ball(G, (3.15, -4.98, 2.2), 0.13, 0.13, 0.13, gold, 16, 9)
        D.ball(G, (3.15, -5.64, 6.3), 0.13, 0.13, 0.13, gold, 16, 9)
        kx, ky = 3.7, -6.0                                               # 주전자
        red = D.M("dr_hm_kettle", "#e2614e", 0.3, spec=0.5)
        C.loft(G, [C.oval(kx, ky, z, r, r, 28) for r, z in ((0.5, 3.0), (0.56, 3.2), (0.5, 3.6), (0.3, 3.86), (0.05, 3.92))], red)
        D.ball(G, (kx, ky, 4.02), 0.13, 0.13, 0.13, gold, 14, 8)
        D.capsule(G, (kx + 0.4, ky + 0.1, 3.3), (kx + 0.76, ky + 0.18, 3.72), 0.1, red, 14)
        G.build()
    # ---------------- 왼쪽(+x) 벽: 주방
    with D.cut((X - 0.3, 0.0, 0.0), (-1.0, 0.0, 0.0)):
        B = C.Batch("dr_hm_left")
        D.wall_open(B, "y", X, -1, YB, YE, CEIL, [], wall)
        B.box((X - 0.02, (2.7 + YE) / 2, 0.3), (0.24, YE - 2.7, 0.72), white)
        B.box((X - 0.04, -2.15, 4.4), (0.2, 9.4, 2.5), D.tile_mat("dr_hm_splash", "#fdf6e6", "#f6e6c4", "#e4d0a8", 1.25, "yz", gw=0.1, off=(0.0, 0.6)))
        B.build()
        C.rbox("dr_ct", (9.25, -2.15, 1.42), (1.6, 9.5, 2.84), sage, bevel=0.08)
        C.rbox("dr_ctt", (9.2, -2.15, 2.92), (1.85, 9.7, 0.26), top, bevel=0.08)
        C.rbox("dr_cu", (9.45, -2.15, 7.05), (1.2, 9.3, 2.5), sage, bevel=0.08)
        G = D.SB("dr_hm_kn2")
        for k in range(4):
            y = -5.68 + k * 2.35
            C.rbox("dr_ctd", (8.42, y, 1.5), (0.2, 2.0, 2.3), sage2, bevel=0.08)
            C.rbox("dr_cud", (8.82, y, 7.05), (0.2, 2.0, 2.1), sage2, bevel=0.08)
            D.ball(G, (8.25, y + 0.72, 2.2), 0.13, 0.13, 0.13, gold, 16, 9)
            D.ball(G, (8.65, y + 0.72, 6.35), 0.13, 0.13, 0.13, gold, 16, 9)
        C.rbox("dr_stove", (9.15, -3.3, 3.06), (1.45, 2.7, 0.2), dark, bevel=0.06)
        C.loft(G, [C.oval(9.15, -3.9, z, r, r, 28) for r, z in ((0.5, 3.14), (0.56, 3.25), (0.56, 3.85), (0.62, 3.92), (0.5, 3.98), (0.1, 4.1))], D.M("dr_hm_pot", "#f0a63e", 0.35, spec=0.5))
        D.ball(G, (9.15, -3.9, 4.16), 0.13, 0.13, 0.13, dark, 14, 8)
        steel = D.M("dr_hm_steel", "#b4c0c8", 0.28, spec=0.7)
        C.loft(G, [C.oval(9.1, 0.6, z, rx, ry, 32, 3.0) for rx, ry, z in ((0.62, 0.95, 3.0), (0.64, 0.98, 3.12), (0.54, 0.86, 3.12), (0.5, 0.82, 3.09))], steel)
        D.cyl(G, (9.78, 0.6, 3.0), (0, 0, 1), 0.1, 1.05, steel, sides=16)
        D.capsule(G, (9.78, 0.6, 4.05), (9.2, 0.6, 4.05), 0.1, steel, 16)
        for k, c in enumerate(("#ef8a5e", "#f6efe0", "#6aa6c8")):          # 컵
            y = 1.75 + (k - 1) * 0.42 * 1.3
            C.loft(G, [C.oval(9.45, y, z, r, r, 20) for r, z in ((0.17, 3.0), (0.2, 3.5), (0.15, 3.5), (0.13, 3.2))], D.M("dr_cup%d" % k, c, 0.4))
        G.build()
    # ---------------- 오른쪽(-x) 벽: 창 + 커튼 + 소파
    with D.cut((-X + 0.3, 0.0, 0.0), (1.0, 0.0, 0.0)):
        B = C.Batch("dr_hm_right")
        D.wall_open(B, "y", -X, 1, YB, YE, CEIL, [(0.8, 5.46, 3.6, 7.8)], wall)
        B.box((-X + 0.02, (YE - 6.8) / 2, 0.3), (0.24, YE + 6.8, 0.72), white)
        C.H.window_frame(B, -X - 0.08, 0.8, 3.6, 5.4, 4.2, white, axis="y", t=0.3, depth=0.62)
        B.box((-X + 0.14, 0.8, 3.46), (0.8, 6.4, 0.22), white)
        B.build()
        G = D.SB("dr_hm_curtain")
        cur = D.M("dr_hm_cur", "#f3b46a" if not eve else "#e8a55c", 0.95, spec=0.08)
        for sd in (-1, 1):
            for k in range(4):
                D.cyl(G, (-X + 0.5, 0.8 + sd * (2.95 + k * 0.4), 3.0), (0, 0, 1), 0.28, 5.3 + 0.07 * (k % 2), cur, sides=16)
        D.cyl(G, (-X + 0.5, -3.7, 8.42), (0, 1, 0), 0.13, 9.0, wood, sides=14)
        for y in (-3.7, 5.3):
            D.ball(G, (-X + 0.5, y, 8.42), 0.24, 0.24, 0.24, wood, 16, 9)
        G.build()
        blue, blue2 = D.M("dr_hm_sofa", "#4f86ae", 0.95, spec=0.08), D.M("dr_hm_sofa2", "#5f98c0", 0.95, spec=0.08)
        C.rbox("dr_sf", (-8.45, 0.8, 0.62), (2.7, 6.4, 0.84), blue, bevel=0.2, seg=4)
        C.rbox("dr_sfb", (-9.4, 0.8, 1.75), (0.85, 6.3, 2.5), blue, bevel=0.3, seg=4)
        for sd in (-1, 1):
            C.rbox("dr_sfa", (-8.4, 0.8 + sd * 2.95, 1.2), (2.85, 0.75, 1.75), blue, bevel=0.3, seg=4)
            C.rbox("dr_sfs", (-8.17, 0.8 + sd * 1.28, 1.12), (2.3, 2.5, 0.5), blue2, bevel=0.2, seg=4)
            C.rbox("dr_sfc", (-8.8, 0.8 + sd * 1.28, 2.05), (0.62, 2.4, 1.6), blue2, bevel=0.26, seg=4, rot=(0.0, math.radians(-10), 0.0))
            for q in (-1, 1):
                D_ = C.Batch("dr_sfl")
                D_.cone((-8.45 + q * 1.0, 0.8 + sd * 2.6, -0.02), 0.13, 0.17, 0.3, wood, sides=14)
                D_.build()
        C.rbox("dr_cush1", (-8.15, 2.35, 1.95), (0.42, 1.3, 1.3), D.M("dr_hm_c1", "#f2c14e", 0.95, spec=0.08), bevel=0.19, seg=4, rot=(math.radians(9), math.radians(-20), 0.0))
        C.rbox("dr_cush2", (-8.15, -0.9, 1.95), (0.42, 1.3, 1.3), D.M("dr_hm_c2", "#ee8468", 0.95, spec=0.08), bevel=0.19, seg=4, rot=(math.radians(-8), math.radians(-20), 0.0))
        G = D.SB("dr_hm_plant")
        D.pot_plant(G, -8.5, 5.9, 1.15, rng)
        G.build()
        lx, ly = -8.9, -3.35                                             # 스탠드 등
        G = D.SB("dr_hm_stand")
        C.loft(G, [C.oval(lx, ly, z, r, r, 28) for r, z in ((0.55, -0.02), (0.55, 0.12), (0.12, 0.2), (0.1, 4.6))], gold)
        C.loft(G, [C.oval(lx, ly, z, r, r, 32) for r, z in ((0.75, 4.3), (0.52, 5.5), (0.1, 5.52))], D.glow("#ffd894", 2.6) if eve else D.M("dr_hm_shade", "#fff0d0", 0.8))
        G.build()
    # ---------------- 앞 벽
    with D.cut((0.0, YF - 0.3, 0.0), (0.0, -1.0, 0.0)):
        B = C.Batch("dr_hm_front")
        D.wall_open(B, "x", YF, -1, -10.1, 10.1, CEIL + 0.1, [], wall)
        B.box((0.0, YF - 0.02, 0.3), (19.7, 0.24, 0.72), white)
        D.picture(B, 4.5, YF, 5.4, 3.4, 2.4, "hill", n=-1)
        D.picture(B, -3.5, YF, 5.4, 2.8, 2.2, "ice", n=-1)
        B.build()
    # ---------------- 천장 + 둥근 등
    with D.cut((0.0, 0.0, CEIL + 0.22), (0.0, 0.0, -1.0)):
        B = C.Batch("dr_hm_ceil")
        B.box((0.0, (YE - 7.5) / 2, CEIL + 0.25), (21.0, YE + 7.5, 0.5), D.ceil_mat("dr_hm_ceil" + ("_e" if eve else ""), "#f6d9b0" if eve else "#fbf7ee", 0.12 if eve else 0.28))
        B.build()
        G = D.SB("dr_hm_lamp")
        for (x, y) in ((0.0, 0.5), (6.0, -1.5), (0.0, 19.0)):
            C.loft(G, [C.oval(x, y, z, r, r, 40) for r, z in ((1.25, CEIL + 0.1), (1.25, CEIL - 0.2), (1.1, CEIL - 0.28))], white)
            C.loft(G, [C.oval(x, y, z, r, r, 40) for r, z in ((1.0, CEIL - 0.1), (1.0, CEIL - 0.34), (0.8, CEIL - 0.44), (0.2, CEIL - 0.48))], D.glow("#fff0c8", 3.0 if eve else 1.4))
        G.build()
    # ---------------- 창 밖: 둥근 나무 + 먼 집
    G = D.SB("dr_hm_out")
    g1 = D.M("dr_out_tree" + ("_n" if eve else ""), "#2c4a5c" if eve else "#7cc07a", 0.9, spec=0.05)
    for (x, y, r) in ((-24, -7, 4.0), (-27, 1, 4.6), (-24, 8.5, 4.0), (-30, 16, 5.0), (-29, -15, 5.0)):
        D.ball(G, (x, y, 1.0), r, r, r * 0.9, g1, 24, 13)
    G.build(shadows=False)
    # ---------------- 빛
    for y in (18.0, 33.0):                                               # 늘어난 앞쪽 바닥·벽용 (그림자 없음)
        D.area((0.0, y, CEIL - 0.7), "#ffd49a" if eve else "#fff2de", 420.0 if eve else 640.0, size=9.0)
    if eve:
        k = D.area((0.0, 0.5, CEIL - 0.7), "#ffd49a", 620.0, size=5.0)
        k.data.use_shadow = True
        D.front_fill("#ffdcb4", 0.8)
        D.light((-8.4, -3.0, 5.0), "#ffc070", 170.0, 0.7)
        D.light((6.0, -1.5, 8.4), "#ffd8a0", 200.0, 0.8)
    else:
        k = D.area((1.5, 2.0, CEIL - 0.7), "#fff2de", 640.0, size=7.0)
        k.data.use_shadow = True
        D.front_fill("#fff6ec", 1.1)
        D.light((6.0, -1.5, 7.8), "#fff4e4", 130.0, 1.0)

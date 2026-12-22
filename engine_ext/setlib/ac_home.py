# -*- coding: utf-8 -*-
"""ac_home: 27편 도하네 집 거실과 부엌 (엄마와 사는 집, engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 바닥 [-10..10, -9.4..19], 천장 9.8. 옆벽·바닥·천장은 y 46 까지 뻗음 (앞 벽 y=19 은 카메라가 밖이면 숨음).
- 화면 왼쪽 뒤 거실: 주황 소파 가운데 (4.6,-6.3), x 0.6..8.6, 앞 끝 y -4.9, 앉는 면 1.3 (SEATS sofa_l, sofa_r). 앞에 둥근 탁자 (4.6,-2.3) 윗면 z 1.25.
- 화면 오른쪽 뒤 부엌: 조리대 x -9.9..-3.3, y -9.4..-7.5, 윗면 z 2.9, 냉장고 (-2.1,-8.3). 식탁 (-6,-3.2) 폭 5.8, y -4.2..-2.2, 윗면 z 2.6, 의자 (-7.95,-5.1) (-4.05,-5.1) 앉는 면 1.0 (SEATS table_l table_r).
- 강아지 방석: 가운데 (-0.6,-2.6), 반지름 1.5, 속 바닥 z 0.3.
- 빈 앞 공간 [-9..9, 0..18].
룩: ac_home_day.
"""
import math
import random

import ac_kitb as K
import sets as S

X, YB, YF, YE, CEIL = 10.0, -9.4, 19.0, 46.0, 9.8


def build(rng, lk):
    rng = random.Random(2713)
    M = K.M
    wall, low = M("ac_h_wall", "#d8e6cf", 0.9, spec=0.1), M("ac_h_low", "#fbf5e8", 0.7, spec=0.15)
    white, wood, wood2 = M("ac_h_white", "#fdf9f0", 0.5), M("ac_h_wood", "#a8703f", 0.55), M("ac_h_wood2", "#d5a06a", 0.55)
    F = K.Batch("ac_h_floor")
    F.box((0.0, (YE + YB - 0.6) / 2, -0.5), (2 * X + 17.0, YE - YB + 0.6, 1.0), K.home_floor("ac_h_floor", -2.6, -1.2))
    F.build()
    # ---------------- 뒤 벽
    with K.cut((0.0, YB + 0.3, 0.0), (0.0, 1.0, 0.0)):
        B = K.Batch("ac_h_back")
        K.wall_open(B, "x", YB, 1, -X - 0.5, X + 0.5, CEIL, [(5.0, 5.4, 4.0, 8.5), (-6.7, 2.8, 4.2, 7.9)], wall)
        K.window_frame(B, 5.0, YB - 0.1, 4.0, 5.34, 4.5, white, axis="x", t=0.3, depth=0.62)
        K.window_frame(B, -6.7, YB - 0.1, 4.2, 2.74, 3.7, white, axis="x", t=0.26, depth=0.62)
        B.box((5.0, YB + 0.22, 3.82), (6.5, 0.9, 0.24), white)
        B.box((3.9, YB + 0.02, 1.2), (12.0, 0.2, 2.5), low)
        B.box((3.9, YB + 0.06, 2.5), (11.9, 0.36, 0.22), white)
        B.build()
        G = K.SB("ac_h_cur")
        cur = M("ac_h_cur", "#fbd98c", 0.95, spec=0.06)
        for u0, u1 in ((1.0, 2.1), (7.9, 9.0)):
            K.curtain(G, "x", YB + 0.6, u0, u1, 3.3, 8.9, cur, 0.26)
        K.cyl(G, (0.5, YB + 0.6, 9.0), (1, 0, 0), 0.13, 9.0, wood, sides=16)
        for x in (0.5, 9.5):
            K.ball(G, (x, YB + 0.6, 9.0), 0.24, 0.24, 0.24, wood, 18, 10)
        G.build()
        # 부엌: 아래 장, 상판, 개수대, 화덕, 위 장
        teal, teal2 = M("ac_h_teal", "#5fa79a", 0.6), M("ac_h_teal2", "#78bcae", 0.6)
        K.rbox("ac_h_kb", (-6.6, YB + 0.9, 1.3), (6.6, 1.7, 2.7), teal, bevel=0.06)
        K.rbox("ac_h_kt", (-6.6, YB + 0.96, 2.78), (6.76, 1.96, 0.26), M("ac_h_top", "#f6eedd", 0.4), bevel=0.08)
        K.rbox("ac_h_ks", (-6.6, YB + 0.04, 3.5), (6.6, 0.24, 1.3), M("ac_h_splash", "#f7cf9c", 0.5), bevel=0.05)
        G = K.SB("ac_h_kn")
        for k in range(4):
            x = -9.05 + k * 1.63
            K.rbox("ac_h_kd", (x, YB + 1.78, 1.42), (1.45, 0.2, 2.1), teal2, bevel=0.08)
            K.capsule(G, (x - 0.3, YB + 1.96, 2.1), (x + 0.3, YB + 1.96, 2.1), 0.07, wood2, 14)
        for x, w in ((-8.95, 1.5), (-4.25, 1.7)):
            K.rbox("ac_h_uc", (x, YB + 0.6, 7.1), (w, 1.2, 2.3), teal, bevel=0.08)
            K.rbox("ac_h_ud", (x, YB + 1.24, 7.1), (w - 0.24, 0.18, 2.0), teal2, bevel=0.07)
            K.ball(G, (x + 0.4, YB + 1.38, 6.4), 0.11, 0.1, 0.11, wood2, 16, 9)
        steel = M("ac_h_steel", "#a9b4bd", 0.35, spec=0.5)
        K.rbox("ac_h_sk", (-6.7, YB + 1.0, 2.88), (1.9, 1.2, 0.16), steel, bevel=0.06)                      # 개수대 테
        K.rbox("ac_h_sk2", (-6.7, YB + 1.0, 2.9), (1.5, 0.84, 0.2), M("ac_h_steel2", "#7e8b96", 0.4), bevel=0.05)
        K.capsule(G, (-6.7, YB + 0.46, 2.9), (-6.7, YB + 0.46, 3.8), 0.1, steel, 16)
        K.capsule(G, (-6.7, YB + 0.46, 3.8), (-6.7, YB + 1.0, 3.7), 0.09, steel, 16)
        K.rbox("ac_h_st", (-4.4, YB + 1.0, 2.9), (1.7, 1.4, 0.18), M("ac_h_dark", "#4a4650", 0.45), bevel=0.06)
        red = M("ac_h_pot", "#e2574a", 0.4)
        K.loft(G, [K.oval(-4.4, YB + 1.0, z, r, r, 36) for r, z in ((0.5, 2.97), (0.58, 3.05), (0.6, 3.6), (0.64, 3.64), (0.62, 3.72), (0.3, 3.86), (0.05, 3.88))], red)
        K.ball(G, (-4.4, YB + 1.0, 3.98), 0.13, 0.13, 0.11, wood2, 16, 9)
        for s in (-1, 1):
            K.capsule(G, (-4.4 + s * 0.58, YB + 1.0, 3.42), (-4.4 + s * 0.8, YB + 1.0, 3.42), 0.08, red, 14)
        for k, (q, h) in enumerate((("#f7cf62", 0.62), ("#f08a6a", 0.5), ("#fdf6e6", 0.72))):                 # 양념 통 (글씨 없음)
            x = -9.35 + k * 0.62
            K.loft(G, [K.oval(x, YB + 0.8, 2.88 + z, r, r, 26) for r, z in ((0.22, 0.0), (0.25, 0.04), (0.25, h), (0.2, h + 0.05))], M("ac_h_jar%d" % k, q, 0.5))
            K.cyl(G, (x, YB + 0.8, 2.9 + h), (0, 0, 1), 0.19, 0.16, wood2, sides=24)
        K.tulip(G, -7.9, YB + 0.75, 2.88, 0.42, "#fdf6e6", "#f58ab4", 0.3)
        # 냉장고
        cr = M("ac_h_fr", "#f7e7c4", 0.4)
        K.rbox("ac_h_f", (-2.1, YB + 1.05, 3.3), (2.2, 2.0, 6.6), cr, bevel=0.2, seg=4)
        for z, h in ((5.25, 2.2), (2.2, 3.5)):
            K.rbox("ac_h_fd", (-2.1, YB + 2.08, z), (2.0, 0.24, h), cr, bevel=0.1, seg=4)
        for z0, z1 in ((4.6, 5.5), (2.6, 3.6)):
            K.capsule(G, (-1.35, YB + 2.3, z0), (-1.35, YB + 2.3, z1), 0.08, steel, 16)
        for x, z, q in ((-2.55, 5.6, "#f08a6a"), (-2.1, 5.2, "#7cc05c"), (-2.65, 3.3, "#6cb8d0")):
            K.ball(G, (x, YB + 2.22, z), 0.17, 0.09, 0.17, M("ac_h_mg" + q[1:], q, 0.5), 20, 11)
        K.pot_plant(G, -0.15, YB + 1.05, 0.76, rng, "#f08a6a")
        G.build()
    # ---------------- 소파
    org, org2 = M("ac_h_sofa", "#ee8a3c", 0.95, spec=0.06), M("ac_h_sofa2", "#f69c50", 0.95, spec=0.06)
    sx, sy = 4.6, -6.3
    K.rbox("ac_h_s0", (sx, sy, 0.66), (7.9, 2.7, 0.84), org, bevel=0.18, seg=4)
    K.rbox("ac_h_s1", (sx, sy - 1.05, 1.85), (7.7, 0.8, 2.7), org, bevel=0.3, seg=5)
    for s in (-1, 1):
        K.rbox("ac_h_s2", (sx + s * 3.65, sy + 0.06, 1.3), (0.8, 2.86, 1.76), org, bevel=0.3, seg=5)
        K.rbox("ac_h_s3", (sx + s * 1.61, sy + 0.36, 1.08), (3.16, 2.06, 0.46), org2, bevel=0.18, seg=5)
        K.rbox("ac_h_s4", (sx + s * 1.61, sy - 0.52, 2.2), (3.1, 0.5, 1.7), org2, bevel=0.22, seg=5, rot=(math.radians(8), 0.0, 0.0))
        for q in (-1, 1):
            K.rbox("ac_h_sl", (sx + s * 3.5, sy + q * 1.0, 0.16), (0.34, 0.34, 0.4), wood, bevel=0.07)
    K.rbox("ac_h_c1", (sx + 2.6, sy + 0.1, 1.82), (1.25, 0.42, 1.2), M("ac_h_cush1", "#f8e0a0", 0.95, spec=0.05), bevel=0.19, seg=5, rot=(math.radians(16), 0.0, math.radians(-10)))
    K.rbox("ac_h_c2", (sx - 2.6, sy + 0.1, 1.82), (1.25, 0.42, 1.2), M("ac_h_cush2", "#7fbcae", 0.95, spec=0.05), bevel=0.19, seg=5, rot=(math.radians(16), 0.0, math.radians(10)))
    # ---------------- 둥근 탁자, 강아지 방석, 스탠드
    G = K.SB("ac_h_misc")
    tx, ty = 4.6, -2.3
    K.loft(G, [K.oval(tx, ty, z, r, r, 48) for r, z in ((1.2, 1.02), (1.32, 1.08), (1.32, 1.2), (1.24, 1.26))], wood2)
    for k in range(3):
        a = math.radians(90 + 120 * k)
        K.capsule(G, (tx + 0.62 * math.cos(a), ty + 0.62 * math.sin(a), 1.05), (tx + 0.95 * math.cos(a), ty + 0.95 * math.sin(a), 0.1), 0.12, wood, 16)
    K.loft(G, [K.oval(tx + 0.35, ty, z, r, r, 32) for r, z in ((0.26, 1.24), (0.5, 1.5), (0.55, 1.62), (0.48, 1.62), (0.3, 1.42))], M("ac_h_bowl", "#6cb8d0", 0.45))
    for dx, dy, q in ((0.18, 0.05, "#e8584c"), (0.5, 0.1, "#f7b23e"), (0.36, -0.16, "#e8584c")):
        K.ball(G, (tx + dx, ty + dy, 1.66), 0.2, 0.2, 0.19, M("ac_h_fr" + q[1:], q, 0.45), 20, 11)
    dx, dy, R, r = -0.6, -2.6, 1.18, 0.34                                                                     # 방석: 도톰한 고리 + 속 쿠션
    bed, bed2 = M("ac_h_bed", "#c9695a", 0.95, spec=0.05), M("ac_h_bed2", "#fbe9cc", 0.95, spec=0.05)
    K.loft(G, [K.oval(dx, dy, r + r * math.sin(a), R + r * math.cos(a), R + r * math.cos(a), 56) for a in [math.radians(d) for d in range(-75, 226, 20)]], bed, False, False)
    K.loft(G, [K.oval(dx, dy, z, q, q, 56) for q, z in ((R, 0.02), (R, 0.22), (0.9, 0.29), (0.45, 0.32), (0.05, 0.33))], bed2)
    lx, ly = 9.15, -7.7
    K.loft(G, [K.oval(lx, ly, z, q, q, 32) for q, z in ((0.55, 0.0), (0.55, 0.12), (0.12, 0.24), (0.1, 5.2))], wood)
    K.loft(G, [K.oval(lx, ly, z, q, q, 40) for q, z in ((0.78, 4.9), (0.46, 6.0), (0.1, 6.03))], M("ac_h_shade", "#fff0cc", 0.8))
    G.build()
    # ---------------- 식탁
    K.rbox("ac_h_tt", (-6.0, -3.2, 2.48), (5.8, 2.0, 0.24), wood2, bevel=0.09)
    for a in (-1, 1):
        for b in (-1, 1):
            K.rbox("ac_h_tl", (-6.0 + a * 2.6, -3.2 + b * 0.72, 1.2), (0.3, 0.3, 2.42), wood, bevel=0.06)
    K.rbox("ac_h_ta", (-6.0, -2.42, 2.2), (5.0, 0.16, 0.4), wood, bevel=0.05)
    for x in (-7.95, -4.05):
        K.chair(x, -5.1, wood, M("ac_h_seat", "#f7cf62", 0.6))
    G = K.SB("ac_h_cups")
    for x, q in ((-7.1, "#f08a6a"), (-4.9, "#6cb8d0")):
        K.loft(G, [K.oval(x, -3.0, z, r, r, 28) for r, z in ((0.2, 2.59), (0.25, 2.66), (0.27, 3.04), (0.21, 3.04), (0.18, 2.8))], M("ac_h_cup" + q[1:], q, 0.45))
    K.sprout(G, -6.0, -3.2, 2.6, 0.5, "#fdf6e6", 0.0)
    G.build()
    # ---------------- 옆벽
    with K.cut((X - 0.3, 0.0, 0.0), (-1.0, 0.0, 0.0)):                                                        # 화면 왼쪽: 가족 액자
        B = K.Batch("ac_h_left")
        K.wall_open(B, "y", X, -1, YB, YE, CEIL, [], wall)
        B.box((X - 0.02, (YB + YE) / 2, 1.2), (0.2, YE - YB - 0.1, 2.5), low)
        B.box((X - 0.06, (YB + YE) / 2, 2.5), (0.36, YE - YB - 0.2, 0.22), white)
        B.build()
        for k, (q, z, w, h) in enumerate(((-3.6, 6.2, 2.4, 2.0), (-0.8, 6.6, 1.8, 2.4), (2.0, 6.1, 2.4, 1.9), (8.0, 6.3, 2.6, 2.2))):
            K.rbox("ac_h_pf", (X - 0.06, q, z), (0.32, w, h), wood, bevel=0.08)
            K.rbox("ac_h_pi", (X - 0.18, q, z), (0.2, w - 0.5, h - 0.5), M("ac_h_pic%d" % k, ("#a9d4ec", "#f9d98c", "#f6b7a4", "#bfe0ae")[k], 0.85), bevel=0.03)
            K.rbox("ac_h_pg", (X - 0.25, q, z - h * 0.22), (0.2, w - 0.6, h * 0.3), M("ac_h_picg%d" % k, ("#8ccb7a", "#ee9a5c", "#fbeccf", "#6cb08c")[k], 0.85), bevel=0.03)
    with K.cut((-X + 0.3, 0.0, 0.0), (1.0, 0.0, 0.0)):                                                        # 화면 오른쪽: 현관문, 옷걸이
        B = K.Batch("ac_h_right")
        K.wall_open(B, "y", -X, 1, YB, YE, CEIL, [], wall)
        B.box((-X + 0.02, (1.4 + YE) / 2, 1.2), (0.2, YE - 1.4, 2.5), low)
        B.box((-X + 0.06, (1.4 + YE) / 2, 2.5), (0.36, YE - 1.5, 0.22), white)
        B.build()
        K.rbox("ac_h_df", (-X + 0.1, 7.0, 3.75), (0.6, 4.8, 7.8), white, bevel=0.09)
        K.rbox("ac_h_d", (-X + 0.28, 7.0, 3.55), (0.42, 4.0, 7.0), M("ac_h_door", "#e2705c", 0.55), bevel=0.08)
        for z in (2.0, 5.2):
            K.rbox("ac_h_dp", (-X + 0.42, 7.0, z), (0.26, 2.9, 2.5), M("ac_h_door2", "#ec8672", 0.55), bevel=0.07)
        G = K.SB("ac_h_hk")
        K.ball(G, (-X + 0.66, 5.4, 3.5), 0.19, 0.19, 0.19, M("ac_h_gold", "#e8b84c", 0.35, spec=0.5), 18, 10)
        K.rbox("ac_h_hb", (-X + 0.1, 1.4, 5.9), (0.34, 3.0, 0.5), wood, bevel=0.08)
        for q in (0.4, 1.4, 2.4):
            K.capsule(G, (-X + 0.2, q, 5.9), (-X + 0.62, q, 6.02), 0.1, wood2, 14)
        G.build()
    # ---------------- 앞 벽 (반대 샷): 책장과 큰 그림
    with K.cut((0.0, YF - 1.7, 0.0), (0.0, -1.0, 0.0)):
        B = K.Batch("ac_h_front")
        K.wall_open(B, "x", YF, -1, -X - 0.1, X + 0.1, CEIL + 0.05, [], wall)
        B.box((0.0, YF - 0.02, 1.2), (2 * X - 0.5, 0.2, 2.5), low)
        B.build()
        K.rbox("ac_h_cb", (0.0, YF - 0.7, 1.4), (8.4, 1.3, 2.8), wood2, bevel=0.1)
        for k in range(4):
            K.rbox("ac_h_cbd", (-3.03 + k * 2.02, YF - 1.38, 1.42), (1.84, 0.2, 2.3), M("ac_h_cbd%d" % (k % 2), ("#f7cf62", "#78bcae")[k % 2], 0.6), bevel=0.08)
        K.rbox("ac_h_bp", (0.0, YF - 0.06, 6.2), (6.4, 0.32, 3.8), wood, bevel=0.1)
        K.rbox("ac_h_bp2", (0.0, YF - 0.18, 6.2), (5.7, 0.2, 3.1), M("ac_h_pic0", "#a9d4ec", 0.85), bevel=0.03)
        K.rbox("ac_h_bp3", (0.0, YF - 0.25, 5.3), (5.6, 0.2, 1.2), M("ac_h_picg0", "#8ccb7a", 0.85), bevel=0.03)
    # ---------------- 천장
    with K.cut((0.0, 0.0, CEIL + 0.22), (0.0, 0.0, -1.0)):
        B = K.Batch("ac_h_ceil")
        B.box((0.0, (YE + YB - 0.5) / 2, CEIL + 0.25), (2 * X + 17.0, YE - YB + 0.5, 0.5), K.ceil_mat("ac_h_ceil", "#fdf7ea", 0.26))
        B.build()
        B = K.Batch("ac_h_beam")
        for q in (-5.2, 2.2, 9.6, 17.0, 27.0, 37.0):                                                         # 굵은 나무 들보
            B.box((0.0, q, CEIL - 0.16), (2 * X + 0.4, 0.62, 0.7), wood2)
        K.bev(B.build(), 0.07)
        G = K.SB("ac_h_lamp")
        for x, y in ((-6.0, -3.2), (3.4, -1.4)):
            z = 7.6 if x < 0 else CEIL - 0.7
            if x < 0:
                K.cyl(G, (x, y, z + 0.6), (0, 0, 1), 0.07, CEIL - z - 0.4, wood, sides=14)
                K.cyl(G, (x, y, CEIL - 0.22), (0, 0, 1), 0.36, 0.4, wood, sides=28)
            else:
                K.cyl(G, (x, y, z + 0.6), (0, 0, 1), 0.9, 0.3, white, sides=36)
            K.loft(G, [K.oval(x, y, z + h, r, r, 40) for r, h in ((0.95, 0.0), (0.9, 0.16), (0.5, 0.62), (0.12, 0.72))], M("ac_h_pend", "#ee8a3c", 0.5) if x < 0 else white)
            K.ball(G, (x, y, z + 0.02), 0.5, 0.5, 0.3, K.glow("#fff2d4", 1.4), 28, 14)
        G.build()
    # ---------------- 창 밖
    S.plane("ac_h_ground", -200.0, -260.0, 200.0, YB - 0.8, -1.5, M("ac_h_grass", "#a5cf7c", 0.95, spec=0.05))
    T = K.SB("ac_h_out")
    bark = M("ac_c_bark", "#8a6448", 0.9)
    pink = [M("ac_c_bl%d" % i, q, 0.9, spec=0.05) for i, q in enumerate(("#f8b8cc", "#fbcbd8", "#f3a6c0"))]
    grn = [M("ac_c_bg%d" % i, q, 0.9, spec=0.05) for i, q in enumerate(("#8cca74", "#a0d688", "#7cbe68"))]
    for k, (x, y, s) in enumerate(((10.0, -34.0, 1.2), (0.0, -40.0, 1.25), (-10.0, -36.0, 1.2), (20.0, -42.0, 1.3), (-21.0, -42.0, 1.3))):
        K.blossom_tree(T, x, y, -1.5, s, (pink, grn)[k % 2], bark, rng)
    T.build(shadows=False)
    # ---------------- 빛
    k = K.area((0.5, 1.5, CEIL - 1.0), "#fff2de", 700.0, size=7.5)
    k.data.use_shadow = True
    for y in (13.3, 32.0):
        K.area((0.0, y, CEIL - 1.0), "#fff2de", 600.0, size=6.6)
    K.front_fill("#fff6ec", 1.1)
    S.sun(0.6, 14.0, 180.0, "#fff2de", 20.0, False).data.specular_factor = 0.0

# -*- coding: utf-8 -*-
"""nw_lunch: 25편 학교 급식실 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 배식대: 가운데 (0,-6), 폭 15, y -7.1..-4.9, 윗면 z 3.0. 음식 통 6칸. 뒤로 부엌 (뒤 벽 y=-11).
  배식하는 사람 자리 (x, -8.6).
- 달리기 길 [-4..4, -4.4..24] 비움.
- 긴 식탁: x ±7.4, y -1.5..9.5 / 11.5..22.5, 윗면 z 2.6, 폭 2.6. 긴 의자 윗면 z 1.4 (안쪽 의자 x ±5.2, 바깥 ±9.6).
  앉기 자리 SEATS nw_lunch: l0 l1 r0 r1 (안쪽 의자, 식탁을 봄). l 은 화면 왼쪽(+x).
- 창: 화면 오른쪽 벽 x=-12 에 큰 창. 앞 벽 y=26 (카메라가 밖이면 숨음). 천장 10.4.
룩: nw_lunch_day.
"""
import random

import nw_kitb as K
import sets as S

X, YB, YF, YE, CEIL = 12.0, -11.0, 26.0, 45.0, 10.4
WIN = [(-6.2, 5.6), (1.4, 5.6), (9.0, 5.6), (16.6, 5.6)]


def tray(x, y, z, k, yaw=0.0):
    """빈 식판과 컵 (굵게)."""
    K.rbox("nw_ln_tr", (x, y, z + 0.09), (1.5, 1.1, 0.2), K.M("nw_ln_tray", "#c4ccd6", 0.35, spec=0.6), bevel=0.07, yaw=yaw)
    c = ("#f2b45a", "#fbf6ea", "#7fb86c")[k % 3]
    G = K.SB("nw_ln_fd")
    K.ball(G, (x - 0.32, y, z + 0.2), 0.32, 0.36, 0.2, K.M("nw_fd" + c[1:], c, 0.8), 20, 11)
    K.ball(G, (x + 0.36, y + 0.1, z + 0.2), 0.27, 0.27, 0.15, K.M("nw_fde0704a", "#e0704a", 0.7), 20, 11)
    G.build()


def build(rng, lk):
    rng = random.Random(2502)
    wall = K.M("nw_ln_wall", "#fdf0d0", 0.9, spec=0.15)
    low = K.M("nw_ln_low", "#8ccab8", 0.7, spec=0.2)
    white = K.M("nw_ln_white", "#fbf9f3", 0.5)
    wood = K.M("nw_ln_wood", "#d9a45f", 0.5)
    steel = K.M("nw_ln_steel", "#c8d0d8", 0.35, spec=0.6)
    steel2 = K.M("nw_ln_steel2", "#98a4b0", 0.4, spec=0.5)
    F = K.Batch("nw_ln_floor")
    F.box((0.0, (YE + YB - 0.6) / 2, -0.5), (2 * X + 1.0, YE - YB + 0.6, 1.0), K.tile_mat("nw_ln_floor", "#e6d6b4", "#d8c69e", "#c2ae86", 3.0, "xy", 0.12, (1.5, 0.0), 0.4))
    F.build()
    # ---------------- 뒤 벽: 부엌
    with K.cut((0.0, YB + 0.3, 0.0), (0.0, 1.0, 0.0)):
        B = K.Batch("nw_ln_back")
        K.wall_open(B, "x", YB, 1, -X - 0.5, X + 0.5, CEIL, [], K.tile_mat("nw_ln_tile", "#fbf7ec", "#eef4ee", "#d4dfd8", 1.6, "xz", 0.1))
        B.build()
        K.rbox("nw_ln_hood", (0.0, YB + 1.1, 8.5), (11.0, 2.2, 1.5), steel, bevel=0.14)
        K.rbox("nw_ln_hood2", (0.0, YB + 1.1, 9.8), (4.0, 1.5, 1.6), steel2, bevel=0.1)
        K.rbox("nw_ln_stove", (0.0, YB + 1.1, 1.5), (11.0, 2.1, 3.0), steel2, bevel=0.1)
        G = K.SB("nw_ln_pots")
        for x, r, h, c in ((-3.7, 0.95, 1.5, "#d8dee4"), (-1.2, 1.1, 1.9, "#e2675a"), (1.6, 0.95, 1.4, "#d8dee4"), (4.0, 1.05, 1.7, "#f0b84a")):
            pm = K.M("nw_pot" + c[1:], c, 0.4, spec=0.5)
            K.cyl(G, (x, YB + 1.1, 2.94), (0, 0, 1), r, h, pm, sides=36)
            K.cyl(G, (x, YB + 1.1, 2.9 + h), (0, 0, 1), r + 0.1, 0.16, steel, sides=36, r1=r * 0.8)
            K.ball(G, (x, YB + 1.1, 3.2 + h), 0.2, 0.2, 0.18, K.M("nw_knob", "#3c4450", 0.5), 16, 10)
        K.smooth(G.build())
        for s in (-1, 1):                                                          # 냉장고와 그릇장
            K.rbox("nw_ln_fr", (s * 8.9, YB + 1.2, 3.9), (4.0, 2.3, 7.8), steel if s < 0 else white, bevel=0.12)
            for q in (-1, 1):
                K.rbox("nw_ln_frd", (s * 8.9 + q * 0.95, YB + 2.36, 4.0), (1.76, 0.24, 7.0), white if s < 0 else low, bevel=0.08)
                K.rbox("nw_ln_frh", (s * 8.9 + q * 0.3, YB + 2.56, 4.4), (0.18, 0.24, 1.5), steel2, bevel=0.06)
    # ---------------- 배식대
    K.rbox("nw_ln_ct", (0.0, -6.0, 1.36), (15.0, 2.0, 2.76), low, bevel=0.1)
    for k in range(5):
        K.rbox("nw_ln_cp", (-5.8 + k * 2.9, -4.96, 1.45), (2.5, 0.2, 1.9), K.M("nw_ln_cp%d" % (k % 2), ("#fbf3dc", "#f8cf6a")[k % 2], 0.6), bevel=0.07)
    K.rbox("nw_ln_ctt", (0.0, -6.0, 2.86), (15.5, 2.3, 0.28), steel, bevel=0.08)
    foods = ("#e8a040", "#fbf6ea", "#7fb86c", "#d9603c", "#f2c65a", "#c98a4c")
    G = K.SB("nw_ln_food")
    for k, c in enumerate(foods):
        x = -6.0 + k * 2.4
        K.rbox("nw_ln_pan", (x, -6.2, 3.05), (2.0, 1.5, 0.3), steel2, bevel=0.07)
        m = K.M("nw_fd" + c[1:], c, 0.75)
        for j in range(5):
            K.ball(G, (x + (j % 3 - 1) * 0.52, -6.45 + (j // 3) * 0.5 + 0.1 * (j % 2), 3.2), 0.36, 0.33, 0.24 + 0.05 * (j % 2), m, 20, 11)
    G.build()
    # 유리 대신 뚫린 가림대 (기둥 + 윗선반 + 등)
    for x in (-7.3, -2.45, 2.45, 7.3):
        K.rbox("nw_ln_gp", (x, -5.25, 4.4), (0.22, 0.22, 2.9), steel2, bevel=0.05)
    K.rbox("nw_ln_gs", (0.0, -5.5, 5.9), (15.3, 1.3, 0.22), steel, bevel=0.07)
    # ---------------- 위쪽 그림 차림판 (글씨 없음)
    K.rbox("nw_ln_bd", (0.0, -5.6, 8.2), (11.5, 0.4, 2.2), wood, bevel=0.1)
    for x in (-4.6, 4.6):
        K.rbox("nw_ln_bdh", (x, -5.6, 9.85), (0.24, 0.2, 1.4), steel2, bevel=0.05)
    G = K.SB("nw_ln_ic")
    for k, (c, d) in enumerate((("#f8cf6a", "#d98a3c"), ("#a8d4f0", "#fbf6ea"), ("#f4a08c", "#e0704a"), ("#b8dca0", "#5f9c50"))):
        x = 4.05 - k * 2.7
        K.rbox("nw_ln_bp", (x, -5.42, 8.2), (2.3, 0.24, 1.7), K.M("nw_ic" + c[1:], c, 0.7), bevel=0.05)
        K.cyl(G, (x, -5.36, 8.2), (0, 1, 0), 0.62, 0.14, white, sides=36)
        K.ball(G, (x, -5.2, 8.2), 0.4, 0.14, 0.34, K.M("nw_id" + d[1:], d, 0.7), 24, 13)
    K.smooth(G.build())
    # ---------------- 창 벽 (-x)
    with K.cut((-X + 0.3, 0.0, 0.0), (1.0, 0.0, 0.0)):
        B = K.Batch("nw_ln_right")
        K.wall_open(B, "y", -X, 1, YB, YE, CEIL, [(y, w, 3.1, 9.1) for y, w in WIN], wall)
        B.box((-X + 0.02, (YB + YE) / 2, 1.18), (0.2, YE - YB - 0.1, 2.56), low)
        for y, w in WIN:
            K.window_frame(B, -X - 0.1, y, 3.1, w - 0.06, 6.0, white, axis="y", t=0.3, depth=0.62)
            B.box((-X + 0.2, y, 2.88), (0.84, w + 0.9, 0.24), white)
        B.build()
    with K.cut((X - 0.3, 0.0, 0.0), (-1.0, 0.0, 0.0)):
        B = K.Batch("nw_ln_left")
        K.wall_open(B, "y", X, -1, YB, YE, CEIL, [], wall)
        B.box((X - 0.02, (YB + YE) / 2, 1.18), (0.2, YE - YB - 0.1, 2.56), low)
        B.build()
        for k, c in enumerate((("#cfe8f6", "#7fb58a", "#f8c868"), ("#f8c868", "#e88a5e", "#fbf3dc"), ("#f4c4b4", "#6cb488", "#fbf3dc"))):
            K.frame_pic(X, 0.0 + k * 6.0, 6.2, 3.6, 2.6, c, axis="y", n=-1)
    # ---------------- 앞 벽: 문
    with K.cut((0.0, YF - 0.3, 0.0), (0.0, -1.0, 0.0)):
        B = K.Batch("nw_ln_front")
        K.wall_open(B, "x", YF, -1, -X - 0.1, X + 0.1, CEIL + 0.05, [], wall)
        B.box((0.0, YF - 0.02, 1.18), (2 * X - 0.5, 0.2, 2.56), low)
        B.build()
        K.rbox("nw_ln_df", (0.0, YF - 0.05, 3.8), (6.6, 0.44, 7.8), white, bevel=0.08)
        for s in (-1, 1):
            K.rbox("nw_ln_d", (s * 1.5, YF - 0.2, 3.6), (2.8, 0.3, 7.0), wood, bevel=0.07)
            K.rbox("nw_ln_dg", (s * 1.5, YF - 0.32, 5.3), (1.7, 0.22, 2.2), K.M("nw_glass", "#a8cfe4", 0.3), bevel=0.05)
            K.frame_pic(s * 8.0, YF, 6.2, 3.4, 2.5, ("#cfe8f6", "#7fb58a", "#f8c868"), n=-1)
    # ---------------- 천장 + 등
    with K.cut((0.0, 0.0, CEIL + 0.22), (0.0, 0.0, -1.0)):
        B = K.Batch("nw_ln_ceil")
        B.box((0.0, (YE + YB - 0.5) / 2, CEIL + 0.25), (2 * X + 1.0, YE - YB + 0.5, 0.5), K.ceil_mat("nw_ln_ceil", "#fbf7ee", 0.26))
        B.build()
        for y in (0.0, 9.0, 18.0, 27.0, 36.0):
            for x in (-7.0, 0.0, 7.0):
                K.rbox("nw_ln_lb", (x, y, CEIL - 0.08), (1.6, 4.6, 0.36), white, bevel=0.1)
                K.rbox("nw_ln_lp", (x, y, CEIL - 0.24), (1.1, 4.0, 0.26), K.glow("#fff6e0", 1.5), bevel=0.08)
    # ---------------- 긴 식탁 + 긴 의자
    k = 0
    for y0, y1 in ((-1.5, 9.5), (11.5, 22.5)):
        c, L = (y0 + y1) / 2, y1 - y0
        for s in (-1, 1):
            K.rbox("nw_ln_tb", (s * 7.4, c, 2.47), (2.6, L, 0.26), wood, bevel=0.09)
            for dx in (-2.2, 2.2):
                K.rbox("nw_ln_bn", (s * 7.4 + dx, c, 1.28), (1.2, L - 0.4, 0.24), K.M("nw_ln_bn", "#5fa8c8", 0.55), bevel=0.08)
            for y in (y0 + 1.4, y1 - 1.4):
                K.rbox("nw_ln_tl", (s * 7.4, y, 1.2), (0.4, 0.5, 2.4), steel2, bevel=0.06)
                K.rbox("nw_ln_tf", (s * 7.4, y, 0.14), (5.3, 0.42, 0.28), steel2, bevel=0.06)
                for dx in (-2.2, 2.2):
                    K.rbox("nw_ln_bl", (s * 7.4 + dx, y, 0.68), (0.3, 0.32, 1.1), steel2, bevel=0.05)
            for y in (y0 + 3.2, y0 + 7.6):
                tray(s * 7.4 + (0.5 if k % 2 else -0.5), y, 2.6, k, yaw=90 + (k % 3 - 1) * 6)
                k += 1
    # ---------------- 창 밖
    K.out_trees("nw_ln_out", [(-28.0 - (i % 3) * 4, -20 + i * 8.0, 1.5 + (i % 2), 4.4 + (i % 3) * 0.6) for i in range(9)])
    S.plane("nw_ln_ground", -160.0, -120.0, -12.6, 120.0, -3.0, K.M("nw_grass", "#9ccc86", 0.95))
    # ---------------- 빛
    K.area((1.0, 3.0, CEIL - 0.9), "#fff2de", 640.0, size=10.0).data.use_shadow = True
    K.area((0.0, -8.0, CEIL - 1.0), "#fff4e4", 420.0, size=6.0)
    for y in (18.0, 33.0):
        K.area((0.0, y, CEIL - 0.9), "#fff2de", 540.0, size=10.0)
    K.front_fill("#fff6ec", 1.05)

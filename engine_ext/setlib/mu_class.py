# -*- coding: utf-8 -*-
"""mu_class: 24편 고등학교 교실 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 바닥 [-9.5..9.5, -11..12], 천장 10.4. 뒤 벽 안쪽 면 y=-11 에 초록 칠판 (가운데 (0,-10.8,6.1) 폭 11.4 높이 4.2, 글씨 없음).
- 맨 앞 붙은 책상 2개: 의자 (2.25,1.5) (-2.25,1.5), 앉는 면 1.0, +y(카메라)를 봄. 책상 가운데 y 3.2, 윗면 z 2.6, 각각 폭 4.46, y 2.1..4.3.
  두 책상은 x=0 에서 붙음 (분필 선 소품은 (0,3.2,2.6)).
- 뒤로 책상 4열 x 2줄: x -6.3,-2.1,2.1,6.3 / 의자 y -3.4, -7.2 (책상은 의자 앞 1.7). 역시 카메라를 봄.
- 창: 화면 오른쪽 벽 x=-9.5 에 큰 창 3개 (햇살이 바닥에). 왼쪽 벽에 미닫이 문과 게시판. 앞 벽 y=12 (카메라가 밖이면 숨음).
- 바닥·천장·옆벽은 y=45 까지 뻗음.
룩: mu_class_day.
"""
import random

import mu_kitc as K
import sets as S

X, YB, YF, YE, CEIL = 9.5, -11.0, 12.0, 45.0, 10.4
WIN = [(-6.6, 5.4), (0.4, 5.4), (7.4, 5.4)]


def build(rng, lk):
    rng = random.Random(2417)
    wall = K.M("mu_cr_wall", "#f7ecd4", 0.9, spec=0.15)
    low = K.M("mu_cr_low", "#d9b888", 0.7, spec=0.2)
    white = K.M("mu_cr_white", "#fbf9f3", 0.5)
    wood = K.M("mu_cr_wood", "#b9824e", 0.55)
    floor = K.planks("mu_cr_floor", ("#d3a878", "#cb9e6c", "#dab284"), 1.9, 0.5)
    F = K.Batch("mu_cr_floor")
    F.box((0.0, (YE + YB - 0.6) / 2, -0.5), (2 * X + 1.0, YE - YB + 0.6, 1.0), floor)
    F.build()
    # ---------------- 뒤 벽 + 칠판
    with K.cut((0.0, YB + 0.3, 0.0), (0.0, 1.0, 0.0)):
        B = K.Batch("mu_cr_back")
        K.wall_open(B, "x", YB, 1, -X - 0.5, X + 0.5, CEIL, [], wall)
        B.box((0.0, YB + 0.02, 1.2), (2 * X - 0.1, 0.2, 2.6), low)
        B.build()
        K.rbox("mu_cr_bf", (0.0, YB + 0.08, 6.1), (12.2, 0.44, 5.0), wood, bevel=0.12)
        K.rbox("mu_cr_bb", (0.0, YB + 0.2, 6.1), (11.4, 0.34, 4.2), K.cached("mu_cr_board", lambda nm: K.C.noise(nm, "#2f6b52", "#2b634c", scale=0.35, rough=0.92)), bevel=0.05)
        K.rbox("mu_cr_tr", (0.0, YB + 0.5, 3.66), (11.0, 0.62, 0.24), wood, bevel=0.07)
        for x, c in ((-2.4, "#fbf8f0"), (-1.5, "#f8d860"), (3.0, "#fbf8f0")):
            K.rbox("mu_cr_ch", (x, YB + 0.55, 3.86), (0.62, 0.2, 0.2), K.M("mu_cr_ch" + c[1:], c, 0.9), bevel=0.07)
        K.rbox("mu_cr_er", (4.3, YB + 0.55, 3.92), (0.95, 0.4, 0.34), K.M("mu_cr_er", "#3f6fb0", 0.8), bevel=0.08)
        G = K.Batch("mu_cr_clock")
        K.cyl(G, (0.0, YB - 0.1, 9.45), (0, 1, 0), 0.72, 0.4, wood, sides=40)
        K.cyl(G, (0.0, YB, 9.45), (0, 1, 0), 0.57, 0.38, white, sides=40)
        hand = K.M("mu_cr_hand", "#2a3444", 0.5)
        G.box((0.0, YB + 0.44, 9.6), (0.1, 0.08, 0.42), hand)
        G.box((-0.14, YB + 0.52, 9.45), (0.38, 0.08, 0.1), hand)
        K.smooth(G.build())
        for s in (-1, 1):                                                            # 칠판 옆 색종이 판
            K.rbox("mu_cr_pb", (s * 7.9, YB + 0.06, 6.2), (2.3, 0.34, 3.6), K.M("mu_cr_pb", "#9cc8b4", 0.9), bevel=0.08)
            for k, c in enumerate(("#fbf3dc", "#f8c868", "#f2a08c") if s > 0 else ("#a8d4f0", "#fbf3dc", "#f8c868")):
                K.rbox("mu_cr_pp", (s * 7.9 + (k % 2 - 0.5) * 0.5, YB + 0.26, 7.3 - k * 1.1), (1.2, 0.12, 0.85), K.M("mu_cr_pp" + c[1:], c, 0.85), bevel=0.03)
    # ---------------- 창 벽 (-x)
    with K.cut((-X + 0.3, 0.0, 0.0), (1.0, 0.0, 0.0)):
        B = K.Batch("mu_cr_right")
        K.wall_open(B, "y", -X, 1, YB, YE, CEIL, [(y, w, 3.1, 9.1) for y, w in WIN], wall)
        B.box((-X + 0.02, (YB + YE) / 2, 1.18), (0.2, YE - YB - 0.1, 2.56), low)
        for y, w in WIN:
            K.window_frame(B, -X - 0.1, y, 3.1, w - 0.06, 6.0, white, axis="y", t=0.3, depth=0.62)
            B.box((-X + 0.2, y, 2.88), (0.84, w + 0.9, 0.24), white)
        B.build()
        G = K.SB("mu_cr_cur")
        cur = K.M("mu_cr_cur", "#fff2d2", 0.95, spec=0.08)
        for y in (-10.25, -3.1, 3.9, 10.9):
            for k in range(3):
                K.cyl(G, (-X + 0.46, y - 0.42 + k * 0.42, 2.4 + 0.05 * (k % 2)), (0, 0, 1), 0.29, 7.0 + 0.06 * (k % 2), cur, sides=16)
        G.build()
    # ---------------- 문 벽 (+x)
    with K.cut((X - 0.3, 0.0, 0.0), (-1.0, 0.0, 0.0)):
        B = K.Batch("mu_cr_left")
        K.wall_open(B, "y", X, -1, YB, YE, CEIL, [], wall)
        B.box((X - 0.02, (YB + YE) / 2, 1.18), (0.2, YE - YB - 0.1, 2.56), low)
        B.build()
        K.rbox("mu_cr_df", (X - 0.02, -7.6, 3.7), (0.44, 4.4, 7.6), white, bevel=0.08)
        K.rbox("mu_cr_d", (X - 0.16, -7.6, 3.5), (0.3, 3.7, 6.9), wood, bevel=0.07)
        K.rbox("mu_cr_dg", (X - 0.28, -7.6, 5.2), (0.2, 2.3, 2.2), K.M("mu_cr_glass", "#a8cfe4", 0.3), bevel=0.05)
        K.rbox("mu_cr_nb", (X - 0.05, 1.5, 6.3), (0.34, 7.2, 3.6), wood, bevel=0.08)
        K.rbox("mu_cr_nbi", (X - 0.16, 1.5, 6.3), (0.26, 6.6, 3.0), K.M("mu_cr_cork", "#e0b27a", 0.9), bevel=0.05)
        for k, c in enumerate(("#fbf3dc", "#a8d4f0", "#f8c868", "#f2a08c")):
            K.rbox("mu_cr_np", (X - 0.31, -0.9 + k * 1.6, 6.3 + (k % 2 - 0.5) * 0.5), (0.12, 1.2, 1.7), K.M("mu_cr_pp" + c[1:], c, 0.85), bevel=0.03)
    # ---------------- 앞 벽 (반대 샷): 낮은 사물함과 게시판
    with K.cut((0.0, YF - 0.3, 0.0), (0.0, -1.0, 0.0)):
        B = K.Batch("mu_cr_front")
        K.wall_open(B, "x", YF, -1, -X - 0.1, X + 0.1, CEIL + 0.05, [], wall)
        B.build()
        K.rbox("mu_cr_lk", (0.0, YF - 0.6, 1.3), (16.0, 1.5, 2.7), white, bevel=0.08)
        for k in range(8):
            K.rbox("mu_cr_lkd", (-7.0 + k * 2.0, YF - 1.38, 1.35), (1.76, 0.2, 2.2), K.M("mu_cr_lkd%d" % (k % 2), ("#f2b45a", "#7fb8d8")[k % 2], 0.6), bevel=0.07)
        K.rbox("mu_cr_fb", (0.0, YF - 0.08, 6.4), (12.0, 0.4, 4.2), wood, bevel=0.1)
        K.rbox("mu_cr_fbi", (0.0, YF - 0.2, 6.4), (11.2, 0.3, 3.4), K.M("mu_cr_cork", "#e0b27a", 0.9), bevel=0.05)
        for k in range(5):
            c = ("#fbf3dc", "#a8d4f0", "#f8c868", "#f2a08c", "#fbf3dc")[k]
            K.rbox("mu_cr_np", (-4.2 + k * 2.1, YF - 0.37, 6.4 + (k % 2 - 0.5) * 0.5), (1.5, 0.12, 2.0), K.M("mu_cr_pp" + c[1:], c, 0.85), bevel=0.03)
    # ---------------- 천장 + 등
    with K.cut((0.0, 0.0, CEIL + 0.22), (0.0, 0.0, -1.0)):
        B = K.Batch("mu_cr_ceil")
        B.box((0.0, (YE + YB - 0.5) / 2, CEIL + 0.25), (2 * X + 1.0, YE - YB + 0.5, 0.5), K.ceil_mat("mu_cr_ceil", "#fbf7ee", 0.26))
        B.build()
        for y in (-6.0, 1.5, 9.0, 21.0, 33.0):
            for x in (-4.6, 4.6):
                K.rbox("mu_cr_lb", (x, y, CEIL - 0.08), (1.6, 4.6, 0.36), white, bevel=0.1)
                K.rbox("mu_cr_lp", (x, y, CEIL - 0.24), (1.1, 4.0, 0.26), K.glow("#fff6e0", 1.5), bevel=0.08)
    # ---------------- 책상
    for x in (2.25, -2.25):
        K.desk_set(x, 3.2, 1.5, w=4.46, d=2.2)
    books = ("#e2675a", "#5a96d2", "#f0b84a", "#6cb488")
    k = 0
    for cy in (-3.4, -7.2):
        for x in (-6.3, -2.1, 2.1, 6.3):
            K.desk_set(x, cy + 1.7, cy)
            if k % 3 != 1:
                K.rbox("mu_cr_bk", (x + rng.uniform(-0.5, 0.5), cy + 1.75, 2.72), (1.2, 0.9, 0.26), K.M("mu_cr_bk%d" % (k % 4), books[k % 4], 0.7), bevel=0.05, yaw=rng.uniform(-14, 14))
            k += 1
    # ---------------- 창 밖
    K.out_trees("mu_cr_out", [(-25.0 - (i % 3) * 4, -22 + i * 7.5, 1.5 + (i % 2), 4.4 + (i % 3) * 0.6) for i in range(8)])
    S.plane("mu_cr_ground", -160.0, -120.0, -10.1, 120.0, -3.0, K.M("mu_cr_grass", "#9ccc86", 0.95))
    # ---------------- 빛
    a = K.area((1.5, 0.0, CEIL - 0.9), "#fff2de", 700.0, size=8.0)
    a.data.use_shadow = True
    for y in (18.0, 33.0):
        K.area((0.0, y, CEIL - 0.9), "#fff2de", 620.0, size=9.0)
    K.front_fill("#fff6ec", 1.1)
    S.sun(0.75, 14.0, 180.0, "#fff2de", 20.0, False)                 # 앞 벽(반대 샷) 채움: 그림자 없는 해라 천장에 경계선이 안 생김

# -*- coding: utf-8 -*-
"""gp_class: 26편 중학교 교실 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0)
- 바닥 나무 마루 [-10..10, -17..20], 천장 10.8. 옆벽·바닥·천장은 y 46 까지 이어짐 (앞 벽 y=20 은 카메라가 밖이면 숨음).
- 뒤 벽 y=-17: 큰 창 3개(z 3.7..9.5)와 그 아래 낮은 책장(윗면 z 2.9). 왼쪽 벽(+x): 초록 칠판 (y -10..2). 오른쪽 벽(-x): 게시판, 미닫이 문.
- 맨 앞 책상 2개: 의자 (2,1.5) (-2,1.5), 앉는 면 1.0, +y 를 봄. 책상 가운데 y 3.2 (앞 끝 y 4.15), 윗면 z 2.6, 폭 2.9.
- 뒤로 4줄 x 4열: x 6,2,-2,-6 / 의자 y -1.9,-5.3,-8.7,-12.1.
룩: gp_class_day / gp_class_sunset.
"""
import random

import gp_kita as G
import mu_kitc as K
import sets as S

X, YB, YF, YE, CEIL = 10.0, -17.0, 20.0, 46.0, 10.8


def build(rng, lk):
    rng = random.Random(2607)
    sunset = lk.get("klass") == "sunset"
    wall, low = K.M("gp_c_wall", "#f3ead8", 0.9, spec=0.12), K.M("gp_c_low", "#8fb7a6", 0.75, spec=0.15)
    white, wood, dark = K.M("gp_c_white", "#fbf8f0", 0.5), K.M("gp_c_wood", "#b07a4a", 0.55), K.M("gp_c_dark", "#8c5c38", 0.6)
    F = K.Batch("gp_c_floor")
    F.box((0.0, (YE + YB - 0.6) / 2, -0.5), (2 * X + 1.0, YE - YB + 0.6, 1.0), K.planks("gp_c_floor", ("#c08a5a", "#b88252", "#c89464"), 1.5, 0.45, seam="#a06c42"))
    F.build()
    # ---------------- 뒤 벽: 큰 창 + 낮은 책장
    wins = [(-6.4, 5.4), (0.0, 5.4), (6.4, 5.4)]
    with K.cut((0.0, YB + 0.3, 0.0), (0.0, 1.0, 0.0)):
        B = K.Batch("gp_c_back")
        K.wall_open(B, "x", YB, 1, -X - 0.5, X + 0.5, CEIL, [(x, w, 3.7, 9.5) for x, w in wins], wall)
        for x, w in wins:
            K.window_frame(B, x, YB - 0.1, 3.7, w - 0.06, 5.8, white, axis="x", t=0.3, depth=0.62)
        B.box((0.0, YB + 0.3, 3.5), (2 * X - 0.1, 0.9, 0.26), white)
        B.build()
        H = K.Batch("gp_c_shelf")                                                              # 책장: 상자 틀 + 책
        d, yc = 1.5, YB + 0.8
        H.box((0.0, yc, 2.78), (18.6, d + 0.16, 0.24), wood)
        H.box((0.0, yc, 0.2), (18.4, d, 0.4), wood)
        H.box((0.0, YB + 0.14, 1.55), (18.3, 0.2, 2.4), dark)
        for k in range(7):
            H.box((-9.1 + k * 18.2 / 6, yc, 1.53), (0.22, d, 2.32), wood)
        cols = ("#d9645a", "#5a94cc", "#eab54c", "#6cae86", "#9a78c0", "#ef9a6a", "#f2ead6")
        for k in range(6):
            x = -9.1 + k * 18.2 / 6 + 0.3
            end = x + 18.2 / 6 - 0.62
            while x < end - 0.34:
                w = rng.uniform(0.3, 0.44)
                if rng.random() < 0.84:
                    h = rng.uniform(1.35, 1.9)
                    H.box((x + w / 2, yc + 0.05, 0.38 + h / 2), (w - 0.05, 1.05, h), K.M("gp_c_book%d" % (cols.index(c := rng.choice(cols))), c, 0.75))
                x += w
        K.bev(H.build(), 0.03)
        P = K.SB("gp_c_plants")
        K.pot_plant(P, -7.9, yc, 0.62, rng, "#e8a070", 2.9)
        K.pot_plant(P, 3.2, yc, 0.55, rng, "#f3ecdc", 2.9)
        K.ball(P, (7.6, yc, 3.72), 0.8, 0.8, 0.8, K.M("gp_c_globe", "#6fb4d8", 0.45), 28, 15)       # 지구본 모양 공 (그림 없음)
        K.cyl(P, (7.6, yc, 2.86), (0, 0, 1), 0.5, 0.2, dark, sides=28)
        P.build()
        C = K.SB("gp_c_curtain")
        cur = K.M("gp_c_cur", "#f7e4b8", 0.95, spec=0.08)
        for x in (-9.62, -3.2, 3.2, 9.62):
            for k in range(3):
                K.cyl(C, (x - 0.3 + k * 0.3 - 0.12 * (x > 9) + 0.12 * (x < -9), YB + 0.36 + 0.05 * (k % 2), 3.72 + 0.04 * (k % 2)), (0, 0, 1), 0.21, 6.1 + 0.05 * (k % 2), cur, sides=16)
        C.build()
    # ---------------- 왼쪽 벽 (+x): 초록 칠판
    with K.cut((X - 0.3, 0.0, 0.0), (-1.0, 0.0, 0.0)):
        B = K.Batch("gp_c_left")
        K.wall_open(B, "y", X, -1, YB, YE, CEIL, [], wall)
        B.box((X - 0.02, (YB + YE) / 2, 1.2), (0.2, YE - YB - 0.1, 2.6), low)
        B.box((X - 0.06, (YB + YE) / 2, 2.58), (0.36, YE - YB - 0.14, 0.24), white)
        B.build()
        K.rbox("gp_c_bf", (X - 0.08, -4.0, 6.1), (0.44, 12.8, 5.0), wood, bevel=0.12)
        K.rbox("gp_c_bb", (X - 0.2, -4.0, 6.1), (0.34, 12.0, 4.2), K.cached("gp_c_board", lambda nm: K.C.noise(nm, "#33705a", "#2f6853", scale=0.35, rough=0.92)), bevel=0.05)
        K.rbox("gp_c_tr", (X - 0.5, -4.0, 3.66), (0.62, 11.6, 0.24), wood, bevel=0.07)
        for y, c in ((-6.4, "#fbf8f0"), (-5.5, "#f8d860"), (-1.0, "#f4a0a8")):
            K.rbox("gp_c_ch", (X - 0.55, y, 3.86), (0.2, 0.62, 0.2), K.M("gp_c_ch" + c[1:], c, 0.9), bevel=0.07)
        K.rbox("gp_c_er", (X - 0.55, 0.6, 3.92), (0.4, 0.95, 0.34), K.M("gp_c_er", "#3f6fb0", 0.8), bevel=0.08)
        W = K.Batch("gp_c_clock")
        K.cyl(W, (X + 0.1, -4.0, 9.55), (-1, 0, 0), 0.72, 0.4, wood, sides=40)
        K.cyl(W, (X, -4.0, 9.55), (-1, 0, 0), 0.57, 0.38, white, sides=40)
        hand = K.M("gp_c_hand", "#2a3444", 0.5)
        W.box((X - 0.44, -4.0, 9.7), (0.08, 0.1, 0.42), hand)
        W.box((X - 0.52, -4.14, 9.55), (0.08, 0.38, 0.1), hand)
        K.smooth(W.build())
        for k, (y, c) in enumerate(((5.2, "#f8c868"), (7.6, "#a8d4f0"), (10.0, "#f2a08c"), (12.4, "#b4dca4"))):   # 색종이 그림 네 장
            K.rbox("gp_c_pic", (X - 0.02, y, 6.6 + (k % 2 - 0.5) * 0.5), (0.24, 1.8, 2.4), white, bevel=0.05)
            K.rbox("gp_c_pic2", (X - 0.12, y, 6.6 + (k % 2 - 0.5) * 0.5), (0.2, 1.4, 2.0), K.M("gp_c_pc" + c[1:], c, 0.85), bevel=0.04)
    # ---------------- 오른쪽 벽 (-x): 게시판 + 미닫이 문
    with K.cut((-X + 0.3, 0.0, 0.0), (1.0, 0.0, 0.0)):
        B = K.Batch("gp_c_right")
        K.wall_open(B, "y", -X, 1, YB, YE, CEIL, [], wall)
        B.box((-X + 0.02, (YB + YE) / 2, 1.2), (0.2, YE - YB - 0.1, 2.6), low)
        B.box((-X + 0.06, (YB + YE) / 2, 2.58), (0.36, YE - YB - 0.14, 0.24), white)
        B.build()
        for y in (-12.6, 9.6):
            K.rbox("gp_c_df", (-X + 0.1, y, 3.7), (0.6, 4.6, 7.7), white, bevel=0.08)
            K.rbox("gp_c_d", (-X + 0.28, y, 3.5), (0.42, 3.8, 6.9), wood, bevel=0.07)
            K.rbox("gp_c_dg", (-X + 0.4, y, 5.2), (0.3, 2.3, 2.2), K.M("gp_c_glass", "#a8cfe4", 0.3), bevel=0.05)
        K.rbox("gp_c_nb", (-X + 0.05, -2.4, 6.3), (0.34, 11.0, 4.0), wood, bevel=0.08)
        K.rbox("gp_c_nbi", (-X + 0.16, -2.4, 6.3), (0.26, 10.4, 3.4), K.M("gp_c_cork", "#e0b27a", 0.9), bevel=0.05)
        for k in range(6):
            c = ("#fbf3dc", "#a8d4f0", "#f8c868", "#f2a08c", "#b4dca4", "#fbf3dc")[k]
            K.rbox("gp_c_np", (-X + 0.31, -6.5 + k * 1.64, 6.3 + (k % 2 - 0.5) * 0.6), (0.12, 1.2, 1.7), K.M("gp_c_pc" + c[1:], c, 0.85), bevel=0.03)
    # ---------------- 앞 벽 (반대 샷): 사물함 + 게시판
    with K.cut((0.0, YF - 2.6, 0.0), (0.0, -1.0, 0.0)):
        B = K.Batch("gp_c_front")
        K.wall_open(B, "x", YF, -1, -X - 0.1, X + 0.1, CEIL + 0.05, [], wall)
        B.build()
        K.rbox("gp_c_lk", (0.0, YF - 0.7, 2.1), (17.0, 1.5, 4.3), white, bevel=0.08)
        for r in range(2):
            for k in range(8):
                K.rbox("gp_c_lkd", (-7.35 + k * 2.1, YF - 1.48, 1.15 + r * 1.95), (1.84, 0.2, 1.72), K.M("gp_c_lkd%d" % ((k + r) % 2), ("#f0b86a", "#86bcae")[(k + r) % 2], 0.6), bevel=0.07)
        K.rbox("gp_c_fb", (0.0, YF - 0.08, 7.3), (13.0, 0.4, 4.0), wood, bevel=0.1)
        K.rbox("gp_c_fbi", (0.0, YF - 0.2, 7.3), (12.2, 0.3, 3.2), K.M("gp_c_cork", "#e0b27a", 0.9), bevel=0.05)
        for k in range(5):
            c = ("#fbf3dc", "#a8d4f0", "#f8c868", "#f2a08c", "#b4dca4")[k]
            K.rbox("gp_c_np", (-4.6 + k * 2.3, YF - 0.37, 7.3 + (k % 2 - 0.5) * 0.5), (1.6, 0.12, 2.0), K.M("gp_c_pc" + c[1:], c, 0.85), bevel=0.03)
    # ---------------- 천장 + 등
    with K.cut((0.0, 0.0, CEIL + 0.22), (0.0, 0.0, -1.0)):
        B = K.Batch("gp_c_ceil")
        B.box((0.0, (YE + YB - 0.5) / 2, CEIL + 0.25), (2 * X + 1.0, YE - YB + 0.5, 0.5), K.ceil_mat("gp_c_ceil" + ("s" if sunset else ""), "#fbf4e6", 0.2 if sunset else 0.26))
        B.build()
        for y in (-11.0, -3.0, 5.0, 13.0, 25.0, 37.0):
            for x in (-4.8, 4.8):
                K.rbox("gp_c_lb", (x, y, CEIL - 0.08), (1.6, 4.6, 0.36), white, bevel=0.1)
                K.rbox("gp_c_lp", (x, y, CEIL - 0.24), (1.1, 4.0, 0.26), white if sunset else K.glow("#fff6e0", 1.5), bevel=0.08)
    # ---------------- 책상
    for x in (2.0, -2.0):
        K.desk_set(x, 3.2, 1.5, w=2.9)
    k = 0
    for cy in (-1.9, -5.3, -8.7, -12.1):
        for x in (6.0, 2.0, -2.0, -6.0):
            K.desk_set(x, cy + 1.7, cy)
            if k % 3 == 0:
                K.rbox("gp_c_bk", (x + rng.uniform(-0.4, 0.4), cy + 1.75, 2.72), (1.2, 0.9, 0.26), K.M("gp_c_bk%d" % (k % 4), ("#d9645a", "#5a94cc", "#eab54c", "#6cae86")[k % 4], 0.7), bevel=0.05, yaw=rng.uniform(-14, 14))
            k += 1
    # ---------------- 창 밖
    S.plane("gp_c_ground", -200.0, -260.0, 200.0, YB - 0.8, -3.0, K.M("gp_c_grass" + ("s" if sunset else ""), "#d8a868" if sunset else "#b9bd84", 0.95))
    T = G.SB("gp_c_out")
    bark, ever = K.M("gp_c_bark", "#84674f", 0.9), [K.M("gp_c_ev%d" % i, c, 0.9, spec=0.08) for i, c in enumerate(("#6ea86c", "#5f9a62", "#7cb478"))]
    for i in range(7):
        G.fir(T, -30 + i * 10.0, -44.0 - 5 * (i % 2), -3.0, 1.25 + 0.2 * (i % 3), ever, bark)
    T.build(shadows=False)
    # ---------------- 빛
    c = "#ffd2a0" if sunset else "#fff2de"
    a = K.area((1.5, -2.0, CEIL - 0.9), c, 420.0 if sunset else 760.0, size=8.0)
    a.data.use_shadow = True
    for y in (12.5, 33.0):
        K.area((0.0, y, CEIL - 0.9), c, 430.0 if sunset else 620.0, size=9.0)
    K.front_fill("#ffdcbc" if sunset else "#fff6ec", 0.95 if sunset else 1.1)
    S.sun(0.6, 14.0, 180.0, c, 20.0, False).data.specular_factor = 0.0

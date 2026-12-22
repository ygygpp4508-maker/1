# -*- coding: utf-8 -*-
"""ac_class: 27편 교실 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음). 한 교실이 해마다 달라짐.

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 바닥 [-9.6..9.6, -8.4..20], 천장 10.2. 옆벽·바닥·천장은 y 46 까지 뻗음 (앞 벽 y=20 은 카메라가 밖이면 숨음).
- 학생은 +y 를 보고 앉고, 초록 칠판(글씨 없음)은 앞 벽 y=20 (반대 방향 샷에서 보임).
- 뒤 벽 안쪽 면 y=-8.4: 화면 왼쪽 빈 벽 = 달력 자리 (5,-8,z 6) 빈 칸 x 2.4..7.6, z 3.1..9.8. 가운데 게시판 x -4.5..1.7. 화면 오른쪽 모서리에 큰 창.
  벽 아래 낮은 사물함(윗면 z 2.6, y -8.4..-7.3).
- 화면 오른쪽 벽(-x) 큰 창 4개(봄 햇살), 창가 화분. 왼쪽 벽(+x) 문과 그림.
- 맨 앞 책상 2개: 의자 (2,1.5) (-2,1.5) 앉는 면 1.0. 책상 가운데 y 3.2, 윗면 z 2.6, 폭 2.9. 책상 위는 늘 비어 있음.
- 뒤로 2줄 x 4열: 의자 y -1.9,-5.3 / x 6,2,-2,-6.
룩: ac_class_13 / ac_class_14 / ac_class_16 (벽 색, 게시판, 화분, 사물함 색, 커튼이 다름).
"""
import random

import ac_kitb as K
import sets as S

X, YB, YF, YE, CEIL = 9.6, -8.4, 20.0, 46.0, 10.2
WIN = [(-4.9, 5.0), (1.7, 5.4), (8.4, 5.4), (15.1, 5.4)]
Y = {13: dict(wall="#fbe08c", low="#f6c25e", cur="#fffaf0", door=("#f59a5c", "#7cc4a4"), board="#e2b67c", rim="#c08650"),
     14: dict(wall="#d6e8a6", low="#93c386", cur="#fff3c8", door=("#6cb2dc", "#f7cf62"), board="#a8d8ee", rim="#fbf6ea"),
     16: dict(wall="#d3deea", low="#8fa6c0", cur="#f1ece2", door=("#6f8db0", "#e9e1d0"), board="#5d7a94", rim="#a9805c")}


def bulletin(B, yr, y):
    """게시판 (판 앞면 y): 해마다 다른 색종이 그림. 가운데 x -1.4, z 6.4, 안쪽 폭 5.6 높이 3.7."""
    M = K.M
    cx, z0, z1 = -1.4, 4.55, 8.25
    if yr == 13:                                                           # 봄 꽃밭과 해
        K.poly(B, [(cx - 2.8, z0), (cx + 2.8, z0), (cx + 2.8, 5.35), (cx + 1.4, 5.65), (cx, 5.4), (cx - 1.5, 5.7), (cx - 2.8, 5.3)], y - 0.05, y + 0.08, M("ac_p_grass", "#8cc86c", 0.85))
        K.poly(B, K.disc(cx - 1.9, 7.45, 0.62, 0.62), y - 0.05, y + 0.1, M("ac_p_sun", "#ff9f4a", 0.85))
        for x, z, r, c in ((2.0, 6.75, 0.62, "#f58aa4"), (0.75, 6.2, 0.5, "#fdf6e6"), (-0.5, 6.95, 0.62, "#e8665c"), (-1.75, 6.15, 0.48, "#c79be0")):
            K.poly(B, [(cx + x - 0.09, 5.2), (cx + x + 0.09, 5.2), (cx + x + 0.09, z), (cx + x - 0.09, z)], y - 0.05, y + 0.13, M("ac_p_stem", "#4f9a52", 0.85))
            K.flower(B, (cx + x, y + 0.2, z), r, M("ac_p_" + c[1:], c, 0.85), M("ac_p_mid", "#ffd257", 0.85))
    elif yr == 14:                                                         # 열기구와 구름
        for x, z, s in ((1.5, 5.3, 1.0), (-1.7, 5.75, 0.85), (-0.1, 7.7, 0.75)):
            w = M("ac_p_cloud", "#ffffff", 0.9)
            for dx, dz, r, t in ((0, 0, 0.42, 0.12), (0.45, -0.08, 0.32, 0.17), (-0.45, -0.06, 0.34, 0.07)):
                K.poly(B, K.disc(cx + x + dx * s, z + dz * s, r * s * 1.2, r * s), y - 0.05, y + t, w)
        for x, z, s, c, c2 in ((1.75, 7.05, 0.95, "#f0685c", "#fdf1d8"), (0.0, 6.2, 1.1, "#ffbf4a", "#f58a4e"), (-1.8, 7.35, 0.8, "#8f86d8", "#f7d3e2")):
            m, m2, bk = M("ac_p_" + c[1:], c, 0.85), M("ac_p_" + c2[1:], c2, 0.85), M("ac_p_bask", "#9a6a42", 0.85)
            K.poly(B, [(cx + x - 0.42 * s, z - 0.5 * s), (cx + x + 0.42 * s, z - 0.5 * s), (cx + x + 0.16 * s, z - 0.95 * s), (cx + x - 0.16 * s, z - 0.95 * s)], y - 0.05, y + 0.22, m2)
            K.poly(B, K.disc(cx + x, z, 0.7 * s, 0.76 * s), y - 0.05, y + 0.27, m)
            K.poly(B, K.disc(cx + x, z, 0.27 * s, 0.7 * s), y - 0.05, y + 0.33, m2)
            K.poly(B, [(cx + x - 0.2 * s, z - 1.3 * s), (cx + x + 0.2 * s, z - 1.3 * s), (cx + x + 0.2 * s, z - 1.0 * s), (cx + x - 0.2 * s, z - 1.0 * s)], y - 0.05, y + 0.22, bk)
    else:                                                                  # 산과 달, 빈 종이
        for k, (x0, x1, xp, zp, c, t) in enumerate(((-2.8, 0.6, -1.2, 7.3, "#8fb0c4", 0.08), (-0.9, 2.8, 1.2, 6.8, "#b4ccd6", 0.13), (-2.0, 1.4, -0.2, 6.0, "#e4e8e4", 0.18))):
            K.poly(B, [(cx + x0, z0), (cx + x1, z0), (cx + xp, zp)], y - 0.05, y + t, M("ac_p_mt%d" % k, c, 0.9))
        K.poly(B, K.disc(cx + 1.9, 7.55, 0.45, 0.45), y - 0.05, y + 0.1, M("ac_p_moon", "#f6e6b4", 0.85))
        for k, x in enumerate((0.75, -0.1)):
            K.poly(B, [(cx + x - 0.32, 7.2 + 0.12 * k), (cx + x + 0.32, 7.2 + 0.12 * k), (cx + x + 0.32, 8.0 + 0.12 * k), (cx + x - 0.32, 8.0 + 0.12 * k)], y - 0.05, y + 0.1, M("ac_p_note%d" % k, ("#f7efdc", "#f0c9a4")[k], 0.9))


def build(rng, lk):
    rng = random.Random(2707)
    yr = lk.get("year", 13)
    c, t = Y[yr], "_%d" % yr
    wall, low = K.M("ac_c_wall" + t, c["wall"], 0.9, spec=0.1), K.M("ac_c_low" + t, c["low"], 0.75, spec=0.15)
    white, wood = K.M("ac_c_white", "#fdfaf2", 0.5), K.M("ac_c_wood", "#c08650", 0.55)
    F = K.Batch("ac_c_floor")
    F.box((4.0, (YE + YB - 0.6) / 2, -0.5), (2 * X + 9.0, YE - YB + 0.6, 1.0), K.planks("ac_c_floor", ("#deb887", "#d6ae7c", "#e5c294"), 1.7, 0.5, seam="#c39a68"))
    F.build()
    cur = K.M("ac_c_cur" + t, c["cur"], 0.95, spec=0.06)
    dm = [K.M("ac_c_dr%d%s" % (i, t), q, 0.6) for i, q in enumerate(c["door"])]
    # ---------------- 뒤 벽: 달력 자리, 게시판, 모서리 창, 사물함
    with K.cut((0.0, YB + 0.3, 0.0), (0.0, 1.0, 0.0)):
        B = K.Batch("ac_c_back")
        K.wall_open(B, "x", YB, 1, -X - 0.5, X + 0.5, CEIL, [(-7.2, 3.5, 3.4, 9.0)], wall)
        K.window_frame(B, -7.2, YB - 0.1, 3.4, 3.44, 5.6, white, axis="x", t=0.28, depth=0.62)
        B.build()
        K.rbox("ac_c_nb", (-1.4, YB + 0.05, 6.4), (6.2, 0.34, 4.3), K.M("ac_c_rim" + t, c["rim"], 0.6), bevel=0.09)
        K.rbox("ac_c_nbi", (-1.4, YB + 0.14, 6.4), (5.7, 0.28, 3.8), K.M("ac_c_cork" + t, c["board"], 0.92, spec=0.08), bevel=0.05)
        B = K.Batch("ac_c_art")
        bulletin(B, yr, YB + 0.28)
        K.smooth(B.build())
        K.rbox("ac_c_lkb", (0.0, YB + 0.52, 1.2), (2 * X - 0.1, 1.0, 2.5), white, bevel=0.05)
        K.rbox("ac_c_lkt", (0.0, YB + 0.56, 2.5), (2 * X - 0.06, 1.2, 0.22), wood, bevel=0.07)
        G = K.SB("ac_c_knob")
        for k in range(9):
            x = 8.4 - k * 2.1
            K.rbox("ac_c_lkd", (x, YB + 1.04, 1.26), (1.84, 0.2, 1.98), dm[k % 2], bevel=0.08)
            K.ball(G, (x - 0.62, YB + 1.2, 1.4), 0.12, 0.1, 0.12, white, 16, 9)
        z, y = 2.61, YB + 0.6
        if yr == 13:
            for x, s, q, a in ((-8.15, 0.8, "#f08a6a", 0.3), (-7.05, 0.8, "#fdf6e6", -0.4), (-5.95, 0.8, "#6cb8d0", 0.2)):
                K.sprout(G, x, y, z, s, q, a)
        elif yr == 14:
            for x, q, b in ((-8.15, "#f08a6a", "#f25f6c"), (-7.05, "#fdf6e6", "#ffc23e"), (-5.95, "#6cb8d0", "#f58ab4")):
                K.tulip(G, x, y, z, 0.8, q, b, x)
        else:
            K.pot_plant(G, -7.9, y, 0.56, rng, "#f3ecdc", z)
            K.pot_plant(G, -6.2, y, 0.5, rng, "#8fa6c0", z)
        # 사물함 위 소품: 해마다 놓인 자리와 색이 다름 (달력 아래와 게시판 아래는 낮은 것만)
        bk = [K.M("ac_c_bk%d" % i, q, 0.7) for i, q in enumerate(("#e8695e", "#5a9ad0", "#f3bd4e", "#72b48c", "#a386cc"))]
        for k in range({13: 3, 14: 4, 16: 2}[yr]):
            K.rbox("ac_c_bs", (8.3 - 0.04 * (k % 2), y, 2.76 + k * 0.27), (1.3 - 0.06 * k, 0.86, 0.24), bk[(k * 2 + yr) % 5], bevel=0.05, yaw=(-5, 4, -3, 6)[k])
        K.ball(G, (1.9 if yr != 14 else -3.9, y, z + 0.36), 0.38, 0.38, 0.38, bk[(yr + 1) % 5], 26, 14)
        G.build()
    # ---------------- 창 벽 (-x, 화면 오른쪽)
    with K.cut((-X + 0.3, 0.0, 0.0), (1.0, 0.0, 0.0)):
        B = K.Batch("ac_c_right")
        K.wall_open(B, "y", -X, 1, YB, YE, CEIL, [(q, w, 3.2, 9.2) for q, w in WIN], wall)
        B.box((-X + 0.02, (YB + 1.2 + YE) / 2, 1.2), (0.2, YE - YB - 1.3, 2.5), low)
        for q, w in WIN:
            K.window_frame(B, -X - 0.1, q, 3.2, w - 0.06, 6.0, white, axis="y", t=0.3, depth=0.62)
        B.box((-X + 0.3, 5.7, 3.02), (0.86, 26.0, 0.24), white)
        B.build()
        G = K.SB("ac_c_cur")
        for q in (-7.75, -1.55, 5.05, 11.75, 18.4):
            K.curtain(G, "y", -X + 0.36, q - 0.42, q + 0.42, 3.24, 9.4, cur, 0.24)
        for k, q in enumerate((-4.9, 0.6, 2.9, 8.4)):
            if yr == 13:
                K.sprout(G, -X + 0.36, q, 3.14, 0.6, ("#fdf6e6", "#f08a6a", "#6cb8d0", "#f7cf62")[k], 1.2)
            elif yr == 14:
                K.tulip(G, -X + 0.36, q, 3.14, 0.6, ("#fdf6e6", "#f08a6a", "#6cb8d0", "#f7cf62")[k], ("#f25f6c", "#ffc23e", "#f58ab4", "#f25f6c")[k], 1.2)
            elif k % 2 == 0:
                K.pot_plant(G, -X + 0.42, q, 0.42, rng, "#f3ecdc", 3.14)
        G.build()
    # ---------------- 왼쪽 벽 (+x): 문, 그림
    with K.cut((X - 0.3, 0.0, 0.0), (-1.0, 0.0, 0.0)):
        B = K.Batch("ac_c_left")
        K.wall_open(B, "y", X, -1, YB, YE, CEIL, [], wall)
        B.box((X - 0.02, (YB + 1.2 + YE) / 2, 1.2), (0.2, YE - YB - 1.3, 2.5), low)
        B.box((X - 0.06, (YB + 1.2 + YE) / 2, 2.52), (0.36, YE - YB - 1.4, 0.24), white)
        B.build()
        for q in (-4.0, 12.6):
            K.rbox("ac_c_df", (X - 0.1, q, 3.7), (0.6, 4.6, 7.7), white, bevel=0.08)
            K.rbox("ac_c_d", (X - 0.28, q, 3.5), (0.42, 3.8, 6.9), dm[0], bevel=0.07)
            K.rbox("ac_c_dg", (X - 0.4, q, 5.2), (0.3, 2.3, 2.2), K.M("ac_c_glass", "#b4d8e8", 0.3), bevel=0.05)
        for k, q in enumerate((1.2, 3.8, 6.4)):
            z = 6.4 + (k % 2 - 0.5) * 0.5
            K.rbox("ac_c_pic", (X - 0.02, q, z), (0.24, 1.9, 2.4), white, bevel=0.05)
            K.rbox("ac_c_pic2", (X - 0.12, q, z), (0.2, 1.5, 2.0), K.M("ac_c_pc%d" % ((k + yr) % 5), ("#f8a48c", "#9ccfec", "#f9d274", "#b0dba0", "#cdb4e6")[(k + yr) % 5], 0.85), bevel=0.04)
    # ---------------- 앞 벽 (반대 샷): 초록 칠판, 시계
    with K.cut((0.0, YF - 0.9, 0.0), (0.0, -1.0, 0.0)):
        B = K.Batch("ac_c_front")
        K.wall_open(B, "x", YF, -1, -X - 0.1, X + 0.1, CEIL + 0.05, [], wall)
        B.box((0.0, YF - 0.02, 1.2), (2 * X - 0.5, 0.2, 2.5), low)
        B.build()
        K.rbox("ac_c_bf", (0.0, YF - 0.08, 6.0), (13.6, 0.44, 5.0), wood, bevel=0.12)
        K.rbox("ac_c_bb", (0.0, YF - 0.2, 6.0), (12.8, 0.34, 4.2), K.cached("ac_c_board", lambda nm: K.noise(nm, "#3a7a5e", "#357257", scale=0.3, rough=0.92)), bevel=0.05)
        K.rbox("ac_c_tr", (0.0, YF - 0.5, 3.56), (12.4, 0.62, 0.24), wood, bevel=0.07)
        for x, q in ((-3.0, "#fdfaf2"), (-2.1, "#f9d95e"), (2.6, "#f6a4b0")):
            K.rbox("ac_c_ch", (x, YF - 0.55, 3.76), (0.62, 0.2, 0.2), K.M("ac_c_ch" + q[1:], q, 0.9), bevel=0.07)
        K.rbox("ac_c_er", (4.6, YF - 0.55, 3.82), (0.95, 0.4, 0.34), K.M("ac_c_er", "#5a7fc0", 0.8), bevel=0.08)
        W = K.Batch("ac_c_clock")
        K.cyl(W, (0.0, YF + 0.1, 9.35), (0, -1, 0), 0.66, 0.4, wood, sides=40)
        K.cyl(W, (0.0, YF, 9.35), (0, -1, 0), 0.52, 0.38, white, sides=40)
        hand = K.M("ac_c_hand", "#3a3444", 0.5)
        W.box((0.0, YF - 0.44, 9.5), (0.1, 0.08, 0.4), hand)
        W.box((0.13, YF - 0.52, 9.35), (0.36, 0.08, 0.1), hand)
        K.smooth(W.build())
    # ---------------- 천장 + 등
    with K.cut((0.0, 0.0, CEIL + 0.22), (0.0, 0.0, -1.0)):
        B = K.Batch("ac_c_ceil")
        B.box((4.0, (YE + YB - 0.5) / 2, CEIL + 0.25), (2 * X + 9.0, YE - YB + 0.5, 0.5), K.ceil_mat("ac_c_ceil" + t, {13: "#fff8e8", 14: "#fbfaec", 16: "#eef1f6"}[yr], 0.18 if yr == 16 else 0.26))
        B.build()
        for q in (-4.0, 4.0, 12.0, 24.0, 36.0):
            for x in (-4.6, 4.6):
                K.rbox("ac_c_lb", (x, q, CEIL - 0.08), (4.4, 1.5, 0.36), white, bevel=0.1)
                K.rbox("ac_c_lp", (x, q, CEIL - 0.24), (3.8, 1.0, 0.26), K.glow("#fff8e8", 1.0 if yr == 16 else 1.4), bevel=0.08)
    # ---------------- 책상
    for x in (2.0, -2.0):
        K.desk_set(x, 3.2, 1.5, w=2.9)
    k = yr
    for cy in (-1.9, -5.3):
        for x in (6.0, 2.0, -2.0, -6.0):
            K.desk_set(x, cy + 1.7, cy)
            if k % 3 == 0:
                K.rbox("ac_c_db", (x + 0.3, cy + 1.75, 2.72), (1.2, 0.9, 0.26), bk[k % 5], bevel=0.05, yaw=rng.uniform(-12, 12))
            k += 1
    # ---------------- 창 밖: 봄꽃 나무
    S.plane("ac_c_ground", -200.0, -260.0, 200.0, YB - 0.8, -3.0, K.M("ac_c_grass", "#a5cf7c", 0.95, spec=0.05))
    S.plane("ac_c_ground2", -200.0, YB - 0.8, -X - 0.8, 60.0, -3.0, K.M("ac_c_grass", "#a5cf7c", 0.95, spec=0.05))
    T = K.SB("ac_c_out")
    bark = K.M("ac_c_bark", "#8a6448", 0.9)
    pink = [K.M("ac_c_bl%d" % i, q, 0.9, spec=0.05) for i, q in enumerate(("#f8b8cc", "#fbcbd8", "#f3a6c0"))]
    yel = [K.M("ac_c_by%d" % i, q, 0.9, spec=0.05) for i, q in enumerate(("#f9d968", "#fbe48c", "#f3cb52"))]
    grn = [K.M("ac_c_bg%d" % i, q, 0.9, spec=0.05) for i, q in enumerate(("#8cca74", "#a0d688", "#7cbe68"))]
    for k, (x, q, s) in enumerate(((-9.0, -34.0, 1.3), (-19.0, -30.0, 1.2), (-3.0, -46.0, 1.4), (-27.0, -14.0, 1.3), (-25.0, 0.0, 1.2), (-28.0, 13.0, 1.35), (-26.0, 27.0, 1.2))):
        K.blossom_tree(T, x, q, -3.0, s, (pink, yel, grn)[k % 3], bark, rng)
    T.build(shadows=False)
    # ---------------- 빛
    q = "#f4f2f4" if yr == 16 else "#fff2dc"
    e = 0.82 if yr == 16 else 1.0
    a = K.area((0.5, 0.5, CEIL - 0.9), q, 700.0 * e, size=8.0)
    a.data.use_shadow = True
    for y in (13.0, 33.0):
        K.area((0.0, y, CEIL - 0.9), q, 600.0 * e, size=9.0)
    K.front_fill("#fff6ec", 1.1 * e)
    S.sun(0.6, 14.0, 180.0, q, 20.0, False).data.specular_factor = 0.0

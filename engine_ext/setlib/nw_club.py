# -*- coding: utf-8 -*-
"""nw_club: 25편 학교 신문실 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 큰 복사기: 가운데 (0,-3), 폭 4.4, y -4.4..-1.6, 높이 3.4. 종이 입구 가운데 (0,-1.55,2.1) 폭 2.6, +y 로 나옴.
  받침대 윗면 z 1.62, y -1.5..-0.2 (전단이 쌓이는 자리 (0,-0.85,1.62)).
- 뒤 벽 y=-7.5: 커다란 게시판 (x -6.6..6.6, z 4.2..8.9), 사진·종이·붉은 실.
- 책상: 화면 왼쪽 (6.4,-2.6), 화면 오른쪽 (-6.4,-2.6) 폭 2.6(x) 길이 5(y), 윗면 z 2.6. 가운데 [-4.6..4.6, 0..12] 비움.
- 창: 화면 오른쪽 벽 x=-9. 앞 벽 y=13 (카메라가 밖이면 숨음). 천장 10.4.
룩: nw_club_day.
"""
import math
import random

import nw_kitb as K
import sets as S

X, YB, YF, YE, CEIL = 9.0, -7.5, 13.0, 45.0, 10.4
WIN = [(-3.6, 5.2), (3.6, 5.2), (10.8, 3.4)]


def pin_board():
    y = YB
    K.rbox("nw_cb_bf", (0.0, y + 0.1, 6.55), (13.8, 0.44, 5.1), K.M("nw_cb_wood", "#9c6a3c", 0.55), bevel=0.12)
    K.rbox("nw_cb_bi", (0.0, y + 0.22, 6.55), (13.1, 0.34, 4.4), K.M("nw_cb_cork", "#dba868", 0.95, spec=0.05), bevel=0.05)
    f = y + 0.39                                                                 # 코르크 앞면
    pics = ((5.2, 7.5, 1.9, 1.4, ("#a8d4f0", "#7fb58a", "#f8c868")), (2.5, 5.7, 1.8, 1.4, ("#f8cf6a", "#c87850", "#fbf3dc")),
            (0.0, 7.4, 2.3, 1.7, ("#b8c4e8", "#6c78b0", "#fbf3dc")), (-2.7, 5.6, 1.8, 1.4, ("#f4c4b4", "#6cb488", "#fbf3dc")), (-5.2, 7.5, 1.9, 1.4, ("#cfe8f6", "#e2b04a", "#e2675a")))
    G = K.SB("nw_cb_pin")
    red = K.M("nw_cb_red", "#d8433c", 0.6)
    for (x, z, w, h, c) in pics:
        K.rbox("nw_cb_ph", (x, f + 0.02, z), (w, 0.12, h), K.M("nw_cb_white", "#fbf8f0", 0.8), bevel=0.02)
        K.rbox("nw_cb_p1", (x, f + 0.08, z), (w - 0.3, 0.12, h - 0.3), K.M("nw_pc_" + c[0][1:], c[0], 0.85), bevel=0.01)
        K.rbox("nw_cb_p2", (x, f + 0.13, z - h * 0.2), (w - 0.44, 0.12, h * 0.3), K.M("nw_pc_" + c[1][1:], c[1], 0.85), bevel=0.01)
        K.rbox("nw_cb_p3", (x + w * 0.16, f + 0.13, z + h * 0.16), (h * 0.24, 0.12, h * 0.24), K.M("nw_pc_" + c[2][1:], c[2], 0.85), bevel=0.02)
        K.ball(G, (x, f + 0.3, z + h / 2 - 0.05), 0.15, 0.15, 0.15, red, 16, 10)
    for a, b in zip(pics, pics[1:]):                                              # 사진을 잇는 굵은 붉은 실
        K.capsule(G, (a[0], f + 0.3, a[1] + a[3] / 2 - 0.05), (b[0], f + 0.3, b[1] + b[3] / 2 - 0.05), 0.055, red, 12)
    G.build()
    ink, gray = K.M("nw_ink", "#4a4a52", 0.9), K.M("nw_gray", "#a39d90", 0.9)
    for (x, z, w, h, i) in ((5.35, 5.45, 1.5, 1.7, 0), (2.6, 7.75, 1.5, 1.5, 3), (0.0, 5.3, 1.7, 1.5, 0), (-2.6, 7.7, 1.5, 1.5, 3), (-5.35, 5.45, 1.5, 1.7, 0)):
        K.rbox("nw_cb_np", (x, f + 0.02, z), (w, 0.12, h), K.paper(i), bevel=0.02)
        K.rbox("nw_cb_n1", (x, f + 0.08, z + h * 0.3), (w * 0.8, 0.1, h * 0.15), ink, bevel=0.01)
        for k in range(3):
            K.rbox("nw_cb_n2", (x, f + 0.08, z + h * (0.06 - k * 0.17)), (w * 0.76, 0.1, h * 0.09), gray, bevel=0.01)


def copier():
    """큰 복사기 (창작 디자인, 상표 없음)."""
    body, dark, mint = K.M("nw_cp_body", "#e6e8ea", 0.45, spec=0.4), K.M("nw_cp_dark", "#3f4856", 0.5), K.M("nw_cp_mint", "#5fb0a8", 0.5)
    y = -3.0
    K.rbox("nw_cp_base", (0.0, y, 0.72), (4.4, 2.8, 1.16), body, bevel=0.12)
    K.rbox("nw_cp_foot", (0.0, y, 0.12), (4.0, 2.4, 0.3), dark, bevel=0.06)
    for s in (-1, 1):                                                              # 입구 양옆 기둥
        K.rbox("nw_cp_col", (s * 1.76, y, 1.95), (0.88, 2.76, 1.6), body, bevel=0.1)
    K.rbox("nw_cp_in", (0.0, y - 0.3, 1.95), (2.9, 1.9, 1.56), dark, bevel=0.04)                 # 어두운 속 (앞면 y -2.35)
    K.rbox("nw_cp_roll", (0.0, y + 1.0, 2.46), (2.9, 0.5, 0.34), dark, bevel=0.1)
    K.rbox("nw_cp_mid", (0.0, y, 2.86), (4.5, 2.9, 0.44), mint, bevel=0.1)
    K.rbox("nw_cp_lid", (0.16, y - 0.1, 3.22), (3.9, 2.5, 0.36), body, bevel=0.12)
    K.rbox("nw_cp_pan", (-1.35, y + 1.36, 2.86), (1.3, 0.36, 0.28), dark, bevel=0.07)
    G = K.SB("nw_cp_btn")
    for k, c in enumerate(("#6fdc8c", "#f8c84a", "#f0705a")):
        K.ball(G, (-1.0 - k * 0.36, y + 1.55, 2.86), 0.12, 0.07, 0.1, K.glow(c, 1.3), 16, 10)
    G.build()
    for z in (0.5, 0.98):                                                          # 종이 서랍
        K.rbox("nw_cp_dr", (0.0, y + 1.42, z), (3.7, 0.16, 0.38), K.M("nw_cp_dr", "#cfd4da", 0.5), bevel=0.05)
        K.rbox("nw_cp_hd", (0.0, y + 1.52, z), (0.9, 0.16, 0.14), dark, bevel=0.05)
    K.rbox("nw_cp_tray", (0.0, -0.95, 1.5), (3.0, 1.6, 0.24), mint, bevel=0.07)      # 받침대 윗면 1.62
    for s in (-1, 1):
        K.rbox("nw_cp_trs", (s * 1.5, -0.95, 1.66), (0.2, 1.66, 0.42), mint, bevel=0.06)


def desk(s, rng):
    wood, leg = K.M("nw_cl_desk", "#c98f55", 0.5), K.M("nw_cl_leg", "#6a7684", 0.45, spec=0.4)
    x, y = s * 6.7, -2.6
    K.rbox("nw_cl_dt", (x, y, 2.47), (2.6, 5.2, 0.26), wood, bevel=0.08)
    for dy in (-2.2, 2.2):
        K.rbox("nw_cl_dl", (x, y + dy, 1.2), (2.2, 0.26, 2.4), leg, bevel=0.06)
    B = K.Batch("nw_cl_np")
    if s > 0:
        K.bundle(B, x + 0.1, y - 1.5, 2.6, 1.9, 1.4, 0.6, 0, 4.0)
        K.bundle(B, x + 0.1, y - 1.5, 3.2, 1.9, 1.4, 0.55, 3, -6.0, strap=None, marks=True)
        K.bundle(B, x - 0.2, y + 0.9, 2.6, 1.6, 1.2, 0.12, 3, 12.0, strap=None, marks=True)
    else:
        K.bundle(B, x - 0.1, y - 1.6, 2.6, 1.9, 1.4, 0.5, 1, -5.0)
        K.bundle(B, x + 0.1, y + 1.2, 2.6, 1.7, 1.25, 0.14, 0, -10.0, strap=None, marks=True)
    K.bev(B.build(), 0.03)
    G = K.SB("nw_cl_cup")
    red = K.M("nw_cl_cup%d" % (s > 0), "#e2675a" if s > 0 else "#5a96d2", 0.5)
    cx, cy = x - s * 0.75, y - 0.2
    K.cyl(G, (cx, cy, 2.56), (0, 0, 1), 0.27, 0.62, red, sides=26)
    for k, c in enumerate(("#f0b84a", "#6cb488", "#8b6fd0")):
        a = k * 2.1 + 0.4
        K.capsule(G, (cx + 0.1 * math.cos(a), cy + 0.1 * math.sin(a), 2.9), (cx + 0.24 * math.cos(a), cy + 0.24 * math.sin(a), 3.7), 0.07, K.M("nw_bk" + c[1:], c, 0.6), 12)
    K.smooth(G.build())


def build(rng, lk):
    rng = random.Random(2503)
    wall = K.M("nw_cl_wall", "#f8e6c4", 0.9, spec=0.15)
    low = K.M("nw_cl_low", "#c87c58", 0.7, spec=0.2)
    white = K.M("nw_cl_white", "#fbf9f3", 0.5)
    wood = K.M("nw_cl_wood", "#9c6a3c", 0.55)
    F = K.Batch("nw_cl_floor")
    F.box((0.0, (YE + YB - 0.6) / 2, -0.5), (2 * X + 1.0, YE - YB + 0.6, 1.0), K.planks("nw_cl_floor", ("#b98a5e", "#b08054", "#c29468"), 1.8, 0.5))
    F.build()
    with K.cut((0.0, YB + 0.3, 0.0), (0.0, 1.0, 0.0)):
        B = K.Batch("nw_cl_back")
        K.wall_open(B, "x", YB, 1, -X - 0.5, X + 0.5, CEIL, [], wall)
        B.box((0.0, YB + 0.02, 1.2), (2 * X - 0.1, 0.2, 2.6), low)
        B.build()
        pin_board()
        for s in (-1, 1):                                                          # 게시판 아래 낮은 책장 (신문 묶음)
            K.rbox("nw_cl_shb", (s * 5.4, YB + 0.7, 1.55), (5.6, 1.2, 3.1), wood, bevel=0.07)
            K.rbox("nw_cl_shd", (s * 5.4, YB + 0.86, 1.6), (5.1, 1.0, 2.5), K.M("nw_cl_shd", "#6c4526", 0.7), bevel=0.04)
            K.rbox("nw_cl_shm", (s * 5.4, YB + 0.95, 1.62), (5.2, 1.0, 0.16), wood, bevel=0.03)
            B = K.Batch("nw_cl_shn")
            for r, z in enumerate((0.42, 1.76)):
                for k in range(3):
                    B.box((s * 5.4 + (k - 1) * 1.65, YB + 1.06, z + 0.42 + 0.06 * ((k + r) % 2)), (1.35, 0.92 + 0.06 * (k % 2), 0.72 + 0.1 * ((k + r) % 2)), K.paper(k + r))
            K.bev(B.build(), 0.03)
    # ---------------- 창 벽 (-x)
    with K.cut((-X + 0.3, 0.0, 0.0), (1.0, 0.0, 0.0)):
        B = K.Batch("nw_cl_right")
        K.wall_open(B, "y", -X, 1, YB, YE, CEIL, [(y, w, 3.3, 9.0) for y, w in WIN], wall)
        B.box((-X + 0.02, (YB + YE) / 2, 1.2), (0.2, YE - YB - 0.1, 2.6), low)
        for y, w in WIN:
            K.window_frame(B, -X - 0.1, y, 3.3, w - 0.06, 5.7, white, axis="y", t=0.3, depth=0.62)
            B.box((-X + 0.2, y, 3.08), (0.84, w + 0.7, 0.24), white)
        B.build()
    # ---------------- 문 벽 (+x)
    with K.cut((X - 0.3, 0.0, 0.0), (-1.0, 0.0, 0.0)):
        B = K.Batch("nw_cl_left")
        K.wall_open(B, "y", X, -1, YB, YE, CEIL, [], wall)
        B.box((X - 0.02, (YB + YE) / 2, 1.2), (0.2, YE - YB - 0.1, 2.6), low)
        B.build()
        K.rbox("nw_cl_df", (X - 0.02, 5.4, 3.7), (0.44, 4.2, 7.6), white, bevel=0.08)
        K.rbox("nw_cl_d", (X - 0.16, 5.4, 3.5), (0.3, 3.5, 6.9), wood, bevel=0.07)
        K.rbox("nw_cl_dg", (X - 0.28, 5.4, 5.2), (0.2, 2.1, 2.2), K.M("nw_glass", "#a8cfe4", 0.3), bevel=0.05)
        K.frame_pic(X, -2.8, 6.4, 3.6, 2.6, ("#a8d4f0", "#7fb58a", "#f8c868"), axis="y", n=-1)
    # ---------------- 앞 벽 (반대 샷)
    with K.cut((0.0, YF - 0.3, 0.0), (0.0, -1.0, 0.0)):
        B = K.Batch("nw_cl_front")
        K.wall_open(B, "x", YF, -1, -X - 0.1, X + 0.1, CEIL + 0.05, [], wall)
        B.box((0.0, YF - 0.02, 1.2), (2 * X - 0.5, 0.2, 2.6), low)
        B.build()
        for k, c in enumerate((("#cfe8f6", "#7fb58a", "#f8c868"), ("#f8cf6a", "#c87850", "#fbf3dc"), ("#f4c4b4", "#6cb488", "#fbf3dc"))):
            K.frame_pic(-5.2 + k * 5.2, YF, 6.4, 3.6, 2.7, c, n=-1)
    # ---------------- 천장 + 등
    with K.cut((0.0, 0.0, CEIL + 0.22), (0.0, 0.0, -1.0)):
        B = K.Batch("nw_cl_ceil")
        B.box((0.0, (YE + YB - 0.5) / 2, CEIL + 0.25), (2 * X + 1.0, YE - YB + 0.5, 0.5), K.ceil_mat("nw_cl_ceil", "#fbf5e8", 0.24))
        B.build()
        for y in (-2.0, 7.0, 16.0, 25.0, 34.0):
            for x in (-4.4, 4.4):
                K.rbox("nw_cl_lb", (x, y, CEIL - 0.08), (1.6, 4.6, 0.36), white, bevel=0.1)
                K.rbox("nw_cl_lp", (x, y, CEIL - 0.24), (1.1, 4.0, 0.26), K.glow("#fff6e0", 1.5), bevel=0.08)
    copier()
    for s in (-1, 1):
        desk(s, rng)
    B = K.Batch("nw_cl_fl")                                                         # 바닥 신문 묶음
    K.bundle(B, 7.3, 1.7, 0.0, 2.2, 1.6, 0.62, 1, 6.0)
    K.bundle(B, 7.35, 1.7, 0.62, 2.1, 1.55, 0.6, 0, -5.0)
    K.bundle(B, 7.3, 1.75, 1.22, 2.1, 1.55, 0.56, 3, 7.0, strap=None, marks=True)
    K.bundle(B, -7.4, 1.6, 0.0, 2.1, 1.6, 0.6, 0, -8.0)
    K.bev(B.build(), 0.03)
    G = K.SB("nw_cl_plant")
    K.pot_plant(G, -7.6, 4.4, 0.95, rng, pot="#5fa8c8")
    G.build()
    # ---------------- 창 밖
    K.out_trees("nw_cl_out", [(-25.0 - (i % 3) * 4, -20 + i * 7.5, 1.5 + (i % 2), 4.4 + (i % 3) * 0.6) for i in range(8)])
    S.plane("nw_cl_ground", -160.0, -120.0, -9.6, 120.0, -3.0, K.M("nw_grass", "#9ccc86", 0.95))
    # ---------------- 빛
    K.area((1.0, 2.0, CEIL - 0.9), "#fff0d8", 700.0, size=8.0).data.use_shadow = True
    for y in (18.0, 33.0):
        K.area((0.0, y, CEIL - 0.9), "#fff0d8", 600.0, size=9.0)
    K.front_fill("#fff4e6", 1.1)

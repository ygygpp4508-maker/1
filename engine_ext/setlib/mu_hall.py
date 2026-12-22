# -*- coding: utf-8 -*-
"""mu_hall: 24편 고등학교 복도 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 복도는 x 로 길게 -34..34. 뒤 벽 안쪽 면 y=-7, 앞 벽 y=8 (카메라가 밖이면 숨음). 천장 10.4. 바닥·천장은 y=45 까지 뻗음.
- 화면 왼쪽: 파란 사물함 줄 x 0..12, 한 칸 폭 1.5, 높이 5.3, 문 앞면 y=-6.2. 열린 사물함 소품은 (3,-5.6) (칸 경계 1.5..4.5 와 맞음).
- 화면 오른쪽: 큰 창 가운데 x=-4.3 폭 5.6 z 2.9..9.1 (햇살이 바닥에 비스듬히), 옆으로 창이 더 이어짐.
- 빈 무대 [-14..14, -5..7.5] (카메라가 앞이면 y 40 까지).
룩: mu_hall_day.
"""
import math
import random

import mu_kitc as K
import sets as S

YB, YF, YE, CEIL, XE = -7.0, 8.0, 45.0, 10.4, 34.0
WIN = [(-4.3, 5.6), (-11.7, 5.6), (-19.1, 5.6), (-26.5, 5.6)]


def build(rng, lk):
    rng = random.Random(2403)
    wall = K.M("mu_hl_wall", "#f4ead6", 0.9, spec=0.15)
    low = K.M("mu_hl_low", "#bcd8d2", 0.8, spec=0.2)
    white = K.M("mu_hl_white", "#fbf9f3", 0.5)
    wood = K.M("mu_hl_wood", "#c8955c", 0.55)
    steel = K.M("mu_hl_steel", "#d8dee4", 0.35, spec=0.6)
    blue = [K.M("mu_hl_lk%d" % i, c, 0.45, spec=0.4) for i, c in enumerate(("#3f7fd0", "#4a8cdc"))]
    bdark, vent = K.M("mu_hl_lkd", "#274f8c", 0.6), K.M("mu_hl_vent", "#2f62a8", 0.55)
    F = K.Batch("mu_hl_floor")
    F.box((0.0, (YE - 7.6) / 2, -0.5), (2 * XE + 1, YE + 7.6, 1.0), K.tile_mat("mu_hl_floor", "#efe4cc", "#e6d8bc", "#d6c5a4", 3.0, "xy", 0.12, (0.0, -7.0), 0.42))
    F.build()
    # ---------------- 뒤 벽
    with K.cut((0.0, YB + 0.3, 0.0), (0.0, 1.0, 0.0)):
        B = K.Batch("mu_hl_back")
        K.wall_open(B, "x", YB, 1, -XE, XE, CEIL, [(x, w, 2.9, 9.1) for x, w in WIN], wall)
        B.box((-17.1, YB + 0.02, 1.2), (33.7, 0.2, 2.56), low)                                      # 허리 아래 옅은 민트 벽
        B.box((23.1, YB + 0.02, 1.2), (21.6, 0.2, 2.56), low)
        for x, w in WIN:
            K.window_frame(B, x, YB - 0.1, 2.9, w - 0.06, 6.2, white, axis="x", t=0.3, depth=0.62)
            B.box((x, YB + 0.2, 2.68), (w + 0.9, 0.84, 0.24), white)
        B.build()
        # 사물함: 몸통 하나 + 문짝들
        K.rbox("mu_hl_lkb", (6.0, -6.7, 2.62), (12.2, 0.84, 5.3), bdark, bevel=0.06)
        K.rbox("mu_hl_lkt", (6.0, -6.62, 5.36), (12.5, 1.1, 0.26), K.M("mu_hl_lkt", "#356fbe", 0.5), bevel=0.08)
        for i in range(8):
            x = 0.75 + i * 1.5
            K.rbox("mu_hl_dr", (x, -6.29, 2.72), (1.34, 0.18, 4.72), blue[i % 2], bevel=0.06)
            for z in (4.5, 4.12):
                K.rbox("mu_hl_vt", (x, -6.2, z), (0.8, 0.12, 0.18), vent, bevel=0.045)
            K.rbox("mu_hl_hd", (x + 0.44, -6.13, 2.75), (0.18, 0.2, 0.66), steel, bevel=0.07)
        # 게시판 (색종이만), 시계
        K.rbox("mu_hl_nb", (3.2, -6.94, 7.75), (5.6, 0.3, 2.9), wood, bevel=0.08)
        K.rbox("mu_hl_nbi", (3.2, -6.84, 7.75), (5.1, 0.22, 2.4), K.M("mu_hl_cork", "#8fc0a4", 0.9), bevel=0.04)
        for k, (dx, dz, w, h, c) in enumerate(((-1.7, 0.25, 1.1, 1.4, "#fbf3dc"), (-0.35, -0.2, 1.1, 1.3, "#f8cf6a"), (0.95, 0.3, 1.0, 1.2, "#f4a08c"), (2.0, -0.25, 0.7, 1.3, "#a8d4f0"))):
            K.rbox("mu_hl_pp", (3.2 + dx, -6.71, 7.75 + dz), (w, 0.1, h), K.M("mu_hl_pp%d" % k, c, 0.85), bevel=0.02)
        G = K.Batch("mu_hl_clock")
        K.cyl(G, (8.4, -7.1, 7.9), (0, 1, 0), 0.95, 0.4, K.M("mu_hl_ckr", "#3a5a80", 0.4), sides=40)
        K.cyl(G, (8.4, -7.0, 7.9), (0, 1, 0), 0.78, 0.36, white, sides=40)
        hand = K.M("mu_hl_hand", "#2a3444", 0.5)
        G.box((8.4, -6.58, 8.15), (0.11, 0.08, 0.6), hand)
        G.box((8.2, -6.5, 7.9), (0.5, 0.08, 0.11), hand)
        K.smooth(G.build())
        # 교실 문 (왼쪽 멀리)
        K.rbox("mu_hl_dor", (15.6, -6.95, 3.7), (5.2, 0.36, 7.6), white, bevel=0.08)
        for s in (-1, 1):
            K.rbox("mu_hl_dorl", (15.6 + s * 1.2, -6.82, 3.55), (2.24, 0.24, 6.9), wood, bevel=0.06)
            K.rbox("mu_hl_dorg", (15.6 + s * 1.2, -6.72, 5.2), (1.4, 0.2, 2.2), K.M("mu_hl_glass", "#a8cfe4", 0.3), bevel=0.05)
    # 창 밑 긴 의자 + 화분
    K.rbox("mu_hl_bench", (-4.3, -6.0, 1.32), (4.6, 1.3, 0.28), wood, bevel=0.1)
    for x in (-6.0, -2.6):
        K.rbox("mu_hl_benchl", (x, -6.0, 0.58), (0.36, 1.0, 1.24), white, bevel=0.08)
    G = K.SB("mu_hl_plant")
    K.pot_plant(G, -8.2, -5.9, 0.95, rng, pot="#e88a5e")
    G.build()
    # ---------------- 앞 벽 (반대 샷): 교실 문과 창
    with K.cut((0.0, YF - 0.3, 0.0), (0.0, -1.0, 0.0)):
        B = K.Batch("mu_hl_front")
        K.wall_open(B, "x", YF, -1, -XE, XE, CEIL + 0.05, [], wall)
        B.box((0.0, YF - 0.02, 1.2), (2 * XE - 0.6, 0.2, 2.56), low)
        B.build()
        for x0 in (-14.0, 4.0):
            K.rbox("mu_hl_dor", (x0, YF - 0.05, 3.7), (5.2, 0.4, 7.6), white, bevel=0.08)
            for s in (-1, 1):
                K.rbox("mu_hl_dorl", (x0 + s * 1.2, YF - 0.2, 3.55), (2.24, 0.24, 6.9), wood, bevel=0.06)
                K.rbox("mu_hl_dorg", (x0 + s * 1.2, YF - 0.3, 5.2), (1.4, 0.2, 2.2), K.M("mu_hl_glass", "#a8cfe4", 0.3), bevel=0.05)
            K.rbox("mu_hl_inw", (x0 - 7.0, YF - 0.05, 6.2), (6.2, 0.4, 3.0), white, bevel=0.08)
            K.rbox("mu_hl_inwg", (x0 - 7.0, YF - 0.18, 6.2), (5.5, 0.26, 2.3), K.M("mu_hl_glass", "#a8cfe4", 0.3), bevel=0.05)
    # ---------------- 양 끝 벽, 천장 + 등
    B = K.Batch("mu_hl_ends")
    for s in (-1, 1):
        B.box((s * (XE + 0.2), (YE - 7.6) / 2, CEIL / 2), (0.8, YE + 7.4, CEIL + 0.6), wall)
    B.build()
    for s in (-1, 1):                                                                              # 복도 끝 밝은 창
        K.rbox("mu_hl_ew", (s * (XE - 0.2), 0.5, 5.4), (0.4, 7.4, 6.4), white, bevel=0.1)
        for y in (-1.25, 2.25):
            K.rbox("mu_hl_ewg", (s * (XE - 0.36), y, 5.4), (0.3, 3.1, 5.6), K.glow("#cfeaf8", 1.1), bevel=0.06)
        K.area((s * 26.0, 0.5, 6.0), "#fff6e8", 520.0, size=6.0, rot=(math.radians(90), 0.0, math.radians(-90 * s)))
    with K.cut((0.0, 0.0, CEIL + 0.22), (0.0, 0.0, -1.0)):
        B = K.Batch("mu_hl_ceil")
        B.box((0.0, (YE - 7.5) / 2, CEIL + 0.25), (2 * XE + 1, YE + 7.5, 0.5), K.ceil_mat("mu_hl_ceil", "#fbf7ee", 0.26))
        B.build()
        for y in (0.5, 15.0, 29.0):
            for x in ((-16.5, -5.5, 5.5, 16.5) if y > 20 else (-22.0, -11.0, 0.0, 11.0, 22.0)):
                K.rbox("mu_hl_lb", (x, y, CEIL - 0.08), (6.2, 1.5, 0.36), white, bevel=0.1)
                K.rbox("mu_hl_lp", (x, y, CEIL - 0.24), (5.6, 1.0, 0.26), K.glow("#fff6e0", 1.5), bevel=0.08)
    K.out_trees("mu_hl_out", [(-30 + i * 7.5, -26.0 - (i % 3) * 5, 0.5 + (i % 2) * 1.2, 4.4 + (i % 3) * 0.6) for i in range(8)])
    S.plane("mu_hl_ground", -120.0, -160.0, 120.0, -7.6, -3.0, K.M("mu_hl_grass", "#9ccc86", 0.95))
    # ---------------- 빛
    k = K.area((0.0, 2.0, CEIL - 0.9), "#fff2de", 760.0, size=9.0)
    k.data.use_shadow = True
    for y in (18.0, 33.0):
        K.area((0.0, y, CEIL - 0.9), "#fff2de", 640.0, size=9.0)
    for x in (-20.0, 20.0):
        K.area((x, 1.0, CEIL - 0.9), "#fff2de", 520.0, size=8.0)
    K.front_fill("#fff6ec", 1.15)

# -*- coding: utf-8 -*-
"""gp_corr: 26편 밤 학교 복도 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 복도는 y 로 길게: 폭 14 (x -7..7), 무대 y -40..24, 평평. +y 쪽은 y 46 까지 더 이어져 카메라 뒤도 닫힘. 천장 10.4.
- 화면 오른쪽(-x): 큰 창 줄. 달빛 네모가 바닥에 비스듬히 떨어짐.
- 화면 왼쪽(+x): 나무 신발장(깊이 1.4, x 5.6 까지)과 교실 문이 번갈아.
- 복도 끝 y=-40: 큰 아치 창과 달.
룩: gp_corr_night.
"""
import math
import random

import gp_kitb as G
import sets as S

X, YB, YE, CEIL = 7.0, -40.0, 46.0, 10.4
WY = [-35.0 + 8.0 * i for i in range(10)]                              # 창 가운데 y (폭 5.4)


def shoe_rack(y, rng):
    """신발장: 5칸 x 4줄, 칸이 크고 판이 두꺼움. 몇 칸엔 둥근 실내화."""
    wood, dark = G.M("gp_sr_wood", "#c98f58", 0.6), G.M("gp_sr_dark", "#7a5a48", 0.85)
    W, H, D, n, k = 7.0, 5.2, 1.4, 5, 4
    x1 = X - 0.05
    xc = x1 - D / 2
    B = G.Batch("gp_sr")
    B.box((x1 - 0.12, y, H / 2), (0.24, W - 0.2, H - 0.2), dark)
    for i in range(k + 1):
        z = 0.14 + (H - 0.28) * i / k
        B.box((xc, y, z), (D, W, 0.2), wood)
    cw = (W - 0.2) / n
    for i in range(n + 1):
        for j in range(k):
            zz0, zz1 = 0.14 + (H - 0.28) * j / k + 0.1, 0.14 + (H - 0.28) * (j + 1) / k - 0.1
            B.box((xc + 0.04, y - (W - 0.2) / 2 + cw * i, (zz0 + zz1) / 2), (D - 0.1, 0.2, zz1 - zz0), wood)
    G.bev(B.build(), 0.04)
    G.rbox("gp_srt", (xc - 0.05, y, H + 0.16), (D + 0.2, W + 0.3, 0.32), G.M("gp_sr_top", "#dba66c", 0.5), bevel=0.1)
    P = G.SB("gp_shoe")
    cols = [G.M("gp_shoe%d" % i, c, 0.6) for i, c in enumerate(("#f4f1ea", "#e8776a", "#5fa8d8", "#f2c95a"))]
    for i in range(n):
        for j in range(k):
            if rng.random() < 0.6:
                m = cols[rng.choice((0, 0, 0, 1, 2, 3))]
                z = 0.24 + (H - 0.28) * j / k
                yc = y - (W - 0.2) / 2 + cw * (i + 0.5)
                for s in (-0.27, 0.27):
                    G.ball(P, (xc - 0.05, yc + s, z + 0.17), 0.46, 0.21, 0.2, m, 18, 10)
                    G.ball(P, (xc + 0.2, yc + s, z + 0.26), 0.24, 0.2, 0.26, m, 16, 9)
    P.build()


def door(y, s):
    """교실 미닫이 문 (두 짝, 둥근 창). s: 벽 쪽 부호."""
    white, wood = G.M("gp_cr_frame", "#dfe4ee", 0.5), G.M("gp_cr_door", "#b98455", 0.55)
    x = s * X
    G.rbox("gp_dorf", (x - s * 0.02, y, 3.8), (0.5, 6.0, 7.8), white, bevel=0.1)
    for q in (-1, 1):
        G.rbox("gp_dorl", (x - s * 0.22, y + q * 1.38, 3.62), (0.32, 2.6, 7.1), wood, bevel=0.08)
        G.rbox("gp_dorg", (x - s * 0.36, y + q * 1.38, 5.3), (0.24, 1.5, 2.0), G.M("gp_cr_glass", "#3e5c9c", 0.25, spec=0.6), bevel=0.08)
        G.rbox("gp_dorh", (x - s * 0.44, y + q * 0.42, 3.5), (0.22, 0.24, 0.9), G.M("gp_cr_hd", "#c8ccd6", 0.35, spec=0.6), bevel=0.08)


def build(rng, lk):
    rng = random.Random(2601)
    wall, low = G.M("gp_cr_wall", "#bcc6e0", 0.9, spec=0.12), G.M("gp_cr_low", "#7f9cc0", 0.8, spec=0.15)
    white, wood = G.M("gp_cr_frame", "#dfe4ee", 0.5), G.M("gp_cr_beam", "#b8c0d6", 0.85)
    F = G.Batch("gp_cr_floor")
    F.box((0.0, (YE + YB) / 2, -0.5), (2 * X + 1.0, YE - YB + 1.0, 1.0), G.planks("gp_cr_floor", ("#a98c78", "#b39680", "#a08470"), 1.75, 0.85, axis="x", seam="#8a7264"))
    F.build()
    # ---------------- 창 쪽 벽 (-x)
    with G.cut((-X + 0.3, 0.0, 0.0), (1.0, 0.0, 0.0)):
        B = G.Batch("gp_cr_right")
        G.wall_open(B, "y", -X, 1, YB - 0.4, YE, CEIL + 0.1, [(y, 5.4, 2.9, 9.0) for y in WY], wall)
        B.box((-X + 0.03, (YB + YE) / 2, 1.2), (0.2, YE - YB - 0.4, 2.5), low)
        for y in WY:
            G.window_frame(B, -X - 0.12, y, 2.9, 5.34, 6.1, white, axis="y", t=0.34, depth=0.62)
            B.box((-X + 0.2, y, 2.68), (0.84, 6.2, 0.26), white)
        B.build()
        for y in WY[:-1]:                                                   # 창 사이 납작 기둥
            G.rbox("gp_cr_pil", (-X + 0.12, y + 4.0, CEIL / 2 + 1.3), (0.5, 0.9, CEIL - 2.4), wood, bevel=0.1)
    # ---------------- 신발장·교실 쪽 벽 (+x)
    with G.cut((X - 0.3, 0.0, 0.0), (-1.0, 0.0, 0.0)):
        B = G.Batch("gp_cr_left")
        G.wall_open(B, "y", X, -1, YB - 0.4, YE, CEIL + 0.1, [], wall)
        B.box((X - 0.03, (YB + YE) / 2, 1.2), (0.2, YE - YB - 0.4, 2.5), low)
        B.build()
        for i in range(5):
            y = -31.0 + i * 17.0
            shoe_rack(y, rng)
            door(y + 8.5, 1)
            G.rbox("gp_cr_bd", (X - 0.08, y, 7.6), (0.34, 5.4, 2.6), G.M("gp_cr_bdf", "#a87a52", 0.6), bevel=0.08)          # 게시판 (색종이만)
            G.rbox("gp_cr_bdi", (X - 0.2, y, 7.6), (0.26, 4.9, 2.1), G.M("gp_cr_cork", "#6f9c9a", 0.9), bevel=0.05)
            for k, (dy, dz, w, h) in enumerate(((-1.55, 0.1, 1.1, 1.3), (-0.1, -0.1, 1.2, 1.1), (1.45, 0.12, 1.1, 1.35))):
                G.rbox("gp_cr_pp", (X - 0.34, y + dy, 7.6 + dz), (0.12, w, h), G.M("gp_cr_pp%d" % ((k + i) % 4), ("#f4ecd6", "#f0c264", "#e89a8c", "#9cc8ec")[(k + i) % 4], 0.85), bevel=0.03)
    # ---------------- 복도 끝 (y=-40): 아치 창
    B = G.Batch("gp_cr_end")
    G.arch_wall(B, "x", YB, 1, -X - 0.3, X + 0.3, CEIL + 0.1, [(0.0, 6.4, 2.6, 5.8)], wall, thick=0.8, trim=white)
    B.box((0.0, YB - 0.3, 5.8), (0.36, 0.3, 6.3), white)
    B.box((0.0, YB - 0.34, 5.8), (6.3, 0.3, 0.36), white)
    B.build()
    B = G.Batch("gp_cr_front")
    B.box((0.0, YE + 0.2, CEIL / 2), (2 * X + 1.0, 0.6, CEIL + 0.6), wall)
    B.build()
    door_y = G.Batch("gp_cr_fdoor")
    door_y.box((0.0, YE - 0.16, 3.7), (6.0, 0.4, 7.6), white)
    for q in (-1, 1):
        door_y.box((q * 1.38, YE - 0.4, 3.6), (2.5, 0.3, 7.0), G.M("gp_cr_door", "#b98455", 0.55))
    door_y.build()
    # ---------------- 천장 + 들보 + 꺼진 등
    with G.cut((0.0, 0.0, CEIL - 0.1), (0.0, 0.0, -1.0)):
        B = G.Batch("gp_cr_ceil")
        B.box((0.0, (YE + YB) / 2, CEIL + 0.3), (2 * X + 1.0, YE - YB + 1.0, 0.6), G.M("gp_cr_ceil", "#8a97c0", 0.95))
        B.build()
        for y in WY[:-1]:
            G.rbox("gp_cr_bm", (0.0, y + 4.0, CEIL - 0.24), (2 * X + 0.2, 0.8, 0.6), wood, bevel=0.1)
        for y in WY:
            G.rbox("gp_cr_lb", (0.0, y, CEIL - 0.14), (1.5, 4.6, 0.36), white, bevel=0.1)
            G.rbox("gp_cr_lp", (0.0, y, CEIL - 0.3), (1.0, 4.0, 0.26), G.M("gp_cr_loff", "#c4d0ea", 0.4), bevel=0.08)
    # ---------------- 창밖: 달, 나무, 땅
    G.moon(4.5, -330.0, 25.0, 9.5)
    T = G.SB("gp_cr_tree")
    ms = [G.M("gp_ntree%d" % i, c, 0.95, spec=0.05) for i, c in enumerate(("#345a86", "#3c6690", "#2e5080"))]
    for i in range(13):
        x, y, r = -24.0 - (i % 3) * 6, -52.0 + i * 9.0, 4.2 + (i % 4) * 0.5
        G.ball(T, (x, y, 0.4 + (i % 2)), r, r, r * 0.95, ms[i % 3], 24, 13)
        G.ball(T, (x + 1.0, y + r * 0.75, -0.6), r * 0.72, r * 0.72, r * 0.66, ms[i % 3], 20, 11)
    for i in range(7):
        r = 5.0 + (i % 3)
        G.ball(T, (-27.0 + i * 9.0, -78.0 - (i % 2) * 8, 0.0), r, r, r * 0.95, ms[i % 3], 24, 13)
    T.build(shadows=False)
    S.plane("gp_cr_ground", -600.0, -600.0, -X - 0.6, 600.0, -3.0, G.M("gp_cr_grass", "#33567e", 0.95))
    S.plane("gp_cr_ground2", -X - 0.6, -600.0, 600.0, YB - 1.2, -3.0, G.M("gp_cr_grass", "#33567e", 0.95))
    # ---------------- 빛: 달빛(해) + 인물용 부드러운 빛
    for y in (-30.0, -14.0, 2.0, 18.0, 34.0):
        G.area((1.0, y, CEIL - 0.9), "#b4caff", 250.0, size=8.0)
    G.area((0.0, YB + 3.0, 6.0), "#a8c4ff", 240.0, size=6.0, rot=(math.radians(80), 0.0, 0.0))
    G.front_fill("#ccd8ff", 0.55)
    G.light((X - 1.2, -22.5, 8.8), "#6cf0b4", 130.0, 0.6)                       # 비상등 초록 기운
    G.rbox("gp_cr_exit", (X - 0.2, -22.5, 8.75), (0.4, 1.7, 0.75), G.glow("#7cf2bc", 1.5), bevel=0.1)

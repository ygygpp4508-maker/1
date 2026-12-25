# -*- coding: utf-8 -*-
"""rs_hall: 35편 로봇 학교 복도 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 복도는 x 방향으로 길게 뻗음: x -12..27, 뒤 벽 y=-4, 앞 벽 y=9 (카메라가 밖이면 숨음), 천장 9.8.
- 화장실 문: 뒤 벽 x=-3.2 (화면 오른쪽), 폭 3.2 높이 6.8, 문에 사람 그림 둘 (글자 없음). +nosign 이면 그림을 뺌.
  소품 rs_wc 자리: 문 오른쪽 벽 (-6.0,-3.8, 가운데 z 5.4) 비어 있음.
- 줄 서는 바닥: 문 앞 (-3.2,-1.6) 에서 화면 왼쪽으로 x 25 까지, y 0.4 민트 띠 (재질 안의 색, 폭 1.6). 비어 있음.
- 뒤 벽 화면 왼쪽으로 둥근 창 x 2.4, 사물함 x 5.4..11.4, 둥근 창 14.6, 교실 문 19, 사물함 22..26.
룩: rs_hall_day (+nosign)
"""
import math

import rs_kitc as K
import sets as S

M = K.M
XA, XB, YB, YF, YE, CEIL = -12.0, 27.0, -4.0, 9.0, 45.0, 9.8


def build(rng, lk):
    wall, low = M("rs_h_wall", "#cfd0f0", 0.92, spec=0.05), M("rs_h_low", "#8a90d6", 0.85, spec=0.08)
    trim, yel = M("rs_h_trim", "#f6f4fc", 0.6, spec=0.2), M("rs_h_yel", "#ffd268", 0.75, spec=0.12)
    cx, wx = (XA + XB) / 2, XB - XA
    F = K.Batch("rs_h_floor")
    F.box((cx, (YE + YB - 0.8) / 2, -0.5), (wx + 1.6, YE - YB + 0.8, 1.0),
          K.band_floor("rs_h_floor", ("#c2bfe6", "#b9b6e0"), 2.6, [("y", 0.4, 1.05, "#fff4dc"), ("y", 0.4, 0.8, "#7fd6c8")], rough=0.6))
    F.build()
    wins = [(2.4, 5.7, 1.75), (14.6, 5.7, 1.75)]
    with K.cut((0.0, YB + 0.3, 0.0), (0.0, 1.0, 0.0)):
        B = K.Batch("rs_h_back")
        K.round_wall(B, YB, wins, XA - 0.8, XB + 0.8, CEIL + 0.2, wall)
        B.build()
        for a, b in ((XA + 0.1, -5.3), (-1.1, 5.3), (11.5, 16.9), (21.1, 21.9), (26.2, XB - 0.1)):   # 허리 판 (문과 사물함 자리는 비움)
            K.rbox("rs_h_lowb", ((a + b) / 2, YB + 0.05, 1.25), (b - a, 0.3, 2.7), low, bevel=0.08)
            K.rbox("rs_h_lowt", ((a + b) / 2, YB + 0.1, 2.72), (b - a + 0.08, 0.5, 0.26), yel, bevel=0.09)
        B = K.SB("rs_h_win")
        for x, z, r in wins:
            K.window_ring(B, x, YB + 0.05, z, r, trim)
        B.build()
        door(-3.2, "#5fcdb8", trim, None if lk.get("nosign") else "wc")
        door(19.0, "#ffa95c", trim, "star")
        lockers(5.45, 4)
        lockers(22.0, 3, w=1.36)
        lockers(-11.6, 3)
    K.city(YB, base=-16.0)
    G = K.SB("rs_h_pot")
    K.K.pot_plant(G, -0.35, YB + 1.05, 0.9, rng, pot="#ff9a5c")
    G.build()
    # ---------------- 양 끝 벽
    for s, x in ((-1, XA), (1, XB)):
        with K.cut((x - s * 0.3, 0.0, 0.0), (-s * 1.0, 0.0, 0.0)):
            B = K.Batch("rs_h_end")
            B.box((x + s * 0.4, (YB + YE) / 2, CEIL / 2), (0.8, YE - YB + 1.6, CEIL + 0.4), wall)
            B.build()
            K.rbox("rs_h_endl", (x - s * 0.05, (YF + YB) / 2, 1.25), (0.3, YF - YB - 0.4, 2.7), low, bevel=0.08)
            K.rbox("rs_h_endt", (x - s * 0.1, (YF + YB) / 2, 2.72), (0.5, YF - YB - 0.3, 0.26), yel, bevel=0.09)
            G = K.SB("rs_h_endd")
            y = 2.5
            K.cyl(G, (x + s * 0.05, y, 5.9), (-s, 0, 0), 2.1, 0.32, M("rs_h_navy", "#5a5eb4", 0.8, spec=0.1), sides=64)
            K.torus(G, (x - s * 0.26, y, 5.9), 2.1, 0.2, K.neon("#ffc85a"), "x", 64, 14)
            K.plate(G, K.star_pts(y, 5.9, 1.25), x - s * 0.22, x - s * 0.46, M("rs_h_ic", "#fff3d0", 0.8, spec=0.1), axis="x", b=0.05)
            G.build(shadows=False)
    # ---------------- 앞 벽 (반대 샷)
    with K.cut((0.0, YF - 0.6, 0.0), (0.0, -1.0, 0.0)):
        B = K.Batch("rs_h_front")
        B.box((cx, YF + 0.4, CEIL / 2), (wx + 0.1, 0.8, CEIL + 0.3), wall)
        B.build()
        K.rbox("rs_h_fl", (cx, YF - 0.05, 1.25), (wx - 0.5, 0.3, 2.7), low, bevel=0.08)
        K.rbox("rs_h_ft", (cx, YF - 0.1, 2.72), (wx - 0.4, 0.5, 0.26), yel, bevel=0.09)
        G = K.SB("rs_h_fp")
        for j, x in enumerate((-7.0, 0.0, 7.0, 14.0, 21.0)):
            p = K.rpath(x, 5.9, 4.6, 3.6, 0.9, 10)
            K.plate(G, p, YF + 0.05, YF - 0.24, M("rs_h_navy", "#5a5eb4", 0.8, spec=0.1))
            K.tube_loop(G, [(u, YF - 0.3, v) for u, v in p], 0.15, K.neon(("#6fe3d4", "#ffc85a", "#a78bff")[j % 3]))
            ic = (K.gear_pts(x, 5.9, 1.1), K.heart_pts(x, 5.85, 1.15), K.star_pts(x, 5.9, 1.15))[j % 3]
            K.plate(G, ic, YF - 0.2, YF - 0.42, M("rs_h_ic", "#fff3d0", 0.8, spec=0.1), b=0.05)
        G.build(shadows=False)
    # ---------------- 천장
    with K.cut((0.0, 0.0, CEIL + 0.22), (0.0, 0.0, -1.0)):
        B = K.Batch("rs_h_ceil")
        B.box((cx, (YE + YB - 0.8) / 2, CEIL + 0.45), (wx + 1.6, YE - YB + 0.8, 0.9), K.ceil_mat("rs_h_ceil", "#eeeafa", 0.2))
        B.build()
        L = K.SB("rs_h_lamp")
        for x in (-8.0, 0.0, 8.0, 16.0, 24.0):
            for y in (2.5, 14.0, 26.0, 38.0):
                K.lathe(L, x, y, [(0.05, CEIL + 0.1), (1.7, CEIL + 0.1), (1.75, CEIL - 0.22), (1.6, CEIL - 0.34), (0.05, CEIL - 0.34)], M("rs_h_lt", "#8a90d6", 0.7, spec=0.12), 52)
                K.lathe(L, x, y, [(0.05, CEIL - 0.24), (1.34, CEIL - 0.24), (1.3, CEIL - 0.42), (1.08, CEIL - 0.5), (0.05, CEIL - 0.54)], K.glow("#fff4d8", 1.0), 48)
        L.build(shadows=False)
        for x in (-4.0, 4.0, 12.0, 20.0):
            K.rbox("rs_h_beam", (x, (YE + YB) / 2, CEIL - 0.15), (0.9, YE - YB + 0.4, 0.6), M("rs_h_beam", "#a9aee4", 0.75, spec=0.1), bevel=0.16, seg=4)
    # ---------------- 빛
    k = K.area((0.6, 4.6, CEIL - 1.2), "#fff4e6", 320.0, size=5.0)
    k.data.specular_factor = 0.2
    for x, y, e in ((-8.0, 3.0, 130.0), (9.0, 3.0, 190.0), (17.0, 3.0, 190.0), (24.0, 3.0, 150.0), (0.0, 18.0, 260.0), (0.0, 32.0, 280.0), (0.0, -1.0, 70.0)):
        a = K.area((x, y, CEIL - 1.2), "#fff4e6", e, size=5.0)
        a.data.use_shadow, a.data.specular_factor = False, 0.1
    K.front_fill("#fff4ea", 0.7).data.specular_factor = 0.1
    S.sun(0.4, 14.0, 180.0, "#fff0e0", 20.0, False).data.specular_factor = 0.0
    S.sun(0.35, 20.0, 90.0, "#fff0e0", 20.0, False).data.specular_factor = 0.0


def door(x, col, trim, icon):
    """둥근 어깨의 미닫이 문 (뒤 벽)."""
    K.rbox("rs_h_dr", (x, YB + 0.12, 3.35), (3.2, 0.4, 6.7), M("rs_h_d" + col[1:], col, 0.75, spec=0.12), bevel=0.16, seg=4)
    B = K.SB("rs_h_drt")
    K.tube_loop(B, K.arch(x, YB + 0.28, 3.72, 7.05, 0.8), 0.24, trim, 18, closed=False)
    K.capsule(B, (x + 1.15, YB + 0.55, 2.5), (x + 1.15, YB + 0.55, 3.7), 0.13, trim, 18)
    y = YB + 0.3
    if icon == "wc":                                                     # 사람 그림 둘 (바지, 치마)
        K.plate(B, K.rpath(x - 0.1, 4.95, 2.1, 1.9, 0.4), y - 0.06, y + 0.14, trim, b=0.05)
        for s, c in ((1, "#5a78d8"), (-1, "#f0769c")):
            m, u = M("rs_h_wc" + c[1:], c, 0.8, spec=0.08), x - 0.1 + s * 0.48
            K.ball(B, (u, y + 0.17, 5.5), 0.2, 0.09, 0.2, m, 28, 16)
            if s > 0:
                K.plate(B, K.rpath(u, 4.98, 0.56, 0.62, 0.16), y + 0.1, y + 0.24, m, b=0.04)
                for q in (-1, 1):
                    K.capsule(B, (u + q * 0.13, y + 0.16, 4.66), (u + q * 0.13, y + 0.16, 4.34), 0.1, m, 16)
            else:
                K.plate(B, [(u - 0.12, 5.26), (u - 0.38, 4.56), (u + 0.38, 4.56), (u + 0.12, 5.26)], y + 0.1, y + 0.24, m, b=0.04)
                for q in (-1, 1):
                    K.capsule(B, (u + q * 0.13, y + 0.16, 4.56), (u + q * 0.13, y + 0.16, 4.34), 0.1, m, 16)
    elif icon:
        K.cyl(B, (x, y - 0.06, 4.9), (0, 1, 0), 0.95, 0.2, M("rs_h_glass", "#e4f4fb", 0.5, spec=0.2), sides=48)
        K.plate(B, K.star_pts(x, 4.9, 0.6), y + 0.1, y + 0.26, M("rs_h_yel", "#ffd268", 0.75, spec=0.12), b=0.04)
    B.build()


def lockers(x0, n, w=1.5):
    """둥글둥글한 사물함: 문마다 큼직한 동그라미 손잡이."""
    cs = [M("rs_h_lk%d" % i, c, 0.7, spec=0.14) for i, c in enumerate(("#67c3d0", "#9d8fe2", "#ffc46a"))]
    B = K.SB("rs_h_lkh")
    K.rbox("rs_h_lkb", (x0 + n * w / 2, YB + 0.55, 2.7), (n * w + 0.24, 1.3, 5.4), M("rs_h_navy", "#5a5eb4", 0.8, spec=0.1), bevel=0.16, seg=4)
    for k in range(n):
        x = x0 + (k + 0.5) * w
        for j in range(2):
            K.rbox("rs_h_lkd", (x, YB + 1.22, 1.46 + 2.55 * j), (w - 0.14, 0.26, 2.4), cs[(k + j) % 3], bevel=0.11, seg=4)
            K.ball(B, (x + 0.38, YB + 1.42, 1.5 + 2.55 * j), 0.15, 0.13, 0.15, M("rs_h_trim", "#f6f4fc", 0.6, spec=0.2), 24, 14)
    B.build()

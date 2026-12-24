# -*- coding: utf-8 -*-
"""gp_gym: 26편 강당 졸업식 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 나무 바닥 x -16..16, y -8..45, 천장 16. 빈 앞 공간 [-12..12, -7..20] (앞으로 y 40 까지).
- 낮은 무대: y -8..-18, 윗면 z 1.6, 무대 위 빈 자리 [-8..8, -14.5..-9.6]. 오르는 디딤단 x 0, 폭 6, y -7.95..-7.1, 높이 0.8.
- 뒤 y=-17 와인색 커튼, 위에 글씨 없는 현수막 (0,-15.6,12.9) 폭 13, 종이 꽃줄, 무대 앞 큰 풍선 아치 (폭 20, 꼭대기 약 9.6).
- 옆벽 x=±16 높은 창 (햇살). 벽 앞에 접이의자 줄. 앞 벽 y=26 (카메라가 밖이면 숨음).
룩: gp_gym_day.
"""
import math
import random

import gp_kitc as K
import sets as S

X, YB, YF, YE, CEIL = 16.0, -18.0, 26.0, 45.0, 16.0
WIN = [(-3.0, 5.0), (6.0, 5.0), (15.0, 5.0)]


def build(rng, lk):
    rng = random.Random(2607)
    wall = K.M("gp_gm_wall", "#f6ead2", 0.9, spec=0.15)
    low = K.M("gp_gm_low", "#d2a878", 0.65, spec=0.2)
    white = K.M("gp_gm_white", "#fdf9f0", 0.5)
    wood, wood2 = K.M("gp_gm_wood", "#b87f4c", 0.55), K.M("gp_gm_wood2", "#cc9560", 0.55)
    wine, wine2 = K.M("gp_gm_wine", "#9c3048", 0.95, spec=0.08), K.M("gp_gm_wine2", "#842640", 0.95, spec=0.08)
    gold = K.M("gp_gm_gold", "#eabc54", 0.4, spec=0.5)
    F = K.Batch("gp_gm_floor")
    F.box((0.0, (YE - 8.4) / 2, -0.5), (2 * X + 1.0, YE + 8.4, 1.0),
          K.rug_floor("gp_gm_floor", ("#dcae76", "#d4a46a", "#e3b984"), 2.2, (0.0, 6.0), ((6.0, "#fbf2dc"), (5.65, "#e0b47c")), rough=0.42))
    F.build()
    # ---------------- 무대
    K.rbox("gp_gm_stg", (0.0, -13.2, 0.65), (2 * X + 0.4, 10.4, 1.3), wood, bevel=0.05)
    B = K.Batch("gp_gm_stgt")
    B.box((0.0, -13.15, 1.4), (2 * X + 0.5, 10.7, 0.4), K.planks("gp_gm_stgf", ("#c78e58", "#be8450", "#cf9a66"), 1.9, 0.5))
    K.bev(B.build(), 0.07)
    K.rbox("gp_gm_stp", (0.0, -7.6, 0.4), (6.0, 1.0, 0.82), wood2, bevel=0.08)
    # ---------------- 뒤 벽, 커튼, 현수막
    with K.cut((0.0, YB + 0.3, 0.0), (0.0, 1.0, 0.0)):
        B = K.Batch("gp_gm_back")
        K.wall_open(B, "x", YB, 1, -X - 0.5, X + 0.5, CEIL, [], wall)
        B.build()
        G = K.SB("gp_gm_cur")
        K.curtain(G, "x", -17.0, -15.6, 15.6, 1.4, 14.6, wine, 0.5)
        K.curtain(G, "x", -15.9, -15.4, -10.6, 1.4, 14.6, wine2, 0.5)
        K.curtain(G, "x", -15.9, 10.6, 15.4, 1.4, 14.6, wine2, 0.5)
        G.build()
        K.rbox("gp_gm_val", (0.0, -15.9, 15.2), (2 * X - 0.2, 1.9, 1.7), wine2, bevel=0.2)
        K.rbox("gp_gm_valg", (0.0, -14.94, 14.52), (2 * X - 0.4, 0.3, 0.3), gold, bevel=0.1)
        K.rbox("gp_gm_bn", (0.0, -15.0, 12.7), (13.4, 0.3, 2.6), gold, bevel=0.1)
        K.rbox("gp_gm_bni", (0.0, -14.86, 12.7), (12.8, 0.24, 2.05), K.M("gp_gm_banner", "#fdf3dc", 0.8), bevel=0.06)
        G = K.SB("gp_gm_bnf")
        cols = [K.M("gp_gm_fl%d" % i, c, 0.85, spec=0.1) for i, c in enumerate(("#f4a6b4", "#fbd27a", "#f7f1e4", "#d8687c", "#a9cfe8"))]
        mid, mid2 = K.M("gp_gm_flm", "#f0b43c", 0.7), K.M("gp_gm_flm2", "#fdf0c8", 0.7)
        for k, x in enumerate((-5.4, -3.2, 3.2, 5.4)):
            K.flower(G, (x, -14.62, 12.7), 0.62, cols[(0, 3, 3, 0)[k]], mid)
        G.build()
        B = K.Batch("gp_gm_bns")
        for x, r in ((-1.45, 0.5), (0.0, 0.78), (1.45, 0.5)):
            K.star(B, (x, -14.7, 12.68), r, gold, inner=0.5, face=(x, 100.0, 12.68))
        B.build(shadows=False)
        # 종이 꽃줄: 세 번 늘어짐
        G = K.SB("gp_gm_gar")
        cord = K.M("gp_gm_cord", "#8cb87c", 0.8)
        for j in range(3):
            xa = -9.9 + j * 6.6
            P = [(xa + 6.6 * t, 11.0 - 1.5 * 4 * t * (1 - t)) for t in [q / 10 for q in range(11)]]
            for a, b in zip(P, P[1:]):
                K.capsule(G, (a[0], -14.9, a[1]), (b[0], -14.9, b[1]), 0.09, cord, 12)
            for q in range(1 if j else 0, 11, 1):
                if q % 2 == 0:
                    K.flower(G, (P[q][0], -14.68, P[q][1]), 0.5, cols[(q // 2 + j) % 5], mid2 if (q // 2 + j) % 5 == 1 else mid)
        G.build()
    # ---------------- 풍선 아치 (무대 앞 모서리 위)
    G = K.SB("gp_gm_bal")
    bc = [K.M("gp_gm_bl%d" % i, c, 0.28, spec=0.5) for i, c in enumerate(("#b8405a", "#fbe9cc", "#f2b84e", "#f4a2b2", "#fdf8f0"))]
    n = 27
    for i in range(n):
        t = math.pi * i / (n - 1)
        x, z = 9.9 * math.copysign(abs(math.cos(t)) ** 0.8, math.cos(t)), 2.2 + 6.6 * abs(math.sin(t)) ** 0.8
        for q in range(2):
            r = (0.86, 0.7)[q] * rng.uniform(0.92, 1.08)
            a = i * 2.4 + q * math.pi
            K.ball(G, (x + 0.36 * math.cos(a), -8.9 + 0.42 * math.sin(a), z + 0.36 * math.sin(a + 0.8)), r, r, r * 1.08, bc[(i * 2 + q * 3) % 5], 28, 16)
    for s in (-1, 1):                                                                              # 양쪽 바닥 풍선 더미
        for (dx, dy, dz, r, c) in ((0.0, 0.0, 0.85, 0.95, 0), (1.5, 0.3, 0.75, 0.85, 2), (0.8, 0.9, 0.62, 0.7, 3), (0.8, -0.1, 1.95, 0.8, 4)):
            K.ball(G, (s * (12.6 + dx), -6.6 + dy, dz), r, r, r * 1.05, bc[c], 28, 16)
    G.build()
    # ---------------- 단상 (무대 왼쪽)
    K.rbox("gp_gm_pd", (6.6, -12.4, 2.9), (2.4, 1.3, 2.7), wood, bevel=0.12)
    K.rbox("gp_gm_pdt", (6.6, -12.35, 4.32), (2.8, 1.7, 0.28), wood2, bevel=0.1)
    K.rbox("gp_gm_pdp", (6.6, -11.72, 2.95), (1.7, 0.2, 1.8), wood2, bevel=0.07)
    G = K.SB("gp_gm_vase")
    vx, vy = -6.6, -12.4                                                                           # 무대 오른쪽 큰 꽃병
    K.loft(G, [K.oval(vx, vy, z, r, r, 32) for r, z in ((0.6, 1.55), (0.85, 2.2), (0.8, 2.9), (0.5, 3.5), (0.66, 3.8), (0.5, 3.8), (0.4, 3.5))], white)
    for k, (dx, dz, r) in enumerate(((0.0, 1.5, 0.72), (-0.95, 1.0, 0.62), (0.95, 1.05, 0.62), (-0.5, 0.45, 0.55), (0.55, 0.45, 0.55), (0.0, 0.75, 0.6))):
        K.capsule(G, (vx, vy, 3.6), (vx + dx, vy - 0.05, 3.9 + dz), 0.09, cord, 12)
        K.flower(G, (vx + dx, vy + 0.25 + 0.12 * (k % 3), 4.0 + dz), r, cols[k % 5], mid2 if k % 5 == 1 else mid)
    G.build()
    # ---------------- 옆벽 + 높은 창 + 의자 줄
    for s in (-1, 1):
        with K.cut((s * (X - 0.3), 0.0, 0.0), (-s * 1.0, 0.0, 0.0)):
            B = K.Batch("gp_gm_side")
            K.wall_open(B, "y", s * X, -s, YB, YE, CEIL, [(y, w, 6.6, 12.8) for y, w in WIN], wall)
            B.box((s * (X - 0.02), (YE - 7.8) / 2, 2.0), (0.2, YE + 7.8, 4.2), low)
            B.box((s * (X - 0.08), (YE - 7.8) / 2, 4.1), (0.32, YE + 7.7, 0.3), wood)
            for y, w in WIN:
                K.window_frame(B, s * (X + 0.1), y, 6.6, w - 0.06, 6.2, white, axis="y", t=0.32, depth=0.62)
                B.box((s * (X - 0.2), y, 6.38), (0.84, w + 0.9, 0.24), white)
            B.build()
            G = K.SB("gp_gm_wc")
            for y in (-6.6, 1.5, 10.5, 18.6):
                K.curtain(G, "y", s * (X - 0.5), y - 0.6, y + 0.6, 5.6, 13.4, wine, 0.3)
            G.build()
        seat = K.M("gp_gm_seat", "#5c86b4", 0.6)
        steel = K.M("gp_gm_steel", "#8d98a6", 0.4, spec=0.5)
        L = K.Batch("gp_gm_chl")
        for k in range(8):
            y = -4.0 + k * 2.3
            cx = s * 14.0
            K.rbox("gp_gm_chs", (cx, y, 1.42), (1.4, 1.5, 0.2), seat, bevel=0.07)
            K.rbox("gp_gm_chb", (cx + s * 0.74, y, 2.65), (0.24, 1.5, 1.0), seat, bevel=0.09)
            for q in (-1, 1):
                L.box((cx - s * 0.5, y + q * 0.56, 0.68), (0.16, 0.16, 1.4), steel)
                L.box((cx + s * 0.76, y + q * 0.56, 1.35), (0.15, 0.15, 2.7), steel)
        K.bev(L.build(), 0.035)
    # ---------------- 앞 벽 (반대 샷): 큰 문
    with K.cut((0.0, YF - 0.3, 0.0), (0.0, -1.0, 0.0)):
        B = K.Batch("gp_gm_front")
        K.wall_open(B, "x", YF, -1, -X - 0.1, X + 0.1, CEIL + 0.05, [], wall)
        B.box((0.0, YF - 0.02, 2.0), (2 * X - 0.5, 0.2, 4.2), low)
        B.build()
        K.rbox("gp_gm_drf", (0.0, YF - 0.05, 4.3), (8.0, 0.46, 8.8), white, bevel=0.1)
        for s in (-1, 1):
            K.rbox("gp_gm_dr", (s * 1.82, YF - 0.24, 4.05), (3.5, 0.3, 8.0), wood, bevel=0.08)
            K.rbox("gp_gm_drg", (s * 1.82, YF - 0.37, 5.7), (2.2, 0.2, 2.8), K.M("gp_gm_glass", "#a8cfe4", 0.3), bevel=0.06)
            K.rbox("gp_gm_drh", (s * 0.46, YF - 0.46, 3.7), (0.2, 0.24, 1.3), gold, bevel=0.08)
        G = K.SB("gp_gm_gar2")
        for j in range(4):
            xa = -13.2 + j * 6.6
            P = [(xa + 6.6 * t, 12.4 - 1.5 * 4 * t * (1 - t)) for t in [q / 10 for q in range(11)]]
            for a, b in zip(P, P[1:]):
                K.capsule(G, (a[0], YF - 0.2, a[1]), (b[0], YF - 0.2, b[1]), 0.09, cord, 12)
            for q in range(2 if j else 0, 11, 2):
                K.ball(G, (P[q][0], YF - 0.45, P[q][1]), 0.5, 0.3, 0.5, cols[(q // 2 + j) % 5], 20, 11)
        G.build()
    # ---------------- 천장: 굵은 나무 보 + 둥근 등
    with K.cut((0.0, 0.0, CEIL + 0.22), (0.0, 0.0, -1.0)):
        B = K.Batch("gp_gm_ceil")
        B.box((0.0, (YE + YB - 0.5) / 2, CEIL + 0.25), (2 * X + 1.0, YE - YB + 0.5, 0.5), K.ceil_mat("gp_gm_ceil", "#fbf4e6", 0.24))
        B.build()
        for y in (-9.0, 0.0, 9.0, 18.0, 27.0, 36.0):
            K.rbox("gp_gm_beam", (0.0, y, CEIL - 0.35), (2 * X + 0.4, 0.9, 1.0), wood2, bevel=0.1)
        G = K.SB("gp_gm_lamp")
        for y in (-4.5, 4.5, 13.5, 22.5, 31.5):
            for x in (-7.5, 7.5):
                K.loft(G, [K.oval(x, y, z, r, r, 40) for r, z in ((1.4, CEIL + 0.1), (1.4, CEIL - 0.3), (1.25, CEIL - 0.4))], white)
                K.loft(G, [K.oval(x, y, z, r, r, 40) for r, z in ((1.12, CEIL - 0.2), (1.12, CEIL - 0.48), (0.8, CEIL - 0.6), (0.2, CEIL - 0.64))], K.glow("#fff4dc", 1.5))
        G.build()
    # ---------------- 창 밖 하늘 아래 땅 (높은 창이라 하늘만 보임)
    S.plane("gp_gm_ground", -200.0, -200.0, -16.8, 200.0, -2.0, K.M("gp_gm_grass", "#9ccc86", 0.95))
    # ---------------- 빛
    k = K.area((1.0, 2.0, CEIL - 1.4), "#fff2de", 640.0, size=11.0)
    k.data.use_shadow = True
    k.data.specular_factor = 0.4
    K.area((0.0, -8.0, 14.0), "#ffeed8", 900.0, size=9.0)
    for y in (18.0, 33.0):
        K.area((0.0, y, CEIL - 1.4), "#fff2de", 560.0, size=11.0).data.specular_factor = 0.15     # 앞쪽 바닥이 하얗게 타지 않게
    K.front_fill("#fff6ec", 1.1)
    S.sun(0.7, 14.0, 180.0, "#fff2de", 20.0, False).data.specular_factor = 0.0

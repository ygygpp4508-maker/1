# -*- coding: utf-8 -*-
"""mg_cafe: 32편 학교 급식실 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 방 [-13..13, -8.9..20], 천장 11. 바닥은 큰 크림·노랑 타일. 앞 벽 y=20 은 카메라가 밖이면 숨음 (바닥·옆벽·천장은 y 46 까지).
- 배식대: 가운데 (0, -7.6), 폭 17 깊이 1.9, 윗면 z 2.4. 솥 둘은 x ±5.4 (김). 가운데 빈 반찬 접시 (0, -7.35, 윗면 z 2.56): 닭다리 소품 자리.
- 배식대 뒤 주방 y -14 까지: 아주머니 서는 자리 (0, -9.9), (±2.6, -9.9).
- 긴 식탁: x ±9.9, 가운데 y -0.4 / 6.4 / 13.2 (길이 6), 윗면 2.6. SEATS 는 mg_installe.py.
- 무대 [-7..7, -5..16] 비움. 룩: mg_cafe_day.
"""
import random

import mg_kite as E
import sets as S

K, M = E.K, E.M
KK = K.K
X, YW, YK, YF, YE, CEIL = 13.0, -8.9, -14.5, 20.0, 46.0, 11.0
FACE = -X - 0.0


def build(rng, lk):
    rng = random.Random(3205)
    wall, moss, white = M("mg_e_wall", E.CREAM, 0.9, spec=0.1), M("mg_e_moss", E.MOSS, 0.6), M("mg_e_trim", "#fffaf0", 0.5)
    steel, steel2 = M("mg_e_steel", "#c3ccd2", 0.32, spec=0.5), M("mg_e_steel2", "#98a6b0", 0.35, spec=0.5)
    F = K.Batch("mg_c_floor")
    F.box((0.0, (YE + YK - 0.6) / 2, -0.5), (2 * X + 1.6, YE - YK + 1.4, 1.0), KK.tile_mat("mg_c_tile", "#f0e1c4", "#f2cb6a", "#e2c78c", tile=3.25, axes="xy", gw=0.16, rough=0.62))
    F.build()
    wt = KK.tile_mat("mg_c_tile_y", "#f8d880", "#f4cd6a", "#fbeac0", tile=1.6, axes="yz", gw=0.14, rough=0.4)
    wx = KK.tile_mat("mg_c_tile_x", "#f8d880", "#f4cd6a", "#fbeac0", tile=1.6, axes="xz", gw=0.14, rough=0.4)
    # ---------------- 뒤: 주방 (배식 창 너머)
    with K.cut((0.0, YW + 0.3, 0.0), (0.0, 1.0, 0.0)):
        B = K.Batch("mg_c_kback")
        K.wall_open(B, "x", YK, 1, -X - 0.5, X + 0.5, CEIL, [(0.0, 6.4, 4.6, 7.9)], wx)
        for s in (-1, 1):
            B.box((s * 9.9, (YK + YW - 0.5) / 2, CEIL / 2), (0.5, YW - YK - 0.5, CEIL - 0.04), wall)
        K.window_frame(B, 0.0, YK - 0.1, 4.6, 6.34, 3.3, white, axis="x", t=0.3, depth=0.62)
        B.build()
        B = K.Batch("mg_c_kit")                                                                             # 조리대와 선반
        B.box((0.0, YK + 0.95, 1.2), (19.0, 1.7, 2.4), steel2)
        B.box((0.0, YK + 0.98, 2.5), (19.2, 1.9, 0.24), steel)
        for s in (-1, 1):
            for z in (5.0, 6.9):
                B.box((s * 6.6, YK + 0.62, z), (5.0, 1.2, 0.2), E.wood())
                for d in (-1.9, 1.9):
                    B.box((s * 6.6 + d, YK + 0.32, z - 0.32), (0.22, 0.6, 0.5), E.wood("mg_e_wood_d", E.WOOD_D))
        KK.bev(B.build(), 0.05)
        G = K.SB("mg_c_kitr")
        cols = ("#e8663c", "#f6c445", "#5f9bc4", "#8cb868", "#fffaf0")
        for s in (-1, 1):
            for j, z in enumerate((5.1, 7.0)):
                for i in range(4):
                    x, c = s * 6.6 - 1.75 + i * 1.16, cols[(i + 2 * j + (s > 0)) % 5]
                    m = M("mg_c_jar" + c[1:], c, 0.5)
                    if (i + j) % 2:
                        for q in range(3):                                                                  # 포갠 그릇
                            E.bowl(G, x, YK + 0.66, z + 0.2 * q, 0.42, m)
                    else:                                                                                   # 둥근 통
                        K.loft(G, [K.oval(x, YK + 0.66, z + h, r, r, 28) for r, h in ((0.34, 0.0), (0.4, 0.06), (0.4, 0.86), (0.34, 0.92))], m)
                        K.loft(G, [K.oval(x, YK + 0.66, z + h, r, r, 28) for r, h in ((0.3, 0.88), (0.44, 0.92), (0.44, 1.04), (0.2, 1.1), (0.1, 1.24))], E.wood("mg_e_wood_d", E.WOOD_D))
        for x, r, h, c in ((-5.8, 0.9, 1.3, steel), (-3.4, 0.7, 0.9, M("mg_c_jare8663c", "#e8663c", 0.5)), (5.2, 0.95, 1.4, steel)):
            E.pot(G, x, YK + 1.0, 2.62, r, h, c, steel2, M("mg_c_stew", "#e6a14e", 0.45))
        G.build()
        # 배식 창 벽
        B = K.Batch("mg_c_back")
        K.wall_open(B, "x", YW, 1, -X - 0.5, X + 0.5, CEIL, [(0.0, 17.4, 0.0, 7.6)], wall)
        B.build()
        B = K.Batch("mg_c_back2")
        for s in (-1, 1):
            B.box((s * 10.87, YW + 0.02, 1.6), (4.1, 0.24, 3.3), wx)
            B.box((s * 10.87, YW + 0.07, 3.32), (4.12, 0.42, 0.26), moss)
            B.box((s * 8.72, YW - 0.12, 3.9), (0.4, 1.0, 7.9), moss)
        B.box((0.0, YW - 0.1, 7.72), (17.9, 1.1, 0.44), moss)
        KK.bev(B.build(), 0.05)
        aw = K.SB("mg_c_awn")                                                                               # 둥근 천 차양: 굵은 두 색 조각
        for i in range(11):
            m = moss if i % 2 else M("mg_e_trim", "#fffaf0", 0.5)
            x = -7.75 + i * 1.55
            K.loft(aw, [[(x + a * 0.775, YW + 0.3 + y, z) for a, y, z in ((-1, d, zz), (1, d, zz), (1, d - 0.02, zz - 0.18), (-1, d - 0.02, zz - 0.18))] for d, zz in ((0.0, 9.1), (0.9, 8.86), (1.7, 8.36))], m)
            K.capsule(aw, (x - 0.42, YW + 2.0, 8.26), (x + 0.42, YW + 2.0, 8.26), 0.33, m, 22)
        aw.build()
    # ---------------- 배식대
    y0 = -7.6
    K.rbox("mg_c_ct", (0.0, y0, 1.1), (16.6, 1.6, 2.1), M("mg_c_front", "#fbf1dc", 0.55), bevel=0.1)
    K.rbox("mg_c_ctt", (0.0, y0, 2.28), (17.0, 1.9, 0.24), steel, bevel=0.08)
    K.rbox("mg_c_ctk", (0.0, y0 + 0.06, 0.16), (16.7, 1.72, 0.34), M("mg_e_moss_d", E.MOSS_D, 0.55), bevel=0.05)
    for i in range(6):
        K.rbox("mg_c_ctp", (-6.75 + 2.7 * i, y0 + 0.8, 1.24), (2.2, 0.2, 1.36), M("mg_c_pan%d" % (i % 2), ("#f4cd6a", "#8fb79a")[i % 2], 0.55), bevel=0.08)
    B = K.Batch("mg_c_rail")                                                                                 # 식판 미는 턱
    B.box((0.0, y0 + 1.28, 2.0), (16.4, 0.74, 0.14), steel2)
    for i in range(6):
        B.box((-7.2 + 2.88 * i, y0 + 1.1, 1.8), (0.24, 0.8, 0.3), steel2)
    KK.bev(B.build(), 0.04)
    G = K.SB("mg_c_food")
    stew = M("mg_c_stew", "#e6a14e", 0.45)
    for s in (-1, 1):
        E.pot(G, s * 5.4, y0 - 0.05, 2.4, 0.92, 1.25, steel, moss, stew if s > 0 else M("mg_c_green", "#9cc070", 0.45))
        K.capsule(G, (s * 5.4 - 0.2, y0, 3.3), (s * 5.4 + 0.62, y0 - 0.1, 4.55), 0.07, steel2, 14)           # 국자
    G.build()
    for s in (-1, 1):
        E.steam(s * 5.4, y0 - 0.05, 3.7, 0.34, n=5, h=2.3)
    for x, w, kind in ((0.0, 2.5, None), (2.85, 2.1, "veg"), (-2.85, 2.1, "egg")):                            # 큰 네모 반찬 접시
        K.rbox("mg_c_dish", (x, y0 + 0.2, 2.48), (w, 1.3, 0.16), white, bevel=0.06)
        for sx, sy, a, b in ((0, 1, w, 0.16), (0, -1, w, 0.16), (1, 0, 0.16, 1.0), (-1, 0, 0.16, 1.0)):
            K.rbox("mg_c_dishr", (x + sx * (w / 2 - 0.08), y0 + 0.2 + sy * 0.57, 2.62), (a, b, 0.24), white, bevel=0.06)
        if kind:
            G = K.SB("mg_c_dishf")
            for i in range(10):
                p = (x - 0.72 + 0.36 * (i % 5) + rng.uniform(-0.05, 0.05), y0 + 0.2 + (0.22 if i // 5 else -0.2) + rng.uniform(-0.04, 0.04), 2.7 + 0.05 * (i % 2))
                if kind == "egg":                                                                           # 달걀말이
                    K.capsule(G, (p[0], p[1] - 0.12, p[2]), (p[0], p[1] + 0.12, p[2]), 0.19, M("mg_c_egg", "#f8cf58", 0.6), 20)
                else:                                                                                       # 브로콜리와 당근
                    K.ball(G, p, 0.23, 0.21, 0.2, M("mg_c_veg%d" % (i % 2), ("#6fae5c", "#ee8a42")[i % 2], 0.7), 20, 11)
            G.build()
    G = K.SB("mg_c_stack")                                                                                   # 쌓인 급식판과 수저통
    G.build()
    for i in range(5):
        K.rbox("mg_c_st", (7.45, y0 + 0.05, 2.5 + 0.17 * i), (1.3, 1.5, 0.11), M("mg_e_tray%d" % (i % 3), ("#f2ead8", "#b9d4c0", "#f3d9a2")[i % 3], 0.5), bevel=0.045, yaw=1.5 * (i % 3 - 1))
    G = K.SB("mg_c_cup")
    for i, c in enumerate(("#e8663c", "#5f9bc4", "#f6c445")):
        K.loft(G, [K.oval(-7.0 - 0.42 * i, y0 + (0.3 if i % 2 else -0.15), 2.4 + h, r, r, 24) for r, h in ((0.17, 0.0), (0.2, 0.7), (0.15, 0.7), (0.14, 0.5))], M("mg_c_cup" + c[1:], c, 0.5))
    # ---------------- 전등
    for x in (-5.4, 0.0, 5.4):
        E.pendant(G, x, -5.5, CEIL + 0.02, 8.0, moss, 0.95)
    G.build()
    # ---------------- 왼쪽 벽 (+x): 큰 창 셋 / 오른쪽 벽 (-x): 창 둘, 문, 색종이 게시판
    wins = [(-3.6, 5.6, 4.0, 9.2), (3.8, 5.6, 4.0, 9.2), (11.2, 5.6, 4.0, 9.2)]
    for s in (1, -1):
        with K.cut((s * (X - 0.3), 0.0, 0.0), (-s * 1.0, 0.0, 0.0)):
            B = K.Batch("mg_c_side")
            hs = wins if s > 0 else wins[:1]
            K.wall_open(B, "y", s * X, -s, YW - 0.5, YE, CEIL, hs, wall)
            for c, w, z0, z1 in hs:
                K.window_frame(B, s * (X + 0.1), c, z0, w - 0.06, z1 - z0, white, axis="y", t=0.32, depth=0.62)
                B.box((s * (X - 0.24), c, z0 - 0.14), (0.8, w + 0.9, 0.24), white)
            B.build()
            B = K.Batch("mg_c_side2")
            a, b = YW + 0.05, YE - 0.1
            B.box((s * (X - 0.02), (a + b) / 2, 1.6), (0.24, b - a, 3.3), wt)
            B.box((s * (X - 0.07), (a + b) / 2, 3.32), (0.42, b - a - 0.06, 0.26), moss)
            KK.bev(B.build(), 0.04)
    with K.cut((-X + 0.3, 0.0, 0.0), (1.0, 0.0, 0.0)):
        K.rbox("mg_c_nb", (-X + 0.05, 4.4, 6.4), (0.4, 7.6, 4.0), E.wood(), bevel=0.1)
        K.rbox("mg_c_nbi", (-X + 0.2, 4.4, 6.4), (0.3, 6.8, 3.2), M("mg_c_board", "#dcebd8", 0.9), bevel=0.05)
        for k in range(4):                                                                                  # 색종이 과일 그림
            c = ("#e8663c", "#f6c445", "#8cb868", "#5f9bc4")[k]
            K.rbox("mg_c_pp", (-X + 0.36, 1.85 + 1.7 * k, 6.4 + (0.3 if k % 2 else -0.3)), (0.12, 1.3, 1.7), white, bevel=0.03, )
            G = K.SB("mg_c_ppf")
            K.ball(G, (-X + 0.42, 1.85 + 1.7 * k, 6.3 + (0.3 if k % 2 else -0.3)), 0.12, 0.42, 0.44, M("mg_c_jar" + c[1:], c, 0.6), 28, 15)
            K.ball(G, (-X + 0.44, 2.0 + 1.7 * k, 6.84 + (0.3 if k % 2 else -0.3)), 0.09, 0.22, 0.12, moss, 20, 10)
            G.build()
        y = 12.2
        K.rbox("mg_c_df", (-X + 0.1, y, 3.9), (0.66, 5.0, 8.0), white, bevel=0.08)
        K.rbox("mg_c_d", (-X + 0.3, y, 3.7), (0.46, 4.2, 7.3), moss, bevel=0.07)
        K.rbox("mg_c_dg", (-X + 0.44, y, 5.3), (0.32, 2.6, 2.4), M("mg_e_glass", "#b4d8e8", 0.3), bevel=0.05)
    # ---------------- 앞 벽 (반대로 볼 때)
    with K.cut((0.0, YF - 2.6, 0.0), (0.0, -1.0, 0.0)):
        B = K.Batch("mg_c_fw")
        K.wall_open(B, "x", YF, -1, -X - 0.1, X + 0.1, CEIL + 0.05, [], wall)
        B.box((0.0, YF - 0.02, 1.6), (2 * X - 0.3, 0.24, 3.3), wx)
        B.box((0.0, YF - 0.07, 3.32), (2 * X - 0.4, 0.42, 0.26), moss)
        B.build()
        for x in (-6.5, 0.0, 6.5):
            K.rbox("mg_c_fp", (x, YF - 0.05, 6.6), (3.4, 0.4, 2.8), E.wood(), bevel=0.1)
            K.rbox("mg_c_fpi", (x, YF - 0.2, 6.6), (2.7, 0.3, 2.1), M("mg_c_board", "#dcebd8", 0.9), bevel=0.05)
            c = {-6.5: "#e8663c", 0.0: "#f6c445", 6.5: "#8cb868"}[x]                                          # 색종이 과일 그림
            G = K.SB("mg_c_fpf")
            K.ball(G, (x, YF - 0.38, 6.45), 0.62, 0.14, 0.62, M("mg_c_jar" + c[1:], c, 0.6), 32, 16)
            K.ball(G, (x + 0.24, YF - 0.42, 7.2), 0.32, 0.12, 0.17, moss, 22, 11)
            G.build()
    # ---------------- 천장
    with K.cut((0.0, 0.0, CEIL + 0.22), (0.0, 0.0, -1.0)):
        B = K.Batch("mg_c_ceil")
        B.box((0.0, (YE + YK - 0.5) / 2, CEIL + 0.25), (2 * X + 1.0, YE - YK + 0.5, 0.5), K.ceil_mat("mg_c_ceil", "#fbf4e6", 0.24))
        B.build()
        B = K.Batch("mg_c_beam")
        for y in (-1.6, 6.4, 14.4, 28.0, 38.0):
            B.box((0.0, y, CEIL - 0.24), (2 * X - 0.1, 0.8, 0.62), E.wood("mg_c_beam", "#d9a86c", 0.6))
        KK.bev(B.build(), 0.06)
        for y in (2.4, 10.4, 21.5, 33.0):
            for x in (-6.2, 6.2):
                K.rbox("mg_c_lb", (x, y, CEIL - 0.08), (5.0, 1.7, 0.36), white, bevel=0.1)
                K.rbox("mg_c_lp", (x, y, CEIL - 0.24), (4.4, 1.2, 0.26), K.glow("#fff6e0", 1.4), bevel=0.08)
    # ---------------- 식탁
    for s in (1, -1):
        for j, y in enumerate((-0.4, 6.4, 13.2)):
            E.bench_table(s * 9.9, y, 6.0, j + (s > 0))
    G = K.SB("mg_c_plant")
    for s in (1, -1):
        K.pot_plant(G, s * 11.7, -6.2, 0.95, rng, "#e8a070")
    G.build()
    # ---------------- 창 밖
    S.plane("mg_c_ground", -200.0, -200.0, 200.0, 200.0, -1.2, M("mg_c_grass", "#a8cc7c", 0.95))
    T = K.SB("mg_c_out")
    bark, leaf = M("mg_c_bark", "#8d6a4c", 0.9), [M("mg_c_lf%d" % i, c, 0.9, spec=0.06) for i, c in enumerate(("#7dba66", "#6cab5a", "#93c876"))]
    for i, (x, y, r) in enumerate(((27, -6, 3.6), (31, 5, 4.2), (27, 15, 3.8), (-28, -6, 4.0), (-6, -32, 4.0), (5, -36, 4.6), (34, -16, 4.4), (33, 26, 4.2))):
        K.cyl(T, (x, y, -1.4), (0, 0, 1), 0.7, 5.0, bark, sides=18)
        for dx, dy, dz, q in ((0, 0, 5.4, 1.0), (1.8, 0.6, 4.4, 0.7), (-1.6, -0.8, 4.5, 0.74), (0.3, 1.5, 4.3, 0.66)):
            K.ball(T, (x + dx, y + dy, dz), r * q * 0.8, r * q * 0.8, r * q * 0.72, leaf[(i + int(q * 10)) % 3], 28, 15)
    T.build(shadows=False)
    # ---------------- 빛
    for y, e in ((-3.0, 560.0), (6.0, 560.0), (13.0, 300.0), (33.0, 400.0)):
        a = K.area((0.0, y, CEIL - 1.0), "#fff4e0", e, size=9.0)
        a.data.use_shadow = y < 10
    K.area((0.0, -11.6, CEIL - 1.0), "#fff2dc", 420.0, size=5.0).data.use_shadow = False
    K.front_fill("#fff6ec", 1.0)
    S.sun(0.5, 14.0, 180.0, "#fff2de", 20.0, False).data.specular_factor = 0.0
    E.finish()

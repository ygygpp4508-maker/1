# -*- coding: utf-8 -*-
"""ac_adult: 27편 25년 뒤 어른 도하의 집 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 바닥 x -11.5..11.5, 앞 벽 y=21 (카메라가 밖이면 숨음), 천장 11. 바닥·천장·옆벽은 y=45 까지 뻗음.
- 화면 오른쪽 뒤: 붙박이장 앞면 y=-6.2, x -11.5..-1.5. 가운데가 전신 거울 자리: 소품 ac_mirror 를 (-5,-6,0) 에 놓음.
  거울 뒤 빈 칸 x -7.82..-2.19, y -9.7..-6.2 (거울 안쪽 방이 들어감).
- 뒤 벽 y=-7.7 (x -1.5..11.5): 창 x 0.6 (폭 2.8, z 3.9..8.1), 벽 고리 (4.5,-7.5,5) = 목줄 소품 자리, 큰 책장 x 6.5..10.1.
- 봄이 책상: 창 아래 (0.6,-6.1), 폭 3.2, 윗면 z 1.9, 의자 (0.6,-4.5) 앉는 면 0.75, -y(책상)를 봄. 아이 그림: 창 양옆과 붙박이장 문.
- 소파: 화면 왼쪽 벽 x 9.4..11.3, y 1.5..7.5. 빈 앞 공간 [-9..9, 0..18].
룩: ac_adult_day / ac_adult_dusk.
"""
import math
import random

import ac_kitc as A
import gp_kitc as K
import sets as S

X, YB, YF, YE, CEIL = 11.5, -7.7, 21.0, 45.0, 11.0
WX, WZ0, WZ1, WW = 0.6, 3.9, 8.1, 2.8
CF = -6.2                                                    # 붙박이장 앞면


def build(rng, lk):
    dusk = lk.get("room") == "dusk"
    wall = K.M("ac_ad_wall", "#f4efe6", 0.9, spec=0.12)
    white = K.M("ac_ad_white", "#fdfaf4", 0.5)
    base = K.M("ac_ad_base", "#e4d8c6", 0.6)
    wood, wood2 = K.M("ac_ad_wood", "#b98658", 0.55), K.M("ac_ad_wood2", "#cc9c6c", 0.55)
    sage, sage2 = K.M("ac_ad_sage", "#9dba96", 0.65), K.M("ac_ad_sage2", "#b3cbaa", 0.65)
    dark = K.M("ac_ad_dark", "#6a5a4e", 0.6)
    F = K.Batch("ac_ad_floor")
    F.box((0.0, (YE - 10.6) / 2, -0.5), (2 * X + 1.0, YE + 10.6, 1.0),
          K.rug_floor("ac_ad_floor", ("#c99c6e", "#c29364", "#d0a578"), 1.9, (0.0, 6.6), ((5.8, "#8fae8a"), (5.2, "#f3ead6"), (3.2, "#e2c79a"))))
    F.build()
    # ---------------- 뒤 벽 (창, 고리, 책장)
    with K.cut((0.0, YB + 0.3, 0.0), (0.0, 1.0, 0.0)):
        B = K.Batch("ac_ad_back")
        K.wall_open(B, "x", YB, 1, -1.9, X + 0.5, CEIL, [(WX, WW, WZ0, WZ1)], wall)
        B.box((4.95, YB + 0.02, 0.35), (13.0, 0.28, 0.76), base)
        K.window_frame(B, WX, YB - 0.1, WZ0, WW - 0.06, WZ1 - WZ0, white, axis="x", t=0.28, depth=0.62)
        B.box((WX, YB + 0.22, WZ0 - 0.16), (WW + 0.8, 0.86, 0.24), white)
        B.build()
        G = K.SB("ac_ad_cur")
        cur = K.M("ac_ad_cur", "#f3d9a4", 0.95, spec=0.08)
        K.curtain(G, "x", YB + 0.5, WX + 1.5, WX + 2.1, 3.3, 8.75, cur, 0.27)
        K.curtain(G, "x", YB + 0.5, WX - 1.95, WX - 1.5, 3.3, 8.75, cur, 0.27)
        K.cyl(G, (WX - 2.05, YB + 0.5, 8.85), (1, 0, 0), 0.13, 4.6, wood, sides=16)
        K.ball(G, (WX + 2.6, YB + 0.5, 8.85), 0.24, 0.24, 0.24, wood, 18, 10)
        # 벽 고리: 둥근 나무 받침 + 굵은 고리못
        K.cyl(G, (4.5, YB - 0.1, 5.05), (0, 1, 0), 0.34, 0.24, wood, sides=32)
        K.capsule(G, (4.5, YB, 5.05), (4.5, YB + 0.42, 5.05), 0.11, dark, 16)
        K.capsule(G, (4.5, YB + 0.42, 5.05), (4.5, YB + 0.46, 5.32), 0.11, dark, 16)
        K.smooth(G.build())
        # 큰 책장
        cx, w, h = 8.3, 3.6, 8.4
        K.rbox("ac_ad_shb", (cx, YB + 0.2, h / 2), (w - 0.1, 0.3, h - 0.1), sage2, bevel=0.05)
        for s in (-1, 1):
            K.rbox("ac_ad_shs", (cx + s * (w / 2), -6.95, h / 2 - 0.04), (0.34, 1.62, h - 0.08), sage, bevel=0.07)
        zs = (0.3, 2.3, 4.3, 6.3, 8.4)
        for i, z in enumerate(zs):
            K.rbox("ac_ad_shp", (cx, -6.93, z), (w - 0.06 if i < 4 else w + 0.9, 1.5 if i < 4 else 1.9, 0.26), sage, bevel=0.07)
        bc = ("#e98d7c", "#f0c06a", "#7fb0d6", "#a792cc", "#86bd9c", "#f7ead2", "#d9a07a")
        for j, z0 in enumerate((0.43, 2.43, 4.43, 6.43)):
            x, n = cx + 1.56, (5, 3, 4, 3)[j]
            for k in range(n):
                bw, bh = (0.46, 0.38, 0.52, 0.42)[(k + j) % 4], (1.5, 1.28, 1.42, 1.18)[(k * 3 + j) % 4]
                c = (k + j * 3) % 7
                K.rbox("ac_ad_bk", (x - bw / 2, -6.85, z0 + bh / 2), (bw - 0.05, 1.05, bh), K.M("ac_ad_bk%d" % c, bc[c], 0.7), bevel=0.05)
                x -= bw
        G = K.SB("ac_ad_deco")
        K.pot_plant(G, cx - 0.85, -6.8, 0.42, random.Random(3), pot="#e79a7c", z0=6.43)
        K.ball(G, (cx - 0.95, -6.8, 2.43 + 0.5), 0.5, 0.5, 0.5, K.M("ac_ad_ball", "#f0c06a", 0.6), 28, 16)
        for r, z in ((0.42, 4.6), (0.3, 5.0)):                       # 장난감 고리 탑
            K.cyl(G, (cx - 0.95, -6.8, z - 0.17), (0, 0, 1), r, 0.34, K.M("ac_ad_toy%d" % int(r * 10), "#e98d7c" if r > 0.4 else "#7fb0d6", 0.6), sides=28)
        G.build()
    # ---------------- 붙박이장 (가운데 칸이 거울 자리)
    with K.cut((0.0, CF + 0.3, 0.0), (0.0, 1.0, 0.0)):
        B = K.Batch("ac_ad_closet")
        B.box((-6.7, -9.95, 5.4), (10.2, 0.5, 11.2), wall)                                       # 거울 칸 뒤
        for x, ww in ((-9.77, 3.9), (-1.85, 0.68)):                                             # 양옆 몸통
            B.box((x, (CF - 9.8) / 2 - 0.0, 4.5), (ww, CF + 9.8, 9.0), white)
        B.box((-5.0, (CF - 9.8) / 2 - 0.06, 8.32), (5.8, CF + 9.8 - 0.12, 1.24), white)            # 거울 위
        B.box((-6.7, (CF - 9.8) / 2 + 0.1, 10.0), (10.2, CF + 9.8 - 0.1, 2.4), wall)                # 장 위 벽
        K.bev(B.build(), 0.04)
        K.rbox("ac_ad_crown", (-6.5, CF + 0.02, 8.98), (10.3, 0.5, 0.36), white, bevel=0.1)
        K.rbox("ac_ad_kick", (-9.75, CF + 0.02, 0.2), (3.7, 0.2, 0.44), base, bevel=0.05)
        for x, ww in ((-8.86, 1.6), (-10.6, 1.6), (-2.14, 0.94)):                                   # 문짝
            K.rbox("ac_ad_door", (x, CF + 0.06, 4.62), (ww, 0.24, 8.1), sage2, bevel=0.07)
            K.rbox("ac_ad_doorp", (x, CF + 0.16, 4.62), (ww - 0.5, 0.2, 7.3), sage, bevel=0.06)
        K.rbox("ac_ad_stile", (-7.61, CF + 0.04, 4.42), (0.5, 0.28, 8.5), white, bevel=0.05)              # 거울 옆 기둥
        G = K.SB("ac_ad_knob")
        for x in (-9.5, -9.96, -2.52):
            K.ball(G, (x + (0.28 if x > -9.6 and x < -9 else 0.0), CF + 0.36, 4.3), 0.13, 0.13, 0.13, wood, 18, 10)
        G.build()
    # ---------------- 봄이 책상 (창 아래)
    K.rbox("ac_ad_kt", (WX, -6.1, 1.8), (3.2, 1.7, 0.22), wood2, bevel=0.09)
    for sx in (-1, 1):
        K.rbox("ac_ad_ks", (WX + sx * 1.38, -6.12, 0.84), (0.22, 1.5, 1.74), white, bevel=0.06)
    K.rbox("ac_ad_kb", (WX, -6.72, 1.12), (2.6, 0.16, 1.0), white, bevel=0.05)
    pk = K.M("ac_ad_kc", "#f2b59a", 0.6)
    K.rbox("ac_ad_cs", (WX, -4.5, 0.68), (1.3, 1.15, 0.16), pk, bevel=0.07)
    K.rbox("ac_ad_cb", (WX, -3.98, 1.42), (1.26, 0.2, 0.66), pk, bevel=0.09)
    B = K.Batch("ac_ad_cl")
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.box((WX + sx * 0.48, -4.5 + sy * 0.38, 0.32), (0.17, 0.17, 0.64), wood)
        B.box((WX + sx * 0.44, -4.06, 0.98), (0.14, 0.14, 0.7), wood)
    K.bev(B.build(), 0.035)
    K.rbox("ac_ad_sketch", (WX + 0.25, -5.75, 1.99), (1.2, 0.8, 0.14), K.M("ac_ad_paper", "#fffaf0", 0.9), bevel=0.04, yaw=7)
    G = K.SB("ac_ad_cup")
    px, py = WX - 1.05, -6.3
    K.loft(G, [K.oval(px, py, z, r, r, 28) for r, z in ((0.24, 1.86), (0.28, 2.42), (0.22, 2.42), (0.2, 2.1))], K.M("ac_ad_cupm", "#7fb0d6", 0.5))
    for k, c in enumerate(("#f0c06a", "#e98d7c", "#86bd9c")):
        a = k * 2.1 + 0.4
        K.capsule(G, (px + 0.06 * math.cos(a), py + 0.06 * math.sin(a), 2.1), (px + 0.18 * math.cos(a), py + 0.18 * math.sin(a), 2.86), 0.07, K.M("ac_ad_pen%d" % k, c, 0.5), 12)
    K.ball(G, (WX + 1.1, -6.3, 2.2), 0.3, 0.28, 0.32, K.M("ac_ad_bear", "#c99468", 0.95, spec=0.05), 22, 13)      # 작은 곰
    K.ball(G, (WX + 1.1, -6.24, 2.66), 0.28, 0.26, 0.26, K.M("ac_ad_bear", "#c99468", 0.95, spec=0.05), 22, 13)
    for s in (-1, 1):
        K.ball(G, (WX + 1.1 + s * 0.21, -6.28, 2.88), 0.11, 0.09, 0.11, K.M("ac_ad_bear", "#c99468", 0.95, spec=0.05), 14, 8)
        K.ball(G, (WX + 1.1 + s * 0.1, -6.0, 2.72), 0.04, 0.035, 0.045, K.M("ac_ad_ink", "#3a2c34", 0.4), 10, 6)
    G.build()
    # ---------------- 아이 그림 3장 (글씨 없음, 굵은 색 덩어리)
    paper = K.M("ac_ad_paper", "#fffaf0", 0.9)
    G = K.SB("ac_ad_draw")
    col = {n: K.M("ac_ad_c_" + n, c, 0.9, spec=0.05) for n, c in dict(y="#f6c443", g="#8cc06a", p="#f29aa4", b="#7cb8e4", o="#ef9a5a", w="#e9e4da", v="#a58ad0").items()}

    def paper_at(x, y, z, w, h, tint, roll):
        K.rbox("ac_ad_pp", (x, y, z), (w, 0.12, h), paper, bevel=0.04, rot=(0.0, math.radians(roll), 0.0))
        K.ball(G, (x, y + 0.09, z + h / 2 - 0.12), 0.09, 0.07, 0.09, tint, 14, 8)
    f1 = YB + 0.05
    paper_at(4.5, f1, 7.45, 1.9, 1.5, col["p"], 3)                       # 고리 위: 언덕의 민들레와 해
    A.blob(G, "x", f1 + 0.06, 4.5, 7.45, [(0.0, -0.45, 0.72, 0.2)], col["g"])
    A.blob(G, "x", f1 + 0.08, 4.5, 7.45, [(0.1, 0.12, 0.3, 0.3)], col["w"], 0.08)
    A.blob(G, "x", f1 + 0.06, 4.5, 7.45, [(-0.6, 0.36, 0.2, 0.2)], col["y"])
    K.capsule(G, (4.6, f1 + 0.07, 7.05), (4.6, f1 + 0.07, 7.3), 0.05, col["g"], 12)
    dy = CF + 0.32
    for z, k in ((6.6, 0), (4.95, 1)):                                    # 붙박이장 좁은 문: 꽃, 강아지
        paper_at(-2.1, dy, z, 0.95, 1.2, col["y" if k else "b"], -4 + 7 * k)
        if k == 0:
            for a in range(5):
                A.blob(G, "x", dy + 0.06, -2.1 + 0.2 * math.cos(a * 1.2566 + 0.3), z + 0.06 + 0.2 * math.sin(a * 1.2566 + 0.3), [(0, 0, 0.14, 0.14)], col["y"])
            A.blob(G, "x", dy + 0.1, -2.1, z + 0.06, [(0, 0, 0.13, 0.13)], col["o"], 0.09)
        else:
            A.blob(G, "x", dy + 0.06, -2.1, z - 0.05, [(0.0, -0.18, 0.28, 0.2)], col["o"])
            A.blob(G, "x", dy + 0.1, -2.1, z - 0.05, [(0.16, 0.14, 0.18, 0.17)], col["o"], 0.09)
    G.build()
    # ---------------- 소파 (화면 왼쪽 벽), 스탠드, 화분
    so, so2 = K.M("ac_ad_sofa", "#d9a05e", 0.95, spec=0.06), K.M("ac_ad_sofa2", "#e6b478", 0.95, spec=0.06)
    K.rbox("ac_ad_sf", (10.35, 4.5, 0.75), (1.9, 6.0, 1.0), so, bevel=0.2, seg=4)
    K.rbox("ac_ad_sb", (11.0, 4.5, 1.7), (0.7, 5.8, 2.3), so, bevel=0.26, seg=4)
    for s in (-1, 1):
        K.rbox("ac_ad_sa", (10.3, 4.5 + s * 2.8, 1.25), (1.95, 0.66, 1.7), so, bevel=0.24, seg=4)
        K.rbox("ac_ad_sc", (10.15, 4.5 + s * 1.2, 1.4), (1.5, 2.3, 0.56), so2, bevel=0.2, seg=4)
    G = K.SB("ac_ad_lamp")
    lx, ly = 10.2, -1.2
    K.cyl(G, (lx, ly, -0.05), (0, 0, 1), 0.62, 0.22, dark, sides=32)
    K.cyl(G, (lx, ly, 0.1), (0, 0, 1), 0.1, 5.0, dark, sides=16)
    K.loft(G, [K.oval(lx, ly, z, r, r, 36) for r, z in ((0.95, 4.7), (0.6, 6.0), (0.14, 6.04))], K.glow("#ffd68a", 2.4) if dusk else K.M("ac_ad_shade", "#fbeccb", 0.8))
    K.pot_plant(G, -10.0, -3.6, 1.15, random.Random(9), pot="#e6dccb")
    G.build()
    # ---------------- 옆벽 (오른쪽 벽 액자)
    for s in (-1, 1):
        with K.cut((s * (X - 0.3), 0.0, 0.0), (-s * 1.0, 0.0, 0.0)):
            B = K.Batch("ac_ad_side")
            K.wall_open(B, "y", s * X, -s, -10.2, YE, CEIL, [], wall)
            B.box((s * (X - 0.02), (YE - 10.2) / 2, 0.35), (0.28, YE + 10.0, 0.76), base)
            B.build()
            for y, c in ((-2.6 if s < 0 else 3.0, "#a9cbe4"), (1.0 if s < 0 else 6.0, "#f0cf94")):
                K.rbox("ac_ad_pf", (s * (X - 0.05), y, 6.4), (0.32, 2.4, 2.4), wood2, bevel=0.08)
                K.rbox("ac_ad_pi", (s * (X - 0.17), y, 6.4), (0.2, 1.8, 1.8), K.M("ac_ad_pic" + c[1:], c, 0.8), bevel=0.03)
                G = K.SB("ac_ad_pm")
                K.ball(G, (s * (X - 0.27), y, 6.1), 0.08, 0.6, 0.3, sage, 24, 10)
                K.ball(G, (s * (X - 0.27), y + 0.3, 6.85), 0.08, 0.22, 0.22, col["y"], 20, 10)
                G.build()
    # ---------------- 앞 벽 (반대 샷): 현관문, 옷걸이
    with K.cut((0.0, YF - 0.3, 0.0), (0.0, -1.0, 0.0)):
        B = K.Batch("ac_ad_front")
        K.wall_open(B, "x", YF, -1, -X - 0.1, X + 0.1, CEIL + 0.05, [], wall)
        B.box((0.0, YF - 0.02, 0.35), (2 * X - 0.4, 0.28, 0.76), base)
        B.build()
    with K.cut((0.0, YF - 1.2, 0.0), (0.0, -1.0, 0.0)):
        K.rbox("ac_ad_drf", (-1.5, YF - 0.06, 4.1), (4.8, 0.5, 8.3), white, bevel=0.1)
        K.rbox("ac_ad_dr", (-1.5, YF - 0.24, 3.9), (3.9, 0.34, 7.7), sage, bevel=0.08)
        for z in (2.0, 5.6):
            K.rbox("ac_ad_drp", (-1.5, YF - 0.4, z), (2.8, 0.2, 2.8), sage2, bevel=0.08)
        K.rbox("ac_ad_rail", (5.2, YF - 0.1, 6.4), (4.4, 0.34, 0.5), wood, bevel=0.1)
        G = K.SB("ac_ad_hooks")
        K.ball(G, (0.0, YF - 0.52, 3.8), 0.2, 0.2, 0.2, K.M("ac_ad_gold", "#dcae52", 0.35, spec=0.5), 18, 10)
        for i, c in enumerate(("p", "b")):                                                     # 걸린 겉옷 두 벌
            x = 4.1 + 2.1 * i
            K.capsule(G, (x, YF - 0.2, 6.4), (x, YF - 0.62, 6.5), 0.1, dark, 14)
            K.loft(G, [K.oval(x, YF - 0.6, z, rx, ry, 32) for rx, ry, z in ((0.85, 0.34, 3.4), (0.78, 0.34, 4.8), (0.62, 0.3, 5.9), (0.2, 0.16, 6.36))], col[c])
        G.build()
    # ---------------- 천장
    with K.cut((0.0, 0.0, CEIL + 0.22), (0.0, 0.0, -1.0)):
        B = K.Batch("ac_ad_ceil")
        B.box((0.0, (YE - 10.6) / 2, CEIL + 0.25), (2 * X + 1.0, YE + 10.6, 0.5),
              K.ceil_mat("ac_ad_ceil" + ("_d" if dusk else ""), "#e4c4bc" if dusk else "#fbf5ec", 0.16 if dusk else 0.26))
        B.build()
        G = K.SB("ac_ad_pend")                                                                # 둥근 매단 등
        K.cyl(G, (0.0, 2.0, CEIL - 0.12), (0, 0, 1), 0.5, 0.2, white, sides=32)
        K.cyl(G, (0.0, 2.0, 9.7), (0, 0, 1), 0.07, 1.4, dark, sides=12)
        K.loft(G, [K.oval(0.0, 2.0, z, r, r, 40) for r, z in ((1.15, 8.75), (1.0, 9.35), (0.5, 9.75), (0.16, 9.9))], sage)
        K.ball(G, (0.0, 2.0, 8.82), 0.62, 0.62, 0.4, K.glow("#ffe2a8" if dusk else "#fff4dc", 1.9 if dusk else 1.25), 28, 14)
        G.build()
    # ---------------- 창 밖: 언덕과 지붕
    G = K.SB("ac_ad_out")
    hm = K.M("ac_ad_hill" + ("_d" if dusk else ""), "#a8708a" if dusk else "#9ccc84", 0.95, spec=0.05)
    for (x, y, r) in ((4.0, -60.0, 14.0), (-14.0, -66.0, 15.0), (18.0, -64.0, 14.0)):
        K.ball(G, (x, y, -5.0), r, r * 0.6, r * 0.66, hm, 32, 16)
    G.build(shadows=False)
    # ---------------- 빛
    c = "#ffd0a0" if dusk else "#fff0da"
    k = K.area((0.5, 8.5, CEIL - 0.9), c, 640.0 if dusk else 700.0, size=9.0)
    k.data.use_shadow = True
    k.data.specular_factor = 0.4
    b = K.area((0.0, -1.5, CEIL - 0.9), c, 300.0 if dusk else 380.0, size=7.0)
    b.data.specular_factor = 0.4
    for y in (27.0, 39.0):
        K.area((0.0, y, CEIL - 0.9), c, 420.0, size=10.0).data.specular_factor = 0.2
    if dusk:
        K.light((lx, ly + 1.3, 4.3), "#ffc070", 420.0, 0.6)
    S.sun(0.7 if dusk else 0.85, 20.0, 8.0, "#ffdcc0" if dusk else "#fff4e6", 20.0, False).data.specular_factor = 0.0
    S.sun(0.5 if dusk else 0.6, 14.0, 180.0, "#f6c8c0" if dusk else "#fff2de", 20.0, False).data.specular_factor = 0.0

# -*- coding: utf-8 -*-
"""gp_room: 26편 채이의 방 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 바닥 x -9..9, 뒤 벽 y=-8, 앞 벽 y=14 (카메라가 밖이면 숨음), 천장 9.8. 바닥·천장·옆벽은 y=45 까지 뻗음.
- 책상 가운데 (0,3), 폭 4.8, y 1.9..4.1, 윗면 z 2.6, 앞은 막힌 판. 의자 (0,1.3) 앉는 면 1.0, +y(카메라)를 봄 (SEATS desk).
- 침대: 화면 왼쪽 뒤, x 3.3..7.7, y -7.6..-1.0, 이불 윗면 z 1.95, 머리맡이 뒤 벽. 발치에 앉는 자리 (5.5,-1.5) (SEATS bed).
  협탁 (2.1,-7) 위에 스탠드.
- 달 보이는 창: 뒤 벽 가운데 x=-3.2, 폭 4.8, z 3.3..8.3. 화면 오른쪽 책장 (-7.6,-6.9).
- 빈 앞 공간 [-8..8, 4.6..13], 책상과 침대 사이 [-7..2.6, -5..0.2].
룩: gp_room_night / gp_room_morning.
"""
import math
import random

import gp_kitc as K
import sets as S

X, YB, YF, YE, CEIL = 9.0, -8.0, 14.0, 45.0, 9.8


def build(rng, lk):
    night = lk.get("room") == "night"
    wall = K.M("gp_rm_wall", "#f3cfd2", 0.9, spec=0.12)
    low = K.M("gp_rm_low", "#fbf3e8", 0.7, spec=0.2)
    white = K.M("gp_rm_white", "#fdf9f2", 0.5)
    wood = K.M("gp_rm_wood", "#dcb083", 0.55)
    mint, mint2 = K.M("gp_rm_mint", "#a6d6c6", 0.6), K.M("gp_rm_mint2", "#c2e5d9", 0.6)
    F = K.Batch("gp_rm_floor")
    F.box((0.0, (YE + YB - 0.6) / 2, -0.5), (2 * X + 1.0, YE - YB + 0.6, 1.0),
          K.rug_floor("gp_rm_floor", ("#d8b48c", "#d0aa80", "#dfbd97"), 1.8, (0.0, 6.4), ((5.2, "#b9a6dc"), (4.6, "#fdf4e4"), (2.9, "#f6c9d0"))))
    F.build()
    # ---------------- 뒤 벽: 창, 커튼, 별 장식
    with K.cut((0.0, YB + 0.3, 0.0), (0.0, 1.0, 0.0)):
        B = K.Batch("gp_rm_back")
        K.wall_open(B, "x", YB, 1, -X - 0.5, X + 0.5, CEIL, [(-3.2, 4.8, 3.3, 8.3)], wall)
        B.box((0.0, YB + 0.02, 1.1), (2 * X - 0.1, 0.2, 2.4), low)
        B.box((0.0, YB + 0.08, 2.36), (2 * X - 0.2, 0.32, 0.22), white)
        K.window_frame(B, -3.2, YB - 0.1, 3.3, 4.74, 5.0, white, axis="x", t=0.3, depth=0.62)
        B.box((-3.2, YB + 0.22, 3.1), (5.9, 0.9, 0.24), white)
        B.build()
        G = K.SB("gp_rm_cur")
        cur = K.M("gp_rm_cur", "#f8e2a8", 0.95, spec=0.08)
        K.curtain(G, "x", YB + 0.55, -6.6, -5.6, 2.7, 8.9, cur, 0.28)
        K.curtain(G, "x", YB + 0.55, -0.8, 0.2, 2.7, 8.9, cur, 0.28)
        K.cyl(G, (-7.1, YB + 0.55, 9.0), (1, 0, 0), 0.14, 7.8, wood, sides=16)
        for x in (-7.1, 0.7):
            K.ball(G, (x, YB + 0.55, 9.0), 0.26, 0.26, 0.26, wood, 18, 10)
        G.build()
        gold = K.glow("#ffe08a", 1.6) if night else K.M("gp_rm_star", "#f8cf5c", 0.5)               # 벽 별 장식 (도톰한 별)
        G = K.Batch("gp_rm_stars")
        for x, z, r in ((2.4, 7.9, 0.5), (4.1, 7.2, 0.62), (5.9, 7.8, 0.52), (7.5, 7.1, 0.42)):
            K.star(G, (x, YB + 0.12, z), r, gold, inner=0.5, face=(x, 100.0, z))
        G.build(shadows=False)
        pts = [(1.5, 8.7), (2.4, 8.45), (3.25, 8.3), (4.1, 8.25), (5.0, 8.3), (5.9, 8.45), (6.7, 8.6), (7.5, 8.8), (8.3, 9.1)]
        G = K.SB("gp_rm_cord")
        for (a, b) in zip(pts, pts[1:]):
            K.capsule(G, (a[0], YB + 0.1, a[1]), (b[0], YB + 0.1, b[1]), 0.07, white, 12)
        G.build()
    # ---------------- 책장 (화면 오른쪽 뒤)
    K.rbox("gp_rm_shb", (-7.6, -7.62, 3.3), (2.5, 0.3, 6.6), mint2, bevel=0.05)
    for s in (-1, 1):
        K.rbox("gp_rm_shs", (-7.6 + s * 1.26, -7.0, 3.32), (0.4, 1.5, 6.6), mint, bevel=0.06)
    for i, z in enumerate((0.3, 2.4, 4.5, 6.6)):
        K.rbox("gp_rm_shp", (-7.6, -6.98, z), (2.5 if i < 3 else 3.0, 1.4 if i < 3 else 1.7, 0.24), mint, bevel=0.06)
    bc = ("#ee8a86", "#f5c264", "#86b8e0", "#b8a0dc", "#8ccaa8", "#fbf0dc")
    for j, z0 in enumerate((0.42, 2.52, 4.62)):
        x = -8.62
        for k in range(4 if j != 1 else 2):
            w, h = (0.44, 0.36, 0.5, 0.4)[(k + j) % 4], (1.5, 1.3, 1.42, 1.22)[(k * 2 + j) % 4]
            K.rbox("gp_rm_bk", (x + w / 2, -7.0, z0 + h / 2), (w - 0.05, 1.0, h), K.M("gp_rm_bk%d" % ((k + j * 2) % 6), bc[(k + j * 2) % 6], 0.7), bevel=0.05)
            x += w
    G = K.SB("gp_rm_toys")
    bear, bear2, ink = K.M("gp_rm_bear", "#c99468", 0.95, spec=0.05), K.M("gp_rm_bear2", "#f2d8b4", 0.95, spec=0.05), K.M("gp_rm_ink", "#3a2c34", 0.4)

    def plush(x, y, z, s, m):
        """둥근 곰 인형."""
        K.ball(G, (x, y, z + 0.5 * s), 0.5 * s, 0.44 * s, 0.52 * s, m, 22, 13)
        K.ball(G, (x, y + 0.04 * s, z + 1.28 * s), 0.46 * s, 0.42 * s, 0.42 * s, m, 22, 13)
        K.ball(G, (x, y + 0.4 * s, z + 1.18 * s), 0.2 * s, 0.14 * s, 0.15 * s, bear2, 16, 9)
        K.ball(G, (x, y + 0.53 * s, z + 1.23 * s), 0.07 * s, 0.05 * s, 0.05 * s, ink, 12, 7)
        for q in (-1, 1):
            K.ball(G, (x + q * 0.34 * s, y, z + 1.62 * s), 0.17 * s, 0.12 * s, 0.17 * s, m, 16, 9)
            K.ball(G, (x + q * 0.17 * s, y + 0.41 * s, z + 1.36 * s), 0.06 * s, 0.05 * s, 0.07 * s, ink, 12, 7)
            K.ball(G, (x + q * 0.5 * s, y + 0.16 * s, z + 0.66 * s), 0.17 * s, 0.17 * s, 0.32 * s, m, 16, 9)
            K.ball(G, (x + q * 0.3 * s, y + 0.44 * s, z + 0.18 * s), 0.2 * s, 0.3 * s, 0.19 * s, m, 16, 9)
    plush(-7.35, -6.95, 2.52, 0.86, bear)
    K.pot_plant(G, -7.6, -6.95, 0.62, random.Random(5), pot="#ee9a86", z0=6.7)
    # ---------------- 침대
    bx = 5.5
    K.rbox("gp_rm_hb", (bx, -7.68, 2.0), (4.9, 0.36, 4.0), white, bevel=0.16, seg=4)
    K.rbox("gp_rm_fr", (bx, -4.35, 0.75), (4.7, 6.7, 0.7), white, bevel=0.12)
    for sx in (-1, 1):
        for y in (-7.2, -1.4):
            K.rbox("gp_rm_lg", (bx + sx * 2.05, y, 0.24), (0.4, 0.4, 0.56), white, bevel=0.08)
    K.rbox("gp_rm_mat", (bx, -4.4, 1.3), (4.4, 6.4, 0.8), low, bevel=0.2, seg=4)
    K.rbox("gp_rm_qu", (bx, -3.25, 1.42), (4.72, 4.4, 1.06), K.M("gp_rm_quilt", "#b7a4de", 0.95, spec=0.06), bevel=0.26, seg=5)
    K.rbox("gp_rm_qf", (bx, -5.5, 1.72), (4.62, 0.95, 0.66), K.M("gp_rm_quilt2", "#fdf4e4", 0.95, spec=0.06), bevel=0.26, seg=5)
    K.rbox("gp_rm_pil", (bx, -6.75, 1.95), (3.1, 1.4, 0.66), K.M("gp_rm_pillow", "#fbd9de", 0.95, spec=0.06), bevel=0.3, seg=5, rot=(math.radians(14), 0.0, 0.0))
    plush(7.0, -5.9, 1.95, 0.8, K.M("gp_rm_bear3", "#f4b8c0", 0.95, spec=0.05))
    # ---------------- 협탁 + 스탠드
    nx, ny = 2.05, -7.0
    K.rbox("gp_rm_ns", (nx, ny, 1.05), (1.7, 1.5, 2.0), mint, bevel=0.1)
    K.rbox("gp_rm_nst", (nx, ny + 0.02, 2.12), (1.9, 1.7, 0.2), white, bevel=0.07)
    for z in (0.72, 1.48):
        K.rbox("gp_rm_nsd", (nx, ny + 0.78, z), (1.36, 0.16, 0.62), mint2, bevel=0.06)
        K.ball(G, (nx, ny + 0.93, z), 0.11, 0.11, 0.11, wood, 14, 8)
    K.loft(G, [K.oval(nx, ny, z, r, r, 32) for r, z in ((0.42, 2.18), (0.42, 2.3), (0.13, 2.42), (0.11, 3.3))], wood)
    K.loft(G, [K.oval(nx, ny, z, r, r, 36) for r, z in ((0.82, 3.1), (0.5, 4.15), (0.12, 4.18))], K.glow("#ffd68a", 2.7) if night else K.M("gp_rm_shade", "#fff0cc", 0.8))
    G.build()
    # ---------------- 책상 + 의자
    K.rbox("gp_rm_dt", (0.0, 3.0, 2.48), (4.8, 2.2, 0.24), wood, bevel=0.09)
    for s in (-1, 1):
        K.rbox("gp_rm_ds", (s * 2.12, 3.0, 1.2), (0.26, 1.9, 2.42), white, bevel=0.06)
    K.rbox("gp_rm_dp", (0.0, 3.82, 1.42), (4.1, 0.18, 1.98), mint2, bevel=0.05)
    for x in (-1.0, 1.0):
        K.rbox("gp_rm_dpp", (x, 3.92, 1.45), (1.66, 0.12, 1.4), mint, bevel=0.045)
    pink = K.M("gp_rm_chair", "#f0a4ae", 0.6)
    B = K.Batch("gp_rm_chl")
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.box((sx * 0.58, 1.3 + sy * 0.46, 0.44), (0.2, 0.2, 0.9), wood)
        B.box((sx * 0.58, 1.3 - 0.76, 1.62), (0.2, 0.16, 1.5), wood)
        B.box((sx * 0.58, 1.3 - 0.62, 0.82), (0.1, 0.36, 0.14), wood)
    K.bev(B.build(), 0.04)
    K.rbox("gp_rm_chs", (0.0, 1.3, 0.92), (1.62, 1.38, 0.16), pink, bevel=0.07)
    K.rbox("gp_rm_chb", (0.0, 0.52, 2.08), (1.58, 0.28, 0.84), pink, bevel=0.12)
    G = K.SB("gp_rm_cup")                                                                          # 연필꽂이 (책상 왼쪽 끝)
    cx, cy = 2.0, 2.45
    K.loft(G, [K.oval(cx, cy, z, r, r, 28) for r, z in ((0.24, 2.58), (0.27, 3.12), (0.21, 3.12), (0.19, 2.8))], K.M("gp_rm_cup", "#86b8e0", 0.5))
    for k, c in enumerate(("#f5c264", "#ee8a86", "#8ccaa8")):
        a = k * 2.1 + 0.4
        K.capsule(G, (cx + 0.06 * math.cos(a), cy + 0.06 * math.sin(a), 2.8), (cx + 0.17 * math.cos(a), cy + 0.17 * math.sin(a), 3.52), 0.065, K.M("gp_rm_pen%d" % k, c, 0.5), 12)
    G.build()
    K.rbox("gp_rm_db", (-1.95, 2.35, 2.72), (0.75, 0.95, 0.2), K.M("gp_rm_bk1", bc[1], 0.7), bevel=0.05, yaw=8)
    K.rbox("gp_rm_db", (-1.95, 2.35, 2.92), (0.66, 0.86, 0.18), K.M("gp_rm_bk2", bc[2], 0.7), bevel=0.05, yaw=-6)
    # ---------------- 옆벽
    for s in (-1, 1):
        with K.cut((s * (X - 0.3), 0.0, 0.0), (-s * 1.0, 0.0, 0.0)):
            B = K.Batch("gp_rm_side")
            K.wall_open(B, "y", s * X, -s, YB, YE, CEIL, [], wall)
            B.box((s * (X - 0.02), (YB + YE) / 2, 1.08), (0.2, YE - YB - 0.1, 2.36), low)
            B.box((s * (X - 0.08), (YB + YE) / 2, 2.3), (0.32, YE - YB - 0.2, 0.22), white)
            B.build()
            y0 = 0.5 if s > 0 else -1.5
            K.rbox("gp_rm_pf", (s * (X - 0.06), y0, 5.8), (0.32, 3.4, 2.6), white, bevel=0.08)                 # 액자: 달과 언덕
            K.rbox("gp_rm_pi", (s * (X - 0.18), y0, 5.8), (0.2, 2.8, 2.0), K.M("gp_rm_pic", "#a9c6ea", 0.8), bevel=0.03)
            K.rbox("gp_rm_ph", (s * (X - 0.25), y0, 5.2), (0.2, 2.7, 0.7), K.M("gp_rm_pich", "#8ccaa8", 0.8), bevel=0.03)
            G = K.Batch("gp_rm_pm")
            K.cyl(G, (s * (X - 0.12), y0 + 0.6, 6.25), (-s, 0, 0), 0.34, 0.22, K.M("gp_rm_picm", "#fbe08c", 0.7), sides=28)
            K.smooth(G.build())
    # ---------------- 앞 벽 (반대 샷): 방문 + 옷장
    with K.cut((0.0, YF - 0.3, 0.0), (0.0, -1.0, 0.0)):
        B = K.Batch("gp_rm_front")
        K.wall_open(B, "x", YF, -1, -X - 0.1, X + 0.1, CEIL + 0.05, [], wall)
        B.box((0.0, YF - 0.02, 1.08), (2 * X - 0.5, 0.2, 2.36), low)
        B.build()
    # 문과 옷장은 벽보다 2.6 앞에서 먼저 숨김: 방 안쪽 y 11.4..14 에 선 카메라가 옷장 속에 들어가지 않게
    with K.cut((0.0, YF - 2.6, 0.0), (0.0, -1.0, 0.0)):
        K.rbox("gp_rm_drf", (-3.4, YF - 0.04, 3.7), (4.4, 0.44, 7.6), white, bevel=0.1)
        K.rbox("gp_rm_dr", (-3.4, YF - 0.2, 3.55), (3.6, 0.3, 7.0), wood, bevel=0.08)
        for z in (1.9, 5.1):
            K.rbox("gp_rm_drp", (-3.4, YF - 0.34, z), (2.6, 0.2, 2.5), K.M("gp_rm_wood2", "#e8c298", 0.55), bevel=0.08)
        K.rbox("gp_rm_wr", (4.4, YF - 1.0, 3.7), (5.4, 1.9, 7.4), mint, bevel=0.12)
        for s in (-1, 1):
            K.rbox("gp_rm_wrd", (4.4 + s * 1.28, YF - 1.98, 3.8), (2.4, 0.22, 6.6), mint2, bevel=0.08)
        G = K.SB("gp_rm_kn")
        K.ball(G, (-2.0, YF - 0.42, 3.4), 0.2, 0.2, 0.2, K.M("gp_rm_gold", "#e4b44c", 0.35, spec=0.5), 18, 10)
        for s in (-1, 1):
            K.ball(G, (4.4 + s * 0.34, YF - 2.16, 3.7), 0.15, 0.15, 0.15, wood, 16, 9)
        G.build()
    # ---------------- 천장
    with K.cut((0.0, 0.0, CEIL + 0.22), (0.0, 0.0, -1.0)):
        B = K.Batch("gp_rm_ceil")
        B.box((0.0, (YE + YB - 0.5) / 2, CEIL + 0.25), (2 * X + 1.0, YE - YB + 0.5, 0.5),
              K.ceil_mat("gp_rm_ceil" + ("_n" if night else ""), "#8f8cc0" if night else "#fbf4ee", 0.12 if night else 0.26))
        B.build()
        G = K.SB("gp_rm_lamp")
        K.loft(G, [K.oval(0.0, 1.5, z, r, r, 40) for r, z in ((1.3, CEIL + 0.1), (1.3, CEIL - 0.2), (1.15, CEIL - 0.28))], white)
        K.loft(G, [K.oval(0.0, 1.5, z, r, r, 40) for r, z in ((1.05, CEIL - 0.1), (1.05, CEIL - 0.34), (0.8, CEIL - 0.46), (0.2, CEIL - 0.5))],
               K.M("gp_rm_lampoff", "#d8d4e4", 0.5) if night else K.glow("#fff4dc", 1.3))
        G.build()
    # ---------------- 창 밖
    if night:
        G = K.SB("gp_rm_moon")
        K.ball(G, (-17.5, -120.0, 14.5), 5.4, 1.0, 5.4, K.glow("#fff3c4", 1.7), 56, 28)
        G.build(shadows=False)
        G = K.Batch("gp_rm_sky")
        for x, z, r in ((-6.0, 20.0, 1.2), (-9.5, 11.5, 0.9), (-26.0, 21.0, 1.1), (-25.0, 8.0, 0.8)):
            K.star(G, (x, -118.0, z), r, K.glow("#fff0c0", 1.6), inner=0.5, face=(0.0, 20.0, 5.0))
        G.build(shadows=False)
    G = K.SB("gp_rm_out")
    hm = K.M("gp_rm_hill" + ("_n" if night else ""), "#2c3f78" if night else "#8cca8c", 0.95, spec=0.05)
    for (x, y, r) in ((-3.0, -60.0, 12.0), (-20.0, -66.0, 14.0), (14.0, -64.0, 13.0), (-38.0, -62.0, 13.0)):
        K.ball(G, (x, y, -6.0), r, r * 0.6, r * 0.66, hm, 32, 16)
    G.build(shadows=False)
    # ---------------- 빛
    if night:
        K.front_fill("#e8dcf4", 1.0)
        K.light((nx + 0.1, ny + 1.4, 3.9), "#ffc66e", 420.0, 0.6)
        k = K.area((0.5, 8.5, CEIL - 0.9), "#ffe2bc", 540.0, size=8.0)                            # 인물 자리(y 4.6..9) 앞 위에서
        k.data.use_shadow = True
        S.sun(0.7, 22.0, 8.0, "#ffe6cc", 20.0, False).data.specular_factor = 0.0                  # 얼굴 채움 (카메라 쪽, 그림자 없음)
        for y in (19.0, 33.0):                                                                    # 앞 벽(y=14)에 닿지 않게
            K.area((0.0, y, CEIL - 0.9), "#d8ccf0", 300.0, size=9.0)
        S.sun(0.35, 14.0, 180.0, "#c8d0ff", 20.0, False).data.specular_factor = 0.0
    else:
        k = K.area((0.5, 2.0, CEIL - 0.9), "#fff2de", 640.0, size=7.0)
        k.data.use_shadow = True
        for y in (19.0, 33.0):
            K.area((0.0, y, CEIL - 0.9), "#fff2de", 600.0, size=9.0)
        K.front_fill("#fff6ec", 1.1)
        S.sun(0.7, 14.0, 180.0, "#fff2de", 20.0, False).data.specular_factor = 0.0

# -*- coding: utf-8 -*-
"""yg_home: 29편 남매의 작은 나무집 안 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 방 [-8..8, -7..19], 천장 9.0. 옆벽·바닥·천장은 y 46 까지 뻗음 (앞 벽 y=19 는 카메라가 밖이면 숨음).
- 식탁 가운데 (0, 5), 폭 5 x 깊이 3, 윗면 z 2.0 (비어 있음, 소품을 올리면 됨).
- 의자: 식탁 뒤에 나란히 카메라를 봄. sodam (1.6, 2.45) 화면 왼쪽, 방석 윗면 1.05 / mujin (-1.6, 2.45) 화면 오른쪽, 앉는 면 0.7 (SEATS yg_home).
- 뒤 벽 (y=-7): 화면 왼쪽 창문 (x 3.6), 가운데 그릇 선반 (x 0), 화면 오른쪽 화덕 (x -4.2, 앞 끝 y -4.4).
- 화면 오른쪽 벽 (x=-8): 현관문 (y 9). 화면 왼쪽 벽 (x=8): 앞치마 걸이와 작은 침대.
룩: yg_home_dim(화덕 꺼짐) / yg_home_warm(화덕과 등불 켜짐).
"""
import math
import random

import pk_kita as P
import sets as S
import yg_kitb as Y

K, M = Y.K, Y.M
X, YB, YF, YE, CEIL = 8.0, -7.0, 19.0, 46.0, 9.0


def build(rng, lk):
    warm = lk.get("yg") != "dim"
    rng = random.Random(2902)
    wall = M("yg_h_wall", "#ecdcbc", 0.92, spec=0.08)
    dark, mid, light = Y.wood("dark"), Y.wood("mid"), Y.wood("light")
    F = K.Batch("yg_h_floor")
    F.box((0.0, (YE + YB - 0.6) / 2, -0.5), (2 * X + 17.0, YE - YB + 0.6, 1.0), Y.home_floor("yg_h_floor"))
    F.build()
    # ---------------- 뒤 벽
    with K.cut((0.0, YB + 0.3, 0.0), (0.0, 1.0, 0.0)):
        B = K.Batch("yg_h_back")
        K.wall_open(B, "x", YB, 1, -X - 0.5, X + 0.5, CEIL, [(3.6, 3.8, 3.3, 7.1)], wall)
        B.build()
        B = K.Batch("yg_h_back2")
        K.window_frame(B, 3.6, YB - 0.1, 3.3, 3.74, 3.8, mid, axis="x", t=0.3, depth=0.62)
        B.box((3.6, YB + 0.22, 3.12), (4.9, 0.95, 0.24), light)
        B.box((0.0, YB + 0.04, 0.5), (2 * X, 0.24, 1.04), mid)
        for x in (-7.6, -1.75, 1.05, 6.35, 7.7):                                                     # 굵은 기둥
            B.box((x, YB + 0.08, 4.5), (0.62, 0.44, 9.1), dark)
        B.box((0.0, YB + 0.14, 8.1), (2 * X, 0.46, 0.62), dark)
        K.bev(B.build(), 0.05)
        G = K.SB("yg_h_cur")
        cur = M("yg_h_cur", "#e88a72", 0.95, spec=0.05)
        for u0, u1 in ((1.45, 2.25), (4.95, 5.75)):
            K.curtain(G, "x", YB + 0.58, u0, u1, 2.9, 7.35, cur, 0.2)
        K.cyl(G, (1.2, YB + 0.58, 7.46), (1, 0, 0), 0.11, 4.8, light, sides=16)
        G.build()
        # 가운데: 선반 두 단 + 그릇, 아래 낮은 장
        G = K.SB("yg_h_bowls")
        for z in (4.5, 6.1):
            K.rbox("yg_h_shelf", (-0.35, YB + 0.62, z), (2.3, 1.1, 0.2), light, bevel=0.06)
            for s in (-1, 1):
                K.rbox("yg_h_brk", (-0.35 + s * 0.8, YB + 0.46, z - 0.3), (0.2, 0.66, 0.46), dark, bevel=0.05)
        for x, z, s, c in ((-0.95, 4.6, 0.62, "#7fb8a4"), (0.22, 4.6, 0.62, "#f0b45c"), (-0.95, 6.2, 0.6, "#e07a62"), (0.2, 6.2, 0.52, "#f4ead4")):
            for k in range(2):
                Y.bowl(G, x, YB + 0.66, z + 0.3 * k, s, c)
        K.rbox("yg_h_cab", (-0.35, YB + 0.86, 1.15), (2.5, 1.6, 2.3), mid, bevel=0.07)
        K.rbox("yg_h_cabt", (-0.35, YB + 0.92, 2.38), (2.66, 1.84, 0.24), light, bevel=0.07)
        for s in (-1, 1):
            K.rbox("yg_h_cabd", (-0.35 + s * 0.6, YB + 1.7, 1.2), (1.06, 0.2, 1.7), light, bevel=0.06)
            K.ball(G, (-0.35 + s * 0.2, YB + 1.86, 1.4), 0.12, 0.11, 0.12, dark, 18, 10)
        K.loft(G, [K.oval(-0.95, YB + 0.9, 2.46 + z, r, r, 32) for r, z in ((0.36, 0.0), (0.5, 0.16), (0.54, 0.6), (0.4, 0.96), (0.3, 1.04), (0.36, 1.16), (0.3, 1.18))], M("yg_h_jar", "#8aa8c4", 0.5))
        K.loft(G, [K.oval(0.3, YB + 0.9, 2.46 + z, r, r, 32) for r, z in ((0.3, 0.0), (0.38, 0.1), (0.38, 0.62), (0.3, 0.72))], M("yg_h_jar2", "#f0b45c", 0.5))
        K.cyl(G, (0.3, YB + 0.9, 3.1), (0, 0, 1), 0.25, 0.26, dark, sides=26)
        G.build()
        hearth(warm)
    # ---------------- 식탁과 의자
    top = Y.wood("top")
    K.rbox("yg_h_tt", (0.0, 5.0, 1.9), (5.0, 3.0, 0.2), top, bevel=0.08)
    for a in (-1, 1):                                                                                  # 가운데로 모은 다리 (앉은 사람 발이 닿지 않게)
        K.rbox("yg_h_tl", (a * 0.95, 5.2, 0.98), (0.34, 1.1, 1.7), dark, bevel=0.09)
        K.rbox("yg_h_tf", (a * 0.95, 5.1, 0.13), (0.52, 2.1, 0.26), dark, bevel=0.09)
    K.rbox("yg_h_ts", (0.0, 5.2, 0.8), (1.8, 0.24, 0.36), light, bevel=0.07)
    Y.chair(1.6, 2.45, 0.0, 0.7, 1.05)
    Y.chair(-1.6, 2.45, 0.0, 0.7)
    # ---------------- 옆벽
    with K.cut((X - 0.3, 0.0, 0.0), (-1.0, 0.0, 0.0)):                                                 # 화면 왼쪽: 옷걸이, 작은 침대
        B = K.Batch("yg_h_left")
        K.wall_open(B, "y", X, -1, YB, YE, CEIL, [], wall)
        B.build()
        B = K.Batch("yg_h_left2")
        B.box((X - 0.02, (YB + YE) / 2, 0.44), (0.24, YE - YB - 0.1, 1.04), mid)
        for y in (-3.4, 1.4, 6.2, 11.0, 15.8, 24.0, 33.0, 42.0):
            B.box((X - 0.08, y, 4.5), (0.44, 0.62, 9.1), dark)
        K.bev(B.build(), 0.05)
        K.rbox("yg_h_peg", (X - 0.12, 3.8, 6.2), (0.34, 3.4, 0.42), light, bevel=0.07)
        G = K.SB("yg_h_pegs")
        for y in (2.7, 3.8, 4.9):
            K.capsule(G, (X - 0.2, y, 6.2), (X - 0.62, y, 6.32), 0.1, dark, 14)
        G.build()
        K.rbox("yg_h_ap", (X - 0.52, 3.8, 4.95), (0.26, 1.5, 2.3), M("yg_h_apron", "#8cc4e4", 0.95, spec=0.05), bevel=0.12, seg=4)
        # 작은 침대 (벽을 따라, y -6..-1.6)
        K.rbox("yg_h_bd", (6.45, -3.9, 0.62), (2.5, 4.9, 0.7), mid, bevel=0.09)
        K.rbox("yg_h_bh", (6.45, -6.4, 1.5), (2.6, 0.36, 2.6), light, bevel=0.14)
        K.rbox("yg_h_bm", (6.45, -3.85, 1.14), (2.2, 4.5, 0.56), M("yg_h_sheet", "#fbf2e2", 0.95, spec=0.05), bevel=0.2, seg=5)
        K.rbox("yg_h_bq", (6.45, -3.0, 1.26), (2.4, 2.9, 0.6), M("yg_h_quilt", "#f3b8a0", 0.95, spec=0.05), bevel=0.24, seg=5)
        K.rbox("yg_h_bp", (6.45, -5.4, 1.62), (1.7, 1.0, 0.5), M("yg_h_pillow", "#ffffff", 0.95, spec=0.05), bevel=0.22, seg=5)
    with K.cut((-X + 0.3, 0.0, 0.0), (1.0, 0.0, 0.0)):                                                # 화면 오른쪽: 현관문
        B = K.Batch("yg_h_right")
        K.wall_open(B, "y", -X, 1, YB, YE, CEIL, [], wall)
        B.build()
        B = K.Batch("yg_h_right2")
        for y0, y1 in ((YB, 6.6), (11.4, YE)):
            B.box((-X + 0.02, (y0 + y1) / 2, 0.44), (0.24, y1 - y0 - 0.1, 1.04), mid)
        for y in (-3.4, 1.4, 6.2, 11.8, 16.4, 24.0, 33.0, 42.0):
            B.box((-X + 0.08, y, 4.5), (0.44, 0.62, 9.1), dark)
        B.box((-X + 0.1, 9.0, 7.4), (0.5, 5.4, 0.6), dark)
        K.bev(B.build(), 0.05)
        K.rbox("yg_h_dr", (-X + 0.12, 9.0, 3.5), (0.4, 4.4, 7.1), light, bevel=0.08)
        for z in (1.7, 5.4):
            K.rbox("yg_h_db", (-X + 0.3, 9.0, z), (0.24, 4.1, 0.5), mid, bevel=0.06)
        G = K.SB("yg_h_dk")
        K.ball(G, (-X + 0.5, 7.5, 3.4), 0.2, 0.2, 0.2, M("yg_h_brass", "#e4b24c", 0.4, spec=0.4), 20, 11)
        G.build()
    # ---------------- 앞 벽 (반대 샷): 긴 선반장과 말린 채소 묶음
    with K.cut((0.0, YF - 1.7, 0.0), (0.0, -1.0, 0.0)):
        B = K.Batch("yg_h_front")
        K.wall_open(B, "x", YF, -1, -X - 0.1, X + 0.1, CEIL + 0.05, [], wall)
        B.build()
        B = K.Batch("yg_h_front2")
        for x in (-7.6, -4.6, 4.6, 7.6):
            B.box((x, YF - 0.08, 4.5), (0.62, 0.44, 9.1), dark)
        B.box((0.0, YF - 0.14, 8.1), (2 * X, 0.46, 0.62), dark)
        K.bev(B.build(), 0.05)
        K.rbox("yg_h_fs", (0.0, YF - 0.76, 1.4), (7.6, 1.4, 2.8), mid, bevel=0.09)
        K.rbox("yg_h_ft", (0.0, YF - 0.8, 2.88), (7.8, 1.62, 0.24), light, bevel=0.07)
        for k in range(4):
            K.rbox("yg_h_fd", (-2.76 + 1.84 * k, YF - 1.5, 1.42), (1.62, 0.2, 2.2), light, bevel=0.07)
        G = K.SB("yg_h_fb")
        for x, s, c in ((-2.6, 0.9, "#e07a62"), (-0.9, 0.8, "#7fb8a4"), (1.0, 0.9, "#f0b45c"), (2.7, 0.8, "#f4ead4")):
            Y.bowl(G, x, YF - 0.86, 3.0, s, c)
        K.cyl(G, (-3.4, YF - 0.62, 6.9), (1, 0, 0), 0.12, 6.8, light, sides=16)
        for x, c, c2 in ((-2.4, "#e8653c", "#6cae52"), (-0.8, "#f6ead2", "#9cc070"), (0.8, "#e8653c", "#6cae52"), (2.4, "#c98ac0", "#9cc070")):
            for dx, dz in ((-0.26, 0.0), (0.26, 0.05), (0.0, -0.42)):
                K.ball(G, (x + dx, YF - 0.62, 6.1 + dz), 0.32, 0.3, 0.42, M("yg_h_veg" + c[1:], c, 0.7), 22, 12)
            K.capsule(G, (x, YF - 0.62, 6.3), (x, YF - 0.62, 6.86), 0.13, M("yg_h_vegs" + c2[1:], c2, 0.8), 16)
        G.build()
    # ---------------- 천장, 들보, 등불
    with K.cut((0.0, 0.0, CEIL + 0.22), (0.0, 0.0, -1.0)):
        B = K.Batch("yg_h_ceil")
        B.box((0.0, (YE + YB - 0.5) / 2, CEIL + 0.25), (2 * X + 17.0, YE - YB + 0.5, 0.5), M("yg_h_ceil", "#c49a6c", 0.9, spec=0.08))
        B.build()
        B = K.Batch("yg_h_beam")
        for q in (-3.4, 1.4, 6.2, 11.0, 15.8, 24.0, 33.0, 42.0):
            B.box((0.0, q, CEIL - 0.2), (2 * X + 0.3, 0.78, 0.8), dark)
        K.bev(B.build(), 0.07)
        G = K.SB("yg_h_lamp")
        lx, ly, lz = 0.0, 1.4, 6.7
        K.cyl(G, (lx, ly, lz + 0.8), (0, 0, 1), 0.07, 1.4, dark, sides=14)
        K.loft(G, [K.oval(lx, ly, lz + z, r, r, 36) for r, z in ((0.62, 0.0), (0.56, 0.2), (0.3, 0.62), (0.1, 0.84))], M("yg_h_shade", "#c96f58", 0.6))
        K.ball(G, (lx, ly, lz - 0.02), 0.36, 0.36, 0.34, K.glow("#ffe2a4", 1.9) if warm else M("yg_h_bulb", "#d4dae8", 0.4), 28, 14)
        G.build()
    # ---------------- 창 밖: 풀밭 언덕과 둥근 나무
    S.plane("yg_h_ground", -200.0, -300.0, 200.0, YB - 0.8, -1.0, M("yg_h_grass", "#7fae62" if warm else "#4f7f7c", 0.95, spec=0.05))
    T = K.SB("yg_h_out")
    for x, y, s in ((3.0, -34.0, 1.1), (11.5, -40.0, 1.3), (-5.0, -42.0, 1.3), (19.0, -52.0, 1.5), (-15.0, -54.0, 1.5)):
        Y.broccoli(T, x, y, -1.0, s, rng, 1 if warm else 2)
    hm = [M("yg_h_hill%d" % i, c, 0.95, spec=0.05) for i, c in enumerate(("#8dbb78", "#7aa886") if warm else ("#5a8a90", "#5c84a0"))]
    for x, y, r, h, i in ((30.0, -120.0, 50.0, 13.0, 0), (-40.0, -130.0, 60.0, 15.0, 0), (0.0, -190.0, 90.0, 28.0, 1)):
        K.ball(T, (x, y, -2.0), r, r * 0.5, h, hm[i], 48, 20)
    T.build(shadows=False)
    # ---------------- 빛
    if warm:
        for x, y, e, z in ((0.3, 3.5, 620.0, 6.6), (0.0, 13.5, 460.0, 6.6), (0.0, 32.0, 460.0, 6.6)):
            K.area((x, y, CEIL - 1.1), "#ffdcae", e, size=z).data.use_shadow = y < 10
        S.point((-4.2, -3.6, 2.6), "#ff9a4c", 210.0, 0.7)
        K.front_fill("#fff0de", 1.0)
        S.sun(0.5, 14.0, 180.0, "#ffe2c0", 20.0, False).data.specular_factor = 0.0
    else:
        for x, y, e, z in ((2.4, 1.0, 420.0, 6.0), (0.0, 13.5, 330.0, 6.6), (0.0, 32.0, 330.0, 6.6)):
            K.area((x, y, CEIL - 1.1), "#c4d4ff", e, size=z).data.use_shadow = y < 10
        K.front_fill("#eceeff", 1.05)
        S.sun(0.45, 14.0, 180.0, "#cfdcff", 20.0, False).data.specular_factor = 0.0


def hearth(warm):
    """돌 화덕: 둥근 돌을 쌓은 몸통, 아치 입구, 위로 좁아지는 굴뚝, 걸린 냄비."""
    cx, y1 = -4.2, YB + 2.5
    st = [M("yg_h_st%d" % i, c, 0.92, spec=0.08) for i, c in enumerate(("#b3a89c", "#a59a90", "#c0b5a6"))]
    dk = M("yg_h_soot", "#3a3034", 0.95, spec=0.03)
    K.rbox("yg_h_hb", (cx, YB + 1.25, 0.5), (4.3, 2.6, 1.04), st[1], bevel=0.14, seg=4)
    for s in (-1, 1):
        for k, z in enumerate((1.42, 2.24, 3.06)):
            K.rbox("yg_h_hs", (cx + s * 1.62, YB + 1.12 + 0.05 * (k % 2), z), (1.0 + 0.08 * (k % 2), 2.24, 0.9), st[(k + (s > 0)) % 3], bevel=0.17, seg=4)
    K.rbox("yg_h_hm", (cx, YB + 1.22, 3.86), (4.6, 2.6, 0.5), Y.wood("light"), bevel=0.1)
    B = K.Batch("yg_h_hk")
    B.box((cx, YB + 0.42, 2.3), (2.5, 0.4, 2.7), dk)
    B.build()
    hood = K.SB("yg_h_hood")
    rb = []
    for w, d, z in ((2.0, 1.02, 4.05), (1.9, 0.98, 4.5), (1.25, 0.72, 6.2), (1.1, 0.66, 7.0), (1.1, 0.66, CEIL + 0.3)):
        ring = []
        for k in range(32):                                                                            # 모서리가 둥근 네모
            a = 2 * math.pi * k / 32
            c, s = math.cos(a), math.sin(a)
            q = (abs(c) ** 5 + abs(s) ** 5) ** -0.2
            ring.append((cx + w * q * c, YB + 0.98 * d + 0.1 + d * q * s, z))
        rb.append(ring)
    K.loft(hood, rb, st[2])
    log = Y.wood("dark")
    for dx, dy, r in ((-0.5, 0.0, 0.0), (0.5, 0.0, 0.0)):
        K.capsule(hood, (cx + dx - 0.55, YB + 1.2 + dx * 0.4, 1.2), (cx + dx + 0.55, YB + 1.6 - dx * 0.4, 1.24), 0.17, log, 16)
    # 냄비 (쇠막대에 걸림)
    pot = M("yg_h_pot", "#5b6170", 0.45, spec=0.4)
    K.capsule(hood, (cx - 1.3, YB + 1.35, 3.3), (cx + 1.3, YB + 1.35, 3.3), 0.07, dk, 14)
    K.capsule(hood, (cx, YB + 1.35, 3.28), (cx, YB + 1.35, 2.95), 0.07, dk, 14)
    K.loft(hood, [K.oval(cx, YB + 1.35, z, r, r, 36) for r, z in ((0.3, 2.12), (0.52, 2.22), (0.6, 2.5), (0.54, 2.78), (0.6, 2.84), (0.58, 2.92), (0.3, 2.99), (0.05, 3.01))], pot)
    hood.build()
    if warm:
        P.fire(cx, YB + 1.55, 1.28, 0.78)

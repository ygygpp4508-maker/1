# -*- coding: utf-8 -*-
"""mu_alley: 24편 저녁 골목, 3년 전 회상 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 평평한 골목 바닥 x -10..10, y -10..45. 빈 무대 [-9..9, -9..12] (앞쪽으로 y 40 까지 비어 있음).
- 뒤: 화면 왼쪽은 벽돌담 (x 1.2..10, y=-10.2, 높이 5.4), 화면 오른쪽 x -6.6..0.8 은 언덕으로 오르는 돌계단, 그 옆 낮은 담.
- 가로등 하나 (4.6,-9.45) (벽돌담 바로 앞, 등 높이 8.6). 그 뒤로 언덕을 따라 층층이 집들.
- 양옆 벽돌담 x=±10 (높이 6.4, y 45 까지, 그림자를 드리우지 않음). y 46 에 뒷담.
룩: mu_alley_dusk.
"""
import math
import random

import mu_kitc as K
import sets as S


def hill(x, y):
    t = max(0.0, -y - 17.0)
    return -0.6 + 25.0 * (1 - math.exp(-t / 42.0)) + 1.6 * math.sin(x * 0.06) * K.ss(t / 30.0)


def house(B, G, x, y, z, w, d, h, wallc, roofc, rng, kind=0):
    """단순한 언덕 집: 몸통 + 두꺼운 지붕 + 따뜻한 창."""
    wm, rm = K.M("mu_hs_" + wallc[1:], wallc, 0.9, spec=0.1), K.M("mu_rf_" + roofc[1:], roofc, 0.85, spec=0.1)
    fr = K.M("mu_hs_frame", "#fbf0dc", 0.6)
    B.box((x, y, z + h / 2 - 2.0), (w, d, h + 4.0), wm)
    if kind == 0:                                                                   # 박공 지붕 (삼각기둥, 처마 나옴)
        vs, fs = B.parts.setdefault(rm, ([], []))
        o, a, b, t = len(vs), w / 2 + 0.6, d / 2 + 0.6, h * 0.42 + 0.8
        z1 = z + h - 0.1
        vs += [(x - a, y - b, z1), (x + a, y - b, z1), (x + a, y + b, z1), (x - a, y + b, z1),
               (x - a, y - b, z1 + 0.4), (x + a, y - b, z1 + 0.4), (x + a, y + b, z1 + 0.4), (x - a, y + b, z1 + 0.4), (x, y - b, z1 + t), (x, y + b, z1 + t)]
        fs += [tuple(o + i for i in f) for f in ((0, 3, 2, 1), (0, 1, 5, 4), (4, 5, 8), (2, 3, 7, 6), (6, 7, 9), (1, 2, 6, 5), (3, 0, 4, 7), (5, 6, 9, 8), (7, 4, 8, 9))]
    else:                                                                           # 평지붕 + 난간 턱 + 물탱크
        B.box((x, y, z + h + 0.2), (w + 0.7, d + 0.7, 0.7), rm)
        K.cyl(B, (x + w * 0.22, y, z + h + 0.4), (0, 0, 1), 0.95, 1.7, K.M("mu_hs_tank", "#5c9ac4", 0.6), sides=24)
    n = 2 if w > 5.2 else 1
    for k in range(n):
        wx = x + (k - (n - 1) / 2) * w * 0.44
        on = rng.random() < 0.7
        B.box((wx, y + d / 2 + 0.02, z + h * 0.56), (1.9, 0.24, 1.9), fr)
        B.box((wx, y + d / 2 + 0.1, z + h * 0.56), (1.4, 0.24, 1.4), K.glow("#ffd27c", 1.7) if on else K.M("mu_hs_win", "#6f7ea8", 0.4))


def build(rng, lk):
    rng = random.Random(2411)
    bx = K.brick_mat("mu_al_brick", ("#b9694e", "#c0745a", "#ab5e48"), "#d6ab92")
    by = K.brick_mat("mu_al_bricky", ("#b9694e", "#c0745a", "#ab5e48"), "#d6ab92", axis="y")
    cap = K.M("mu_al_cap", "#dcc8b0", 0.85)
    stone, stone2 = K.M("mu_al_stone", "#c4b2a4", 0.9), K.M("mu_al_stone2", "#b5a396", 0.9)
    F = K.Batch("mu_al_floor")
    F.box((0.0, 17.5, -0.5), (21.4, 56.4, 1.0), K.tile_mat("mu_al_floor", "#bba89c", "#b2a094", "#a08e84", 4.0, "xy", 0.14, (0.0, 0.0), 0.9))
    F.build()
    # ---------------- 뒤 벽돌담, 계단, 낮은 담
    B = K.Batch("mu_al_wall")
    B.box((5.9, -10.6, 2.6), (9.4, 0.8, 5.8), bx)
    B.box((-8.7, -10.6, 1.5), (4.2, 0.8, 3.6), bx)
    B.build()
    K.rbox("mu_al_cap", (5.9, -10.6, 5.6), (9.8, 1.2, 0.42), cap, bevel=0.1)
    K.rbox("mu_al_cap", (-8.7, -10.6, 3.4), (4.6, 1.2, 0.42), cap, bevel=0.1)
    for i in range(16):                                                             # 돌계단 (한 단 0.5, 폭 7.2)
        K.rbox("mu_al_st", (-2.9, -10.75 - i * 1.05 - 0.65, 0.25 + i * 0.5 - 1.5), (7.3 + 0.1 * (i % 2), 1.3, 3.5), (stone, stone2)[i % 2], bevel=0.07)
    for x in (-6.75, 0.95):                                                          # 계단 옆 비스듬한 난간벽
        me = K.C.profile("mu_al_sw", [(0.0, -1.0), (0.0, 1.5), (17.5, 9.9), (17.5, -1.0)], 0.6, cap, bevel=0.1, loc=(x, -10.5, 0.0), rot=(0.0, 0.0, math.radians(-90)))
    # 담에 붙은 나무 대문
    K.rbox("mu_al_gf", (7.9, -10.2, 2.35), (3.2, 0.5, 4.9), cap, bevel=0.1)
    K.rbox("mu_al_g", (7.9, -10.02, 2.2), (2.6, 0.36, 4.4), K.M("mu_al_gate", "#4f8f8a", 0.6), bevel=0.08)
    for z in (1.3, 3.2):
        K.rbox("mu_al_gp", (7.9, -9.86, z), (2.0, 0.2, 1.45), K.M("mu_al_gate2", "#62a49c", 0.6), bevel=0.07)
    # ---------------- 양옆 담 (그림자 없음), 뒷담
    for s in (-1, 1):
        with K.cut((s * 10.1, 0.0, 0.0), (-s * 1.0, 0.0, 0.0)):
            B = K.Batch("mu_al_side")
            B.box((s * 10.5, 17.6, 3.0), (0.9, 56.6, 7.0), by)
            for o in B.build():
                o.visible_shadow = False
            K.rbox("mu_al_capy", (s * 10.5, 17.6, 6.6), (1.35, 57.0, 0.42), cap, bevel=0.1).visible_shadow = False
    with K.cut((0.0, 45.3, 0.0), (0.0, -1.0, 0.0)):
        B = K.Batch("mu_al_end")
        B.box((0.0, 45.7, 3.0), (20.0, 0.8, 6.9), bx)
        for o in B.build():
            o.visible_shadow = False
    # ---------------- 가로등
    G = K.SB("mu_al_lamp")
    pm = K.M("mu_al_post", "#3e4a5c", 0.45)
    lx, ly = 4.6, -9.45
    K.loft(G, [K.oval(lx, ly, z, r, r, 28) for r, z in ((0.5, -0.05), (0.5, 0.35), (0.3, 0.7), (0.2, 1.0), (0.17, 8.9), (0.05, 9.0))], pm)
    K.capsule(G, (lx, ly, 8.75), (lx - 1.5, ly + 0.9, 9.0), 0.15, pm, 16)
    hx, hy = lx - 1.5, ly + 0.9
    K.loft(G, [K.oval(hx, hy, z, r, r, 32) for r, z in ((0.85, 8.6), (0.8, 8.75), (0.35, 9.15), (0.1, 9.2))], pm)
    K.ball(G, (hx, hy, 8.56), 0.6, 0.6, 0.46, K.glow("#ffdf98", 4.5), 28, 15)
    # 화분들
    K.pot_plant(G, 2.6, -9.5, 0.62, rng, pot="#d9825a")
    K.pot_plant(G, 6.0, -9.45, 0.5, rng, pot="#e6d2b0")
    K.pot_plant(G, -7.8, -9.5, 0.7, rng, pot="#7fa6b8")
    G.build()
    K.rbox("mu_al_crate", (-9.0, -7.4, 0.7), (1.5, 1.7, 1.45), K.M("mu_al_crate", "#c08a54", 0.8), bevel=0.1)
    # ---------------- 언덕과 집
    K.grid_mesh("mu_al_hill", K.steps((-300, -80, 22), (-80, 80, 4), (80, 300, 22)), K.steps((-260, -120, 20), (-120, -11.3, 3.3)), hill, K.C.noise("mu_al_hill", "#8f9a68", "#84905f", scale=0.12, rough=0.95))
    B, G = K.Batch("mu_al_house"), K.SB("mu_al_tree")
    walls = ("#f2dcb8", "#e8b89a", "#cfd6d4", "#f0c98c", "#d9a6a0", "#e6e0cc")
    roofs = ("#a8503f", "#4f7486", "#8a5a48", "#c06a44", "#5d7a6a")
    leaf = [K.M("mu_al_leaf%d" % i, c, 0.9, spec=0.08) for i, c in enumerate(("#7f9a56", "#6d8a50", "#93a65e"))]
    i = 0
    for row, (y, z_n) in enumerate(((-25.0, 9), (-35.0, 10), (-46.0, 11), (-58.0, 12), (-72.0, 14))):
        for k in range(z_n):
            x = (k - (z_n - 1) / 2) * 9.0 + (4.2 if row % 2 else 0.0) + rng.uniform(-0.7, 0.7)
            if row == 0 and -9.5 < x < 3.8:                                       # 계단 위 자리는 비움
                continue
            w, h = rng.uniform(5.4, 7.0), rng.uniform(4.6, 6.4)
            z = hill(x, y + 3.0)
            house(B, G, x, y, z, w, 5.6, h, walls[i % 6], roofs[(i * 3 + row) % 5], rng, 1 if i % 4 == 2 else 0)
            i += 1
            if k % 2 == 0:
                r = rng.uniform(1.5, 2.1)
                tx = x + w / 2 + 1.3
                K.ball(G, (tx, y + 3.6, hill(tx, y + 3.6) + r * 0.8), r, r, r * 1.05, leaf[i % 3], 20, 12)
    for (x, y, r) in ((-9.2, -14.5, 1.9), (-11.5, -17.0, 2.4), (3.6, -15.0, 2.0), (6.8, -14.6, 1.7), (10.5, -16.0, 2.5)):
        K.ball(G, (x, y, max(hill(x, y), 0.0) + r * 1.3), r, r, r * 1.15, leaf[int(r * 10) % 3], 24, 14)
        K.cyl(G, (x, y, hill(x, y) - 0.5), (0, 0, 1), 0.3, r * 1.4 + 0.8, K.M("mu_al_bark", "#7a5a46", 0.9), sides=14)
    B.build()
    G.build()
    # ---------------- 빛
    K.front_fill("#ffe2c8", 0.55)
    K.light((hx, hy + 0.3, 7.7), "#ffcf80", 420.0, 0.5)
    K.area((0.0, 16.0, 13.0), "#ffd8bc", 900.0, size=16.0)

# -*- coding: utf-8 -*-
"""mu_deck: 24편 여객선 갑판 / 구조선 갑판 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 나무 바닥 x -10..10, y -10..46. 뒤 난간 y=-9.75 (x -10..5.4), 오른쪽 난간 x=-9.75. 난간 높이 3.3.
- 화면 왼쪽 뒤에 흰 선실 (x 5.6..10, y -10..-5.2, 높이 8.6, 둥근 창 + 구명환), 이어서 왼쪽 벽 x=9.3 이 y 44 까지.
- 앞쪽 끝 y=46 에 조타실 벽 (반대 샷 배경, 카메라가 뒤로 가면 숨음).
- 빈 무대 [-8.6..8.4, -4.4..40], 난간 앞까지 쓰려면 x -8.6..4.8, y -9.
- 바다 면 z=-7 (폭풍 때 파도 마루 약 -2), 48프레임 반복.
룩: mu_deck_storm / mu_deck_day.
"""
import math

import mu_kitc as K
import sets as S

X, YB, YE = 10.0, -10.0, 46.0


def rail(B, p, q, m, step=2.55):
    """굵은 흰 난간: 기둥 + 가로대 3줄 (모두 둥근 관)."""
    L = math.hypot(q[0] - p[0], q[1] - p[1])
    d = ((q[0] - p[0]) / L, (q[1] - p[1]) / L, 0.0)
    n = max(1, int(round(L / step)))
    for i in range(n + 1):
        x, y = p[0] + d[0] * L * i / n, p[1] + d[1] * L * i / n
        K.cyl(B, (x, y, 0.3), (0, 0, 1), 0.17, 2.95, m, sides=18)
        K.ball(B, (x, y, 3.28), 0.25, 0.25, 0.25, m, 18, 10)
    for z, r in ((3.2, 0.2), (2.2, 0.13), (1.3, 0.13)):
        K.cyl(B, (p[0], p[1], z), d, r, L, m, sides=18)


def build(rng, lk):
    storm = lk.get("sea") == "storm"
    white = K.M("mu_dk_white", "#f6f5f0", 0.5)
    trim = K.M("mu_dk_trim", "#2f6fa8", 0.5)
    gold = K.M("mu_dk_brass", "#d4a846", 0.35, spec=0.6)
    grey = K.M("mu_dk_grey", "#8c98a6", 0.5, spec=0.4)
    deck = K.planks("mu_dk_floor", ("#c99a64", "#bf8e58", "#d2a672"), 1.6, 0.5 if storm else 0.6, seam="#96683e")
    K.ocean("mu_dk_sea_" + lk.get("sea", "day"), -7.0,
            ("#24446a", "#1f5570", "#4d8f9c", "#dcecf0") if storm else ("#3f8fd4", "#2fa3cc", "#7fd8da", "#ffffff"),
            2.9 if storm else 0.8, (0.95, 1.25) if storm else (1.12, 1.32))
    # ---------------- 갑판과 선체
    B = K.Batch("mu_dk_floor")
    B.box((0.0, (YB + YE) / 2 + 0.1, -0.4), (2 * X - 0.1, YE - YB - 0.2, 0.8), deck)
    B.build()
    B = K.Batch("mu_dk_hull")
    B.box((0.0, (YB + YE) / 2, -7.0), (2 * X + 0.7, YE - YB + 0.7, 12.6), white)               # 갑판 바로 아래 선체 (윗면 -0.7)
    B.box((0.0, (YB + YE) / 2, -1.9), (2 * X + 1.1, YE - YB + 1.1, 1.3), trim)
    for (c, s) in (((0.0, YB + 0.05, -0.15), (2 * X + 0.9, 0.7, 1.3)), ((-X - 0.05 + 0.1, (YB + YE) / 2, -0.2), (0.86, YE - YB, 1.28))):
        B.box(c, s, white)                                                                        # 난간 밑 턱
    K.bev(B.build(), 0.08)
    # ---------------- 난간
    G = K.Batch("mu_dk_rail")
    rail(G, (-9.75, -9.75), (5.4, -9.75), white)
    rail(G, (-9.75, -9.75 + 2.55), (-9.75, 44.0), white)
    K.smooth(G.build())
    G = K.Batch("mu_dk_rail2")                                                                  # 모서리 잇는 관
    for z, r in ((3.2, 0.2), (2.2, 0.13), (1.3, 0.13)):
        K.cyl(G, (-9.75, -9.75, z), (0, 1, 0), r - 0.04, 2.6, white, sides=18)
    K.smooth(G.build())
    # ---------------- 선실 (왼쪽 뒤 튀어나온 방 + 왼쪽 벽)
    with K.cut((9.6, 0.0, 0.0), (-1.0, 0.0, 0.0)):
        K.rbox("mu_dk_cab", (9.0, -7.6, 4.2), (6.8, 4.8, 8.8), white, bevel=0.3, seg=4)
        K.rbox("mu_dk_cabr", (9.0, -7.5, 8.75), (7.7, 5.7, 0.5), trim, bevel=0.16)
        K.rbox("mu_dk_side", (11.4, 19.9, 4.2), (4.2, 50.6, 8.7), white, bevel=0.2)
        K.rbox("mu_dk_sider", (11.4, 20.6, 8.7), (5.1, 50.4, 0.46), trim, bevel=0.14)
        F = K.Batch("mu_dk_cabf")
        F.box((9.0, -7.6, 0.45), (7.04, 5.04, 1.1), trim)                                        # 밑단 파란 띠
        F.box((11.4, 20.2, 0.43), (4.44, 50.6, 1.04), trim)
        K.bev(F.build(), 0.05)
        P = K.Batch("mu_dk_port")
        K.porthole(P, 7.5, -5.2, 5.9, 0.85, "y", 1, storm, gold)
        for y in (0.5, 6.5, 18.5, 24.5, 36.5):
            K.porthole(P, 9.3, y, 5.2, 0.85, "x", -1, storm, gold)
        K.smooth(P.build())
        K.rbox("mu_dk_door", (9.28, 12.5, 3.1), (0.3, 3.0, 5.9), trim, bevel=0.12)
        K.rbox("mu_dk_door2", (9.14, 12.5, 3.1), (0.2, 2.3, 5.2), K.M("mu_dk_doorin", "#4688c0", 0.5), bevel=0.08)
        G = K.SB("mu_dk_buoy")
        K.lifebuoy(G, (7.5, -4.92, 2.95), "y")
        K.lifebuoy(G, (9.02, 3.5, 3.4), "x")
        K.weld(G.build())
        G = K.SB("mu_dk_bits1")
        K.ball(G, (8.95, 11.6, 3.1), 0.2, 0.2, 0.2, gold, 16, 10)
        K.capsule(G, (7.5, -5.3, 7.55), (7.5, -4.62, 7.55), 0.16, grey, 16)                       # 선실 등
        K.ball(G, (7.5, -4.5, 7.42), 0.36, 0.36, 0.4, K.glow("#ffe2a4", 4.0) if storm else K.M("mu_dk_lampoff", "#fff3d2", 0.4), 24, 14)
        G.build()
    G = K.SB("mu_dk_buoy2")
    K.lifebuoy(G, (-3.38, -9.22, 2.2), "y")
    K.lifebuoy(G, (-9.22, 4.3, 2.2), "x")
    K.weld(G.build())
    # ---------------- 갑판 소품: 오른쪽 뒤 구석 상자 + 밧줄 기둥
    K.rbox("mu_dk_chest", (-7.7, -7.9, 0.85), (2.5, 1.7, 1.75), K.M("mu_dk_chest", "#f0a23c", 0.55), bevel=0.14)
    K.rbox("mu_dk_chestl", (-7.7, -7.9, 1.8), (2.75, 1.95, 0.34), K.M("mu_dk_chest2", "#f8bc5c", 0.5), bevel=0.12)
    G = K.SB("mu_dk_boll")
    for x in (2.9, 4.1):
        K.loft(G, [K.oval(x, -8.3, z, r, r, 28) for r, z in ((0.34, -0.05), (0.32, 0.95), (0.46, 1.05), (0.46, 1.25), (0.3, 1.36))], grey)
    rope = K.M("mu_dk_rope", "#e2c48c", 0.9)
    for k in range(3):                                                                              # 감아 둔 굵은 밧줄 (겹쳐 쌓은 고리)
        R, z = 0.46, 0.22 + k * 0.27
        K.loft(G, [K.oval(2.9, -8.3, z + 0.17 * math.sin(a), R + 0.17 * math.cos(a), R + 0.17 * math.cos(a), 28) for a in [i * math.pi / 5 - math.pi / 2 for i in range(6)]], rope)
    G.build()
    # ---------------- 반대쪽 끝 조타실 벽
    with K.cut((0.0, YE - 0.6, 0.0), (0.0, -1.0, 0.0)):
        K.rbox("mu_dk_br", (0.0, YE + 1.2, 7.0), (24.0, 3.6, 14.4), white, bevel=0.3, seg=4)
        K.rbox("mu_dk_brt", (0.0, YE + 1.1, 14.3), (25.2, 4.8, 0.7), trim, bevel=0.2)
        for k in range(4):
            K.rbox("mu_dk_brw", (-7.2 + k * 4.8, YE - 0.62, 10.2), (3.7, 0.24, 2.7), K.glow("#ffe0a0", 1.8) if storm else K.M("mu_dk_glass", "#5d93b8", 0.25, spec=0.6), bevel=0.1)
        P = K.Batch("mu_dk_port2")
        for x in (-6.0, 0.0, 6.0):
            K.porthole(P, x, YE - 0.6, 4.6, 0.9, "y", -1, storm, gold)
        K.smooth(P.build())
    # ---------------- 빛
    if storm:
        K.front_fill("#dfe6ff", 0.95)
        K.light((7.2, -3.6, 7.0), "#ffd08a", 260.0, 0.6)
        K.area((0.0, 14.0, 13.0), "#d4e0ff", 1100.0, size=16.0)
    else:
        K.front_fill("#fff4e4", 0.5)

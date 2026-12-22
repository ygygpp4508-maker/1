# -*- coding: utf-8 -*-
"""nw_top: 25편 시계탑 꼭대기 방 (engine_ext 2026-12, 전부 직접 모델링, 글씨·숫자 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 뒤 벽 y=-8 에 안쪽에서 본 둥근 시계판: 가운데 (0,-8,7.4) 반지름 5.4, 밝은 유리, 굵은 바늘.
  화면에서 5시 58분으로 읽히는 방향 (HOUR, MINUTE 상수).
- 나무 바닥 z=0 [-8..8, -6..14] 비움 (바닥은 y 45 까지 이어짐). 톱니 5개는 y -7.4..-6.2 와 옆벽 x -8.6.
- 룩 nw_top_dusk_hole: 바닥 [-4..4, -4..4] 가 뚫려 아래로 어두운 통로 (nw_floor_break 소품 8x8 을 (0,0,0) 에 놓을 때).
- 상자: (6.6,-3.6), (-6.9,-3.4). 벽 x ±9, 천장 15.5, 앞 벽 y=15 (카메라가 밖이면 숨음).
룩: nw_top_dusk / nw_top_dusk_hole. 톱니는 48프레임 반복.
"""
import math
import random

import nw_kitb as K
import sets as S

X, YB, YF, YE, CEIL = 9.0, -8.0, 15.0, 45.0, 15.5
CZ, R = 7.4, 5.4
HOUR, MINUTE = 5, 58


def round_wall(m):
    """둥근 구멍이 뚫린 뒤 벽 한 장 (구멍 옆면 포함)."""
    n = 96
    hw, z0, z1 = X + 0.5, -0.3, CEIL + 0.3

    def edge(a):
        c, s = math.cos(a), math.sin(a)
        t = min(hw / abs(c) if abs(c) > 1e-6 else 1e9, ((z1 - CZ) if s > 0 else (CZ - z0)) / abs(s) if abs(s) > 1e-6 else 1e9)
        return c * t, s * t
    ang = sorted(set([2 * math.pi * k / n for k in range(n)] + [math.atan2(b, a) % (2 * math.pi) for a in (-hw, hw) for b in (z1 - CZ, z0 - CZ)]))
    n = len(ang)
    P = [[(R * math.cos(a), YB - 1.0, CZ + R * math.sin(a)) for a in ang + ang[:1]],
         [(R * math.cos(a), YB, CZ + R * math.sin(a)) for a in ang + ang[:1]],
         [(edge(a)[0], YB, CZ + edge(a)[1]) for a in ang + ang[:1]]]
    ob = K.uv_grid("nw_tp_back", P, [[(p[0], p[2]) for p in r] for r in P], m, smooth_=False)
    return ob


def hand(alpha, L, tail, w, y, m):
    """화면에서 시계 방향 alpha(도)를 가리키는 바늘."""
    a = math.radians(alpha)
    c = (L - tail) / 2
    K.rbox("nw_tp_hand", (-math.sin(a) * c, y, CZ + math.cos(a) * c), (w, 0.2, L + tail), m, bevel=0.07, rot=(0.0, -a, 0.0))
    K.rbox("nw_tp_tip", (-math.sin(a) * (L - 0.1), y, CZ + math.cos(a) * (L - 0.1)), (w * 1.05, 0.28, w * 1.05), m, bevel=0.06, rot=(0.0, -a + math.pi / 4, 0.0))


def build(rng, lk):
    rng = random.Random(2504)
    hole = bool(lk.get("hole"))
    stone = K.uv_brick("nw_tp_stone", ("#a88c84", "#9c8078", "#b4988c"), "#7c645f", 3.0, 1.5, 0.12)
    beam = K.M("nw_tp_beam", "#7c5236", 0.7)
    iron = K.M("nw_tp_iron", "#4a4456", 0.45, spec=0.5)
    brass = K.M("nw_tp_brass", "#cf9a48", 0.4, spec=0.6)
    copper = K.M("nw_tp_copper", "#b8704c", 0.45, spec=0.5)
    fl = K.planks("nw_tp_floor", ("#b07e54", "#a6744a", "#ba8a5e"), 1.6, 0.6)
    # ---------------- 바닥
    F = K.Batch("nw_tp_floor")
    y0 = YB - 0.9
    if hole:
        for (a, b, c, d) in ((-X - 0.5, -4.0, y0, YE), (4.0, X + 0.5, y0, YE), (-4.0, 4.0, y0, -4.0), (-4.0, 4.0, 4.0, YE)):
            F.box(((a + b) / 2, (c + d) / 2, -0.4), (b - a, d - c, 0.8), fl)
        dk = K.M("nw_tp_shaft", "#5c4660", 0.95, spec=0.05)
        for s in (-1, 1):
            F.box((s * 4.55, 0.0, -9.9), (0.7, 9.8, 18.0), dk)
            F.box((0.0, s * 4.55, -9.95), (8.4, 0.7, 18.1), dk)
        F.box((0.0, 0.0, -19.2), (9.8, 9.8, 0.6), K.M("nw_tp_deep", "#2c2238", 0.95, spec=0.0))
        for s in (-1, 1):                                                             # 부러진 들보
            F.box((s * 2.2, -3.3, -1.45), (0.7, 1.9, 0.8), beam, s * 5)
            F.box((s * 1.8, 3.5, -1.45), (0.7, 1.5, 0.8), beam, -s * 6)
    else:
        F.box((0.0, (YE + y0) / 2, -0.5), (2 * X + 1.0, YE - y0, 1.0), fl)
    F.build()
    # ---------------- 뒤 벽 + 시계판
    with K.cut((0.0, YB + 0.3, 0.0), (0.0, 1.0, 0.0)):
        round_wall(stone)
        G = K.SB("nw_tp_rim")
        seg = 96
        for (ra, rb, ya, yb, m) in ((R - 0.34, R + 0.5, YB - 0.1, YB + 0.42, brass),):
            rings = [[(r * math.cos(2 * math.pi * k / seg), y, CZ + r * math.sin(2 * math.pi * k / seg)) for k in range(seg)]
                     for r, y in ((rb, ya), (rb, yb - 0.12), (rb - 0.12, yb), (ra + 0.12, yb), (ra, yb - 0.12), (ra, ya - 0.6))]
            K.loft(G, rings, m, False, False)
        K.smooth(G.build(), 50)
        G = K.SB("nw_tp_glass")
        K.cyl(G, (0.0, YB - 0.7, CZ), (0, 1, 0), R - 0.1, 0.2, K.glow("#ffc888", 1.0), sides=96)
        K.cyl(G, (0.0, YB - 0.7, CZ), (0, 1, 0), 3.5, 0.28, K.glow("#ffdca4", 1.06), sides=96)
        K.smooth(G.build(shadows=False))
        for k in range(12):                                                         # 굵은 눈금 (숫자 없음)
            a = math.pi * k / 6
            big = k % 3 == 0
            r = 4.32 if big else 4.46
            K.rbox("nw_tp_tick", (math.sin(a) * r, YB - 0.36, CZ + math.cos(a) * r), (0.5 if big else 0.3, 0.2, 1.0 if big else 0.66), iron, bevel=0.05, rot=(0.0, a, 0.0))
        hand(360.0 * MINUTE / 60, 4.1, 1.0, 0.36, YB - 0.02, iron)
        hand(360.0 * (HOUR + MINUTE / 60.0) / 12, 2.7, 0.8, 0.56, YB - 0.24, iron)
        G = K.SB("nw_tp_hub")
        K.cyl(G, (0.0, YB - 0.5, CZ), (0, 1, 0), 0.62, 0.8, brass, sides=40)
        K.smooth(G.build())
    # ---------------- 톱니 (맞물린 두 쌍 + 옆벽 하나)
    y = -6.85
    a1 = math.radians(97)
    (bx, bz), bp = K.mesh_pair((7.0, 3.5), 24, 10, a1)
    K.gear("nw_tp_g1", (7.0, y, 3.5), 24, brass, phase=a1, spin=2, spokes=6)
    K.gear("nw_tp_g2", (bx, y, bz), 10, copper, phase=bp, spin=-2, spokes=4)
    a2 = math.radians(86)
    (dx, dz), dp = K.mesh_pair((-7.1, 2.8), 16, 12, a2)
    K.gear("nw_tp_g3", (-7.1, y, 2.8), 16, copper, phase=a2, spin=-2, spokes=5)
    K.gear("nw_tp_g4", (dx, y, dz), 12, brass, phase=dp, spin=2, spokes=4)
    A = K.SB("nw_tp_axle")                                                            # 톱니를 벽에 잇는 굵은 축
    for (x, z) in ((7.0, 3.5), (bx, bz), (-7.1, 2.8), (dx, dz)):
        K.cyl(A, (x, YB - 0.2, z), (0, 1, 0), 0.24, 1.2, iron, sides=20)
    K.smooth(A.build())
    # ---------------- 옆 벽
    for s in (-1, 1):
        with K.cut((s * (X - 0.3), 0.0, 0.0), (-float(s), 0.0, 0.0)):
            ys, zs = (YB - 0.1, YE), (-0.3, CEIL + 0.3)
            P = [[(s * X, yy, z) for yy in ys] for z in zs]
            K.uv_grid("nw_tp_side", P, [[(p[1], p[2]) for p in r] for r in P], stone, smooth_=False)
            for yy in (-1.4, 8.6, 18.6, 28.6, 38.6):                                    # 기둥과 비스듬한 버팀목
                K.rbox("nw_tp_post", (s * (X - 0.35), yy, CEIL / 2), (0.9, 1.0, CEIL + 0.4), beam, bevel=0.08)
                K.rbox("nw_tp_brace", (s * (X - 1.7), yy, CEIL - 2.3), (0.6, 0.7, 4.4), beam, bevel=0.07, rot=(0.0, s * math.radians(45), 0.0))
            if s < 0:
                K.gear("nw_tp_g5", (-X + 0.75, 3.6, 7.2), 24, copper, axis="x", spin=1, spokes=6)
                A = K.SB("nw_tp_axle2")
                K.cyl(A, (-X - 0.1, 3.6, 7.2), (1, 0, 0), 0.3, 0.8, iron, sides=20)
                K.smooth(A.build())
    # ---------------- 앞 벽 (반대 샷): 문
    with K.cut((0.0, YF - 0.3, 0.0), (0.0, -1.0, 0.0)):
        P = [[(xx, YF, z) for xx in (-X - 0.1, X + 0.1)] for z in (-0.3, CEIL + 0.3)]
        K.uv_grid("nw_tp_front", P, [[(p[0], p[2]) for p in r] for r in P], stone, smooth_=False)
        K.rbox("nw_tp_df", (0.0, YF - 0.1, 3.9), (4.8, 0.5, 8.0), beam, bevel=0.1)
        K.rbox("nw_tp_d", (0.0, YF - 0.26, 3.7), (3.9, 0.36, 7.3), K.M("nw_tp_door", "#a4683c", 0.6), bevel=0.08)
        for z in (1.6, 5.6):
            K.rbox("nw_tp_dh", (0.0, YF - 0.46, z), (3.6, 0.2, 0.4), iron, bevel=0.06)
    # ---------------- 천장 + 들보
    with K.cut((0.0, 0.0, CEIL + 0.22), (0.0, 0.0, -1.0)):
        B = K.Batch("nw_tp_ceil")
        B.box((0.0, (YE + YB - 0.5) / 2, CEIL + 0.25), (2 * X + 1.0, YE - YB + 0.5, 0.5), K.planks("nw_tp_ceil", ("#8a5e40", "#80563a", "#946848"), 1.8, 0.8, axis="y"))
        B.build()
        for yy in (-1.4, 8.6, 18.6, 28.6, 38.6):
            K.rbox("nw_tp_cb", (0.0, yy, CEIL - 0.5), (2 * X + 0.3, 0.86, 1.0), beam, bevel=0.08)
    # ---------------- 상자와 등불
    c1, c2 = K.M("nw_tp_cr1", "#c08c56", 0.7), K.M("nw_tp_cr2", "#8f6038", 0.7)
    for (x, yy, z, s, yaw) in ((6.7, -3.7, 0.0, 2.2, 8), (6.75, -3.75, 2.2, 1.5, -10), (6.9, -1.4 + 0.3, 0.0, 1.5, 14), (-7.0, -3.5, 0.0, 1.9, -8)):
        K.rbox("nw_tp_cr", (x, yy, z + s / 2), (s, s, s), c1, bevel=0.06, yaw=yaw)
        for q in (0.12, 0.88):
            K.rbox("nw_tp_crb", (x, yy, z + s * q), (s + 0.16, s + 0.16, s * 0.17), c2, bevel=0.05, yaw=yaw)
    G = K.SB("nw_tp_lan")
    K.cyl(G, (-7.0, -3.5, 1.96), (0, 0, 1), 0.42, 0.16, iron, sides=28)
    K.ball(G, (-7.0, -3.5, 2.5), 0.34, 0.34, 0.42, K.glow("#ffd890", 2.2), 24, 14)
    K.cyl(G, (-7.0, -3.5, 2.86), (0, 0, 1), 0.42, 0.26, iron, sides=28, r1=0.16)
    K.smooth(G.build(shadows=False))
    K.light((-6.6, -2.9, 2.9), "#ffc070", 90.0, 0.5)
    # ---------------- 빛
    K.area((0.0, 4.0, CEIL - 0.7), "#ffdcc0", 900.0, size=9.0).data.use_shadow = True
    K.area((0.0, YB + 1.4, CZ), "#ffb878", 420.0, size=8.0, rot=(math.radians(90), 0.0, 0.0))
    for yy in (18.0, 33.0):
        K.area((0.0, yy, CEIL - 0.7), "#e8c8c8", 700.0, size=9.0)
    if hole:
        K.light((0.0, 0.0, -5.0), "#c89ad0", 260.0, 1.0)
    K.front_fill("#ffe4d4", 0.95)

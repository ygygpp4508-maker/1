# -*- coding: utf-8 -*-
"""mg_stairs: 32편 복도 끝 넓은 계단 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 계단 12단, 폭 9 (x -4.5..4.5), 한 단 높이 0.5, 깊이 1.0. k번째 단(1..12): 윗면 z 0.5k, y -(4+k)..-(3+k).
- 계단참 z 6, y -22..-15, x -8.6..8.6. 뒤 벽 y -22 에 큰 창 셋. 햇살이 창으로 들어와 계단과 바닥에 떨어짐.
- 앞 바닥 z 0, x -8.6..8.6, y -3.5..36, 비어 있음. 천장 17. 카메라 뒤(y 38)는 현관문.
룩: mg_stairs_day
"""
import math
import random

import gp_kitb as G
import mg_kitb as W
import sets as S

X, YB, YE, CEIL, N = 9.0, -22.0, 38.0, 17.0, 12


def step(k):
    """k번째 단 (1..12): (가운데 y, 윗면 z)."""
    return -(3.5 + k), 0.5 * k


def stairs(m):
    B, T = W.Batch("mg_s_body"), W.Batch("mg_s_tread")
    rise = W.M("mg_riser", "#f6eedd", 0.88, spec=0.08)
    for k in range(1, N + 1):
        y, z = step(k)
        T.box((0.0, y + 0.06, z - 0.11), (9.0, 1.16, 0.22), m["wood"])
        if k < N:
            B.box((0.0, y - 0.05, (z - 0.2 - 0.3) / 2), (8.9, 0.98, z - 0.2 + 0.3), rise)
    W.bev(T.build(), 0.05)
    B.build()
    sl = 0.5
    for s in (-1, 1):                                                                                        # 두꺼운 옆 난간 벽 + 꿀빛 손잡이
        d = W.Shape()
        y0, y1 = -4.2, -15.7
        zt = lambda y: (-y - 3.5) * sl + 1.7                                                                 # noqa: E731
        d.prism([(y1, -0.2), (y0, -0.2), (y0, zt(y0)), (y1, zt(y1))], -0.3, 0.3, m["wall"], bevel=0.0)
        ob = S._link(__import__("bpy").data.objects.new("mg_s_side", d.done("mg_s_side")))
        ob.location, ob.rotation_euler = (s * 4.86, 0.0, 0.0), (0.0, 0.0, math.pi / 2)
        R = W.Batch("mg_s_rail")
        G.beam(R, (s * 4.86, y0 + 0.2, zt(y0 + 0.2) + 0.1), (s * 4.86, y1 - 0.1, zt(y1 - 0.1) + 0.1), 0.92, 0.38, m["rail"])
        R.box((s * 4.86, -4.1, 1.35), (1.1, 1.1, 3.0), m["moss"])
        R.box((s * 4.86, -15.75, 7.1), (1.1, 1.1, 4.4), m["moss"])
        R.box((s * 6.95, -15.6, 7.0), (3.3, 0.5, 2.2), m["wall"])                                            # 계단참 앞 난간
        R.box((s * 6.95, -15.6, 8.2), (3.3, 0.86, 0.36), m["rail"])
        W.bev(R.build(), 0.09, 3)
        K = W.SB("mg_s_knob")
        for y, z in ((-4.1, 3.2), (-15.75, 9.62)):
            W.ball(K, (s * 4.86, y, z), 0.56, 0.56, 0.52, W.M("mg_knob", W.GOLD, 0.5, spec=0.3), 30, 17)
        K.build()


def build(rng, lk):
    rng = random.Random(3212)
    m = W.mats()
    F = W.Batch("mg_s_floor")
    F.box((0.0, (YE + YB) / 2, -0.5), (2 * X + 1.0, YE - YB + 1.0, 1.0), W.planks("mg_s_floor", ("#d9ab78", "#e2b684", "#d1a06d"), 2.0, 0.6, axis="x", seam="#b98c60"))
    F.build()
    L = W.Batch("mg_s_land")
    L.box((0.0, (-15.94 + YB - 0.2) / 2, 5.7), (2 * X + 0.2, -15.94 - YB + 0.2, 0.59), W.planks("mg_s_floor", ("#d9ab78", "#e2b684", "#d1a06d"), 2.0, 0.6, axis="x", seam="#b98c60"))
    L.build()
    stairs(m)
    B = W.Batch("mg_s_under")                                                                                # 계단 옆 아래 벽 (수납장)
    for s in (-1, 1):
        B.box((s * 7.1, -15.85, 2.75), (4.0, 0.6, 5.7), m["wall"])
    B.build()
    for s in (-1, 1):
        W.rbox("mg_s_cab", (s * 7.05, -14.9, 1.9), (3.1, 1.5, 3.8), m["wood"], bevel=0.12)
        W.rbox("mg_s_cabt", (s * 7.05, -14.86, 3.9), (3.4, 1.8, 0.3), m["rail"], bevel=0.1)
        for q in (-1, 1):
            W.rbox("mg_s_cabd", (s * 7.05 + q * 0.74, -14.16, 1.9), (1.3, 0.2, 3.1), m["rail"], bevel=0.07)
            W.rbox("mg_s_cabh", (s * 7.05 + q * 0.26, -14.02, 2.0), (0.18, 0.2, 0.7), m["base"], bevel=0.06)
        P = W.SB("mg_s_pot")
        W.pot_plant(P, s * 7.05, -14.9, 0.85, rng, pot="#e8a07c", z0=4.04)
        P.build()
    # ---------------- 뒤 벽: 큰 창 셋
    B = W.Batch("mg_s_back")
    G.arch_wall(B, "x", YB, 1, -X - 0.4, X + 0.4, CEIL + 0.1, [(-5.9, 4.2, 8.4, 11.7), (0.0, 5.2, 8.4, 12.6), (5.9, 4.2, 8.4, 11.7)], m["wall"], thick=0.8, trim=m["white"])
    for x, w, h in ((-5.9, 4.1, 13.6), (0.0, 5.1, 15.0), (5.9, 4.1, 13.6)):
        B.box((x, YB - 0.3, (8.4 + h) / 2), (0.36, 0.3, h - 8.3), m["white"])
        B.box((x, YB - 0.34, 11.4), (w, 0.2, 0.36), m["white"])
    B.box((0.0, YB + 0.03, 6.85), (2 * X - 0.1, 0.2, 1.9), m["low"])
    B.build()
    # ---------------- 옆 벽
    wy = [-10.4, -1.6, 7.2, 16.0, 24.8, 33.2]
    for s in (-1, 1):
        with W.cut((s * (X - 0.3), 0.0, 0.0), (-s, 0.0, 0.0)):
            B = W.Batch("mg_s_side%d" % (s + 1))
            W.wall_open(B, "y", s * X, -s, YB - 0.4, YE + 0.4, CEIL + 0.1, [(y, 5.0, 3.1, 9.6) for y in wy[1:]] if s > 0 else [], m["wall"])
            if s > 0:
                for y in wy[1:]:
                    W.window_frame(B, X + 0.12, y, 3.1, 4.94, 6.5, m["white"], axis="y", t=0.36, depth=0.62)
            B.build()
            C = W.Batch("mg_s_low%d" % (s + 1))
            ds = [] if s > 0 else [4.0, 21.0]
            cuts = [-15.5] + [v for y in ds for v in (y - 3.1, y + 3.1)] + [YE + 0.2]
            for a, b in zip(cuts[::2], cuts[1::2]):
                C.box((s * (X - 0.03), (a + b) / 2, 1.3), (0.2, b - a, 2.7), m["low"])
                C.box((s * (X - 0.12), (a + b) / 2, 2.75), (0.5, b - a, 0.3), m["rail"])
                C.box((s * (X - 0.12), (a + b) / 2, 0.22), (0.32, b - a, 0.5), m["base"])
            C.box((s * (X - 0.03), -19.0, 6.9), (0.2, 6.2, 1.9), m["low"])
            W.bev(C.build(), 0.06)
            if s < 0:
                for y in ds:
                    W.class_door(-X, y, -1, m)
                W.notice(-X, -6.6, 6.4, -1, 8.6, 4.2, 1, m, rng)
                W.notice(-X, 12.5, 6.0, -1, 7.4, 3.8, 2, m, rng)
                W.notice(-X, 30.0, 6.0, -1, 7.4, 3.8, 4, m, rng)
    # ---------------- 현관 (카메라 뒤)
    with W.cut((0.0, YE - 0.2, 0.0), (0.0, -1.0, 0.0)):
        B = W.Batch("mg_s_front")
        W.wall_open(B, "x", YE, -1, -X - 0.4, X + 0.4, CEIL + 0.1, [(0.0, 10.0, 0.0, 9.0)], m["wall"])
        for x in (-4.9, 0.0, 4.9):
            B.box((x, YE + 0.05, 4.5), (0.6, 0.7, 9.1), m["moss"])
        B.box((0.0, YE + 0.05, 9.0), (10.6, 0.8, 0.6), m["moss"])
        B.box((0.0, YE + 0.05, 6.8), (10.0, 0.56, 0.4), m["moss"])
        B.build()
    # ---------------- 천장
    with W.cut((0.0, 0.0, CEIL - 0.1), (0.0, 0.0, -1.0)):
        B = W.Batch("mg_s_ceil")
        B.box((0.0, (YE + YB) / 2, CEIL + 0.3), (2 * X + 1.0, YE - YB + 1.0, 0.6), m["ceil"])
        B.build()
        for y in (-13.0, -4.0, 5.0, 14.0, 23.0, 32.0):
            W.rbox("mg_s_bm", (0.0, y, CEIL - 0.3), (2 * X - 0.1, 1.0, 0.8), m["rail"], bevel=0.12)
        lamp = W.glow("#fff3d8", 1.0)
        for y in (-8.5, 0.5, 9.5, 18.5, 27.5):
            W.rbox("mg_s_lb", (0.0, y, CEIL - 0.14), (5.0, 2.0, 0.4), m["white"], bevel=0.12)
            W.rbox("mg_s_lp", (0.0, y, CEIL - 0.3), (4.4, 1.5, 0.26), lamp, bevel=0.08)
    W.garland(-13.6, -X + 0.2, X - 0.2, 15.6, 1.3, 11)
    W.garland(0.6, -X + 0.2, X - 0.2, 15.6, 1.3, 11)
    # ---------------- 창밖
    W.trees("mg_s_tree", [(-26.0 + 8.4 * i, -42.0 - (i % 3) * 5, 5.0 + (i % 2) * 1.6, 5.0 + (i % 3) * 0.7) for i in range(8)] +
            [(24.0 + (i % 3) * 6, -30.0 + 8.5 * i, 0.4 + (i % 2) * 1.6, 5.0 + (i % 3) * 0.6) for i in range(9)] +
            [(-22.0 + 9.0 * i, 74.0 + (i % 2) * 7, 1.0, 5.4 + (i % 3) * 0.6) for i in range(6)])
    S.plane("mg_s_ground", -600.0, -600.0, 600.0, 600.0, -1.2, W.M("mg_grass", "#a4d084", 0.95, spec=0.05))
    # ---------------- 빛
    for y, z, e in ((-17.6, 14.2, 170.0), (-6.0, 15.0, 330.0), (8.0, 14.5, 380.0), (24.0, 14.5, 420.0)):
        W.area((-0.8, y, z), "#fff2e0", e, size=8.0).data.use_shadow = False
    W.front_fill("#fff4e8", 0.68)
    W.back_fill("#fff0de", 0.45)
    W.top_key("#fff0da", 1.1)

# -*- coding: utf-8 -*-
"""mg_hall: 32편 긴 학교 복도 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 폭 12 (x -6..6), y -44..14 가 주 무대이고 y 40 까지 이어져 카메라 뒤도 닫힘. 천장 10.4. 바닥은 끝까지 비어 평평.
- 화면 왼쪽(+x): 큰 창 줄, 햇살 네모가 바닥 x 0.5..4.6 에 떨어짐. 창 사이에 낮은 화분.
- 화면 오른쪽(-x): 교실 미닫이문과 게시판이 번갈아. 천장에 축제 준비 깃발 줄.
- 복도 끝 y=-44: 큰 아치 창.
룩: mg_hall_day
"""
import math
import random

import gp_kitb as G
import mg_kitb as W
import sets as S

X, YB, YE, CEIL = 6.0, -44.0, 40.0, 10.4
WY = [-39.5 + 8.4 * i for i in range(10)]                                                                    # 창 가운데 y (폭 5.4)


def build(rng, lk):
    rng = random.Random(3211)
    m = W.mats()
    ym = (YE + YB) / 2
    F = W.Batch("mg_h_floor")
    F.box((0.0, ym, -0.5), (2 * X + 1.0, YE - YB + 1.0, 1.0), W.planks("mg_h_floor", ("#d9ab78", "#e2b684", "#d1a06d"), 2.0, 0.6, axis="x", seam="#b98c60"))
    F.build()
    # ---------------- 창 벽 (+x)
    with W.cut((X - 0.3, 0.0, 0.0), (-1.0, 0.0, 0.0)):
        B = W.Batch("mg_h_left")
        W.wall_open(B, "y", X, -1, YB - 0.4, YE + 0.4, CEIL + 0.1, [(y, 5.4, 2.9, 8.7) for y in WY], m["wall"])
        B.box((X - 0.03, ym, 1.2), (0.2, YE - YB - 0.3, 2.5), m["low"])
        for y in WY:
            W.window_frame(B, X + 0.12, y, 2.9, 5.34, 5.8, m["white"], axis="y", t=0.36, depth=0.62)
        B.build()
        C = W.Batch("mg_h_sill")
        for y in WY:
            C.box((X - 0.22, y, 2.7), (0.9, 6.3, 0.3), m["rail"])
        C.box((X - 0.12, ym, 0.22), (0.32, YE - YB - 0.4, 0.5), m["base"])
        for y in WY[:-1]:
            C.box((X - 0.1, y + 4.2, 6.4), (0.5, 0.9, 7.6), m["white"])
        W.bev(C.build(), 0.08)
        P = W.SB("mg_h_pot")
        for i, y in enumerate(WY[:-1]):
            if i % 2 == 0:
                W.pot_plant(P, X - 0.95, y + 4.2, 0.78, rng, pot=("#e8a07c", "#f0dcb8")[(i // 2) % 2])
        P.build()
    # ---------------- 교실 벽 (-x)
    with W.cut((-X + 0.3, 0.0, 0.0), (1.0, 0.0, 0.0)):
        B = W.Batch("mg_h_right")
        W.wall_open(B, "y", -X, 1, YB - 0.4, YE + 0.4, CEIL + 0.1, [], m["wall"])
        B.build()
        ds = [-37.0 + 15.0 * i for i in range(6)]
        cuts = [YB - 0.2] + [v for y in ds for v in (y - 3.1, y + 3.1)] + [YE + 0.2]
        C = W.Batch("mg_h_low")
        for a, b in zip(cuts[::2], cuts[1::2]):
            C.box((-X + 0.03, (a + b) / 2, 1.2), (0.2, b - a, 2.5), m["low"])
            C.box((-X + 0.08, (a + b) / 2, 2.55), (0.4, b - a, 0.28), m["rail"])
            C.box((-X + 0.12, (a + b) / 2, 0.22), (0.32, b - a, 0.5), m["base"])
        W.bev(C.build(), 0.06)
        for i, y in enumerate(ds):
            W.class_door(-X, y, -1, m)
            if y + 7.5 < YE - 2:
                W.notice(-X, y + 7.5, 5.5, -1, 7.0, 3.5, i, m, rng)
    # ---------------- 복도 끝과 카메라 뒤
    B = W.Batch("mg_h_end")
    G.arch_wall(B, "x", YB, 1, -X - 0.4, X + 0.4, CEIL + 0.1, [(0.0, 6.0, 2.9, 5.6)], m["wall"], thick=0.8, trim=m["white"])
    B.box((0.0, YB - 0.3, 5.8), (0.36, 0.3, 6.0), m["white"])
    B.box((0.0, YB - 0.34, 5.7), (5.9, 0.2, 0.36), m["white"])
    B.box((0.0, YB + 0.03, 1.15), (2 * X - 0.3, 0.2, 2.4), m["low"])
    B.build()
    P = W.SB("mg_h_pot2")
    for s in (-1, 1):
        W.pot_plant(P, s * 4.5, YB + 1.3, 1.15, rng, pot="#e8a07c")
    P.build()
    with W.cut((0.0, YE - 0.2, 0.0), (0.0, -1.0, 0.0)):
        B = W.Batch("mg_h_front")
        B.box((0.0, YE + 0.2, CEIL / 2), (2 * X + 1.0, 0.6, CEIL + 0.6), m["wall"])
        B.box((0.0, YE - 0.16, 3.7), (6.0, 0.4, 7.6), m["moss"])
        for q in (-1, 1):
            B.box((q * 1.34, YE - 0.4, 3.6), (2.5, 0.3, 7.0), m["wood"])
            B.box((q * 1.34, YE - 0.5, 5.0), (1.5, 0.3, 2.6), m["glass"])
        B.build()
    # ---------------- 천장, 들보, 등, 깃발
    with W.cut((0.0, 0.0, CEIL - 0.1), (0.0, 0.0, -1.0)):
        B = W.Batch("mg_h_ceil")
        B.box((0.0, ym, CEIL + 0.3), (2 * X + 1.0, YE - YB + 1.0, 0.6), m["ceil"])
        B.build()
        lamp = W.glow("#fff3d8", 1.0)
        for y in WY[:-1]:
            W.rbox("mg_h_bm", (0.0, y + 4.2, CEIL - 0.22), (2 * X - 0.1, 0.8, 0.6), m["rail"], bevel=0.1)
        for y in WY:
            W.rbox("mg_h_lb", (0.0, y, CEIL - 0.14), (1.7, 4.4, 0.4), m["white"], bevel=0.12)
            W.rbox("mg_h_lp", (0.0, y, CEIL - 0.3), (1.2, 3.8, 0.26), lamp, bevel=0.08)
    for y in WY[:-1:2]:
        if y + 3.5 > 0:                        # 카메라 바로 앞 줄은 화면 위를 크게 가려서 뺌
            continue
        W.garland(y + 3.5, -X + 0.2, X - 0.2, CEIL - 0.75, 0.9, 9)
    # ---------------- 창밖
    W.trees("mg_h_tree", [(20.0 + (i % 3) * 6, -60.0 + 8.0 * i, -1.0 + (i % 2) * 1.6, 4.6 + (i % 4) * 0.6) for i in range(15)] +
            [(-24.0 + 9.0 * i, -78.0 - (i % 2) * 8, -0.4, 5.6 + (i % 3)) for i in range(7)])
    S.plane("mg_h_ground", -600.0, -600.0, 600.0, 600.0, -4.0, W.M("mg_grass", "#a4d084", 0.95, spec=0.05))
    # ---------------- 빛
    for y in (-40.0, -31.8, -23.4, -15.0, -6.6, 1.8, 10.2, 18.6, 27.0, 34.0):                                # 촘촘하고 약하게: 달려오는 얼굴 밝기가 출렁이지 않음
        W.area((-0.8, y, CEIL - 1.6), "#fff2e0", 120.0, size=5.0).data.use_shadow = False
    W.front_fill("#fff4e8", 0.62)
    W.back_fill("#fff0de", 0.5)
    W.top_key("#fff0da", 1.1)

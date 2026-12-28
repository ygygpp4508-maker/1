# -*- coding: utf-8 -*-
"""vt_vault: 커다란 둥근 금고 안 (40편 세트A, 전부 직접 모델링, 글씨 없음).

방: 둥근 몸통(반지름 10.5, 가운데 z 6, 바닥 반폭 8.6), y -8(뒤벽)..26(앞벽). 문구멍 가운데 (0,-8), 폭 8 높이 10.5. 문은 소품 vt_door* 를 (0,-8,0) 에.
앞 무대 [-7..7, -6..16] 비움. 둥근 창은 화면 왼쪽 벽 높은 곳. 룩 vt = night dark dawn blue warm
"""
import math

import vt_kita as V

K, P, W, SB = V.K, V.P, V.W, V.SB


def corridor(k):
    """문 너머 밝은 크림색 복도 (문이 열리는 자리 x ±7.2 까지 비움)."""
    B = SB("vt_corr")
    wl, fl, tr = V.glow("#f8e8c4", 0.86), P("#dcc79a", 0.6, 0.2), P("#c89a58", 0.6, 0.2)
    y0, y1, hw, h = -8.9, -26.0, 7.4, 12.4
    W.plate(B, (0, (y0 + y1) / 2, -0.4), 2 * hw + 1, y0 - y1 + 1.0, 0.4, fl, 0.05, 0.02)
    for s in (-1, 1):
        W.plate(B, (s * (hw + 0.3), (y0 + y1) / 2, h / 2), y0 - y1, h + 0.6, 0.3, wl, 0.05, 0.02, "x-" if s > 0 else "x+")
        W.plate(B, (s * (hw + 0.04), (y0 + y1) / 2, 0.75), y0 - y1, 1.5, 0.16, tr, 0.05, 0.04, "x-" if s > 0 else "x+")
    W.plate(B, (0, (y0 + y1) / 2, h), 2 * hw + 1, y0 - y1, 0.3, wl, 0.05, 0.02)
    W.plate(B, (0, y1 - 0.2, h / 2), 2 * hw + 1, h + 0.6, 0.3, wl, 0.05, 0.02, "y+")
    V.shape(B, (0, y1 + 0.02, -0.1), [(-2.6, 0), (2.6, 0)] + [(2.6 * math.cos(math.pi * i / 18), 5.6 + 2.6 * math.sin(math.pi * i / 18)) for i in range(19)], 0.24, tr, "y+", 0.06)
    V.shape(B, (0, y1 + 0.2, -0.1), [(-2.1, 0), (2.1, 0)] + [(2.1 * math.cos(math.pi * i / 18), 5.6 + 2.1 * math.sin(math.pi * i / 18)) for i in range(19)], 0.16, V.glow("#fff6dc", 1.05), "y+", 0.04)
    for ob in W.done(B, 40):
        ob.visible_shadow = False


def build(rng, lk):
    k = lk.get("vt", "night")
    on = {"night": 2, "warm": 2, "dark": 1}.get(k, 0)
    st = V.steel_mat()
    V.shell(st)
    V.back_wall(st)
    B = SB("vt_floorb")
    W.plate(B, (0, (V.YB + V.YF) / 2 - 0.3, -0.5), 2 * V.R, V.YF - V.YB + 1.6, 0.5, V.floor_mat(), 0.05, 0.02)
    W.done(B)
    corridor(k)
    # ---------------- 굵은 놋쇠 테와 리벳
    B, G = SB("vt_brass"), SB("vt_glass")
    for y in V.RIBS:
        V.hoop(B, y, 1.15, 0.3, P(V.STEEL2, 0.5, 0.32))
        V.hoop(B, y, 0.62, 0.46, V.br())
        V.rivets(B, y, 0.46, V.br2())
    for s in (-1, 1):                                                                       # 바닥 가장자리 띠
        V.capsule(B, (s * (V.FX - 0.12), V.YB, 0.1), (s * (V.FX - 0.12), V.YF, 0.1), 0.3, V.br2(), 18)
    # 문틀
    V.tube(B, [(x, V.YB + 0.06, z) for x, z in V.along(V.door_out(0.55, -0.1), 0.75)], 0.3, V.br(), 18, 4)
    for x, z in V.along(V.door_out(1.35, 1.0), 1.7):
        if abs(x) < 8.3:
            V.ball(B, (x, V.YB + 0.04, z), 0.27, 0.2, 0.27, V.br2(), 20, 12)
    W.plate(B, (0, V.YB - 0.5, -0.36), V.DW, 1.2, 0.4, V.br2(), 0.04, 0.02)                       # 문턱
    # ---------------- 등
    for s in (-1, 1):
        V.wall_lamp(B, G, s * 6.55, 7.0, on)
    for y in (1.9, 14.3):
        V.pendant(B, G, y, 12.7, on)
    W.done(B, 50)
    for o in G.build(shadows=False):
        o.visible_shadow = False
    V.porthole(V.WINDOW[0], V.WINDOW[1], k)
    # ---------------- 텅 빈 선반과 받침대
    B = SB("vt_furn")
    for s in (-1, 1):
        V.shelf(B, s * 6.9, -7.25, 0, 2.5, 5.0, 1.0)
        V.shelf(B, s * 8.05, 2.0, 90 if s > 0 else -90, 4.2, 5.4)
        V.shelf(B, s * 8.05, 14.3, 90 if s > 0 else -90, 4.2, 5.4)
        V.pedestal(B, s * 8.0, -2.9, 0.92)
        V.pedestal(B, s * 7.9, 7.9, 1.0)
        V.pedestal(B, s * 7.9, 20.4, 1.0)
    W.done(B, 50)
    # ---------------- 앞 벽 (반대로 볼 때): 작은 금고 서랍과 큰 톱니 장식
    with K.cut((0.0, V.YF - 1.4, 0.0), (0.0, -1.0, 0.0)):
        B = SB("vt_front")
        pr = V.ring_pts(-0.2, 64)
        V.shape(B, (0, V.YF + 0.3, 0), [(-x, z) for x, z in pr], 0.3, st, "y-", 0.02)
        y = V.YF
        V.boxes(B, 0.0, 1.3, 5, 3, y, 2.1, 1.6, ((1, 1), (3, 0), (4, 2)))
        for zz in (0.32, 5.85):
            V.capsule(B, (-6.0, y - 0.1, zz), (6.0, y - 0.1, zz), 0.2, V.br(), 16)
        c = (0.0, 10.4)
        n = 12
        gear = []
        for i in range(n):
            for da, r in ((-0.36, 2.55), (-0.24, 3.1), (0.24, 3.1), (0.36, 2.55)):
                a = 2 * math.pi * (i + da * 0.8) / n
                gear.append((r * math.cos(a), r * math.sin(a)))
        V.shape(B, (c[0], y + 0.05, c[1]), gear, 0.34, V.br2(), "y-", 0.07)
        V.cyl(B, (c[0], y - 0.1, c[1]), (0, -1, 0), 2.05, 0.3, P(V.STEEL3, 0.5, 0.32), sides=64)
        V.torus(B, (c[0], y - 0.4, c[1]), 2.0, 0.17, V.br(), "y", 64, 14)
        V.cyl(B, (c[0], y - 0.3, c[1]), (0, -1, 0), 0.7, 0.32, V.br(), sides=40)
        V.ball(B, (c[0], y - 0.62, c[1]), 0.42, 0.2, 0.42, V.br2(), 28, 16)
        for s in (-1, 1):
            V.capsule(B, (s * 4.0, y - 0.1, 10.0), (s * 7.4, y - 0.1, 10.0), 0.24, V.br(), 16)
        W.done(B, 45)
    V.lights(k)

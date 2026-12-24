# -*- coding: utf-8 -*-
"""mg_lost: 32편 복도 구석 분실물 상자 자리 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음). 가까이 찍는 용.

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0)
- 뒤 벽 y=-1.9, 왼쪽 벽(+x) x=7.5 큰 창 하나 (햇살 한 줄기), 오른쪽 벽(-x) x=-6.5. 복도는 카메라 쪽 y 46 까지. 천장 10.
- 낮은 선반 가운데 (0, 0), 폭 5.6 깊이 2.4, 윗면 z 1.45.
- 나무 상자 가운데 (0, 0), 바깥 3.4 x 1.9, 윗면(테두리) z 2.6. 안에 우산, 털모자, 장갑 한 짝.
- 안경 소품 자리: 상자 앞쪽 접은 목도리 위 (0.0, 0.42, 2.66) 평평한 폭 1.7 깊이 0.8.
- 사람 서는 자리 (0, 2.9) yaw 180, 옆에서 보이게는 (±2.6, 2.4). 룩: mg_lost_day.
"""
import math
import random

import mg_kite as E
import sets as S

K, M = E.K, E.M
KK = K.K
XL, XR, YB, YE, CEIL = 7.5, -6.5, -1.9, 46.0, 10.0


def build(rng, lk):
    rng = random.Random(3206)
    wall, moss, mossd, white = M("mg_e_wall", E.CREAM, 0.9, spec=0.1), M("mg_e_moss", E.MOSS, 0.6), M("mg_e_moss_d", E.MOSS_D, 0.55), M("mg_e_trim", "#fffaf0", 0.5)
    wood, woodd = E.wood(), E.wood("mg_e_wood_d", E.WOOD_D)
    xc, w = (XL + XR) / 2, XL - XR
    F = K.Batch("mg_l_floor")
    F.box((xc, (YE + YB - 0.6) / 2, -0.5), (w + 1.6, YE - YB + 1.4, 1.0), KK.planks("mg_l_floor", ("#c99a68", "#c09060", "#d0a472"), 1.5, 0.42, seam="#a97a4e"))
    F.build()
    # ---------------- 벽
    with K.cut((0.0, YB + 0.3, 0.0), (0.0, 1.0, 0.0)):
        B = K.Batch("mg_l_back")
        K.wall_open(B, "x", YB, 1, XR - 0.5, XL + 0.5, CEIL, [], wall)
        B.build()
        B = K.Batch("mg_l_back2")
        B.box((xc, YB + 0.02, 1.7), (w - 0.1, 0.24, 3.5), moss)
        B.box((xc, YB + 0.07, 3.5), (w - 0.14, 0.4, 0.26), white)
        B.box((xc, YB + 0.07, 0.22), (w - 0.14, 0.4, 0.5), mossd)
        KK.bev(B.build(), 0.04)
        # 그림 표지: 우산과 장갑 모양 (글씨 없음)
        K.rbox("mg_l_sg", (0.0, YB + 0.12, 6.75), (4.4, 0.34, 2.3), wood, bevel=0.14)
        K.rbox("mg_l_sgi", (0.0, YB + 0.26, 6.75), (3.8, 0.3, 1.7), M("mg_l_paper", "#fbf3e0", 0.85), bevel=0.06)
        d, dk = E.Shape(), M("mg_e_amber", "#d98a2b", 0.5)
        y0, y1 = 0.0, 0.14
        d.prism(E.arc(0.0, 0.05, 0.62, 0, 180, 24), y0, y1, moss, bevel=0.02)
        d.prism([(-0.05, -0.55), (0.05, -0.55), (0.05, 0.1), (-0.05, 0.1)], y0, y1 - 0.05, dk, bevel=0.0)
        d.ring(E.arc(0.13, -0.5, 0.2, 180, 360, 14) + E.arc(0.13, -0.5, 0.1, 360, 180, 14), None, y0, y1 - 0.05, dk) if False else None
        E.shape_ob("mg_l_pic", d, (0.95, YB + 0.38, 6.72))
        G = K.SB("mg_l_pic2")
        E.glove(G, -0.95, YB + 0.42, 6.06, 0.78, M("mg_l_orange", "#e8663c", 0.7), dk)
        G.build()
    with K.cut((XL - 0.3, 0.0, 0.0), (-1.0, 0.0, 0.0)):
        B = K.Batch("mg_l_left")
        K.wall_open(B, "y", XL, -1, YB - 0.5, YE, CEIL, [(3.6, 3.4, 4.2, 9.0), (14.0, 5.0, 4.2, 9.0), (24.0, 5.0, 4.2, 9.0)], wall)
        for c, ww in ((3.6, 3.4), (14.0, 5.0), (24.0, 5.0)):
            K.window_frame(B, XL + 0.1, c, 4.2, ww - 0.06, 4.8, white, axis="y", t=0.3, depth=0.62)
            B.box((XL - 0.22, c, 4.06), (0.8, ww + 0.8, 0.24), white)
        B.build()
        B = K.Batch("mg_l_left2")
        a, b = YB + 0.05, YE - 0.1
        B.box((XL - 0.02, (a + b) / 2, 1.7), (0.24, b - a, 3.5), moss)
        B.box((XL - 0.07, (a + b) / 2, 3.5), (0.4, b - a - 0.06, 0.26), white)
        B.box((XL - 0.07, (a + b) / 2, 0.22), (0.4, b - a - 0.06, 0.5), mossd)
        KK.bev(B.build(), 0.04)
    with K.cut((XR + 0.3, 0.0, 0.0), (1.0, 0.0, 0.0)):
        B = K.Batch("mg_l_right")
        K.wall_open(B, "y", XR, 1, YB - 0.5, YE, CEIL, [], wall)
        B.build()
        B = K.Batch("mg_l_right2")
        B.box((XR + 0.02, (a + b) / 2, 1.7), (0.24, b - a, 3.5), moss)
        B.box((XR + 0.07, (a + b) / 2, 3.5), (0.4, b - a - 0.06, 0.26), white)
        B.box((XR + 0.07, (a + b) / 2, 0.22), (0.4, b - a - 0.06, 0.5), mossd)
        KK.bev(B.build(), 0.04)
        for y in (6.4, 20.0):
            K.rbox("mg_l_df", (XR + 0.1, y, 3.9), (0.72, 4.6, 8.0), white, bevel=0.08)
            K.rbox("mg_l_d", (XR + 0.32, y, 3.7), (0.5, 3.8, 7.3), wood, bevel=0.07)
            K.rbox("mg_l_dg", (XR + 0.48, y, 5.3), (0.32, 2.3, 2.4), M("mg_e_glass", "#b4d8e8", 0.3), bevel=0.05)
    with K.cut((0.0, 0.0, CEIL + 0.22), (0.0, 0.0, -1.0)):
        B = K.Batch("mg_l_ceil")
        B.box((xc, (YE + YB - 0.5) / 2, CEIL + 0.25), (w + 1.0, YE - YB + 0.5, 0.5), K.ceil_mat("mg_l_ceil", "#fbf4e6", 0.18))
        B.build()
        for y in (5.5, 15.0, 26.0, 37.0):
            K.rbox("mg_l_lb", (xc, y, CEIL - 0.08), (4.6, 1.5, 0.36), white, bevel=0.1)
            K.rbox("mg_l_lp", (xc, y, CEIL - 0.24), (4.0, 1.0, 0.26), K.glow("#fff4dc", 1.2), bevel=0.08)
    # ---------------- 낮은 선반
    K.rbox("mg_l_st", (0.0, 0.0, 1.33), (5.6, 2.4, 0.24), E.wood("mg_e_top", "#e3b478", 0.45), bevel=0.08)
    B = K.Batch("mg_l_shelf")
    for x in (-2.55, 0.0, 2.55):
        B.box((x, -0.04, 0.64), (0.24, 2.1, 1.2), wood)
    B.box((0.0, -0.04, 0.14), (5.3, 2.14, 0.2), wood)
    B.box((0.0, -0.98, 0.72), (5.1, 0.16, 1.1), woodd)
    KK.bev(B.build(), 0.04)
    for x, c in ((1.27, "#f3d9a2"), (-1.27, "#b9d4c0")):                                                      # 아래 칸 바구니
        K.rbox("mg_l_bk", (x, 0.25, 0.62), (1.9, 1.6, 0.76), M("mg_l_bk" + c[1:], c, 0.8), bevel=0.14, seg=4)
        K.rbox("mg_l_bkh", (x, 1.05, 0.72), (0.7, 0.14, 0.2), woodd, bevel=0.06)
    # ---------------- 분실물 상자
    z0, z1, bx, by, t = 1.45, 2.6, 3.4, 1.9, 0.16
    box1, box2 = E.wood("mg_l_box", "#d8a062", 0.6), E.wood("mg_l_box2", "#cc9254", 0.6)
    for i in range(2):                                                                                       # 널 두 장씩
        zc, h = z0 + 0.3 + 0.56 * i, 0.5
        for s in (-1, 1):
            K.rbox("mg_l_bf", (0.0, s * (by / 2 - t / 2), zc), (bx - 0.06, t, h), box1 if i else box2, bevel=0.045)
            K.rbox("mg_l_bs", (s * (bx / 2 - t / 2), 0.0, zc), (t, by - 0.2, h), box2 if i else box1, bevel=0.045)
    for sx in (-1, 1):
        for sy in (-1, 1):
            K.rbox("mg_l_bp", (sx * (bx / 2 - 0.09), sy * (by / 2 - 0.05), (z0 + z1) / 2 + 0.01), (0.3, 0.26, z1 - z0 - 0.02), woodd, bevel=0.05)
    K.rbox("mg_l_bb", (0.0, 0.0, z0 + 0.14), (bx - 0.3, by - 0.3, 0.2), woodd, bevel=0.03)
    K.rbox("mg_l_fill", (0.0, -0.05, 1.95), (bx - 0.36, by - 0.4, 0.8), M("mg_l_cloth", "#8d7f9e", 0.95, spec=0.04), bevel=0.16, seg=4)
    scarf, scarf2 = M("mg_l_scarf", "#f0d8a8", 0.95, spec=0.04), M("mg_l_scarf2", "#e2bd7c", 0.95, spec=0.04)       # 접은 목도리 (안경 자리)
    K.rbox("mg_l_s1", (0.0, 0.36, 2.4), (2.1, 0.86, 0.26), scarf2, bevel=0.12, seg=5)
    K.rbox("mg_l_s2", (0.0, 0.38, 2.56), (1.96, 0.8, 0.2), scarf, bevel=0.095, seg=5)
    G = K.SB("mg_l_items")
    E.umbrella(G, (0.75, -0.5, 1.75), (1.72, -0.72, 5.0), M("mg_l_umb", "#4f7fb0", 0.6), 0.3)
    E.beanie(G, 0.26, -0.38, 2.36, 0.62, M("mg_l_hat", "#e8663c", 0.9, spec=0.05), M("mg_l_hat2", "#f6ead0", 0.9, spec=0.05), M("mg_l_hat2", "#f6ead0", 0.9, spec=0.05))
    E.glove(G, -0.95, -0.42, 2.2, 0.98, M("mg_l_glove", "#f6c445", 0.92, spec=0.05), M("mg_l_glove2", "#4e7a5a", 0.9, spec=0.05), 0.0)
    # ---------------- 옆: 화분, 우산꽂이
    K.pot_plant(G, -4.7, -0.2, 0.95, rng, "#f3ecdc")
    sx, sy = 4.6, -0.5
    K.loft(G, [K.oval(sx, sy, z, r, r, 40) for r, z in ((0.62, 0.02), (0.72, 0.1), (0.76, 1.7), (0.82, 1.78), (0.82, 1.9), (0.68, 1.9), (0.66, 0.4))], M("mg_l_stand", "#e9b45a", 0.55), True, True)
    E.umbrella(G, (sx - 0.2, sy, 0.5), (sx - 0.5, sy - 0.2, 3.8), M("mg_l_umb2", "#e8a0a8", 0.6), 0.27)
    E.umbrella(G, (sx + 0.2, sy + 0.1, 0.5), (sx + 0.55, sy - 0.1, 3.5), M("mg_e_moss", E.MOSS, 0.6), 0.27)
    G.build()
    # ---------------- 창 밖
    S.plane("mg_l_ground", -200.0, -200.0, 200.0, 200.0, -1.2, M("mg_c_grass", "#a8cc7c", 0.95))
    T = K.SB("mg_l_out")
    for i, (x, y, r) in enumerate(((24, -8, 3.6), (27, 10, 4.2), (25, 26, 3.8))):
        K.cyl(T, (x, y, -1.4), (0, 0, 1), 0.7, 4.0, M("mg_c_bark", "#8d6a4c", 0.9), sides=18)
        K.ball(T, (x, y, 3.0), r, r, r * 0.86, M("mg_c_lf%d" % i, ("#7dba66", "#6cab5a", "#93c876")[i], 0.9, spec=0.06), 28, 15)
    T.build(shadows=False)
    # ---------------- 빛
    for y, e in ((5.0, 260.0), (17.0, 420.0), (33.0, 420.0)):
        K.area((xc, y, CEIL - 1.0), "#fff0dc", e, size=6.0).data.use_shadow = y < 10
    K.front_fill("#fff4ea", 0.8)
    S.sun(0.35, 14.0, 180.0, "#fff2de", 20.0, False).data.specular_factor = 0.0
    E.finish()

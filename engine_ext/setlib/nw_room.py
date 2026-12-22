# -*- coding: utf-8 -*-
"""nw_room: 25편 은찬의 방 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 침대: 매트리스 x -4.5..3.7, y -1.95..1.95, 윗면 z 1.4, 베개 -x 쪽. (0,0,1.4) 에 앉거나 누움 (머리 -x: yaw -90).
  앉기 자리 SEATS nw_room "bed" (0,0,yaw 0,h 1.4).
- 뒤 벽 y=-6: 큰 창 가운데 x=1.0 폭 5.2 z 3.6..8.4. 책상 (5.6,-4.5), 윗면 z 2.6. 선반 x -4.6.
- 방 x -8..8, 앞 벽 y=12 (카메라가 밖이면 숨음), 천장 9.8. 바닥·옆벽은 y=45 까지.
룩: nw_room_dawn / nw_room_day.
"""
import random

import nw_kitb as K
import sets as S

X, YB, YF, YE, CEIL = 8.0, -6.0, 12.0, 45.0, 9.8


def build(rng, lk):
    rng = random.Random(2501)
    dawn = lk.get("room") == "dawn"
    wall = K.M("nw_rm_wall", "#cfe3dc", 0.92, spec=0.12)
    low = K.M("nw_rm_low", "#fbf5e6", 0.6)
    white = K.M("nw_rm_white", "#fbf9f3", 0.5)
    wood = K.M("nw_rm_wood", "#b9824e", 0.55)
    dark = K.M("nw_rm_dark", "#8f5f38", 0.55)
    F = K.Batch("nw_rm_floor")
    F.box((0.0, (YE + YB - 0.6) / 2, -0.5), (2 * X + 1.0, YE - YB + 0.6, 1.0), K.planks("nw_rm_floor", ("#c99a68", "#c0905e", "#d1a472"), 1.7, 0.5))
    F.build()
    G = K.SB("nw_rm_rug")
    K.loft(G, [K.oval(0.6, 4.6, z, rx, ry, 56, 2.6) for rx, ry, z in ((5.1, 2.5, -0.1), (5.1, 2.5, 0.05), (4.95, 2.36, 0.1))], K.M("nw_rm_rug", "#e2b04a", 0.95, spec=0.05))
    K.loft(G, [K.oval(0.6, 4.6, z, rx, ry, 56, 2.6) for rx, ry, z in ((4.1, 1.66, 0.0), (4.1, 1.66, 0.13), (3.98, 1.56, 0.16))], K.M("nw_rm_rug2", "#f4dc9c", 0.95, spec=0.05))
    K.smooth(G.build())
    # ---------------- 뒤 벽 + 창
    with K.cut((0.0, YB + 0.3, 0.0), (0.0, 1.0, 0.0)):
        B = K.Batch("nw_rm_back")
        K.wall_open(B, "x", YB, 1, -X - 0.5, X + 0.5, CEIL, [(1.0, 5.2, 3.6, 8.4)], wall)
        B.box((0.0, YB + 0.02, 0.4), (2 * X - 0.1, 0.24, 1.0), low)
        K.window_frame(B, 1.0, YB - 0.1, 3.6, 5.14, 4.8, white, axis="x", t=0.3, depth=0.62)
        B.box((1.0, YB + 0.2, 3.38), (6.1, 0.84, 0.24), white)
        B.build()
        G = K.SB("nw_rm_cur")
        cur = K.M("nw_rm_cur", "#f0a878", 0.95, spec=0.08)
        for s in (-1, 1):
            for k in range(4):
                K.cyl(G, (1.0 + s * (2.75 + k * 0.4), YB + 0.52, 2.7 + 0.05 * (k % 2)), (0, 0, 1), 0.28, 6.1, cur, sides=16)
        K.cyl(G, (-3.5, YB + 0.52, 8.84), (1, 0, 0), 0.13, 9.0, dark, sides=14)
        K.smooth(G.build())
        # 선반과 책
        K.rbox("nw_rm_sh", (-5.2, YB + 0.55, 5.4), (4.0, 1.2, 0.24), wood, bevel=0.06)
        x = -6.9
        for k, (w, h, c) in enumerate(((0.42, 1.5, "#e2675a"), (0.5, 1.3, "#5a96d2"), (0.36, 1.6, "#f0b84a"), (0.46, 1.4, "#6cb488"), (0.4, 1.55, "#8b6fd0"))):
            K.rbox("nw_rm_bk", (x + w / 2, YB + 0.55, 5.5 + h / 2), (w, 0.86, h), K.M("nw_bk" + c[1:], c, 0.7), bevel=0.05)
            x += w + 0.06
        G = K.SB("nw_rm_globe")
        K.ball(G, (-4.0, YB + 0.6, 6.42), 0.55, 0.55, 0.55, K.M("nw_rm_globe", "#5fb4cc", 0.4), 28, 16)
        K.cyl(G, (-4.0, YB + 0.6, 5.5), (0, 0, 1), 0.36, 0.42, dark, sides=24, r1=0.14)
        K.smooth(G.build())
        K.frame_pic(-5.3, YB, 7.9, 2.4, 1.7, ("#a8d4f0", "#7fb58a", "#f8c868"))
    # ---------------- 옆 벽
    for s in (-1, 1):
        with K.cut((s * (X - 0.3), 0.0, 0.0), (-float(s), 0.0, 0.0)):
            B = K.Batch("nw_rm_side")
            K.wall_open(B, "y", s * X, -s, YB, YE, CEIL, [], wall)
            B.box((s * (X - 0.02), (YB + YE) / 2, 0.4), (0.24, YE - YB - 0.1, 1.0), low)
            B.build()
            if s > 0:                                                               # 문
                K.rbox("nw_rm_df", (X - 0.02, 3.6, 3.6), (0.44, 4.0, 7.4), white, bevel=0.08)
                K.rbox("nw_rm_d", (X - 0.16, 3.6, 3.45), (0.3, 3.3, 6.8), wood, bevel=0.07)
                for z in (1.9, 5.0):
                    K.rbox("nw_rm_dp", (X - 0.27, 3.6, z), (0.22, 2.3, 2.2), dark, bevel=0.07)
                G = K.SB("nw_rm_knob")
                K.ball(G, (X - 0.5, 2.3, 3.4), 0.2, 0.2, 0.2, K.M("nw_brass", "#d8a844", 0.35, spec=0.6), 20, 12)
                G.build()
            else:                                                                   # 배달 지도 (그림만)
                K.frame_pic(-X, 0.6, 6.4, 3.4, 2.5, ("#f4e6c4", "#8cc0a0", "#e2675a"), axis="y", n=1)
                K.frame_pic(-X, 5.4, 6.2, 1.9, 2.3, ("#f8c868", "#e88a5e", "#fbf3dc"), axis="y", n=1)
    with K.cut((0.0, YF - 0.3, 0.0), (0.0, -1.0, 0.0)):
        B = K.Batch("nw_rm_front")
        K.wall_open(B, "x", YF, -1, -X - 0.1, X + 0.1, CEIL + 0.05, [], wall)
        B.box((0.0, YF - 0.02, 0.4), (2 * X - 0.3, 0.24, 1.0), low)
        B.build()
        K.rbox("nw_rm_wd", (-3.4, YF - 1.0, 3.7), (5.0, 2.0, 7.4), wood, bevel=0.1)
        for s in (-1, 1):
            K.rbox("nw_rm_wdd", (-3.4 + s * 1.2, YF - 2.02, 3.8), (2.2, 0.24, 6.7), low, bevel=0.07)
        K.frame_pic(3.6, YF, 5.8, 3.4, 2.5, ("#cfe8f6", "#e2b04a", "#e2675a"), n=-1)
    with K.cut((0.0, 0.0, CEIL + 0.22), (0.0, 0.0, -1.0)):
        B = K.Batch("nw_rm_ceil")
        B.box((0.0, (YE + YB - 0.5) / 2, CEIL + 0.25), (2 * X + 1.0, YE - YB + 0.5, 0.5), K.ceil_mat("nw_rm_ceil_%s" % ("n" if dawn else "d"), "#fbf7ee", 0.05 if dawn else 0.24))
        B.build()
    # ---------------- 침대
    K.rbox("nw_rm_bed", (-0.4, 0.0, 0.62), (8.7, 4.2, 0.62), wood, bevel=0.1)
    K.rbox("nw_rm_mat", (-0.4, 0.0, 1.06), (8.2, 3.9, 0.68), K.M("nw_rm_sheet", "#f6f1e4", 0.92, spec=0.08), bevel=0.16, seg=4)
    K.rbox("nw_rm_hb", (-4.86, 0.0, 1.75), (0.44, 4.5, 3.3), dark, bevel=0.14)
    K.rbox("nw_rm_fb", (4.06, 0.0, 1.05), (0.44, 4.5, 1.9), dark, bevel=0.14)
    for sx in (-4.86, 4.06):
        for sy in (-2.0, 2.0):
            K.rbox("nw_rm_leg", (sx, sy, 0.2), (0.52, 0.52, 0.5), dark, bevel=0.08)
    G = K.SB("nw_rm_pil")
    K.loft(G, [K.oval(-3.72, 0.0, z, rx, ry, 40, 3.4) for rx, ry, z in ((0.5, 1.2, 1.3), (0.78, 1.55, 1.38), (0.84, 1.62, 1.47), (0.74, 1.5, 1.57), (0.4, 1.0, 1.61))], K.M("nw_rm_pil", "#a8cfe8", 0.95, spec=0.06))
    G.build()
    # ---------------- 책상 + 의자 + 등, 신문 묶음
    K.rbox("nw_rm_dt", (5.6, -4.45, 2.48), (4.2, 2.3, 0.24), wood, bevel=0.07)
    for sx in (3.8, 7.4):
        K.rbox("nw_rm_dl", (sx, -4.45, 1.18), (0.3, 2.0, 2.4), dark, bevel=0.06)
    K.rbox("nw_rm_dw", (6.45, -4.4, 1.9), (1.6, 1.86, 0.86), low, bevel=0.06)
    B = K.Batch("nw_rm_np")
    K.bundle(B, 4.75, -4.4, 2.6, 1.7, 1.25, 0.34, 0, 8.0, strap=None, marks=True)
    K.bundle(B, -6.5, -4.3, 0.0, 2.1, 1.6, 0.62, 1, 5.0)
    K.bundle(B, -6.45, -4.25, 0.62, 2.0, 1.5, 0.6, 0, -7.0)
    K.bundle(B, -6.5, -4.3, 1.22, 2.0, 1.5, 0.56, 3, 4.0, strap=None, marks=True)
    K.bev(B.build(), 0.03)
    lampm = K.M("nw_rm_lamp", "#e2675a", 0.5)
    G = K.SB("nw_rm_lamp")
    K.cyl(G, (6.7, -5.0, 2.58), (0, 0, 1), 0.46, 0.16, lampm, sides=28)
    K.capsule(G, (6.7, -5.0, 2.7), (6.9, -5.0, 3.9), 0.09, lampm, 14)
    K.capsule(G, (6.9, -5.0, 3.9), (6.25, -4.7, 4.5), 0.09, lampm, 14)
    K.cyl(G, (6.25, -4.7, 4.62), (-0.35, 0.2, -1.0), 0.24, 0.8, lampm, sides=28, r1=0.62)
    K.smooth(G.build())
    if dawn:
        G = K.SB("nw_rm_bulb")
        K.ball(G, (6.0, -4.56, 3.94), 0.36, 0.36, 0.36, K.glow("#ffe2a4", 2.6), 20, 12)
        G.build(shadows=False)
        K.light((5.9, -4.3, 3.6), "#ffc878", 130.0, 0.5)
    # ---------------- 창 밖: 동네 지붕과 나무
    B = K.Batch("nw_rm_out")
    cols = ("#8894c0", "#7c86b4", "#98a0c8") if dawn else ("#f4dcb8", "#f0c8a8", "#dfe6d2")
    roofs = ("#54609c", "#4c5490") if dawn else ("#d9785c", "#5f9cb0")
    for i in range(7):
        x, y, h = -21.0 + i * 7.6, -25.0 - (i % 3) * 5.0, 4.0 + (i * 5 % 3) * 1.3
        B.box((x, y, h / 2 - 3.0), (6.0, 5.0, h + 6.0), K.M("nw_rm_h%d%d" % (dawn, i % 3), cols[i % 3], 0.9))
        B.cone((x, y, h), 5.0, 0.0, 2.8, K.M("nw_rm_r%d%d" % (dawn, i % 2), roofs[i % 2], 0.9), 4, 0.7854)
        if dawn and i % 3 == 1:
            B.box((x + 0.6, y + 2.5, h - 1.6), (1.5, 0.3, 1.5), K.glow("#ffd890", 1.6))
    B.build(shadows=False)
    S.plane("nw_rm_ground", -160.0, -160.0, 160.0, -6.6, -6.0, K.M("nw_rm_gr%d" % dawn, "#5c6ca0" if dawn else "#9ccc86", 0.95))
    # ---------------- 빛
    if dawn:
        K.area((0.0, 3.0, CEIL - 0.9), "#a8bcf0", 420.0, size=8.0).data.use_shadow = True
        K.area((5.0, 5.0, 6.5), "#ffd0a0", 260.0, size=6.0)
        K.front_fill("#c4d0f8", 0.75)
    else:
        K.area((0.0, 2.0, CEIL - 0.9), "#fff2de", 560.0, size=8.0).data.use_shadow = True
        K.front_fill("#fff6ec", 1.1)
    for y in (18.0, 33.0):
        K.area((0.0, y, CEIL - 0.9), "#a8bcf0" if dawn else "#fff2de", 300.0 if dawn else 560.0, size=8.0)

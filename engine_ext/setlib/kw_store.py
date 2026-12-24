# -*- coding: utf-8 -*-
"""kw_store: 31편 언덕 위 작은 편의점 안 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 방 [-6.7..6.7, -5..18], 천장 9.6. 앞 벽 y=18 (카메라가 y 17 을 넘으면 숨음), 가운데 자동문 자리 폭 3.4 높이 5.6 비움 (문은 소품 kw_door).
- 계산대 가운데 (0, 0), 폭 6 깊이 1.6, 윗면 2.1. 화면 왼쪽(x 2.05) 찐빵 찜기(틀만), 화면 오른쪽(x -2.1) 계산기.
- 작은 의자 (0, -2.2), 앉는 면 0.8 (SEATS throne). 서는 자리 (±2.0, -1.9).
- 옆벽 상품 선반: |x| 5.25~6.7, y -3..13. 뒤 벽: 등불 (0, -3.6, 가운데 z 7.4), 스위치 (-1.9, -5, 4.6), 창 x ±4.3.
룩: kw_store_day / kw_store_night / kw_store_off / kw_store_glow / kw_store_relight(불을 다시 켜는 장면: 벽 등불은 앞의 등불 소품으로 내려와 있어 고리만 남음)
"""
import math
import random

import kw_kitb as W
import pk_kita as P
import sets as S

K, M = W.K, W.M
X, YB, YF, CEIL = 6.7, -5.0, 18.0, 9.6


def floor_mat():
    def mk(nm):
        n = K.Nodes(nm, 0.42, 0.3)
        i = n.math("ADD", n.math("FLOOR", n.math("DIVIDE", n.math("ADD", n.x, 1.2), 2.4)), n.math("FLOOR", n.math("DIVIDE", n.y, 2.4)))
        a = n.math("GREATER_THAN", n.math("FLOORED_MODULO", i, 2.0), 0.5)
        return n.done(n.mix(a, "#dcc8ae", "#ccb2a0"))
    return K.cached("kw_floor", mk)


def shelves(s, rng):
    """옆벽 선반 세 칸 (s=+1 화면 왼쪽)."""
    fr, bk, bd = M("kw_sh_frame", "#efe0c4", 0.55), M("kw_sh_back", "#b98a9c", 0.85, spec=0.1), M("kw_sh_board", "#fbf3e0", 0.5)
    plum = M("kw_plum", W.PLUM, 0.55)
    B, G, F = K.Batch("kw_gd"), K.SB("kw_gdr"), K.Batch("kw_shelf")
    for u, (y0, y1) in enumerate(((-3.0, 2.2), (2.4, 7.6), (7.8, 13.0))):
        yc, L = (y0 + y1) / 2, y1 - y0
        F.box((s * (X - 0.1), yc, 2.95), (0.3, L - 0.2, 6.0), bk)
        for y in (y0 + 0.12, y1 - 0.12):
            F.box((s * (X - 0.68), y, 3.0), (1.44, 0.24, 6.2), fr)
        F.box((s * (X - 0.7), yc, 0.16), (1.34, L - 0.3, 0.5), plum)
        for k, z in enumerate((0.42, 1.86, 3.24, 4.56)):
            if k:
                F.box((s * (X - 0.68), yc, z - 0.08), (1.3, L - 0.34, 0.16), bd)
            W.fill_shelf(B, G, y0 + 0.3, y1 - 0.3, s * (X - 0.8), z, 0.86, 1.02, True, rng, u * 7 + k * 5 + (s > 0))
        K.rbox("kw_sh_head", (s * (X - 0.7), yc, 6.3), (1.56, L + 0.14, 0.9), plum, bevel=0.1)
        W.picto("kw_sh_pic", s * (X - 1.46), yc, 6.32, 0.62, yaw=90.0 * s, on=LIT, e=1.2)
    K.bev(F.build(), 0.04)
    K.bev(B.build(), 0.06)
    G.build()


def counter(on):
    wood, plum, cream = M("kw_wood_top", "#d9a468", 0.45, spec=0.3), M("kw_plum", W.PLUM, 0.55), M("kw_cream", W.CREAM, 0.6)
    K.rbox("kw_ct_body", (0, 0, 0.98), (5.7, 1.3, 1.9), plum, bevel=0.1)
    K.rbox("kw_ct_top", (0, 0, 1.98), (6.0, 1.6, 0.24), wood, bevel=0.08)
    K.rbox("kw_ct_kick", (0, 0.04, 0.12), (5.86, 1.46, 0.3), M("kw_plum_d", W.PLUM_D, 0.6), bevel=0.05)
    for x in (-1.9, 1.9):
        K.rbox("kw_ct_pan", (x, 0.64, 1.08), (1.5, 0.2, 1.2), cream, bevel=0.07)
    W.picto("kw_ct_pic", 0.0, 0.62, 1.08, 0.72, on=on, e=1.3)
    # 계산기: 둥근 몸통 + 비스듬한 판 (글자 없는 큰 단추 세 개)
    x = -2.1
    K.rbox("kw_rg_b", (x, -0.12, 2.36), (1.36, 1.0, 0.56), cream, bevel=0.12, seg=4)
    K.rbox("kw_rg_n", (x, -0.18, 2.78), (0.36, 0.3, 0.5), plum, bevel=0.06)
    a = math.radians(14.0)
    K.rbox("kw_rg_s", (x, -0.16, 3.14), (1.16, 0.2, 0.74), plum, bevel=0.08, rot=(a, 0, 0))
    K.rbox("kw_rg_g", (x, -0.3, 3.17), (0.92, 0.12, 0.5), W.glow("#ffe0a0", 1.1) if on else M("kw_rg_off", "#64709a", 0.5), bevel=0.04, rot=(a, 0, 0))
    G = K.SB("kw_rg_d")
    K.cyl(G, (x, 0.34, 2.36), (0, 1, 0), 0.14, 0.12, M("kw_brass", "#d8a548", 0.4, spec=0.4), sides=24)
    # 사탕 그릇
    K.loft(G, [K.oval(-0.75, 0.2, 2.08 + z, r, r, 32) for r, z in ((0.26, 0.0), (0.42, 0.14), (0.48, 0.34), (0.42, 0.34))], cream, True, True)
    for i, (dx, dy) in enumerate(((-0.18, 0.08), (0.16, 0.12), (0.0, -0.16), (0.02, 0.05))):
        K.ball(G, (-0.75 + dx, 0.2 + dy, 2.46 + 0.1 * (i == 3)), 0.17, 0.17, 0.15, M("kw_gd_" + W.GOODS[i * 2][1:], W.GOODS[i * 2], 0.6), 20, 11)
    G.build()


def steamer(on, steam):
    """찐빵 찜기: 유리 없이 굵은 틀, 두 단, 하얀 찐빵, 위에 둥근 지붕."""
    x, y, z = 2.05, -0.05, 2.1
    brass, plum, cream = M("kw_brass", "#d8a548", 0.4, spec=0.4), M("kw_plum", W.PLUM, 0.55), M("kw_cream", W.CREAM, 0.6)
    K.rbox("kw_st_b", (x, y, z + 0.16), (1.7, 1.2, 0.38), plum, bevel=0.08)
    G = K.SB("kw_st")
    for a in (-1, 1):
        for b in (-1, 1):
            K.capsule(G, (x + a * 0.72, y + b * 0.47, z + 0.3), (x + a * 0.72, y + b * 0.47, z + 1.7), 0.085, brass, 16)
    K.rbox("kw_st_m", (x, y, z + 0.98), (1.56, 1.06, 0.12), cream, bevel=0.04)
    K.rbox("kw_st_r", (x, y, z + 1.78), (1.76, 1.26, 0.24), plum, bevel=0.1)
    K.rbox("kw_st_r2", (x, y, z + 1.96), (1.1, 0.8, 0.24), plum, bevel=0.1)
    bun, tip = M("kw_bun", "#fff6e6", 0.85, spec=0.08), M("kw_bun_tip", "#f2dcbc", 0.85, spec=0.08)
    for zz in (z + 0.34, z + 1.03):
        for i, (dx, dy) in enumerate(((-0.4, 0.2), (0.12, 0.24), (-0.14, -0.22), (0.4, -0.2))):
            K.loft(G, [K.oval(x + dx, y + dy, zz + h, r, r, 28) for r, h in ((0.2, -0.02), (0.265, 0.05), (0.275, 0.15), (0.2, 0.29), (0.09, 0.36), (0.02, 0.38))], bun)
            K.ball(G, (x + dx, y + dy, zz + 0.37), 0.06, 0.06, 0.05, tip, 14, 8)
    G.build()
    if on:
        K.rbox("kw_st_l", (x, y - 0.1, z + 1.62), (1.0, 0.5, 0.1), W.glow("#ffd890", 1.6), bevel=0.03)
    if steam:
        P.steam(x, y - 0.1, z + 2.2, 0.26, n=5, h=1.7)


def throne():
    """계산대 뒤 작은 의자 (소품 kw_chair_big 과 같은 모양): 봉우리 셋 등받이, 등불 표시, 자두색 방석 (앉는 면 0.8)."""
    import bpy
    w, lt, dk = M("kw_ch_wood", "#8a5230", 0.7), M("kw_ch_lt", "#b87a48", 0.65), M("kw_ch_dk", "#5e3520", 0.7)
    x, y = 0.0, -2.2
    K.rbox("kw_th_s", (x, y, 0.55), (1.64, 1.46, 0.15), lt, bevel=0.06, seg=4)
    G = K.SB("kw_th")
    for s in (-1, 1):
        K.capsule(G, (x + s * 0.68, y + 0.57, 0.06), (x + s * 0.63, y + 0.53, 0.52), 0.1, w, 22)
        K.capsule(G, (x + s * 0.68, y - 0.65, 0.06), (x + s * 0.64, y - 0.58, 0.56), 0.1, w, 22)
        K.capsule(G, (x + s * 0.64, y - 0.6, 0.56), (x + s * 0.7, y - 0.82, 1.98), 0.1, w, 22)
        K.ball(G, (x + s * 0.7, y - 0.83, 2.06), 0.13, 0.13, 0.13, lt, 22, 12)
        K.capsule(G, (x + s * 0.66, y + 0.55, 0.28), (x + s * 0.66, y - 0.61, 0.28), 0.06, dk, 16)
    r = []
    for q, z in ((0.8, 0.6), (0.97, 0.65), (1.0, 0.7), (0.97, 0.745), (0.86, 0.78), (0.6, 0.797), (0.02, 0.8)):
        r.append([(a, b, z) for a, b, _ in K.oval(x, y + 0.02, z, 0.74 * q, 0.65 * q, 44, 5.0)])
    K.loft(G, r, M("kw_cushion", W.PLUM, 0.9, spec=0.08))
    G.build()
    d, e = W.Shape(), lambda u, c, v: math.exp(-((u - c) / v) ** 2)                                          # noqa: E731
    top = []
    for i in range(49):
        u = 1.5 - 3.0 * i / 48
        top.append((u * 0.43, (0.5 + 0.62 * e(u, 0.0, 0.42) + 0.34 * (e(u, -1.0, 0.36) + e(u, 1.0, 0.36))) * 0.46))
    d.prism([(-0.645, -0.2), (0.645, -0.2)] + top, -0.06, 0.06, lt, bevel=0.02)
    d.prism([(-0.65, -0.68), (0.65, -0.68), (0.65, -0.46), (-0.65, -0.46)], -0.05, 0.05, lt, bevel=0.03)
    ob = S._link(bpy.data.objects.new("kw_th_b", d.done("kw_th_b")))
    ob.location, ob.rotation_euler = (x, y - 0.78, 1.78), (math.radians(8.8), 0.0, 0.0)
    m = W.picto("kw_th_m", 0.0, 0.0, 0.1, 0.26, on=False, disc=False, mat=M("kw_ch_amber", "#f2a93b", 0.5))
    m.parent = ob


def back_wall(lk, on):
    wall, plum, cream = M("kw_wall", "#f0dfc4", 0.9, spec=0.08), M("kw_plum", W.PLUM, 0.55), M("kw_cream", W.CREAM, 0.6)
    wood = M("kw_wood", "#a8703f", 0.55)
    with K.cut((0.0, YB + 0.3, 0.0), (0.0, 1.0, 0.0)):
        B = K.Batch("kw_bw")
        K.wall_open(B, "x", YB, 1, -X - 0.5, X + 0.5, CEIL + 0.1, [(-4.3, 2.9, 3.9, 7.5), (4.3, 2.9, 3.9, 7.5)], wall)
        B.build()
        B = K.Batch("kw_bw2")
        B.box((0.0, YB + 0.06, 1.3), (2 * X, 0.28, 2.7), plum)
        B.box((0.0, YB + 0.1, 2.72), (2 * X, 0.44, 0.24), cream)
        B.box((0.0, YB + 0.08, 9.1), (2 * X, 0.36, 0.8), plum)
        for s in (-1, 1):                                                                                    # 창틀: 굵은 테와 세로 살 하나
            for dx in (-1.5, 1.5):
                B.box((s * 4.3 + dx, YB - 0.02, 5.7), (0.34, 0.5, 3.84), wood)
            for z in (3.86, 7.54):
                B.box((s * 4.3, YB + 0.0, z), (3.5, 0.62, 0.34), wood)
            B.box((s * 4.3, YB - 0.14, 5.7), (0.22, 0.3, 3.5), wood)
        K.bev(B.build(), 0.05)
        # 등불 자리: 낡은 나무 판 + 벽에서 나온 굵은 팔에 매달림
        K.rbox("kw_lp_pl", (0.0, YB + 0.2, 7.4), (1.9, 0.34, 3.2), wood, bevel=0.12)
        G = K.SB("kw_lp_arm")
        iron = M("kw_brass", "#d8a548", 0.4, spec=0.4)
        K.capsule(G, (0.0, YB + 0.2, 8.66), (0.0, YB + 1.62, 8.66), 0.08, iron, 18)
        K.capsule(G, (0.0, YB + 0.24, 7.98), (0.0, YB + 0.86, 8.62), 0.08, iron, 16)
        G.build()
        if lk.get("kw") != "relight":
            W.lamp(0.0, YB + 1.42, 8.88, 1.3, on)
        # 스위치 (kw_switch_big 의 작은 모양 자리): 크림 판 + 자두색 누름판, 켜지면 위, 꺼지면 아래가 눌림
        K.rbox("kw_sw_p", (-1.9, YB + 0.06, 4.6), (0.74, 0.24, 1.0), cream, bevel=0.07)
        K.rbox("kw_sw_k", (-1.9, YB + 0.2, 4.6), (0.38, 0.2, 0.56), plum, bevel=0.05, rot=(math.radians(-12 if on else 12), 0, 0))
        # 뒤쪽 낮은 장과 큰 통들 (창 아래)
        B, G = K.Batch("kw_gd"), K.SB("kw_gdr")
        rng = random.Random(3107)
        for s in (-1, 1):
            K.rbox("kw_cab", (s * 4.3, YB + 0.86, 1.0), (3.0, 1.4, 2.0), cream, bevel=0.08)
            K.rbox("kw_cabt", (s * 4.3, YB + 0.9, 2.1), (3.2, 1.56, 0.24), M("kw_wood_top", "#d9a468", 0.45, spec=0.3), bevel=0.07)
            for d in (-0.7, 0.7):
                K.rbox("kw_cabd", (s * 4.3 + d, YB + 1.58, 1.0), (1.16, 0.18, 1.5), plum, bevel=0.06)
            W.fill_shelf(B, G, s * 4.3 - 1.45, s * 4.3 + 1.45, YB + 0.9, 2.2, 0.86, 1.1, False, rng, 4 + s)
        K.bev(B.build(), 0.06)
        G.build()


def side_walls(rng):
    wall, plum, cream = M("kw_wall", "#f0dfc4", 0.9, spec=0.08), M("kw_plum", W.PLUM, 0.55), M("kw_cream", W.CREAM, 0.6)
    for s in (-1, 1):
        with K.cut((s * (X - 0.3), 0.0, 0.0), (-s * 1.0, 0.0, 0.0)):
            B = K.Batch("kw_sw")
            K.wall_open(B, "y", s * X, -s, YB, YF + 0.5, CEIL + 0.1, [], wall)
            B.build()
            B = K.Batch("kw_sw2")
            yc, L = (YB + YF) / 2, YF - YB - 0.5
            B.box((s * (X - 0.02), yc, 9.1), (0.32, L, 0.8), plum)
            B.box((s * (X - 0.02), 15.6, 1.3), (0.28, 4.6, 2.7), plum)
            B.box((s * (X - 0.06), 15.6, 2.72), (0.44, 4.74, 0.24), cream)
            K.bev(B.build(), 0.05)
            shelves(s, rng)


def front_wall(lk, on):
    wall, plum, cream = M("kw_wall", "#f0dfc4", 0.9, spec=0.08), M("kw_plum", W.PLUM, 0.55), M("kw_cream", W.CREAM, 0.6)
    with K.cut((0.0, YF - 1.0, 0.0), (0.0, -1.0, 0.0)):
        B = K.Batch("kw_fw")
        K.wall_open(B, "x", YF, -1, -X - 0.1, X + 0.1, CEIL + 0.05, [(-4.45, 3.4, 1.7, 6.3), (0.0, 3.4, 0.0, 5.6), (4.45, 3.4, 1.7, 6.3)], wall)
        B.build()
        B = K.Batch("kw_fw2")
        for s in (-1, 1):
            B.box((s * 1.92, YF - 0.04, 2.95), (0.52, 0.66, 5.9), plum)                                       # 문틀
            for dx in (-1.74, 1.74):
                B.box((s * 4.45 + dx, YF - 0.02, 4.0), (0.36, 0.66, 4.8), plum)
            for z in (1.66, 6.34):
                B.box((s * 4.45, YF - 0.0, z), (4.06, 0.8, 0.36), plum)
            B.box((s * 4.45, YF + 0.1, 4.0), (0.24, 0.4, 4.5), plum)
        B.box((0.0, YF - 0.06, 5.86), (4.5, 0.84, 0.5), plum)
        B.box((0.0, YF - 0.1, 9.1), (2 * X, 0.36, 0.8), plum)
        K.bev(B.build(), 0.05)
        W.picto("kw_fw_pic", 0.0, YF, 7.5, 0.9, yaw=180.0, on=on)


def ceiling(on, kw):
    plum = M("kw_plum", W.PLUM, 0.55)
    with K.cut((0.0, 0.0, CEIL + 0.22), (0.0, 0.0, -1.0)):
        B = K.Batch("kw_cl")
        B.box((0.0, (YB + YF) / 2, CEIL + 0.25), (2 * X + 1.0, YF - YB + 1.2, 0.5), M("kw_ceil", "#efe2cc", 0.92, spec=0.05))
        B.build()
        shade = {"day": "#fff0d4", "night": "#fff0d4", "glow": "#ffcb7c"}.get(kw)
        G = K.SB("kw_pend")
        for x in (-3.3, 3.3):
            for y in (2.2, 8.2, 14.2):
                K.cyl(G, (x, y, 8.6), (0, 0, 1), 0.075, 1.2, plum, sides=16)
                K.loft(G, [K.oval(x, y, 7.9 + z, r, r, 40) for r, z in ((0.92, 0.0), (0.98, 0.08), (0.8, 0.42), (0.34, 0.76), (0.12, 0.86))], plum, False, True)
                K.loft(G, [K.oval(x, y, 7.9 + z, r, r, 40) for r, z in ((0.02, -0.2), (0.4, -0.16), (0.74, -0.02), (0.84, 0.1), (0.7, 0.3), (0.05, 0.4))],
                       W.glow(shade, 1.7) if on else M("kw_bulb_off", "#9aa6c8", 0.5))
        G.build()


def forward():
    """앞 벽 밖(y 18~46)으로 이어진 바닥·옆벽·천장: 카메라가 앞 벽 밖에서 넓게 볼 때만 보임 (안에서 문밖을 볼 때는 숨음)."""
    ye = 46.0
    wall, plum, cream = M("kw_wall", "#f0dfc4", 0.9, spec=0.08), M("kw_plum", W.PLUM, 0.55), M("kw_cream", W.CREAM, 0.6)
    with K.cut((0.0, YF - 1.0, 0.0), (0.0, 1.0, 0.0)):
        B = K.Batch("kw_fwd")
        a, b, c = YF + 0.45, YF + 0.5, YF + 0.6
        B.box((0.0, (a + ye) / 2, -0.5), (2 * X + 1.0, ye - a, 1.0), floor_mat())
        B.box((0.0, (c + ye) / 2, CEIL + 0.25), (2 * X + 1.0, ye - c, 0.5), M("kw_ceil", "#efe2cc", 0.92, spec=0.05))
        for s in (-1, 1):
            B.box((s * (X + 0.25), (b + ye) / 2, CEIL / 2), (0.5, ye - b, CEIL + 0.3), wall)
            B.box((s * (X - 0.02), (YF - 0.25 + ye) / 2, 9.1), (0.32, ye - YF + 0.25, 0.8), plum)
            B.box((s * (X - 0.02), (YF - 0.1 + ye) / 2, 1.3), (0.28, ye - YF + 0.1, 2.7), plum)
            B.box((s * (X - 0.06), (YF - 0.03 + ye) / 2, 2.72), (0.44, ye - YF + 0.03, 0.24), cream)
        B.build()


def outside(kw, rng):
    """창과 문밖: 언덕 마당 길, 둥근 나무, 멀리 낮은 집과 산."""
    day = kw == "day"
    n = K.Nodes("kw_out_g_" + kw, 0.95, 0.05)
    grass = n.blotch(*(("#8cbc68", "#7bad5c") if day else ("#4a6f86", "#42647e")), 0.05)
    d = n.math("ABSOLUTE", n.x)
    n_mat = n.done(n.mix(n.math("LESS_THAN", d, 2.8), grass, "#dcc7a2" if day else "#7d86a8"))
    if day:                                                                                                  # 햇빛 없이도 낮처럼 밝게
        n_mat = W.F("kw_out_day", "#a9c87e", True, True)
    S.plane("kw_out_gf", -260.0, YF + 0.45, 260.0, 320.0, -0.12, n_mat)
    S.plane("kw_out_gb", -260.0, -320.0, 260.0, YB - 0.45, -0.12, n_mat)
    W.trees("kw_out_t", [(9, 34, 1.2), (-10, 37, 1.3), (17, 46, 1.6), (-19, 48, 1.7), (7.5, -22, 1.1), (-9.5, -26, 1.3), (17, -34, 1.6), (-19, -36, 1.5)], -0.12, day, inside=True)
    W.houses("kw_out_h", [(6.5, 62, 178), (-7, 70, 184), (16, 74, 180), (-17, 80, 175), (30, 84, 190), (-32, 88, 170), (2, 98, 180), (13, -60, 0), (-14, -64, 4), (24, -64, 0), (-23, -68, 6), (44, -78, -8), (-44, -80, 8)], -0.12, day, inside=True)
    W.hills("kw_out_m", [(-70, 190, 90, 32), (60, 210, 100, 40), (0, 250, 120, 48), (-60, -170, 80, 34), (56, -190, 90, 42), (0, -240, 130, 52)], day, inside=True)


def build(rng, lk):
    global LIT
    kw = lk.get("kw", "day")
    LIT = on = kw not in ("off", "relight")
    rng = random.Random(3101)
    F = K.Batch("kw_fl")
    F.box((0.0, (YB + YF) / 2, -0.5), (2 * X + 1.0, YF - YB + 0.9, 1.0), floor_mat())
    F.build()
    back_wall(lk, on)
    side_walls(rng)
    front_wall(lk, on)
    forward()
    ceiling(on, kw)
    counter(on)
    steamer(on, on)
    throne()
    outside(kw, rng)
    if kw != "day":
        W.moon(46.0, -230.0, 30.0, 9.0)
        W.moon(-52.0, 260.0, 52.0, 11.0)
    # ---------------- 빛
    if on:
        col, e, fill, fe = {"day": ("#fff2e2", 450.0, "#fff8f2", 0.95), "night": ("#ffeedb", 460.0, "#fff4ee", 0.95),
                            "glow": ("#ffc88a", 400.0, "#ffe6cc", 0.8)}[kw]
        for y, q in ((1.5, 1.0), (7.5, 0.9), (13.0, 0.6)):
            K.area((0.3, y, CEIL - 0.9), col, e * q, size=5.0).data.use_shadow = y < 12
        K.front_fill(fill, fe)
        S.sun(0.35, 14.0, 180.0, fill, 20.0, False).data.specular_factor = 0.0
        S.point((0.0, YB + 3.2, 5.8), "#ffb45c", 190.0 if kw == "glow" else 50.0, 0.7)
    elif kw == "relight":
        W.spot((4.6, 14.0, 9.0), (-0.4, -0.6, 2.2), 50.0, 1500.0, "#d4e0ff")
        for s in (-1, 1):
            W.spot((s * 4.3, YB + 0.5, 6.6), (s * 1.6, 5.0, 0.0), 62.0, 500.0, "#a8c0ff")
        K.front_fill("#b8c8f8", 0.4)
        S.sun(0.3, 14.0, 180.0, "#b0c4ff", 20.0, False).data.specular_factor = 0.0
        for p, e, r in (((0.0, 3.6, 2.7), 230.0, 0.8), ((0.0, 10.5, 4.2), 330.0, 1.2)):                      # 등불 자리의 온기 / 등불 앞면
            o = S.point(p, "#ffb060", e, r)
            o.data.use_shadow, o.data.specular_factor = False, 0.2
    else:
        W.spot((4.6, 14.0, 9.0), (-0.4, -0.6, 2.2), 50.0, 4200.0, "#d4e0ff")
        for s in (-1, 1):
            W.spot((s * 4.3, YB + 0.5, 6.6), (s * 1.6, 5.0, 0.0), 62.0, 700.0, "#a8c0ff")
        K.front_fill("#b8c8f8", 0.72)
        S.sun(0.35, 14.0, 180.0, "#b0c4ff", 20.0, False).data.specular_factor = 0.0

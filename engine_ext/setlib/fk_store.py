# -*- coding: utf-8 -*-
"""fk_store: 36편 대피소 식량 창고 (engine_ext 2026-12, 전부 직접 모델링, 벽 글씨는 OFL 글꼴).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 방: x ±6.4, y -6..28, 천장 10.4. 뒷벽 y -6 에 분필 글씨 여섯 줄 (z 7.4 6.2 / 4.9 3.8 2.7 1.6, 가운데 x 0.25, 폭 6.2 이하).
- fk_store_full: 상자 3칸 x 3층이 글씨 앞을 막음 (x ±3.4, y -5.9..-4.2, 위 z 5.55). fk_store_low: 화면 왼쪽에 두 개만 남음.
- 화면 왼쪽 벽 (x 6.4): 안에서 잠그는 철문 (y 2). 화면 오른쪽 벽: 통조림 선반.
- +lift: 뒷벽 x -4.4 (폭 3, 높이 7) 의 숨은 문이 열려 통로와 불 켜진 승강기 안이 보임.
- +broken: 천장 판이 내려앉음. 받치는 면 z 5.9 (x -4..3, y -1..3).
룩: fk_store_full / fk_store_low, 뒤에 +dark +lift +broken
"""
import math
import random

import fk_kitb as W
import sets as S

X, YB, YE, CEIL = 6.4, -6.0, 28.0, 10.4
TX = 0.25
LINES = (("밤마다 한 명이,", 7.4), ("가짜로 바뀐다.", 6.2), ("무서워 말고,", 4.9), ("따라가라.", 3.8), ("진짜는,", 2.7), ("아래에 있다.", 1.6))
DX, DW, DH = -4.4, 3.0, 7.0


def lift_view(m):
    """숨은 문 뒤: 어두운 통로 끝에 불 켜진 놋쇠 승강기."""
    B = W.Batch("fk_pass")
    y0, y1, y2 = YB - 0.5, -10.6, -14.4
    for s in (-1, 1):
        B.box((DX + s * (DW / 2 + 0.2), (y0 + y1) / 2, DH / 2), (0.4, y0 - y1, DH + 0.4), m["trim"])
        B.box((DX + s * (DW / 2 + 0.16), (y1 + y2) / 2, DH / 2), (0.4, y1 - y2, DH + 0.4), m["brass"])
        B.box((DX + s * (DW / 2 - 0.1), y1, DH / 2), (0.36, 0.5, DH), m["brass3"])
    B.box((DX, (y0 + y1) / 2, DH + 0.2), (DW + 0.8, y0 - y1, 0.4), m["trim"])
    B.box((DX, (y1 + y2) / 2, DH + 0.16), (DW + 0.7, y1 - y2, 0.4), m["brass2"])
    B.box((DX, y1, DH - 0.12), (DW - 0.1, 0.44, 0.36), m["brass3"])
    B.box((DX, y2 - 0.2, DH / 2), (DW + 0.7, 0.4, DH + 0.4), m["brass"])
    B.box((DX, (y0 + y1) / 2 - 0.3, -0.26), (DW + 0.8, y0 - y1 + 1.4, 0.5), m["floor"])
    B.box((DX, (y1 + y2) / 2, -0.2), (DW + 0.7, y1 - y2, 0.5), m["brass2"])
    B.build(shadows=False)
    W.rbox("fk_pan", (DX, y2 + 0.06, 3.5), (2.2, 0.24, 4.6), m["brass3"], bevel=0.1)
    W.rbox("fk_pan2", (DX, y2 + 0.16, 3.5), (1.7, 0.24, 4.1), m["brass"], bevel=0.1)
    G = W.SB("fk_lampv")
    W.ball(G, (DX, -12.4, DH - 0.1), 0.8, 0.8, 0.42, W.glow("#ffe6a4", 2.0), 32, 16)
    G.build(shadows=False)
    W.light((DX, -12.2, 5.2), "#ffcc80", 420.0, 0.6, False)
    W.area((DX, YB + 1.8, 6.2), "#ffcf88", 120.0, size=2.6)                                                  # 문 앞 바닥에 번지는 온기


def iron_door(m):
    """안쪽에서 잠그는 두꺼운 철문 (화면 왼쪽 벽, y 2): 굵은 빗장 두 개와 둥근 손잡이 바퀴."""
    x, y = X, 2.0
    W.rbox("fk_df", (x - 0.02, y, 3.7), (0.7, 5.0, 7.8), m["trim"], bevel=0.12)
    W.rbox("fk_dl", (x - 0.22, y, 3.6), (0.6, 4.0, 7.0), m["iron"], bevel=0.12)
    for z in (1.5, 5.7):
        W.rbox("fk_dp", (x - 0.5, y, z), (0.2, 3.2, 1.5), m["iron2"], bevel=0.08)
    for z in (2.65, 4.55):
        W.rbox("fk_dbar", (x - 0.72, y + 0.2, z), (0.34, 4.4, 0.4), m["orange"], bevel=0.1)
        for q in (-1.5, 1.7):
            W.rbox("fk_dst", (x - 0.66, y + q, z), (0.62, 0.4, 0.8), m["iron2"], bevel=0.08)
    d = W.Shape()
    n = 36
    d.ring([(0.72 * math.cos(W.TAU * i / n), 0.72 * math.sin(W.TAU * i / n)) for i in range(n)], [(0.5 * math.cos(W.TAU * i / n), 0.5 * math.sin(W.TAU * i / n)) for i in range(n)], -0.1, 0.1, m["cream"], 0.05)
    for a in (0.0, W.TAU / 3, 2 * W.TAU / 3):
        c, s = math.cos(a + 0.5), math.sin(a + 0.5)
        d.prism([(-0.09 * s, 0.09 * c), (0.09 * s, -0.09 * c), (0.58 * c + 0.09 * s, 0.58 * s - 0.09 * c), (0.58 * c - 0.09 * s, 0.58 * s + 0.09 * c)], -0.06, 0.06, m["cream"], 0.02)
    W.disc(d, 0.0, 0.0, 0.2, -0.3, 0.16, m["iron2"])
    W.inst(d.done("fk_wheel"), x - 0.86, y, 3.6, 90)


def shelves(m, can, full, rng):
    """화면 오른쪽 벽 통조림 선반 (두꺼운 판 세 층). 앞 +x."""
    for y in (4.6, 11.4, 18.2):
        B = W.Batch("fk_shelf")
        for z in (0.5, 2.7, 4.9):
            B.box((-X + 0.62, y, z), (1.24, 5.6, 0.26), m["wood"])
        for q in (-2.7, 2.7):
            B.box((-X + 0.6, y + q, 3.0), (1.46, 0.32, 6.0), m["wood2"])
        W.bev(B.build(), 0.05)
        for i, z in enumerate((0.63, 2.83, 5.03)):
            for j in range(4):
                if full or (i, j) in ((1, 0), (2, 3)):
                    W.inst(can, -X + 0.68, y - 1.8 + 1.2 * j, z, -90 + rng.uniform(-5, 5), 1.08)


def rubble(m, rng):
    """+broken: 내려앉은 천장 판 세 조각, 굵은 금, 눈가루 더미."""
    def plate(pts, z0, z1, mt, name, loc=(0, 0, 0), rx=0.0, ry=0.0):
        d = W.Shape()
        d.prism([(x, -y) for x, y in pts], z0, z1, mt, 0.12)
        me = d.done(name)
        for v in me.vertices:                                                                                # (x, 두께, -y) -> (x, y, z)
            a = v.co.copy()
            v.co = (a.x, -a.z, a.y)
        me.flip_normals()
        me.update()
        return W.inst(me, *loc, rx=rx, ry=ry)
    plate([(-4.9, -1.9), (-1.6, -2.5), (1.4, -2.0), (4.0, -2.3), (4.3, 0.6), (3.8, 3.3), (1.8, 3.9), (-0.6, 3.5), (-2.8, 4.0), (-4.7, 3.4), (-4.4, 1.0)], 5.9, 6.95, m["slab"], "fk_plate")
    a = math.degrees(math.atan2(3.2, 2.3))
    plate([(0.0, -2.6), (3.9, -2.9), (4.1, 3.6), (0.2, 3.9)], 0.0, 0.9, m["slab"], "fk_plate2", (4.25, 0.0, 6.2), ry=-a)
    plate([(0.0, -2.6), (-3.9, -2.4), (-4.0, 3.4), (0.0, 3.7)], 0.0, 0.9, m["slab"], "fk_plate3", (-4.95, 0.0, 6.2), ry=a + 8)
    W.crack("fk_crackp", [(-3.8, 0.9), (-3.1, 0.3), (-2.6, 0.7), (-1.8, 0.0), (-1.2, 0.5), (-0.4, -0.2), (0.3, 0.4), (1.1, -0.1), (1.7, 0.4), (2.6, -0.3), (3.4, 0.2)], 0.42, m["dark"], 5.9,
            branches=(([(-1.8, 0.0), (-2.0, -0.7), (-1.6, -1.2), (-1.8, -1.7)], 0.3), ([(1.1, -0.1), (1.5, 0.9), (1.2, 1.6), (1.6, 2.4)], 0.3)))
    H = W.Batch("fk_hole")                                                                                   # 뚫린 천장 자리 (어두운 움푹)
    H.box((-0.3, 0.8, CEIL + 0.02), (9.6, 6.6, 0.12), m["dark"])
    H.build(shadows=False)
    G = W.SB("fk_snowp")
    for x, y, r, h in ((-2.4, 0.4, 1.9, 0.6), (0.6, 0.9, 2.2, 0.8), (2.6, 0.2, 1.4, 0.5)):                     # 판 위 눈
        W.ball(G, (x, y, 6.9), r, 1.7, h, m["snow"], 34, 16)
    for x, y, r, h in ((5.3, -3.6, 1.5, 0.9), (4.9, -1.6, 1.0, 0.5), (-5.2, 6.2, 1.1, 0.6), (5.4, 7.2, 1.2, 0.7), (-0.6, -4.7, 1.3, 0.5), (1.6, -5.0, 1.0, 0.4)):
        W.ball(G, (x, y, 0.0), r, r * 0.85, h, m["snow"], 34, 16)
    G.build()
    for x, y, s, yaw in ((4.3, -4.3, 0.9, 20), (5.4, 5.7, 0.8, -30), (-5.3, 7.6, 0.6, 15), (2.7, -4.7, 0.5, 40)):
        W.rbox("fk_rock", (x, y, 0.35 * s), (1.2 * s, 0.9 * s, 0.9 * s), m["slab"], bevel=0.14 * s, yaw=yaw)


def build(rng, lk):
    rng = random.Random(3601)
    m = W.mats()
    full, dark, lift, broken = lk.get("fk") == "full", bool(lk.get("dark")), lk.get("lift") is True, bool(lk.get("broken"))
    if lift:
        lk["lift"] = W.GRADE                                                                                 # +lift 가 색보정 값(lift)을 덮어쓰므로 되돌려 놓음
    ym = (YB + YE) / 2
    F = W.Batch("fk_floor")
    F.box((0.0, ym, -0.5), (2 * X + 1.0, YE - YB + 0.98, 1.0), m["floor"])
    F.build()
    B = W.Batch("fk_back")
    W.wall_open(B, "x", YB, 1, -X - 0.4, X + 0.4, CEIL + 0.1, [(DX, DW, 0.0, DH)] if lift else [], m["wall"])
    B.build()
    if lift:
        lift_view(m)
    for s in (-1, 1):
        with W.cut((s * (X - 0.3), 0.0, 0.0), (-s, 0.0, 0.0)):
            B = W.Batch("fk_side%d" % (s + 1))
            W.wall_open(B, "y", s * X, -s, YB - 0.44, YE + 0.4, CEIL + 0.1, [], m["wall"])
            B.build()
            C = W.Batch("fk_pil%d" % (s + 1))
            for y in (-3.4, 7.9, 14.8, 21.6) if s > 0 else (0.6, 8.0, 14.8, 21.6):
                C.box((s * (X - 0.14), y, CEIL / 2), (0.6, 0.9, CEIL + 0.1), m["trim"])
            W.bev(C.build(), 0.08)
            if s > 0:
                iron_door(m)
    with W.cut((0.0, YE - 0.2, 0.0), (0.0, -1.0, 0.0)):
        B = W.Batch("fk_front")
        B.box((0.0, YE + 0.25, CEIL / 2), (2 * X + 0.9, 0.5, CEIL + 0.3), m["wall"])
        B.build()
    with W.cut((0.0, 0.0, CEIL - 0.1), (0.0, 0.0, -1.0)):
        B = W.Batch("fk_ceilb")
        B.box((0.0, ym, CEIL + 0.3), (2 * X + 0.94, YE - YB + 0.94, 0.6), m["ceil"])
        B.build()
        C = W.Batch("fk_beam")
        for y in (-3.4, 7.9, 14.8, 21.6):
            C.box((0.0, y, CEIL - 0.2), (2 * X - 0.3, 1.02, 0.64), m["trim"])
        W.bev(C.build(), 0.08)
        G = W.SB("fk_pipe")
        W.capsule(G, (4.9, YB - 0.3, CEIL - 1.0), (4.9, YE + 0.3, CEIL - 1.0), 0.3, m["iron2"], 22)
        for y in (-3.4, 7.9, 14.8, 21.6):
            W.cyl(G, (4.9, y - 0.4, CEIL - 1.0), (0, 1, 0), 0.42, 0.8, m["iron"], sides=24)
        G.build(shadows=False)
    # ---------------- 벽 글씨 (full 에서는 상자가 아래 네 줄 자리를 막고 있어 위 두 줄만 만듦: 상자 틈으로 새지 않게)
    for k, (t, z) in enumerate(LINES[:2] if full else LINES):
        W.writing(t, TX, YB, z, 1.0, k)
    # ---------------- 상자와 선반
    cr, can = W.crate_mesh(m), W.can_mesh(m)
    if full:
        for i in range(3):
            for j in range(3):
                W.inst(cr, TX + (i - 1) * 2.2, YB + 0.92 + 0.03 * ((i + j) % 3), 0.01 + 1.84 * j, 0.0)
        W.inst(cr, 5.0, -4.5, 0.01, 8)
        W.inst(cr, 3.0, -3.0, 0.01, -5)
        W.inst(can, 3.3, -3.0, 1.83, 10)
    else:
        W.inst(cr, 5.0, YB + 1.0, 0.01, 0)
        W.inst(cr, 5.05, YB + 1.05, 1.85, 5)
        W.inst(can, 4.8, YB + 1.3, 3.66, -8)
    shelves(m, can, full, rng)
    for x, y, s in ((3.9, 17.0, 1.0), (-3.6, 24.0, 1.0), (3.4, 24.6, 1.0)):
        W.inst(cr, x, y, 0.01, 180 + 8 * s)
    if broken:
        rubble(m, rng)
    else:
        W.crack("fk_crackc", [(-4.6, 1.2), (-3.9, 1.9), (-3.2, 1.6), (-2.5, 2.5), (-1.9, 2.1), (-1.0, 3.1), (-0.3, 2.6), (0.5, 3.5), (1.1, 3.0), (2.0, 4.0), (2.7, 3.6), (3.6, 4.6)], 0.46, m["dark"], CEIL,
                branches=(([(-1.9, 2.1), (-1.5, 1.2), (-1.9, 0.5), (-1.4, -0.4), (-1.7, -1.2)], 0.34), ([(1.1, 3.0), (1.5, 2.1), (1.1, 1.4), (1.7, 0.6)], 0.32), ([(-0.3, 2.6), (-0.6, 3.7), (-0.1, 4.5), (-0.5, 5.4)], 0.3)))
    # ---------------- 빛
    if dark:
        from cv_kit import spot
        spot((0.25, 4.2, 9.9), (0.25, YB, 4.2), "#fff0cc", 4200.0, angle=62.0, blend=0.55, radius=0.3, shadow=False)
        for y in (2.0, 12.0):
            W.area((0.0, y, CEIL - 1.4), "#8ea6d8", 130.0, size=6.0)
        W.front_fill("#e6e2ec", 0.6)
        W.back_fill("#a8b8e0", 0.3)
        W.top_key("#c8d4f4", 0.5)
    else:
        if broken:
            W.lantern(4.4, 9.6, 8.2, CEIL, 420.0)
        else:
            W.lantern(3.5, 2.6, 8.3, CEIL, 900.0)
        W.area((0.2, 0.5 if not broken else 7.5, CEIL - 1.6), "#e6e4ea", 330.0, size=6.0)
        W.area((0.0, 14.0, CEIL - 1.6), "#d6deee", 330.0, size=7.0)
        W.front_fill("#fff0e2", 0.6)
        W.back_fill("#e2e4f0", 0.45)
        W.top_key("#fff0dc", 0.7)

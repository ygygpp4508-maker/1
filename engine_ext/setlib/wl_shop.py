# -*- coding: utf-8 -*-
"""wl_shop: 34편 제비의 자물쇠 가게 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 방 x -7..7, 뒤 벽 y=-5, 앞 벽 y=16 (카메라가 밖이면 숨음), 천장 9.4. 바닥·천장·옆벽은 y=45 까지 뻗음.
- 작업대: 가운데 (0,1.5), 폭 5, 깊이 1.8 (y 0.6..2.4), 윗면 z 2.2, 앞은 막힌 판. 가운데 x -1.5..1.5 비어 있음 (SURFACES bench).
  왼쪽 끝에 나무 받침 위 고치는 자물쇠, 오른쪽 끝에 연장 통.
- 일하는 자리: 작업대 뒤 (0,-0.6), 카메라를 봄. 뒤 무대 [-5.5..5.5, -3.2..0.2], 앞 무대 [-6..6, 3..15] 비어 있음.
- 뒤 벽: 가운데와 화면 오른쪽에 색색 자물쇠와 큰 열쇠, 화면 왼쪽 (x 4.2) 둥근 윗창 밖으로 마을 광장.
- 화면 오른쪽 벽 x -7, 가운데 y 6: 가게 문과 작은 놋쇠 종. 화면 왼쪽 벽: 서랍장.
룩: wl_shop_day.
"""
import math
import random

import sets as S
import wl_kitc as K

G, M = K.K, K.M
X, YB, YF, YE, CEIL = 7.0, -5.0, 16.0, 45.0, 9.4
WX, WR, W0, WS = 4.25, 1.75, 3.0, 5.6                                 # 창: 가운데 x, 반폭, 아래, 곧은 부분 끝

RED, TEAL, YEL, PUR, GRN, BLU, BRASS, ROSE = "#d8604e", "#4f9f9a", "#ecb84a", "#8d74b8", "#7fae62", "#5b8fc8", "#d9a441", "#e08aa0"


def build(rng, lk):
    rng = random.Random(3402)
    wall, low = M("wl_s_wall", "#f4e6cc", 0.95, spec=0.05), M("wl_s_low", "#7fa39a", 0.85, spec=0.08)
    dark, mid, light, pale = (K.wood(k) for k in ("dark", "mid", "light", "pale"))
    F = G.Batch("wl_s_floor")
    F.box((0.0, (YE + YB - 0.8) / 2, -0.5), (2 * X + 1.6, YE - YB + 0.8, 1.0),
          G.planks("wl_s_floor", ("#c39a6c", "#b98f62", "#cca577"), 1.75, rough=0.8, off=0.3))
    F.build()
    # ---------------- 뒤 벽
    with G.cut((0.0, YB + 0.3, 0.0), (0.0, 1.0, 0.0)):
        window_wall(wall)
        B = G.Batch("wl_s_back2")
        B.box((-0.1, YB + 0.04, 1.1), (2 * X, 0.26, 2.4), low)
        B.box((0.0, YB + 0.1, 2.38), (2 * X, 0.44, 0.24), light)
        for x in (-6.85, 1.95, 6.6):
            B.box((x, YB + 0.05, CEIL / 2), (0.44, 0.52, CEIL), dark)
        B.box((0.0, YB + 0.02, 8.5), (2 * X, 0.58, 0.56), dark)
        G.bev(B.build(), 0.07)
        board()
    # ---------------- 작업대
    bench()
    # ---------------- 화면 왼쪽 벽: 서랍장과 선반
    with G.cut((X - 0.3, 0.0, 0.0), (-1.0, 0.0, 0.0)):
        side_wall(1, wall, low, light, dark)
        K.rbox("wl_s_dr", (X - 0.72, 4.6, 1.9), (1.4, 5.0, 3.8), mid, bevel=0.1)
        K.rbox("wl_s_drt", (X - 0.76, 4.6, 3.92), (1.62, 5.3, 0.26), light, bevel=0.09)
        cs = (YEL, TEAL, ROSE, BLU, GRN, PUR)
        B = K.SB("wl_s_drk")
        for j in range(3):
            for i in range(3):
                y, z = 4.6 + (i - 1) * 1.58, 0.78 + 1.16 * j
                c = cs[(i + j * 2) % 6]
                K.rbox("wl_s_drd", (X - 1.44, y, z), (0.2, 1.38, 0.96), M("wl_s_d" + c[1:], c, 0.75, spec=0.12), bevel=0.08)
                K.ball(B, (X - 1.6, y, z), 0.13, 0.15, 0.15, M("wl_brass", BRASS, 0.42, spec=0.45), 20, 12)
        K.jug(B, X - 0.8, 3.0, 4.05, 0.85, "#c98a5c", "#f0e2c0")
        B.build()
        G2 = K.SB("wl_s_pl")
        G.pot_plant(G2, X - 0.85, 6.1, 0.6, random.Random(5), pot="#d9745c", z0=4.05)
        G2.build()
        K.rbox("wl_s_sh", (X - 0.55, 11.4, 5.2), (1.1, 4.6, 0.24), light, bevel=0.08)
        B = K.SB("wl_s_shl")
        for y in (9.8, 13.0):
            K.tube(B, [(X + 0.12, y, 4.26), (X - 0.5, y, 4.52), (X - 0.9, y, 5.12)], 0.1, K.iron(), 14, 5)
        for y, c, k in ((9.9, TEAL, "round"), (11.4, YEL, "square"), (12.9, RED, "shield")):
            K.lock(B, X - 0.6, y, 5.92, 0.58, c, kind=k, yaw=90.0)
        B.build()
    # ---------------- 화면 오른쪽 벽: 문과 종
    with G.cut((-X + 0.3, 0.0, 0.0), (1.0, 0.0, 0.0)):
        side_wall(-1, wall, low, light, dark, skip=(3.6, 8.4))
        door()
    # ---------------- 앞 벽 (반대 샷): 진열 창틀과 긴 의자
    with G.cut((0.0, YF - 1.4, 0.0), (0.0, -1.0, 0.0)):
        B = G.Batch("wl_s_front")
        B.box((0.0, YF + 0.4, CEIL / 2), (2 * X + 0.1, 0.8, CEIL + 0.3), wall)
        B.build()
        B = G.Batch("wl_s_front2")
        B.box((0.0, YF - 0.04, 1.1), (2 * X - 0.3, 0.26, 2.4), low)
        B.box((0.0, YF - 0.1, 2.38), (2 * X - 0.3, 0.44, 0.24), light)
        B.box((0.0, YF - 0.02, 8.5), (2 * X, 0.58, 0.56), dark)
        G.bev(B.build(), 0.07)
        K.rbox("wl_s_be", (0.0, YF - 1.0, 1.1), (6.0, 1.3, 0.26), light, bevel=0.09)
        for x in (-2.4, 2.4):
            K.rbox("wl_s_bl", (x, YF - 1.0, 0.5), (0.4, 1.1, 1.0), mid, bevel=0.09)
        K.rbox("wl_s_peg", (0.0, YF - 0.14, 6.6), (8.4, 0.34, 0.44), mid, bevel=0.08)
        B = K.SB("wl_s_fk")
        for i, x in enumerate((-3.4, -1.7, 0.0, 1.7, 3.4)):
            K.capsule(B, (x, YF - 0.2, 6.6), (x, YF - 0.62, 6.66), 0.09, K.iron(), 14)
            K.key(B, x, YF - 0.5, 5.98, 0.85, (BRASS, "#b87a4a", "#9aa2b0", RED, BRASS)[i], i % 3)
        B.build()
    # ---------------- 천장
    with G.cut((0.0, 0.0, CEIL + 0.22), (0.0, 0.0, -1.0)):
        B = G.Batch("wl_s_ceil")
        B.box((0.0, (YE + YB - 0.8) / 2, CEIL + 0.45), (2 * X + 1.6, YE - YB + 0.8, 0.9), M("wl_s_ceil", "#e6cfa6", 0.95, spec=0.04))
        B.build()
        B = G.Batch("wl_s_beam")
        for y in (-1.4, 4.0, 9.4, 14.6, 23.0, 32.0, 41.0):
            B.box((0.0, y, CEIL - 0.24), (2 * X + 0.4, 0.7, 0.76), mid)
        G.bev(B.build(), 0.08)
        L = K.SB("wl_s_lamp")
        for x in (-3.0, 3.0):
            y, z = 4.0, CEIL - 1.7
            K.cyl(L, (x, y, z + 0.4), (0, 0, 1), 0.08, 0.9, K.iron(), sides=16)
            K.loft(L, [K.oval(x, y, z + q, r, r, 34) for r, q in ((0.78, 0.0), (0.72, 0.12), (0.34, 0.46), (0.1, 0.56))], M("wl_s_shade", TEAL, 0.6, spec=0.2))
            K.ball(L, (x, y, z - 0.02), 0.34, 0.34, 0.32, G.glow("#ffeec0", 1.1), 28, 15)
        L.build(shadows=False)
    square()
    # ---------------- 빛
    k = G.area((0.8, 6.2, CEIL - 1.2), "#fff4e0", 640.0, size=6.5)
    k.data.specular_factor = 0.25
    for y, e in ((-1.6, 190.0), (21.5, 440.0), (33.0, 440.0)):
        a = G.area((0.0, y, CEIL - 1.2), "#fff2dc", e, size=5.5)
        a.data.use_shadow, a.data.specular_factor = False, 0.1
    G.front_fill("#fff6ec", 0.75)
    S.sun(0.5, 14.0, 180.0, "#fff2de", 20.0, False).data.specular_factor = 0.0


def window_wall(m):
    """뒤 벽 + 위가 둥근 창 구멍, 도톰한 창틀과 창턱 화분."""
    B = G.Batch("wl_s_back")
    N, t = 40, 0.8
    pts = [(WX - WR * math.cos(math.pi * k / N), WS + WR * math.sin(math.pi * k / N)) for k in range(N + 1)]
    vs, fs = B.parts.setdefault(m, ([], []))
    x0, x1, z1 = -X - 0.8, X + 0.8, CEIL + 0.2
    for y in (YB, YB - t):
        o = len(vs)
        for a, b in pts:
            vs += [(a, y, b), (a, y, z1)]
        for i in range(N):
            fs.append((o + 2 * i, o + 2 * i + 1, o + 2 * i + 3, o + 2 * i + 2))
        for a, b, c, d in ((x0, WX - WR, -0.2, z1), (WX + WR, x1, -0.2, z1), (WX - WR, WX + WR, -0.2, W0)):
            k = len(vs)
            vs += [(a, y, c), (b, y, c), (b, y, d), (a, y, d)]
            fs.append((k, k + 1, k + 2, k + 3))
    k = len(vs)
    loop = [(WX - WR, W0)] + pts + [(WX + WR, W0), (WX - WR, W0)]
    for a, b in loop:
        vs += [(a, YB, b), (a, YB - t, b)]
    for i in range(len(loop) - 1):
        fs.append((k + 2 * i, k + 2 * i + 1, k + 2 * i + 3, k + 2 * i + 2))
    B.build()
    fr = K.wood("light")
    B = K.SB("wl_s_wfr")
    y = YB + 0.02
    path = [(WX - WR, W0)] + [(WX - WR, W0 + 1.4)] + pts[::4] + [(WX + WR, W0 + 1.4), (WX + WR, W0)]
    K.tube(B, [(a, y, b) for a, b in path], 0.2, fr, 18, 4)
    K.capsule(B, (WX, YB - 0.3, W0), (WX, YB - 0.3, WS + WR), 0.11, fr, 16)
    K.capsule(B, (WX - WR, YB - 0.3, 5.3), (WX + WR, YB - 0.3, 5.3), 0.1, fr, 16)
    B.build()
    K.rbox("wl_s_sill", (WX, YB + 0.32, W0), (2 * WR + 0.9, 1.1, 0.26), fr, bevel=0.09)
    P = K.SB("wl_s_wpot")
    for x, c in ((WX - 1.05, "#e08aa0"), (WX + 1.05, "#ecb84a")):
        K.lathe(P, x, YB + 0.42, [(0.04, W0 + 0.12), (0.28, W0 + 0.12), (0.4, W0 + 0.62), (0.44, W0 + 0.66), (0.44, W0 + 0.78), (0.3, W0 + 0.8), (0.04, W0 + 0.76)], M("wl_s_pot", "#c9745a", 0.8, spec=0.1), 30)
        lm = M("wl_s_leaf", "#6fa35e", 0.85, spec=0.08)
        for k in range(6):
            a = math.pi * k / 3
            K.ball(P, (x + 0.24 * math.cos(a), YB + 0.42 + 0.2 * math.sin(a), W0 + 0.98), 0.22, 0.2, 0.26, lm, 20, 12)
        for dx, dz in ((-0.2, 1.24), (0.2, 1.28), (0.0, 1.46)):
            K.ball(P, (x + dx, YB + 0.5, W0 + dz), 0.18, 0.16, 0.17, M("wl_s_fl" + c[1:], c, 0.85, spec=0.06), 20, 12)
    P.build()


def board():
    """벽걸이: 굵은 나무 가로대 두 줄에 걸린 자물쇠와 열쇠, 아래 낮은 선반."""
    x0, x1 = -6.4, 1.5
    xc, L = (x0 + x1) / 2, x1 - x0
    for z in (7.62, 5.0):
        K.rbox("wl_s_rl", (xc, YB + 0.12, z), (L, 0.36, 0.4), K.wood("light"), bevel=0.09)
    B = K.SB("wl_s_lk")
    y = YB + 0.62
    top = ((-5.7, "lock", TEAL, "round", 0.62), (-4.35, "key", BRASS, 0, 0.8), (-3.0, "lock", RED, "shield", 0.66), (-1.6, "key", "#9aa2b0", 1, 0.8),
           (-0.25, "lock", PUR, "square", 0.6), (1.05, "key", "#b87a4a", 2, 0.8))
    bot = ((-5.7, "key", ROSE, 1, 0.72), (-4.35, "lock", YEL, "square", 0.56), (-3.0, "key", BRASS, 2, 0.72), (-1.6, "lock", BLU, "round", 0.6),
           (-0.25, "key", GRN, 0, 0.72), (1.05, "lock", GRN, "shield", 0.56))
    for z, row in ((7.62, top), (5.0, bot)):
        for x, t, c, k, s in row:
            K.capsule(B, (x, YB + 0.2, z), (x, YB + 0.86, z + 0.05), 0.09, K.iron(), 14)
            if t == "lock":                                                               # 고리가 못에 걸리는 높이
                K.lock(B, x, y, z - 1.6 * s - 0.1 + 0.05, s, c, kind=k)
            else:
                K.key(B, x, y, z + 0.09 - (0.7 if k == 1 else 0.51) * s, s, c, k)
    B.build()
    # 아래 선반 자리: 낮은 상자 셋 (작업대 뒤 벽 쪽)
    for x, c in ((-5.6, YEL), (-3.9, TEAL)):
        K.rbox("wl_s_bx", (x, YB + 0.85, 0.65), (1.5, 1.2, 1.3), K.wood("pale"), bevel=0.1)
        K.rbox("wl_s_bxl", (x, YB + 0.85, 1.36), (1.62, 1.32, 0.24), M("wl_s_d" + c[1:], c, 0.75, spec=0.12), bevel=0.08)


def bench():
    y = 1.5
    K.rbox("wl_s_bt", (0.0, y, 2.06), (5.0, 1.8, 0.28), K.wood("light"), bevel=0.09, seg=4)
    for s in (-1, 1):
        K.rbox("wl_s_bs", (s * 2.14, y, 0.98), (0.4, 1.5, 1.96), K.wood("mid"), bevel=0.09)
    K.rbox("wl_s_bp", (0.0, y + 0.52, 1.1), (4.0, 0.2, 1.62), K.wood("mid"), bevel=0.07)
    for x in (-1.0, 1.0):
        K.rbox("wl_s_bpp", (x, y + 0.64, 1.1), (1.7, 0.14, 1.2), K.wood("light"), bevel=0.06)
    B = K.SB("wl_s_bh")                                                                    # 앞판 장식: 놋쇠 열쇠 구멍 모양
    for x in (-1.0, 1.0):
        K.ball(B, (x, y + 0.72, 1.24), 0.24, 0.09, 0.24, M("wl_brass", BRASS, 0.42, spec=0.45), 26, 14)
        K.ball(B, (x, y + 0.72, 0.94), 0.14, 0.09, 0.28, M("wl_brass", BRASS, 0.42, spec=0.45), 22, 13)
    # 화면 왼쪽 끝: 받침 위에서 고치는 자물쇠
    K.rbox("wl_s_bk", (2.0, y - 0.1, 2.36), (0.8, 0.9, 0.32), K.wood("dark"), bevel=0.09)
    K.lock(B, 2.0, y - 0.1, 2.9, 0.4, TEAL, kind="round", up=0.16)
    # 화면 오른쪽 끝: 연장 통 (망치, 줄)
    cx, cy = -2.02, y - 0.2
    K.lathe(B, cx, cy, [(0.04, 2.18), (0.36, 2.18), (0.4, 2.3), (0.4, 2.88), (0.32, 2.94), (0.28, 2.8), (0.04, 2.5)], M("wl_s_can", ROSE, 0.6, spec=0.2), 32)
    for dx, dy, h, kind in ((-0.14, -0.06, 1.0, 0), (0.15, 0.04, 0.82, 1), (0.0, 0.16, 0.7, 2)):
        tx, tz = cx + dx * 1.9, 2.6 + h
        K.capsule(B, (cx + dx * 0.6, cy + dy, 2.55), (tx, cy + dy, tz), 0.08, K.wood("pale"), 14)
        if kind == 0:
            K.capsule(B, (tx - 0.24, cy + dy, tz), (tx + 0.24, cy + dy, tz), 0.14, K.iron(), 18)
        else:
            K.ball(B, (tx, cy + dy, tz), 0.12, 0.12, 0.2, M("wl_s_tl%d" % kind, (YEL, BLU)[kind - 1], 0.6, spec=0.2), 20, 12)
    B.build()


def side_wall(s, wall, low, light, dark, skip=None):
    B = G.Batch("wl_s_side%d" % s)
    if s < 0:
        K.ring_wall(B, -X, 1, YB - 0.8, YE, 6.0, 1.9, 4.9, CEIL + 0.2, wall)
    else:
        B.box((X + 0.4, (YB + YE) / 2, CEIL / 2), (0.8, YE - YB + 1.6, CEIL + 0.4), wall)
    B.build()
    B = G.Batch("wl_s_side2%d" % s)
    for a, b in ((YB + 0.05, YE),) if not skip else ((YB + 0.05, skip[0]), (skip[1], YE)):
        B.box((s * (X - 0.04), (a + b) / 2, 1.1), (0.26, b - a, 2.4), low)
        B.box((s * (X - 0.1), (a + b) / 2, 2.38), (0.44, b - a, 0.24), light)
    for y in (0.6, 9.2 if s < 0 else 8.6, 14.8, 23.0, 32.0, 41.0):
        B.box((s * (X - 0.05), y, CEIL / 2), (0.54, 0.44, CEIL), dark)
    G.bev(B.build(), 0.07)


def door():
    """가게 문: 위가 둥근 청록색 문 + 놋쇠 손잡이, 위에 작은 종."""
    yc, r, zs = 6.0, 1.9, 4.9
    B = K.SB("wl_s_door")
    K.arch_slab(B, 2 * r - 0.08, zs, 0.4, M("wl_s_dteal", "#4c8f8c", 0.75, spec=0.12), z0=0.06)
    K.arch_slab(B, 2 * r - 0.08, zs, 0.62, M("wl_s_dteal2", "#66aaa4", 0.75, spec=0.12), inset=0.42, z0=3.4)
    for o in B.build():
        o.location = (-X - 0.26, yc - r + 0.04, 0.0)
    K.rbox("wl_s_dp", (-X - 0.02, yc, 1.75), (0.24, 2.8, 2.5), M("wl_s_dteal2", "#66aaa4", 0.75, spec=0.12), bevel=0.09)
    br = M("wl_brass", BRASS, 0.42, spec=0.45)
    B = K.SB("wl_s_dk")
    K.ball(B, (-X + 0.2, yc + 1.5, 3.3), 0.24, 0.22, 0.22, br, 24, 14)
    path = [(yc - r - 0.16, 0.05), (yc - r - 0.16, 2.4)] + [(yc - (r + 0.16) * math.cos(math.pi * k / 10), zs + (r + 0.16) * math.sin(math.pi * k / 10)) for k in range(11)] + [(yc + r + 0.16, 2.4), (yc + r + 0.16, 0.05)]
    K.tube(B, [(-X + 0.02, a, b) for a, b in path], 0.26, K.wood("light"), 18, 5)
    K.tube(B, [(-X - 0.1, yc + 0.9, 7.7), (-X + 0.6, yc + 0.9, 7.95), (-X + 0.95, yc + 0.9, 7.6)], 0.08, K.iron(), 14, 6)
    K.ball(B, (-X + 0.02, yc + 0.9, 7.74), 0.12, 0.26, 0.26, K.iron(), 24, 14)
    K.lathe(B, -X + 0.95, yc + 0.9, K.curve([(0.04, 7.56), (0.16, 7.5), (0.22, 7.25), (0.38, 6.98)], 4) + [(0.38, 6.9), (0.3, 6.92), (0.04, 7.1)], br, 30)
    K.ball(B, (-X + 0.95, yc + 0.9, 6.9), 0.1, 0.1, 0.12, K.iron(), 18, 11)
    B.build()


def square():
    """창밖 마을 광장: 돌바닥, 지붕 색이 다른 집 넷, 우물, 둥근 언덕."""
    S.plane("wl_o_gnd", -120.0, -200.0, 120.0, YB - 1.0, -0.5, M("wl_o_pave", "#d8c8ae", 0.95, spec=0.03))
    B = K.SB("wl_o_sq")
    H = G.Batch("wl_o_hs")
    R = K.SB("wl_o_rf")
    data = ((9.0, -34.0, 7.4, 6.0, "#f4dfc0", "#c9705c"), (17.6, -38.0, 7.4, 7.0, "#e6d0c4", "#6f8fb4"), (0.6, -38.0, 7.4, 6.6, "#f0e6d2", "#7f9f6c"), (26.0, -42.0, 7.6, 6.0, "#f4dfc0", "#c9905a"), (-8.0, -40.0, 7.6, 6.4, "#ead6c8", "#a8708c"))
    wd, gl = K.wood("mid"), M("wl_o_gl", "#7a94b0", 0.6, spec=0.2)
    for x, y, w, h, c, rc in data:
        H.box((x, y, h / 2 - 0.5), (w, 6.0, h + 0.4), M("wl_o_h" + c[1:], c, 0.95, spec=0.03))
        for q in (-1, 1):
            H.box((x + q * 1.9, y + 3.02, h * 0.62), (1.6, 0.3, 1.7), wd)
            H.box((x + q * 1.9, y + 3.12, h * 0.62), (1.16, 0.3, 1.26), gl)
        H.box((x, y + 3.04, 1.2), (1.6, 0.3, 3.4), wd)
        K.loft(R, [[(x - w / 2 - 0.6, y + yy, h - 0.4), (x + w / 2 + 0.6, y + yy, h - 0.4), (x + 0.2, y + yy, h + 3.6), (x - 0.2, y + yy, h + 3.6)] for yy in (3.8, -3.8)], M("wl_o_r" + rc[1:], rc, 0.9, spec=0.05))
    H.build()
    for o in R.build():
        for p in o.data.polygons:
            p.use_smooth = False
    st = K.stones()
    wx, wy = 8.4, -20.0
    K.lathe(B, wx, wy, [(0.05, -0.6), (1.6, -0.6), (1.6, 0.9), (1.7, 1.0), (1.7, 1.3), (1.2, 1.34), (1.1, 0.6), (0.05, 0.6)], st[2], 36)
    for s in (-1, 1):
        K.capsule(B, (wx + s * 1.4, wy, 0.8), (wx + s * 1.4, wy, 3.6), 0.16, wd, 16)
    K.loft(B, [K.oval(wx, wy, z, r, r * 0.8, 28) for r, z in ((2.1, 3.5), (2.0, 3.7), (0.2, 4.9))], M("wl_o_rc9705c", "#c9705c", 0.9, spec=0.05))
    gm = [M("wl_o_tr%d" % i, c, 0.95, spec=0.03) for i, c in enumerate(("#86b46c", "#76a562"))]
    for x, y, r in ((13.4, -29.0, 2.0), (4.6, -31.0, 1.8), (21.6, -32.0, 2.1)):
        K.capsule(B, (x, y, -0.5), (x, y, 2.4), 0.4, wd, 16)
        K.ball(B, (x, y, 4.0), r, r, r * 0.95, gm[0], 30, 17)
        K.ball(B, (x + r * 0.6, y + 0.3, 3.3), r * 0.7, r * 0.7, r * 0.62, gm[1], 26, 15)
    hm = [M("wl_o_hl%d" % i, c, 0.95, spec=0.03) for i, c in enumerate(("#a8cc94", "#94bca4"))]
    for x, y, r, h, i in ((24.0, -110.0, 46.0, 17.0, 0), (-26.0, -120.0, 50.0, 18.0, 0), (60.0, -170.0, 80.0, 34.0, 1), (-10.0, -180.0, 70.0, 28.0, 1)):
        K.ball(B, (x, y, -2.0), r, r * 0.4, h, hm[i], 48, 22)
    B.build()

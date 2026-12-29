# -*- coding: utf-8 -*-
"""zt_room: 해솔의 작은 탑 다락방 (42편 세트A, 전부 직접 모델링, 글씨 없음).

방: x -7.8..7.8, y -7(뒤벽)..18(앞벽), 벽 높이 9 위로 고깔 지붕. 뒤 가운데 둥근 창(가운데 z 5.6, 반지름 2.1)에 별밤.
앞 무대 [-5..5, -3..14] 비움. 화면 왼쪽 뒤에 책상과 등불, 화면 오른쪽 뒤에 침대. 룩 zt_room_night
"""
import math

import zt_kita as Z

K, P, W, SB = Z.K, Z.P, Z.W, Z.SB
R = Z.Room(7.8, -7.0, 18.0, 4.6, 9.0)
WC, WR, ROOF = 5.6, 2.1, 6.0


def back(B, m):
    """뒤벽 가운데: 둥근 창구멍."""
    h, z0, z1 = R.flat, -0.4, R.top + 0.1
    an = sorted([2 * math.pi * i / 64 for i in range(64)] + [math.atan2(z - WC, x) % (2 * math.pi) for x in (-h, h) for z in (z0, z1)])
    an.append(an[0])
    a, b = [], []
    for t in an:
        c, s = math.cos(t), math.sin(t)
        q = min((h / abs(c)) if abs(c) > 1e-6 else 1e9, ((z1 - WC) / s) if s > 1e-6 else ((z0 - WC) / s) if s < -1e-6 else 1e9)
        a.append((WR * c, R.yb, WC + WR * s))
        b.append((q * c, R.yb, WC + q * s))
    Z.grid(B, [a, b], m)


def build(rng, lk):
    L, T = R.len, R.top
    B = SB("zt_rwall")
    wm = Z.wall_mat("zt_rwall", "#8a9cc4", "#8294be", "#6878a8", 5.0, 10.0)
    n = 130
    ss = [R.flat + (L - 2 * R.flat) * i / n for i in range(n + 1)]
    Z.grid(B, [[R.p(s, 0, z) for s in ss] for z in (-0.4, 1.0, 3.0, 6.0, T + 0.1)], wm)
    back(B, wm)
    K.smooth(B.build(), 40)
    B = SB("zt_rseal")
    for s in (-1, 1):
        W.plate(B, (s * R.flat, R.yb - 0.55, T / 2), 1.4, T + 1.0, 0.35, P("#5a688f"), 0.05, 0.02, "y+")
    Z.done(B)
    B = SB("zt_roof")
    R.dome(B, ROOF, Z.wall_mat("zt_roof", "#c4a88a", "#ba9d80", "#94785f", T, T + ROOF), True, 8)
    K.smooth(B.build(), 60)
    B = SB("zt_rfl")
    W.plate(B, (0, R.cy, -0.5), 2 * R.hw + 1, R.yf - R.yb + 1, 0.5, Z.plank_floor("zt_rfl", ("#b98a62", "#ae8058", "#c1946c"), "#7c5a42"), 0.05, 0.02)
    Z.cyl(B, (0, 4.6, -0.02), (0, 0, 1), 4.3, 0.09, P("#5c86c0", 0.95, 0.03), sides=72)
    Z.cyl(B, (0, 4.6, 0.03), (0, 0, 1), 3.9, 0.1, P("#f0e2c4", 0.95, 0.03), sides=72)
    Z.cyl(B, (0, 4.6, 0.09), (0, 0, 1), 3.45, 0.1, P("#7ba6d8", 0.95, 0.03), sides=72)
    Z.done(B, 40)
    # ---------------- 몰딩, 서까래, 둥근 창틀
    B = SB("zt_rtrim")
    wood, wood2 = P("#a5744e", 0.75, 0.14), P("#8a5d40", 0.75, 0.14)
    R.sweep(B, [(-0.1, -0.05), (0.2, -0.05), (0.2, 0.5), (0.12, 0.62), (-0.1, 0.62)], 0.0, L, wood2)
    R.sweep(B, [(-0.1, T - 0.5), (0.34, T - 0.5), (0.44, T - 0.36), (0.44, T + 0.1), (-0.1, T + 0.1)], 0.0, L, wood)
    for s in (3.2, 8.2, 13.4, 19.0, 24.6, 30.0):
        for t in (s, L - s):
            if s < L / 2:
                R.rib(B, t, ROOF, 0.24, wood, True)
    circ = lambda r, y, m=64: [(r * math.cos(2 * math.pi * i / m), y, WC + r * math.sin(2 * math.pi * i / m)) for i in range(m + 1)]     # noqa: E731
    Z.grid(B, [circ(WR, R.yb + 0.05), circ(WR, R.yb - 0.85)], wood2)
    Z.torus(B, (0, R.yb + 0.1, WC), WR + 0.22, 0.3, wood, "y", 72, 16)
    Z.torus(B, (0, R.yb + 0.38, WC), WR + 0.22, 0.11, Z.au(), "y", 72, 12)
    Z.capsule(B, (-WR, R.yb - 0.45, WC), (WR, R.yb - 0.45, WC), 0.13, wood, 14)
    Z.capsule(B, (0, R.yb - 0.45, WC - WR), (0, R.yb - 0.45, WC + WR), 0.13, wood, 14)
    Z.done(B, 45)
    bed()
    study()
    B = SB("zt_rthings")
    # 책 더미
    c = ("#d9705c", "#e9b949", "#4f86b4", "#7cb49a", "#b58acb", "#e8935a")
    Z.books(B, -5.5, 6.6, 0.0, [(1.5, 1.15, 0.36, c[2]), (1.4, 1.05, 0.3, c[0]), (1.45, 1.1, 0.4, c[3]), (1.2, 0.95, 0.28, c[1])], 74)
    Z.books(B, -6.4, 9.0, 0.0, [(1.5, 1.15, 0.4, c[4]), (1.4, 1.1, 0.34, c[5]), (1.25, 1.0, 0.3, c[2]), (1.3, 1.0, 0.36, c[0]), (1.1, 0.9, 0.28, c[3])], 100)
    Z.books(B, 6.3, 3.6, 0.0, [(1.5, 1.15, 0.38, c[1]), (1.35, 1.05, 0.34, c[4]), (1.2, 0.95, 0.3, c[2])], -80)
    Z.books(B, 6.5, 7.2, 0.0, [(1.5, 1.15, 0.36, c[0]), (1.4, 1.1, 0.4, c[2]), (1.4, 1.0, 0.3, c[5]), (1.2, 0.95, 0.34, c[1])], -95)
    Z.done(B, 45)
    # 매달린 종이별
    B = SB("zt_rstar")
    for x, y, z, r, col, yaw in ((-3.0, -2.6, 8.7, 0.6, "#f6d56a", 12), (3.2, -1.4, 9.2, 0.55, "#f3a58c", -12), (-1.6, 2.4, 9.9, 0.6, "#9fd3ee", 8), (2.4, 6.6, 9.8, 0.62, "#f6d56a", -10)):
        Z.hang_star(B, x, y, z, r, col, yaw, 14.0)
    Z.done(B, 40)
    front()
    outside(rng)
    light()


def bed():
    """화면 오른쪽 뒤(-x)의 침대: 머리판은 뒤벽 쪽."""
    B = SB("zt_bed")
    x, y = -5.35, -1.55
    wood = P("#a5744e", 0.75, 0.14)
    W.plate(B, (x, y - 0.2, 0.45), 3.3, 6.0, 0.55, wood, 0.18, 0.08)
    for u in (-1.5, 1.5):
        for v in (-2.9, 2.5):
            Z.capsule(B, (x + u, y + v, 0.1), (x + u, y + v, 1.5 if v > 0 else 2.7), 0.17, wood, 16)
            Z.ball(B, (x + u, y + v, 1.62 if v > 0 else 2.85), 0.24, 0.24, 0.24, Z.au(), 20, 12)
    W.plate(B, (x, y - 2.95, 1.75), 2.9, 1.7, 0.2, wood, 0.3, 0.07, "y+")
    W.plate(B, (x, y - 0.15, 0.95), 2.95, 5.3, 0.55, P(Z.PAPER, 0.95, 0.03), 0.3, 0.2)
    W.plate(B, (x, y + 0.75, 1.1), 3.2, 3.7, 0.62, P("#5c86c0", 0.95, 0.03), 0.4, 0.26)
    W.plate(B, (x, y - 1.05, 1.2), 3.25, 0.75, 0.62, P("#f0e2c4", 0.95, 0.03), 0.3, 0.26)
    W.plate(B, (x, y - 2.15, 1.4), 2.1, 1.15, 0.5, P("#dcebfa", 0.95, 0.03), 0.4, 0.22)
    Z.star(B, (x, y + 0.9, 1.7), 0.72, 0.1, P("#e9c25e", 0.95, 0.03), "z+", 0.03)
    Z.done(B, 50)


def study():
    """화면 왼쪽 뒤(+x)의 책상, 등불, 펼친 종이, 벽 선반."""
    B, G = SB("zt_study"), SB("zt_lampg")
    x, y = 5.5, -3.3
    wood, wood2 = P("#a5744e", 0.75, 0.14), P("#8a5d40", 0.75, 0.14)
    W.plate(B, (x, y, 2.25), 3.2, 1.9, 0.24, wood, 0.16, 0.08)
    for u in (-1.35, 1.35):
        for v in (-0.7, 0.7):
            Z.capsule(B, (x + u, y + v, 0.1), (x + u, y + v, 2.3), 0.14, wood2, 14)
    W.plate(B, (x, y + 0.55, 1.62), 2.4, 0.62, 0.3, wood2, 0.08, 0.04, "y+")
    Z.ball(B, (x, y + 0.92, 1.62), 0.12, 0.12, 0.12, Z.au(), 18, 11)
    W.plate(B, (x - 0.55, y + 0.25, 2.5), 0.9, 1.1, 0.05, P("#dcebfa", 0.95, 0.03), 0.05, 0.02, "z+", 8)
    Z.capsule(B, (x - 1.25, y + 0.1, 2.57), (x - 1.05, y + 0.72, 2.57), 0.065, P("#e8604e", 0.8), 12)
    Z.books(B, x + 0.1, y - 0.55, 2.49, [(1.1, 0.7, 0.24, "#7cb49a"), (1.0, 0.66, 0.22, "#e9b949")], 0)
    lx, ly = x + 1.0, y + 0.1                                                              # 등불
    Z.lathe(B, lx, ly, Z.curve([(0.42, 2.47), (0.4, 2.6), (0.12, 2.72), (0.1, 3.3)], 4), Z.au(), 28)
    Z.lathe(G, lx, ly, Z.curve([(0.7, 3.2), (0.62, 3.55), (0.4, 4.1), (0.05, 4.14)], 4), Z.glow("#ffd078", 1.35), 36)
    Z.torus(B, (lx, ly, 3.2), 0.7, 0.06, Z.au(), "z", 36, 10)
    Z.cyl(B, (x - 0.5, y + 1.75, 1.3), (0, 0, 1), 0.62, 0.24, wood, sides=32)                    # 걸상
    for k in range(3):
        a = 2.1 * k + 0.4
        Z.capsule(B, (x - 0.5 + 0.38 * math.cos(a), y + 1.75 + 0.38 * math.sin(a), 1.32), (x - 0.5 + 0.5 * math.cos(a), y + 1.75 + 0.5 * math.sin(a), 0.07), 0.1, wood2, 12)
    Z.done(B, 50)
    for o in G.build(shadows=False):
        o.visible_shadow = False
    for s, col in ((R.flat + R.arc * 0.62, ("#d9705c", "#4f86b4", "#e9b949", "#7cb49a")), (L_() - R.flat - R.arc * 0.62, ("#b58acb", "#e8935a", "#4f86b4", "#f0e2c4"))):
        B = SB("zt_shelf")                                                                 # 벽 선반과 책
        W.plate(B, (0, 0.55, 5.4), 2.9, 1.0, 0.2, wood, 0.1, 0.06)
        for u in (-1.1, 1.1):
            Z.capsule(B, (u, 0.1, 4.7), (u, 0.8, 5.38), 0.1, wood2, 12)
        u = -1.15
        for i, c in enumerate(col):
            w, h = (0.36, 0.44, 0.34, 0.4)[i], (1.25, 1.05, 1.4, 1.15)[i]
            W.plate(B, (u + w / 2, 0.55, 5.62 + h / 2), w, h, 0.62, P(c), 0.06, 0.04, "y+")
            u += w + 0.05
        Z.star(B, (0.95, 0.62, 6.05), 0.42, 0.16, Z.au())
        R.put(B, s)


def L_():
    return R.len


def front():
    """앞벽 (반대로 볼 때): 작은 아치 문과 그림."""
    B = SB("zt_rdoor")
    y = R.yf
    wood = P("#8a5d40", 0.75, 0.14)
    Z.shape(B, (0, y + 0.1, 0), [(-u, v) for u, v in Z.arch(1.9, -0.1, 4.6, 24, 1)], 0.36, P("#4f86b4", 0.8, 0.1), "y-", 0.06)
    for z in (1.4, 4.2):
        Z.slab(B, (0, y - 0.22, z), 3.3, 0.4, 0.14, P(Z.GOLD2, 0.5, 0.35), 0.1, 0.05, "y-")
    Z.ball(B, (-1.35, y - 0.42, 2.8), 0.2, 0.2, 0.2, Z.au(), 20, 12)
    Z.tube(B, [(x, y - 0.1, z) for x, z in Z.arch(2.1, -0.1, 4.6)], 0.3, wood, 18, 2)
    x0, y0, z0 = 3.4, y - 0.95, 5.6                                                       # 문 옆 등
    Z.ball(B, (x0, y - 0.2, z0 + 0.75), 0.22, 0.22, 0.26, Z.au(), 18, 12)
    Z.tube(B, [(x0, y - 0.2, z0 + 0.75), (x0, y - 0.6, z0 + 1.0), (x0, y0, z0 + 0.85), (x0, y0, z0 + 0.6)], 0.09, Z.au(), 14, 6)
    Z.lathe(B, x0, y0, Z.curve([(0.44, z0 + 0.3), (0.46, z0 + 0.4), (0.22, z0 + 0.64), (0.02, z0 + 0.72)], 3), Z.au(), 28)
    G = SB("zt_doorlg")
    Z.ball(G, (x0, y0, z0), 0.42, 0.42, 0.48, Z.glow("#ffc866", 1.4), 30, 20)
    G.build(shadows=False)
    Z.done(B, 45)


def outside(rng):
    Z.cloud_sea("night", rng, False, -9.5)
    B = SB("zt_far")                                                                       # 먼 구름 띠: 지평선의 곧은 줄을 가림
    m = Z.YG.cloud_mat("zt_cl_far", "#6474b8", "#4a5aa2")
    for i in range(9):
        Z.YG.cloud(B, (i - 4) * 17.0 + rng.uniform(-3, 3), -140, -4.5 + rng.uniform(-1.5, 1.5), 9.0, m, rng)
    for ob in B.build(shadows=False):
        ob.visible_shadow = False
    B = SB("zt_moon")
    Z.ball(B, (7.6, -170, 17.5), 4.4, 0.6, 4.4, Z.glow("#fff0c0", 1.15), 44, 26)
    for x, z, r in ((-9.0, 20.5, 1.25), (-4.2, 10.5, 1.0), (1.4, 22.0, 1.05), (-13.4, 9.0, 1.1), (3.0, 4.5, 0.9), (13.8, 8.0, 1.0), (-22.0, 17.0, 1.2), (20.0, 26.0, 1.2), (-12.0, 32.0, 1.2), (5.0, 34.0, 1.1), (26.0, 13.0, 1.1), (-30.0, 28.0, 1.2)):
        Z.star(B, (x, -170, z), r * 1.35, 0.3, Z.glow("#fff4cc", 1.15), "y+", 0.05)
    B.build(shadows=False)


def light():
    S = Z.S
    a = Z.soft(K.area((0.0, 5.0, 8.8), "#ffd8a8", 170.0, size=6.0))
    a.data.use_shadow = True
    Z.soft(K.front_fill("#f4dccc", 0.72, 12.0))
    Z.soft(S.sun(0.72, 12.0, 180.0, "#aebcf0", 20.0, False))
    Z.soft(S.sun(1.0, 34.0, 172.0, "#a4b8f8", 2.0, True), 0.03)
    K.light((6.3, -2.6, 4.6), "#ffb458", 240.0, 0.8).data.use_shadow = False
    K.light((3.2, 16.0, 5.6), "#ffb458", 200.0, 0.8).data.use_shadow = False
    Z.only_people([K.front_fill("#ffc488", 0.6, 12.0)], "zt_room_set")

# -*- coding: utf-8 -*-
"""zt_hall: 구름 위 시험 탑 꼭대기의 둥근 시험장 (42편 세트A, 전부 직접 모델링).

방: x -11..11, y -8(뒤벽)..28(앞벽), 벽 높이 12.4 위로 돔. 뒤 가운데 아치 자리(폭 5, 높이 8.5)는 승강기 소품 zt_lift 자리 (0,-8,0).
앞 무대 [-7..7, -5..16] 비움. 책상은 |x| 7.8 이상과 뒤벽 앞. 화면 왼쪽 벽 (y 3.5) 에 벽보. 룩 zt = day dark warm
"""
import math

import zt_kita as Z

K, P, W, SB = Z.K, Z.P, Z.W, Z.SB
R = Z.Room(11.0, -8.0, 28.0, 8.0, 12.4)
DOME = 5.2


def build(rng, lk):
    k = lk.get("zt", "day")
    L = R.len
    win = [6.95, R.s_side(10.0), R.s_side(17.2), L / 2 - 7.2]
    holes = [(0.0, 2.5, -0.38, 6.0)]
    wins = []
    for s in win:
        for t in (s, L - s):
            wins.append((t, 2.3 if s != win[3] else 2.1, 1.9, 7.1))
    holes[0] = (0.0, 2.5, -0.38, 6.0)
    B = SB("zt_wall")
    wm = Z.wall_mat("zt_wall", "#efe4ce", "#e9dcc4", "#e2e0da", 8.0, 14.0)
    R.wall(B, wm, holes + wins)
    K.smooth(B.build(), 40)
    B = SB("zt_seal")
    R.seams(B, holes + wins, P(Z.MILK2))
    Z.done(B)
    B = SB("zt_dome")
    R.dome(B, DOME, Z.wall_mat("zt_dome", "#a4d0ec", "#9ccae8", "#78b0dc", R.top, R.top + DOME))
    K.smooth(B.build(), 60)
    B = SB("zt_fl")
    W.plate(B, (0, R.cy, -0.5), 2 * R.hw + 1.0, R.yf - R.yb + 1.0, 0.5, Z.hall_floor(), 0.05, 0.02)
    # ---------------- 승강기 뒤 빈 통로 (소품이 없거나 올라갔을 때 보임)
    sh = P("#7fa6c4", 0.95, 0.04)
    W.plate(B, (0, -13.2, 4.6), 7.4, 11.4, 0.3, sh, 0.05, 0.02, "y+")
    for s in (-1, 1):
        W.plate(B, (s * 3.6, -10.9, 4.6), 4.6, 11.4, 0.3, sh, 0.05, 0.02, "x-" if s > 0 else "x+")
    W.plate(B, (0, -10.9, 10.2), 7.4, 4.8, 0.3, sh, 0.05, 0.02)
    W.plate(B, (0, -10.9, -0.42), 7.4, 5.2, 0.4, P("#b8ab98"), 0.05, 0.02)
    Z.done(B)
    # ---------------- 몰딩과 돌림띠
    B = SB("zt_trim")
    m, T = Z.milk(), R.top
    D0, D1 = L / 2 - 2.95, L / 2 + 2.95
    for a, b in ((2.75, D0), (D1, L - 2.75)):
        R.sweep(B, [(-0.1, -0.05), (0.12, -0.05), (0.12, 1.42), (-0.1, 1.42)], a, b, P("#9cc6e4", 0.85, 0.1))
        R.sweep(B, [(-0.1, -0.05), (0.26, -0.05), (0.26, 0.42), (0.18, 0.54), (-0.1, 0.54)], a, b, P(Z.MILK2))
        R.sweep(B, [(-0.1, 1.32), (0.24, 1.32), (0.3, 1.42), (0.24, 1.56), (-0.1, 1.56)], a, b, m)
    R.sweep(B, [(-0.1, T - 0.85), (0.2, T - 0.85), (0.32, T - 0.6), (0.62, T - 0.25), (0.7, T - 0.08), (0.7, T + 0.14), (-0.1, T + 0.14)], 0.0, L, m)
    R.sweep(B, [(-0.1, T - 1.32), (0.16, T - 1.32), (0.22, T - 1.22), (0.16, T - 1.1), (-0.1, T - 1.1)], 0.0, L, Z.au())
    # 승강기 아치 테: 우유색 + 금색, 꼭대기에 별
    Z.tube(B, [(x, R.yb + 0.1, z) for x, z in Z.arch(2.86, -0.1, 6.0)], 0.4, m, 18, 2)
    Z.tube(B, [(x, R.yb + 0.48, z) for x, z in Z.arch(2.82, 0.0, 6.0)], 0.13, Z.au(), 14, 2)
    W.done(B, 38)
    B = SB("zt_star0")
    Z.star(B, (0, R.yb + 0.35, 9.35), 0.95, 0.42, Z.au())
    Z.done(B, 30)
    for c, h, z0, spr in wins:
        R.window(c, h, z0, spr)
    # ---------------- 기둥과 돔 갈빗대
    B = SB("zt_col")
    for s in (3.95, 10.2, 15.2, 21.6, R.s_side(13.6), L / 2 - 10.5, L / 2 - 4.0):
        for t in (s, L - s):
            R.column(B, t, 0.34 if s in (3.95,) else 0.46)
            R.rib(B, t, DOME, 0.2, m)
    W.done(B, 50)
    B = SB("zt_cap")
    Z.cyl(B, (0, R.cy, T + DOME - 0.08), (0, 0, 1), 1.6, 0.4, Z.au(), sides=40)
    # ---------------- 매달린 종이별
    for i, (x, y, z, r, col, yaw) in enumerate(((-3.5, -3.4, 10.6, 0.8, "#f6d56a", 12), (3.3, -2.0, 9.9, 0.7, "#f3a58c", -14), (-1.0, 1.6, 11.7, 0.85, "#f4dc9c", 8), (4.6, 4.6, 11.0, 0.8, "#f6d56a", -20),
                                                 (-4.4, 7.0, 10.8, 0.85, "#9fd3ee", 18), (1.6, 10.6, 11.6, 0.8, "#f3a58c", -8), (-3.0, 15.0, 11.2, 0.85, "#f6d56a", 10), (3.6, 19.0, 11.0, 0.85, "#f4dc9c", -12), (-1.2, 23.2, 11.4, 0.8, "#9fd3ee", 6))):
        c = min(1.0, max(abs(y - R.cy) / (R.yf - R.cy), abs(x) / R.hw))
        Z.hang_star(B, x, y, z, r, col, yaw, T + DOME * math.sqrt(1 - c * c) + 0.3)
    # ---------------- 책상 줄
    i = 0
    for y in (-2.9, 0.9, 4.7, 8.5, 12.3, 16.1, 19.9):
        for s in (-1, 1):
            Z.desk(B, s * (8.5 if y in (-2.9, 19.9) else 9.0), y, 0, i)
            i += 1
    for s in (-1, 1):
        Z.desk(B, s * 5.5, -6.35, 0, i)
        i += 1
    W.done(B, 45)
    poster(R.s_side(3.4))
    clock(L - R.s_side(3.4))
    door()
    Z.cloud_sea(k, rng, True)
    light(k)


def poster(s):
    """큰 벽보 "임금님 오시는 날" (화면 왼쪽 벽)."""
    B = SB("zt_post")
    y = 0.12
    Z.slab(B, (0, y, 5.6), 4.7, 6.0, 0.18, P("#c99a68", 0.7, 0.15), 0.2, 0.07)
    Z.slab(B, (0, y + 0.12, 5.6), 4.2, 5.5, 0.14, P(Z.PAPER, 0.95, 0.03), 0.12, 0.04)
    cr = [(-1.05, 0.0), (1.05, 0.0), (1.3, 1.15), (0.62, 0.62), (0.0, 1.45), (-0.62, 0.62), (-1.3, 1.15)]
    Z.shape(B, (0, y + 0.22, 6.35), cr, 0.12, Z.au(), "y+", 0.04)
    for u, v in ((-1.3, 1.22), (0.0, 1.52), (1.3, 1.22)):
        Z.ball(B, (u, y + 0.3, 6.35 + v), 0.17, 0.12, 0.17, P("#e8604e", 0.7, 0.15), 18, 12)
    for u in (-1.55, 1.55):
        Z.star(B, (u, y + 0.22, 3.55), 0.34, 0.1, P("#e8604e", 0.85))
    R.put(B, s)
    for t, z, q in (("임금님", 5.45, 1.18), ("오시는 날", 4.25, 0.92)):
        p = R.at(s, y + 0.3)
        Z.text(t, p[0], p[1], z, q, "#27406e", R.yaw(s))


def clock(s):
    """큰 벽시계 (화면 오른쪽 벽, 숫자 없음)."""
    B = SB("zt_clock")
    z = 6.0
    Z.cyl(B, (0, 0.0, z), (0, 1, 0), 1.9, 0.4, Z.au(), sides=56)
    Z.cyl(B, (0, 0.3, z), (0, 1, 0), 1.62, 0.2, P(Z.PAPER, 0.9, 0.05), sides=56)
    for i in range(4):
        a = math.pi / 2 * i
        Z.ball(B, (1.28 * math.cos(a), 0.52, z + 1.28 * math.sin(a)), 0.15, 0.1, 0.15, P(Z.SKY2), 16, 10)
    for a, q, r in ((62, 1.05, 0.1), (150, 0.72, 0.12)):
        t = math.radians(a)
        Z.capsule(B, (0, 0.62, z), (q * math.cos(t), 0.62, z + q * math.sin(t)), r, P("#27406e"), 12)
    Z.star(B, (0, 0.66, z), 0.36, 0.16, P("#e8604e", 0.8))
    R.put(B, s)


def door():
    """앞벽 가운데 두 짝 문 (반대로 볼 때). 안쪽은 -y."""
    B = SB("zt_door")
    y = R.yf
    o = Z.arch(2.55, -0.1, 5.2, 24, 1)
    Z.shape(B, (0, y + 0.1, 0), [(-u, v) for u, v in o], 0.3, P("#4f86b4"), "y-", 0.04)
    for s in (-1, 1):
        half = [(s * 0.07, 0.05), (s * 0.07, 7.55)] + [(s * 2.36 * math.sin(math.pi / 2 * i / 14), 5.2 + 2.36 * math.cos(math.pi / 2 * i / 14)) for i in range(1, 15)] + [(s * 2.36, 0.05)]
        Z.shape(B, (0, y - 0.1, 0), half, 0.26, P(Z.SKY2, 0.75, 0.15), "y-", 0.06)
        for z0, h in ((0.6, 1.9), (3.0, 2.0)):
            Z.slab(B, (s * 1.22, y - 0.3, z0 + h / 2), 1.5, h, 0.16, P(Z.SKY, 0.75, 0.15), 0.14, 0.06, "y-")
        Z.ball(B, (s * 0.42, y - 0.5, 2.75), 0.2, 0.2, 0.2, Z.au(), 20, 12)
    Z.tube(B, [(x, y - 0.12, z) for x, z in Z.arch(2.8, -0.1, 5.2)], 0.34, Z.milk(), 18, 2)
    Z.done(B, 45)


def light(k):
    S = Z.S
    top = {"day": ("#fff0d8", 620.0), "dark": ("#94a6cc", 250.0), "warm": ("#ffcf9c", 440.0)}[k]
    for i, y in enumerate((3.0, 17.0)):
        a = Z.soft(K.area((0.0, y, 12.0), top[0], top[1] * (1.0 if i == 0 else 0.85), size=8.0))
        a.data.use_shadow = i == 0
    c, e = {"day": ("#fff2e2", 1.0), "dark": ("#d8dcf0", 0.72), "warm": ("#ffdcb8", 1.0)}[k]
    Z.soft(K.front_fill(c, e, 12.0))
    c, e = {"day": ("#f0ecec", 0.85), "dark": ("#aebcd8", 0.62), "warm": ("#ffcfb0", 0.8)}[k]
    Z.soft(S.sun(e, 12.0, 180.0, c, 20.0, False))
    c, e, el, az = {"day": ("#fff0cc", 1.9, 42.0, 150.0), "dark": ("#a8b8dc", 0.5, 42.0, 150.0), "warm": ("#ffa868", 3.0, 26.0, 148.0)}[k]    # 창에서 드는 햇살
    Z.soft(S.sun(e, el, az, c, 2.0, True), 0.03)
    if k == "dark":
        Z.only_people([K.front_fill("#ffc890", 0.75, 12.0)], "zt_hall_set")

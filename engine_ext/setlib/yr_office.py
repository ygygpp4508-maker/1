# -*- coding: utf-8 -*-
"""yr_office: 41편 한설의 탐정 사무실 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z 0)
- 방 x -8..8, 뒤 벽 y -7, 앞 벽 y 17 (카메라가 밖이면 숨음), 천장 10.6. 앞 무대 [-6..6, -4..15] 비움.
- 벽난로 가운데 (0,-7), 불 자리 (0,-5.9,0.35), 선반 윗면 z 4.9. 불꽃은 세트에 들어 있음.
- 책장 화면 왼쪽 뒤 x 3.3..6.9, 둥근 창 화면 오른쪽 뒤 (-4.68, z 6.2) 반지름 1.44.
- 문: 화면 오른쪽 옆벽 x -8, 가운데 y 3, 폭 3.0, 높이 6.4.
룩: yr_office_morn / yr_office_warm.
"""
import math
import random

import yr_kitb as Z
import sets as S

K, P, G = Z.K, Z.P, Z.G
X, YB, YF, YE, CEIL = 8.0, -7.0, 17.0, 44.0, 10.6
WX, WZ, WR = -4.68, 6.2, 1.44


def walls(wall, low, trim):
    with G.cut((0.0, YB + 0.3, 0.0), (0.0, 1.0, 0.0)):                                       # 뒤 벽 (둥근 창 구멍)
        sh = Z.Shape()
        h = WR + 0.5
        for a, b, c, d in ((-X - 0.5, WX - h, -0.5, CEIL), (WX + h, X + 0.5, -0.5, CEIL), (WX - h, WX + h, -0.5, WZ - h), (WX - h, WX + h, WZ + h, CEIL)):
            Z.box(sh, a, b, YB - 0.6, YB, c, d, wall, 0.0)
        n = 48
        sq = []
        for k in range(n):
            a = Z.TAU * (k + 0.5) / n
            m = max(abs(math.cos(a)), abs(math.sin(a)))
            sq.append((WX + h * math.cos(a) / m, WZ + h * math.sin(a) / m))
        for q in (0, 1, 2, 3):                                                              # 네 모서리를 꼭 맞춤
            c = Z.TAU * (q + 0.5) / 4
            i = min(range(n), key=lambda k: abs((k + 0.5) / n - (q + 0.5) / 4))
            sq[i] = (WX + h * math.copysign(1, math.cos(c)), WZ + h * math.copysign(1, math.sin(c)))
        sh.ring(sq, [(WX + WR * math.cos(Z.TAU * (k + 0.5) / n), WZ + WR * math.sin(Z.TAU * (k + 0.5) / n)) for k in range(n)], YB - 0.6, YB, wall, 0.0)
        for a, b in ((-X, -2.75), (2.75, X)):
            Z.box(sh, a, b, YB - 0.1, YB + 0.14, -0.2, 2.5, low, 0.0)
            Z.box(sh, a, b, YB - 0.1, YB + 0.3, 2.42, 2.76, trim, 0.06)
            Z.box(sh, a, b, YB - 0.1, YB + 0.26, -0.2, 0.42, trim, 0.06)
        Z.link(sh, "yr_of_back")
    for s in (-1, 1):                                                                       # 옆벽
        with G.cut((s * (X - 0.3), 0.0, 0.0), (-s, 0.0, 0.0)):
            B = G.K.Batch("yr_of_side%d" % s)
            B.box((s * (X + 0.3), (YB + YE) / 2 - 0.3, CEIL / 2), (0.6, YE - YB + 0.6, CEIL + 1.0), wall)
            for y0, y1 in (((YB + 0.35, 1.2), (4.8, YE)) if s < 0 else ((YB + 0.35, YE),)):       # 문 자리는 비움
                B.box((s * (X - 0.02), (y0 + y1) / 2, 1.2), (0.24, y1 - y0, 2.4), low)
                B.box((s * (X - 0.08), (y0 + y1) / 2, 2.59), (0.4, y1 - y0, 0.34), trim)
                B.box((s * (X - 0.06), (y0 + y1) / 2, 0.21), (0.36, y1 - y0, 0.42), trim)
            B.build()
    with G.cut((0.0, YF - 0.3, 0.0), (0.0, -1.0, 0.0)):                                      # 앞 벽
        B = G.K.Batch("yr_of_front")
        B.box((0.0, YF + 0.3, CEIL / 2), (2 * X + 0.4, 0.6, CEIL + 0.6), wall)
        B.box((0.0, YF - 0.02, 1.2), (2 * X - 0.5, 0.24, 2.4), low)
        B.box((0.0, YF - 0.08, 2.59), (2 * X - 0.6, 0.4, 0.34), trim)
        B.box((0.0, YF - 0.06, 0.21), (2 * X - 0.6, 0.36, 0.42), trim)
        B.build()
        picture("yr_pic_f", 0.0, YF - 0.05, 5.6, 4.4, 3.2, 180.0, 1)
        picture("yr_pic_f2", 4.6, YF - 0.05, 5.4, 2.4, 2.8, 180.0, 2)
        picture("yr_pic_f3", -4.6, YF - 0.05, 5.4, 2.4, 2.8, 180.0, 0)


def picture(name, x, y, z, w, h, yaw, kind):
    """굵은 액자 그림: 0 밤 산과 달 / 1 눈 마을 / 2 토끼."""
    sh = Z.Shape()
    fr = P("#c08a44", 0.6, 0.25)
    bg, hill, snow = P(("#3e4a8c", "#a8d0ec", "#d8a8a0")[kind], 0.92, 0.04), P(("#6c78b4", "#7ca4cc", "#b87c80")[kind], 0.92, 0.04), P("#e4ecf8", 0.92, 0.04)
    sh.ring([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], [(-w / 2 + 0.26, -h / 2 + 0.26), (w / 2 - 0.26, -h / 2 + 0.26), (w / 2 - 0.26, h / 2 - 0.26), (-w / 2 + 0.26, h / 2 - 0.26)], 0.0, 0.32, fr, 0.07)
    a, b = w / 2 - 0.2, h / 2 - 0.2
    Z.box(sh, -a, a, -0.05, 0.1, -b, b, bg, 0.0)
    if kind == 2:                                                                             # 동그란 토끼 얼굴
        sh.prism(Z.disc(0, -0.3, 0.62), 0.05, 0.2, snow, 0.03)
        for s in (-1, 1):
            sh.prism([(s * 0.28 + 0.17 * math.cos(t), 0.55 + 0.52 * math.sin(t)) for t in (Z.TAU * k / 28 for k in range(28))], 0.05, 0.16, snow, 0.03)
            sh.prism(Z.disc(s * 0.22, -0.24, 0.075, 20), 0.1, 0.26, P("#3a2a30", 0.8), 0.0)
        sh.prism(Z.disc(0, -0.42, 0.07, 20), 0.1, 0.26, P("#e88c94", 0.8), 0.0)
    else:
        for u, q, t in ((-0.45 * a, 0.75, 0.0), (0.42 * a, 0.95, 0.05)):
            top = -b + q * 1.5 * b
            sh.prism([(u - 0.62 * a, -b), (min(a, u + 0.62 * a), -b), (u, top)] if u - 0.62 * a > -a else [(-a, -b), (u + 0.62 * a, -b), (u, top), (-a, -b + (top + b) * 0.35)], 0.05, 0.17 + t, hill, 0.0)
            k = 0.3
            sh.prism([(u - 0.62 * a * k, top - (top + b) * k), (u + 0.62 * a * k, top - (top + b) * k), (u, top)], 0.05, 0.225 + t, snow, 0.0)
        sh.prism(Z.disc(0.62 * a, 0.55 * b, 0.26 if kind == 0 else 0.22, 30), 0.05, 0.18, P("#ffe2a0" if kind == 0 else "#fff6dc", 0.8), 0.0)
        Z.box(sh, -a, a, 0.05, 0.3, -b, -b + 0.32, snow, 0.0)
    Z.link(sh, name, (x, y, z), yaw)


def fireplace(t):
    sh, st, st2, wd = Z.Shape(), P("#b8a49c", 0.95, 0.04), P("#a08c88", 0.95, 0.04), P("#8a5636", 0.72, 0.16)
    o = [(-2.6, -0.2), (-1.55, -0.2), (-1.55, 2.0)] + [(-1.55 * math.cos(math.pi * k / 18), 2.0 + 1.25 * math.sin(math.pi * k / 18)) for k in range(1, 18)] + [(1.55, 2.0), (1.55, -0.2), (2.6, -0.2), (2.6, 4.5), (-2.6, 4.5)]
    sh.prism(o[::-1], -7.1, -4.9, st, 0.08)                                                  # 돌 몸통 (아치 구멍)
    Z.box(sh, -1.75, 1.75, -7.05, -6.55, -0.1, 3.6, P("#4a3634", 0.95, 0.03), 0.0)
    for k in range(11):                                                                    # 아치 돌
        a = math.pi * (k + 0.5) / 11
        c, s = math.cos(a), math.sin(a)
        p = [(q * math.cos(a + d), 2.0 + e * math.sin(a + d)) for q, e, d in ((1.5, 1.2, -0.12), (2.05, 1.72, -0.115), (2.05, 1.72, 0.115), (1.5, 1.2, 0.12))]
        sh.prism(p, -5.2, -4.72, (st2, P("#c8b4a8", 0.95, 0.04))[k % 2], 0.06)
    for s in (-1, 1):
        for k in range(3):
            Z.box(sh, *sorted((s * 1.5, s * 2.05)), -5.2, -4.72, 0.02 + 0.66 * k, 0.62 + 0.66 * k, (P("#c8b4a8", 0.95, 0.04), st2)[k % 2], 0.06)
    Z.box(sh, -3.1, 3.1, -7.05, -4.35, 4.45, 4.9, wd, 0.1)                                    # 선반
    Z.box(sh, -2.8, 2.8, -7.05, -4.62, 4.2, 4.55, wd, 0.08)
    Z.box(sh, -2.1, 2.1, -7.1, -5.6, 4.8, Z_TOP, st, 0.1)                                     # 굴뚝
    Z.box(sh, -2.75, 2.75, -7.0, -3.9, -0.3, 0.2, st2, 0.1)                                   # 바닥돌
    Z.link(sh, "yr_of_fp")
    picture("yr_pic_m", 0.0, -5.62, 7.0, 3.1, 2.5, 0.0, 0)
    Z.fire("yr_of_fire", 0.0, -5.75, 0.22, 1.12)
    B = Z.SB("yr_of_mt")                                                                   # 선반 위: 등, 화분, 책
    gold = P("#d8a850", 0.45, 0.4)
    lx = 2.45
    Z.W.lathe(B, lx, -5.0, [(0.34, 4.86), (0.36, 4.96), (0.2, 5.06), (0.12, 5.4), (0.16, 5.5), (0.02, 5.52)], gold, 32)
    Z.W.lathe(B, -2.4, -5.0, [(0.3, 4.86), (0.44, 5.3), (0.46, 5.42), (0.36, 5.42), (0.02, 5.36)], P("#c8705c", 0.85, 0.08), 32)
    for k in range(9):
        a = Z.TAU * k / 9
        Z.ball(B, (-2.4 + 0.27 * math.cos(a), -5.0 + 0.24 * math.sin(a), 5.66 + 0.13 * (k % 3)), 0.25, 0.25, 0.25, P(("#5c9a64", "#6cac70")[k % 2], 0.95, 0.04), 24, 16)
    Z.A.done(B, 45)
    B = Z.SB("yr_of_lm")
    Z.W.lathe(B, lx, -5.0, [(0.5, 5.42), (0.46, 5.5), (0.34, 6.05), (0.3, 6.08), (0.02, 6.08)], Z.sky_glow("yr_lamp", "#ffd48c", 1.05), 36)
    B.build(shadows=False)


Z_TOP = CEIL + 0.1


def bookcase(rng):
    sh, wd, wd2 = Z.Shape(), P("#8a5636", 0.72, 0.16), P("#6e4430", 0.8, 0.1)
    x0, x1, y0, y1, h = 3.35, 6.95, -6.8, -5.35, 8.1
    Z.box(sh, x0, x1, y0, y0 + 0.2, 0.0, h, wd2, 0.0)
    for x in (x0, x1 - 0.24):
        Z.box(sh, x, x + 0.24, y0 - 0.02, y1, 0.0, h, wd, 0.06)
    zs = [0.35, 2.25, 4.15, 6.05]
    for z in zs + [h - 0.12]:
        Z.box(sh, x0 + 0.1, x1 - 0.1, y0, y1 - 0.06, z - 0.12, z + 0.12, wd, 0.05)
    Z.box(sh, x0 - 0.18, x1 + 0.18, y0 - 0.02, y1 + 0.16, h - 0.02, h + 0.32, wd, 0.09)
    Z.box(sh, x0 - 0.12, x1 + 0.12, y0 - 0.02, y1 + 0.1, 0.0, 0.3, wd, 0.07)
    cols = ("#b8505a", "#4c7ca0", "#d8a040", "#5c8c6c", "#8c68a4", "#e0c8a0", "#c87850")
    n = 0
    for r, z in enumerate(zs):                                                              # 통통한 책 (사이를 0.05 띄움)
        x = x0 + 0.36
        stop = x1 - 0.4 - (1.2 if r in (1, 3) else 0.0)
        while x < stop - 0.3:
            w = rng.uniform(0.3, 0.44)
            hh = rng.uniform(1.12, 1.46)
            Z.box(sh, x, x + w, y0 + 0.35, y1 - 0.24 - 0.1 * (n % 3), z + 0.1, z + 0.12 + hh, P(cols[(n * 3 + r) % 7], 0.85, 0.08), 0.07)
            x += w + 0.06
            n += 1
    Z.link(sh, "yr_of_bk")
    B = Z.SB("yr_of_bi")                                                                   # 지구본과 사탕 병
    x = x1 - 0.95
    Z.W.lathe(B, x, -6.0, [(0.34, 2.36), (0.36, 2.44), (0.12, 2.56), (0.1, 2.7), (0.02, 2.7)], P("#d8a850", 0.45, 0.4), 32)
    Z.ball(B, (x, -6.0, 3.08), 0.44, 0.44, 0.44, P("#6cb0d0", 0.7, 0.15), 40, 26)
    for a, z, q in ((1.2, 3.2, 0.2), (1.9, 2.96, 0.16), (0.6, 2.95, 0.15)):
        Z.ball(B, (x + 0.36 * math.cos(a), -6.0 + 0.36 * math.sin(a), z), q, q, q, P("#8cc07c", 0.9, 0.06), 26, 16)
    Z.W.lathe(B, x, -6.0, [(0.36, 6.16), (0.44, 6.3), (0.44, 6.9), (0.3, 7.08), (0.3, 7.2), (0.02, 7.2)], P("#a8d4dc", 0.5, 0.3), 36)
    Z.W.lathe(B, x, -6.0, [(0.38, 7.14), (0.4, 7.2), (0.4, 7.36), (0.02, 7.42)], P("#c8705c", 0.8, 0.1), 36)
    Z.A.done(B, 45)


def window(t):
    """둥근 창틀과 창밖 눈 풍경."""
    B, wh = Z.SB("yr_of_win"), P("#f2e4cc", 0.7, 0.14)
    Z.hoop(B, (WX, YB + 0.02, WZ), (0, 1, 0), WR + 0.06, 0.24, wh, 72, 14)
    K.capsule(B, (WX - WR, YB - 0.25, WZ), (WX + WR, YB - 0.25, WZ), 0.1, wh, 16)
    K.capsule(B, (WX, YB - 0.25, WZ - WR), (WX, YB - 0.25, WZ + WR), 0.1, wh, 16)
    B.build()
    B = Z.SB("yr_of_out")
    Z.loft(B, [K.oval(WX - 3.0, YB - 14.0, -6.0 + 12.0 * u, 18.0 * q, 6.0 * q, 48) for u, q in ((0.0, 1.0), (0.4, 0.94), (0.7, 0.72), (0.9, 0.42), (1.0, 0.04))], Z.snow_mat())
    B.build(shadows=False)
    T = Z.V.Stamp("yr_of_fir", Z.V.fir(3, True))
    for x, y, z, s in ((WX - 3.4, YB - 13.0, 4.8, 0.36), (WX + 0.4, YB - 15.0, 5.0, 0.42), (WX - 1.4, YB - 11.0, 4.0, 0.28), (WX - 6.5, YB - 14.0, 4.4, 0.42)):
        T.place(x, y, z, s, x)
    T.close()


def side_things():
    """옆벽: 문(화면 오른쪽), 단서 판과 옷걸이(화면 왼쪽)."""
    wd, wd2 = P("#8a5636", 0.72, 0.16), P("#c87850", 0.8, 0.1)
    with G.cut((-(X - 0.3), 0.0, 0.0), (1.0, 0.0, 0.0)):
        sh = Z.Shape()
        Z.box(sh, -1.8, 1.8, -0.1, 0.42, -0.1, 6.75, wd, 0.1)
        Z.box(sh, -1.42, 1.42, 0.0, 0.56, 0.0, 6.35, wd2, 0.07)
        for a, b in ((0.5, 2.7), (3.1, 5.9)):
            for u in (-0.68, 0.68):
                Z.box(sh, u - 0.5, u + 0.5, 0.3, 0.66, a, b, P("#b86a46", 0.8, 0.1), 0.07)
        sh.sphere((-1.12, 0.78, 2.9), 0.19, P("#d8a850", 0.45, 0.4))
        Z.link(sh, "yr_of_door", (-X, 3.0, 0.0), -90.0)
    with G.cut((X - 0.3, 0.0, 0.0), (-1.0, 0.0, 0.0)):
        sh = Z.Shape()                                                                     # 단서 판: 쪽지와 굵은 끈
        Z.box(sh, -2.6, 2.6, -0.1, 0.3, -1.6, 1.6, wd, 0.08)
        Z.box(sh, -2.36, 2.36, 0.1, 0.38, -1.36, 1.36, P("#d0a478", 0.95, 0.03), 0.0)
        for u, v, c in ((-1.6, 0.6, "#f4ecd8"), (-0.3, -0.5, "#cfe0f0"), (0.9, 0.65, "#f6d8d0"), (1.7, -0.6, "#f4ecd8")):
            Z.box(sh, u - 0.46, u + 0.46, 0.3, 0.45, v - 0.42, v + 0.42, P(c, 0.95, 0.03), 0.02)
            sh.sphere((u, 0.52, v + 0.3), 0.1, P("#d84c44", 0.6, 0.2))
        Z.link(sh, "yr_of_brd", (X, 2.0, 5.3), 90.0)
        B = Z.SB("yr_of_coat")
        x, y = X - 0.95, -2.6
        K.capsule(B, (x, y, 0.0), (x, y, 5.6), 0.13, wd, 18)
        Z.W.lathe(B, x, y, [(0.7, 0.0), (0.72, 0.1), (0.3, 0.3), (0.13, 0.5)], wd, 36)
        Z.ball(B, (x, y, 5.75), 0.2, 0.2, 0.2, wd, 26, 16)
        for a in range(4):
            q = Z.TAU * (a + 0.5) / 4
            K.capsule(B, (x, y, 4.9), (x + 0.55 * math.cos(q), y + 0.55 * math.sin(q), 5.3), 0.09, wd, 14)
        Z.W.lathe(B, x - 0.38, y + 0.38, [(0.12, 5.2), (0.3, 4.8), (0.36, 3.4), (0.28, 2.9), (0.02, 2.9)], P("#c8605a", 0.92, 0.05), 32)
        Z.A.done(B, 45)


def build(rng, lk):
    t = lk.get("yr", "morn")
    rng = random.Random(4101)
    warm = t == "warm"
    F = G.K.Batch("yr_of_floor")
    F.box((0.0, (YE + YB - 0.6) / 2, -0.5), (2 * X + 1.0, YE - YB + 0.6, 1.0),
          G.rug_floor("yr_of_fl", ("#a8724a", "#9c6842", "#b47c52"), 1.9, (0.0, 1.5), ((5.0, "#8c4c5c"), (4.4, "#e8c890"), (4.0, "#a85c64")), 0.7))
    F.build()
    walls(P("#5f8a90", 0.92, 0.05), P("#9a6644", 0.8, 0.1), P("#7e4e34", 0.75, 0.14))
    B = G.K.Batch("yr_of_ceil")                                                             # 천장과 굵은 들보
    B.box((0.0, (YE + YB) / 2, CEIL + 0.5), (2 * X + 1.0, YE - YB + 0.6, 1.0), P("#e0ccb0", 0.95, 0.03))
    for y in (-4.6, 0.6, 5.8, 11.0, 16.2):
        B.box((0.0, y, CEIL - 0.3), (2 * X - 0.1, 0.7, 0.75), P("#7e4e34", 0.75, 0.14))
    B.build()
    fireplace(t)
    bookcase(rng)
    window(t)
    side_things()
    # ---------------- 빛: 앞 위 큰 빛(얼굴), 난로의 주황빛, 창의 푸른빛
    Z.light("SPOT", (3.5, 13.0, 9.6), (0.0, 0.0, 2.0), "#ffe2c4" if not warm else "#ffdcb8", 2300 if not warm else 1500, 1.8, 110.0, 0.8, True)
    Z.light("SPOT", (0.0, 3.0, 10.2), (0.0, 3.0, 0.0), "#ffe0c0" if not warm else "#ffd8b0", 800, 2.0, 160.0)
    Z.light("POINT", (0.0, -3.6, 1.9), None, "#ff9448", 420 if not warm else 640, 0.9)
    Z.light("POINT", (2.4, -4.3, 6.0), None, "#ffc070", 70 if not warm else 130, 0.6)
    Z.light("SPOT", (WX, YB + 0.5, WZ), (1.0, 4.0, 0.0), "#cfe4ff" if not warm else "#ffb8a0", 260, 1.2, 120.0)
    Z.fill("#fff0e2" if not warm else "#ffe8d8", 0.75 if not warm else 0.5)

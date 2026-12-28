# -*- coding: utf-8 -*-
"""kk_road: 산으로 이어지는 시골 장터 길 (38편 engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5). 빈 무대 [-7..7, -5..16]
- 황토 길이 가운데에서 뒤 산으로 굽어 올라감. 가게 천막 넷: (5.6,-9.5) 채소, (-5.8,-10.5) 항아리, (9.5,-20) 천, (-9.5,-22) 짚신·바구니.
- 뒤에 초가 다섯 채, 양옆에 둥근 나무와 소나무, 먼 산 세 겹.
룩: kk_road_day
"""
import math

import kk_kitb as J

F, K, W, A, YG, P, M, ss = J.F, J.K, J.W, J.A, J.YG, J.P, J.M, J.K.ss


def path_x(y):
    return 4.2 * math.sin((y + 14.0) * 0.075) * ss((-14.0 - y) / 16.0)


def height(x, y):
    r = math.hypot(x * 0.9, y - 5.0)
    hill = ss((r - 24.0) / 44.0) * (4.0 + 1.6 * math.sin(x * 0.07 + 1.0) + 1.3 * math.sin(y * 0.08 + x * 0.03))
    return hill * (1.0 if y < 5 else 0.7) + 9.0 * ss((-34.0 - y) / 60.0)


def ground():
    def mk(nm):
        n = K.Nodes(nm, 0.94, 0.06)
        mm = n.math
        r = lambda v, a, b: F.D.ramp01(n, v, a, b)                                          # noqa: E731
        col = n.mix(0.45, n.blotch("#a4cf62", "#8cc054", 0.045), n.blotch("#b0d66c", "#94c658", 0.016))
        px = mm("MULTIPLY", mm("SINE", mm("MULTIPLY", mm("ADD", n.y, 14.0), 0.075)), mm("MULTIPLY", r(n.y, -14.0, -30.0), 4.2))
        wd = mm("ADD", mm("MULTIPLY", r(n.y, -28.0, -8.0), 5.2), 2.6)                        # 장터는 넓고 뒤로 좁아짐
        d = mm("SUBTRACT", mm("ABSOLUTE", mm("SUBTRACT", n.x, px)), wd)
        dirt = n.blotch("#dcb478", "#d0a468", 0.06)
        return n.done(n.mix(r(d, 0.7, -0.7), col, dirt))
    return K.cached("kk_b_rgnd", mk)


def stall(name, x, y, yaw, c, kind, rng):
    """가게: 굵은 장대 넷, 넓은 줄무늬 천막, 물건 놓인 나무 판."""
    wd, wd2, cr = P("#8f6240", 0.8, 0.1), P("#b98452", 0.78, 0.12), P("#fbeccc", 0.9, 0.05)
    B = K.SB(name)
    for sx in (-1, 1):
        K.cyl(B, (sx * 2.35, 1.25, -0.2), (0, 0, 1), 0.17, 4.6, wd, sides=16)
        K.cyl(B, (sx * 2.35, -1.25, -0.2), (0, 0, 1), 0.17, 5.7, wd, sides=16)
    n = 7                                                                              # 천막: 넓은 줄무늬 일곱
    for i in range(n):
        x0, x1 = -2.9 + 5.8 * i / n, -2.9 + 5.8 * (i + 1) / n
        rows = []
        for t in (0.0, 0.2, 0.4, 0.6, 0.8, 1.0):
            yy, zz = -1.8 + 3.9 * t, 5.75 - 1.45 * t - 0.3 * math.sin(math.pi * t)
            rows.append([(x0, yy, zz), (x1, yy, zz), (x1, yy, zz + 0.16), (x0, yy, zz + 0.16)])
        m = P(c, 0.9, 0.05) if i % 2 == 0 else cr
        K.loft(B, rows, m)
        r = (x1 - x0) / 2                                                               # 앞자락 둥근 드림
        pts = [(x1, 4.42), (x0, 4.42)] + [((x0 + x1) / 2 - r * math.cos(math.pi * k / 12), 3.95 - 0.5 * r * math.sin(math.pi * k / 12)) for k in range(13)]
        K.loft(B, [[(a, yy, b) for a, b in pts] for yy in (2.02, 2.18)], m)
    A.plate(B, (0, 0.5, 1.75), 5.0, 1.9, 0.24, wd2, 0.1, 0.06)
    A.plate(B, (0, 1.1, 0.0), 4.5, 0.3, 1.8, wd, 0.06, 0.05)
    z = 1.99
    if kind == "veg":
        for i, (px, cols, r) in enumerate(((1.65, ("#e8703a", "#f08a48"), 0.26), (0.0, ("#7fb850", "#93c85e"), 0.34), (-1.65, ("#d8432f", "#e45a3c"), 0.26))):
            W.lathe(B, px, 0.55, [(0.5, z - 0.02), (0.66, z + 0.38), (0.72, z + 0.4), (0.72, z + 0.48), (0.6, z + 0.46), (0.05, z + 0.3)], P("#c79a58", 0.92, 0.05), 28)
            for k in range(7):
                a = 1.05 * k
                q = 0.36 if k < 6 else 0.0
                K.ball(B, (px + q * math.cos(a), 0.55 + q * math.sin(a), z + (0.55 if k < 6 else 0.8)), r, r, r * 0.92, P(cols[k % 2], 0.6, 0.2), 20, 12)
    elif kind == "jar":
        for i, (px, r, h, cc) in enumerate(((1.7, 0.5, 1.1, "#a4593a"), (0.6, 0.42, 0.85, "#5f8a94"), (-0.45, 0.5, 1.15, "#8a4c38"), (-1.65, 0.45, 0.9, "#c98a4e"))):
            W.jar(B, px, 0.55, z - 0.03, r, h, P(cc, 0.4, 0.35), P("#6f3d2c", 0.5, 0.25))
    elif kind == "cloth":
        for i, (px, cc) in enumerate(((1.75, "#5fa6cc"), (0.6, "#f0b84a"), (-0.55, "#e2674c"), (-1.7, "#8fbf72"))):
            for k in range(2):
                K.capsule(B, (px, 0.05, z + 0.26 + 0.44 * k), (px, 1.05, z + 0.26 + 0.44 * k), 0.29 - 0.03 * k, P(cc if k == 0 else CL2[i], 0.92, 0.04), 20)
    else:
        for i, px in enumerate((1.6, 0.0, -1.6)):
            W.lathe(B, px, 0.55, [(0.44, z - 0.02), (0.62, z + 0.5), (0.7, z + 0.55), (0.66, z + 0.66), (0.56, z + 0.6), (0.4, z + 0.2), (0.05, z + 0.18)], P(("#c79a58", "#dab46c", "#b98a4a")[i], 0.92, 0.05), 30)
            W.torus(B, (px, 0.55, z + 0.62), 0.58, 0.1, P("#a4743c", 0.9, 0.05), "x", 32, 10)
    A.done(B, 40, (x, y, height(x, y)), yaw)


CL2 = ("#f3e2c4", "#d98a5c", "#4f7fa8", "#e8a0a8")


def build(rng, lk):
    K.grid_mesh("kk_b_rg", K.steps((-300, -48, 9), (-48, 48, 1.6), (48, 300, 9)), K.steps((-300, -72, 9), (-72, 48, 1.6), (48, 300, 9)), height, ground())
    for i, (x, y, yaw, c, k) in enumerate(((5.7, -9.5, -14, "#e2573f", "veg"), (-5.9, -10.5, 14, "#4f8fc4", "jar"), (9.0, -20.0, -20, "#f0b13e", "cloth"), (-9.0, -22.0, 20, "#6fb06a", "basket"))):
        stall("kk_b_sl%d" % i, x, y, yaw, c, k, rng)
    for i, (x, y, yaw, w, d, h) in enumerate(((13.5, -31.0, -24, 9.0, 5.6, 4.4), (-13.0, -35.0, 22, 9.4, 5.6, 4.4), (1.5, -47.0, -4, 8.6, 5.4, 4.2), (19.5, -8.0, -66, 9.0, 5.6, 4.4), (-19.5, -6.0, 66, 9.0, 5.6, 4.4),
                                              (-13.0, 38.0, 162, 9.0, 5.6, 4.4), (14.0, 41.0, 198, 9.2, 5.6, 4.4))):
        J.choga("kk_b_ch%d" % i, x, y, height(x, y) + 0.1, yaw, w, d, h)
    wd = P("#8a6450", 0.9, 0.06)
    gn = [F.leaf_mat("kk_b_gn%d" % i, *c) for i, c in enumerate((("#5a9a46", "#aad868"), ("#68a64e", "#b8e074")))]
    pk = [F.leaf_mat("kk_b_pk%d" % i, *c) for i, c in enumerate((("#e88f7a", "#ffcaa8"), ("#ee9c86", "#ffd6b8")))]
    for i, (x, y, s, c) in enumerate(((-3.8, -28.0, 1.0, pk), (19.5, -21.0, 1.25, gn), (-20.0, -20.0, 1.3, gn), (7.5, -41.0, 1.2, gn), (-24.0, -48.0, 1.5, gn), (25.0, -50.0, 1.5, gn), (-17.0, 9.0, 1.15, pk), (17.5, 10.0, 1.2, gn),
                                      (-1.0, 52.0, 1.3, gn), (28.0, 30.0, 1.4, gn), (-28.0, 26.0, 1.4, pk))):
        F.round_tree("kk_b_rt%d" % i, x, y, height(x, y), s, wd, c, rng)
    for i, (x, y, s) in enumerate(((-7.6, -45.0, 1.2), (31.0, -30.0, 1.5), (-32.0, -30.0, 1.5))):
        J.pine("kk_b_rpn%d" % i, x, y, height(x, y), s, rng, 0.6)
    B, st, ht = K.SB("kk_b_rfl"), P("#5fa544", 0.8, 0.1), P("#ee9a2c", 0.7, 0.12)
    ps = [P(c, 0.7, 0.12) for c in ("#fff6e6", "#ffd23c", "#ff9a86")]
    n = 0
    while n < 40:
        x, y = rng.uniform(-20, 20), rng.uniform(-26, 28)
        if abs(x) < 9.4 or (abs(x) > 14 and -14 < y < 0):
            continue
        n += 1
        F.flower(B, x, y, height(x, y), rng.uniform(0.75, 1.05), st, ps[n % 3], ht, rng)
    B.build()
    mc = J.MOUNT["day"]
    rk = J.rockmat("day")
    for i, (x, y, top, R) in enumerate(((-26.0, -190.0, 58.0, 34.0), (16.0, -215.0, 78.0, 40.0), (60.0, -200.0, 56.0, 36.0), (-78.0, -210.0, 66.0, 40.0), (30.0, 230.0, 60.0, 40.0), (-50.0, 220.0, 50.0, 36.0))):
        J.peak("kk_b_rpk%d" % i, x, y, -10.0, top, R, 2.1 * i + 1.0, rk)
    for i, (yb, h0, amp) in enumerate(((-150.0, 19.0, 5.0), (-270.0, 40.0, 9.0))):
        m = M("kk_b_rmt%d" % i, mc[i], 0.98, spec=0.02)
        YG.ridge("kk_b_rb%d" % i, yb, h0, amp, 1.2 + 2.1 * i, m, -360.0, 360.0)
        YG.ridge("kk_b_rf%d" % i, -yb + 10.0, h0 * 0.8, amp, 3.9 + 1.7 * i, m, -360.0, 360.0, back=-1.0)
    J.clouds("kk_b_rcl", [(-140.0, -640.0, 220.0, 40.0), (110.0, -680.0, 280.0, 44.0), (-20.0, -700.0, 340.0, 34.0), (330.0, -540.0, 230.0, 46.0), (-350.0, -520.0, 260.0, 48.0), (120.0, 640.0, 200.0, 42.0), (-140.0, 660.0, 260.0, 44.0)], "day", rng)
    K.front_fill("#fff2e0", 0.45)

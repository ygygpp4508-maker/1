# -*- coding: utf-8 -*-
"""zt_plaza: 42편 구름 위 시험 탑의 옥상 잔치 광장 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽)
- 우유색 돌바닥 z 0, 앞 무대 [-8..8, -2..16] 비움. 뒤 가운데 (0,-5) 폭 11 은 기계(zt_mach) 자리로 비움.
- 둘레 난간 x ±14, y -12.5, y 25. 뒤 모서리 작은 탑 (±7.4,-13.5), 깃대 (±6.6,-9.2), 옆 깃대 (±10.6, 0 / 8 / 16).
- 반대쪽(+y) 가운데 (0,23) 탑 꼭대기 집과 둥근 금빛 문. 난간 밖은 구름 바다.
룩: zt_plaza_day / zt_plaza_gold.
"""
import math
import random

import sets as S
import zt_kitb as Z

K, P = Z.K, Z.P
X, YB, YF = 14.0, -12.5, 25.0


def floor(t):
    """커다란 우유색 판돌: 둥근 무늬와 하늘색 띠 (모두 한 면 안의 색)."""
    def mk(nm):
        n = Z.Nodes(nm, 0.85, 0.08)
        i, j = n.math("FLOOR", n.math("DIVIDE", n.x, 3.4)), n.math("FLOOR", n.math("DIVIDE", n.y, 3.4))
        a = n.math("GREATER_THAN", n.math("FLOORED_MODULO", n.math("ADD", i, j), 2.0), 0.5)
        col = n.mix(a, "#e4dcca", "#d8d0c0")
        dy = n.math("SUBTRACT", n.y, 4.0)
        r = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", n.x, n.x), n.math("MULTIPLY", dy, dy)))
        for rad, c in ((8.2, "#8cc4e4"), (7.5, "#e8e0ce"), (4.0, "#e2c078"), (3.6, "#dcd4c4")):
            col = n.mix(n.math("LESS_THAN", r, rad), col, c)
        return n.done(col)
    B = Z.G.K.Batch("zt_pl_floor")
    B.box((0.0, (YB + YF) / 2, -1.5), (2 * X + 1.6, YF - YB + 1.6, 3.0), Z.V.cached("zt_pl_fl", mk))
    B.build()


def rail(B, x0, y0, x1, y1, st, st2):
    """통통한 난간: 받침, 둥근 기둥, 손잡이 돌."""
    d = math.hypot(x1 - x0, y1 - y0)
    n = max(1, round(d / 1.25))
    for k in range(n):
        u = (k + 0.5) / n
        x, y = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
        Z.W.lathe(B, x, y, [(0.26, 0.3), (0.27, 0.44), (0.17, 0.56), (0.3, 0.88), (0.29, 1.04), (0.15, 1.34), (0.25, 1.46), (0.26, 1.62)], st2, 26)
    for z0, z1, w in ((-0.2, 0.36, 0.72), (1.56, 1.9, 0.66)):
        sh = Z.Shape()
        Z.box(sh, -d / 2, d / 2, -w / 2, w / 2, z0, z1, st, 0.1)
        Z.link(sh, "zt_pl_rail", ((x0 + x1) / 2, (y0 + y1) / 2, 0), math.degrees(math.atan2(y1 - y0, x1 - x0)))


def post(B, x, y, st, gd):
    Z.W.lathe(B, x, y, [(0.62, -0.2), (0.62, 0.42), (0.5, 0.52), (0.5, 1.8), (0.66, 1.92), (0.66, 2.16), (0.3, 2.28), (0.02, 2.3)], st, 36)
    Z.ball(B, (x, y, 2.58), 0.36, 0.36, 0.36, gd, 34, 22)


def turret(B, x, y, s, st, st2, bl, gd, win):
    """하늘색 고깔 지붕의 작은 탑."""
    Z.W.lathe(B, x, y, [(1.5 * s, -0.5), (1.5 * s, 0.7), (1.32 * s, 0.85), (1.26 * s, 6.0 * s), (1.5 * s, 6.35 * s), (1.62 * s, 6.5 * s), (1.62 * s, 6.95 * s), (1.3 * s, 7.0 * s)], st, 60)
    Z.W.lathe(B, x, y, [(1.2 * s, 6.9 * s), (1.95 * s, 6.92 * s), (1.98 * s, 7.06 * s), (1.45 * s, 7.9 * s), (0.85 * s, 9.1 * s), (0.36 * s, 10.3 * s), (0.08 * s, 10.9 * s)], bl, 60)
    Z.ball(B, (x, y, 11.05 * s), 0.36 * s, 0.36 * s, 0.36 * s, gd, 32, 20)
    Z.hoop(B, (x, y, 3.0 * s), (0, 0, 1), 1.3 * s, 0.13 * s, gd, 60, 12)
    sg = 1 if y < 5 else -1
    sh = Z.Shape()
    sh.prism(Z.arch(0, 0.56 * s, 1.1 * s, 16), -0.5, 0.2, st2, 0.06)
    sh.prism(Z.arch(0, 0.38 * s, 1.1 * s, 16, 0.18 * s), -0.3, 0.3, win, 0.0)
    Z.link(sh, "zt_pl_tw", (x, y + sg * 1.22 * s, 3.9 * s), 0 if sg > 0 else 180)


def flag(name, B, x, y, h, yaw, i, gd, side):
    """금빛 깃대와 하늘색 깃발 (별 하나). 48프레임에 천천히 흔들림."""
    Z.W.lathe(B, x, y, [(0.5, -0.1), (0.5, 0.3), (0.24, 0.48), (0.15, 0.7), (0.14, h), (0.02, h + 0.02)], gd, 28)
    Z.ball(B, (x, y, h + 0.2), 0.3, 0.3, 0.3, gd, 30, 20)
    sh = Z.Shape()
    m, m2 = P(("#6cb8e8", "#8cccf0")[i % 2], 0.92, 0.05), P("#fff2d8", 0.92, 0.05)
    a, b = 0.24 * side, 2.5 * side
    w = [(a, 0), (b, 0), (b, -3.5), ((a + b) / 2, -4.3), (a, -3.5)]
    sh.prism(w if side < 0 else w[::-1], -0.07, 0.07, m, 0.05)
    c = (a + b) / 2
    for q in (-1, 1):
        sh.prism(Z.star(c, -1.75, 0.72), *(sorted((q * 0.03, q * 0.14))), m2, 0.02)
    Z.box(sh, *sorted((a - 0.12 * side, b + 0.16 * side)), -0.13, 0.13, -0.12, 0.14, gd, 0.05)
    ob = Z.link(sh, name, (x, y, h - 0.6), yaw)
    Z.drive(ob, "rotation_euler", "%.4f+0.06*sin(frame*2*pi/48+%.2f)" % (math.radians(yaw), 1.1 * i), 2)


def bunting(x0, y0, z0, x1, y1, z1, sag, i, cols):
    """깃대 사이에 늘어진 굵은 끈과 세모 깃발."""
    B = Z.SB("zt_pl_bun")
    f = lambda u: Z.Vector((x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, z0 + (z1 - z0) * u - 4 * sag * u * (1 - u)))      # noqa: E731
    Z.tube(B, [f(k / 24) for k in range(25)], [0.075] * 25, P("#e8d8b4", 0.9, 0.05), 14)
    n = max(3, round(math.dist((x0, y0), (x1, y1)) / 1.3))
    dx, dy = (x1 - x0), (y1 - y0)
    yaw = math.degrees(math.atan2(dy, dx))
    for k in range(n):
        p = f((k + 0.5) / n)
        sh = Z.Shape()
        sh.prism([(-0.42, 0.02), (0.0, -0.98), (0.42, 0.02)], -0.05, 0.05, cols[(k + i) % len(cols)], 0.03)
        Z.link(sh, "zt_pl_tri", p, yaw)
    Z.A.done(B, 60)


def house(t, st, st2, bl, gd, win):
    """반대쪽: 광장으로 올라오는 탑 꼭대기 집 (둥근 금빛 문, 앞이 -y)."""
    sh = Z.Shape()
    Z.box(sh, -4.4, 4.4, -3.0, 0.0, -0.3, 6.4, st, 0.12)
    Z.box(sh, -4.7, 4.7, -3.2, 0.3, -0.3, 0.7, st2, 0.1)
    Z.box(sh, -4.8, 4.8, -3.3, 0.4, 6.2, 6.9, st2, 0.12)
    sh.prism(Z.arch(0, 1.9, 2.7, 22), -0.1, 0.42, st2, 0.08)
    for s in (-1, 1):
        q = [(0.05, 0.0), (1.55, 0.0), (1.55, 2.7)] + [(1.55 * math.cos(math.pi / 2 * k / 12), 2.7 + 1.55 * math.sin(math.pi / 2 * k / 12)) for k in range(1, 12)] + [(0.05, 4.24)]
        sh.prism([(s * a, b) for a, b in (q if s > 0 else q[::-1])], 0.1, 0.56, gd, 0.05)
        sh.prism(Z.star(s * 0.78, 2.4, 0.5), 0.4, 0.72, P("#fff0d0", 0.7, 0.15), 0.04)
        sh.prism(Z.arch(s * 3.25, 0.68, 1.2, 16, 0.0), -0.1, 0.3, st2, 0.06) if False else None
        c = s * 3.2
        sh.prism([(x, z + 2.5) for x, z in Z.arch(c, 0.72, 1.3, 16)], -0.1, 0.26, st2, 0.06)
        sh.prism([(x, z + 2.5) for x, z in Z.arch(c, 0.5, 1.3, 16, 0.2)], 0.0, 0.36, win, 0.0)
    Z.link(sh, "zt_pl_house", (0, 23.0, 0), 180)
    B = Z.SB("zt_pl_hr")
    Z.W.lathe(B, 0, 24.5, [(3.3, 6.6), (3.3, 7.4), (3.6, 7.5), (3.6, 7.9), (3.0, 8.0)], st2, 64)
    Z.W.lathe(B, 0, 24.5, [(3.7, 7.8), (3.74, 7.95), (2.9, 9.2), (1.7, 10.9), (0.7, 12.7), (0.1, 13.8)], bl, 64)
    Z.ball(B, (0, 24.5, 14.0), 0.5, 0.5, 0.5, gd, 34, 22)
    Z.A.done(B, 45)


def sea(t, rng):
    """난간 밖 구름 바다: 둥근 뭉게구름이 겹겹이."""
    B = Z.SB("zt_pl_sea")
    m = Z.YG.cloud_mat("zt_sea_" + t, *{"day": ("#dfeaf8", "#9cc0ea"), "gold": ("#ffdcb4", "#e89c90")}[t])
    m2 = Z.YG.cloud_mat("zt_cl_" + t, *Z.CLOUD[t])
    for r, s, top in ((33, 7.5, -3.0), (47, 11, -2.2), (68, 16, -1.0), (100, 23, 0.4), (150, 34, 2.0), (230, 50, 4.0), (340, 72, 6.0)):
        n = int(Z.TAU * r / (1.15 * s))
        for k in range(n):
            a = Z.TAU * (k + 0.5 * rng.random()) / n
            q = s * rng.uniform(0.82, 1.18)
            h = q * 0.62
            c = (r * math.cos(a), 6 + r * math.sin(a), top - h + rng.uniform(-0.12, 0.1) * s)
            Z.ball(B, c, q, q, h, m, 40, 22)
            for j in range(3):                                                              # 위에 얹힌 작은 뭉치
                b, e = rng.uniform(0, Z.TAU), q * rng.uniform(0.34, 0.46)
                Z.ball(B, (c[0] + 0.5 * q * math.cos(b), c[1] + 0.5 * q * math.sin(b), c[2] + 0.84 * h), e, e, e * 0.72, m, 28, 16)
    Z.W.lathe(B, 0, 6, [(20, -12), (60, -10), (420, -8), (900, -6)], m, 64)
    for x, y, z, s in ((-120, -640, 235, 36), (125, -680, 285, 42), (-330, -520, 230, 46), (340, -540, 240, 46), (120, 640, 220, 42), (-130, 660, 270, 44), (640, 60, 230, 44), (-640, 40, 230, 44)):
        Z.YG.cloud(B, x, y, z, s, m2, rng)
    B.build(shadows=False)


def build(rng, lk):
    t = lk.get("zt", "day")
    rng = random.Random(4202)
    st, st2, bl, gd = P("#ece4d2", 0.85, 0.08), P("#d6ccba", 0.88, 0.07), P("#5cacdc", 0.7, 0.14), P(Z.GOLD, 0.45, 0.4)
    win = Z.sky_glow("zt_plw_" + t, *(("#fff0c0", 0.95) if t == "day" else ("#ffd47c", 1.15)))
    floor(t)
    sea(t, rng)
    B = Z.SB("zt_pl_st")
    for x0, y0, x1, y1 in ((-5.4, YB, 0, YB), (0, YB, 5.4, YB), (X, -10.6, X, 1.0), (X, 1.0, X, 12.6), (X, 12.6, X, YF), (-X, -10.6, -X, 1.0), (-X, 1.0, -X, 12.6), (-X, 12.6, -X, YF), (4.6, YF, X, YF), (-X, YF, -4.6, YF), (9.2, YB, X, YB), (-X, YB, -9.2, YB)):
        rail(B, x0, y0, x1, y1, st, st2)
    for x, y in ((0, YB), (X, 1.0), (X, 12.6), (-X, 1.0), (-X, 12.6), (X, YB), (-X, YB), (X, YF), (-X, YF), (5.6, YF), (-5.6, YF)):
        post(B, x, y, st, gd)
    for s in (-1, 1):
        turret(B, 7.4 * s, -13.5, 1.05, st, st2, bl, gd, win)
    poles = [(6.6, -9.2, 7.6), (-6.6, -9.2, 7.6), (10.6, 0.0, 7.2), (-10.6, 0.0, 7.2), (10.6, 8.0, 7.2), (-10.6, 8.0, 7.2), (10.6, 16.0, 7.2), (-10.6, 16.0, 7.2), (6.6, 21.4, 7.2), (-6.6, 21.4, 7.2)]
    for i, (x, y, h) in enumerate(poles):
        flag("zt_pl_fg%d" % i, B, x, y, h, (0 if y < -5 else 180 if y > 20 else (-90 if x > 0 else 90)), i, gd, (1 if x > 0 else -1) * (-1 if y < 20 else 1))
    for o in Z.A.done(B, 45):
        pass
    cols = [P(c, 0.92, 0.05) for c in ("#fff2d8", "#6cb8e8", "#f2b8a0", "#e9c060")]
    for i, (a, b) in enumerate(((0, 1), (0, 2), (1, 3), (2, 4), (3, 5), (4, 6), (5, 7), (8, 9))):
        (x0, y0, h0), (x1, y1, h1) = poles[a], poles[b]
        up = 4.6 if i == 0 else 0.1
        if i == 0:                                                                         # 기계 위로 높이 걸린 줄은 두 탑 사이
            bunting(7.4, -13.0, 11.3, -7.4, -13.0, 11.3, 0.9, i, cols)
        else:
            bunting(x0, y0, h0 + up, x1, y1, h1 + up, 1.1, i, cols)
    house(t, st, st2, bl, gd, win)
    # ---------------- 빛
    Z.fill(*Z.FILL[t])
    b = S.sun(0.7, 24.0, 180.0, Z.FILL[t][0], 20.0, False)                                    # 반대 샷에서 얼굴이 어둡지 않게
    b.name, b.data.specular_factor = "zt_back", 0.0

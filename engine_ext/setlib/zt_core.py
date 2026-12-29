# -*- coding: utf-8 -*-
"""zt_core: 42편 거대한 기계의 속 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z 0)
- 둥근 구리 방 안쪽 x -11..11, y -8..30, 벽 높이 11 위로 둥근 천장 (꼭대기 16.5). 앞 무대 [-6..6, -4..15] 비움.
- 뒤 가운데 둥근 문(닫힘) (0,-7.6, z 3.5) 반지름 2.4, 위에 맞물린 톱니 셋, 양옆에 천장에서 내려온 나팔관과 복숭아빛 등.
룩: zt_core_dim / zt_core_glow.
"""
import math

import sets as S
import zt_kitb as Z

K, P, G = Z.K, Z.P, Z.G
GD = "#f2a94c"
CX, CY, RX, RY, HW, HT = 0.0, 11.0, 11.0, 19.0, 11.0, 16.5


def wall(a, q=1.0):
    """각도 a 의 벽 자리 (둥근 네모 평면). q: 안쪽으로 줄이는 비율."""
    c, s = math.cos(a), math.sin(a)
    f = (abs(c) ** 4 + abs(s) ** 4) ** -0.25
    return CX + RX * q * f * c, CY + RY * q * f * s


def prof(v):
    """v 0..1 벽, 1..2 천장: (비율, 높이)."""
    if v <= 1:
        return 1.0, HW * v
    t = (v - 1) * math.pi / 2
    return math.cos(t) ** 0.8 if v < 2 else 0.0, HW + (HT - HW) * math.sin(t)


def angs(n):
    """둘레를 고르게 나눈 각도."""
    m = 2400
    ps = [wall(Z.TAU * k / m) for k in range(m + 1)]
    ln = [0.0]
    for a, b in zip(ps, ps[1:]):
        ln.append(ln[-1] + math.dist(a, b))
    out, j = [], 0
    for i in range(n):
        while ln[j] < ln[-1] * i / n:
            j += 1
        out.append(Z.TAU * j / m)
    return out


def shell(t):
    B = Z.SB("zt_co_wall")
    cp, cp2, rb, tl = P("#9c6044", 0.62, 0.22), P("#8c543c", 0.62, 0.22), P(Z.COPPER, 0.45, 0.4), P("#1f5c5e", 0.85, 0.08)
    A2 = angs(216)
    for part, vs, m in ((0, [k / 8 for k in range(9)], cp), (1, [1 + k / 14 for k in range(14)] + [1.995], tl)):
        for i in range(216):
            a, b = A2[i], A2[(i + 1) % 216] + (Z.TAU if i == 215 else 0.0)
            mm = (cp, cp2)[(i // 12) % 2] if part == 0 else m
            vv, ff = B.parts.setdefault(mm, ([], []))
            o = len(vv)
            for v in vs:
                q, z = prof(v)
                for t2 in (a, b):
                    x, y = wall(t2, q)
                    vv.append((x, y, z))
            ff.extend((o + 2 * j, o + 2 * j + 1, o + 2 * j + 3, o + 2 * j + 2) for j in range(len(vs) - 1))
    B.build()
    B = Z.SB("zt_co_rib")
    for i in range(18):                                                                    # 굵은 세로 갈비와 큰 못머리
        a = A2[i * 12]
        ps = []
        for k in range(25):
            q, z = prof(2 * k / 24 if k < 24 else 1.96)
            x, y = wall(a, q)
            ps.append((x, y, z))
        Z.tube(B, ps, [0.3] * 25, rb, 18)
        for z in (1.9, 6.9, 10.6):
            x, y = wall(a)
            dx, dy = CX - x, CY - y
            d = math.hypot(dx, dy)
            Z.ball(B, (x + 0.34 * dx / d, y + 0.34 * dy / d, z), 0.27, 0.27, 0.27, P(GD, 0.5, 0.35), 26, 16)
    for z, r in ((0.25, 0.36), (HW, 0.36)):                                                   # 둘레 띠
        pts = [wall(a, 0.995) for a in A2]
        Z.tube(B, [(x, y, z) for x, y in pts + pts[:2]], [r] * 218, rb, 16)
    Z.A.done(B, 50)


def hatch():
    """뒤 가운데 둥근 문 (닫힘)."""
    sh, cp, rm, gd = Z.Shape(), P("#b06c44", 0.5, 0.32), P(Z.COPPER, 0.42, 0.45), P(GD, 0.45, 0.4)
    y, z, r = -7.75, 3.5, 2.4
    sh.prism(Z.disc(0, z, r + 0.42, 72), y - 0.5, y + 0.42, rm, 0.12)
    sh.prism(Z.disc(0, z, r, 72), y, y + 0.6, P("#1f5c5e", 0.85, 0.08), 0.04)
    sh.prism(Z.disc(0, z, r - 0.18, 72), y, y + 0.78, cp, 0.12)
    sh.prism(Z.star(0, z + 0.1, 1.15), y + 0.6, y + 0.98, gd, 0.08)
    for k in range(8):
        a = Z.TAU * (k + 0.5) / 8
        sh.prism(Z.disc((r + 0.21) * math.cos(a), z + (r + 0.21) * math.sin(a), 0.16, 32), y + 0.2, y + 0.62, gd, 0.07)
    for s in (-0.9, 0.9):                                                                   # 경첩
        Z.box(sh, 2.0, 3.05, y + 0.3, y + 0.94, z + s - 0.24, z + s + 0.24, rm, 0.08)
    Z.link(sh, "zt_co_hatch")


def pipe_horn(B, x, y, z, d, s=0.86):
    """천장에서 내려와 끝이 나팔꽃처럼 벌어진 말하는 관."""
    d = Z.Vector(d).normalized()
    cp, cp2 = P(Z.COPPER, 0.42, 0.45), P(Z.COPPER2, 0.5, 0.35)
    e = Z.Vector((x, y, z)) - d * (1.45 * s)
    c = Z.Vector((x - 0.2 * d.x, y - 1.5 * s * d.y, z + 2.2))
    top = Z.Vector((c.x, c.y, 16.0))
    pts = [top, Z.Vector((c.x, c.y, 9.0)), Z.Vector((c.x, c.y, z + 3.4))]
    for k in range(9):
        u = k / 8
        pts.append((1 - u) ** 2 * Z.Vector((c.x, c.y, z + 3.0)) + 2 * u * (1 - u) * (e - d * 1.0) + u * u * e)
    Z.tube(B, pts, [0.24] * len(pts), cp2, 26)
    Z.bell(B, (x, y, z), d, s, cp, P("#1c4e50", 0.9, 0.05), 0.24)
    f = (abs((c.x - CX) / RX) ** 4 + abs((c.y - CY) / RY) ** 4) ** 0.25                      # 천장과 만나는 곳에 둥근 받침
    zc = HW + (HT - HW) * math.sin(math.acos(min(1.0, f ** 1.25)))
    Z.W.lathe(B, c.x, c.y, [(0.26, zc - 1.0), (0.5, zc - 0.75), (0.6, zc - 0.3), (0.66, zc + 2.4)], cp, 36)
    R0, tt = math.hypot(c.x - CX, c.y - CY) / f, math.acos(min(1.0, f ** 1.25))
    rz = [(R0 * math.cos(q) ** 0.8, HW + (HT - HW) * math.sin(q)) for q in (tt - 0.03, tt + 0.03)]
    dr, dz = abs(rz[1][0] - rz[0][0]), rz[1][1] - rz[0][1]
    h = Z.Vector((CX - c.x, CY - c.y, 0)).normalized()
    nn = (h * dz + Z.Vector((0, 0, -dr))).normalized()
    Z.tube(B, [Z.Vector((c.x, c.y, zc)) + nn * q for q in (-0.3, 0.1, 0.24, 0.3)], [1.12, 1.12, 1.0, 0.7], cp2, 44)
    for q in (z + 3.6, 9.4):
        Z.hoop(B, (c.x, c.y, q), (0, 0, 1), 0.27, 0.12, P(GD, 0.5, 0.35), 32, 12)


def lamp(B, G2, x, y, z, m):
    """벽등: 복숭아빛 둥근 유리."""
    cp = P(Z.COPPER2, 0.5, 0.35)
    Z.W.lathe(B, x, y, [(0.02, z - 0.85), (0.2, z - 0.8), (0.44, z - 0.5), (0.5, z - 0.32), (0.3, z - 0.3)], cp, 36)
    Z.ball(G2, (x, y, z), 0.48, 0.48, 0.52, m, 36, 24)
    Z.W.lathe(B, x, y, [(0.36, z + 0.36), (0.4, z + 0.46), (0.2, z + 0.62), (0.02, z + 0.66)], cp, 36)


def build(rng, lk):
    t = lk.get("zt", "dim")
    glow = t == "glow"
    F = G.K.Batch("zt_co_floor")
    F.box((0.0, 11.0, -0.5), (25.0, 41.0, 1.0), G.rug_floor("zt_co_fl", ("#2c6466", "#285c5f", "#306c6d"), 2.4, (0.0, 3.0), ((7.4, "#a8623c"), (7.0, "#245658"), (3.0, "#a8623c"), (2.6, "#2f7072")), 0.72))
    F.build()
    shell(t)
    hatch()
    m, m2, m3 = P(Z.COPPER, 0.45, 0.4), P("#2a7a78", 0.7, 0.15), P(GD, 0.5, 0.35)
    r1, n1, r2, n2 = 2.5, 18, 2.2222, 16                                                    # 맞물린 톱니 셋
    x1, z1 = 4.25, 8.4
    dd = r1 + r2 + 0.03
    z2 = z1 + math.sqrt(dd * dd - x1 * x1)
    ph = math.atan2(z2 - z1, -x1)
    p1, p2 = Z.TAU / n1, Z.TAU / n2
    b = ph + math.pi + p2 / 2
    ph2 = math.atan2(z1 - z2, -x1)
    dl = ((ph2 - b) / p2) % 1.0
    c = ph2 + math.pi + (dl - 0.5) * p1
    Z.gear("zt_g1", x1, -6.35, z1, r1, n1, ph, 2, m, m2, m3)
    Z.gear("zt_g2", 0.0, -6.35, z2, r2, n2, b, -2, m, m2, m3)
    Z.gear("zt_g3", -x1, -6.35, z1, r1, n1, c, 2, m, m2, m3)
    sh = Z.Shape()
    for x, z in ((x1, z1), (0, z2), (-x1, z1)):                                               # 톱니 축
        sh.prism(Z.disc(x, z, 0.4, 32), -8.3, -6.5, P(Z.COPPER2, 0.5, 0.35), 0.0)
    Z.link(sh, "zt_co_ax")
    B, L = Z.SB("zt_co_horn"), Z.SB("zt_co_lg")
    pm = Z.sky_glow("zt_peach_" + t, "#ffc49c" if not glow else "#ffd0a0", 1.05 if not glow else 1.25)
    for x, y, z, d in ((5.35, -5.0, 4.5, (-0.25, 0.75, -0.55)), (-5.35, -5.0, 4.5, (0.25, 0.75, -0.55)), (8.6, 0.5, 4.8, (-0.8, 0.3, -0.5)), (-8.6, 0.5, 4.8, (0.8, 0.3, -0.5)), (8.8, 6.5, 4.6, (-0.8, 0.0, -0.5)),
                       (-8.8, 6.5, 4.6, (0.8, 0.0, -0.5)), (8.6, 13.0, 4.8, (-0.8, -0.2, -0.5)), (-8.6, 13.0, 4.8, (0.8, -0.2, -0.5)), (4.6, 27.0, 4.6, (-0.2, -0.75, -0.5)), (-4.6, 27.0, 4.6, (0.2, -0.75, -0.5)), (0.0, 27.6, 6.6, (0.0, -0.8, -0.5))):
        pipe_horn(B, x, y, z, d)
    for x, y, z in ((3.75, -7.0, 4.7), (-3.75, -7.0, 4.7), (10.0, 3.4, 5.6), (-10.0, 3.4, 5.6), (10.0, 10.0, 5.6), (-10.0, 10.0, 5.6), (2.4, 28.6, 5.6), (-2.4, 28.6, 5.6)):
        lamp(B, L, x, y, z, pm)
    Z.A.done(B, 50)
    L.build(shadows=False)
    # ---------------- 빛: 앞 위 따뜻한 빛(얼굴), 뒤 등불, 청록 기운
    k = 1.35 if glow else 1.0
    Z.light("SPOT", (3.5, 14.0, 9.6), (0.0, 0.0, 2.0), "#ffdcc0" if not glow else "#ffe8d6", 2200 * k, 1.8, 110.0, 0.8, True)
    Z.light("SPOT", (0.0, 4.0, 13.0), (0.0, 3.0, 0.0), "#ffd8bc" if glow else "#c4e4e0", 900 * k, 2.0, 160.0)
    for s in (-1, 1):
        Z.light("POINT", (3.75 * s, -5.6, 4.9), None, "#ffb080", 170, 0.6)
        Z.light("POINT", (8.6 * s, 6.0, 6.0), None, "#ffc098", 260, 0.8)
    Z.light("SPOT", (0.0, 2.0, 12.0), (0.0, -8.0, 7.0), "#ffd0a8" if glow else "#a8e0dc", 900 * k, 1.5, 120.0)
    Z.light("SPOT", (0.0, 12.0, 11.0), (0.0, 30.0, 4.0), "#ffd8b8", 2600 * k, 1.5, 130.0)
    Z.fill("#ffe8d8" if not glow else "#fff4ec", 0.62 if not glow else 0.8)

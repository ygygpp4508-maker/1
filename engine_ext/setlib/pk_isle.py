# -*- coding: utf-8 -*-
"""pk_isle: 28편 바다 위 보물섬 (engine_ext 2026-12, 전부 직접 모델링, 오리지널, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽)
- 바다 면 평균 z=0. 무대 둘레 (x -14..14, y -8..24) 는 잔잔하게 (약 ±0.15) 일렁이고 멀리 갈수록 커짐, 48프레임 반복. 바닥 없음: 인물은 물에 띄움.
- 섬: 가운데 (0, -88), 폭 50, 높이 21 의 고래 등 모양 바위섬. 화면 왼쪽(+x)이 둥근 머리, 오른쪽(-x)이 낮은 등과 꼬리 모양 바위.
  앞 가운데 물가에 둥근 동굴 입구 (폭 9, 높이 8, 안쪽 푸른 빛), 모래톱, 풀과 야자수.
- 멀리 작은 섬 둘. 반대 샷은 열린 바다.
룩: pk_isle_day.
"""
import math
import random

import mu_kita as D
import pk_kita as P

K, M, ss = P.K, P.M, P.ss
CX, CY = 0.0, -88.0


def smax(a, b, k):
    h = max(0.0, k - abs(a - b)) / k
    return max(a, b) + h * h * k * 0.25


def dome(x, y, cx, cy, rx, ry, h, p=0.62):
    d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
    return h * (1 - d) ** p if d < 1 else -6.0 * min(1.0, d - 1)


def rock(x, y):
    """고래 등: 왼쪽 큰 머리 + 오른쪽으로 길게 낮아지는 등. 큰 물결 모양으로만 울퉁불퉁."""
    x, y = x - CX, y - CY
    z = dome(x, y, 7.5, 0.0, 17.5, 14.0, 21.0)
    z = smax(z, dome(x, y, -7.0, 0.0, 18.5, 11.5, 14.0), 5.0)
    z = smax(z, dome(x, y, -17.5, -0.5, 9.0, 7.5, 6.6), 3.0)
    if z > 0:
        z += ss(z / 4.0) * (0.55 * math.sin(x * 0.52 + 0.7) * math.sin(y * 0.46 + 0.4) + 0.32 * math.sin(x * 0.95 + y * 0.7))
    return z


def beach(x, y):
    d = math.hypot((x - CX - 0.5) / 30.0, (y - CY - 2.0) / 20.5)
    return 1.15 - 2.6 * max(0.0, d - 0.62) / 0.38 + 0.12 * math.sin(x * 0.3)


def ground(x, y):
    return max(rock(x, y), beach(x, y))


def shore(x, y):
    """물가 거품 0..1 (땅 높이가 물 높이에 가까운 바깥 띠)."""
    g = max(-9.0, beach(x, y))
    for (cx, cy, r) in ((-29.0, -86.0, 4.2), (24.5, -72.0, 3.0), (-20.5, -70.5, 2.6)):
        g = max(g, 0.4 - 0.9 * max(0.0, math.hypot(x - cx, (y - cy)) - r))
    return ss((g + 1.5) / 1.1)


def build(rng, lk):
    rng = random.Random(2803)
    P.sea("pk_is_sea", 0.0, ("#1f86cc", "#1fa8c8", "#6fdcd4", "#ffffff"), 0.75, (1.16, 1.36), ship=(14.0, -8.0, 24.0), near_amp=0.2, isle=shore)
    # ---------------- 바위 (풀은 재질 안에서: 위쪽을 보는 높은 면만 초록)
    n = K.Nodes("pk_is_rockm", 0.92, 0.12)
    col = n.blotch("#8d96ac", "#7b849c", 0.09)
    geo = n.nt.nodes.new("ShaderNodeNewGeometry")
    sp = n.nt.nodes.new("ShaderNodeSeparateXYZ")
    n.nt.links.new(geo.outputs["Normal"], sp.inputs[0])
    g = n.math("MULTIPLY", P.ramp01(n, sp.outputs["Z"], 0.66, 0.76), P.ramp01(n, n.z, 6.0, 7.4))
    col = n.mix(g, col, n.blotch("#79bf5e", "#66ae52", 0.12))
    xs, ys = K.steps((-30, 30, 0.6)), K.steps((-20, 20, 0.6))
    K.grid_mesh("pk_is_rock", [CX + x for x in xs], [CY + y for y in ys], rock, n.done(col))
    n = K.Nodes("pk_is_sandm", 0.92, 0.12)
    sand = n.mix(P.ramp01(n, n.z, 0.55, 0.2), n.blotch("#f0d8a4", "#e8cc94", 0.1), "#d2b07c")
    K.grid_mesh("pk_is_sand", [CX + x for x in K.steps((-36, 36, 1.5))], [CY + y for y in K.steps((-26, 28, 1.5))], beach, n.done(sand))
    # ---------------- 동굴 입구: 둥근 돌테 + 어두운 안쪽 + 푸른 빛
    fy = CY + 13.6
    stone = [M("pk_is_st%d" % i, c, 0.92, spec=0.12) for i, c in enumerate(("#9aa3b8", "#8a93aa", "#a6aec0"))]
    G = P.SB("pk_is_arch")
    R, zc = 4.7, 3.7
    for k in range(11):
        a = math.pi * k / 10
        x, z = R * math.cos(a), zc + R * math.sin(a)
        P.ball(G, (CX + x, fy, z), 1.45, 1.9, 1.35, stone[k % 3], 24, 14)
    for s in (-1, 1):
        P.ball(G, (CX + s * (R + 0.1), fy + 0.1, 2.0), 1.55, 2.0, 1.6, stone[1], 24, 14)
        P.ball(G, (CX + s * (R + 0.35), fy + 0.4, 0.6), 1.8, 2.2, 1.4, stone[2], 24, 14)
    G.build()

    def arch(y, r, z1, m, nm):
        B = K.Batch(nm)
        pts = [(CX + r, y, 0.0)] + [(CX + r * math.cos(math.pi * k / 24), y, z1 + r * math.sin(math.pi * k / 24)) for k in range(25)] + [(CX - r, y, 0.0)]
        vs, fs = B.parts.setdefault(m, ([], []))
        vs.extend(pts)
        fs.append(tuple(reversed(range(len(pts)))))
        B.build(shadows=False)
    B = P.SB("pk_is_tunnel")                                                                  # 바위 앞으로 살짝 나온 동굴 목 (안이 깊어 보이게 단계로 밝아짐)
    P.loft(B, [[(CX + 5.9 * math.cos(2 * math.pi * q / 40), y, 3.4 + 5.6 * math.sin(2 * math.pi * q / 40)) for q in range(40)] for y in (fy - 10.0, fy - 1.2, fy - 0.5)], stone[1])
    B.build()
    arch(fy - 0.3, 4.4, 3.7, D.no_haze(P.S.emit_mat("pk_is_in0", "#16264e", 1.0)), "pk_is_in0")
    arch(fy - 0.1, 3.3, 3.0, D.no_haze(P.S.emit_mat("pk_is_in1", "#1f4682", 1.0)), "pk_is_in1")
    arch(fy + 0.1, 2.1, 2.3, D.no_haze(P.S.emit_mat("pk_is_in2", "#3c8cc8", 1.0)), "pk_is_in2")
    # ---------------- 꼬리 모양 바위 (화면 오른쪽 끝)
    G = P.SB("pk_is_tail")
    tm = stone[1]
    for s in (-1, 1):
        rings = []
        for t, w, q in ((0.0, 1.5, 1.2), (0.25, 1.7, 1.1), (0.55, 2.0, 0.95), (0.8, 1.5, 0.75), (0.95, 0.8, 0.5), (1.0, 0.25, 0.2)):
            c = (CX - 29.0 + s * 5.6 * t ** 1.15, CY + 2.0, 1.0 + 4.6 * min(1.0, t * 1.25) + 1.4 * t * t)
            a = math.atan2(1.0, s * 0.9 * (0.3 + t))
            u = (math.sin(a), -math.cos(a))
            rings.append([(c[0] + u[0] * w * math.cos(2 * math.pi * k / 24), c[1] + q * math.sin(2 * math.pi * k / 24) * s, c[2] + u[1] * w * math.cos(2 * math.pi * k / 24)) for k in range(24)])
        P.loft(G, rings, tm)
    P.loft(G, [P.oval(CX - 29.0, CY + 2.0, z, r, r * 0.75, 28) for r, z in ((3.3, -1.0), (2.8, 0.4), (2.0, 1.8), (1.8, 3.2), (0.9, 4.4))], tm)
    for (x, y, z, r) in ((24.5, -72.0, 0.2, 2.3), (27.0, -74.0, 0.0, 1.6), (-20.5, -70.5, 0.0, 1.9), (-18.4, -69.6, 0.0, 1.2)):
        P.ball(G, (x, y, z), r * 1.25, r, r * 0.95, stone[0], 26, 14)
    G.build()
    # ---------------- 풀숲과 야자수
    B = P.SB("pk_is_green")
    bm = D.leaf_mats("bush")
    for (x, y, s) in ((10.0, 1.0, 1.9), (4.5, -1.5, 1.7), (14.5, 2.5, 1.5), (-3.0, 0.5, 1.6), (-9.5, 0.5, 1.5), (-14.0, 0.0, 1.2), (0.5, 3.0, 1.3), (8.0, 5.5, 1.3)):
        D.bush(B, CX + x, CY + y, rock(CX + x, CY + y) - 0.3, s, bm, rng)
    for (x, y, s) in ((9.6, 14.4, 1.3), (-9.2, 14.2, 1.2), (18.5, 11.5, 1.5), (-17.5, 10.5, 1.3)):
        D.bush(B, CX + x, CY + y, beach(CX + x, CY + y) - 0.2, s, bm, rng)
    B.build()
    for i, (x, y, dx, h) in enumerate(((13.6, 14.5, 3.0, 9.5), (17.0, 13.0, 4.0, 7.6), (-13.0, 14.0, -3.0, 8.4), (6.0, 0.0, -1.6, 8.0), (11.5, -1.5, 2.2, 7.4))):
        wx, wy = CX + x, CY + y
        z = ground(wx, wy) - 0.4
        D.palm("pk_is_palm%d" % i, (wx, wy, z), (wx + dx, wy, z + h), (-dx * 0.5, 0.0, 0.0), 0.5, rng, L=4.8, fronds=9, nuts=i % 2 == 0)
    # ---------------- 멀리 작은 섬 둘
    fm = [M("pk_is_far%d" % i, c, 0.95, spec=0.05) for i, c in enumerate(("#7f9fb8", "#79b27a"))]
    G = P.SB("pk_is_farisle")
    for (x, y, rx, h) in ((92.0, -330.0, 34.0, 20.0), (-118.0, -380.0, 46.0, 17.0)):
        P.ball(G, (x, y, -2.0), rx, rx * 0.6, h, fm[1], 40, 20)
        P.ball(G, (x - rx * 0.55, y + 2.0, -2.0), rx * 0.7, rx * 0.5, h * 0.62, fm[0], 36, 18)
    G.build(shadows=False)
    K.front_fill("#eef6ff", 0.55)

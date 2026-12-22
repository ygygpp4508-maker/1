# -*- coding: utf-8 -*-
"""nw_press: 25편 시계탑 밑 지하 인쇄소 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 인쇄기 소품 자리: 가운데 (0,-5), [-5..5, -7.5..-2.5] 비움, 높이 8 까지 막는 것 없음.
- 앉을 수 있는 낮은 신문 더미: 가운데 (0,2), x -2.4..2.4, y 0.4..3.6, 윗면 z 1.0. 앉기 자리 SEATS nw_press "pile" (0,2), "pile_l" (1.5,2), "pile_r" (-1.5,2).
- 신문 산: 양옆 |x| 6.3..11 (y -9..30, 높이 3~7), 더미 양옆 |x| 3.7..6 (y -0.9..3, 높이 약 2.5), 인쇄기 자리 뒤 y -9.4..-7.75 (높이 3~4.6). 가운데 [-4.4..4.4, 4..24] 비움.
- 벽돌 둥근 천장: 옆벽 x ±11.5, 꼭대기 z 12.2. 천장 구멍 가운데 (0,2) 반지름 약 2.6, 그 위로 하늘.
- 뒤 벽 y=-10, 앞 벽 y=26 (카메라가 밖이면 숨음).
룩: nw_press_dark / nw_press_dawn. 빛줄기는 조명만 (밝은 판 없음).
"""
import math
import random

import nw_kitb as K
import sets as S

HW, SPR, RISE, YB, YF, YE = 11.5, 4.2, 8.0, -10.0, 26.0, 45.0
HX, HY, HR = 0.0, 2.0, 2.6


def section(n=56):
    """천장 단면 점 (x, z, 펼친 길이): +x 바닥 -> 꼭대기 -> -x 바닥."""
    pts = [(HW, -0.3), (HW, SPR / 2), (HW, SPR)]
    pts += [(HW * math.cos(math.pi * k / n), SPR + RISE * math.sin(math.pi * k / n)) for k in range(1, n)]
    pts += [(-HW, SPR), (-HW, SPR / 2), (-HW, -0.3)]
    out, s = [], 0.0
    for i, p in enumerate(pts):
        if i:
            s += math.hypot(p[0] - pts[i - 1][0], p[1] - pts[i - 1][1])
        out.append((p[0], p[1], s))
    return out


def vault_z(x):
    return SPR + RISE * math.sqrt(max(0.0, 1 - (x / HW) ** 2))


def vault(m):
    sec = section()
    ys = K.K.steps((YB - 0.1, -1.6, 1.2), (-1.6, 5.6, 0.4), (5.6, YE, 1.5))
    P = [[(x, y, z) for x, z, _ in sec] for y in ys]
    U = [[(y, s) for _, _, s in sec] for y in ys]

    def skip(j, i):
        x, y = (sec[i][0] + sec[i + 1][0]) / 2, (ys[j] + ys[j + 1]) / 2
        return sec[i][1] > SPR + 2 and math.hypot(x - HX, y - HY) < HR + 0.42
    K.uv_grid("nw_ps_vault", P, U, m, skip)


def rib(y, m, w=1.1, t=0.55):
    """굵은 벽돌 아치 띠."""
    sec = [(x, z) for x, z, _ in section(40)]
    k = lambda x, z: (x * (HW - t) / HW, SPR + (z - SPR) * (RISE - t) / RISE if z > SPR else z)          # noqa: E731
    P, U, s = [[], [], [], []], [[], [], [], []], 0.0
    for i, (x, z) in enumerate(sec):
        if i:
            s += math.hypot(x - sec[i - 1][0], z - sec[i - 1][1])
        a, b = k(x, z)
        for r, (px, py, pz, u) in enumerate(((x * 1.01, y - w / 2, z, 0.0), (a, y - w / 2, b, t), (a, y + w / 2, b, t + w), (x * 1.01, y + w / 2, z, 2 * t + w))):
            P[r].append((px, py, pz))
            U[r].append((s, u + 0.05))
    ob = K.uv_grid("nw_ps_rib", P, U, m, smooth_=True)
    ob.modifiers.new("es", "EDGE_SPLIT").split_angle = math.radians(40)


def hole(m, rng):
    """천장 구멍: 들쭉날쭉한 두꺼운 테 + 짧은 통로, 그 위는 하늘."""
    n = 40
    jag = [HR + 0.32 * math.sin(3 * a + 0.6) * 0.6 + 0.2 * math.sin(7 * a) for a in (2 * math.pi * k / n for k in range(n))]
    def ring(f, dz, top=None):                                                      # noqa: E306
        out = []
        for k in range(n):
            a = 2 * math.pi * k / n
            r = f(jag[k])
            x = HX + r * math.cos(a)
            out.append((x, HY + r * math.sin(a), vault_z(x) + dz if top is None else top))
        return out
    G = K.SB("nw_ps_hole")
    K.loft(G, [ring(lambda r: 3.75, 0.1), ring(lambda r: 3.62, -0.2), ring(lambda r: r + 0.35, -0.42), ring(lambda r: r, -0.2),
               ring(lambda r: r + 0.05, 0.8), ring(lambda r: r + 0.2, 0, 13.7)], m, False, False)
    G.build(shadows=False)
    B = K.Batch("nw_ps_hbr")                                                         # 가장자리에 매달린 벽돌
    bm = (K.M("nw_ps_bk0", "#b0705c", 0.92, spec=0.1), K.M("nw_ps_bk1", "#9c5f50", 0.92, spec=0.1))
    for k in range(9):
        a = 2 * math.pi * (k + rng.uniform(-0.2, 0.2)) / 9
        r = HR + 0.72
        x = HX + r * math.cos(a)
        B.box((x, HY + r * math.sin(a), vault_z(x) - 0.25), (1.05, 0.62, 0.5), bm[k % 2], math.degrees(a) + rng.uniform(-25, 25))
    K.bev(B.build(), 0.06)


def heap(B, side, rng):
    """양옆 신문 산: 칸마다 묶음을 쌓음 (칸 사이 틈이 있어 서로 뚫지 않음). 가운데로 올수록 낮아짐."""
    i = 0

    def column(x, y, top):
        nonlocal i
        z = 0.0
        while z < top:
            h = rng.uniform(0.52, 0.72)
            last = z + h >= top
            K.bundle(B, side * (x + rng.uniform(-0.08, 0.08)), y + rng.uniform(-0.06, 0.06), z, 2.15, 1.62, h, i, rng.uniform(-6, 6),
                     strap=None if last else ("#b5794a", "#8a5a48", "#6f7f8c")[i % 3], marks=last)
            z += h
            i += 1
    for r, y in enumerate([-8.6 + 2.15 * k for k in range(19)]):
        near = -1.0 < y < 4.0                                                          # 낮은 더미 양옆은 안쪽까지
        for c, x in enumerate((9.95, 7.4, 4.85)):
            if c < 2 or near:
                column(x, y, (6.0, 4.6 if near else 3.3, 2.5)[c] + (1.0, 0.7, 0.35)[c] * math.sin(r * 1.7 + side + c) + rng.uniform(-0.4, 0.4))
    for x, top in ((1.25, 3.0 + 0.4 * side), (3.65, 4.4)):                      # 인쇄기 자리 뒤 (y -8.6)
        column(x, -8.6, top)


def build(rng, lk):
    rng = random.Random(2505)
    dawn = lk.get("press") == "dawn"
    cols = ("#b87a64", "#a96c58", "#c48a70")
    brick = K.uv_brick("nw_ps_brick", cols, "#80564c", 2.0, 0.95, 0.12)
    ribm = K.uv_brick("nw_ps_ribm", ("#9c6050", "#905646", "#a86c5a"), "#6e463e", 1.0, 1.15, 0.12)
    F = K.Batch("nw_ps_floor")
    F.box((0.0, (YE + YB - 0.6) / 2, -0.5), (2 * HW + 1.0, YE - YB + 0.6, 1.0), K.tile_mat("nw_ps_floor", "#94868c", "#887a82", "#6c6068", 3.2, "xy", 0.14, (1.6, 0.0), 0.8))
    F.build()
    vault(brick)
    for y in (-8.9, 7.6, 16.4, 25.2, 34.0, 42.8):
        rib(y, ribm)
    hole(K.M("nw_ps_rim", "#8c5a4e", 0.95, spec=0.05), rng)
    # ---------------- 뒤 벽 / 앞 벽
    for yy, nm, n in ((YB, "back", 1.0), (YF, "front", -1.0)):
        with K.cut((0.0, yy + n * 0.3, 0.0), (0.0, n, 0.0)):
            P = [[(x, yy, z) for x in (-HW - 0.3, HW + 0.3)] for z in (-0.3, SPR + RISE + 0.4)]
            K.uv_grid("nw_ps_" + nm, P, [[(p[0], p[2]) for p in r] for r in P], brick, smooth_=False)
            # 막힌 아치문 (굵은 테 + 나무 문)
            G = K.SB("nw_ps_arch")
            for (ra, rb, d, m) in ((2.75, 3.5, 0.5, K.M("nw_ps_arc", "#8e5648", 0.92, spec=0.1)),):
                out = [(rb, -0.2), (rb, 4.6)] + [(rb * math.cos(math.pi * k / 24), 4.6 + rb * math.sin(math.pi * k / 24)) for k in range(1, 24)] + [(-rb, 4.6), (-rb, -0.2)]
                inn = [(ra, -0.2), (ra, 4.6)] + [(ra * math.cos(math.pi * k / 24), 4.6 + ra * math.sin(math.pi * k / 24)) for k in range(1, 24)] + [(-ra, 4.6), (-ra, -0.2)]
                vs, fs = G.parts.setdefault(m, ([], []))
                L = len(out)
                for (pts, y) in ((out, yy - n * 0.1), (out, yy + n * d), (inn, yy + n * d), (inn, yy - n * 0.1)):
                    vs += [(x, y, z) for x, z in pts]
                fs += [(r * L + i, r * L + i + 1, (r + 1) * L + i + 1, (r + 1) * L + i) for r in range(3) for i in range(L - 1)]
                dr = K.M("nw_ps_door", "#7a5438", 0.75)
                dv, df = G.parts.setdefault(dr, ([], []))
                dv += [(x * 1.02, yy + n * 0.2, z) for x, z in inn]
                df.append(tuple(range(L)))
            K.smooth(G.build())
            for z in (1.7, 5.0):
                K.rbox("nw_ps_dh", (0.0, yy + n * 0.24, z), (5.0, 0.24, 0.42), K.M("nw_iron", "#46424e", 0.5, spec=0.4), bevel=0.06)
    # ---------------- 신문 산
    B = K.Batch("nw_ps_heap")
    for s in (-1, 1):
        heap(B, s, rng)
    # 가운데 낮은 더미: 윗면이 모두 z 1.0
    for k, (x, y, yaw) in enumerate(((-1.25, 1.2, 0.0), (1.25, 1.2, 0.0), (-1.25, 2.95, 0.0), (1.25, 2.95, 0.0))):
        K.bundle(B, x, y, 0.0, 2.3, 1.6, 0.5, k + 1, yaw)
        K.bundle(B, x * 0.97, y, 0.5, 2.24, 1.56, 0.5, k, yaw, strap="#b5794a" if k in (0, 3) else None)
    for (x, y, yaw, i) in ((3.3, 4.75, 24.0, 0), (-3.4, 5.1, -18.0, 3)):
        K.bundle(B, x, y, 0.0, 1.7, 1.25, 0.12, i, yaw, strap=None, marks=True)
    K.bev(B.build(), 0.035)
    # ---------------- 벽등
    G = K.SB("nw_ps_lamp")
    iron = K.M("nw_iron", "#46424e", 0.5, spec=0.4)
    for y in (-4.2, 12.0, 20.8, 29.6):
        for s in (-1, 1):
            K.capsule(G, (s * (HW + 0.1), y, 7.0), (s * (HW - 1.7), y, 7.5), 0.11, iron, 14)
            K.cyl(G, (s * (HW - 1.7), y, 7.6), (0, 0, -1), 0.2, 0.55, iron, sides=28, r1=0.62)
            K.ball(G, (s * (HW - 1.7), y, 6.92), 0.36, 0.36, 0.36, K.glow("#ffd48c", 2.2), 22, 13)
    K.smooth(G.build(shadows=False))
    for y in (-4.2, 12.0):
        for s in (-1, 1):
            K.light((s * (HW - 2.2), y, 6.5), "#ffb868", 170.0 if not dawn else 120.0, 0.5)
    # ---------------- 빛: 구멍에서 내려오는 빛
    K.spot((HX, HY, 20.0), "#cfe0ff" if not dawn else "#ffe2ac", 16000.0 if not dawn else 26000.0, 30.0, 0.3, 0.9)
    K.light((HX, HY, 14.5), "#bcd0ff" if not dawn else "#ffdca0", 240.0 if not dawn else 420.0, 1.0)
    K.area((0.0, 9.0, 10.5), "#c4cce8" if not dawn else "#ffe6c8", 620.0 if not dawn else 820.0, size=9.0)
    K.area((0.0, -5.0, 10.6), "#a8b4dc" if not dawn else "#ffdcb8", 360.0 if not dawn else 520.0, size=8.0)
    for y in (22.0, 34.0):
        K.area((0.0, y, 10.5), "#a8b0d0" if not dawn else "#f4d8c0", 460.0, size=9.0)
    K.front_fill("#dfe4fa" if not dawn else "#fff0de", 0.62 if not dawn else 0.9)

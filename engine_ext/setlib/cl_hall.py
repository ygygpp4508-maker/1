"""cl_hall: 22편 헌터 협회 로비 (engine_ext 2026-12, 전부 직접 모델링, 오리지널 문양, 글씨 없음).

배치 (x 오른쪽 +, y 카메라 쪽 +, 바닥 z=0, 캐릭터 키 약 5)
- 바닥 [-16..16, -18..14] 큰 돌판 (4 간격, 무늬는 재질 안), 벽 안쪽 면 x=±16, y=-18 (큰 창 3개), y=14 (큰 문). 천장 18.
- 둥근 단: 중심 (0,-10), 아랫단 반지름 6 높이 0.4, 윗단 반지름 4.8 윗면 z 0.8. 각성석(소품)은 (0,-10,0.8) 에 놓음.
- 파란 깔개 길 x -2.4..2.4, y -4..14 (바닥 재질 안의 색, 높이 0).
- 굵은 기둥 4개 (±11,-12) (±11,3) 반지름 1.1. 긴 깃발 4개: 뒤 벽 창 사이 x=±5.6, 옆 벽 y=-4.5.
- 안내대 오른쪽 (13,-4.. 막힘 x>11.6, y 6..11), 긴 의자 왼쪽 (-13.6, 8.5).
룩: cl_hall_day. 카메라가 벽 밖이면 그 벽(과 거기 붙은 것)이 숨는다.
"""
import math
import random

import cl_kit as C
import sets as S

X, Y0, Y1, CEIL = 16.0, -18.0, 14.0, 18.0


def banner(B, x, y, z, w, h, axis, n, cloth, gold, dark):
    """긴 깃발: 두꺼운 천 (아래 뾰족) + 금 막대 + 단순 문양(마름모 문 + 꺾쇠). 문양은 천에서 0.06 나온 두꺼운 조각."""
    def pt(u, zz, out):
        return (x + u, y + n * out, zz) if axis == "x" else (x + n * out, y + u, zz)

    def slab(poly, o0, o1, m):
        vs, fs = B.parts.setdefault(m, ([], []))
        o, k = len(vs), len(poly)
        vs.extend([pt(u, zz, o0) for u, zz in poly] + [pt(u, zz, o1) for u, zz in poly])
        fs += [tuple(range(o, o + k)), tuple(reversed(range(o + k, o + 2 * k)))]
        fs += [(o + i, o + k + i, o + k + (i + 1) % k, o + (i + 1) % k) for i in range(k)]
    a = w / 2
    slab([(-a, z), (a, z), (a, z - h + 1.4), (0, z - h), (-a, z - h + 1.4)], 0.3, 0.5, cloth)
    slab([(-a - 0.3, z - 0.1), (a + 0.3, z - 0.1), (a + 0.3, z + 0.3), (-a - 0.3, z + 0.3)], 0.1, 0.7, gold)
    c = z - h * 0.4
    slab([(0, c + 1.25), (0.85, c), (0, c - 1.25), (-0.85, c)], 0.4, 0.58, gold)
    slab([(0, c + 0.6), (0.4, c), (0, c - 0.6), (-0.4, c)], 0.5, 0.66, dark)
    for k in (0, 1):
        q = c - 1.9 - k * 0.95
        slab([(-1.0, q), (0, q - 0.6), (1.0, q), (1.0, q + 0.42), (0, q - 0.18), (-1.0, q + 0.42)], 0.4, 0.58, gold)


def build(rng, lk):
    rng = random.Random(2202)
    wall = C.noise("cl_hl_wall", "#eee8dc", "#e6e0d3", scale=0.35, rough=0.88)
    stone = C.noise("cl_hl_stone", "#cfd3da", "#c4c9d2", scale=0.6, rough=0.6)
    trim = C.M("cl_hl_trim", "#3f5474", 0.6)
    gold = C.M("cl_hl_gold", "#dcb354", 0.35, spec=0.6)
    frame = C.M("cl_hl_frame", "#46587a", 0.5)
    cloth, cdark = C.M("cl_hl_cloth", "#2f6f8f", 0.85, spec=0.15), C.M("cl_hl_cdark", "#1f3a52", 0.8)
    # ---------------- 바닥: 큰 돌판 + 깔개 길 (재질 안)
    t = C.tile_mat("cl_hl_tile", "#d0d2d6", "#bcc2cc", "#98a0ae", tile=4.0, gw=0.18, off=(2.0, 2.0), rough=0.32)
    F = C.Batch("cl_hl_floor")
    F.box((0.0, -11.0, -0.5), (34.0, 14.0, 1.0), t)
    for sd in (-1, 1):
        F.box((sd * 9.7, 5.5, -0.5), (14.6, 19.0, 1.0), t)
        F.box((sd * 2.2, 5.5, -0.5), (0.4, 19.0, 1.0), gold)
    F.box((0.0, 5.5, -0.5), (4.0, 19.0, 1.0), C.M("cl_hl_rug", "#35759a", 0.9, spec=0.1))
    F.build()
    D = C.Batch("cl_hl_dais")
    D.cone((0.0, -10.0, -0.1), 6.0, 6.0, 0.5, stone, sides=96)
    D.cone((0.0, -10.0, 0.2), 4.8, 4.8, 0.6, C.M("cl_hl_top", "#dfe3e8", 0.45), sides=96)
    C.loft(D, [C.oval(0, -10, z, r, r, 96) for r, z in ((4.72, 0.5), (4.94, 0.5), (4.94, 0.72), (4.72, 0.72))], gold, False, False)
    D.build()
    # ---------------- 기둥
    P = C.SB("cl_hl_cols")
    for sd in (-1, 1):
        for y in (-12.0, 3.0):
            C.loft(P, [C.oval(sd * 11.0, y, z, 1.1, 1.1, 40) for z in (0.8, CEIL - 1.0)], stone, False, False)
    P.build()
    P = C.Batch("cl_hl_colbase")
    for sd in (-1, 1):
        for y in (-12.0, 3.0):
            P.cone((sd * 11.0, y, -0.1), 1.6, 1.6, 0.7, trim, sides=40)
            P.cone((sd * 11.0, y, 0.5), 1.42, 1.2, 0.5, gold, sides=40)
            P.cone((sd * 11.0, y, CEIL - 1.7), 1.2, 1.7, 0.9, gold, sides=40)
            P.cone((sd * 11.0, y, CEIL - 0.9), 1.9, 1.9, 1.1, trim, sides=40)
    P.build()
    # ---------------- 뒤 벽: 큰 창 3개 (폭 7.4, z 3..15), 사이 벽에 깃발
    W = C.Batch("cl_hl_wback")
    yw = Y0 - 0.5
    W.box((0.0, yw, 1.4), (34.0, 1.0, 3.2), wall)                   # z -0.2..3 (조각끼리 맞닿기만 함)
    W.box((0.0, yw, 16.65), (34.0, 1.0, 3.3), wall)
    for (a, b) in ((-17.0, -14.6), (-7.2, -4.0), (4.0, 7.2), (14.6, 17.0)):
        W.box(((a + b) / 2, yw, 9.0), (b - a, 1.0, 12.0), wall)
    for (c, w) in ((-10.9, 7.4), (0.0, 8.0), (10.9, 7.4)):
        C.H.window_frame(W, c, Y0 - 0.35, 3.0, w, 12.0, frame, axis="x", t=0.42, depth=0.9)
        W.box((c, Y0 + 0.05, 2.9), (w + 1.2, 0.7, 0.3), stone)
    W.box((0.0, Y0 + 0.1, 0.7), (31.9, 0.3, 1.5), trim)
    for sd in (-1, 1):
        banner(W, sd * 5.6, Y0, 15.6, 2.7, 10.0, "x", 1, cloth, gold, cdark)
    S.cutaway(W.build(), (0.0, Y0 + 0.8, 0.0), (0.0, 1.0, 0.0))
    # ---------------- 옆 벽
    for sd in (-1, 1):
        W = C.Batch("cl_hl_wside")
        W.box((sd * (X + 0.5), -2.0, 9.0), (1.0, 31.9, 18.6), wall)
        W.box((sd * (X - 0.08), -2.0, 0.72), (0.3, 31.4, 1.54), trim)
        W.box((sd * (X - 0.08), -2.0, 13.4), (0.3, 31.4, 0.5), gold)
        for y in (-12.0, 3.0):
            W.box((sd * (X - 0.2), y, 9.0), (0.7, 2.2, 17.9), stone)
        banner(W, sd * X, -4.5, 12.6, 3.0, 9.0, "y", -sd, cloth, gold, cdark)
        if sd > 0:                                           # 안내대 + 뒤 단색 판
            wood = C.noise("cl_hl_wood", "#a87a50", "#9e7048", scale=1.2, rough=0.55)
            W.box((12.6, 8.5, 1.5), (1.6, 5.0, 3.1), wood)
            W.box((12.5, 8.5, 3.14), (2.1, 5.5, 0.26), C.M("cl_hl_top", "#dfe3e8", 0.45))
            W.box((11.76, 8.5, 1.6), (0.16, 4.2, 1.2), cloth)
            W.box((X - 0.1, 8.5, 7.0), (0.36, 5.4, 3.4), frame)
            W.box((X - 0.2, 8.5, 7.0), (0.36, 4.7, 2.7), C.glow("#bfe6f4", 0.9))
        else:                                                # 긴 의자
            for k in range(2):
                y = 6.6 + k * 4.4
                W.box((-13.6, y, 1.2), (1.9, 3.8, 0.5), cloth)
                W.box((-14.65, y, 2.2), (0.5, 3.68, 2.3), cloth)
                for q in (-1, 1):
                    W.box((-13.7, y + q * 1.4, 0.48), (1.5, 0.35, 1.0), trim)
        S.cutaway(W.build(), (sd * (X - 0.8), 0.0, 0.0), (-sd, 0.0, 0.0))
    # ---------------- 앞 벽 (큰 문)
    W = C.Batch("cl_hl_wfront")
    W.box((0.0, Y1 + 0.5, 9.0), (34.0, 1.0, 18.6), wall)
    W.box((0.0, Y1 - 0.08, 0.7), (31.8, 0.3, 1.5), trim)
    for sd in (-1, 1):
        W.box((sd * 1.75, Y1 - 0.2, 4.2), (3.4, 0.5, 8.4), frame)
        W.box((sd * 1.75, Y1 - 0.3, 5.0), (2.0, 0.5, 5.2), C.glow("#d4eefa", 0.9))
        W.box((sd * 3.75, Y1 - 0.3, 4.4), (0.7, 0.9, 9.0), gold)
    W.box((0.0, Y1 - 0.3, 9.1), (8.6, 1.0, 0.8), gold)
    S.cutaway(W.build(), (0.0, Y1 - 0.9, 0.0), (0.0, -1.0, 0.0))
    # ---------------- 천장 + 들보 + 큰 고리 등
    W = C.Batch("cl_hl_ceil")
    W.box((0.0, -2.0, CEIL + 0.5), (34.0, 34.0, 1.0), C.M("cl_hl_ceilm", "#f0ece2", 0.9))
    for y in (-12.0, 3.0):
        W.box((0.0, y, CEIL - 0.45), (31.8, 1.6, 1.3), trim)
    C.loft(W, [C.oval(0, -4.5, z, r, r, 72) for r, z in ((3.0, 13.6), (3.7, 13.6), (3.7, 14.2), (3.0, 14.2), (3.0, 13.6))], C.glow("#fff2d2", 2.4), False, False)
    C.loft(W, [C.oval(0, -4.5, z, r, r, 72) for r, z in ((2.86, 14.1), (3.84, 14.1), (3.84, 14.6), (2.86, 14.6), (2.86, 14.1))], gold, False, False)
    for a in range(3):
        q = a * 2.094
        C.cyl(W, (3.35 * math.cos(q), -4.5 + 3.35 * math.sin(q), 14.5), (0, 0, 1), 0.12, 3.6, gold, sides=10)
    S.cutaway(W.build(), (0.0, 0.0, CEIL - 1.2), (0.0, 0.0, -1.0))
    # ---------------- 창 밖 도시 (먼 단순 블록)
    O = C.Batch("cl_hl_city")
    for k in range(11):
        x = -45.0 + k * 9.0
        O.box((x, -62.0 - 3.0 * (k % 3), -2.0), (7.6, 8.0, 20.0 + 7.0 * ((k * 5) % 4)), C.M("cl_hl_far%d" % (k % 3), ("#a8c4dc", "#b8d0e2", "#9cb8d2")[k % 3], 0.95, spec=0.0))
    O.build(shadows=False)
    # ---------------- 빛
    C.area((0.0, -4.5, 13.2), "#fff2dc", 750.0, size=16.0)
    C.area((0.0, 12.6, 8.0), "#fff4e6", 480.0, size=12.0, rot=(math.radians(80), 0.0, math.radians(180)))
    C.light((0.0, -14.0, 9.0), "#d4ecff", 500.0, 3.0)

# -*- coding: utf-8 -*-
"""gp_steps: 26편 학교 앞 돌계단 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 캐릭터 키 약 5)
- 단체 사진 4줄: 1줄 (z 0, y 2) 2줄 (1.3, -0.6) 3줄 (2.6, -3.2) 4줄 (3.9, -5.8). 폭 26 (x -13..13). 줄마다 8자리, 간격 2.9.
  단 앞 가장자리 y 0.7, -1.9, -4.5. 단마다 앞에 낮은 반 칸(높이 0.65, 깊이 0.5)이 있어 보통 계단처럼 보임.
- 4줄 뒤 현관 앞 마당(z 3.9) y -4.5..-12.6. 큰 아치 현관 (0,-12.6). 붉은 벽돌 학교 앞 벽 y=-14 (x -44..15.3), 처마 z 18.
- 벽돌 종탑: 가운데 (20,-22), 밑 9x9, 높이 34. 꼭대기 아치(z 21.9..27.6) 사이로 종 (가운데 z 약 24.6).
- 앞마당 평평 [-16..16, 4..40]. 양옆 잔디와 나무, y 44 에 낮은 담과 교문 기둥 (반대 샷 배경).
룩: gp_steps_day / gp_steps_night / gp_steps_snow.
"""
import math
import random

import gp_kita as K
import sets as S

WY = -14.0
BY = -12.6                                              # 가운데 튀어나온 현관 채


def build(rng, lk):
    rng = random.Random(2601)
    mode = lk.get("steps", "day")
    snow, night = mode == "snow", mode == "night"
    K.begin(snow)
    P, rb = K.P, K.rbox
    br = K.brick()
    stone = K.slab("gp_stone", "#d9d0c4", "#cbc1b4", "#b8ad9f")
    cap = P("gp_cap", "#e8e0d2", 0.8)
    trim = P("gp_trim", "#efe6d6", 0.75)
    base = P("gp_base", "#a89c92", 0.9)
    roof = P("gp_roof", "#56667e", 0.75)
    glass = K.M("gp_glass_" + mode, {"day": "#7fb0d2", "night": "#30508e", "snow": "#8d9aa8"}[mode], 0.28, spec=0.5)
    lit = K.glow("#ffd58a", 2.0) if night else glass
    S.plane("gp_ground", -700, -700, 700, 700, 0.0, K.yard_mat())
    # ---------------- 돌계단
    for k, y in enumerate((0.7, -1.9, -4.5)):
        z = 1.3 * (k + 1)
        rb("gp_tier", (0.0, (y + BY - 1.0) / 2, z - 0.7), (26.0 - 0.02 * k, y - BY + 1.0, 1.4), stone, bevel=0.07)
        rb("gp_half", (0.0, y + 0.2, z - 1.02), (25.9, 0.6, 0.74), stone, bevel=0.07)
    for s in (-1, 1):                                                                     # 옆 담 (계단 따라 층짐) + 화분
        for k, (y0, y1, z) in enumerate(((1.6, -1.6, 2.1), (-1.6, -4.2, 3.4), (-4.2, BY - 0.9, 4.7))):
            rb("gp_cheek", (s * 13.85, (y0 + y1) / 2, z / 2 - 0.1), (1.7, y0 - y1 - 0.02, z), br, bevel=0.05)
            rb("gp_cheekc", (s * 13.85, (y0 + y1) / 2 + 0.05, z + 0.02), (2.1, y0 - y1 + 0.2 - 0.12 * k, 0.4), cap, bevel=0.1)
        G = K.SB("gp_pots")
        K.loft(G, [K.K.oval(s * 13.85, 0.0, 2.2 + z, r, r, 28) for r, z in ((0.55, 0.0), (0.72, 0.15), (0.86, 0.95), (0.95, 1.05), (0.93, 1.2), (0.7, 1.2))], P("gp_pot", "#c9b9a4", 0.7))
        K.shrub(G, s * 13.85, 0.0, 3.2, 0.95, P("gp_ever0", "#5f9a62", 0.9))
        G.build()
    # ---------------- 학교 건물
    B = K.Batch("gp_school")
    x0, x1 = -44.0, 15.3
    B.box(((x0 + x1) / 2, WY - 11.0, 8.9), (x1 - x0, 22.0, 18.2), br)
    B.box(((x0 + x1) / 2, WY - 11.0, 1.9), (x1 - x0 + 0.5, 22.5, 4.0), base)                 # 아랫단
    B.box(((x0 + x1) / 2, WY - 11.0, 11.35), (x1 - x0 + 0.44, 22.44, 0.55), trim)             # 층 사이 띠
    B.box(((x0 + x1) / 2, WY - 11.0, 18.1), (x1 - x0 + 1.5, 23.5, 0.8), trim)                 # 처마
    ex0, ex1, ey0, ey1 = x0 - 1.1, x1 + 0.05, WY + 1.1, WY - 23.1
    vs, fs = B.parts.setdefault(roof, ([], []))                                            # 지붕 (우진각)
    o = len(vs)
    vs += [(ex0, ey0, 18.45), (ex1, ey0, 18.45), (ex1, ey1, 18.45), (ex0, ey1, 18.45), (ex0 + 9, WY - 11.0, 23.5), (ex1 - 7, WY - 11.0, 23.5)]
    fs += [tuple(o + i for i in f) for f in ((0, 1, 5, 4), (1, 2, 5), (2, 3, 4, 5), (3, 0, 4), (3, 2, 1, 0))]
    xs = [-40.0 + 5.4 * k for k in range(6)] + [9.0 + 0.4]
    for i, x in enumerate(xs):
        for j, (z, h) in enumerate(((5.6, 4.6), (12.5, 4.4))):
            on = night and (i, j) in ((1, 1), (3, 0))
            K.window(B, x, WY, z, 2.7, h, lit if on else glass, trim)
    # ---------------- 가운데 현관 채: 벽 + 박공 + 아치 현관
    sh = K.Shape()
    sh.prism([(-7.0, -0.2), (7.0, -0.2), (7.0, 19.4), (0.0, 25.2), (-7.0, 19.4)], -9.0, 0.0, br, bevel=0.0)
    K.place(sh, "gp_bay", (0.0, BY, 0.0))
    for s in (-1, 1):                                                                       # 박공 덮개 (기울어진 두 판)
        sh = K.Shape()
        L = lambda u, d: (s * (7.9 - 7.9 * u), 18.95 + 6.55 * u + d)                          # noqa: E731
        pts = [L(0, 0), L(1, 0), L(1, 0.75), L(0, 0.75)]
        sh.prism(pts if s < 0 else pts[::-1], -9.4, 0.7, trim if not snow else trim, bevel=0.06)
        K.place(sh, "gp_gable", (0.0, BY, 0.0))
    B.box((0.0, BY - 4.0, 12.6), (14.4, 8.5, 0.6), trim)
    for x in (-4.3, 0.0, 4.3):
        K.window(B, x, BY, 13.9, 2.3, 3.9, lit if night and x == 0 else glass, trim)
    sh = K.Shape()                                                                         # 둥근 창
    circ = lambda r: [(r * math.cos(2 * math.pi * k / 32), 21.4 + r * math.sin(2 * math.pi * k / 32)) for k in range(32)]   # noqa: E731
    sh.ring(circ(1.55), circ(1.1), -0.2, 0.42, trim, bevel=0.06)
    sh.prism(circ(1.2), -0.2, 0.16, glass, bevel=0.0)
    K.place(sh, "gp_rose", (0.0, BY, 0.0))
    sh = K.Shape()
    up = lambda pts, dz: [(x, z + dz) for x, z in pts]                                      # noqa: E731
    o_, i_ = K.outline(8.2, 0.0, 8.4, True), K.outline(6.4, 0.0, 7.5, True)
    sh.ring(up(o_, 3.85), up(i_, 3.85), -0.3, 0.9, trim, bevel=0.1)
    sh.prism(up(K.outline(6.6, 0.0, 7.6, True), 3.85), -0.3, 0.14, P("gp_dback", "#4c3a34", 0.8), bevel=0.0)
    wd = P("gp_door", "#8a5236", 0.55)
    for s in (-1, 1):
        rect = [(s * 1.55 - 1.42, 3.95), (s * 1.55 + 1.42, 3.95), (s * 1.55 + 1.42, 8.2), (s * 1.55 - 1.42, 8.2)]
        sh.prism(rect, -0.1, 0.34, wd, bevel=0.06)
        g = [(s * 1.55 - 0.95, 5.7), (s * 1.55 + 0.95, 5.7), (s * 1.55 + 0.95, 7.7), (s * 1.55 - 0.95, 7.7)]
        sh.prism(g, 0.0, 0.42, lit if night else glass, bevel=0.03)
        sh.prism([(x, z) for x, z in ((s * 1.55 - 0.95, 4.35), (s * 1.55 + 0.95, 4.35), (s * 1.55 + 0.95, 5.3), (s * 1.55 - 0.95, 5.3))], 0.0, 0.42, P("gp_door2", "#76432c", 0.55), bevel=0.05)
        sh.sphere((s * 0.42, 0.52, 5.95), 0.17, K.M("gp_gold", "#e4b44a", 0.35, spec=0.5))
    fan = [(2.7 * math.cos(math.pi * k / 20), 8.55 + 2.35 * math.sin(math.pi * k / 20)) for k in range(21)]
    sh.prism(fan, -0.1, 0.32, lit if night else glass, bevel=0.0)                            # 문 위 반원 창
    K.place(sh, "gp_entry", (0.0, BY, 0.0))
    for s in (-1, 1):                                                                       # 현관 등
        rb("gp_lampb", (s * 5.4, BY + 0.25, 8.3), (0.5, 0.7, 0.9), P("gp_iron", "#3e4656", 0.5), bevel=0.08)
        rb("gp_lamp", (s * 5.4, BY + 0.75, 8.3), (0.8, 0.8, 1.2), K.glow("#ffdf9e", 3.0) if night else K.M("gp_lampoff", "#fbf3df", 0.4), bevel=0.2)
    B.build()
    # ---------------- 종탑
    tx, ty, w = 20.0, -22.0, 9.0
    B = K.Batch("gp_tower")
    B.box((tx, ty, 10.4), (w, w, 21.2), br)
    B.box((tx, ty, 1.9), (w + 0.56, w + 0.56, 4.05), base)
    for z in (11.35, 20.9):
        B.box((tx, ty, z), (w + 0.7, w + 0.7, 0.6 if z < 20 else 0.9), trim)
    B.box((tx, ty, 28.9), (w + 1.3, w + 1.3, 0.9), trim)
    for z, h in ((5.8, 3.6), (13.2, 4.4)):
        K.window(B, tx, ty + w / 2, z, 1.7, h, lit if night and z > 10 else glass, trim, bars=0)
    B.build()
    for k, yaw in enumerate((0, 180, 90, 270)):                                             # 꼭대기 네 벽 (아치 구멍)
        ww = w - 0.2 if k < 2 else w - 2.3
        off = w / 2 - 0.1 if k < 2 else w / 2 - 0.2
        sh = K.Shape()
        out = [(x, z + 21.2) for x, z in K.outline(ww, 0.0, 7.4, False)]
        inn = [(x, z + 21.2) for x, z in K.outline(5.0, 0.5, 6.4, True)]
        sh.ring(out, inn, -1.1, 0.0, br, bevel=0.0)
        if k != 1:
            sh.ring([(x, z + 21.2) for x, z in K.outline(5.9, 0.14, 6.85, True)], [(x, z + 21.2) for x, z in K.outline(4.9, 0.55, 6.35, True)], -0.3, 0.3, trim, bevel=0.06)
        a = math.radians(yaw)
        K.place(sh, "gp_belf", (tx - math.sin(a) * off, ty + math.cos(a) * off, 0.0), yaw)
    B = K.Batch("gp_spire")
    vs, fs = B.parts.setdefault(roof, ([], []))
    r = w / 2 + 0.85
    vs += [(tx - r, ty - r, 29.3), (tx + r, ty - r, 29.3), (tx + r, ty + r, 29.3), (tx - r, ty + r, 29.3), (tx, ty, 34.0)]
    fs += [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (3, 2, 1, 0)]
    B.box((tx, ty, 27.55), (w - 2.0, 0.6, 0.6), P("gp_beam", "#6e4a34", 0.8))
    B.build()
    sh = K.Shape()
    K.bell(sh, K.M("gp_bronze", "#c08f45" if night else "#a87c3e", 0.38, spec=0.6), 1.15)
    K.place(sh, "gp_bell", (tx, ty, 22.95), smooth=True)
    G = K.SB("gp_finial")
    K.ball(G, (tx, ty, 34.1), 0.4, 0.4, 0.4, K.M("gp_gold", "#e4b44a", 0.35, spec=0.5), 18, 10)
    G.build()
    # ---------------- 나무·덤불
    G = K.SB("gp_trees")
    bark = P("gp_bark", "#84674f", 0.9)
    ever = [P("gp_ever%d" % i, c, 0.9) for i, c in enumerate(("#5f9a62", "#528c5a", "#6da86c"))]
    sm = K.M("gp_snowlump", "#f6f8fc", 0.9, spec=0.1) if snow else None
    for x, y, s in ((-21.0, -4.0, 1.25), (-24.0, 12.0, 1.1), (23.5, 6.0, 1.1), (-30.0, 0.0, 1.3), (30.0, -6.0, 1.3), (-22.0, 28.0, 1.1), (22.5, 24.0, 1.15), (34.0, 14.0, 1.2),
                    (-12.0, 51.0, 1.3), (-26.0, 53.0, 1.2), (13.0, 52.0, 1.25), (27.0, 51.0, 1.35)):
        K.bare_tree(G, x, y, s, rng, bark, sm)
    for x, y, s in ((-18.6, -9.5, 1.15), (30.5, -15.0, 1.6), (36.0, -24.0, 1.9), (-36.0, -8.0, 1.4), (40.0, 0.0, 1.5), (-50.0, -16.0, 1.9), (-54.0, 2.0, 1.7), (46.0, -14.0, 1.9),
                    (-19.0, 56.0, 1.5), (4.5, 60.0, 1.7), (-5.0, 63.0, 1.8), (20.0, 58.0, 1.6), (34.0, 57.0, 1.7), (-34.0, 58.0, 1.7), (-44.0, 50.0, 1.6), (43.0, 48.0, 1.6)):
        K.fir(G, x, y, 0.0, s, ever, bark)
    for i in range(7):                                                                      # 건물 앞 화단 덤불
        K.shrub(G, -17.6 - 3.9 * i, WY + 2.0 + 0.3 * (i % 2), 0.0, 1.55, ever[i % 3])
    for x, y in ((16.8, -12.0), (16.9, -8.8), (26.8, -16.0)):
        K.shrub(G, x, y, 0.0, 1.45, ever[1])
    G.build()
    # ---------------- 반대쪽: 낮은 담, 교문, 먼 언덕
    for s in (-1, 1):
        rb("gp_wall", (s * 27.0, 44.0, 1.4), (40.0, 1.0, 3.0), br, bevel=0.05)
        rb("gp_wallc", (s * 27.0, 44.0, 3.05), (40.3, 1.5, 0.45), cap, bevel=0.1)
        rb("gp_gate", (s * 6.4, 44.0, 2.9), (2.0, 2.0, 6.2), br, bevel=0.05)
        rb("gp_gatec", (s * 6.4, 44.0, 6.15), (2.6, 2.6, 0.55), cap, bevel=0.12)
        rb("gp_gatel", (s * 6.4, 44.0, 7.0), (1.2, 1.2, 1.3), K.glow("#ffdf9e", 2.4) if night else K.M("gp_lampoff", "#fbf3df", 0.4), bevel=0.4, seg=5)
    H = K.SB("gp_hills")
    hm = [P("gp_hill%d" % i, c, 0.95, 0.05) for i, c in enumerate(("#8fae86", "#9db892"))]
    for i in range(9):
        K.ball(H, (-200 + i * 50, 190 + 18 * (i % 2), -8), 46, 26, 30 + 7 * (i % 3), hm[i % 2], 36, 18)
    for i in range(5):
        K.ball(H, (-190 + i * 24, -130 - 14 * (i % 2), -8), 34, 24, 26 + 6 * (i % 3), hm[i % 2], 36, 18)
        K.ball(H, (70 + i * 26, -120 - 14 * (i % 2), -8), 34, 24, 24 + 6 * (i % 3), hm[i % 2], 36, 18)
    H.build()
    # ---------------- 하늘·빛
    if night:
        G = K.SB("gp_moon")
        import mu_kita as MU
        mx, mz, mr = 350.0, 540.0, 50.0
        K.ball(G, (mx, -900.0, mz), mr, 6.0, mr, MU.sky_glow("gp_moonm", "#fff2c8", 0.98), 64, 32)
        for dx, dz, q in ((-15, 13, 10), (15, -4, 13), (-5, -20, 7)):
            K.ball(G, (mx + dx, -892.0, mz + dz), q, 1.0, q, MU.sky_glow("gp_moon2", "#f0dcaa", 0.95), 32, 16)
        st, pts = MU.sky_glow("gp_star", "#fff2c4", 1.4), []
        while len(pts) < 44:
            a, e = rng.uniform(0, 2 * math.pi), math.radians(rng.uniform(13, 62))
            p = (900 * math.cos(e) * math.cos(a), 900 * math.cos(e) * math.sin(a), 900 * math.sin(e))
            if math.dist(p, (mx, -900, mz)) < 140 or any(math.dist(p, q) < 130 for q in pts):
                continue
            pts.append(p)
            K.K.C.star(G, p, rng.uniform(6.0, 10.0), st, rot=rng.uniform(-0.3, 0.3))
        G.build(shadows=False)
        K.K.light((tx, ty, 26.4), "#ffc878", 620.0, 0.8)
        for s in (-1, 1):
            K.K.light((s * 5.4, BY + 2.0, 8.3), "#ffcf8a", 130.0, 0.6)
    f = {"night": ("#c6d6ff", 0.85), "snow": ("#fff4e8", 0.35), "day": ("#fff4e4", 0.25)}[mode]
    K.K.front_fill(*f)
    bk = S.sun({"night": 0.5, "snow": 0.5, "day": 0.8}[mode], 26.0, 180.0, "#c8d6ff" if night else "#fff0dc", 20.0, False)   # 반대 샷 채움
    bk.data.specular_factor = 0.0

# -*- coding: utf-8 -*-
"""ud_yard: 30편 나래네 언덕 위 마당 (engine_ext 2026-12, 전부 직접 모델링, 오리지널, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 앞 무대 [-8..8, -3..16] 평평한 z=0 풀밭, 비움. 빨랫줄 소품 자리 y -4 (x -6..6, y -6..-3) 도 비움.
- 나래네 동글 집: 가운데 (5.2,-14.5), 벽 반지름 4.2, 지붕 꼭대기 z 11. 문은 +y 쪽. 오른쪽 뒤 큰 나무 (-10.5,-12).
- 낮은 울타리(높이 1.45): 뒤 y -8.6, 옆 x ±12.6, 앞 y 24 (가운데 4칸은 문으로 열림).
- 뒤와 앞 하늘에 뜬 언덕 섬, 풍차 마을, 아래는 구름 바다.
룩: ud_yard_day(기본) / ud_yard_sun / ud_yard_night.
"""
import math
import random

import ud_kita as K
import sets as S

HX, HY = 5.2, -14.5


def ground(x, y):
    d = math.hypot(max(0.0, abs(x) - 17.0), max(0.0, -21.0 - y, y - 28.0))
    return -34.0 * K.ss(d / 34.0) - 0.012 * d * d


def home(lit):
    P = K.P
    B = K.SB("ud_house")
    wall, base, wd, edge = P("wall", "#f8ecd2"), P("base", "#c8b49c", 0.9), P("wood", "#9c6c48", 0.7), P("eave", "#f4e2bc")
    roof = P("roof", "#3fa39c", 0.75, 0.15)
    K.loft(B, [K.oval(HX, HY, z, r, r, 48) for z, r in ((-0.4, 4.55), (0.45, 4.5), (0.62, 4.32))], base)
    K.loft(B, [K.oval(HX, HY, z, r, r, 48) for z, r in ((0.3, 4.2), (2.5, 4.28), (5.4, 4.05))], wall)
    K.dome_roof(B, HX, HY, 5.3, 5.5, 5.7, roof, edge)
    # 창: 둥근 창 셋
    g = K.glow("#ffd684", 1.15) if lit else P("glass", "#8ccaea", 0.25, 0.45)
    for a, z, r in ((0.85, 3.2, 0.85), (-0.95, 3.2, 0.85), (1.75, 3.2, 0.8), (-1.9, 3.2, 0.8)):
        n = (math.sin(a), math.cos(a), 0.0)
        c = (HX + n[0] * 4.0, HY + n[1] * 4.0, z)
        K.disc(B, c, n, r, 0.42, g)
        K.hoop(B, tuple(c[i] + n[i] * 0.42 for i in range(3)), n, r + 0.08, 0.2, wd)
        t = (math.cos(a), -math.sin(a), 0.0)                                                  # 창 밑 꽃 상자
        for k in (-1, 0, 1):
            q = [c[0] + n[0] * 0.75 + t[0] * 0.55 * k, c[1] + n[1] * 0.75 + t[1] * 0.55 * k, z - r - 0.12]
            K.ball(B, q, 0.36, 0.36, 0.3, P("leafA%d" % (k + 1), K.LEAF[k + 1], 0.95, 0.04), 16, 9)
            K.ball(B, (q[0] + n[0] * 0.2, q[1] + n[1] * 0.2, q[2] + 0.24), 0.2, 0.2, 0.18, P("petal_ffd860", "#ffd860", 0.8), 14, 8)
    # 다락 창 (지붕에서 나온 둥근 창)
    K.cyl(B, (HX - 0.2, HY + 2.9, 7.6), (0, 1, 0.0), 1.15, 2.0, edge, sides=32)
    K.disc(B, (HX - 0.2, HY + 4.8, 7.6), (0, 1, 0), 0.78, 0.28, g)
    K.hoop(B, (HX - 0.2, HY + 4.9, 7.6), (0, 1, 0), 0.98, 0.22, roof)
    # 굴뚝
    K.loft(B, [K.oval(HX + 2.7, HY - 0.6, z, r, r, 22) for z, r in ((7.0, 0.62), (11.2, 0.55))], base)
    K.loft(B, [K.oval(HX + 2.7, HY - 0.6, z, r, r, 22) for z, r in ((11.1, 0.6), (11.15, 0.8), (11.5, 0.8), (11.6, 0.62))], wd)
    B.build()
    # 문: 아치
    sh = K.Shape()
    arch = lambda w, h: [(w, 0.0)] + [(w * math.cos(a), h - w + w * math.sin(a)) for a in (math.pi * i / 16 for i in range(17))] + [(-w, 0.0)]    # noqa: E731
    sh.prism(arch(1.42, 4.35), -0.9, 0.34, P("eave", "#f4e2bc"), 0.1)
    sh.prism(arch(1.12, 4.0), -0.7, 0.5, wd, 0.08)
    sh.sphere((-0.72, 0.56, 1.95), 0.16, P("knob", "#f2c048", 0.35, 0.4))
    ob = S._link(S.bpy.data.objects.new("ud_door", sh.done("ud_door")))
    ob.location = (HX, HY + 4.2, 0.35)
    T = K.SB("ud_steps")
    st = P("step", "#d6c8b4", 0.95)
    K.loft(T, [K.oval(HX, HY + 5.0, z, 2.0 * q, 1.3 * q, 32) for z, q in ((-0.2, 1.0), (0.24, 1.0), (0.34, 0.94))], st)
    for x, y, r in ((4.6, -7.6, 0.72), (5.3, -8.7, 0.66), (0.5, 21.0, 0.8), (-0.4, 22.8, 0.85), (0.3, 24.8, 0.9), (-0.3, 26.8, 0.9)):
        K.loft(T, [K.oval(x, y, z, r * 1.25 * q, r * q, 26) for z, q in ((-0.2, 1.0), (0.07, 1.0), (0.13, 0.9))], st)
    T.build()


def build(rng, lk):
    rng = random.Random(3001)
    mode = lk.get("yard", "day")
    lit = mode != "day"
    P = K.P
    n = K.Nodes("ud_ground", 0.95, 0.05)
    col = n.mix(0.5, n.blotch("#78bc50", "#90cc5e", 0.12), n.blotch("#80c256", "#9cd468", 0.045))
    K.grid_mesh("ud_ground", K.steps((-60, -16, 1.5), (-16, 16, 4.0), (16, 60, 1.5)), K.steps((-64, -20, 1.5), (-20, 28, 4.0), (28, 72, 1.5)), ground, n.done(col))
    home(lit)
    # ---------------- 울타리, 등
    B = K.SB("ud_fence")
    wd = P("fence", "#e8c894", 0.85)
    for pts in ([(-12.6, 24.0), (-12.6, -8.6), (2.4, -8.6)], [(7.6, -8.6), (12.6, -8.6), (12.6, 24.0)], [(-12.6, 24.0), (-2.6, 24.0)], [(2.6, 24.0), (12.6, 24.0)]):
        K.fence(B, pts, wd)
    B.build()
    for x, y, e in ((9.6, -7.4, 420.0), (-8.6, -7.6, 420.0), (3.4, 25.2, 260.0), (-10.8, 9.0, 260.0), (10.8, 8.0, 260.0)):
        K.lamp_post(x, y, 4.4, lit, e if mode == "night" else e * 0.35)
    # ---------------- 나무, 꽃, 풀, 덤불
    tr = [K.Stamp("ud_tree%d" % i, K.puff_tree(7 + i, c, t)) for i, (c, t) in enumerate(((K.LEAF, "A"), (K.SUNNY, "B")))]
    for i, (x, y, s) in enumerate(((-10.6, -13.2, 1.12), (15.4, -11.0, 1.0), (-16.6, -4.0, 0.9), (16.6, 5.0, 0.95), (-16.4, 14.0, 1.0), (16.0, 20.0, 0.9), (-10.0, 30.0, 0.95), (9.0, 31.0, 1.05), (-4.8, -19.6, 0.8))):
        tr[i % 2].place(x, y, ground(x, y) - 0.1, s, rng.uniform(0, 6.28), sway=(0.5, i * 1.3))
    fl = [K.Stamp("ud_fl%d" % i, K.blooms(c, i)) for i, c in enumerate(("#ffd860", "#fffaf0", "#b8a4f0", "#ff9c5a"))]
    sp = [(-11.4, -7.4), (-7.0, -9.8), (-4.4, -9.9), (-1.4, -9.7), (1.0, -9.8), (10.9, -7.2), (11.4, -4.6), (-11.3, -3.4), (-11.2, 1.4), (11.2, 1.0), (11.4, 5.0), (-11.4, 5.4), (-11.2, 12.4), (11.3, 13.0), (11.2, 18.6), (-11.4, 19.0), (-9.6, 22.8), (-5.4, 22.7), (5.4, 22.8), (9.8, 22.6), (-14.2, 3.0), (14.4, -2.0), (-14.0, -9.0), (-7.4, 26.0), (6.6, 26.6), (0.2, -11.0), (-3.6, -12.2)]
    for i, (x, y) in enumerate(sp):
        fl[i % 4].place(x, y, 0.0, rng.uniform(0.95, 1.2), rng.uniform(-0.4, 0.4), sway=(1.6, i * 0.9))
    for q in tr + fl:
        q.close()
    B = K.SB("ud_bush")
    for x, y, s in ((-1.2, -13.0, 1.0), (11.3, -12.6, 1.1), (-13.8, -10.6, 1.2), (14.6, 0.8, 1.0), (-14.8, 8.0, 1.1), (14.4, 12.0, 1.1), (-13.6, 22.0, 1.1), (13.8, 25.6, 1.2), (-7.2, -15.6, 1.1)):
        for dx, dy, q, k in ((0, 0, 1.15, 0), (-1.05, 0.15, 0.82, 1), (1.05, 0.1, 0.88, 2), (0.1, 0.7, 0.72, 1)):
            K.ball(B, (x + dx * s, y + dy * s, ground(x, y) + 0.55 * q * s), q * s, q * s, q * s * 0.9, P("leafA%d" % k, K.LEAF[k], 0.95, 0.04), 24, 13)
    g = [P("grass%d" % i, c) for i, c in enumerate(("#6cba4c", "#7cc656"))]
    k = 0
    while k < 46:
        x, y = rng.uniform(-16, 16), rng.uniform(-19, 27)
        if (abs(x) < 9.4 and -8.0 < y < 20) or math.hypot(x - HX, y - HY) < 6.6 or (abs(x) < 2.6 and y > 0):
            continue
        K.tuft(B, x, y, rng.uniform(0.6, 0.95), rng, g[k % 2])
        k += 1
    B.build()
    # ---------------- 하늘에 뜬 언덕 섬과 풍차 마을
    for a in ((-13.0, -52.0, 7.0, 9.5, 11, 2, 1.05, 1), (17.0, -92.0, 25.0, 13.0, 12, 3, 1.3, 2), (-30.0, -118.0, 30.0, 15.0, 13, 3, 1.5, 2), (-2.0, -150.0, 44.0, 14.0, 14, 2, None, 2), (40.0, -70.0, 8.0, 12.0, 15, 3, 1.2, 2), (-46.0, -66.0, 14.0, 11.0, 16, 2, None, 3), (2.0, -120.0, 9.0, 14.0, 17, 4, 1.4, 1),
              (-16.0, 78.0, 8.0, 11.0, 18, 3, 1.2, 2), (18.0, 98.0, 20.0, 13.0, 19, 3, None, 2), (-4.0, 150.0, 36.0, 17.0, 20, 2, 1.6, 2), (52.0, 60.0, 14.0, 12.0, 21, 2, 1.2, 2), (-54.0, 40.0, 16.0, 12.0, 22, 2, None, 2)):
        K.island(a[0], a[1], a[2], a[3], a[4], lit, a[5], a[6], a[7])
    # ---------------- 구름 바다, 하늘
    top, low = {"day": ("#ffffff", "#cfe2f2"), "sun": ("#ffe6c4", "#f0a2a6"), "night": ("#7c9ad8", "#4260a8")}[mode]
    cm = K.cloud_mat("ud_cl_" + mode, top, low)
    sea = K.grid_mesh("ud_sea", K.steps((-900, 900, 60)), K.steps((-900, 900, 60)), lambda x, y: -34.0, K.sky_glow("ud_sea_" + mode, {"day": "#e4f1f9", "sun": "#ffe496", "night": "#5478c2"}[mode], 1.0))
    sea.visible_shadow = False
    G = K.SB("ud_clouds")
    for i in range(34):
        a = K.TAU * i / 34 + rng.uniform(-0.06, 0.06)
        d = rng.uniform(95, 210)
        K.cloud(G, d * math.sin(a), 4 + d * math.cos(a), -30.0 + rng.uniform(-2, 3), 0.085 * d + rng.uniform(1, 5), cm, rng)
    for x, y, z, s in ((-190, -1000, 660, 62), (240, -1040, 520, 66), (40, -1100, 900, 58), (-260, 1000, 400, 70), (200, 1000, 520, 70), (900, 80, 420, 80), (-900, 40, 400, 80)):
        K.cloud(G, x * 0.62, y * 0.62, z * 0.62, s * 0.62, cm, rng)                             # 별(거리 900)보다 앞
    G.build(shadows=False)
    if mode == "night":
        K.heaven("night", rng, moon=(-120.0, 380.0, 50.0))
        K.lamp((HX - 1.0, HY + 8.5, 4.6), "#ffbe70", 260.0, 1.2)
    K.front_fill(*{"day": ("#fff6e4", 0.34), "sun": ("#ffe2c6", 0.52), "night": ("#e8ecff", 0.62)}[mode])
    b = S.sun(0.8, 24.0, 180.0, {"day": "#eef4ff", "sun": "#ffd4b0", "night": "#a8c0ff"}[mode], 20.0, False)
    b.name, b.data.specular_factor = "ud_back", 0.0

# -*- coding: utf-8 -*-
"""sv_yard: 33편 산골집 마당 (engine_ext 2026-12, 전부 직접 모델링, 오리지널, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 앞 무대 [-8..8, -4..18] 평평한 z=0, 비움.
- 얼음 창고(돌벽, 널지붕): 문 (0,-8) 폭 4.2 높이 5.7, 몸통 x ±4, y -8..-16.
- 통나무 산장: 화면 왼쪽 (10.6,-13.5), 무대 쪽으로 살짝 돌아 앉음. 돌담 높이 1.7: 뒤와 옆 x ±13.5, 앞 y 25 (가운데 열림).
룩: sv_yard_sum(기본, 한여름 아침) / sv_yard_snow(겨울 낮) / sv_yard_snowev(눈 오는 저녁, 창문 불빛).
"""
import math
import random

import sv_kita as K
import sets as S

P = K.P
CX, CY, CW = 10.6, -13.5, 0.36


def ground(x, y):
    d = math.hypot(max(0.0, abs(x) - 17.0), max(0.0, -20.0 - y, y - 29.0))
    return 7.0 * K.ss(d / 60.0) + 0.5 * K.ss(d / 8.0) * math.sin(x * 0.16 + 1.0) * math.sin(y * 0.13)


def ground_mat(winter):
    n = K.Nodes("sv_ground_w" if winter else "sv_ground_s", 0.95, 0.04)
    if winter:
        col, path, amt = n.mix(0.5, n.blotch("#dbe7f8", "#c6d8f0", 0.10), n.blotch("#e0eafa", "#cedef4", 0.035)), "#b4c9e8", 0.6
    else:
        col, path, amt = n.mix(0.5, n.blotch("#74bc50", "#8ccc5e", 0.12), n.blotch("#7cc256", "#98d468", 0.045)), "#dcc494", 0.85
    d = n.math("ABSOLUTE", n.math("SUBTRACT", n.x, n.math("MULTIPLY", n.math("SINE", n.math("MULTIPLY", n.math("ADD", n.y, 8.0), 0.14)), 0.9)))
    d = n.math("ADD", d, n.math("MULTIPLY", n.math("SUBTRACT", K.noise01(n, 0.4), 0.5), 1.1))
    return n.done(n.mix(n.math("MULTIPLY", K.ramp01(n, d, 1.75, 1.3), amt), col, path))


def cap(B, p0, p1, z, d):
    """돌담 위에 소복한 눈."""
    L = math.dist(p0, p1)
    n = max(1, round(L / 4.0))
    yaw = math.atan2(p1[1] - p0[1], p1[0] - p0[0])
    for i in range(n):
        t = (i + 0.5) / n
        K.stone(B, (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t, z + 0.03 * (i % 2)), L / n / 2 + 0.2, d + 0.06, 0.38, K.snow_mat(), 0.55, yaw, 24, 10)


def link(sh, name, x=0.0, y=0.0, yaw=0.0):
    ob = S._link(S.bpy.data.objects.new(name, sh.done(name)))
    ob.location, ob.rotation_euler = (x, y, 0), (0, 0, yaw)
    return ob


def icehouse(rng, winter):
    W, F, R, H, DW, DH = 4.0, -8.0, -16.0, 5.2, 2.1, 5.7
    ms = K.rocks()
    B = K.SB("sv_ihouse")
    for s in (-1, 1):
        a, b = sorted((s * W, s * (DW + 0.45)))
        K.stone_wall(B, (a, F - 0.6), (b, F - 0.6), H + 0.7, 0.5, ms, rng, 1.7, 1.1)
        K.stone_wall(B, (s * W, F - 0.6), (s * W, R), H, 0.5, ms, rng, 2.2, 1.1)
    K.stone_wall(B, (-W, R), (W, R), H, 0.5, ms, rng, 2.2, 1.1)
    wd, end = P("frame", "#80583f", 0.85), P("logend", "#d9b488", 0.85)
    for s in (-1, 1):
        K.log(B, (s * (DW + 0.3), F - 0.45, -0.2), (s * (DW + 0.3), F - 0.45, DH + 0.3), 0.46, wd)
    K.log(B, (-DW - 1.2, F - 0.35, DH + 0.35), (DW + 1.2, F - 0.35, DH + 0.35), 0.5, wd, end)
    K.log(B, (0, R - 1.3, H + 4.2), (0, F + 1.35, H + 4.2), 0.42, wd, end)
    for s in (-1, 1):
        K.log(B, (s * (W + 0.25), R - 1.1, H + 0.22), (s * (W + 0.25), F + 1.15, H + 0.22), 0.36, wd, end)
    B.build()
    sh = K.Shape()
    tri = [(-W - 0.5, H - 0.1), (W + 0.5, H - 0.1), (W + 0.5, H + 0.1), (0, H + 4.1), (-W - 0.5, H + 0.1)]
    for i, (y0, y1) in enumerate(((F - 1.05, F - 0.72), (R - 0.3, R + 0.1))):                      # 박공 널
        sh.prism(tri, y0, y1, P("gabin", "#9a7050", 0.85), 0.0)
        if i == 0:
            for k in range(-4, 5):
                x0, x1 = k * 0.95 - 0.43, k * 0.95 + 0.43
                top = lambda x: H + 0.1 + 4.0 * (1 - abs(x) / (W + 0.5)) - 0.1                       # noqa: E731
                if min(top(x0), top(x1)) > H + 0.5:
                    sh.prism([(x0, H + 0.2), (x1, H + 0.2), (x1, top(x1))] + ([(0, top(0))] if k == 0 else []) + [(x0, top(x0))], y1 - 0.13, y1 + 0.14, P("gab%d" % (k % 2), ("#b48860", "#a67c56")[k % 2], 0.85), 0.05)
    sh.prism([(-W + 0.3, 0), (W - 0.3, 0), (W - 0.3, H), (-W + 0.3, H)], F - 1.6, F - 1.0, P("ihdark", "#5a5064", 0.95, 0.03), 0.0)
    K.plank_door(sh, 2 * DW - 0.2, DH - 0.12, 0.04, F - 0.62)
    sh.prism([(-DW + 0.15, 0.1), (DW - 0.15, 0.1), (DW - 0.15, DH - 0.2), (-DW + 0.15, DH - 0.2)], F - 0.85, F - 0.4, P("doorin", "#6e4430", 0.9), 0.0)
    K.gable_roof(sh, W + 1.5, H - 0.55, 5.1, R - 1.2, F + 1.2, ("#5c8894", "#527c8a"), 5, snow=winter)
    link(sh, "sv_ihroof")
    # 박공에 붙인 얼음 결정 무늬 (여섯 갈래)
    B = K.SB("sv_iceflake")
    c, m = (0.0, F - 0.42, H + 2.05), P("flake", "#a8dcf8", 0.4, 0.4)
    for i in range(3):
        a = math.pi * i / 3 + math.pi / 6
        d = (math.cos(a), 0.0, math.sin(a))
        K.cyl(B, tuple(c[j] - d[j] * 0.95 + (0.03 * i if j == 1 else 0) for j in range(3)), d, 0.12, 1.9, m, sides=14)
        for s in (-1, 1):
            K.ball(B, tuple(c[j] + d[j] * s * 0.95 for j in range(3)), 0.2, 0.2, 0.2, m, 16, 10)
    K.ball(B, c, 0.3, 0.28, 0.3, m, 20, 12)
    B.build()
    if winter:
        B = K.SB("sv_eaveice")
        for x in (-5.2, -4.5, -3.9, -3.0, 2.9, 3.6, 4.4, 5.1):
            K.icicle(B, x, F + 0.95, H - 0.42 + 5.1 * (1 - abs(x) / (W + 1.5)), rng.uniform(0.6, 1.2), 0.17, 0)
        B.build()


def cabin(rng, winter, lit):
    """아담한 통나무 산장 (원점에 만들고 옮김): 반폭 4, 앞뒤 y -3.4..3.4, 포치와 돌 굴뚝."""
    W, D, H = 4.0, 3.4, 5.4
    wd, end = [P("clog%d" % i, c, 0.85) for i, c in enumerate(("#c08a58", "#b27c4c", "#cc9866"))], P("logend", "#e2c094", 0.85)
    dk, ms = P("frame", "#80583f", 0.85), K.rocks()
    B = K.SB("sv_cabin")
    for x0, y0, x1, y1 in ((-W - 0.2, D + 0.1, W + 0.2, D + 0.1), (-W - 0.2, -D - 0.1, W + 0.2, -D - 0.1), (-W - 0.1, -D, -W - 0.1, D), (W + 0.1, -D, W + 0.1, D)):
        K.stone_wall(B, (x0, y0), (x1, y1), 0.95, 0.55, ms, rng, 1.6, 0.95)
    z, i = 1.32, 0
    while z < H + 4.0:
        w = W + 0.75 + 0.06 * (i % 3) if z < H else 5.9 * (1 - (z - H + 0.75) / 5.4) - 0.3
        for y in (-D, D):
            K.log(B, (-w, y, z), (w, y, z), 0.42, wd[i % 3], end if z < H else None)
        if z < H:
            for x in (-W, W):
                K.log(B, (x, -D - 0.75 - 0.06 * (i % 3), z + 0.38), (x, D + 0.75 + 0.06 * (i % 3), z + 0.38), 0.41, wd[(i + 1) % 3], end)
        z, i = z + 0.76, i + 1
    for x in (-4.4, 4.4):                                                                          # 포치 기둥과 보
        K.log(B, (x, D + 2.3, 0.3), (x, D + 2.3, H - 0.2), 0.3, dk)
        K.log(B, (x, -D - 1.2, H - 0.05), (x, D + 2.8, H - 0.05), 0.3, dk, end)
    K.log(B, (-4.9, D + 2.3, H + 0.35), (4.9, D + 2.3, H + 0.35), 0.32, dk, end)
    K.log(B, (0, -D - 1.3, H + 4.25), (0, D + 3.0, H + 4.25), 0.36, dk, end)
    for k in range(6):                                                                              # 굴뚝
        for a in range(2):
            K.stone(B, (-2.35 + 0.72 * (a - 0.5) + 0.1 * (k % 2), -1.0, 7.0 + 0.8 * k), 0.42, 0.72, 0.43, ms[(k + a) % 3], 0.5)
    K.stone(B, (-2.3, -1.0, 11.75), 1.0, 0.95, 0.2, ms[1], 0.4)
    if winter:
        K.stone(B, (-2.3, -1.0, 12.05), 0.92, 0.88, 0.26, K.snow_mat(), 0.55)
    g = K.glow("#ffd078", 1.2) if lit else P("glass", "#8ccaea", 0.25, 0.45)
    K.place(B.build(), CX, CY, CW)
    sh = K.Shape()
    sh.prism([(-W + 0.1, 0.2), (W - 0.1, 0.2), (W - 0.1, H + 0.8), (0, H + 4.45), (-W + 0.1, H + 0.8)], -D + 0.1, D - 0.1, P("ihdark", "#5a5064", 0.95, 0.03), 0.0)
    for k in range(6):                                                                              # 포치 마루
        sh.prism([(-5.0, 0.0), (5.0, 0.0), (5.0, 0.44), (-5.0, 0.44)], D + 0.72 + 0.36 * k, D + 1.05 + 0.36 * k, P("deck%d" % (k % 2), ("#a87850", "#9c6c46")[k % 2], 0.85), 0.04)
    sh.prism([(-1.3, 0.0), (1.3, 0.0), (1.3, 0.2), (-1.3, 0.2)], D + 2.9, D + 3.6, P("deck1", "#9c6c46", 0.85), 0.05)
    box = lambda x, z, a, b: [(x - a, z - b), (x + a, z - b), (x + a, z + b), (x - a, z + b)]         # noqa: E731
    for x, z, a, b in ((2.35, 3.1, 0.85, 0.85), (-2.35, 3.1, 0.85, 0.85), (0.0, 7.0, 0.7, 0.6)):       # 창
        sh.prism(box(x, z, a, b), D - 0.2, D + 0.48, g, 0.0)
        sh.ring(box(x, z, a + 0.24, b + 0.24), box(x, z, a, b), D - 0.2, D + 0.66, P("sash", "#f2e2c4", 0.8), 0.05)
        sh.prism(box(x, z, 0.09, b), D + 0.3, D + 0.58, P("sash", "#f2e2c4", 0.8), 0.02)
        sh.prism(box(x, z, a, 0.09), D + 0.3, D + 0.55, P("sash", "#f2e2c4", 0.8), 0.02)
    sh.prism([(-1.12, 0.44), (1.12, 0.44), (1.12, 4.55), (-1.12, 4.55)], D - 0.2, D + 0.6, dk, 0.08)
    sh.prism([(-0.88, 0.46), (0.88, 0.46), (0.88, 4.3), (-0.88, 4.3)], D - 0.1, D + 0.74, P("cdoor", "#4f9a8c", 0.75), 0.06)
    sh.sphere((-0.6, D + 0.82, 2.4), 0.15, P("brass", "#e0b050", 0.35, 0.45))
    K.gable_roof(sh, W + 1.9, H - 0.75, 5.4, -D - 1.3, D + 2.9, ("#c8685a", "#ba5c50"), 6, snow=winter)
    link(sh, "sv_cabinsh", CX, CY, CW)
    if not winter:                                                                                  # 창가 꽃 상자
        B = K.SB("sv_cbox")
        for x in (-2.35, 2.35):
            K.stone(B, (x, D + 0.95, 1.85), 1.05, 0.3, 0.24, dk, 0.25)
            for k in range(5):
                K.ball(B, (x - 0.8 + 0.4 * k, D + 0.98, 2.2), 0.27, 0.27, 0.24, P("leafA%d" % (k % 3), K.LEAF[k % 3], 0.95, 0.04), 16, 9)
                K.ball(B, (x - 0.8 + 0.4 * k, D + 1.18, 2.36 + 0.06 * (k % 2)), 0.17, 0.17, 0.16, P("petal_" + ("ff7a6a", "ffd860")[k % 2], ("#ff7a6a", "#ffd860")[k % 2], 0.8), 14, 8)
        K.place(B.build(), CX, CY, CW)
    if lit:
        c, s = math.cos(CW), math.sin(CW)
        for x, y, z, e in ((0.0, D + 5.0, 3.4, 420.0), (2.4, D + 1.7, 3.0, 90.0), (-2.4, D + 1.7, 3.0, 90.0)):
            K.lamp((CX + x * c - y * s, CY + x * s + y * c, z), "#ffb866", e, 1.0)


def flakes(rng):
    """먼 뒤쪽에만 내리는 큰 눈송이 (불투명). 48프레임마다 같은 그림이 되도록 네 송이가 한 줄."""
    m = K.sky_glow("sv_flakem", "#e6ecfc", 0.95)
    cols = [(rng.uniform(-9, 9), rng.uniform(-24, -18.5), 0.24) for _ in range(7)] + [(-6.2 - 1.3 * i, -9.4 - i, 0.19) for i in range(4)] + [(rng.uniform(-14, 14), rng.uniform(27, 36), 0.24) for _ in range(9)]
    for i, (x, y, r) in enumerate(cols):
        B = K.SB("sv_snowf%d" % i)
        K.ball(B, (0, 0, 0), r, r, r, m, 16, 10)
        ob = B.build(shadows=False)[0]
        p = rng.random()
        for k in range(4):
            o = ob if k == 0 else S._link(ob.copy())
            o.visible_shadow = False
            K.drive(o, "location", "17.5-18.5*fmod(frame/192+%.4f,1)" % ((p + k) / 4.0 % 1.0 + 1.0), 2)
            K.drive(o, "location", "%.3f+0.35*sin(frame*2*pi/48+%.3f)" % (x, 6.28 * p), 0)
            o.location[1] = y


def build(rng, lk):
    rng = random.Random(3302)
    mode = lk.get("yard", "sum")
    winter, lit = mode != "sum", mode == "snowev"
    K.grid_mesh("sv_ground", K.steps((-110, -16, 3.0), (-16, 16, 4.0), (16, 110, 3.0)), K.steps((-120, -20, 3.0), (-20, 28, 4.0), (28, 128, 3.0)), ground, ground_mat(winter))
    icehouse(rng, winter)
    cabin(rng, winter, lit)
    # ---------------- 돌담
    B, ms = K.SB("sv_wall"), K.rocks()
    wl = [((-5.2, -10.6), (-13.5, -10.6)), ((-13.5, -10.6), (-13.5, 25.0)), ((13.5, -6.0), (13.5, 25.0)), ((13.5, 25.0), (3.2, 25.0)), ((-3.2, 25.0), (-13.5, 25.0))]
    for a, b in wl:
        K.stone_wall(B, a, b, 1.7, 0.5, ms, rng, 1.6, 0.85)
        if winter:
            cap(B, a, b, 1.78, 0.55)
    B.build()
    # ---------------- 등불 기둥
    wd = P("frame", "#80583f", 0.85)
    for x, y, s, e in ((-5.9, -7.6, -1, 300.0), (4.4, 25.6, 1, 220.0)):
        B = K.SB("sv_post")
        K.log(B, (x, y, -0.3), (x, y, 5.3), 0.24, wd, P("logend", "#d9b488", 0.85))
        K.log(B, (x - 0.35 * s, y, 4.95), (x + 1.55 * s, y, 4.95), 0.16, wd, P("logend", "#d9b488", 0.85))
        if winter:
            K.ball(B, (x, y, 5.42), 0.36, 0.36, 0.24, K.snow_mat(), 22, 12)
        B.build()
        K.hang_lantern(x + 1.1 * s, y, 3.95, 4.9, e if lit else 0.0, r=0.42, lit=lit)
    # ---------------- 나무
    fr = [K.Stamp("sv_fir%d" % i, K.fir(20 + i, winter)) for i in range(2)]
    for i, (x, y, s) in enumerate(((-9.6, -16.5, 1.0), (-14.6, -14.0, 1.25), (4.4, -22.5, 1.2), (-5.2, -23.0, 1.1), (19.5, -17.0, 1.3), (17.6, -3.0, 1.0), (-17.4, -4.0, 1.1), (-18.0, 10.0, 1.15), (18.2, 12.0, 1.1), (-9.4, 30.5, 1.1), (10.4, 31.5, 1.2), (-16.5, 24.5, 1.0), (17.0, 24.0, 1.1), (-6.0, 40.0, 1.2), (-11.0, 47.0, 1.3), (12.0, -27.0, 1.3), (-13.0, -28.0, 1.4), (7.4, 43.0, 1.25))):
        fr[i % 2].place(x, y, ground(x, y) - 0.1, s, rng.uniform(0, 6.28), sway=(0.35, i * 1.3))
    for q in fr:
        q.close()
    if not winter:
        tr = K.Stamp("sv_tree", K.puff_tree(7, K.SUNNY, "B"))
        for i, (x, y, s) in enumerate(((-17.0, 3.0, 0.9), (17.4, 4.6, 0.95), (-6.6, 33.0, 0.9), (22.0, -9.0, 1.0))):
            tr.place(x, y, ground(x, y) - 0.1, s, i * 1.7, sway=(0.5, i * 1.3))
        tr.close()
        sf = [K.Stamp("sv_sun%d" % i, K.sunflower(40 + i, h)) for i, h in enumerate((4.3, 3.6, 5.0))]
        k = 0
        for x, y, yaw in [(-6.9, -8.9, 0.1), (-8.3, -8.3, -0.1), (-9.7, -9.0, 0.1), (-11.2, -8.2, -0.2), (-7.7, -9.6, 0), (-10.5, -9.6, 0), (-12.3, -6.4, -0.6), (-12.2, -4.2, -0.7), (-12.4, -1.8, -0.8), (5.2, -7.9, 0.2), (12.0, 0.6, 0.8), (12.2, 2.8, 0.9), (12.1, 5.0, 0.9),
                          (-12.2, 9.0, -1.4), (-12.3, 11.4, -1.5), (-12.0, 13.6, -1.6), (-11.4, 23.4, 3.3), (-9.8, 23.8, 3.1), (-8.0, 23.3, 3.2), (-6.4, 23.8, 3.0), (6.6, 23.7, 3.1), (8.2, 23.2, 3.2), (9.8, 23.8, 3.0), (11.4, 23.3, 3.1)]:
            sf[k % 3].place(x, y, 0.0, rng.uniform(0.94, 1.08), yaw, sway=(1.4, k * 0.9))
            k += 1
        fl = [K.Stamp("sv_fl%d" % i, K.blooms(c, i)) for i, c in enumerate(("#ffd860", "#fffaf0", "#b8a4f0", "#ff9c5a"))]
        for i, (x, y) in enumerate(((-5.4, -6.6), (-7.2, -7.1), (-9.4, -7.0), (4.9, -6.4), (-11.0, -6.2), (-11.6, 2.0), (-11.4, 5.6), (11.4, -2.2), (11.0, 8.6), (11.6, 11.8), (11.2, 16.2), (-11.3, 17.4), (-11.4, 20.4), (-4.6, 23.6), (5.0, 23.0), (12.0, 20.0))):
            fl[i % 4].place(x, y, 0.0, rng.uniform(0.95, 1.2), rng.uniform(-0.4, 0.4), sway=(1.6, i * 0.9))
        for q in sf + fl:
            q.close()
        B, g, k = K.SB("sv_grass"), [P("grass%d" % i, c) for i, c in enumerate(("#6cba4c", "#7cc656"))], 0
        while k < 44:
            x, y = rng.uniform(-20, 20), rng.uniform(-22, 32)
            if (abs(x) < 9.6 and -7.0 < y < 20.5) or (abs(x) < 6.2 and -18 < y < 0) or math.hypot(x - CX, y - CY) < 8.2 or (abs(x) < 2.8 and y > 0):
                continue
            K.tuft(B, x, y, rng.uniform(0.6, 0.95), rng, g[k % 2])
            k += 1
        B.build()
    else:
        B = K.SB("sv_drifts")
        for x, y, a, b, h in ((-6.6, -9.2, 1.7, 1.1, 0.8), (-9.8, -9.2, 2.2, 1.2, 1.0), (-12.2, -6.6, 1.2, 2.2, 0.8), (5.0, -7.6, 1.1, 0.9, 0.55), (-12.3, 4.0, 1.1, 2.6, 0.8), (12.3, 3.0, 1.1, 2.6, 0.8), (12.2, 14.0, 1.2, 2.8, 0.9), (-12.2, 15.0, 1.2, 2.8, 0.8), (-8.6, 23.6, 2.8, 1.1, 0.9), (9.0, 23.6, 2.6, 1.1, 0.8), (-7.6, -17.5, 2.6, 2.0, 1.1), (16.8, 7.0, 2.2, 3.0, 1.2), (-17.0, 17.0, 2.4, 3.0, 1.2)):
            K.drift(B, x, y, 0, a, b, h)
        B.build()
    # ---------------- 산
    cs = {"sum": ("#6cb862", "#74b684", "#8cc0b8", "#a8cedc"), "snow": ("#c2d6f0", "#b2cae8", "#a8c4e6", "#bcd4ee"), "snowev": ("#98a8d6", "#8898cc", "#8290c6", "#8c98cc")}[mode]
    for b in (1.0, -1.0):
        for i, (y, h, a, s) in enumerate(((-135, 17, 8, 1.3), (-215, 42, 18, 2.9), (-310, 78, 30, 4.4), (-430, 118, 44, 0.7))):
            K.ridge("sv_ridge%d%d" % (i, b > 0), y * b, h, a, s + (0.0 if b > 0 else 2.2), P("ridge%s%d" % (mode, i), cs[i], 0.95, 0.03), depth=90.0, back=1.0)
    # ---------------- 하늘
    top, low = {"sum": ("#ffffff", "#cfe2f2"), "snow": ("#f4f8fe", "#c4d6ee"), "snowev": ("#8c94c8", "#6874b0")}[mode]
    cm, G = K.cloud_mat("sv_cl_" + mode, top, low), K.SB("sv_clouds")
    for x, y, z, s in ((-190, -1000, 470, 62), (170, -1040, 420, 58), (30, -1100, 640, 54), (-240, 1000, 400, 66), (200, 1000, 480, 66), (900, 80, 420, 80), (-900, 40, 400, 80)):
        K.cloud(G, x * 0.62, y * 0.62, z * 0.62, s * 0.62, cm, rng)
    G.build(shadows=False)
    if lit:
        flakes(rng)
    K.front_fill(*{"sum": ("#fff6e4", 0.36), "snow": ("#fff0e0", 0.30), "snowev": ("#ffe6d4", 0.78)}[mode])
    b = S.sun(0.7, 24.0, 180.0, {"sum": "#eef4ff", "snow": "#c8dcff", "snowev": "#a0b4ff"}[mode], 20.0, False)
    b.name, b.data.specular_factor = "sv_back", 0.0

# -*- coding: utf-8 -*-
"""zr_cliff: 37편 등대가 있는 바닷가 절벽 위 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽)
- 풀밭: x -14..14, y -6..20 은 완전히 평평 z=0. 앞 무대 [-6..6, -4..16] 비어 있음.
- 등대: (-4, -8), 높이 13, 밑 반지름 2.0. 문은 카메라 쪽. 절벽 끝은 가운데와 오른쪽 y 약 -13.
- 바다 z -9. 해안은 화면 왼쪽 뒤로 이어져 먼 성 (29, -172) 에 닿음.
- 오솔길 가운데: path_x(y). (0,16) (0,0) (5.1,-13) (12,-60) (29,-165).
룩: zr_cliff_eve / zr_cliff_fog / zr_cliff_clear / zr_cliff_dark.
"""
import math
import random

import zr_kitb as K

P, SS = K.P, K.ss
SEA = -9.0
PTS = ((40.0, 0.0), (0.0, 0.0), (-6.0, 1.7), (-13.0, 5.1), (-25.0, 7.6), (-60.0, 12.0), (-110.0, 19.5), (-165.0, 29.0), (-400.0, 60.0))


def path_x(y):
    """오솔길 가운데 x (부드럽게 이은 꺾은선)."""
    for (y0, x0), (y1, x1) in zip(PTS, PTS[1:]):
        if y >= y1:
            t = min(1.0, max(0.0, (y0 - y) / (y0 - y1)))
            return x0 + (x1 - x0) * t
    return PTS[-1][1]


def spath(y):
    w = 2.0 if y > -30 else 7.0
    return sum(path_x(y + w * k) for k in (-1.5, -0.75, 0, 0.75, 1.5)) / 5.0


def coast(y):
    """이 x 보다 작으면 바다 (y < -13 에서)."""
    return spath(y) - (4.6 + 0.02 * -y) + 0.9 * math.sin(y * 0.21) + 0.5 * math.sin(y * 0.47 + 1.0)


def ground(x, y):
    e = -13.2 + 0.8 * math.sin(x * 0.45) + 0.4 * math.sin(x * 0.9 + 1.0) - max(0.0, -x - 9.0) * -0.35      # 앞쪽 절벽 끝선
    d1 = y - e                                                                       # 양수면 땅
    d2 = x - coast(min(y, -8.0))
    d = max(d1, d2) if y > -40 else d2
    d = min(d, x + 44.0 + 2.0 * math.sin(y * 0.2))                                      # 화면 오른쪽 멀리도 절벽
    if d < 0:
        z = -13.0 * SS(-d / 2.2)
        return z
    z = 0.0
    z += 7.0 * SS((x - 16.0 - max(0.0, -y) * 0.2) / 40.0) * (0.8 + 0.2 * math.sin(y * 0.07))           # 왼쪽 낮은 언덕
    z += 6.5 * SS((y - 24.0) / 26.0) * (0.75 + 0.25 * math.sin(x * 0.1 + 0.7))                         # 카메라 뒤 언덕
    return z


def meadow():
    n = K.Nodes("zr_meadow", 0.95, 0.05)
    m = n.math
    col = n.blotch("#8cc866", "#7cba5c", 0.07)
    tx = n.nt.nodes.new("ShaderNodeAttribute")                                          # 길까지 거리 (꼭짓점 값)
    tx.attribute_name = "zr_path"
    f = K.ramp01(n, tx.outputs["Fac"], 1.25, 0.95)
    col = n.mix(f, col, n.blotch("#ecd2a0", "#e2c490", 0.2))
    col = n.mix(K.ramp01(n, n.z, -0.35, -1.0), col, n.blotch("#cdb8a8", "#bca498", 0.15))
    del m
    return n.done(col)


def land():
    ob = K.grid_mesh("zr_land", K.steps((-60, -20, 4.0), (-20, -9, 1.0), (-9, 15, 0.5), (15, 40, 1.5), (40, 140, 10), (140, 400, 40)),
                     K.steps((-420, -190, 12), (-190, -60, 3.0), (-60, -20, 1.0), (-20, 6, 0.5), (6, 20, 1.5), (20, 60, 3.0), (60, 260, 20)), ground, meadow())
    at = ob.data.attributes.new("zr_path", "FLOAT", "POINT")
    at.data.foreach_set("value", [abs(v.co.x - spath(v.co.y)) / (1.0 + max(0.0, -v.co.y - 13) * 0.004) for v in ob.data.vertices])
    return ob


def lighthouse(mode):
    x, y, h = -4.0, -8.0, 13.0
    B = K.SB("zr_lh")
    white, coral, brass, roof = P("lh_w", "#fff6e8", 0.8, 0.08), P("lh_c", "#f07a68", 0.8, 0.08), P("brass", "#d8a850", 0.4, 0.45), P("lh_r", "#d85c54", 0.75, 0.12)
    rad = lambda z: 2.0 - 0.62 * z / 9.4                                                 # noqa: E731
    cut = [-0.3, 2.2, 4.0, 5.8, 7.6, 9.4]
    for i in range(5):
        K.loft(B, [K.oval(x, y, z, rad(z), rad(z), 56) for z in (cut[i], (cut[i] + cut[i + 1]) / 2, cut[i + 1])], (white, coral)[i % 2])
    K.loft(B, [K.oval(x, y, z, r, r, 56) for z, r in ((-0.2, 2.2), (0.32, 2.2), (0.42, 2.1), (0.42, 1.8))], P("lh_s", "#cdbcb0", 0.9, 0.06))
    K.loft(B, [K.oval(x, y, z, r, r, 56) for z, r in ((9.25, 1.3), (9.35, 1.95), (9.45, 2.02), (9.68, 2.02), (9.75, 1.95), (9.75, 0.9))], coral)       # 난간 바닥
    K.hoop(B, (x, y, 10.45), (0, 0, 1), 1.88, 0.09, brass, 56, 12)
    for k in range(10):
        a = K.TAU * k / 10
        K.capsule(B, (x + 1.88 * math.cos(a), y + 1.88 * math.sin(a), 9.7), (x + 1.88 * math.cos(a), y + 1.88 * math.sin(a), 10.42), 0.08, brass, 12)
    K.loft(B, [K.oval(x, y, z, r, r, 48) for z, r in ((11.55, 1.1), (11.6, 1.52), (11.75, 1.55), (12.1, 1.2), (12.55, 0.62), (12.72, 0.2), (12.74, 0.02))], roof)
    K.ball(B, (x, y, 12.85), 0.22, 0.22, 0.22, brass, 24, 14)
    lit = mode != "clear"
    K.loft(B, [K.oval(x, y, z, 1.06, 1.06, 48) for z in (9.7, 11.6)], K.sky_glow("zr_lh_lamp%d" % lit, "#ffe2a0" if lit else "#d8f2fa", 1.35 if lit else 0.95))
    for k in range(6):                                                                   # 등실 굵은 기둥
        a = K.TAU * (k + 0.5) / 6
        K.capsule(B, (x + 1.08 * math.cos(a), y + 1.08 * math.sin(a), 9.72), (x + 1.08 * math.cos(a), y + 1.08 * math.sin(a), 11.6), 0.1, coral, 12)
    B.build()
    sh = K.Shape()                                                                       # 문, 문 위 창 둘
    wood = P("door", "#6c8cc4", 0.7, 0.15)
    arch = lambda w, z, r: [(-w, 0.0), (w, 0.0), (w, z)] + [(w * math.cos(math.pi * k / 16), z + r * math.sin(math.pi * k / 16)) for k in range(1, 16)] + [(-w, z)]     # noqa: E731
    sh.prism(arch(0.95, 2.0, 0.95), 1.3, 2.14, P("lh_s", "#cdbcb0", 0.9, 0.06), 0.05)
    sh.prism(arch(0.68, 1.95, 0.68), 1.5, 2.24, wood, 0.04)
    sh.prism(K.disc(-0.4, 1.35, 0.11, None, 20), 2.1, 2.36, brass, 0.03)
    for z in (4.9, 7.4):
        r = rad(z)
        sh.prism(K.disc(0, z, 0.52, None, 32), r - 0.5, r + 0.1, brass, 0.04)
        sh.prism(K.disc(0, z, 0.36, None, 32), r - 0.4, r + 0.17, K.sky_glow("zr_lhw%d" % lit, "#ffd98c" if lit else "#a8dcf4", 1.1 if lit else 0.9), 0.0)
    K.link(sh, "zr_lhd", (x, y, 0.0), math.radians(-14))


def castle(mode):
    """먼 성과 성벽: 크림색 벽, 하늘색 지붕, 산호색 깃발."""
    cx, cy = 29.0, -172.0
    z0 = ground(cx, cy)
    B = K.SB("zr_castle")
    wall, wall2, roof, flag = P("cs_w", "#fff0d6", 0.9, 0.04), P("cs_w2", "#f0dcc0", 0.9, 0.04), P("cs_r", "#6cb4e4", 0.85, 0.06), P("cs_f", "#f07a68", 0.85, 0.05)
    for x, y, r, h, rh in ((0, -8, 3.2, 17, 7.5), (-6.2, -5, 2.3, 11.5, 5.5), (6.4, -5, 2.4, 13.0, 5.8)):
        K.loft(B, [K.oval(cx + x, cy + y, z0 + z, r, r, 32) for z in (-3, h)], wall)
        K.loft(B, [K.oval(cx + x, cy + y, z0 + h + z, q, q, 32) for z, q in ((-0.4, r * 0.9), (-0.3, r * 1.28), (0.1, r * 1.28), (rh * 0.45, r * 0.62), (rh, 0.05))], roof)
        K.capsule(B, (cx + x, cy + y, z0 + h + rh - 0.4), (cx + x, cy + y, z0 + h + rh + 2.6), 0.2, wall2, 10)
        K.stone(B, (cx + x - 1.3, cy + y, z0 + h + rh + 1.9), 1.2, 0.22, 0.65, flag, 0.4)
    B.build(shadows=False)
    sh = K.Shape()
    K.box(sh, -5.5, 5.5, -9, -4, -3, 8.5, wall2, 0.2)
    for x0, x1 in ((-8.6, -2.4), (2.4, 24.0)):                                             # 성벽 (가운데 문)
        K.box(sh, x0, x1, 0, 2.4, -6, 5.6, wall, 0.1)
        k = max(2, round((x1 - x0) / 3.0))
        for i in range(k):
            a = x0 + (x1 - x0) * (i + 0.2) / k
            K.box(sh, a, a + (x1 - x0) / k * 0.6, 0.2, 2.2, 5.4, 7.0, wall, 0.1)
    K.box(sh, -3.4, 3.4, -0.4, 2.9, -3, 8.2, wall2, 0.15)
    sh.prism([(-1.7, -3.0), (1.7, -3.0), (1.7, 3.2)] + [(1.7 * math.cos(math.pi * k / 12), 3.2 + 1.7 * math.sin(math.pi * k / 12)) for k in range(1, 12)] + [(-1.7, 3.2)], 2.0, 3.3, P("cs_d", "#8a6a80", 0.9), 0.0)
    K.link(sh, "zr_cwall", (cx, cy, z0)).visible_shadow = False


def sky_things(mode, rng):
    B = K.SB("zr_sky")
    if mode == "eve":
        K.ball(B, (6, -1500, 62), 92, 4, 92, K.sky_glow("zr_sun_e", "#ffeaa4", 1.25), 72, 36)
        cm = K.cloud_mat("zr_cl_eve", "#ffd0b0", "#ee8e94")
        for x, z, s in ((-150, 250, 32), (170, 300, 36), (20, 400, 34), (-300, 150, 30), (330, 170, 34), (-60, 560, 40)):
            K.cloud(B, x, -1100, z, s, cm, rng)
        for a in range(6):
            t = 0.5 + a * 0.45
            K.cloud(B, 1000 * math.cos(t), 1000 * math.sin(t), 260 + 90 * (a % 3), 42, cm, rng)
    elif mode == "dark":
        cm, lo = K.cloud_mat("zr_cl_dk", "#7c5490", "#4c3468"), K.cloud_mat("zr_cl_dk2", "#a878ac", "#6c4c88")
        for x, z, s, m in ((150, 128, 34, cm), (216, 176, 36, cm), (96, 184, 32, cm), (170, 232, 40, cm), (250, 104, 26, lo), (60, 130, 20, lo), (280, 240, 36, lo)):
            K.cloud(B, x, -1000 - 0.4 * z, z, s, m, rng)
        for x, z, s in ((-190, 250, 30), (-60, 420, 36), (-330, 170, 30)):
            K.cloud(B, x, -1100, z, s, lo, rng)
        for a in range(6):
            t = 0.5 + a * 0.45
            K.cloud(B, 1000 * math.cos(t), 1000 * math.sin(t), 260 + 90 * (a % 3), 42, lo, rng)
    elif mode == "fog":                                                                   # 낮게 깔린 통통한 구름 덩이 (무대 밖)
        ms = [K.cloud_mat("zr_cl_f%d" % i, a, b) for i, (a, b) in enumerate((("#f0f3f6", "#c2cad6"), ("#e2e7ed", "#b6c0cd"), ("#d5dce4", "#aab6c4"), ("#c9d1db", "#a2aebd")))]
        for x, y, z, s in ((11.5, -12, 1.3, 2.4), (-12.5, -12, 0.9, 2.5), (18, -3, 1.4, 2.6), (-16.5, -3, 0.8, 2.6), (17, 14, 1.6, 2.4), (-17, 12, 1.4, 2.6)):
            K.cloud(B, x, y, z, s, ms[0], rng)
        for row, (y, z0, n, s, dz) in enumerate(((-21, 0.0, 1, 3.4, 0), (-38, 2.5, 2, 5.2, 6.5), (-62, 9.0, 3, 7.6, 10.0), (-96, 22.0, 4, 11.5, 14.0))):      # 뒤로 갈수록 회색, 줄마다 앞뒤로 떨어짐
            for lv in range(n):
                for i in range(-4, 5):
                    K.cloud(B, (i + 0.5 * ((lv + row) % 2)) * s * 3.3 + rng.uniform(-0.3, 0.3) * s, y - lv * s * 0.95, z0 + lv * dz + rng.uniform(-0.12, 0.12) * s, s * rng.uniform(0.92, 1.1), ms[row], rng)
        for row, (y, z0, n, s, dz) in enumerate(((34, 6.5, 1, 4.4, 0), (52, 12.0, 2, 6.6, 9.0), (80, 20.0, 3, 10.0, 13.0))):                                    # 카메라 뒤쪽
            for lv in range(n):
                for i in range(-3, 4):
                    K.cloud(B, (i + 0.5 * ((lv + row) % 2)) * s * 3.3, y + lv * s * 0.95, z0 + lv * dz, s * rng.uniform(0.92, 1.1), ms[row + 1], rng)
    B.build(shadows=False)


SEAC = {"eve": ("#c87c9c", "#8a6cac", "#e8a0a0", "#ffe4cc"), "fog": ("#b4c0cc", "#8c9eb0", "#a8b6c4", "#dce4ea"), "clear": ("#48aee4", "#1f94d0", "#54c4e0", "#f0fafc"), "dark": ("#9478b0", "#5c5698", "#8c78b4", "#e0d0ec")}


def build(rng, lk):
    rng = random.Random(3702)
    mode = lk.get("zr", "eve")
    if mode == "clear":
        K.no_sky_clouds()
    land()
    K.ocean("zr_sea_" + mode, SEA, SEAC[mode], 0.5, (1.15, 1.5))
    sky_things(mode, rng)
    lighthouse(mode)
    castle(mode)
    # ---------------- 풀, 꽃, 돌, 나무 (무대 밖)
    B = K.SB("zr_grass")
    gm = [P("gr%d" % i, c, 0.95, 0.04) for i, c in enumerate(("#6cb052", "#7cc05c", "#5ea24c"))]
    for i, (x, y, s) in enumerate(((7.4, -2.5, 0.8), (8.8, 2.6, 0.9), (7.6, 7.4, 0.8), (9.4, 11.5, 0.9), (-7.4, -3.0, 0.8), (-8.6, 1.6, 0.9), (-7.5, 6.6, 0.8), (-9.2, 11.0, 0.9), (0.6, -9.8, 0.75), (9.6, -8.6, 0.9), (-0.8, -11.4, 0.7),
                                   (-7.6, -9.8, 0.8), (3.0, -11.6, 0.7), (11.6, -4.6, 1.0), (12.4, 6.2, 1.0), (-12.0, 5.0, 1.0), (-11.6, -6.0, 1.0), (8.0, 18.0, 0.9), (-8.4, 19.0, 0.9))):
        K.tuft(B, x, y, s, rng, gm[i % 3], 7)
    ys = P("fl_c", "#fff0c8", 0.85), P("fl_p", "#f59a8c", 0.85), P("fl_m", "#ffc850", 0.8)
    for i, (x, y) in enumerate(((6.9, 0.4), (8.2, 5.2), (7.8, 14.0), (-7.0, -0.8), (-8.0, 4.2), (-7.6, 14.2), (8.4, -6.4), (1.8, -10.4), (-9.6, -2.8), (10.6, 9.0), (-10.8, 8.4))):
        for k in range(3):
            a = 2.1 * k + i
            fx, fy, fh = x + 0.42 * math.cos(a), y + 0.36 * math.sin(a), 0.42 + 0.12 * k
            K.capsule(B, (fx, fy, -0.05), (fx, fy, fh), 0.05, gm[2], 10)
            for j in range(5):
                t = K.TAU * j / 5
                K.ball(B, (fx + 0.15 * math.cos(t), fy + 0.05, fh + 0.04 + 0.15 * math.sin(t)), 0.105, 0.07, 0.105, ys[i % 2], 14, 8)
            K.ball(B, (fx, fy + 0.1, fh + 0.04), 0.09, 0.07, 0.09, ys[2], 14, 8)
    rk = [P("rk%d" % i, c, 0.95, 0.05) for i, c in enumerate(("#c4b4ac", "#b4a49e", "#d2c4b8"))]
    for i, (x, y, r) in enumerate(((-7.2, -7.4, 0.7), (-8.4, -8.4, 1.0), (-1.2, -8.8, 0.5), (10.4, -1.0, 0.8), (-10.6, 2.6, 0.75), (11.4, 13.6, 0.9), (-11.4, 14.8, 0.8))):
        K.stone(B, (x, y, r * 0.35), r, r * 0.8, r * 0.7, rk[i % 3], 0.75, i * 0.9, 24, 14)
    for i, (x, y, r, h) in enumerate(((-15, -26, 4.0, 5.5), (-21, -31, 2.8, 3.2), (-2.5, -43, 3.2, 3.6))):                  # 바다 바위
        K.loft(B, [K.A.rnd(x, y, SEA + z * h, r * q, 28, (i, 2 * i), 0.06) for z, q in ((-0.3, 1.1), (0.0, 1.0), (0.4, 0.82), (0.75, 0.6), (0.95, 0.34), (1.0, 0.04))], rk[i % 3])
    B.build()
    T = K.A.Stamp("zr_tree", K.A.puff_tree(5, ("#66b860", "#76c468", "#5aac58"), "zr"))
    for i, (x, y, s) in enumerate(((19, -7, 0.62), (24, -22, 0.8), (21, 9, 0.7), (-20, 14, 0.66), (27, -44, 0.9), (34, -66, 1.0), (38, -92, 1.0), (-14, 31, 0.8), (12, 35, 0.85), (24, 30, 0.9), (-27, 28, 0.9), (1, 46, 1.0), (52, -120, 1.2), (47, -150, 1.2))):
        T.place(x, y, ground(x, y) - 0.1, s, i * 1.3)
    T.close()
    # ---------------- 빛
    e = {"eve": ("#ffe0cc", 1.0), "fog": ("#ffffff", 0.45), "clear": ("#fff4e4", 0.4), "dark": ("#ffe6dc", 0.85)}[mode]
    K.front_fill(*e)
    K.back_fill(*{"eve": ("#ffd4bc", 1.25), "fog": ("#eef2f6", 0.6), "clear": ("#eaf4ff", 0.9), "dark": ("#e0c4ec", 0.7)}[mode])

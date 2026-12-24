# -*- coding: utf-8 -*-
"""yg_broth: 29편 국물 폭포 골짜기 (engine_ext 2026-12, 전부 직접 모델링, 오리지널, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 앞 무대 [-7..7, -2..16] 평평한 z=0, 비움. 완두콩빛 풀밭.
- 황금빛 국물 폭포 (0,-17), 폭 약 6, 높이 18. 냄비 모양 웅덩이 가운데 (0,-10.4), 반지름 7 x 4.7, 테두리 높이 1.1, 양옆 손잡이.
- 절벽: 서 있는 거대한 식빵·바게트·둥근 빵. 양옆에 브로콜리 나무, 완두콩, 달걀꽃. 반대쪽(+y 30~)은 브로콜리 숲과 빵 언덕.
룩: yg_broth_day(기본) / yg_broth_sun.
"""
import math
import random

import yg_kita as K
import sets as S

PX, PY, RX, RY = 0.0, -10.4, 7.0, 4.7
WZ = 0.55


def ground(x, y):
    d = max(0.0, abs(x) - 12.0)
    z = 1.1 * K.ss(d / 12.0) * (1 + 0.4 * math.sin(x * 0.25 + y * 0.17))
    return z + 3.5 * K.ss((y - 28.0) / 30.0)


def pot():
    """땅에 묻힌 큰 냄비: 도톰한 무쇠 테두리, 양옆 손잡이."""
    B = K.SB("yg_pot")
    iron, rim = K.P("yg_iron", "#5a5f74", 0.45, 0.4), K.P("yg_potrim", "#747a92", 0.4, 0.45)
    prof = [(1.0, -1.6), (1.02, 0.55), (1.06, 0.72), (1.075, 0.92), (1.055, 1.1), (1.0, 1.16), (0.955, 1.08), (0.94, 0.9), (0.935, -1.6)]
    n, vs, fs = 72, [], []
    for q, z in prof:
        o = (q - 1.0) * 7.0                                                                      # 테두리 두께는 어디서나 같게
        for j in range(n):
            a = 2 * math.pi * j / n
            vs.append((PX + (RX + o) * math.cos(a), PY + (RY + o) * math.sin(a), z))
    for i in range(len(prof) - 1):
        for j in range(n):
            fs.append((i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j))
    B.parts[rim] = (vs, fs)
    for s in (-1, 1):                                                                            # 손잡이
        pts = [(s * (RX + 0.2 + 1.7 * math.sin(math.pi * t)), PY + 1.9 - 3.8 * t, 0.62) for t in (k / 14 for k in range(15))]
        rings = []
        for i, p in enumerate(pts):                                                              # 매끈한 굽은 막대
            q0, q1 = pts[max(0, i - 1)], pts[min(14, i + 1)]
            L = math.hypot(q1[0] - q0[0], q1[1] - q0[1])
            nx, ny = (q1[1] - q0[1]) / L, -(q1[0] - q0[0]) / L
            rings.append([(p[0] + nx * 0.36 * math.cos(a), p[1] + ny * 0.36 * math.cos(a), p[2] + 0.36 * math.sin(a)) for a in (2 * math.pi * j / 18 for j in range(18))])
        K.loft(B, rings, iron)
    B.build()


def soup(cols):
    n = K.Nodes("yg_soup", 0.24, 0.45)
    dx, dy = n.x, n.math("MULTIPLY", n.math("SUBTRACT", n.y, -13.6), 1.35)
    r = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", dx, dx), n.math("MULTIPLY", dy, dy)))
    r2 = n.math("ADD", r, n.math("MULTIPLY", K.U.noise01(n, 0.3), 2.2))
    col = n.mix(K.ramp01(n, r2, 3.6, 10.0), cols[1], cols[0])
    w = n.math("SINE", n.math("MULTIPLY", n.math("SUBTRACT", n.math("DIVIDE", r2, 3.0), n.math("MULTIPLY", K.frame01(n), 2.0)), 2 * math.pi))
    ring = n.math("MULTIPLY", K.ramp01(n, w, 0.6, 0.92), K.ramp01(n, r, 11.5, 5.0))
    col = n.mix(n.math("MULTIPLY", ring, 0.6), col, cols[2])
    col = n.mix(K.ramp01(n, r2, 4.6, 3.4), col, "#fffaea")
    m = n.done(col)
    B = K.SB("yg_soup")
    vs = [(PX, PY, WZ)] + [(PX + (RX - 0.25) * math.cos(a), PY + (RY - 0.25) * math.sin(a), WZ) for a in (2 * math.pi * j / 72 for j in range(72))]
    B.parts[m] = (vs, [(0, 1 + j, 1 + (j + 1) % 72) for j in range(72)])
    B.build(shadows=False)


def toppings():
    """국물 위에 둥둥 뜬 큰 건더기: 당근, 대파, 어묵꽃."""
    car, car2 = K.P("yg_carrot", "#ff9040", 0.6), K.P("yg_carrot2", "#ffb060", 0.6)
    lk1, lk2 = K.P("yg_leek", "#8ccc58", 0.6), K.P("yg_leek2", "#f0f6d0", 0.6)
    for i, (x, y, r, k) in enumerate(((4.3, -9.2, 0.95, "c"), (2.6, -7.3, 0.7, "l"), (-3.4, -8.1, 1.0, "c"), (-5.2, -10.2, 0.7, "l"), (-1.4, -7.0, 0.65, "l"), (5.4, -11.4, 0.7, "l"), (0.6, -8.3, 0.85, "c"))):
        B = K.SB("yg_top%d" % i)
        if k == "c":                                                                             # 꽃 모양 당근
            for z0, q, m in ((-0.3, 1.0, car), (0.0, 0.52, car2)):
                rr = lambda a: r * q * (1 + 0.13 * math.cos(5 * a + i))                              # noqa: E731
                K.loft(B, [[(x + rr(a) * s * math.cos(a), y + rr(a) * s * math.sin(a), WZ + z0 + z) for a in (2 * math.pi * j / 40 for j in range(40))]
                           for s, z in ((0.9, 0.0), (1.0, 0.1), (1.0, 0.42), (0.92, 0.52))], m)
        else:                                                                                    # 대파 고리
            for q0, q1, h, m in ((1.0, 0.72, 0.42, lk1), (0.66, 0.34, 0.34, lk2)):
                pr = [(q0 * 0.97, -0.3), (q0, 0.0), (q0, h - 0.08), (q0 * 0.95, h), (q1 * 1.06, h), (q1, h - 0.08), (q1, -0.3)]
                K.loft(B, [K.oval(x, y, WZ + z, r * q, r * q, 32) for q, z in pr], m, cap0=False, cap1=False)
        K.bob(B.build(), 0.10, i * 1.7, 1, 0.12)


def egg_flower(B, x, y, z, h, r, rng):
    """달걀꽃: 굵은 줄기 위에 하얀 꽃받침, 노른자 가운데."""
    st = K.P("yg_stem", "#7cb04a")
    K.cyl(B, (x, y, z - 0.1), (rng.uniform(-0.1, 0.1), 0.1, 1.0), 0.1, h, st, sides=10)
    t, c = 0.85, (x, y + 0.1 * h, z + h)
    ring = lambda q, o: [(c[0] + r * q * (1 + 0.10 * math.sin(3 * a + x) + 0.06 * math.sin(5 * a + y)) * math.cos(a),                          # noqa: E731
                          c[1] - r * q * math.sin(a) * math.sin(t) + o * math.cos(t), c[2] + r * q * math.sin(a) * math.cos(t) + o * math.sin(t)) for a in (2 * math.pi * j / 32 for j in range(32))]
    K.loft(B, [ring(q, o) for q, o in ((0.5, -0.12), (0.92, -0.08), (1.0, 0.0), (0.93, 0.08), (0.6, 0.13), (0.05, 0.15))][::-1], K.P("yg_eggw", "#fbf6ea", 0.6))
    K.ball(B, (c[0], c[1] + 0.12 * math.cos(t), c[2] + 0.12 * math.sin(t)), r * 0.44, r * 0.40, r * 0.40, K.P("yg_yolk", "#ffb52c", 0.35, 0.4), 22, 12)


def build(rng, lk):
    rng = random.Random(2901)
    sun = lk.get("broth") == "sun"
    P = K.P
    n = K.Nodes("yg_ground", 0.95, 0.06)
    col = n.mix(0.5, n.blotch("#88b850", "#a6cc68", 0.15), n.blotch("#90be56", "#b2d474", 0.05))
    K.grid_mesh("yg_ground", K.steps((-300, -60, 20), (-60, -14, 2.0), (-14, 14, 0.5), (14, 60, 2.0), (60, 300, 20)),
                K.steps((-60, -20, 5), (-20, -3, 0.5), (-3, 60, 2.0), (60, 300, 20)), ground, n.done(col))
    pot()
    soup(("#eeb040", "#f8d47c", "#fff0c0"))
    m = K.pour_mat("yg_pour", ("#f0b244", "#f9d27a", "#fff2cc"), (4.6, 0.9), "#fffaea")
    path = [(-34.0, 18.0), (-27.0, 18.0), (-22.0, 18.0), (-18.6, 17.9), (-17.0, 17.5), (-15.8, 16.6), (-15.1, 15.2), (-14.7, 13.2)] + [(-14.6 + 0.6 * i / 12, 12.0 - 12.0 * i / 12) for i in range(13)]
    K.pour("yg_fall", ((-2.5, 0.9, -0.22, -0.12), (-1.5, 1.05, 0.22, 0.03), (-0.4, 1.0, -0.05, 0.0), (0.7, 1.1, 0.34, 0.06), (1.7, 1.05, 0.05, 0.02), (2.6, 0.9, -0.2, -0.1)), path, m)
    toppings()
    # ---------------- 빵 절벽
    T = K.toast
    T("yg_t0", 0.0, -20.4, -1.0, 11.5, 18.6, 5.0)                                             # 폭포가 넘어오는 식빵
    T("yg_t1", 8.7, -17.4, -1.0, 9.6, 14.6, 3.6, yaw=-8, tone=1)
    T("yg_t2", -8.9, -17.8, -1.0, 9.6, 17.0, 3.6, yaw=9, tone=1)
    T("yg_t3", 18.6, -13.5, -0.6, 11.0, 19.0, 4.0, yaw=-24)
    T("yg_t4", -19.2, -13.6, -0.6, 11.0, 15.5, 4.0, yaw=25)
    T("yg_t5", 12.5, -27.0, -1.0, 14.0, 25.0, 4.6, yaw=-5)
    T("yg_t6", -12.0, -27.5, -1.0, 14.0, 21.5, 4.6, yaw=6)
    T("yg_t7", 28.0, -4.0, -0.4, 11.0, 16.0, 4.0, yaw=-46, tone=1)
    T("yg_t8", -28.5, -4.0, -0.4, 11.0, 18.5, 4.0, yaw=46, tone=1)
    B = K.SB("yg_bread")
    for x, y, d, L, r in ((4.9, -15.9, (0.10, -0.06, 1), 10.4, 1.1), (-5.1, -15.7, (-0.08, -0.05, 1), 8.6, 1.05), (13.4, -14.6, (0.12, -0.05, 1), 13.0, 1.5), (-13.8, -14.6, (-0.10, -0.06, 1), 14.0, 1.5),
                          (23.6, -8.0, (0.06, -0.05, 1), 12.0, 1.5), (-24.0, -8.4, (-0.05, -0.05, 1), 13.0, 1.5)):
        K.baguette(B, (x, y, -1.0), d, L, r)
    for x, y, r in ((9.9, -12.6, 1.7), (12.6, -11.2, 1.15), (-10.1, -12.8, 1.8), (-12.8, -11.0, 1.2), (22.0, -6.5, 1.9), (-22.6, -6.0, 2.0), (12.6, 21.0, 1.3), (-14.0, 24.0, 1.7)):
        K.bun(B, x, y, ground(x, y), r, K.crust_mat() if rng.random() < 0.5 else K.crust_mat("yg_crust2", "#d99a50", "#c07c3a"))
    # ---------------- 완두콩, 달걀꽃
    pea = [P("yg_pea%d" % i, c, 0.5, 0.3) for i, c in enumerate(("#8ccf4a", "#a2dc5c", "#78bd40"))]
    for x, y in ((6.4, -4.3), (-5.6, -4.4), (11.8, 2.6), (-11.6, 6.0), (13.0, 11.5), (-12.6, 14.0), (18.0, 0.0), (-18.0, 1.5), (-9.6, 20.5), (9.8, 27.0)):
        for k in range(5):
            a, q = 1.257 * k + x, rng.uniform(0.38, 0.62)
            u, v = x + 0.85 * math.cos(a), y + 0.7 * math.sin(a)
            K.ball(B, (u, v, ground(u, v) + q * 0.72), q, q, q, pea[(k + int(abs(x))) % 3], 20, 11)
    for x, y in ((4.1, -4.0), (-7.4, -3.2), (7.9, -2.6), (-3.9, -4.4), (8.9, -3.9), (-9.0, -1.9), (9.6, 0.6), (-8.9, 1.8), (-10.4, 3.6), (10.6, 5.4), (8.8, 8.4), (-9.2, 10.4), (11.0, 14.6), (-10.6, 17.2), (14.4, -5.6), (-14.6, -4.6), (15.0, 6.0), (-15.6, 9.5), (6.0, 25.5), (-4.5, 27.0), (1.0, 28.5)):
        egg_flower(B, x, y, ground(x, y), rng.uniform(0.9, 1.5), rng.uniform(0.52, 0.68), rng)
    g = [P("yg_grass%d" % i, c) for i, c in enumerate(K.GRASS)]
    put = 0
    while put < 70:
        x, y = rng.uniform(-26, 26), rng.uniform(-6, 34)
        if abs(x) < 8.6 and y < 24 or math.hypot(x / 9.6, (y + 10.4) / 6.6) < 1:
            continue
        K.tuft(B, x, y, rng.uniform(0.7, 1.1), rng, g[put % 3]) if ground(x, y) < 0.05 else None
        put += 1
    B.build()
    # ---------------- 브로콜리 나무
    tr = [K.Stamp("yg_broc%d" % i, K.broccoli(31 + i)) for i in range(2)]
    spots = [(9.5, -6.6, 0.6), (-9.9, -6.8, 0.66), (18.6, -3.0, 0.95), (-19.0, -2.4, 1.0), (16.0, 9.0, 0.85), (-16.8, 12.0, 0.9), (24.0, 4.0, 1.15), (-25.0, 5.0, 1.1), (24.0, 18.0, 1.1), (-24.0, 20.0, 1.2)]
    spots += [(-34.0 + 7.6 * i + rng.uniform(-1.4, 1.4), 34.0 + 3.5 * (i % 2), rng.uniform(0.95, 1.25)) for i in range(10)]
    spots += [(-46.0 + 9.4 * i + rng.uniform(-1.8, 1.8), 47.0 + 5.0 * (i % 2), rng.uniform(1.3, 1.7)) for i in range(11)]
    for i, (x, y, s) in enumerate(spots):
        tr[i % 2].place(x, y, ground(x, y) - 0.1, s, rng.uniform(0, 6.28))
    for t in tr:
        t.close()
    # ---------------- 김: 폭포 발치의 불투명한 덩이, 천천히 오르내림
    sm = P("yg_steam", "#fffaf0", 0.95, 0.03)
    for i, (x, y, z, r) in enumerate(((-3.2, -13.3, 0.9, 0.95), (-1.7, -12.9, 0.7, 0.85), (3.2, -13.2, 0.9, 1.0), (1.8, -12.8, 0.7, 0.85), (0.1, -12.6, 0.55, 0.8))):
        G = K.SB("yg_steam%d" % i)
        for dx, dz, q in ((0, 0, 1.0), (-0.75, -0.15, 0.68), (0.78, -0.12, 0.7), (0.1, 0.62, 0.66)):
            K.ball(G, (x + dx * r, y, z + dz * r), q * r, q * r * 0.8, q * r * 0.85, sm, 24, 13)
        K.bob(G.build(shadows=False), 0.22, i * 2.1)
    # ---------------- 먼 배경
    c = ("#c89a5c", "#b8925c") if not sun else ("#c88a5c", "#a87c70")
    for i, (y, h, a, s, b) in enumerate(((-130, 40, 16, 1.3, 1.0), (-240, 84, 26, 2.9, 1.0), (170, 26, 12, 0.6, -1.0), (270, 58, 22, 2.2, -1.0))):
        K.ridge("yg_ridge%d" % i, y, h, a, s, P("yg_rm%d" % (i % 2), c[i % 2], 0.95, 0.03), depth=90.0, back=b)
    G = K.SB("yg_sky")
    cm = K.cloud_mat("yg_cl_" + ("s" if sun else "d"), *(("#ffe4c0", "#f2a4a4") if sun else ("#ffffff", "#d4e2ee")))
    for x, y, z, s in ((-230, -1000, 640, 66), (190, -1040, 780, 74), (20, -1100, 960, 60), (-260, 1000, 380, 70), (220, 1000, 480, 76), (900, 80, 420, 80), (-900, 40, 400, 80)):
        K.cloud(G, x, y, z, s, cm, rng)
    G.build(shadows=False)
    K.front_fill(*(("#ffe0c4", 0.5) if sun else ("#fff6e2", 0.32)))
    b = S.sun(0.8, 24.0, 180.0, "#ffd4b0" if sun else "#fbf4de", 20.0, False)
    b.name, b.data.specular_factor = "yg_back", 0.0

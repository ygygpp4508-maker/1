# -*- coding: utf-8 -*-
"""mu_beach: 24편 무인도 해변 (engine_ext 2026-12, 전부 직접 모델링, 오리지널, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 캐릭터 키 약 5)
- 모래: y -5..40, x -30..30 완전히 평평 z=0. 빈 무대 [-11..11, -5..16].
- 물가 y -5.7 근처. 물 면은 -8.2 까지 올라와 y -8.2..-16 에서 z 0.55 로 거의 잔잔 (바닥 z=-0.05). 그 뒤 수평선까지 파도 (48프레임 반복).
- 왼쪽(+x) x 13 너머: 바다로 뻗은 모래 곶 + 휘어진 야자수 6그루 + 풀숲. 오른쪽(-x) x -14 너머: 둥근 큰 바위들, 뒤로 멀리 초록 산.
- 반대 샷(-y 에서 +y 를 봄): y 26 부터 야자수 숲, 그 뒤 나무와 산.
- 모닥불 소품 자리 (0,1), 배·뗏목 자리 (0,-60).
룩: mu_beach_day / _sunset / _night / _gale / _dawn.
"""
import math
import random

import dr_kita as A
import mu_kita as D
import sets as S

SHALLOW = 0.55
SS = D.smooth01
ROCKS = ((-17.5, -2.0, 3.0), (-22.5, 3.5, 3.6), (-16.4, 5.6, 1.5), (-19.0, -11.5, 2.7), (-25.0, -17.0, 4.0), (-15.2, -20.5, 1.7), (24.0, -40.0, 2.6))


def ground(x, y):
    """땅 높이. 무대와 y -5..40 은 정확히 0."""
    z = -0.05 * SS((-5.0 - y) / 1.0) - 7.0 * SS((-16.0 - y) / 26.0)
    cape = SS((x - 12.5 - 0.10 * max(0.0, -y - 6.0)) / 6.0) * SS((y + 36.0) / 16.0)             # 왼쪽 모래 곶
    z += cape * (8.3 * SS((-16.0 - y) / 26.0) + 1.9 * SS((-3.5 - y) / 6.0))
    z += 1.5 * SS((abs(x) - 31.0) / 24.0) * SS((y + 5.0) / 9.0)
    return z + (3.2 + 1.2 * math.sin(x * 0.08 + 0.5)) * SS((y - 40.0) / 26.0)


def shoal(x, y):
    """물 깊이 계산용 땅: 물속 바위 둘레에 거품이 생기게 살짝 올림."""
    g = ground(x, y)
    for (cx, cy, s) in ROCKS:
        d = math.hypot((x - cx) / 1.45, (y - cy) / 1.25)
        if d < s * 2.2:
            g = max(g, 0.75 - 0.42 * max(0.0, d - s * 0.92))
    return g


def rest(x, y):
    """잔잔할 때 물 면 높이. 물가 선이 자로 그은 듯하지 않게 x 로 완만히 굽음 (y -5.3..-6.0)."""
    y += 0.30 * math.sin(x * 0.21 + 0.8) + 0.12 * math.sin(x * 0.47)
    t = max(0.0, min(1.0, (-4.8 - y) / 3.4))
    return -0.45 + 1.0 * (1 - (1 - t) ** 2)


SEA = {   # 먼 바다, 가운데, 얕은 물, 물가, 거품
    "day": ("#1f86cc", "#1fb4c4", "#5fdcca", "#a6f0dc", "#ffffff"),
    "sunset": ("#8a5a9c", "#cf7c90", "#f5a486", "#ffcf9e", "#fff0d8"),
    "night": ("#22408c", "#2c5aa4", "#4482bc", "#6cacd2", "#d4e6ff"),
    "gale": ("#46686a", "#4f7d78", "#6b9a8c", "#96b8a6", "#eef4ec"),
    "dawn": ("#6c9cd2", "#86bcd8", "#a8dcd8", "#dcf0dc", "#fffaf0")}
GLINT = {"sunset": (26.0, "#ffe09a", 0.75), "night": (-20.0, "#bcd6ff", 0.6), "dawn": (24.0, "#fff0c4", 0.7)}   # 해·달 빛길 (방향 x/100, 색, 세기)


def sea(mode):
    xs = D.steps((-900, -300, 150), (-300, -90, 15), (-90, 90, 1.6), (90, 300, 15), (300, 900, 150))
    ys = D.steps((-1500, -500, 200), (-500, -160, 20), (-160, -60, 1.6), (-60, -16, 0.8), (-16, -4.8, 0.4))
    c = SEA[mode]
    gale = mode == "gale"
    n = D.Nodes("mu_water_" + mode, 0.4, 0.35)
    r = lambda v, a, b: D.ramp01(n, v, a, b)                                             # noqa: E731
    col = n.mix(r(n.y, -110.0, -34.0), c[0], c[1])
    col = n.mix(r(n.y, -32.0, -13.0), col, c[2])
    if mode in GLINT:                                                                     # 빛길: 수평선 해에서 앞으로 넓어지는 부드러운 띠
        gx, gc, gk = GLINT[mode]
        off = n.math("ABSOLUTE", n.math("ADD", n.x, n.math("MULTIPLY", n.math("SUBTRACT", n.y, 18.0), gx / 100.0)))
        w = n.math("DIVIDE", off, n.math("MULTIPLY", n.math("SUBTRACT", 24.0, n.y), 0.085))
        f = n.math("MULTIPLY", r(w, 1.0, 0.1), r(n.y, -14.0, -40.0))
        f = n.math("MULTIPLY", f, n.math("ADD", 0.45, n.math("MULTIPLY", r(n.z, SHALLOW - 0.25, SHALLOW + 0.35), 0.55)))
        col = n.mix(n.math("MULTIPLY", f, gk), col, gc)
    lo, hi = (0.52, 0.78) if gale else (0.60, 0.76)
    crest = n.math("MULTIPLY", r(n.z, SHALLOW + lo, SHALLOW + hi), r(n.y, -80.0 if gale else -58.0, -40.0))   # 높은 마루만 거품
    col = n.mix(crest, col, c[4])
    depth = n.math("SUBTRACT", n.z, D.attr(n, "mu_ground"))
    col = n.mix(r(depth, 0.55, 0.2), col, c[3])
    col = n.mix(r(depth, 0.22, 0.12), col, c[4])                                        # 물가 거품 띠
    ob = D.grid_mesh("mu_sea", xs, ys, rest, n.done(col))
    base = [tuple(v.co) for v in ob.data.vertices]
    at = ob.data.attributes.new("mu_ground", "FLOAT", "POINT")
    at.data.foreach_set("value", [shoal(x, y) if y > -70 and abs(x) < 60 else -7.0 for x, y, _ in base])

    def env(x, y):
        return (1 - SS((-y - 70.0) / 90.0)) * (1 - SS((abs(x) - 60.0) / 30.0))

    def shore(y):
        return 0.09 + 0.91 * SS((-y - 14.0) / 14.0)
    K = 1.45 if gale else 1.0
    T = 2 if gale else 1                                                                  # 태풍 전에는 두 배 빠르게
    main = lambda x, y: 2 * math.pi * y / 13.0 + 1.5 * math.sin(x * 0.07 + 0.4) + 0.5 * math.sin(x * 0.16 + 2.0)            # noqa: E731
    big = lambda x, y: K * (0.42 + 0.20 * math.sin(x * 0.19 + y * 0.10) + 0.10 * math.sin(x * 0.33 - y * 0.16 + 1.0))         # noqa: E731
    waves = ((T, big, main), (2 * T, lambda x, y: 0.28 * big(x, y), lambda x, y: 2 * main(x, y)),
             (T, lambda x, y: 0.12 * K, lambda x, y: 0.42 * y + 0.38 * x))
    ob.shape_key_add(name="Basis")
    for i, (h, a, ph) in enumerate(waves):
        for fn in ("cos", "sin"):
            sk = ob.shape_key_add(name="%s%d" % (fn, i))
            sk.slider_min = -1.0
            g = getattr(math, fn)
            co = []
            for (x, y, z) in base:
                e = env(x, y)
                co += [x, y, z + (e * shore(y) * a(x, y) * g(ph(x, y)) if e > 0 else 0.0)]
            sk.data.foreach_set("co", co)
            D.drive(sk, "value", "%s(frame*2*pi*%d/48)" % (fn, h))
    return ob


def hill(x, y, peaks):
    z = -3.0
    for (cx, cy, rx, ry, h) in peaks:
        d = math.hypot((x - cx) / rx, (y - cy) / ry)
        if d < 1.0:
            z = A.smax(z, -3.0 + (h + 3.0) * (1 - d * d) ** 1.6 * (1 + 0.10 * math.sin(3.1 * math.atan2(y - cy, x - cx) + cx)), 3.0)
    return z


def mountain(name, peaks, x0, x1, y0, y1, step, tone):
    n = D.Nodes(name + "_m", 0.95, 0.08)
    col = n.blotch(*(("#4c9e5c", "#3f8e54") if tone == 0 else ("#58a864", "#479a58")), 0.05)
    col = n.mix(D.ramp01(n, n.z, 1.6, 0.4), col, "#ecd6a4")                             # 산기슭 모래
    D.grid_mesh(name, D.steps((x0, x1, step)), D.steps((y0, y1, step)), lambda x, y: hill(x, y, peaks), n.done(col))


def build(rng, lk):
    rng = random.Random(2401)
    mode = lk.get("beach", "day")
    gale = mode == "gale"
    # ---------------- 모래
    n = D.Nodes("mu_sand", 0.92, 0.12)
    dry = n.blotch("#ecd3a2", "#e6c993", 0.09)
    wet = D.ramp01(n, n.math("ADD", n.y, n.math("MULTIPLY", n.math("SINE", n.math("MULTIPLY", n.x, 0.35)), 0.25)), -4.3, -5.5)
    wet = n.math("MULTIPLY", wet, D.ramp01(n, n.z, 1.0, 0.5))
    D.grid_mesh("mu_sand", D.steps((-400, -60, 20), (-60, 60, 1.5), (60, 400, 20)),
                D.steps((-44, -5, 1.5), (-5, 40, 3.0), (40, 70, 2), (70, 260, 40)), ground, n.done(n.mix(wet, dry, "#cdaa76")))
    sea(mode)
    # ---------------- 먼 산: 앞쪽 바다 오른편(-x), 뒤쪽(+y)
    mountain("mu_mt_a", [(-62.0, -118.0, 46.0, 34.0, 40.0), (-34.0, -104.0, 24.0, 20.0, 17.0), (-96.0, -96.0, 40.0, 36.0, 27.0)], -140, -6, -156, -58, 2.0, 0)
    mountain("mu_mt_b", [(-16.0, 150.0, 62.0, 40.0, 50.0), (44.0, 140.0, 50.0, 36.0, 34.0), (-74.0, 134.0, 48.0, 36.0, 32.0)], -126, 100, 98, 192, 3.0, 0)
    # ---------------- 야자수
    w, amp, T = (0.85, 4.0, 2) if gale else (0.0, 1.8, 1)
    P = (((15.2, -1.5), (12.6, -4.0, 12.6), (2.2, 0.6, -1.0), 0.62), ((19.0, 5.0), (21.5, 3.0, 11.0), (-1.6, 0, -0.6), 0.56),
         ((17.0, -13.0), (11.6, -15.5, 12.4), (2.6, 0.4, -1.6), 0.62), ((21.5, -9.0), (24.0, -10.5, 13.6), (-1.6, 0.3, -0.8), 0.6),
         ((18.8, -21.5), (13.2, -24.0, 11.2), (2.4, 0.2, -1.4), 0.56), ((24.0, -20.0), (22.6, -21.5, 14.6), (1.6, 0, -0.6), 0.6))
    for i, ((x, y), top, bend, r) in enumerate(P):
        D.palm("mu_palm%d" % i, (x, y, ground(x, y) - 0.1), top, bend, r, rng, w, amp, T)
    Q = ((-13.0, 29.0), (-7.4, 33.5), (-3.6, 28.6), (2.6, 34.5), (6.6, 28.4), (11.6, 32.5), (16.6, 28.0), (-18.5, 33.0), (-24.0, 28.5), (22.5, 33.0), (-0.4, 39.0), (9.0, 39.5), (-11.0, 39.0))
    for i, (x, y) in enumerate(Q):
        h, lean = rng.uniform(11.0, 15.0), rng.uniform(1.6, 3.4) * (1 if i % 2 else -1)
        D.palm("mu_palmb%d" % i, (x, y, -0.1), (x + lean, y + rng.uniform(-0.6, 0.8), h), (-lean * 0.55, 0, -0.8), 0.58, rng, w, amp, T, fronds=9)
    # ---------------- 풀숲
    B = D.SB("mu_green")
    bm, tm, fm = D.leaf_mats("bush"), D.leaf_mats("tree"), D.leaf_mats("far")
    for (x, y, s) in ((17.6, 1.6, 1.4), (20.4, -3.5, 1.7), (23.6, 1.5, 2.0), (20.6, -13.6, 1.6), (25.0, -14.5, 2.1), (22.0, -24.0, 1.5), (27.5, 7.0, 2.3), (17.2, 9.5, 1.3), (28.0, -5.0, 2.4)):
        D.bush(B, x, y, ground(x, y), s, bm, rng)
    for (x, y, s) in ((15.6, 4.0, 1.25), (18.2, -7.0, 1.4), (16.6, -17.6, 1.2), (21.0, 10.0, 1.5)):
        D.bigleaf(B, x, y, ground(x, y), s, bm, rng)
    for i in range(20):                                                                     # 반대 샷: 숲 앞줄
        x = -38.0 + i * 4.0 + rng.uniform(-0.8, 0.8)
        y = rng.uniform(30.5, 32.5)
        if i % 3 == 1:
            D.bigleaf(B, x, y - 1.6, 0.0, rng.uniform(1.3, 1.7), bm, rng)
        else:
            D.bush(B, x, y, 0.0, rng.uniform(1.6, 2.3), bm, rng)
    for i in range(19):                                                                     # 나무 밑동 사이를 메우는 뒷줄 풀숲
        x = -45.0 + i * 5.0 + rng.uniform(-0.8, 0.8)
        D.bush(B, x, 45.8, ground(x, 45.8), rng.uniform(2.6, 3.3), bm, rng)
    for row, (y0, s0) in enumerate(((43.0, 1.5), (52.0, 2.0), (64.0, 2.5))):
        for i in range(15):
            x = (-49.0 + i * 7.0) * (1.0 + 0.15 * row) + rng.uniform(-1.5, 1.5)
            y = y0 + rng.uniform(-1.8, 1.8)
            D.tree(B, x, y, ground(x, y), s0 * rng.uniform(0.9, 1.15), tm, rng)
    MA = [(-62.0, -118.0, 46.0, 34.0, 40.0), (-34.0, -104.0, 24.0, 20.0, 17.0), (-96.0, -96.0, 40.0, 36.0, 27.0)]
    MB = [(-16.0, 150.0, 62.0, 40.0, 50.0), (44.0, 140.0, 50.0, 36.0, 34.0), (-74.0, 134.0, 48.0, 36.0, 32.0)]
    for pk, front, cnt in ((MA, 1, 170), (MB, -1, 150)):                                       # 산을 덮은 둥근 숲 덩어리
        k = 0
        while k < cnt:
            cx, cy, rx, ry, h = pk[rng.randint(0, 2)]
            a, q = rng.uniform(0, 6.28), math.sqrt(rng.uniform(0.0, 0.85))
            x, y = cx + rx * q * math.cos(a), cy + ry * q * math.sin(a)
            z = hill(x, y, pk)
            if z < 2.2 or (y - cy) * front < -0.2 * ry:
                continue
            s = rng.uniform(2.2, 3.8)
            D.ball(B, (x, y, z + s * 0.15), s * 1.2, s, s * 0.85, fm[k % 3], 18, 10)
            k += 1
    B.build()
    # ---------------- 바위
    R = D.SB("mu_rocks")
    rk = D.C.noise("mu_rock", "#a39c9c", "#8e8890", scale=0.3, rough=0.9)
    for (x, y, s) in ROCKS + ((-29.0, 9.0, 3.4), (-18.0, 12.0, 1.1), (-30.0, -6.0, 4.2)):
        D.rock(R, x, y, (0.2 if y < -6 else ground(x, y)) - 0.1, s, rk, rng, 4)
    R.build()
    # ---------------- 하늘
    G = D.SB("mu_sky")
    if mode == "sunset":
        D.ball(G, (120.0 * 2.1, -900.0, 58.0), 58.0, 4.0, 58.0, D.sky_glow("mu_sun_s", "#ffe9a0", 1.5), 64, 32)
    elif mode == "dawn":
        D.ball(G, (110.0 * 2.0, -900.0, 30.0), 48.0, 4.0, 48.0, D.sky_glow("mu_sun_d", "#fff6d2", 1.7), 64, 32)
    elif mode == "night":
        mx, mz, mr = -185.0, 300.0, 62.0
        D.ball(G, (mx, -900.0, mz), mr, 6.0, mr, D.sky_glow("mu_moon", "#fff2c4", 0.98), 64, 32)
        for (dx, dz, q) in ((-20, 16, 13), (18, -6, 16), (-8, -26, 9)):                      # 달 얼룩 (앞면에서 1 이상 띄움)
            D.ball(G, (mx + dx, -892.0, mz + dz), q, 1.0, q, D.sky_glow("mu_moon2", "#f0dca6", 0.95), 32, 16)
        st = D.sky_glow("mu_star", "#fff2c0", 1.5)
        pts = []
        while len(pts) < 46:                                                                 # 굵은 별 (서로·달과 떨어지게)
            a, e = rng.uniform(0, 2 * math.pi), math.radians(rng.uniform(11, 62))
            p = (900 * math.cos(e) * math.cos(a), 900 * math.cos(e) * math.sin(a), 900 * math.sin(e))
            if math.dist(p, (mx, -900, mz)) < 150 or any(math.dist(p, q) < 130 for q in pts):
                continue
            pts.append(p)
            D.C.star(G, p, rng.uniform(6.0, 11.0), st, rot=rng.uniform(-0.3, 0.3))
    G.build(shadows=False)
    if gale:                                                                                 # 태풍 전: 하늘을 두꺼운 구름으로 덮음 (하늘 재질의 구름 양만 바꿈)
        for nd in D.bpy.context.scene.world.node_tree.nodes:
            if nd.type == "VALTORGB" and abs(nd.color_ramp.elements[0].position - 0.48) < 1e-3:
                nd.color_ramp.elements[0].position, nd.color_ramp.elements[1].position = 0.26, 0.42
    # ---------------- 채움 빛 (인물 앞쪽, 그림자 없음)
    f = {"night": ("#c8d8ff", 0.75), "sunset": ("#ffdcc0", 0.5), "gale": ("#e4f0ea", 0.4), "dawn": ("#ffeadc", 0.35)}.get(mode)
    if f:
        D.front_fill(*f)
    b = {"night": ("#9cb8ff", 0.5), "gale": ("#d4e8de", 0.7)}.get(mode, ("#fff0d8", 1.0))      # 바다 쪽에서 되비치는 빛: 반대 샷 숲이 시커멓지 않게
    bk = D.S.sun(b[1], 24.0, 180.0, b[0], 20.0, False)
    bk.name, bk.data.specular_factor = "mu_back", 0.0                                       # 물에 번쩍이는 자국을 남기지 않음

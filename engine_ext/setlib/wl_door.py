# -*- coding: utf-8 -*-
"""wl_door: 34편 자물쇠 달린 오래된 문 앞 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 작은 돌집 앞벽 y -2.6. 문 가운데 (0, -3), 폭 4.4, z 0.4..7.8, 위가 둥근 참나무 문. 경첩은 화면 왼쪽(x 2.2), 안쪽(-y)으로 열림.
- 자물쇠: 닫힘 상태에서 (-1.25, -2.5), 고리 z 4.5, 몸통 가운데 z 3.5.
- 돌계단 한 단: x -2.9..2.9, y -2.7..-1, 높이 0.4. 등불 (±3.55, -1.55, 5.7). 화분 (±3.6, -1.5).
- 앞 무대 [-7..7, -0.5..16] 비어 있음. 앞쪽 돌담 y 27 (가운데 |x| < 3.4 는 트임), 그 너머 마을 집과 언덕.
룩: wl_door_night / wl_door_day / wl_door_snow. 룩 뒤에 +ajar, +open.
"""
import math
import random

import wl_kitb as K

A, P = K.A, K.P


def ground_mat(mode):
    """풀밭 + 문에서 앞으로 이어지는 큰 돌길 (모두 색만). 눈 룩은 눈밭에 옅은 푸른 길."""
    snow = mode == "snow"
    n = K.Nodes("wl_ground_" + mode, 0.95, 0.05)
    if snow:
        g = n.mix(0.5, n.blotch("#dfe8fa", "#cbd9f2", 0.1), n.blotch("#e4ecfb", "#d2def4", 0.04))
        a, b, c, seam = "#d3def3", "#cad7ef", "#dae3f6", "#bccae8"
    else:
        g = n.blotch("#74ae5c", "#66a254", 0.09)
        a, b, c, seam = "#b9b0b4", "#aea5ac", "#c4bab8", "#8f8890"
    w, h, gap = 2.3, 1.9, 0.2
    v = n.math("DIVIDE", n.y, h)
    row = n.math("FLOOR", v)
    u = n.math("ADD", n.math("DIVIDE", n.x, w), n.math("MULTIPLY", n.math("FLOORED_MODULO", row, 2.0), 0.5))
    k = n.math("ADD", n.math("MULTIPLY", n.math("FLOOR", u), 2.0), n.math("MULTIPLY", row, 3.0))
    col = n.mix(n.math("LESS_THAN", n.math("FLOORED_MODULO", k, 7.0), 1.5), n.mix(n.math("GREATER_THAN", n.math("FLOORED_MODULO", k, 5.0), 2.5), a, b), c)
    for q, s in ((u, w), (v, h)):
        f = n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FLOORED_MODULO", q, 1.0), 0.5))
        col = n.mix(K.ramp01(n, f, 0.5 - gap / s / 2 - 0.05 / s, 0.5 - gap / s / 2 + 0.05 / s), col, seam)
    e = n.math("ADD", n.math("ABSOLUTE", n.x), n.math("MULTIPLY", n.math("SINE", n.math("MULTIPLY", n.y, 0.9)), 0.22))
    return n.done(n.mix(K.ramp01(n, e, 3.75, 3.55), g, col))


def gz(x, y):
    """땅 높이: 무대와 마당은 0, 마당 밖(돌담 너머)은 마을 쪽으로 낮아지고 옆은 살짝 솟음."""
    z = -7.0 * K.ss((y - 29.0) / 40.0)
    return z + 1.6 * K.ss((abs(x) - 13.0) / 14.0) * (1 - K.ss((y - 24.0) / 10.0))


def house(snow, state, rng):
    W, F, H = 6.3, -2.6, 8.6
    stones = [P("stn%d" % i, c, 0.95, 0.05) for i, c in enumerate(("#a7a6b4", "#9897a8", "#b5b2bc"))]
    sh = K.Shape()
    wall = P("mortar", "#85839a", 0.95, 0.04)
    out = K.arch(K.HW, 0.0, K.ZS)
    # 앞벽: 문 구멍 왼쪽, 오른쪽, 위 (구멍 둘레는 아치 돌이 덮음)
    sh.prism([(-W, -0.6), (-K.HW, -0.6), (-K.HW, H), (-W, H)], F - 1.0, F, wall, 0.0)
    sh.prism([(K.HW, -0.6), (W, -0.6), (W, H), (K.HW, H)], F - 1.0, F, wall, 0.0)
    pts = [(K.HW * math.cos(math.pi * k / 28), K.ZS + K.HW * math.sin(math.pi * k / 28)) for k in range(29)]
    sh.prism([(K.HW, H), (-K.HW, H)] + pts[::-1], F - 1.0, F, wall, 0.0)
    slope = 5.4 / (W + 1.3)
    top = lambda x: H - 0.62 + slope * (W + 1.3 - abs(x))                                  # noqa: E731
    sh.prism([(-W, H - 0.05), (W, H - 0.05), (W, top(W)), (0, top(0)), (-W, top(W))], F - 1.0, F - 0.02, wall, 0.0)
    for s in (-1, 1):                                                                       # 옆벽
        sh.prism([(s * W - 0.35, -0.6), (s * W + 0.35, -0.6), (s * W + 0.35, H + 0.2), (s * W - 0.35, H + 0.2)], -13.0, F - 0.1, wall, 0.0)
    sh.prism([(-W, -0.6), (W, -0.6), (W, H), (0, top(0) - 0.2), (-W, H)], -13.4, -12.6, wall, 0.0)
    K.gable_roof(sh, W + 1.3, H - 0.62, 5.4, -14.0, F + 1.5, ("#6d5f8e", "#625483"), 6, snow=snow)
    K.link(sh, "wl_house")
    B = K.SB("wl_stones")                                                                   # 둥근 돌 (문 구멍과 아치 돌 자리는 비움)

    def skip(u, z):
        x = u - W
        return abs(x) < K.HW + 1.35 if z < K.ZS else math.hypot(x, z - K.ZS) < K.HW + 1.3
    A.stone_wall(B, (-W, F - 0.12), (W, F - 0.12), H, 0.34, stones, rng, 1.9, 1.08, skip)
    for z in (9.25, 10.35, 11.4, 12.4):
        w = (W + 1.3) - (z - (H - 0.62)) / slope - 1.0
        if w > 0.8:
            A.stone_wall(B, (-w, F - 0.14), (w, F - 0.14), 0.0001 + 1.02, 0.33, stones, rng, 1.9, 1.02) if False else None
            n = max(1, int(round(2 * w / 1.9)))
            for i in range(n):
                K.stone(B, (-w + (i + 0.5) * 2 * w / n, F - 0.14, z), w / n - 0.02, 0.34, 0.52, stones[(i + int(z)) % 3], 0.5)
    for s in (-1, 1):
        A.stone_wall(B, (s * W, -12.6), (s * W, F - 0.3), H, 0.62, stones, rng, 2.2, 1.2)
        for k in range(6):                                                                  # 문 옆 다듬은 돌: 길고 짧게 번갈아
            w = (0.62, 0.46)[k % 2]
            K.stone(B, (s * (K.HW + 0.02 + w), F + 0.02, 0.42 + 0.9 * k + 0.1), w, 0.46, 0.46, stones[(k + (s > 0)) % 3], 0.35)
    ks = [P("key%d" % i, c, 0.95, 0.05) for i, c in enumerate(("#c9c0b6", "#bdb4ac"))]
    B.build()
    for k in range(11):                                                                     # 아치 돌
        a = math.pi * (k + 0.5) / 11
        r = K.HW + 0.6 + (0.12 if k == 5 else 0.0)
        K.rbox("wl_vous", (r * math.cos(a), F - 0.0, K.ZS + r * math.sin(a)), (1.18 + (0.3 if k == 5 else 0), 0.92 + (0.1 if k == 5 else 0), 0.79), ks[k % 2], bevel=0.2, seg=9, rot=(0, -a, 0))
    # 문틀 (참나무보다 짙은 테), 문턱, 계단
    sh = K.Shape()
    sh.ring(K.arch(K.HW + 0.3, 0.0, K.ZS), K.arch(K.HW - 0.02, 0.36, K.ZS), -3.68, -2.72, P("jamb", "#5e3c26", 0.85), 0.04)
    K.link(sh, "wl_jamb")
    K.rbox("wl_step", (0, -1.9, 0.15), (5.9, 1.86, 0.5), P("step", "#b9b2ae"), bevel=0.12, seg=4)
    if snow:
        B = K.SB("wl_snowbits")
        for x in (-2.55, 2.55):                                                             # 계단 양 끝에만 눈 (발 디디는 곳은 쓸려 있음)
            K.drift(B, x, -1.9, 0.38, 0.5, 0.85, 0.3)
        for x, y, rx, ry, h in ((-5.2, -1.9, 1.5, 0.8, 0.7), (5.2, -1.9, 1.5, 0.8, 0.75), (-7.6, -2.6, 1.8, 1.4, 1.0), (7.6, -2.6, 1.8, 1.4, 1.0)):
            K.drift(B, x, y, 0.0, rx, ry, h)
        for k in range(9):                                                                  # 아치 돌 위의 눈
            a = math.pi * (k + 3.0) / 14
            r = K.HW + 1.2
            K.ball(B, (r * math.cos(a), F + 0.12, K.ZS + r * math.sin(a)), 0.52, 0.4, 0.26, K.snow_mat(), 20, 12)
        B.build()


def inside(state, rng):
    """문 안 (열렸을 때만 보임): 난로, 탁자와 빵, 짚 침대와 이불."""
    sh = K.Shape()
    wl, fl = P("in_wall", "#d9a878", 0.95, 0.04), P("in_floor", "#a8744a", 0.85, 0.08)
    sh.prism([(-5.9, 0.0), (5.9, 0.0), (5.9, 0.38), (-5.9, 0.38)], -12.5, -3.2, fl, 0.0)
    sh.prism([(-5.9, 0.3), (5.9, 0.3), (5.9, 8.7), (-5.9, 8.7)], -12.55, -11.6, wl, 0.0)
    for s in (-1, 1):
        sh.prism([(s * 5.75 - 0.2, 0.3), (s * 5.75 + 0.2, 0.3), (s * 5.75 + 0.2, 8.7), (s * 5.75 - 0.2, 8.7)], -12.0, -3.7, wl, 0.0)
    sh.prism([(-5.9, 8.45), (5.9, 8.45), (5.9, 8.8), (-5.9, 8.8)], -12.5, -3.65, P("in_ceil", "#8a5c3c", 0.9), 0.0)
    for x in (-3.9, 0.0, 3.9):
        sh.prism([(x - 0.3, 7.95), (x + 0.3, 7.95), (x + 0.3, 8.5), (x - 0.3, 8.5)], -11.7, -3.8, P("in_beam", "#6e4630", 0.9), 0.06)
    K.link(sh, "wl_in")
    st = [P("hstn%d" % i, c, 0.95, 0.05) for i, c in enumerate(("#b89a8c", "#a88a80", "#c6aa98"))]
    B, G = K.SB("wl_in_h"), K.SB("wl_in_f")
    hx, hy = 0.95, -11.0                                                                    # 벽난로 (화면 왼쪽 뒤)
    for s in (-1, 1):
        for k in range(4):
            K.stone(B, (hx + s * 1.5, hy, 0.75 + 0.8 * k), 0.5 + 0.06 * (k % 2), 0.72, 0.42, st[(k + (s > 0)) % 3], 0.4)
    K.stone(B, (hx, hy + 0.1, 3.95), 2.3, 0.9, 0.34, st[2], 0.35)
    for k in range(3):
        K.stone(B, (hx, hy - 0.15, 4.75 + 0.95 * k), 1.45 - 0.16 * k, 0.6, 0.5, st[k % 3], 0.4)
    K.rbox("wl_in_dark", (hx, hy - 0.45, 1.95), (2.7, 0.4, 3.2), P("soot", "#4a2c26", 0.95), bevel=0.05)
    for q, c, e, w, h, d in ((0, "#ff8a2e", 2.0, 0.82, 1.7, 0.0), (1, "#ffbe48", 2.4, 0.55, 1.15, 0.24), (2, "#fff0a8", 2.6, 0.3, 0.65, 0.42)):
        F = K.SB("wl_in_fl%d" % q)
        K.loft(F, [K.oval(0, 0, h * t, w * r, w * r * 0.5, 26) for t, r in [(j / 16, max(0.02, 1.9 * (j / 16 + 0.07) ** 0.55 * (1 - j / 16) ** 1.05)) for j in range(17)]], K.glow(c, e))
        for o in F.build(shadows=False):
            o.location = (hx, hy + 0.1 + d, 0.72)
            A.drive(o, "scale", "1+0.09*sin(frame*2*pi*%d/48+%.1f)" % (2 + q, q * 1.7), 2)
            A.drive(o, "rotation_euler", "0.07*sin(frame*2*pi*%d/48+%.1f)" % (1 + q, q), 1)
    for x, a in ((-0.45, 0.25), (0.45, -0.25)):
        K.capsule(B, (hx + x - 0.45, hy + 0.35, 0.62 + a * 0.4), (hx + x + 0.45, hy + 0.35, 0.62 - a * 0.4), 0.2, P("logw", "#7c4e34", 0.9), 18)
    # 탁자와 빵 (화면 오른쪽), 이불 덮인 짚 침대 (더 오른쪽 뒤)
    K.rbox("wl_in_tt", (-1.75, -9.0, 2.15), (2.5, 1.7, 0.22), P("in_tab", "#b07a4c", 0.8), bevel=0.07)
    for x in (-2.7, -0.8):
        for y in (-9.6, -8.4):
            K.capsule(B, (x, y, 0.3), (x, y, 2.1), 0.13, P("in_beam", "#6e4630", 0.9), 16)
    br, bl = P("bread", "#d8954e", 0.85), P("bread2", "#f0c07c", 0.85)
    for x, y, s in ((-2.2, -9.1, 0.5), (-1.3, -9.15, 0.5), (-1.75, -8.7, 0.46)):
        K.ball(B, (x, y, 2.24 + 0.28 * s), s, s * 0.85, s * 0.62, br, 28, 16)
        K.ball(B, (x, y + 0.1 * s, 2.24 + 0.56 * s), s * 0.62, s * 0.4, s * 0.4, bl, 24, 14)
    K.rbox("wl_in_bed", (-4.3, -10.0, 0.95), (2.5, 3.0, 1.1), P("straw", "#e2bc6a", 0.95), bevel=0.25, seg=4)
    for k in range(3):
        K.rbox("wl_in_q%d" % k, (-4.3, -9.7, 1.66 + 0.34 * k), (2.3 - 0.08 * k, 2.1 - 0.08 * k, 0.4), P("quilt%d" % k, ("#c85c5a", "#f0d8a8", "#5f8aa8")[k], 0.95), bevel=0.15, seg=4)
    B.build()
    e = 1.0 if state == "open" else 0.75
    L = A.lamp((hx, -9.3, 2.4), "#ff9e50", 420.0 * e, 0.7)
    L.data.specular_factor = 0.2
    A.lamp((-1.0, -7.0, 6.6), "#ffc27c", 420.0 * e, 1.0).data.specular_factor = 0.1
    if state == "ajar":                                                                     # 틈 바로 안쪽을 밝게
        A.lamp((-3.6, -6.2, 4.2), "#ffb050", 620.0, 0.6).data.specular_factor = 0.1
    K.spot((-0.6, -10.4, 5.4), (0.0, 1.8, 0.0) if state == "open" else (-2.4, 0.0, 0.0), 62.0, 5200.0 if state == "open" else 6400.0, "#ffb866", 0.35)


def build(rng, lk):
    rng = random.Random(3402)
    mode = lk.get("wl", "night")
    snow, day = mode == "snow", mode == "day"
    state = "open" if lk.get("open") else "ajar" if lk.get("ajar") else "closed"
    G = K.K
    G.grid_mesh("wl_ground", G.steps((-160, -30, 10), (-30, 30, 1.5), (30, 160, 10)), G.steps((-120, -20, 10), (-20, 80, 2.0), (80, 260, 15)), gz, ground_mat(mode))
    house(snow, state, rng)
    K.door(state)
    if state == "closed":
        sh = K.Shape()
        sh.prism(K.arch(K.HW + 0.2, 0.0, K.ZS), -3.75, -3.45, P("dark", "#2a1e22", 0.95, 0.02), 0.0)      # 문틈이 비치지 않게 뒤를 막음
        K.link(sh, "wl_shut")
    else:
        inside(state, rng)
    for s in (-1, 1):
        K.lantern(s * 3.95, not day, snow)
    K.pot(3.75, -1.5, 0.95, "#f59ab0", rng, snow)
    K.pot(-3.75, -1.5, 0.95, "#ffd0a0", rng, snow)
    K.pot(5.35, -1.55, 0.72, "#b69af0", rng, snow)
    K.ivy("wl_ivy", (((6.0, 0.2), (5.7, 2.2), (5.95, 4.4), (5.5, 6.6), (4.4, 8.1), (2.7, 8.9), (0.9, 9.35)), ((5.7, 3.4), (5.0, 4.6)), ((4.4, 8.1), (4.7, 9.3))), rng, snow)
    # ---------------- 앞쪽 돌담 (반대 샷), 옆 낮은 담
    st = [P("stn%d" % i, c, 0.95, 0.05) for i, c in enumerate(("#a7a6b4", "#9897a8", "#b5b2bc"))]
    B = K.SB("wl_fence")
    walls = (((-15.0, 27.0), (-3.4, 27.0)), ((3.4, 27.0), (15.0, 27.0)), ((-15.0, 3.0), (-15.0, 27.0)), ((15.0, 3.0), (15.0, 27.0)))
    for p0, p1 in walls:
        A.stone_wall(B, p0, p1, 1.9, 0.55, st, rng, 2.0, 0.95)
        if snow:
            L = math.dist(p0, p1)
            n = int(L / 1.5)
            for k in range(n + 1):
                t = k / n
                B_ = (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t, 1.98)
                K.ball(B, B_, 1.0, 0.95, 0.36, K.snow_mat(), 22, 12)
    for s in (-1, 1):
        K.stone(B, (s * 3.2, 27.0, 1.35), 0.7, 0.72, 1.4, st[2], 0.35)
        K.ball(B, (s * 3.2, 27.0, 2.95), 0.55, 0.55, 0.5, K.snow_mat() if snow else st[0], 24, 14)
    B.build()
    # ---------------- 앞쪽 마을 (내리막), 뒤쪽 나무와 언덕
    roofs = (("#c8685a", "#ba5c50"), ("#5c8c98", "#527e8c"), ("#d09a58", "#c08c4e"), ("#6d5f8e", "#625483"))
    walls = ("#e8d6bc", "#dcc4b0", "#d2d0d4", "#ecdcc4")
    if not day:
        roofs = tuple(tuple(c for c in r) for r in roofs)
    spots = ((-11.0, 45.0, 1.15, 0.25), (1.5, 52.0, 1.2, -0.08), (14.0, 47.0, 1.2, -0.3), (-24.0, 56.0, 1.3, 0.35), (26.0, 60.0, 1.35, -0.4), (-8.0, 68.0, 1.4, 0.1), (11.0, 72.0, 1.45, -0.15), (-30.0, 80.0, 1.6, 0.3), (32.0, 84.0, 1.6, -0.3), (0.0, 90.0, 1.7, 0.0))
    for k, (x, y, s, a) in enumerate(spots):
        K.cottage(x, y, gz(x, y), s, a, walls[k % 4], roofs[(k * 3 + k // 4) % 4], not day, snow, rng)
    T = []
    for k in range(3):
        T.append((A.fir(k + 5, snow)) if snow or k == 0 else A.puff_tree(k + 5, ("#5cae60", "#6cbc68", "#4f9e58"), "wl%d" % k))
    tr = ((-12.0, -8.0, 1.25), (12.5, -9.0, 1.3), (-17.5, -13.0, 1.5), (18.5, -14.0, 1.6), (-10.0, -19.0, 1.6), (9.0, -21.0, 1.7), (-24.0, -6.0, 1.4), (25.0, -5.0, 1.4), (-20.0, 14.0, 1.2), (21.0, 16.0, 1.25), (-21.0, 31.0, 1.2), (21.0, 32.0, 1.2),
          (-17.0, 62.0, 1.3), (19.0, 66.0, 1.3), (0.0, -26.0, 1.9), (-20.0, -26.0, 1.8), (21.0, -27.0, 1.9))
    for k in range(3):
        B = K.SB("wl_tree%d" % k)
        T[k](B)
        src = B.build()
        for j, (x, y, s) in enumerate(tr):
            if j % 3 == k:
                for o in src:
                    c = K.S._link(o.copy())
                    c.location, c.scale, c.rotation_euler = (x, y, gz(x, y) - 0.1), (s, s, s), (0, 0, 1.3 * j)
        for o in src:
            K.bpy.data.objects.remove(o)
    H = K.SB("wl_hills")
    hc = {"day": ("#86bf78", "#74b07c"), "night": ("#48589c", "#3c4a8c"), "snow": ("#c2cfec", "#aebde2")}[mode]
    hm = [P("hill_%s%d" % (mode, i), c, 0.95, 0.04) for i, c in enumerate(hc)]
    for x, y, rx, ry, rz, i in ((-60, -110, 60, 40, 30, 0), (55, -120, 66, 40, 36, 1), (0, -150, 80, 40, 44, 0), (-120, -60, 50, 60, 26, 1), (125, -50, 52, 60, 28, 0), (-70, 170, 80, 40, 24, 0), (75, 180, 86, 44, 30, 1), (0, 220, 120, 44, 40, 0)):
        K.ball(H, (x, y, -8.0), rx, ry, rz, hm[i], 48, 24)
    H.build(shadows=False)
    # ---------------- 하늘과 빛
    if mode == "night":
        A.heaven("night", rng, moon=(-150.0, 470.0, 44.0))
        R = K.SB("wl_stars_b")
        sm = A.sky_glow("wl_star", "#fff4c8", 1.5)
        for k in range(46):
            a, e = math.pi / 2 + rng.uniform(-1.0, 1.0), math.radians(rng.uniform(15, 52))
            G.star(R, (900 * math.cos(e) * math.cos(a), 900 * math.cos(e) * math.sin(a), 900 * math.sin(e)), rng.choice((5.0, 7.0, 10.0)), sm, rot=rng.uniform(-0.3, 0.3))
        R.build(shadows=False)
    f = {"night": ("#ffe2cc", 0.85), "snow": ("#ffe6d4", 0.7), "day": ("#fff2e2", 0.35)}[mode]
    G.front_fill(*f)
    b = {"night": ("#ffe0cc", 1.15), "snow": ("#ffe4d6", 0.9), "day": ("#eaf2ff", 0.8)}[mode]                 # 집 쪽에서 되비치는 빛 (반대 샷 얼굴)
    bk = K.S.sun(b[1], 24.0, 180.0, b[0], 20.0, False)
    bk.name, bk.data.specular_factor = "wl_back", 0.0

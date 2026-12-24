# -*- coding: utf-8 -*-
"""wl_square: 34편 언덕 위 돌마을 광장 (engine_ext 2026-12, 전부 직접 모델링, 오리지널, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 앞 무대 [-8..8, -4..18] 평평한 z=0 돌바닥, 비움.
- 이야기의 작은 돌집: 문 (0,-10), 폭 4.2 높이 7.0, 자물쇠 z 3.6, 돌계단 y -9.7..-8.6 높이 0.35.
- 화면 왼쪽 빵집 (10.4,-7.4), 화면 오른쪽 대장간 (-10.6,-7.2), 우물 (-6.2,-6.4), 등불 기둥.
- 뒤 언덕에 지붕 색이 다른 집들, 앞(+y 28 너머)에도 집들과 마을로 내려가는 길.
룩: wl_sq_day(기본) / wl_sq_night / wl_sq_snow.
"""
import math
import random

import sets as S
import wl_kita as K

P = K.P
DY = -10.0                                                                                       # 돌집 문 앞면


def ground(x, y):
    d = math.hypot(max(0.0, abs(x) - 19.0), max(0.0, -19.0 - y, y - 34.0))
    b = K.ss((-21.0 - y) / 40.0) * 9.0                                                            # 뒤는 언덕
    return b + 5.0 * K.ss(d / 60.0) * (1.0 if y < 20 else -1.6)


def ground_mat(winter):
    """둥글게 돌아 놓은 큰 판석 광장: 재질 안의 색만."""
    def mk(nm):
        n = K.Nodes(nm, 0.9, 0.08)
        y = n.math("SUBTRACT", n.y, 4.0)
        w = n.math("MULTIPLY", n.math("SUBTRACT", K.noise01(n, 0.35), 0.5), 0.5)
        r = n.math("ADD", n.math("SQRT", n.math("ADD", n.math("MULTIPLY", n.x, n.x), n.math("MULTIPLY", y, y))), w)
        r = n.math("MAXIMUM", r, 0.01)
        v = n.math("DIVIDE", r, 2.6)
        ring = n.math("FLOOR", v)
        cnt = n.math("ADD", n.math("MULTIPLY", ring, 5.0), 3.0)
        out = n.math("GREATER_THAN", ring, 0.5)                                                    # 한가운데는 둥근 돌 하나
        u = n.math("ADD", n.math("MULTIPLY", n.math("ADD", n.math("DIVIDE", n.math("ARCTAN2", y, n.x), 6.2831853), 0.5), cnt), n.math("MULTIPLY", w, 0.12))
        k = n.math("ADD", n.math("MULTIPLY", n.math("MULTIPLY", n.math("FLOOR", u), out), 2.0), n.math("MULTIPLY", ring, 3.0))
        c = ("#c3d0ea", "#cfdaf0", "#adc0e0", "#d8e4f6") if winter else ("#cdbfa8", "#dccfb8", "#c0b098", "#a8977f")
        col = n.mix(n.math("DIVIDE", n.math("FLOORED_MODULO", k, 5.0), 4.0), c[0], c[1])
        col = n.mix(n.math("MULTIPLY", K.noise01(n, 0.14), 0.45), col, c[2])
        for q, s, on in ((u, 3.0, out), (v, 2.6, n.math("GREATER_THAN", r, 1.0))):
            f = n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FLOORED_MODULO", q, 1.0), 0.5))
            col = n.mix(n.math("MULTIPLY", K.ramp01(n, f, 0.5 - 0.17 / s, 0.5 - 0.07 / s), n.math("MULTIPLY", on, 0.28 if winter else 0.6)), col, "#9db2d8" if winter else c[3])
        if winter:
            col = n.mix(K.ramp01(n, n.math("ADD", r, n.math("MULTIPLY", w, 6.0)), 9.0, 14.0), col, n.mix(0.5, n.blotch("#dbe7f8", "#c6d8f0", 0.10), n.blotch("#e0eafa", "#cedef4", 0.035)))
        else:
            gr = n.mix(0.5, n.blotch("#78b852", "#8cc85e", 0.12), n.blotch("#80be58", "#98d066", 0.045))
            col = n.mix(K.ramp01(n, n.math("ADD", r, n.math("MULTIPLY", w, 2.0)), 19.4, 19.9), col, gr)
        return n.done(col)
    return K.cached("wl_ground_" + ("w" if winter else "s"), mk)


def stonehouse(rng, winter, lit):
    """문이 이야기의 주인공인 작은 돌집."""
    W, H, RH, D, DW, DH = 4.1, 7.0, 4.6, 7.0, 2.1, 7.0
    ms = K.rocks("s", ("#a7a6b4", "#9897a8", "#b5b2bc"))
    B, F = K.SB("wl_stonehouse"), DY - 0.75
    slope = lambda u: H + RH * (1 - abs(u - W) / W)                                                # noqa: E731
    K.stone_wall(B, (-W, F), (W, F), H + RH, 0.5, ms, rng, 1.8, 1.05, skip=lambda u, z: (abs(u - W) < 2.9 and z < DH) or z > slope(u) - 0.1)
    for s in (-1, 1):
        K.stone_wall(B, (s * W, F), (s * W, F - D), H, 0.5, ms, rng, 2.2, 1.15)
    vs = P("arch", "#c9c0b6", 0.95, 0.05)                                                          # 문 둘레 아치돌
    for s in (-1, 1):
        for i in range(4):
            K.stone(B, (s * (DW + 0.50), DY - 0.35, 0.62 + 1.22 * i), 0.46, 0.55, 0.60, vs, 0.4)
    for i in range(9):
        a = math.pi * (i + 0.5) / 9
        c, r = (math.cos(a), math.sin(a)), DW + 0.55
        d = (c[0], 0.0, c[1])
        t = (-c[1], 0.0, c[0])
        rings = []
        for q, k in ((-0.46, 0.7), (-0.40, 0.92), (-0.2, 1.0), (0.24, 1.0), (0.44, 0.92), (0.50, 0.7)):
            rings.append([(d[0] * (r + q) + t[0] * k * 0.46 * u, DY - 0.35 + 0.56 * k * v, DH - DW + d[2] * (r + q) + t[2] * k * 0.46 * u) for u, v in ((1, -0.8), (1, 0.8), (0.8, 1), (-0.8, 1), (-1, 0.8), (-1, -0.8), (-0.8, -1), (0.8, -1))])
        K.loft(B, rings, vs)
    for k in range(4):
        K.stone(B, (-2.2, F - 3.4, H + 2.6 + 0.8 * k), 0.68, 0.64, 0.44, ms[k % 3], 0.45)
    if winter:
        K.stone(B, (-2.2, F - 3.4, H + 5.6), 0.64, 0.6, 0.26, K.snow_mat(), 0.55)
    K.heart_lock(B, -1.2, DY + 0.24, 3.5, 0.62)                                                    # wl_door 와 같은 자리 (화면 오른쪽)
    K.disc(B, (0.0, DY - 0.45, H + 1.95), (0, 1, 0), 0.62, 0.32, K.glow("#ffcf7c", 1.15) if lit else P("glass", "#8ccaea", 0.25, 0.45))
    K.hoop(B, (0.0, DY - 0.12, H + 1.95), (0, 1, 0), 0.78, 0.22, vs)
    B.build()
    sh = K.Shape()
    sh.prism([(-W + 0.05, 0.0), (W - 0.05, 0.0), (W - 0.05, H + 0.42), (0, H + RH + 0.42), (-W + 0.05, H + 0.42)], F - D, F + 0.22, P("mortar", "#85839a", 0.95, 0.03), 0.0)
    for s in (-1, 1):                                                                             # 처마 밑판: 지붕과 벽 사이로 뒷집이 비치지 않게
        q = [(s * (W - 0.1), H - 0.95), (s * (W + 1.0), H - 0.74), (s * (W - 0.1), H + 0.48)]
        sh.prism(q if s > 0 else q[::-1], F - D - 0.35, DY + 0.35, P("soffit", "#4d4468", 0.95, 0.03), 0.0)
    sh.prism(K.arch(DW + 0.05, DH + 0.05), F, DY - 0.22, P("doorin", "#54371f", 0.9), 0.0)
    n = 5                                                                                          # 두꺼운 참나무 널
    for i in range(n):
        a, b = -DW + 2 * DW * i / n + 0.03, -DW + 2 * DW * (i + 1) / n - 0.03
        top = [(b + (a - b) * k / 6, DH - DW + math.sqrt(max(0.0, DW * DW - (b + (a - b) * k / 6) ** 2))) for k in range(7)]
        sh.prism([(a, 0.1), (b, 0.1)] + top, DY - 0.35, DY, P("oak%d" % (i % 2), (K.OAK, "#7d502d")[i % 2], 0.8), 0.05)
    ir = P("iron", K.IRON, 0.5, 0.35)
    for z in (1.45, 5.0):                                                                          # 무쇠 띠 두 줄
        sh.prism([(2.0, z - 0.23), (2.0, z + 0.23), (-1.3, z + 0.23), (-1.56, z + 0.36), (-1.84, z), (-1.56, z - 0.36), (-1.3, z - 0.23)], DY - 0.2, DY + 0.14, ir, 0.05)      # 끝이 화살촉 모양
        for x in (1.65, 0.45, -0.75):
            sh.sphere((x, DY + 0.16, z), 0.14, ir)
    sh.prism([(-1.2 + 0.40 * math.cos(K.TAU * k / 28), 4.34 + 0.40 * math.sin(K.TAU * k / 28)) for k in range(28)], DY - 0.2, DY + 0.23, ir, 0.05)      # 둥근 걸쇠판
    st = P("step", "#b9b2ae", 0.95, 0.05)
    sh.prism([(-2.9, 0.0), (2.9, 0.0), (2.9, 0.35), (-2.9, 0.35)], DY + 0.32, DY + 1.45, st, 0.10)
    K.gable_roof(sh, W + 1.1, H - 1.1 * RH / W + 0.35, RH * (1 + 1.1 / W), F - D - 0.6, DY + 0.75, ("#6d5f8e", "#625483"), 6, snow=winter)
    K.link(sh, "wl_stoneroof")
    B = K.SB("wl_doorlamp")                                                                       # 문 양옆 등불
    for s in (-1, 1):
        K.log(B, (s * 3.5, DY - 0.5, 6.35), (s * 3.5, DY + 0.95, 6.35), 0.11, ir)
        K.disc(B, (s * 3.5, DY - 0.42, 6.35), (0, 1, 0), 0.3, 0.32, ir)
        K.hang_lantern(s * 3.5, DY + 0.75, 5.25, 6.35, 90.0 if lit else 0.0, r=0.40, lit=lit)
    B.build()
    # 담쟁이와 화분
    B = K.SB("wl_ivy")
    lf = [P("ivy%d" % i, c, 0.95, 0.04) for i, c in enumerate(("#4f9a56", "#5dac60", "#438a4e"))]
    for i in range(22):
        t = i / 21.0
        x, z = 3.45 + 0.42 * math.sin(4.3 * t + 0.4) + rng.uniform(-0.15, 0.25), 0.4 + 7.0 * t
        K.ball(B, (x, DY - 0.18 + rng.uniform(0, 0.12), z), 0.42, 0.26, 0.38, lf[i % 3], 16, 9)
        if i < 16 and i % 2 == 0:
            K.ball(B, (x - 0.55, DY - 0.2, z + 0.15), 0.32, 0.22, 0.30, lf[(i + 1) % 3], 14, 8)
    for i in range(11):                                                                            # 아치 위로 넘어가는 덩굴
        a = 0.62 + 0.75 * i / 10.0
        K.ball(B, (3.62 * math.cos(a), DY - 0.16 + rng.uniform(0, 0.1), DH - DW + 3.55 * math.sin(a) + rng.uniform(-0.1, 0.12)), 0.38, 0.26, 0.34, lf[i % 3], 16, 9)
    pot = P("pot", "#c87850", 0.85)
    for x, c in ((3.35, "ff8a7a"), (-3.45, "ffd860")):
        y = DY + 0.85
        K.loft(B, [K.oval(x, y, z, r, r, 26) for z, r in ((0.0, 0.42), (0.75, 0.60), (0.78, 0.70), (1.0, 0.70), (1.02, 0.55))], pot)
        if winter:
            K.ball(B, (x, y, 1.05), 0.60, 0.60, 0.42, K.snow_mat(), 24, 12)
            continue
        for k in range(6):
            a = K.TAU * k / 6
            K.ball(B, (x + 0.36 * math.cos(a), y + 0.36 * math.sin(a), 1.2 + 0.1 * (k % 2)), 0.32, 0.32, 0.30, lf[k % 3], 16, 9)
            K.ball(B, (x + 0.42 * math.cos(a), y + 0.42 * math.sin(a) + 0.1, 1.46 + 0.12 * (k % 2)), 0.19, 0.19, 0.17, P("petal_" + c, "#" + c, 0.8), 14, 8)
    B.build()


def bakery(rng, winter, lit):
    x, y, yaw = 10.4, -7.4, 0.62
    K.house("bake", x, y, yaw, 3.8, 3.4, 6.2, ("#e08a52", "#d47c46"), "#fbe6c0", "#c65a48", rng, winter=winter, lit=lit)
    c, B = P("crust", "#d08a48", 0.8), K.SB("wl_breadsign")
    wd = P("timber", "#80583f", 0.85)
    bx, bz, d = -2.9, 5.3, 3.4                                                                       # 빵 모양 간판 (글자 없음)
    K.log(B, (bx, d - 0.2, bz + 1.35), (bx, d + 1.5, bz + 1.35), 0.13, wd)
    K.log(B, (bx - 0.95, d + 1.3, bz + 1.3), (bx + 0.95, d + 1.3, bz + 1.3), 0.12, wd)
    for s in (-1, 1):
        K.cyl(B, (bx + s * 0.62, d + 1.3, bz + 0.3), (0, 0, 1), 0.07, 0.95, P("iron", K.IRON, 0.5, 0.35), sides=12)
    K.ball(B, (bx, d + 1.3, bz), 1.2, 0.42, 0.66, c, 32, 18)
    for k in (-0.6, 0.0, 0.6):                                                                       # 빵 위의 칼집 (비스듬히)
        for s in (-1, 1):
            K.loft(B, [K.rnd(bx + k + 0.26 * u, d + 1.3 + s * (0.42 * math.sqrt(1 - ((k + 0.26 * u) / 1.2) ** 2 - (0.36 * u / 0.66) ** 2) - 0.03), bz + 0.36 * u, 0.13 * math.sqrt(1.02 - u * u), 14) for u in (-1.0, -0.9, -0.6, -0.2, 0.2, 0.6, 0.9, 1.0)], P("crumb", "#f6d8a0", 0.9))
    for k in range(4):                                                                               # 창가의 둥근 빵
        K.ball(B, (-0.45 * 3.8 - 0.75 + 0.5 * k, d + 0.42, 1.98), 0.25, 0.22, 0.17, c, 18, 10)
    K.place(B.build(), x, y, yaw)
    sh = K.Shape()                                                                                   # 굵은 줄무늬 차양
    for k in range(6):
        x0 = -3.5 + 0.62 * k
        for i in range(1):
            sh.prism([(x0, 4.05), (x0 + 0.60, 4.05), (x0 + 0.60, 4.35), (x0, 4.35)], 3.3, 4.75, P("awn%d" % (k % 2), ("#d8604e", "#fff0d8")[k % 2], 0.9), 0.08)
    K.link(sh, "wl_awning", x, y, yaw)
    return K.at(x, y, yaw, 0.55 * 3.8, -0.3 * 3.4)


def smithy(rng, winter, lit):
    """앞이 트인 대장간: 돌기둥, 화덕 불빛, 모루."""
    x, y, yaw, W, D, H, RH = -10.6, -7.2, -0.62, 3.9, 3.2, 6.0, 4.0
    ms, B, sh = K.rocks("f", ("#7f7c8c", "#72707f", "#8c8998")), K.SB("wl_smithy"), K.Shape()
    for s in (-1, 1):
        K.stone_wall(B, (s * W, -D), (s * W, D), H, 0.42, ms, rng, 2.0, 1.1)
        for k in range(5):
            K.stone(B, (s * (W - 0.05), D + 0.1, 0.6 + 1.18 * k), 0.62, 0.58, 0.62, ms[(k + (s > 0)) % 3], 0.42)
    K.stone_wall(B, (-W, -D), (W, -D), H, 0.42, ms, rng, 2.0, 1.1)
    tb = P("timber", "#80583f", 0.85)
    K.log(B, (-W - 0.9, D + 0.15, H + 0.05), (W + 0.9, D + 0.15, H + 0.05), 0.42, tb, P("logend", "#d9b488", 0.85))
    for k in range(4):
        K.stone(B, (1.9, -1.4, H + 2.2 + 0.85 * k), 0.8, 0.74, 0.47, ms[k % 3], 0.45)
    if winter:
        K.stone(B, (1.9, -1.4, H + 5.4), 0.76, 0.7, 0.26, K.snow_mat(), 0.55)
    for i, (dx, dz, r) in enumerate(((-0.5, 0.0, 0.34), (0.05, 0.1, 0.42), (0.55, 0.0, 0.33), (-0.2, 0.3, 0.3), (0.32, 0.32, 0.28))):      # 화덕 불
        K.ball(B, (1.7 + dx, -0.6, 2.05 + dz), r, r, r, K.glow(("#ff9a3c", "#ffc454")[i % 2], 1.5), 18, 10)
    an = P("anvil", "#565a6c", 0.4, 0.4)                                                              # 모루
    K.cyl(B, (-1.5, 1.4, 0.0), (0, 0, 1), 0.62, 1.1, tb, sides=22)
    K.loft(B, [K.oval(-1.5, 1.4, z, a, b, 24) for z, a, b in ((1.05, 0.55, 0.4), (1.3, 0.36, 0.28), (1.55, 0.42, 0.3), (1.65, 0.85, 0.4), (2.0, 0.9, 0.42), (2.04, 0.8, 0.36))], an)
    K.cyl(B, (-2.2, 1.4, 1.86), (-1, 0, 0.12), 0.24, 0.9, an, sides=18, r1=0.06)
    K.place(B.build(), x, y, yaw)
    sh.prism([(-W + 0.1, 0.0), (W - 0.1, 0.0), (W - 0.1, H + 0.35), (-W + 0.1, H + 0.35)], -D, -D + 0.62, P("sdark", "#5c4c54", 0.95, 0.03), 0.0)
    sh.prism([(-W, H + 0.1), (W, H + 0.1), (0, H + RH)], D - 0.25, D + 0.15, P("gabin2", "#a4805c", 0.85), 0.0)
    sh.prism([(-W, H + 0.1), (W, H + 0.1), (0, H + RH)], -D - 0.1, -D + 0.3, P("gabin2", "#a4805c", 0.85), 0.0)
    sh.prism([(0.6, 0.0), (2.8, 0.0), (2.8, 1.75), (0.6, 1.75)], -2.5, 0.2, P("forge", "#8a6a62", 0.95, 0.04), 0.12)
    sh.prism([(0.5, 3.6), (2.9, 3.6), (2.4, H + 0.6), (1.0, H + 0.6)], -2.5, 0.0, P("hood", "#6a6070", 0.8, 0.1), 0.08)
    K.gable_roof(sh, W + 1.1, H - 1.1 * RH / W + 0.32, RH * (1 + 1.1 / W), -D - 0.7, D + 1.1, ("#5c86a0", "#507a94"), 5, snow=winter)
    K.link(sh, "wl_smithroof", x, y, yaw)
    fx, fy = K.at(x, y, yaw, 1.3, 1.6)
    K.lamp((fx, fy, 3.0), "#ff9a4c", 380.0 if lit else 200.0, 0.8)
    return K.at(x, y, yaw, 1.9, -1.4)


def well(winter):
    x, y = -6.2, -6.4
    ms, B, sh, tb = K.rocks("w", ("#a7a6b4", "#9897a8", "#b5b2bc")), K.SB("wl_well"), K.Shape(), P("timber", "#80583f", 0.85)
    for r in range(3):
        for k in range(9):
            a = K.TAU * (k + 0.5 * (r % 2)) / 9
            K.stone(B, (x + 1.15 * math.cos(a), y + 1.15 * math.sin(a), 0.3 + 0.55 * r), 0.27, 0.42, 0.30, ms[(k + r) % 3], 0.5, a)
    K.cyl(B, (x, y, 0.0), (0, 0, 1), 1.0, 1.15, P("wellwater", "#4a78b0", 0.3, 0.4), sides=30)
    for s in (-1, 1):
        K.log(B, (x + s * 1.2, y, 0.0), (x + s * 1.2, y, 4.5), 0.17, tb)
    K.log(B, (x - 1.55, y, 3.3), (x + 1.55, y, 3.3), 0.14, tb, P("logend", "#d9b488", 0.85))
    K.cyl(B, (x, y, 2.5), (0, 0, 1), 0.07, 0.8, P("cord", "#d8c09a", 0.9), sides=10)
    K.loft(B, [K.oval(x, y, z, r, r, 24) for z, r in ((1.75, 0.34), (2.4, 0.44), (2.5, 0.44), (2.5, 0.36))], P("bucket", "#a87850", 0.85))
    if winter:
        for k in range(9):
            a = K.TAU * k / 9
            K.stone(B, (x + 1.17 * math.cos(a), y + 1.17 * math.sin(a), 1.76), 0.33, 0.48, 0.2, K.snow_mat(), 0.55, a)
    B.build()
    K.gable_roof(sh, 1.9, 4.2, 1.35, -0.95, 0.95, ("#c8685a", "#ba5c50"), 3, 0.22)
    K.link(sh, "wl_wellroof", x, y)
    if winter:
        B = K.SB("wl_wellsnow")
        for s in (-1, 1):
            K.loft(B, [[(x + s * (0.1 + 1.75 * t), y + 1.0 * v, 5.78 - 1.24 * t + u) for v, u in ((-1, 0.0), (-0.96, 0.22), (-0.7, 0.34), (0.7, 0.34), (0.96, 0.22), (1, 0.0))] for t in (0.0, 0.3, 0.7, 0.95, 1.05)], K.snow_mat())
        K.ball(B, (x, y, 5.98), 0.42, 1.02, 0.3, K.snow_mat(), 24, 14)
        B.build()


def flakes(rng):
    """먼 뒤쪽에만 내리는 큰 눈송이 (불투명). 네 송이가 한 줄, 48프레임마다 같은 그림."""
    m = K.sky_glow("wl_flakem", "#e6ecfc", 0.95)
    cols = [(rng.uniform(-10, 10), rng.uniform(-24, -20), 0.12) for _ in range(8)] + [(s * rng.uniform(5.4, 6.4), -9.6 + 0.8 * k, 0.09) for k in range(2) for s in (-1, 1)] + [(rng.uniform(-12, 12), rng.uniform(22, 25), 0.10) for _ in range(9)]
    for i, (x, y, r) in enumerate(cols):
        B, p = K.SB("wl_snowf%d" % i), rng.random()
        K.ball(B, (0, 0, 0), r, r, r, m, 16, 10)
        ob = B.build(shadows=False)[0]
        for k in range(4):
            o = ob if k == 0 else S._link(ob.copy())
            o.visible_shadow = False
            o.location[1] = y
            K.drive(o, "location", "19.5-20.5*fmod(frame/192+%.4f,1)" % (1.0 + (p + k) / 4.0 % 1.0), 2)
            K.drive(o, "location", "%.3f+0.35*sin(frame*2*pi/48+%.3f)" % (x, 6.28 * p), 0)


def build(rng, lk):
    rng = random.Random(3401)
    mode = lk.get("square", "day")
    winter, lit = mode == "snow", mode != "day"
    K.grid_mesh("wl_ground", K.steps((-110, -20, 3.0), (-20, 20, 4.0), (20, 110, 3.0)), K.steps((-120, -21, 3.0), (-21, 34, 5.0), (34, 130, 3.0)), ground, ground_mat(winter))
    stonehouse(rng, winter, lit)
    ch = [bakery(rng, winter, lit), smithy(rng, winter, lit)]
    well(winter)
    # ---------------- 둘레 집들: 뒤 언덕, 옆, 앞
    RF = (("#d8705c", "#ca624f"), ("#4f9c90", "#458f83"), ("#e6b04c", "#d9a23e"), ("#7a6aa8", "#6d5e9a"), ("#5c86a0", "#507a94"), ("#b86a86", "#a85d78"))
    WL, SH = ("#f8ecd2", "#f6dcc4", "#e8ecdc", "#f4e4b8", "#dfe6ee"), ("#4f8c7c", "#c65a48", "#5a78a8", "#b98a3e")
    PI = math.pi
    for i, (x, y, a, w, d, h) in enumerate(((7.4, -26.5, 0.12, 3.6, 3.0, 7.4), (-7.2, -25.6, -0.14, 3.4, 3.0, 6.0), (-15.4, -20.0, -0.4, 3.6, 3.0, 7.6), (16.2, -19.0, 0.4, 3.5, 3.0, 6.2), (0.4, -36.5, 0.0, 3.6, 3.0, 7.4), (-13.0, -37.5, -0.15, 3.6, 3.0, 7.2), (13.4, -38.5, 0.15, 3.6, 3.0, 7.6),
                                                 (15.6, 5.0, PI / 2 + 0.1, 3.5, 3.0, 7.2), (-15.8, 4.0, -PI / 2 - 0.1, 3.6, 3.0, 6.2), (15.4, 16.4, PI / 2 + 0.3, 3.4, 3.0, 6.0), (-15.4, 15.6, -PI / 2 - 0.3, 3.5, 3.0, 7.4),
                                                 (8.2, 30.0, PI - 0.16, 3.7, 3.0, 7.4), (-8.4, 29.6, PI + 0.18, 3.6, 3.0, 6.0), (1.6, 52.0, PI, 3.6, 3.0, 6.2), (-11.0, 58.0, PI + 0.1, 3.6, 3.0, 7.4), (13.0, 60.0, PI - 0.1, 3.6, 3.0, 7.2))):
        K.house("%02d" % i, x, y, a, w, d, h, RF[i % 6], WL[i % 5], SH[i % 4], rng, z=ground(x, y) - 0.05, winter=winter, lit=lit)
    if lit:
        for x, y, z, e in ((8.2, -2.6, 3.4, 260.0), (12.2, 5.0, 3.6, 170.0), (-12.4, 4.0, 3.6, 170.0), (7.4, 25.6, 3.6, 220.0), (-7.6, 25.4, 3.6, 220.0), (0.0, -6.8, 4.6, 200.0)):
            K.lamp((x, y, z), "#ffbe74", e, 1.2)
    # ---------------- 등불 기둥
    wd = P("timber", "#80583f", 0.85)
    for x, y, s, e in ((5.7, -6.6, -1, 300.0), (-9.6, 9.4, 1, 200.0), (9.6, 10.6, -1, 200.0), (-4.2, 25.0, -1, 200.0)):
        B = K.SB("wl_post")
        K.log(B, (x, y, -0.3), (x, y, 6.0), 0.22, P("iron", K.IRON, 0.5, 0.35))
        K.log(B, (x - 0.35 * s, y, 5.65), (x + 1.5 * s, y, 5.65), 0.14, P("iron", K.IRON, 0.5, 0.35))
        K.loft(B, [K.oval(x, y, z, r, r, 24) for z, r in ((-0.1, 0.55), (0.3, 0.52), (0.5, 0.3), (0.55, 0.2))], P("iron", K.IRON, 0.5, 0.35))
        if winter:
            K.ball(B, (x, y, 6.1), 0.34, 0.34, 0.24, K.snow_mat(), 22, 12)
        B.build()
        K.hang_lantern(x + 1.05 * s, y, 4.6, 5.6, e if lit else 0.0, r=0.44, lit=lit)
    # ---------------- 나무, 꽃, 눈 더미
    fr = [K.Stamp("wl_fir%d" % i, K.fir(20 + i, winter)) for i in range(2)]
    for i, (x, y, s) in enumerate(((-2.8, -27.0, 0.9), (3.4, -29.5, 1.0), (-19.5, -29.0, 1.2), (20.5, -29.0, 1.2), (-6.0, -44.0, 1.2), (7.0, -46.0, 1.3), (21.0, -8.0, 1.1), (-21.0, -7.0, 1.2), (20.6, 24.0, 1.1), (-20.4, 25.0, 1.1), (14.6, 34.0, 1.1), (-14.8, 34.0, 1.2), (8.6, 46.0, 1.1), (-6.4, 47.0, 1.2))):
        fr[i % 2].place(x, y, ground(x, y) - 0.1, s, rng.uniform(0, 6.28), sway=(0.35, i * 1.3))
    for q in fr:
        q.close()
    if winter:
        B = K.SB("wl_drifts")
        for x, y, a, b, h in ((4.6, -9.6, 1.0, 0.8, 0.6), (-4.7, -9.4, 0.9, 0.8, 0.55), (6.6, -7.6, 1.2, 0.8, 0.5), (-8.2, -5.4, 1.0, 0.8, 0.45), (11.0, 0.8, 1.1, 1.9, 0.7), (-11.2, 0.0, 1.1, 1.9, 0.7), (11.2, 10.8, 1.1, 2.0, 0.7), (-11.4, 11.0, 1.1, 1.9, 0.7), (4.4, 24.4, 1.8, 1.0, 0.7), (-6.4, 25.2, 1.9, 1.0, 0.6)):
            K.drift(B, x, y, 0, a, b, h)
        B.build()
        flakes(rng)
    else:
        fl = [K.Stamp("wl_fl%d" % i, K.blooms(c, i)) for i, c in enumerate(("#ffd860", "#fffaf0", "#b8a4f0", "#ff9c8a"))]
        for i, (x, y) in enumerate(((6.4, -8.6), (-5.0, -8.8), (5.0, -9.4), (-8.4, -4.8), (11.4, 0.6), (-11.4, 0.0), (11.6, 9.0), (-11.6, 8.6), (11.4, 12.6), (-11.4, 12.0), (4.6, 25.4), (-3.4, 26.0), (11.8, 21.0), (-11.6, 21.0))):
            fl[i % 4].place(x, y, 0.0, rng.uniform(0.95, 1.2), rng.uniform(-0.4, 0.4), sway=(1.4, i * 0.9))
        for q in fl:
            q.close()
    # ---------------- 산, 하늘
    cs = {"day": ("#7abc68", "#80ba8c", "#94c4bc", "#aed0dc"), "night": ("#46529c", "#4c56a4", "#545cac", "#5c62b2"), "snow": ("#8c9acc", "#7e8cc2", "#7884be", "#828cc4")}[mode]
    for b in (1.0, -1.0):
        for i, (y, h, a, s) in enumerate(((-150, 24, 8, 1.3), (-225, 48, 18, 2.9), (-315, 82, 28, 4.4), (-430, 120, 42, 0.7))):
            K.ridge("wl_ridge%d%d" % (i, b > 0), y * b, h - (14 if b < 0 else 0), a, s + (0.0 if b > 0 else 2.2), P("ridge%s%d" % (mode, i), cs[i], 0.95, 0.03), depth=90.0)
    top, low = {"day": ("#ffffff", "#cfe2f2"), "night": ("#6468b4", "#444a94"), "snow": ("#8088c0", "#5c68a8")}[mode]
    cm, G = K.cloud_mat("wl_cl_" + mode, top, low), K.SB("wl_clouds")
    for x, y, z, s in ((-200, -1000, 520, 56), (190, -1040, 470, 54), (-240, 1000, 400, 62), (200, 1000, 480, 62), (900, 80, 420, 80), (-900, 40, 400, 80)):
        K.cloud(G, x * 0.62, y * 0.62, z * 0.62, s * 0.62, cm, rng)
    G.build(shadows=False)
    if mode == "night":
        K.heaven("night", rng, moon=(-130.0, 420.0, 44.0))
    sm = K.cloud_mat("wl_smoke_" + mode, {"day": "#ffffff", "night": "#8a8cc8", "snow": "#a0a6d4"}[mode], {"day": "#dfe6ee", "night": "#6468aa", "snow": "#7c84bc"}[mode])
    for i, (x, y) in enumerate(ch):
        K.smoke(x, y, (10.6, 11.6)[i], sm, 0.85)
    K.front_fill(*{"day": ("#fff6e4", 0.36), "night": ("#ffe9da", 0.80), "snow": ("#ffe6d4", 0.80)}[mode])
    b = S.sun(0.7, 24.0, 180.0, {"day": "#eef4ff", "night": "#a8a8ff", "snow": "#a8b4ff"}[mode], 20.0, False)
    b.name, b.data.specular_factor = "wl_back", 0.0

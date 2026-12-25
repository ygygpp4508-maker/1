# -*- coding: utf-8 -*-
"""lg_alley: 35편 비 젖은 네온 골목과 국숫집 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 골목 벽 x ±7, 뒤로 y -32 까지 뻗고 그 너머에 거대한 네온 도시와 전광판 셋. 앞쪽(+y)도 y 60 까지 거리.
- 화면 오른쪽: 붉은 천막 국숫집 x -6.35..-1.15, y -4.75..1.4. 계산대 앞면 y 0.48, 윗면 z 2.55. 주인 자리 (-3.0, -1.0). 의자 (-5.35 / -4.05 / -1.95, 1.25) 앉는 면 z 1.54.
- 화면 왼쪽: 뽑기 기계 (3.1, -1.9), 자판기 (5.6, -1.9). 상자 더미 (5.9, 1.2) 둘레, 고양이 자리 (2.2, 2.0).
- 앞 무대 [-6..6, 0..18] (국숫집 의자가 있는 x < -1.4, y < 1.8 과 상자 x > 5, y < 2.2 만 빼고 비어 있음).
룩: lg_al_night / lg_al_red / lg_al_off.
"""
import math
import random

import lg_kitb as K

A, P = K.A, K.P


def ground_mat(mode):
    """젖은 큰 돌판 바닥. 네온이 비치고, 빛 웅덩이 색을 옅게 칠해 둠."""
    base = {"night": ("#454c88", "#525896", "#383e78"), "red": ("#5a3a68", "#664070", "#4a2e58"), "off": ("#46548e", "#52609a", "#3a477e")}[mode]
    n = K.Nodes("lg_ground_" + mode, 0.2, 0.6)
    w, h, gap = 3.5, 3.2, 0.16
    v = n.math("DIVIDE", n.y, h)
    row = n.math("FLOOR", v)
    u = n.math("ADD", n.math("DIVIDE", n.x, w), n.math("MULTIPLY", n.math("FLOORED_MODULO", row, 2.0), 0.5))
    k = n.math("ADD", n.math("MULTIPLY", n.math("FLOOR", u), 2.0), n.math("MULTIPLY", row, 3.0))
    col = n.mix(n.math("LESS_THAN", n.math("FLOORED_MODULO", k, 5.0), 1.5), base[0], base[1])
    for q, s in ((u, w), (v, h)):
        f = n.math("ABSOLUTE", n.math("SUBTRACT", n.math("FLOORED_MODULO", q, 1.0), 0.5))
        col = n.mix(K.ramp01(n, f, 0.5 - gap / s / 2 - 0.05 / s, 0.5 - gap / s / 2 + 0.05 / s), col, base[2])
    if mode != "off":
        blobs = ((-3.2, 3.6, 4.6, 3.6, "#ff8a4a", 0.6), (3.6, 1.6, 4.4, 3.4, "#e84ac0", 0.55), (0.4, -9.0, 5.5, 7.0, "#2cb8dc", 0.55), (4.8, 11.0, 4.6, 5.0, "#2cb8dc", 0.5), (-4.8, 13.5, 4.8, 5.0, "#b048d8", 0.5), (0.0, 30.0, 6.0, 9.0, "#e84ac0", 0.45))
        for x, y, rx, ry, c, a in blobs:
            dx, dy = n.math("DIVIDE", n.math("SUBTRACT", n.x, x), rx), n.math("DIVIDE", n.math("SUBTRACT", n.y, y), ry)
            d = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", dx, dx), n.math("MULTIPLY", dy, dy)))
            col = n.mix(n.math("MULTIPLY", K.ramp01(n, d, 1.0, 0.1), a), col, c if mode == "night" else "#e03048")
    return n.done(col)


def build(rng, lk):
    rng = random.Random(3502)
    mode = lk.get("lg", "night")
    K.MODE[0] = mode
    CY, MG, LM, AM, VI = K.CY, K.MG, K.LM, K.AM, K.VI
    G = K.K
    G.grid_mesh("lg_ground", G.steps((-120, -8, 28), (-8, 8, 4), (8, 120, 28)), G.steps((-160, -40, 20), (-40, 64, 4), (64, 200, 17)), lambda x, y: 0.0, ground_mat(mode))
    sh = K.Shape()
    for s in (-1, 1):                                                                       # 길가 턱과 빛 띠
        a, b = sorted((s * 6.55, s * 7.4))
        sh.prism(K.rect(a, b, -0.3, 0.3), -32.0, 60.0, P("curb", "#565c98", 0.7, 0.2), 0.07)
        a, b = sorted((s * 6.42, s * 6.62))
        sh.prism(K.rect(a, b, 0.02, 0.2), -31.5, 59.5, K.neon(CY if s > 0 else MG, 1.2), 0.0)
    # ---------------- 골목 옆 건물 (앞뒤 모두)
    for k, (s, xw, y0, y1, h) in enumerate(((1, 7.0, -32.0, -16.0, 21.0), (1, 7.3, -16.0, -2.5, 15.5), (1, 7.0, -2.5, 13.5, 19.5), (1, 7.4, 13.5, 28.0, 15.5), (1, 7.0, 28.0, 44.0, 20.0), (1, 7.3, 44.0, 60.0, 16.0),
                                            (-1, 7.0, -32.0, -18.0, 17.0), (-1, 7.4, -18.0, -5.5, 20.5), (-1, 7.0, -5.5, 10.0, 15.5), (-1, 7.3, 10.0, 26.0, 20.0), (-1, 7.0, 26.0, 42.0, 16.0), (-1, 7.4, 42.0, 60.0, 21.0))):
        K.side(sh, s, xw, y0, y1, h, k + (k > 5))
    K.awning(sh, 1, 7.0, 5.5, 5.0, "#4aa8b8", "#ffe6c0")
    K.awning(sh, -1, 7.3, 18.0, 5.0, "#8a6cc8", "#ffe6c0")
    K.awning(sh, 1, 7.3, 35.0, 5.0, "#d8607c", "#ffe6c0")
    K.link(sh, "lg_street")
    # ---------------- 간판
    K.sign(-3.3, -0.2, 9.3, 1.35, "bowl", (AM, "#ffe9b0", MG), 0.12, True, MG, 1.05)
    sh = K.Shape()
    for x in (-4.4, -2.2):
        sh.prism(K.rect(x - 0.16, x + 0.16, 7.1, 7.9), -0.8, -0.5, P("panel", "#2b2f58", 0.6, 0.25), 0.03)
    for s, y, z in ((1, -9.0, 9.6), (-1, -13.0, 11.6), (1, -21.0, 17.6), (-1, 7.0, 10.4), (1, 9.5, 10.0), (1, 22.0, 10.0), (-1, 30.0, 10.4)):      # 벽에서 뻗은 팔
        a, b = sorted((s * 5.6, s * 7.6))
        sh.prism(K.rect(a, b, z - 0.16, z + 0.16), y - 0.6 if y < 20 else y - 0.4, y - 0.36 if y < 20 else y - 0.16, P("cord", "#2c2f58", 0.8), 0.03)
    K.link(sh, "lg_arms")
    K.sign(5.0, -9.0, 9.6, 1.25, "fish", (CY, "#ffe9b0"), 0.12, True, None)
    K.sign(-5.2, -13.0, 11.6, 1.2, "star", (AM,), 0.12, True, VI)
    K.sign(5.0, -21.0, 17.6, 1.3, "moon", (LM, AM), 0.13, True, None)
    K.sign(-5.3, 7.0, 10.4, 1.05, "cat", (MG, "#ffe9b0"), 0.1, True, None)
    K.sign(5.4, 9.5, 10.0, 1.05, "planet", (VI, LM), 0.1, True, None)
    K.garland(-6.5, 14.6)
    K.garland(-16.0, 13.4, cols=(MG, AM, LM))
    K.garland(17.0, 13.6, cols=(CY, AM, MG))
    K.garland(34.0, 13.6)
    K.noodle_shop()
    K.machine_claw(3.1, -1.9)
    K.machine_vend(5.65, -1.9)
    for x, y, z, s, a, c in ((5.75, 0.55, 0.0, 1.5, 0.1, "#c8763c"), (6.0, 2.0, 0.0, 1.15, -0.2, "#4a8cb0"), (5.8, 0.6, 1.5, 1.1, 0.35, "#b85a80")):
        K.crate(x, y, z, s, a, c)
    # ---------------- 먼 도시 (뒤, 앞)
    sh = K.Shape()
    k = 0
    for y, xs in ((-52, (-34, -23, 23, 34)), (-66, (-40, -28, -15.5, 15.5, 28, 41)), (-84, (-48, -34, -21, -7.5, 8.5, 21, 35, 49)), (-112, (-62, -44, -28, 27, 44, 62))):
        for x in xs:
            k += 1
            h = {-52: 24, -66: 34, -84: 44, -112: 58}[y] + rng.uniform(-6, 7)
            K.tower(sh, x, y, rng.uniform(8.0, 10.5), 8.0, h, k + int(-y) % 3)
    K.tower(sh, -1.5, -120.0, 15.0, 12.0, 72.0, 6)                                              # 가운데 큰 탑
    for y, xs in ((78, (-20, -9, 3, 14, 25)), (100, (-32, -17, -3, 11, 27))):
        for x in xs:
            k += 1
            K.tower(sh, x, y, rng.uniform(8.0, 10.0), 8.0, {78: 22, 100: 36}[y] + rng.uniform(-5, 6), k, front=-1)
    K.link(sh, "lg_city")
    K.billboard(0.4, -46.0, 13.5, 10.5, 7.6, "star")
    K.billboard(8.2, -58.0, 27.5, 11.0, 8.4, "fish")
    K.billboard(-8.6, -58.0, 33.0, 11.0, 8.4, "smile")
    K.billboard(0.0, 70.0, 14.0, 11.0, 8.0, "smile", back=-1)
    sh = K.Shape()
    pm = P("bbf", "#343a6e", 0.6, 0.25)
    for x, y, z in ((0.4, -46.6, 9.5), (8.2, -58.6, 23.0), (-8.6, -58.6, 28.5)):
        for d in (-3.2, 3.2):
            sh.prism(K.rect(x + d - 0.5, x + d + 0.5, -1.0, z), y - 0.5, y + 0.3, pm, 0.0)
    K.link(sh, "lg_posts")
    # ---------------- 하늘과 빛
    if mode == "off":
        A.heaven("night", rng, moon=(-60.0, 520.0, 40.0))
    elif mode == "night":
        B = K.SB("lg_stars")
        sm = A.sky_glow("lg_star", "#fff0d0", 1.2)
        for i in range(30):
            a, e = -math.pi / 2 + rng.uniform(-0.6, 0.6) + (math.pi if i % 3 == 0 else 0), math.radians(rng.uniform(26, 60))
            G.star(B, (900 * math.cos(e) * math.cos(a), 900 * math.cos(e) * math.sin(a), 900 * math.sin(e)), rng.choice((5.0, 7.0, 9.0)), sm, rot=rng.uniform(-0.3, 0.3))
        B.build(shadows=False)
    G.front_fill(*{"night": ("#fff0de", 1.2), "red": ("#fff0e6", 1.2), "off": ("#ffe8dc", 0.75)}[mode]).data.specular_factor = 0.0
    for o in K.bpy.data.objects:                                                            # 젖은 바닥에 해·달 빛이 하얗게 뭉치지 않게
        if o.type == "LIGHT" and o.data.type == "SUN":
            o.data.specular_factor = 0.0
    b = {"night": ("#ffe2d4", 1.0), "red": ("#fff0ea", 0.75), "off": ("#ffe6da", 0.9)}[mode]
    bk = K.S.sun(b[1], 24.0, 180.0, b[0], 20.0, False)
    bk.name, bk.data.specular_factor = "lg_back", 0.0
    if mode != "off":
        red = mode == "red"
        for loc, c, e, r in (((-3.6, -1.6, 5.7), "#ffc890", 260.0, 0.6), ((3.6, 1.6, 6.2), "#ff5ab0", 170.0, 0.8), ((6.0, 9.0, 7.0), "#48d8f0", 170.0, 0.8), ((-6.0, 9.0, 7.0), "#c068ff", 150.0, 0.8)):
            L = A.lamp(loc, c if not red or e > 200 else "#ff4a50", e, r)
            L.data.specular_factor = 0.15

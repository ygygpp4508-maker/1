# -*- coding: utf-8 -*-
"""kw_street: 31편 언덕 위 작은 편의점 바깥 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 가게: 앞면 y=-6, x -6..6, 벽 높이 8.2, 모임지붕. 가운데 자동문 자리 (0, -6) 폭 3.4 높이 5.6 비움 (문은 소품 kw_door).
  문과 창으로 가게 안(선반, 계산대, 불빛)이 보임. 문 안쪽 (0, -8) 에 인물이 설 수 있음.
- 간판: 지붕 앞에 선 둥근 판의 등불 그림 (가운데 z 10.05, 반지름 1.7). 문 양옆 처마에 kw_lamp_part 등불 하나씩.
- 양옆 옛 궁궐 터: 주춧돌 (|x| 7.4..12, y -7..3), 무너진 돌계단 (|x| 11, y -10).
- 가운데 돌길이 +y 로 내려감. y 26 부터 언덕이 낮아져 동네가 보임 (반대 샷). 뒤로 산과 동네 불빛.
룩: kw_street_day / kw_street_night / kw_street_off / kw_street_dawn
"""
import math
import random

import kw_kitb as W
import sets as S

K, M = W.K, W.M
YS, HW, HT, DEEP = -6.0, 6.0, 8.2, 7.4


def ground_z(x, y):
    """언덕 꼭대기는 평평(0), 멀어지면 부드럽게 낮아져 -13."""
    r = math.hypot(x * 0.8, y - 4.0 if y > 4.0 else (y - 4.0) * 0.75)
    return -13.0 * W.ss((r - 24.0) / 46.0)


def ground(kw):
    n = K.Nodes("kw_g_" + kw, 0.95, 0.06)
    g = {"day": ("#8cc06a", "#7cb05e"), "dawn": ("#94bc78", "#84ac70")}.get(kw, ("#4c7888", "#446c80"))
    p = {"day": ("#e2cfac", "#d6c09c"), "dawn": ("#e6ccb0", "#dabda2")}.get(kw, ("#8b92b4", "#8088ac"))
    d = n.math("ABSOLUTE", n.x)
    wob = n.math("MULTIPLY", n.math("SINE", n.math("MULTIPLY", n.y, 0.35)), 0.22)
    d = n.math("ADD", d, wob)
    ex, ey = n.math("DIVIDE", n.x, 9.2), n.math("DIVIDE", n.math("ADD", n.y, 5.0), 11.0)                       # 가게 앞마당: 둥근 모양
    r = n.math("SQRT", n.math("ADD", n.math("MULTIPLY", ex, ex), n.math("MULTIPLY", ey, ey)))
    yard = W.ramp01(n, r, 1.0, 0.96)
    path = W.ramp01(n, d, 3.1, 2.8)
    front = W.ramp01(n, n.y, -13.6, -13.4)
    m = n.math("MULTIPLY", n.math("MAXIMUM", yard, path), front)
    mat = n.done(n.mix(m, n.blotch(g[0], g[1], 0.06), n.blotch(p[0], p[1], 0.2)))
    st = __import__("dr_kitb").steps
    xs = st((-420, -80, 34), (-80, -20, 5), (-20, 20, 4), (20, 80, 5), (80, 420, 34))
    ys = st((-420, -80, 34), (-80, -20, 5), (-20, 28, 6), (28, 90, 4), (90, 420, 33))
    K.grid_mesh("kw_ground", xs, ys, ground_z, mat)


def store(kw, on, rng):
    day = kw in ("day", "dawn")
    wall, plum, cream = M("kw_owall", "#f2e4c8", 0.9, spec=0.08), M("kw_plum", W.PLUM, 0.55), M("kw_cream", W.CREAM, 0.6)
    wood, roof = M("kw_wood", "#a8703f", 0.55), M("kw_roof", "#5c3150", 0.8, spec=0.12)
    yb = YS - DEEP
    B = K.Batch("kw_s_w")
    K.wall_open(B, "x", YS, 1, -HW, HW, HT, [(-3.95, 2.7, 1.8, 6.0), (0.0, 3.4, 0.0, 5.6), (3.95, 2.7, 1.8, 6.0)], wall)
    for s in (-1, 1):
        B.box((s * (HW - 0.25), YS - 0.5 - (DEEP - 0.5) / 2, HT / 2 - 0.1), (0.5, DEEP - 0.5, HT + 0.2), wall)
    B.box((0.0, yb - 0.25, HT / 2 - 0.1), (2 * HW, 0.5, HT + 0.2), wall)
    B.build()
    B = K.Batch("kw_s_t")
    for a, b in ((-HW - 0.14, -1.72), (1.72, HW + 0.14)):                                                     # 아랫단 돌, 문 양옆
        B.box(((a + b) / 2, YS - 0.08, 0.55), (b - a, 0.6, 1.3), plum)
    for s in (-1, 1):
        B.box((s * (HW - 0.02), YS - DEEP / 2, 0.5), (0.36, DEEP - 0.4, 1.24), plum)
        B.box((s * 1.92, YS + 0.02, 2.95), (0.52, 0.76, 5.9), plum)
        for dx in (-1.4, 1.4):
            B.box((s * 3.95 + dx, YS - 0.02, 3.9), (0.34, 0.6, 4.6), wood)
        for z in (1.74, 6.06):
            B.box((s * 3.95, YS + 0.0, z), (3.34, 0.76, 0.34), wood)
        B.box((s * 3.95, YS - 0.14, 3.9), (0.22, 0.3, 4.2), wood)
        B.box((s * (HW - 0.06), YS - 0.15, 4.6), (0.56, 0.6, 7.0), wood)
    B.box((0.0, YS + 0.06, 5.88), (4.5, 0.9, 0.52), plum)
    B.box((0.0, YS + 0.02, 7.86), (2 * HW + 0.3, 0.6, 0.6), plum)
    B.box((0.0, YS + 1.1, -0.06), (4.6, 2.1, 0.36), M("kw_stone1", "#b9b2ac", 0.92, spec=0.08))              # 문 앞 디딤돌 (윗면 0.12)
    K.bev(B.build(), 0.06)
    # 지붕: 끝이 살짝 들린 모임지붕 (매끈한 한 덩어리)
    G = K.SB("kw_s_roof")
    cx, cy = 0.0, YS - DEEP / 2
    rings = []
    for q, z, up in ((0.9, HT - 0.16, 0.0), (1.0, HT + 0.02, 0.34), (1.0, HT + 0.3, 0.36), (0.84, HT + 0.86, 0.12), (0.62, HT + 1.7, 0.0), (0.42, HT + 2.6, 0.0), (0.34, HT + 2.86, 0.0), (0.3, HT + 2.9, 0.0)):
        ring = []
        for k in range(64):
            a = 2 * math.pi * k / 64
            c, v = math.cos(a), math.sin(a)
            e = (abs(c) ** 7 + abs(v) ** 7) ** (-1 / 7)
            w, d = (HW + 1.3) * q, (DEEP / 2 + 1.5) * (q if q > 0.7 else 0.2 + q * 0.72)
            cor = (min(abs(c * e), 1.0) * min(abs(v * e), 1.0)) ** 3
            ring.append((cx + w * e * c, cy + d * e * v, z + up * cor))
        rings.append(ring)
    K.loft(G, rings, roof)
    K.capsule(G, (-2.5, cy, HT + 3.0), (2.5, cy, HT + 3.0), 0.34, plum, 24)
    G.build()
    W.picto("kw_s_sign", 0.0, YS + 1.5, 10.05, 1.7, on=on, e=2.0 if not day else 1.4)                          # 간판: 지붕 앞에 선 둥근 판
    G = K.SB("kw_s_post")
    K.cyl(G, (0.0, YS + 1.42, 10.05), (0, -1, 0), 1.62, 0.3, plum, sides=48)
    for s in (-1, 1):
        K.capsule(G, (s * 0.8, YS + 1.2, 8.3), (s * 0.8, YS + 1.2, 9.0), 0.13, M("kw_brass", "#d8a548", 0.4, spec=0.4), 18)
    G.build()
    br = M("kw_brass", "#d8a548", 0.4, spec=0.4)
    for s in (-1, 1):                                                                                        # 처마 등불
        G = K.SB("kw_s_arm")
        K.capsule(G, (s * 2.3, YS - 0.1, 7.2), (s * 2.3, YS + 0.95, 7.2), 0.065, br, 16)
        G.build()
        W.L.lamp("kw_sl%d" % (s + 1), s * 2.3, YS + 0.86, 7.37, s=0.78, on=on)
    # ---------------- 가게 안: 바닥, 뒷벽, 선반, 계산대, 등불
    iw = M("kw_iw_on", "#f4dfba", 0.9, spec=0.05) if on else M("kw_iw_off", "#8c90ac", 0.9, spec=0.05)
    F = K.Batch("kw_s_in")
    F.box((0.0, YS - DEEP / 2 - 0.05, -0.13), (2 * HW - 0.9, DEEP - 0.3, 0.4), M("kw_ifl", "#d6bfa6", 0.6))
    F.box((0.0, yb + 0.12, 4.0), (2 * HW - 1.0, 0.24, 8.4), iw)
    for s in (-1, 1):
        F.box((s * (HW - 0.56), YS - DEEP / 2 - 0.3, 4.0), (0.24, DEEP - 0.9, 8.4), iw)
    F.box((0.0, YS - DEEP / 2 - 0.3, 7.9), (2 * HW - 1.0, DEEP - 0.8, 0.3), iw)
    F.build()
    B, G, F = K.Batch("kw_gd"), K.SB("kw_gdr"), K.Batch("kw_s_sh")
    bd, fr = M("kw_sh_board", "#fbf3e0", 0.5), M("kw_sh_frame", "#efe0c4", 0.55)
    for s in (-1, 1):
        x0, x1 = (2.3, 5.2) if s > 0 else (-5.2, -2.3)
        xc = (x0 + x1) / 2
        for x in (x0, x1):
            F.box((x, yb + 0.86, 2.9), (0.2, 1.3, 6.0), fr)
        for k, z in enumerate((0.5, 1.9, 3.3, 4.7)):
            F.box((xc, yb + 0.86, z - 0.08), (2.84, 1.24, 0.16), bd)
            W.fill_shelf(B, G, x0 + 0.12, x1 - 0.12, yb + 0.86, z, 0.86, 1.04, False, rng, k * 5 + (s > 0))
    K.bev(F.build(), 0.04)
    K.bev(B.build(), 0.06)
    G.build()
    K.rbox("kw_s_ct", (0.0, yb + 2.0, 1.0), (3.4, 1.0, 2.0), plum, bevel=0.1)
    K.rbox("kw_s_ctt", (0.0, yb + 2.0, 2.06), (3.7, 1.24, 0.22), M("kw_wood_top", "#d9a468", 0.45, spec=0.3), bevel=0.07)
    W.picto("kw_s_cp", 0.0, yb + 2.48, 1.04, 0.66, on=on, e=1.3)
    W.L.lamp("kw_sl_in", 0.0, yb + 1.0, 7.0, s=1.1, on=on)
    if on:
        e = 260.0 if day else 620.0
        K.area((0.0, YS - 3.4, 7.5), "#ffe2b4", e, size=4.6)
        S.point((0.0, YS - 1.6, 5.0), "#ffd9a0", 60.0 if day else 200.0, 0.8)


def ruins(rng, day):
    """옛 궁궐 터: 네모 받침 위 둥근 주춧돌, 낮은 돌계단. 무늬 없음, 이끼는 색만."""
    st = [M("kw_ru%d" % i, c, 0.94, spec=0.06) for i, c in enumerate(("#aaa49c", "#9c978f", "#b7b0a5"))]
    G = K.SB("kw_ruin")
    for s in (-1, 1):
        for i, (x, y, q) in enumerate(((8.0, 1.6, 1.0), (8.2, -3.0, 1.06), (12.0, 2.8, 0.96), (12.4, -2.4, 1.0))):
            y += 0.6 * (s > 0)
            yaw = rng.uniform(-9, 9)
            K.rbox("kw_ru_b", (s * x, y, 0.16), (2.3 * q, 2.3 * q, 0.76), st[(i + (s > 0)) % 3], bevel=0.14, seg=4, yaw=yaw)
            K.loft(G, [K.oval(s * x, y, z * q, r * q, r * q, 44) for r, z in ((0.92, 0.46), (0.94, 0.62), (0.88, 0.8), (0.8, 0.86), (0.3, 0.88), (0.02, 0.88))], st[(i + 1) % 3])
        # 무너진 돌계단: 아무 데도 닿지 않는 네 단과 낮은 돌 난간
        for k in range(4):
            K.rbox("kw_ru_s", (s * 10.6 + s * 0.12 * (k % 2), -7.4 - 1.24 * k, 0.3 + 0.35 * k), (5.0 - 0.5 * (k == 3), 1.4, 0.9 + 0.7 * k), st[k % 3], bevel=0.12, seg=4, yaw=rng.uniform(-2, 2))
        for q in (-1, 1):
            K.rbox("kw_ru_r", (s * 10.6 + q * 2.95, -9.3, 0.9), (0.7, 5.0, 2.2 if q == s else 1.5), st[1], bevel=0.18, seg=4)
        for x, y, r in ((7.0, -1.0, 0.42), (14.6, -0.2, 0.62), (9.8, 5.2, 0.5), (15.0, 4.6, 0.7)):
            K.ball(G, (s * x, y, r * 0.3), r * 1.25, r, r * 0.8, st[0], 24, 13)
    G.build()
    B = K.SB("kw_bush")
    ms = [M("kw_bu%d%d" % (day, i), c, 0.95, spec=0.05) for i, c in enumerate(("#6fae5e", "#80bb68") if day else ("#41707e", "#4a7a88"))]
    for i, (x, y, r) in enumerate(((7.3, -8.6, 0.9), (-7.3, -9.4, 1.0), (15.0, -4.4, 1.2), (-15.4, -3.4, 1.3), (17.2, 7.0, 1.3), (-17.0, 8.4, 1.2))):
        for dx, q in ((0, 1.0), (0.9, 0.72), (-0.85, 0.66)):
            K.ball(B, (x + dx * r, y, r * q * 0.55), r * q, r * q * 0.9, r * q * 0.86, ms[i % 2], 28, 15)
    B.build()


def village(kw):
    day = kw in ("day", "dawn")
    lit = not day
    spots = []
    rng = random.Random(3133)
    for sx in (-1, 1):                                                                                       # 가게 뒤 산비탈의 동네 (양옆으로 보임)
        for x, y, z in ((26, -52, -8.5), (38, -60, -8), (50, -56, -9), (30, -74, -5), (44, -80, -3.5), (58, -78, -4), (36, -96, 1.0), (52, -100, 2.0), (20, -92, 0.5)):
            spots.append((sx * x + rng.uniform(-2, 2), y + rng.uniform(-2, 2), rng.uniform(-10, 10), z))
    for x, y in ((0, 104), (13, 92), (-14, 94), (27, 100), (-28, 98), (9, 122), (-8, 126), (24, 128), (-25, 130), (42, 112), (-43, 114), (40, 140), (-40, 142), (0, 146), (14, 154), (-16, 156)):
        spots.append((x, y, 180 + rng.uniform(-12, 12), -13.2))                                              # 언덕 아래 동네 (반대 샷)
    W.houses("kw_v", spots, 0.0, day, lit=lit)
    cols = {"dawn": ("#8fb4b0", "#a4c0cc", "#c4c4dc")}.get(kw)
    W.hills("kw_mt", [(-46, -118, 52, 14), (50, -122, 56, 16), (0, -130, 50, 12), (-84, -190, 90, 58), (78, -200, 96, 66), (0, -250, 120, 84),
                      (-120, 240, 110, 34), (110, 250, 120, 40), (0, 290, 150, 50)], day, cols)
    W.trees("kw_t", [(20, -22, 1.5), (-20.5, -24, 1.6), (13, -27, 1.2), (-12, -28, 1.3), (27, -10, 1.6), (-28, -12, 1.7), (24, 14, 1.4), (-25, 18, 1.5)], -0.6, day)
    W.trees("kw_t2", [(20, 52, 1.6), (-22, 56, 1.7), (34, 62, 1.8), (-37, 66, 1.8), (17, 76, 1.5), (-17, 78, 1.5)], -11.0, day)


def build(rng, lk):
    kw = lk.get("kw", "day")
    on, day = kw != "off", kw in ("day", "dawn")
    rng = random.Random(3102)
    ground(kw)
    store(kw, on, rng)
    ruins(rng, day)
    village(kw)
    if kw == "dawn":
        G = K.SB("kw_sun")
        K.ball(G, (46.0, -900.0, 150.0), 50.0, 4.0, 50.0, W.sky_glow("kw_sun", "#ffe9a0", 1.2), 64, 32)
        G.build(shadows=False)
    if not day:
        W.moon(74.0, -500.0, 160.0, 24.0)
        W.moon(-120.0, 600.0, 190.0, 30.0)
        K.front_fill("#b4c4f4", 0.3)
        # 카메라 쪽 먼 곳에서 오는 따뜻한 약한 빛: 앞에 선 인물 얼굴이 또렷하게 (멀리 있는 산과 하늘에는 거의 닿지 않음)
        W.spot((0.0, 46.0, 11.0), (0.0, 2.0, 3.0), 30.0, 34000.0 if kw == "night" else 21000.0, "#ffe2c6" if kw == "night" else "#fbe6d8", soft=1.5).data.use_shadow = False
    if kw == "night":                                                                                       # 가게 불빛이 마당으로 새어 나옴
        W.spot((0.0, YS + 0.7, 5.3), (0.0, 9.0, 1.2), 96.0, 4200.0, "#ffd8a4")
        for s in (-1, 1):
            S.point((s * 2.3, YS + 1.9, 5.4), "#ffbe70", 220.0, 0.5)

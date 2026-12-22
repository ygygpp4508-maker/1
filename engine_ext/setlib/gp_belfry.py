# -*- coding: utf-8 -*-
"""gp_belfry: 26편 종탑 꼭대기 방 (engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5)
- 바닥 나무 평평, 무대 [-9..9, -6..16]. 벽 안쪽 면 x ±11, 뒤 y -9.5, 앞 y 18 (카메라가 밖이면 숨음).
- 종: 가운데 (0,-5), 아래 끝 z 11, 높이 5. 룩 뒤에 +no_bell 을 붙이면 (gp_belfry_night+no_bell) 종이 빠짐 -> 소품 gp_bell_ring 을 (0,-5,11) 에.
- 사방 아치 창: 달과 마을 불빛.
- 화면 오른쪽 뒤 계단실: 문틀만. 문 소품 자리 (-8,-3,0), 앞이 +y (yaw 0), 구멍 폭 4.5 높이 7.6. 문 안쪽은 비어 있어 인물이 (-8,-5.5) 에서 걸어 나올 수 있음.
- 상자 소품 자리 (0,2,0) 비움.
룩: gp_belfry_night.
"""
import math
import random

import gp_kitb as G
import sets as S

X, YB, YF, H = 11.0, -9.5, 18.0, 17.0
GZ = -17.0


def build(rng, lk):
    rng = random.Random(2603)
    bx = G.brick_mat("gp_bf_brx", ("#94687a", "#a07284", "#865e74"), "#6c5470", 2.4, 1.05, 0.13, "x")
    by = G.brick_mat("gp_bf_bry", ("#94687a", "#a07284", "#865e74"), "#6c5470", 2.4, 1.05, 0.13, "y")
    trim, wood, dark = G.M("gp_bf_trim", "#c0b0bc", 0.85), G.M("gp_bf_wood", "#a8704a", 0.65), G.M("gp_bf_dark", "#7c5140", 0.75)
    F = G.Batch("gp_bf_floor")
    F.box((0.0, (YB + 42.0) / 2, -0.5), (2 * X + 1.6, 42.0 - YB + 1.6, 1.0), G.planks("gp_bf_floor", ("#b98558", "#c49062", "#ae7a50"), 1.9, 0.6, axis="x", seam="#8a5c40"))
    F.build()
    B = G.Batch("gp_bf_back")
    G.arch_wall(B, "x", YB, 1, -X - 0.5, X + 0.5, H, [(0.0, 5.6, 2.4, 7.0), (7.0, 4.4, 2.4, 7.0)], bx, thick=1.1, trim=trim)
    B.build()
    with G.cut((X - 0.2, 0.0, 0.0), (-1.0, 0.0, 0.0)):
        B = G.Batch("gp_bf_left")
        G.arch_wall(B, "y", X, -1, YB - 0.4, YF + 0.4, H, [(-3.6, 4.6, 2.4, 7.0), (4.2, 4.6, 2.4, 7.0), (12.0, 4.6, 2.4, 7.0)], by, thick=1.1, trim=trim)
        B.build()
    with G.cut((-X + 0.2, 0.0, 0.0), (1.0, 0.0, 0.0)):
        B = G.Batch("gp_bf_right")
        G.arch_wall(B, "y", -X, 1, YB - 0.4, YF + 0.4, H, [(4.2, 4.6, 2.4, 7.0), (12.0, 4.6, 2.4, 7.0)], by, thick=1.1, trim=trim)
        B.build()
    with G.cut((0.0, YF - 0.2, 0.0), (0.0, -1.0, 0.0)):
        B = G.Batch("gp_bf_front")
        G.arch_wall(B, "x", YF, -1, -X - 0.5, X + 0.5, H, [(-6.6, 4.4, 2.4, 7.0), (0.0, 5.6, 2.4, 7.0), (6.6, 4.4, 2.4, 7.0)], bx, thick=1.1, trim=trim)
        B.build()
    # ---------------- 계단실 (문틀만, 안은 비어 있음)
    x0, x1, yf, top = -X - 0.3, -5.15, -3.3, 9.4
    pl = G.planks("gp_bf_hut", ("#a0704e", "#ab7a56", "#956646"), 1.45, 0.7, axis="x", seam="#74503c")
    ply = G.planks("gp_bf_huty", ("#a0704e", "#ab7a56", "#956646"), 1.45, 0.7, axis="y", seam="#74503c")
    B = G.Batch("gp_bf_hutb")
    B.box(((x0 - 10.25) / 2, yf - 0.25, top / 2), (-10.25 - x0, 0.5, top), pl)
    B.box(((x1 - 5.75) / 2, yf - 0.25, top / 2), (x1 + 5.75, 0.5, top), pl)
    B.box((-8.0, yf - 0.25, (7.6 + top) / 2), (4.5, 0.5, top - 7.6), pl)
    B.box((x1 - 0.25, (yf - 0.5 + YB) / 2, top / 2), (0.5, yf - 0.5 - YB, top), ply)
    B.build()
    G.rbox("gp_bf_hutt", ((x0 + x1) / 2 + 0.1, (yf + YB) / 2 + 0.1, top + 0.2), (x1 - x0 + 0.7, yf - YB + 0.8, 0.44), G.M("gp_bf_dark", "#7c5140", 0.75), bevel=0.1)
    B = G.Batch("gp_bf_frame")                                              # 굵은 문틀 (소품 문은 이 안쪽에)
    for x in (-10.42, -5.58):
        B.box((x, -3.22, 3.95), (0.42, 0.5, 7.9), wood)
    B.box((-8.0, -3.2, 7.88), (5.5, 0.7, 0.48), wood)
    G.bev(B.build(), 0.06)
    B = G.Batch("gp_bf_in")                                                 # 안쪽 어두운 벽
    B.box((-8.15, YB + 0.3, 4.6), (5.5, 0.5, 9.5), G.M("gp_bf_in", "#3c3a62", 0.95))
    B.box((-10.72, -6.5, 4.62), (0.36, 5.9, 9.42), G.M("gp_bf_in", "#3c3a62", 0.95))
    B.build()
    # ---------------- 종과 들보
    if not lk.get("no_bell"):
        G.bell(0.0, -5.0, 11.0)
    B = G.Batch("gp_bf_beam")
    B.box((0.0, -5.0, 16.9), (2 * X + 0.6, 1.3, 1.5), wood)                     # 종을 단 굵은 들보
    for y in (3.0, 11.0):
        B.box((0.0, y, 16.8), (2 * X + 0.6, 1.0, 1.1), wood)
    for s in (-1, 1):
        B.box((s * 6.4, 4.2, 17.7), (0.9, YF - YB + 0.6, 0.86), dark)
        for y in (-5.0, 3.0, 11.0):
            G.beam(B, (s * (X - 0.1), y, 12.6), (s * (X - 4.1), y, 16.5), 0.7, 0.7, dark)            # 버팀목
    G.bev(B.build(), 0.07)
    # ---------------- 지붕 (안쪽 널 + 서까래)
    rf = G.M("gp_bf_roof", "#5a4a70", 0.95)
    ax, ay, az, yc = X + 1.4, (YF - YB) / 2 + 1.4, 29.0, (YF + YB) / 2
    c = [(-ax, yc - ay, H - 0.1), (ax, yc - ay, H - 0.1), (ax, yc + ay, H - 0.1), (-ax, yc + ay, H - 0.1)]
    B = G.Batch("gp_bf_roof")
    vs, fs = B.parts.setdefault(rf, ([], []))
    for i in range(4):
        o = len(vs)
        vs += [c[i], c[(i + 1) % 4], (0.0, yc, az)]
        fs.append((o, o + 1, o + 2))
    for i in range(4):
        G.beam(B, (c[i][0] * 0.95, yc + (c[i][1] - yc) * 0.95, H + 0.1), (0.0, yc, az - 0.7), 0.7, 0.7, dark)
    B.build()
    # ---------------- 벽 가 소품: 밧줄 뭉치 대신 굵은 통과 낡은 궤짝 (글씨 없음)
    G.rbox("gp_bf_crate", (8.6, -7.2, 1.0), (2.4, 2.0, 2.0), G.M("gp_bf_cr", "#a87850", 0.7), bevel=0.1, yaw=-10)
    G.rbox("gp_bf_crate2", (8.7, -7.3, 2.7), (1.7, 1.5, 1.36), G.M("gp_bf_cr2", "#b88a5c", 0.7), bevel=0.1, yaw=14)
    # ---------------- 밖: 달, 별, 마을, 언덕
    G.moon(11.0, -420.0, 47.0, 21.0)
    G.stars(rng, 22, (18, 50))
    G.town(rng, GZ, 78.0, 290.0, 210)
    S.plane("gp_bf_ground", -1500.0, -1500.0, 1500.0, 1500.0, GZ, G.M("gp_bf_ground", "#3f5c94", 0.95))
    T = G.SB("gp_bf_hill")
    hm = [G.M("gp_bf_hill%d" % i, c, 0.95, spec=0.05) for i, c in enumerate(("#34508c", "#3a5894"))]
    for i in range(18):
        a = 2 * math.pi * i / 18
        r = 95.0 + 20 * (i % 3)
        G.ball(T, (430 * math.cos(a), 430 * math.sin(a), GZ - 14), r, r, 30.0 + 7 * (i % 2), hm[i % 2], 32, 16)
    for i in range(46):                                                    # 집 사이 둥근 나무
        a, r = rng.uniform(0, 6.283), rng.uniform(62, 240)
        s = rng.uniform(3.4, 5.0)
        G.ball(T, (r * math.cos(a), r * math.sin(a), GZ + s * 0.5), s, s, s, hm[i % 2], 18, 10)
    T.build(shadows=False)
    # ---------------- 빛
    G.lantern(-5.15, -5.6, 6.2, (1.0, 0.0), 420.0)
    G.light((-8.0, -6.6, 6.4), "#8ca8ff", 90.0, 0.6)
    k = G.area((5.5, 14.0, 13.5), "#d2deff", 1300.0, size=5.0, rot=(math.radians(42), 0.0, math.radians(152)))
    k.data.use_shadow = True
    G.area((0.0, 1.0, 15.5), "#a4beff", 900.0, size=10.0)
    G.area((-3.0, 1.0, 5.0), "#ffdca8", 160.0, size=6.0, rot=(math.radians(150), 0.0, 0.0))              # 종 아래쪽을 은은히
    G.front_fill("#cdd8ff", 0.6)

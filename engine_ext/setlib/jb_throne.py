"""jb_throne: 21편 작은 왕궁 알현실 (engine_ext 2026-12, 전부 직접 모델링, 오리지널 디자인).

배치 (y 카메라 쪽 +, 바닥 z=0, 화면 왼쪽이 +x)
- 바닥 [-12..12, -16..10] 큰 돌판, 벽 안쪽 면 x=±12, y=-16, y=10, 천장 17.
- 단 [-4..4, -16..-11] 윗면 1.0, 앞에 디딤 단 (y -11..-10, 윗면 0.5, x -3..3).
- 왕좌: 앉는 면 높이 2.55, 앉는 자리 (0,-13.4) +y 를 봄 (SEATS jb_throne throne), 등받이 앞면 y=-14.0, 팔걸이 안쪽 x=±2.15.
- 붉은 카펫 x -2..2, y -10..10 윗면 0.04, 디딤 단과 단 위로 이어짐. 기둥 (±7,-8) (±7,2). 옆 벽 높은 창 3개씩, 뒤 벽 걸개 3장.
"""
import math
import random

import jb_kit as J
import sets as S
import tw_kit as K


def build(rng, lk):
    rng = random.Random(2103)
    CEIL = 17.0
    wallm = J.noise("jb_th_wall", "#eadfca", "#e0d4be", scale=0.4, rough=0.9, bump=0.004)
    acc = [J.M("jb_th_acc%d" % i, c, 0.9) for i, c in enumerate(("#f2e8d6", "#dccfb8"))]
    stone = J.noise("jb_th_stone", "#cfc4b2", "#c4b8a6", scale=0.6, rough=0.75, bump=0.004)
    trim = J.noise("jb_th_trim", "#8a6242", "#7e583a", scale=1.0, rough=0.65)
    gold = J.M("jb_th_gold", "#dcae44", 0.32, spec=0.65)
    red = J.M("jb_th_red", "#b03038", 0.88, spec=0.15)
    navy = J.M("jb_th_navy", "#35487e", 0.88, spec=0.15)
    # ---------------- 바닥
    F = K.Batch("jb_th_floor")
    F.box((0, -3, -0.32), (26, 28, 0.5), J.M("jb_th_grout", "#a4937c", 0.9))
    mats = [J.noise("jb_th_slab%d" % i, a, b, scale=0.5, rough=0.5, bump=0.002) for i, (a, b) in
            enumerate((("#d8ccb8", "#cfc2ac"), ("#cfc2ac", "#c6b8a2"), ("#ddd2c0", "#d4c8b4")))]
    J.slabs(F, -12, 12, -17, 10, mats, rng, pitch=3.0, gap=0.26)
    F.build()
    # ---------------- 카펫 (금색 굵은 테)
    C = K.Batch("jb_th_carpet")
    C.box((0, 0.0, 0.0), (3.4, 19.9, 0.08), red)                                       # 윗면 0.04
    for sd in (-1, 1):
        C.box((sd * 1.84, 0.0, 0.0), (0.32, 19.94, 0.16), gold)                          # 윗면 0.08
    C.box((0, -10.47, 0.29), (4.0, 1.08, 0.52), red)                                      # 디딤 단 위 (윗면 0.55, 앞면 -9.93)
    C.box((0, -11.915, 0.79), (3.9, 1.97, 0.52), red)                                     # 단 위 (윗면 1.05, 앞면 -10.93)
    C.build()
    # ---------------- 단
    D = K.Batch("jb_th_dais")
    D.box((0, -13.5, 0.45), (8.0, 5.0, 1.1), stone)
    D.box((0, -10.5, 0.2), (6.0, 1.04, 0.6), stone)
    D.build()
    # ---------------- 왕좌
    T = K.Batch("jb_throne_chair")
    tw = J.noise("jb_th_wood", "#6e4028", "#623822", scale=1.0, rough=0.5)
    T.box((0, -13.8, 1.55), (4.9, 1.9, 1.3), tw)                                            # 몸통 (앞면 -12.85)
    T.box((0, -13.72, 2.32), (4.16, 1.96, 0.46), red)                                       # 방석 (윗면 2.55, 앞면 -12.74)
    T.box((0, -12.9, 1.45), (5.1, 0.24, 0.34), gold)
    for sd in (-1, 1):
        T.box((sd * 2.45, -13.7, 2.45), (0.6, 1.8, 1.6), tw)                                   # 팔걸이 (안쪽 x 2.15)
        T.box((sd * 2.45, -13.62, 3.36), (0.84, 2.12, 0.3), gold)
        T.box((sd * 2.45, -14.45, 4.6), (0.72, 0.9, 7.2), tw)                                 # 등받이 기둥
    T.box((0, -14.38, 4.6), (4.4, 0.5, 6.6), tw)
    J.prism_y(T, [(-1.75, 2.4), (1.75, 2.4), (1.75, 6.2), (1.25, 7.0), (0, 7.4), (-1.25, 7.0), (-1.75, 6.2)], -14.3, -14.0, red)   # 등받이 천
    J.prism_y(T, [(-2.6, 7.8), (2.6, 7.8), (2.2, 8.7), (0.0, 9.7), (-2.2, 8.7)], -14.86, -14.06, gold)
    T.build()
    Tb = K.SB("jb_throne_balls")
    for sd in (-1, 1):
        J.ball(Tb, (sd * 2.45, -14.45, 8.55), 0.5, 0.5, 0.5, gold, 22, 13)
        J.ball(Tb, (sd * 2.45, -12.62, 3.5), 0.36, 0.36, 0.36, gold, 20, 12)
    J.ball(Tb, (0, -14.02, 8.5), 0.42, 0.2, 0.42, J.M("jb_gem", "#3f8f9a", 0.2, spec=0.8), 20, 12)
    Tb.build()
    # ---------------- 벽
    wins = (-11.6, -3.0, 6.0)
    z0, z1, ww = 4.6, 12.6, 3.0
    for sd in (-1, 1):
        W = K.Batch("jb_th_wall_side")
        xw = sd * 12.5
        W.box((xw, -3, z0 / 2), (1.0, 28, z0), wallm)
        W.box((xw, -3, (z1 + CEIL + 0.5) / 2), (1.0, 28, CEIL + 0.5 - z1), wallm)
        ed = [-17.0] + [v for c in wins for v in (c - ww / 2, c + ww / 2)] + [11.0]
        for k in range(0, len(ed), 2):
            W.box((xw, (ed[k] + ed[k + 1]) / 2, (z0 + z1) / 2), (1.0, ed[k + 1] - ed[k], z1 - z0), wallm)
        for c in wins:
            J.H.window_frame(W, sd * 12.35, c, z0, ww, z1 - z0, trim, axis="y", t=0.4, depth=0.9)
        W.box((sd * 11.9, -3, 1.2), (0.3, 25.7, 2.4), trim)                                  # 징두리
        W.box((sd * 11.86, -3, 2.5), (0.44, 25.8, 0.26), gold)
        S.cutaway(W.build(), (sd * 11.9, 0, 0), (-sd, 0, 0))
    W = K.Batch("jb_th_wall_back")
    W.box((0, -16.5, CEIL / 2), (26, 1.0, CEIL + 0.4), wallm)

    def sk(x, z, hw, hh):
        return abs(abs(x) - 8.4) < hw + 2.1 and z - hh < 14.6
    J.accent_stones(W, -11.6, -4.2, 3.2, 16.2, -16.0, acc, rng, 5, skip=sk)
    J.accent_stones(W, 4.2, 11.6, 3.2, 16.2, -16.0, acc, rng, 5, skip=sk)
    # 걸개 (무늬 없는 큰 천, 아래 끝 뾰족)
    for (x, w, zt, zb, m) in ((0.0, 6.4, 15.4, 1.6, red), (-8.4, 2.9, 14.2, 4.2, navy), (8.4, 2.9, 14.2, 4.2, navy)):
        J.prism_y(W, [(x - w / 2, zb + 1.1), (x, zb), (x + w / 2, zb + 1.1), (x + w / 2, zt), (x - w / 2, zt)], -16.1, -15.84, m)
        W.box((x, -15.9, zt), (w + 0.9, 0.5, 0.44), gold)
    for sd in (-1, 1):
        W.box((sd * 8.1, -15.9, 1.17), (7.7, 0.3, 2.34), trim)
        W.box((sd * 8.1, -15.86, 2.5), (7.74, 0.44, 0.2), gold)
    S.cutaway(W.build(), (0, -15.9, 0), (0, 1, 0))
    W = K.Batch("jb_th_wall_front")                                                          # 카메라 쪽 벽 + 큰 문
    W.box((0, 10.5, CEIL / 2), (26, 1.0, CEIL + 0.3), wallm)
    for sd in (-1, 1):
        W.box((sd * 1.52, 9.94, 4.0), (2.96, 0.3, 8.0), trim)
        W.box((sd * 3.4, 9.9, 4.2), (0.8, 0.7, 8.4), stone)
        W.box((sd * 0.5, 9.72, 3.8), (0.3, 0.3, 1.2), gold)
        W.box((sd * 7.8, 9.9, 1.17), (7.9, 0.3, 2.34), trim)
        W.box((sd * 7.8, 9.86, 2.5), (7.94, 0.44, 0.2), gold)
    W.box((0, 9.9, 8.7), (8.2, 0.8, 0.9), stone)
    S.cutaway(W.build(), (0, 9.9, 0), (0, -1, 0))
    # ---------------- 기둥 4개
    P, Pc = K.SB("jb_th_pillars"), K.Batch("jb_th_pillar_caps")
    for x in (-7.0, 7.0):
        for y in (-8.0, 2.0):
            K.lathe(P, x, y, 0.9, CEIL - 1.5, lambda u: 0.86 - 0.12 * u, stone, sides=36, rings=4)
            Pc.box((x, y, 0.3), (2.5, 2.5, 0.8), stone)
            Pc.cone((x, y, 0.6), 1.12, 0.96, 0.6, gold, sides=36)
            Pc.cone((x, y, CEIL - 1.9), 0.84, 1.2, 0.7, gold, sides=36)
            Pc.box((x, y, CEIL - 0.85), (2.7, 2.7, 0.9), stone)
    P.build()
    Pc.build()
    # ---------------- 천장
    Cl = K.Batch("jb_th_ceil")
    Cl.box((0, -3, CEIL + 0.5), (26, 28, 1.0), J.M("jb_th_ceilm", "#d8c8ac", 0.9))
    for y in (-8.0, 2.0):
        Cl.box((0, y, CEIL - 0.2), (24.2, 1.5, 0.9), trim)
    for x in (-7.0, 7.0):
        Cl.box((x, -3, CEIL - 0.1), (1.2, 26.2, 0.6), trim)
    S.cutaway(Cl.build(), (0, 0, CEIL - 0.7), (0, 0, -1))
    # ---------------- 촛대 등불 (단 양옆)
    lit = J.jb(lk, "win") > 0
    on = J.glow("#ffcf7a", 2.8) if lit else J.M("jb_lamp_off", "#f4e6c4", 0.4)
    L = K.Batch("jb_th_lamps")
    for sd in (-1, 1):
        L.cone((sd * 5.2, -13.4, -0.05), 0.7, 0.35, 0.5, gold, sides=24)
        J.cyl(L, (sd * 5.2, -13.4, 0.3), (0, 0, 1), 0.17, 4.9, gold, sides=16)
        L.cone((sd * 5.2, -13.4, 5.0), 0.3, 0.6, 0.4, gold, sides=24)
        L.cone((sd * 5.2, -13.4, 5.36), 0.48, 0.4, 1.0, on, sides=24)
        if lit:
            J.light((sd * 5.2, -12.0, 6.0), "#ffb765", 260.0, 0.6)
    L.build()
    # 창 밖 땅과 언덕
    S.plane("jb_th_ground", -160, -160, 160, 120, -4.0, J.noise("jb_grass", "#7cae58", "#6c9e4c", scale=0.07, rough=0.95, bump=0.0))
    O = K.SB("jb_th_out")
    lf = [J.M("jb_hill%d" % i, c, 0.95, spec=0.05) for i, c in enumerate(("#6fa45a", "#7eb066", "#639650"))]
    for sd in (-1, 1):
        for k in range(4):
            J.ball(O, (sd * 62, -44 + k * 26, -6), 16, 18, 15 + 2 * (k % 2), lf[k % 3], 32, 16)
    O.build()
    # ---------------- 빛
    fc, fe = J.jb(lk, "fillc", "#fff0d8"), J.jb(lk, "fill", 0.6)
    J.area((0, -3, 15.5), fc, 1700.0 * fe, size=18.0)
    J.area((0, 9.2, 7.0), fc, 1200.0 * fe, size=12.0, rot=(math.radians(90), 0.0, math.radians(180)))

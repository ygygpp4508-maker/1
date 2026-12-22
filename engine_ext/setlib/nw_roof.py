# -*- coding: utf-8 -*-
"""nw_roof: 25편 지붕 위 배달길 (engine_ext 2026-12, 전부 직접 모델링, 오리지널, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 지붕 바닥 z=0, 캐릭터 키 약 5)
- 걷는 지붕: 평평한 z=0, x -6..6, y -30..24. 가운데 |x|<4 는 완전히 비어 있음 (달리는 길). 둘레 턱 높이 0.7 (바깥 x=±6.6).
- 턱 옆에 화분·환기통·천창 (|x| 4.3..5.8). 양옆 골목 폭 4 건너로 알록달록한 지붕들 (윗면 z -4..5), 땅은 z=-17.
룩: nw_roof_day.
"""
import random

import nw_kita as K
import sets as S

Z = -17.0


def lane(n, col):
    """달리는 길 양옆의 굵은 색 띠 (바닥 재질 안의 색)."""
    ax = n.math("ABSOLUTE", n.x)
    return n.mix(n.between(ax, 4.0, 4.5), col, "#f6e6c6")


def vent(G, x, y, s=1.0):
    m, c = K.M("nw_vent", "#dfe6e6", 0.45, spec=0.3), K.M("nw_vent_cap", "#7f9fae", 0.45, spec=0.35)
    K.loft(G, [K.oval(x, y, z * s, r * s, r * s, 24) for r, z in ((0.5, -0.05), (0.42, 0.2), (0.38, 1.3))], m)
    K.loft(G, [K.oval(x, y, z * s, r * s, r * s, 28) for r, z in ((0.36, 1.22), (0.66, 1.24), (0.7, 1.3), (0.7, 1.9), (0.62, 2.0), (0.1, 2.06))], c)


def build(rng, lk):
    rng = random.Random(2513)
    K.init_mats()
    S.plane("nw_rf_street", -260.0, -260.0, 260.0, 260.0, Z, K.paving("nw_rf_street", "#cdbcae", "#c4b2a4", "#ae9c90", 6.0, gw=0.24))
    B, G = K.Batch("nw_rf_main"), K.SB("nw_rf_main_s")
    wall, edge = K.M("nw_w_f7e6c6", "#f7e6c6", 0.88, spec=0.12), K.M("nw_a_3f8f96", "#3f8f96", 0.65, spec=0.2)
    B.box((0.0, -3.0, Z / 2 - 0.25), (13.2, 55.2, -Z + 0.5 - 1.0), wall)
    B.box((0.0, -3.0, -0.5), (12.6, 54.6, 1.0), K.paving("nw_rf_top", "#e6a488", "#dd977c", "#c57f68", 4.0, (0.0, -30.0), extra=lane))
    for sd in (-1, 1):
        B.box((sd * 6.42, -3.0, 0.0), (0.76, 55.6, 1.4), edge)
        B.box((0.0, -3.0 + sd * 27.4, 0.02), (12.0, 0.76, 1.44), edge)
    # 턱 옆 살림 (가운데 길은 비움)
    for x, y, k in ((5.2, 16.0, 0), (-5.2, 8.0, 1), (5.2, -5.0, 2), (-5.2, -14.0, 0), (5.2, -25.0, 1)):
        B.box((x, y, 0.45), (1.3, 4.0, 1.1), K.M("nw_wood", "#c99258", 0.8))
        B.box((x, y, 0.95), (1.0, 3.6, 0.2), K.M("nw_soil", "#7a5a44", 0.95))
        for j in range(3):
            K.bush(G, x, y - 1.2 + 1.2 * j, 0.95, 0.46, k + j)
    for x, y in ((-5.1, 17.0), (5.1, 7.0), (-5.1, -4.0), (5.1, -14.5), (-5.1, -23.0)):
        vent(G, x, y, 1.05)
    K.finish(B.build(), 0.06)
    G.build()
    # ---------------- 이웃 지붕들: (가운데 y, 폭) 줄마다, 윗면 높이는 땅에서 h
    kinds = ("gable", "flat", "arch", "loaf", "shed", "twin", "flat", "shedr")
    B, G = K.Batch("nw_rf_near"), K.SB("nw_rf_near_s")
    i = 0
    for sd in (-1, 1):
        for row, (x, base) in enumerate(((10.6, 13.6), (22.4, 15.4), (34.6, 18.4))):
            for j in range(7 if row else 5):
                y = 27.0 - j * 12.4 - (3.0 if row % 2 else 0.0) - (4.0 if sd < 0 else 0.0)
                h = base + (0.0, 1.6, -0.9, 0.8)[(i * 3 + j) % 4]
                K.building(B, G, sd * x, y, (-sd, 0), 11.4, 10.0, h, kinds[(i * 3 + row) % 8], K.PAL[(i * 5 + 2) % 8], rng, lk, z=Z,
                           ground=None, win=("arch", "rect", "round")[i % 3], k=i, sides=(0, 0))
                i += 1
    for row, (y, base) in enumerate(((-37.0, 12.6), (-50.0, 16.0))):       # 뒤쪽 지붕들
        for j in range(3):
            x = (j - 1) * 12.6 * (0.52 if row == 0 else 1.0)
            if row == 0 and j == 1:
                continue
            K.building(B, G, x, y, (0, 1), 11.6, 9.0, base + (0.0, 1.4, 0.6)[j], kinds[(j * 3 + row * 2) % 8], K.PAL[(j * 3 + row + 1) % 8], rng, lk, z=Z, ground=None, win="arch", k=i, sides=(0, 0))
            i += 1
    for j in range(3):                                                        # 앞쪽 (반대 방향 샷)
        K.building(B, G, (j - 1) * 12.4, 40.0, (0, -1), 11.4, 9.0, 15.0 + 1.4 * (j % 2), kinds[(j * 2 + 1) % 8], K.PAL[(j * 3) % 8], rng, lk, z=Z, ground=None, win="rect", k=i, sides=(0, 0))
        i += 1
    K.shadowless(K.finish(B.build()) + G.build())
    # ---------------- 먼 도시와 언덕
    F = K.Batch("nw_rf_far")
    spots = [(x, -72.0 - 5 * (j % 2), 13, h, (0, 1)) for j, (x, h) in enumerate(((-60, 26), (-45, 23), (-30, 27), (-15, 22), (0, 25), (15, 22), (30, 27), (45, 23), (60, 28)))]
    spots += [(x, 66.0 + 4 * (j % 2), 13, h, (0, -1)) for j, (x, h) in enumerate(((-45, 24), (-30, 28), (-15, 23), (0, 27), (15, 24), (30, 29), (45, 23)))]
    spots += [(sd * 56.0, y, 13, h, (-sd, 0)) for sd in (-1, 1) for y, h in ((-52, 27), (-36, 23), (-20, 28), (-4, 24), (12, 27), (28, 23), (44, 28))]
    K.far_city(F, spots, rng, 0.0, z=Z)
    K.shadowless(K.finish(F.build(), 0.0))
    K.hills("nw_rf_hill", 0, 0, 110, 200, 38, 12, "#7fb87c", 2.2, z0=Z)
    K.front_fill("#ffffff", 0.35)

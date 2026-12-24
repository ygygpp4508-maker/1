"""wz_yard: 10편 탑 뒤 버려진 연습장 (밤). 부서진 허수아비와 과녁, 그을린 자국, 낙엽 더미, 무너진 돌담,
쓰러진 돌기둥. 뒤(-y 30)로 각인의 탑 밑동이 솟아 있고 하늘엔 큰 달. 세라핀이 앉는 돌담은 (4, -5) 높이 2.6.

배우 무대: 원점 둘레 흙 마당 (x ±12, y ±10). 룩: wz_night (기본). (engine_ext 2026-12)
"""
import math

import ng_kit as N
import sets as S
import wz_kit as Z
from sets import Batch, plane


def build(rng, lk):
    night = bool(lk.get("night"))
    dirt = S._noise_mat("wz_dirt", "#5a5248", "#665e52", scale=14.0, rough=0.95, bump=0.2)
    grass = S._noise_mat("wz_grass_d", "#34402e", "#3e4a36", scale=16.0, rough=0.95, bump=0.15)
    plane("wzy_grass", -600, -600, 600, 600, 0.0, grass)
    G = Batch("wzy_ground")
    G.cone((0, 0, 0.0), 16, 15, 0.07, dirt, sides=24)
    G.build(shadows=False)
    B = Batch("wzy")
    st = Z.stone()
    for k in range(12):                                                         # 무너진 돌담 (뒤쪽 반원)
        a = math.radians(200 + k * 12)
        x, y = math.cos(a) * 9 + 4, math.sin(a) * 4 - 5
        h = 2.6 if 3 <= k <= 7 else rng.uniform(0.6, 2.0)
        B.box((x, y, h / 2), (2.4, 1.2, h), st, math.degrees(a) + 90)
        if rng.random() < 0.5:
            B.box((x + rng.uniform(-1, 1), y + rng.uniform(1, 2), 0.3), (0.9, 0.7, 0.6), st, rng.uniform(0, 90))
    for (x, y, yaw, br) in ((-6, -2, 20, False), (-9, 3, -15, True), (7, 3, 40, True), (-3, -7, 0, False)):
        Z.scarecrow(B, x, y, yaw, broken=br)
    for (x, y, r) in ((-5, 1, 1.4), (3, -1, 1.0), (-1, 4, 1.8), (8, -2, 1.2), (-10, -4, 1.5)):
        Z.burn(B, x, y, r)
    for (x, y, r) in ((-11, 6, 2.0), (10, 7, 1.6), (-4, -8, 1.8), (12, -6, 1.4), (2, 8, 1.2)):
        Z.leaf_pile(B, rng, x, y, r)
    for (x, y, yaw) in ((-12, -8, 30), (13, 2, -70)):                            # 쓰러진 돌기둥
        B.cone((x, y, 0.8), 0.8, 0.8, 0.1, st, sides=10)
        B.box((x + 2.2 * math.cos(math.radians(yaw)), y + 2.2 * math.sin(math.radians(yaw)), 0.75), (4.4, 1.4, 1.4), st, yaw)
    Z.stone_tower(B, -28, -62, r=12.0, h=60, night=night)                       # 각인의 탑
    for (x, y, s) in ((-20, -10, 1.6), (22, -14, 1.8), (-24, 12, 1.5), (26, 10, 1.4), (-14, 22, 1.3), (16, 24, 1.6),
                      (6, -16, 2.0), (14, -20, 2.4), (-8, -18, 2.2), (24, -28, 2.6), (-16, -26, 2.3), (34, -24, 2.2)):
        N.pine(B, x, y, s)
    lp = [Z.lantern(B, -13, 9, 4.2, night, True)]
    B.build()
    R = Batch("wzy_far")
    Z.far_peaks(R, rng, night=night)
    R.build(shadows=False)
    if night:
        Z.big_moon(loc=(70, -300, 110), r=24.0)
        N.lights([lp[0] + (80.0,)], radius=0.3)
        N.lights([(-4, 8, 12, 240), (6, -2, 12, 160)], color=(0.6, 0.68, 1.0), radius=6.0, shadow=False)
    N.fog_field(rng, -40, 40, -30, 30, n=8, hmin=1.5, hmax=3.5, density=0.3, color="#5a6488", emit=0.3)

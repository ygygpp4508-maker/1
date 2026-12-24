"""nj_village: 13편 운무곡 마을 광장 (구름 위 절벽 끝). 뒤(-y)는 절벽 난간 (y -14) 너머 구름 바다·바위 봉우리·먼 폭포,
왼쪽/오른쪽(x ±20)과 앞(y +22)엔 쪽빛 기와 집, 광장 위로 등불 줄, 뒤 왼쪽 (-18, -11) 바람개비 탑.
배우 무대: 원점 둘레 돌 광장 (x ±13, y -11..16). 룩: nj_day / nj_dusk / nj_fest / nj_dark / nj_awake / nj_dawn.
lanterns_off (nj_dark, nj_awake) 면 등불이 꺼짐. (engine_ext 2026-12)
"""
import math

import ng_kit as N
import nj_kit as K
import sets as S
from sets import Batch, plane


def build(rng, lk):
    night = bool(lk.get("night"))
    lit = not lk.get("lanterns_off")
    plane("njv_plaza", -60, -14.0, 60, 70, 0.0, K.plaza())
    B = Batch("njv")
    lp = []
    # 절벽 끝: 난간 + 절벽 바위 면 + 가장자리 돌
    K.railing(B, -34, -13.6, 34, -13.6)
    B.box((0, -14.6, -0.2), (140, 2.0, 0.6), K.stone())
    B.box((0, -16.5, -45), (160, 5.0, 90), K.rock())
    for k in range(14):
        x = -60 + k * 9 + rng.uniform(-2, 2)
        B.cone((x, -18 - rng.uniform(0, 3), -40), rng.uniform(5, 9), rng.uniform(2, 4), 39.5, K.rock(), sides=7)
    # 집들
    for (x, y, yaw, fl) in ((-21, -6, 90, 1), (-21, 3.5, 90, 2), (-21, 13, 90, 1),
                            (21, -6, -90, 2), (21, 3.5, -90, 1), (21, 13, -90, 1),
                            (-9, 24, 0, 1), (0, 25, 0, 2), (9.5, 24, 0, 1)):
        K.house(B, x, y, yaw, w=7.4, d=6.2, h=4.0, floors=fl, night=night, lit=lit, lp=lp)
    # 바람개비 장대 (소품 바람개비는 장면에서 꽂음) + 마을 상징 탑
    for (x, y) in ((-15.5, -11.5), (15.5, -11.5), (-15.5, 18), (15.5, 18)):
        K.pinwheel_pole(B, x, y, 5.0)
    K.pinwheel_tower(B, -26, -9, 16.0)
    # 등불 줄
    for y in (4.0, 12.5):                      # 광장 앞쪽에만 (뒤 절벽 쪽 구도를 가리지 않게)
        K.lantern_string(B, -17.2, y, 17.2, y, 9.0, n=9, night=night, lit=lit, sag=0.9, lp=lp)
    for x in (-17.2, 17.2):                    # 양옆 집 처마 따라 (x ±17.2)
        K.lantern_string(B, x, -10.0, x, 16.0, 7.6, n=8, night=night, lit=lit, sag=0.4, lp=lp)
    # 광장 가운데 바람 문양 (돌 고리 + 네 갈래 바람개비 무늬, 오리지널)
    ring_m = S.mat("njv_ring", "#7a6e60", 0.9)
    blade_m = S.mat("njv_blade", "#5a7a9a", 0.85)
    B.cone((0, 2.0, 0.0), 4.2, 4.2, 0.03, ring_m, sides=40)
    B.cone((0, 2.0, 0.0), 3.8, 3.8, 0.04, S.mat("njv_inner", "#c8c0b2", 0.9), sides=40)
    for k in range(4):
        a = math.radians(20 + 90 * k)
        B.box((math.cos(a) * 1.5, 2.0 + math.sin(a) * 1.5, 0.045), (2.6, 0.9, 0.02), blade_m, math.degrees(a) + 14)
    B.cone((0, 2.0, 0.0), 0.5, 0.5, 0.06, ring_m, sides=20)
    # 광장 소품: 돌 물확, 나무 상자, 통
    B.box((11.5, 9.5, 0.55), (2.2, 1.4, 1.1), K.stone())
    B.box((11.5, 9.5, 1.12), (1.9, 1.1, 0.06), S.mat("njv_water", "#4a8aa0", 0.1))
    for (x, y, s) in ((-13.5, 15.5, 1.1), (-12.3, 16.4, 0.8), (13.6, -9.5, 1.0)):
        B.box((x, y, s / 2), (s, s, s), K.plank(), rng.uniform(0, 30))
    for (x, y) in ((-13.8, -9.0), (13.2, 15.8)):
        B.cone((x, y, 0), 0.6, 0.6, 1.3, K.wood_dark(), sides=12)
    # 절벽 소나무 + 뒤 대나무 숲
    for (x, y, s) in ((-31, -12, 1.3), (30, -12.5, 1.5), (-36, 6, 1.2), (36, 10, 1.4)):
        K.pine(B, x, y, s)
    N.bamboo_grove(B, rng, -48, -27, -10, 34, n=40, h=(14, 22))
    N.bamboo_grove(B, rng, 27, 48, -10, 34, n=40, h=(14, 22))
    N.bamboo_grove(B, rng, -30, 30, 30, 44, n=50, h=(14, 22))
    B.build()
    # 먼 풍경: 구름 바다, 봉우리, 폭포
    R = Batch("njv_far")
    K.cloud_sea(R, rng, y0=-24.0, z=-26.0)
    for (x, y, r, h) in ((-46, -75, 11, 52), (42, -95, 14, 62), (90, -62, 9, 44), (-100, -135, 17, 70),
                         (6, -175, 20, 80), (135, -150, 15, 66), (-150, -82, 12, 50), (64, -235, 22, 86)):
        K.spire(R, x, y, r, h, z0=-34.0, rng=rng)
    K.waterfall(R, 42, -82.0, 26, -27, w=5.0, glow=0.9 if night else 0.4)
    R.build(shadows=False)
    K.cloud_fog(rng, y0=-24.0, z=-30.0, night=night)
    import proplib
    for (x, y, z, yaw) in ((-15.5, -11.5, 5.1, 90), (15.5, -11.5, 5.1, 90), (-15.5, 18, 5.1, 90), (15.5, 18, 5.1, 90),
                           (-26, -6.4, 15.0, 90)):
        r = proplib.build("pinwheel_big")
        r.location = (x, y, z)
        r.rotation_euler = (math.radians(rng.uniform(0, 90)), 0, math.radians(yaw))
        if z > 10:
            r.scale = (1.6, 1.6, 1.6)
    if night:
        N.moon(loc=(-70, -240, 120), r=10.0) if not lk.get("no_moon") else None
        if lit:
            K.lights(lp, color=(1.0, 0.66, 0.36), radius=0.4)
            K.lights([(0, 4, 11, 900), (0, -6, 11, 600)], color=(1.0, 0.72, 0.42), radius=5.0)
        else:
            K.lights([(0, 4, 14, 500)], color=(0.6, 0.66, 1.0), radius=6.0)

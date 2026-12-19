"""nj_arena: 13편 승급 시험장. 폭포 연못 가운데 둥근 나무 무대 (반지름 7.5), 연못 속 대나무 기둥 (높이 3~7),
뒤(-y 30)는 절벽과 폭포, 오른쪽 뒤 (13, -8)에 시험관 정자, 둘레는 바위와 대나무 숲, 멀리 구름 위 봉우리.
배우 무대: 원점 둘레 나무 무대 (x ±7, y ±7). 연못에 빠진 사람은 무대 밖 물 위 (z 0)에 눕힘. 룩: nj_day / nj_dusk.
(engine_ext 2026-12)
"""
import math

import ng_kit as N
import nj_kit as K
import sets as S
from sets import Batch, plane

POLES = [(-10.5, -3.0, 5.0), (-9.0, 4.5, 3.6), (-4.0, -10.0, 6.4), (3.5, -10.5, 4.4), (9.5, -4.0, 6.8),
         (10.5, 3.0, 4.0), (-12.5, -8.5, 7.0), (12.0, -9.0, 5.6), (-6.0, 10.0, 3.2), (7.0, 9.5, 3.4)]


def build(rng, lk):
    water = S.mat("nja_water", "#2e6e78", 0.06, spec=0.6)
    plane("nja_water", -400, -400, 400, 400, -0.05, water)
    B = Batch("nja")
    pk = K.plank()
    B.cone((0, 0, -0.45), 7.6, 7.6, 0.47, pk, sides=32)                       # 둥근 나무 무대
    B.cone((0, 0, -0.5), 7.9, 7.9, 0.3, K.wood_dark(), sides=32)
    for k in range(-7, 8, 1):                                                  # 판자 이음
        L = 2 * math.sqrt(max(0.0, 7.5 ** 2 - k ** 2))
        if L > 0.5:
            B.box((k, 0, 0.03), (0.05, L, 0.03), K.wood_dark())          # 무대 윗면(0.02)보다 0.025 위: 겹침 반짝임 없게
    for k in range(16):                                                        # 무대 다리 (물 위로 보이는 기둥 머리)
        a = 2 * math.pi * k / 16
        B.box((math.cos(a) * 7.7, math.sin(a) * 7.7, -0.2), (0.4, 0.4, 0.5), K.wood_dark(), math.degrees(a))
    stem = S.mat("nja_bamboo", "#6a8a44", 0.55)
    node = S.mat("nja_bnode", "#4a6a2e", 0.6)
    for (x, y, h) in POLES:                                                    # 연못 속 대나무 기둥
        n = int(h / 1.1)
        for s in range(n):
            B.cone((x, y, s * 1.1 - 0.05), 0.42, 0.4, 1.08, stem, sides=12)
            B.cone((x, y, s * 1.1 + 1.0), 0.45, 0.45, 0.08, node, sides=12)
        B.cone((x, y, n * 1.1 - 0.05), 0.44, 0.44, 0.06, S.mat("nja_cut", "#d8c890", 0.7), sides=12)
        B.cone((x, y, -0.06), 0.9, 0.5, 0.06, S.mat("nja_ripple", "#9ac8d0", 0.1), sides=16)
    # 연못 둘레 바위
    for k in range(40):
        a = 2 * math.pi * k / 40 + rng.uniform(-0.05, 0.05)
        r = rng.uniform(19, 23)
        x, y = math.cos(a) * r, math.sin(a) * r
        if y < -18:
            continue
        s = rng.uniform(1.4, 3.0)
        B.cone((x, y, -0.3), s, s * 0.5, s * 0.9, K.rock(), sides=7, rot=rng.uniform(0, 3))
    gm = S._noise_mat("nja_grass", "#5a7a3a", "#668644", scale=12.0, rough=0.95, bump=0.1)
    for (cx, cy, w, d) in ((0, 52, 200, 60), (0, -52, 200, 60), (-52, 0, 60, 80), (52, 0, 60, 80)):
        B.box((cx, cy, -0.03), (w, d, 0.06), gm)                    # 윗면 0.0 (물 -0.05 보다 위)
    for (cx, cy) in ((-20, 20), (20, 20), (-21, -14), (21, -14)):
        B.cone((cx, cy, -0.07), 6, 6, 0.09, gm, sides=12)
    # 뒤 절벽 + 폭포
    B.box((0, -33, 14), (90, 6, 34), K.rock())
    for k in range(10):
        x = -40 + k * 9
        B.cone((x, -30.5, 0), rng.uniform(4, 7), rng.uniform(2, 3), rng.uniform(18, 30), K.rock(), sides=7)
    K.waterfall(B, 0, -29.6, 30.5, -0.2, w=8.0, glow=0.35)
    B.cone((0, -25.5, -0.04), 9, 9, 0.03, S.mat("nja_foam", "#cfe6ee", 0.3), sides=24)
    for (x, y, s) in ((-16, -27, 1.4), (17, -26, 1.6), (-24, -20, 1.2), (24, -18, 1.3)):
        K.pine(B, x, y, s)
    # 시험관 정자 (지붕 + 기둥 넷 + 마루)
    px, py = 14.0, -8.0
    B.box((px, py, 0.3), (6, 5, 0.6), K.stone())
    for sx in (-1, 1):
        for sy in (-1, 1):
            B.box((px + sx * 2.5, py + sy * 2.0, 2.6), (0.35, 0.35, 4.6), K.wood())
    B.box((px, py, 4.9), (7.4, 6.4, 0.3), K.wood_dark())
    B.cone((px, py, 5.0), 5.6, 1.8, 2.0, K.roof_tile(), sides=4, rot=math.radians(45))
    # 둘레 대나무 숲
    N.bamboo_grove(B, rng, -46, -26, -26, 40, n=36, h=(14, 22))
    N.bamboo_grove(B, rng, 26, 46, -26, 40, n=36, h=(14, 22))
    N.bamboo_grove(B, rng, -26, 26, 26, 44, n=36, h=(14, 22))
    B.build()
    R = Batch("nja_far")
    K.cloud_sea(R, rng, y0=-40.0, z=-20.0)
    for (x, y, r, h) in ((-60, -90, 10, 90), (55, -110, 13, 100), (-120, -150, 14, 110), (130, -160, 12, 100)):
        K.spire(R, x, y, r, h, z0=-30.0)
    R.build(shadows=False)

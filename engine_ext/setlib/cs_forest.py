"""cs_forest: 11편 눈 덮인 숲 속 빈터. 눈 바닥(둔덕), 눈 쌓인 전나무 숲, 바위, 쓰러진 통나무.
성은 소품 castle_far 로 뒤쪽 (0, -70) 에 둔다 (마지막 아침엔 빼서 '성이 사라짐'). 눈보라는 소품 snowfall.
룩: cs_blizzard (회상, 눈보라 밤) / cs_snowdawn (마지막 아침).
"""
import math

import castle_kit as CK
from sets import Batch, emit_mat, mat, plane


def snow_pine(B, x, y, s, snow_m, leaf, leaf2, trunk):
    B.cone((x, y, 0), 0.4 * s, 0.3 * s, 2.6 * s, trunk, 6)
    for j, (r, h) in enumerate(((2.6, 2.6), (2.1, 2.4), (1.5, 2.2), (0.9, 2.0))):
        z = (1.8 + j * 1.8) * s
        B.cone((x, y, z), r * s, 0.15 * s, h * s, leaf if j % 2 else leaf2, 8, j * 0.4)
        B.cone((x, y, z + h * s * 0.35), r * s * 0.72, 0.1 * s, h * s * 0.55, snow_m, 8, j * 0.4 + 0.2)


def build(rng, lk):
    sn = CK.snow()
    plane("csf_ground", -300, -300, 300, 300, 0.0, sn)
    G = Batch("csf_mounds")
    for _ in range(40):
        x, y = rng.uniform(-60, 60), rng.uniform(-80, 30)
        if abs(x) < 13 and y < 16:
            continue
        r = rng.uniform(2, 6)
        G.cone((x, y, 0), r, r * 0.3, rng.uniform(0.5, 1.4), sn, 10)
    G.build()
    T = Batch("csf_trees")
    leaf, leaf2 = mat("csf_leaf", "#1e3a2c", 0.92), mat("csf_leaf2", "#24442f", 0.92)
    trunk = mat("csf_trunk", "#4a3426", 0.9)
    for _ in range(170):
        x, y = rng.uniform(-90, 90), rng.uniform(-110, 40)
        if abs(x) < 11 and -16 < y < 20:
            continue
        if abs(x) < 9 and y < 20:                                    # 발자국 길
            continue
        if abs(x) < 16 and y < -40:                                  # 성 쪽으로 열린 길
            continue
        snow_pine(T, x, y, rng.uniform(1.1, 2.4), sn, leaf, leaf2, trunk)
    T.build()
    R = Batch("csf_rocks")
    rock = CK.stone_dark()
    for (x, y) in ((-14, -6), (15, -9), (-13, 4), (13, 6)):
        R.cone((x, y, 0), 1.6, 0.6, 1.6, rock, 6, rng.uniform(0, 1))
        R.cone((x, y, 1.4), 0.9, 0.3, 0.4, sn, 6)
    R.box((14.0, -3.0, 0.5), (6.0, 1.0, 1.0), mat("csf_log", "#5a3e2a", 0.9), 25)
    R.box((14.0, -3.0, 1.05), (5.6, 0.8, 0.2), sn, 25)
    R.build()
    import ng_kit as N
    try:
        night = bool(lk.get("night"))
        N.fog_field(rng, -40, 40, -60, 10, n=14 if night else 6, hmin=4.0, hmax=9.0, density=0.5 if night else 0.25,
                    color="#b8c4dc" if night else "#f0e8f0")
    except Exception as e:
        print("fog", e)
    if lk.get("night"):
        CK.lights([(0, 6, 10, 500)], color=(0.7, 0.78, 1.0), radius=6.0)

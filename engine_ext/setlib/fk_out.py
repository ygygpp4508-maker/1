# -*- coding: utf-8 -*-
"""fk_out: 눈 덮인 산골짜기의 둥근 대피소 (36편 engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5). 빈 무대 [-7..7, 2..16]
- 대피소: 가운데 (0,-9), 반지름 8, 높이 약 8. 문은 가운데 앞 (0,0.4), 폭 3.6, 높이 5. 둥근 창 둘 (±4.3,-3.3, z 3.4) 에 노란 불빛, 굴뚝 (-3.6,-10.4) 에 연기.
- 양옆 눈 둔덕과 전나무, 뒤로 산. 눈발은 세트에 들어 있음 (storm: 화면 왼쪽에서 오른쪽으로 몰아침 / night: 조용히 내림).
룩: fk_out_storm, fk_out_night
"""
import math

import fk_kitc as F

K, W, M, ss = F.K, F.W, F.M, F.K.ss


def height(x, y):
    ax, d = abs(x), math.hypot(x, y + 9.0)
    h = 5.2 * ss((ax - 8.5) / 15.0) * (1.0 + 0.22 * math.sin(y * 0.16 + (0.5 if x > 0 else 2.2))) * (1 - 0.35 * ss((y - 12.0) / 16.0))
    h = max(h, 2.7 * math.exp(-((d - 8.2) / 2.3) ** 2) * ss((ax - 2.7) / 2.8) * (1.0 + 0.25 * math.sin(x * 0.9)))        # 돔 둘레에 쌓인 눈
    return h + 4.5 * ss((-20.0 - y) / 40.0) - 2.0 * ss((y - 34.0) / 40.0)


def build(rng, lk):
    night = lk.get("fk") == "night"

    def mk(nm):
        n = K.Nodes(nm, 0.9, 0.08)
        return n.done(n.blotch("#e2e8f0", "#d6deea", 0.05))
    K.grid_mesh("fk_c_ognd", K.steps((-170, -30, 7), (-30, 30, 0.9), (30, 170, 7)), K.steps((-170, -44, 7), (-44, 34, 0.9), (34, 170, 7)), height, K.cached("fk_c_osnow", mk))
    F.shelter(True)
    K.light((0.0, 2.4, 6.6), "#ffcf7a", 90.0, 0.6)
    F.smoke(-3.6, -10.4, 9.9, 1.0, "#c2ccda" if not night else "#a9b2c4", 5, 4.5, -5.0 if not night else -1.6)
    wd, lf, sn = M("fk_c_bark", "#5f4c48", 0.9, spec=0.06), F.leaf_mat("fk_c_firw", "#2c5560", "#4a7c80"), M("fk_c_cap", "#e4ebf5", 0.92, spec=0.08)
    B, G = K.Batch("fk_c_firs"), K.Batch("fk_c_firsn")
    for x, y, s in ((-13.0, -11.0, 1.25), (-18.5, -17.0, 1.6), (13.2, -13.0, 1.4), (19.0, -7.0, 1.5), (-9.0, -24.0, 1.5), (8.0, -26.0, 1.7), (-15.5, 1.0, 1.1), (15.8, 4.0, 1.2),
                    (-15.5, 15.0, 1.2), (15.5, 18.0, 1.3), (-11.0, 34.0, 1.4), (12.0, 37.0, 1.5), (1.0, 46.0, 1.5), (27.0, -26.0, 1.8), (-28.0, -28.0, 1.8)):
        F.fir(B, G, x, y, height(x, y), s, wd, lf, sn, rng)
    K.smooth(B.build(), 40)
    K.smooth(G.build(), 50)
    st = M("fk_c_rock", "#6f7c90", 0.9, spec=0.1)
    B = K.SB("fk_c_lump")                                                                  # 눈 덮인 둥근 바위
    for x, y, r in ((9.6, 6.0, 1.3), (-9.8, 9.5, 1.1), (-10.2, -1.0, 1.4), (10.4, 13.0, 1.2)):
        z = height(x, y)
        K.ball(B, (x, y, z + 0.2 * r), r, r * 0.9, r * 0.75, st, 28, 15)
        K.ball(B, (x, y, z + 0.62 * r), r * 0.93, r * 0.84, r * 0.52, sn, 28, 14)
    B.build()
    F.ring_of_mountains("fk_c_mt", F.slope_mat("fk_c_mtw", "#64789a", "#c9d6e8"), 0.8 if not night else 1.0)
    F.snowfall(72 if not night else 40, -7.0, 8.0, rng, not night)
    K.front_fill("#dfe9fb" if not night else "#c4d2ff", 0.6)

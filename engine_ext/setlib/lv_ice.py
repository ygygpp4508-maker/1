# -*- coding: utf-8 -*-
"""lv_ice: 얼음 고갯길 (32편 engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5). 빈 무대 [-9..9, -8..16]
- 무대는 평평한 눈길. 뒤(y -14 부터)로 길이 완만히 올라가고 양옆은 눈 언덕.
- 푸른 얼음 기둥 무리와 눈 덮인 바위: x ±11 바깥, 뒤 y -13 부근.
- 뒤 멀리 큰 설산 (0,-230), 양옆 작은 설산, 하늘에 옅은 오로라 띠. 반대쪽(+y)에도 언덕과 설산.
룩: lv_ice_day
"""
import math

import lv_kitd as V

K, W, M = V.K, V.W, V.M
ss = K.ss


def path_x(y):
    return 0.0 if y > -8 else 5.0 * math.sin((y + 8) * 0.055) * ss((-8 - y) / 14.0)


def height(x, y):
    side = ss((abs(x - path_x(y)) - 9.8) / 17.0)
    hill = side * (6.6 + 1.7 * math.sin(y * 0.11 + (1.0 if x > 0 else 2.6)) + 1.1 * math.sin(x * 0.17 + y * 0.05))
    hill *= 1.0 - 0.45 * ss((y - 14.0) / 16.0)                                     # 카메라 자리(앞) 언덕은 낮게
    up = 7.0 * ss((-13.0 - y) / 60.0) - 3.0 * ss((y - 34.0) / 40.0)                  # 뒤로 오르막, 앞으로 내리막
    return hill + up


def snow():
    def mk(nm):
        n = K.Nodes(nm, 0.85, 0.12)
        col = n.blotch("#dde8f5", "#d0dff1", 0.05)
        wob = n.math("MULTIPLY", n.math("SINE", n.math("MULTIPLY", n.y, 0.33)), 0.7)
        r = V.D.ramp01(n, n.math("ABSOLUTE", n.math("ADD", n.x, wob)), 6.4, 3.4)
        r = n.math("MULTIPLY", r, V.D.ramp01(n, n.y, -16.0, -7.0))
        return n.done(n.mix(n.math("MULTIPLY", r, 0.8), col, "#b9d7ee"))             # 가운데 푸르스름한 언 길 (부드러운 경계)
    return K.cached("lv_i_snow", mk)


def build(rng, lk):
    ice = V.grade("lv_i_ice", [(-0.5, "#5aa6de"), (3.0, "#86c8ee"), (7.5, "#c8ecfa")], 0.28, 0.5)
    ice2 = V.grade("lv_i_ice2", [(0.0, "#4f94d4"), (5.0, "#78b9e6"), (12.0, "#bfe6f7")], 0.3, 0.5)
    st, sn = M("lv_i_rock", "#6f82a6", 0.9, spec=0.12), M("lv_i_cap", "#e2ecf8", 0.9, spec=0.1)
    K.grid_mesh("lv_i_ground", K.steps((-170, -46, 8), (-46, 46, 1.6), (46, 170, 8)), K.steps((-170, -70, 6), (-70, 60, 1.6), (60, 170, 7)), height, snow())
    # ---------------- 얼음 기둥 (무대 옆과 뒤)
    for i, (x, y, s, n, m) in enumerate((
            (11.6, -9.5, 1.25, 5, ice), (-12.0, -7.5, 1.1, 4, ice), (-9.6, -16.5, 1.5, 5, ice2), (9.4, -21.0, 1.7, 5, ice2),
            (13.4, 2.0, 1.0, 4, ice), (-13.6, 5.5, 1.2, 5, ice), (14.0, 13.5, 1.15, 4, ice), (-14.6, 17.0, 1.0, 4, ice),
            (-18.0, -28.0, 2.1, 5, ice2), (19.0, -34.0, 2.3, 5, ice2), (14.5, 36.0, 1.6, 5, ice2), (-13.0, 41.0, 1.8, 5, ice2))):
        V.crystals("lv_i_cr%d" % i, x, y, s, m, rng, n, height(x, y) - 0.2, 1.0 if x > 0 else -1.0)
    # ---------------- 눈 덮인 바위
    for i, (x, y, r, h) in enumerate((
            (8.6, -13.2, 1.9, 2.3), (-6.6, -12.6, 1.4, 1.6), (-14.6, -12.5, 2.6, 3.8), (15.6, -14.5, 3.0, 4.2), (13.0, -3.2, 1.6, 1.9), (-12.6, -1.2, 1.7, 2.1),
            (-12.8, 11.4, 1.5, 1.8), (13.0, 8.0, 1.4, 1.6), (-5.0, -30.0, 2.6, 3.2), (12.6, 20.5, 1.7, 2.0), (-12.4, 23.5, 1.8, 2.2), (9.5, 44.0, 2.6, 3.2))):
        V.rock("lv_i_rk%d" % i, x, y, height(x, y) - 0.25, r, h, st, sn, rng)
    # ---------------- 설산
    mt = V.slope_mat("lv_i_mt", "#6c8fc4", "#eaf3fc")
    V.mountain("lv_i_m0", 6.0, -235.0, 150.0, 92.0, 0.7, mt, 7, 11.0)
    V.mountain("lv_i_m1", 96.0, -215.0, 95.0, 52.0, 2.1, mt, 6)
    V.mountain("lv_i_m2", -92.0, -205.0, 90.0, 47.0, 3.4, mt, 6)
    V.mountain("lv_i_m3", 12.0, 250.0, 140.0, 74.0, 4.6, mt)
    V.mountain("lv_i_m4", 110.0, 220.0, 95.0, 50.0, 5.2, mt, 6)
    V.mountain("lv_i_m5", -100.0, 225.0, 100.0, 54.0, 1.4, mt, 6)
    far = M("lv_i_far", "#c4d6ee", 0.95, spec=0.05)
    V.S.plane("lv_i_farp", -1500, -1500, 1500, 1500, -6.5, far)
    V.aurora([("#8ff0cf", 0.34, 0.13, 0.035, 0.4, 0.5), ("#c3b0f6", 0.47, 0.13, 0.04, 1.6, 0.45)])
    K.front_fill("#e4eeff", 0.4)

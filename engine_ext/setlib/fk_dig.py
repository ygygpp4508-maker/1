# -*- coding: utf-8 -*-
"""fk_dig: 봄, 무너진 대피소를 파낸 자리 (36편 engine_ext 2026-12, 전부 직접 모델링, 글씨 없음).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0, 캐릭터 키 약 5). 빈 무대 [-6..6, -3..14]
- 얕은 구덩이: 바닥은 흙(평평 z 0), 옆은 녹다 만 눈 벽 (x ±7.4 부터 올라가 높이 약 2.6), 앞(+y)은 트여 있음.
- 받쳐진 콘크리트 판: 받치는 면 z 5.9, x -5..5, y -3..1, 두께 0.9. 떠 있는 판이라 인형들이 두 팔로 받쳐야 자연스러움.
- 뒤: 남은 돔 벽 (가운데 (0,-9), 높이 2~5.5), 부서진 조각. 눈 벽 위에 풀, 새싹, 노란 꽃. 둘레에 전나무와 눈 덮인 산.
룩: fk_dig_spring
"""
import math

import fk_kitc as F

K, W, M, ss = F.K, F.W, F.M, F.K.ss


def height(x, y):
    ax = abs(x)
    d = min(8.3 - math.hypot(x, y + 9.0), 0.0)                                              # 돔 안쪽 바닥
    out = min(max(ax - 7.3 - 0.35 * math.sin(y * 0.7 + (0 if x > 0 else 2)), -5.5 - y), -d)
    if y > -5.5:
        out = min(ax - 7.3 - 0.35 * math.sin(y * 0.7 + (0 if x > 0 else 2)), max(-d, 0.0) if y < -5 else 1e9)
    h = ss(out / 2.6) * (2.6 + 0.4 * math.sin(x * 0.31 + y * 0.23) + 0.3 * math.sin(y * 0.5 + 1.0))
    h *= 1.0 - 0.72 * ss((y - 13.0) / 16.0)
    r = math.hypot(x, y)
    return h + 5.0 * ss((r - 26.0) / 60.0) * (0.7 + 0.3 * math.sin(x * 0.05 + y * 0.04)) * (0.5 if y > 0 else 1.0)


def ground():
    """구덩이 바닥은 흙, 옆은 눈, 위는 풀과 남은 눈 (경계는 재질 안에서만, 큰 덩어리)."""
    def mk(nm):
        n = K.Nodes(nm, 0.93, 0.07)
        r = lambda v, a, b: F.D.ramp01(n, v, a, b)                                          # noqa: E731
        earth = n.blotch("#a27c58", "#94704e", 0.09)
        grass = n.blotch("#8cc05a", "#79b14e", 0.07)
        f = F.noise(n, 0.075)
        top = n.mix(r(f, 0.53, 0.57), grass, "#e6eef7")                                       # 위: 풀밭에 남은 눈
        col = n.mix(r(n.z, 1.9, 2.3), "#dce7f3", top)
        return n.done(n.mix(r(n.z, 0.12, 0.34), earth, col))
    return K.cached("fk_c_digg", mk)


def slab(con):
    """받쳐진 천장 판: 삐뚤한 둘레, 평평한 아랫면 z 5.9, 위에 녹다 만 눈과 새싹."""
    P = [(5.3, -3.2), (5.1, -1.4), (5.5, -0.5), (5.05, 1.05), (3.2, 1.3), (1.4, 1.05), (-0.6, 1.35), (-2.7, 1.05), (-4.2, 1.3), (-5.2, 1.0), (-5.45, -0.9), (-5.1, -2.0),
         (-5.35, -3.1), (-3.0, -3.35), (-0.5, -3.1), (2.2, -3.4)]
    B = K.Batch("fk_c_slab")
    K.loft(B, [[(x * k, -1.0 + (y + 1.0) * k, z) for x, y in P] for z, k in ((5.9, 1.0), (6.5, 1.01), (6.82, 0.965))], con)
    K.bev(B.build(), 0.08)
    B = K.SB("fk_c_slabs")
    sn = M("fk_c_cap", "#e4ebf5", 0.92, spec=0.08)
    for x, y, rx, ry, h in ((-1.9, -0.5, 2.3, 1.5, 0.62), (0.9, -0.9, 2.0, 1.5, 0.5), (3.7, -0.4, 1.3, 1.1, 0.42), (-4.2, -1.6, 1.0, 1.1, 0.4)):
        K.ball(B, (x, y, 6.76), rx, ry, h, sn, 40, 14)
    B.build()


def build(rng, lk):
    K.grid_mesh("fk_c_gnd", K.steps((-170, -30, 7), (-30, -12, 1.5), (-12, 12, 0.5), (12, 30, 1.5), (30, 170, 7)),
                K.steps((-170, -40, 7), (-40, -19, 1.5), (-19, 26, 0.55), (26, 44, 1.5), (44, 170, 7)), height, ground())
    con, con2 = F.ruin()
    slab(con)
    B = K.Batch("fk_c_rub")                                                              # 부서진 큰 조각
    for x, y, z, sx, sy, sz, yaw in ((-6.0, -5.2, 0.5, 2.0, 1.5, 1.5, 24), (-4.2, -7.0, 0.6, 2.4, 1.7, 1.7, -18), (5.7, -5.6, 0.6, 2.3, 1.6, 1.8, -30), (3.2, -7.6, 0.4, 1.9, 1.5, 1.3, 14),
                                     (0.2, -9.2, 0.5, 2.7, 1.9, 1.5, 38), (6.3, -4.0, 0.3, 1.0, 0.9, 0.9, 12), (-6.6, -3.7, 0.25, 0.9, 0.9, 0.8, 50)):
        B.box((x, y, z), (sx, sy, sz), con if sx > 2 else con2, yaw)
    K.bev(B.build(), 0.12)
    # ---------------- 새싹과 노란 꽃 (무대 밖)
    gr, pt, ht = M("fk_c_stem", "#5fa544", 0.8, spec=0.1), M("fk_c_petal", "#ffd23c", 0.7, spec=0.12), M("fk_c_heart", "#ee9a2c", 0.7, spec=0.12)
    B = K.SB("fk_c_flw")
    n = 0
    for i in range(400):
        s = 1 if i % 2 else -1
        x, y = s * rng.uniform(6.5, 13.5), rng.uniform(-5.0, 20.0)
        z = height(x, y)
        if 0.12 < z < 2.1 or n >= 58:
            continue
        n += 1
        (F.flower if i % 3 else F.sprout)(*((B, x, y, z, rng.uniform(0.85, 1.2)) + ((gr, pt, ht, rng) if i % 3 else (gr, rng))))
    for x, y, s in ((-6.5, -2.2, 1.0), (6.6, -1.6, 1.1), (-6.7, 3.2, 1.1), (6.6, 5.4, 1.0), (-1.9, -5.6, 1.1), (1.7, -5.3, 1.2), (2.4, -5.9, 0.9)):
        F.flower(B, x, y, 0.0, s, gr, pt, ht, rng)
    for x, y in ((-0.3, -5.1), (0.6, -6.2), (-2.8, -5.2), (3.3, -5.0)):
        F.sprout(B, x, y, 0.0, 1.1, gr, rng)
    for x, y in ((-4.5, -1.2), (2.6, -1.1), (4.8, -1.3)):                                    # 판 위에 난 싹
        F.sprout(B, x, y + 1.9, 6.78, 1.1, gr, rng)
    B.build()
    # ---------------- 전나무와 산
    wd, lf, sn = M("fk_c_bark", "#7a5a48", 0.9, spec=0.06), F.leaf_mat("fk_c_fir", "#2f6a4e", "#5a9a62"), M("fk_c_cap", "#e4ebf5", 0.92, spec=0.08)
    B, G = K.Batch("fk_c_firs"), K.Batch("fk_c_firsn")
    for x, y, s in ((-13.5, -15.0, 1.25), (-19.0, -21.0, 1.6), (13.0, -17.5, 1.4), (19.5, -14.0, 1.5), (-6.5, -26.0, 1.3), (7.0, -28.0, 1.5), (-18.0, -2.0, 1.2), (18.5, 1.0, 1.3),
                    (-17.5, 14.0, 1.2), (17.0, 17.0, 1.3), (-13.0, 32.0, 1.4), (14.0, 35.0, 1.5), (-4.0, 44.0, 1.4), (27.0, -30.0, 1.7), (-28.0, -33.0, 1.8)):
        F.fir(B, G, x, y, height(x, y), s, wd, lf, sn if rng.random() < 0.75 else None, rng, False)
    K.smooth(B.build(), 40)
    K.smooth(G.build(), 50)
    F.ring_of_mountains("fk_c_mt", F.slope_mat("fk_c_mtm", "#7fa0bc", "#edf4fb"))
    K.front_fill("#fff4e2", 0.75)
    K.area((0.0, 6.5, 2.2), "#fff0d8", 90.0, size=7.0)

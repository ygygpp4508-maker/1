# -*- coding: utf-8 -*-
"""dr_desert: 23편 사막 (engine_ext 2026-12, 전부 직접 모델링).

배치 (+y 카메라 쪽, +y 에서 보면 +x 가 화면 왼쪽, 바닥 z=0)
- 가운데 [-12..12,-14..16] 완전히 평평한 모래 (z=0). 그 밖은 부드러운 모래 언덕 (높이 2~14), 멀리 지평선까지 모래.
- 선인장 (15,-12) (-15.5,-15) (-19,3) (20,2) (6,-27), 둥근 바위 (-13.5,-9.5) (16.5,9) (12.5,-19).
- 천막 하나: (-15,-34), 크림색 + 굵은 주황 띠. 문 소품 자리: (0,-8,0) 을 추천.
룩: dr_desert_day.
"""
import math
import random

import cl_kit as C
import dr_kita as D
import sets as S

# (꼭대기 가운데 x, y, 능선 반길이, 바람받이 폭, 높이, 능선 방향 각도, 휨)
DUNES = ((-34, -32, 34, 24, 8.0, 12, 0.006), (36, -40, 36, 26, 9.5, -14, 0.006), (0, -66, 46, 26, 9.0, 4, 0.004), (-60, -74, 50, 30, 14.0, 10, 0.004),
         (62, -84, 52, 32, 15.0, -8, 0.004), (-40, 2, 26, 18, 5.0, 70, 0.006), (42, -4, 28, 18, 5.6, -72, 0.006), (4, -108, 70, 30, 15.0, -3, 0.002),
         (-30, 34, 26, 14, 3.4, -10, 0.005), (30, 36, 28, 14, 3.6, 10, 0.005))


def height(x, y):
    h = 0.0
    for (cx, cy, L, W, H, ang, bend) in DUNES:
        a = math.radians(ang)
        u = (x - cx) * math.cos(a) + (y - cy) * math.sin(a)
        v = -(x - cx) * math.sin(a) + (y - cy) * math.cos(a) + bend * u * u
        if abs(u) > L or v > W or v < -W * 0.75:
            continue
        p = 1.0 - (v / W if v > 0 else -v / (W * 0.75))
        prof = D.ss(p) * 0.55 + p * 0.45                                # 능선은 살짝 뾰족, 발치는 부드럽게
        prof -= 0.05 * math.exp(-(v / 1.6) ** 2)                        # 능선 끝만 둥글게 (계단 가장자리 방지)
        h = D.smax(h, H * max(prof, 0.0) * D.ss(1.0 - abs(u) / L), 1.2) if H * prof > 0.02 else h
    k = D.ss(max(abs(x) - 12.0, y - 16.0, -14.0 - y) / 9.0)
    wave = 0.22 * (math.sin(x * 0.21 + y * 0.13) + math.sin(y * 0.27 - x * 0.09)) + 0.3
    return (h + wave) * k


def sand_mat(name):
    n = D.Nodes(name, 0.9, 0.12)
    return n.done(n.blotch("#f0c988", "#e8bb76", 0.05))


def cactus(B, F, x, y, s, m, arms):
    z = height(x, y)
    D.capsule(B, (x, y, z - 0.5), (x, y, z + 5.6 * s), 0.85 * s, m, 54, 9, 0.09)
    for (sd, z0, up, r) in arms:
        ex = x + sd * 1.75 * s
        D.capsule(B, (x, y, z + z0 * s), (ex, y + 0.12 * s, z + (z0 + 0.25) * s), r * s, m, 42, 7, 0.08)
        D.capsule(B, (ex, y + 0.12 * s, z + (z0 + 0.25) * s), (ex, y + 0.12 * s, z + (z0 + up) * s), r * 1.04 * s, m, 42, 7, 0.08)
    pk, ye = D.M("dr_cf", "#f0708e", 0.7), D.M("dr_cf2", "#ffd45e", 0.7)
    for k in range(5):
        q = 2 * math.pi * k / 5
        D.ball(F, (x + math.cos(q) * 0.27 * s, y + math.sin(q) * 0.27 * s, z + 6.5 * s), 0.25 * s, 0.25 * s, 0.17 * s, pk, 18, 10)
    D.ball(F, (x, y, z + 6.56 * s), 0.18 * s, 0.18 * s, 0.17 * s, ye, 16, 9)


def tent(B, x, y):
    """팔각 천막: 크림 천 + 굵은 주황 띠 + 열린 입구 (+y)."""
    z = height(x, y)
    cr, ora = D.M("dr_tn_cream", "#fbeed2", 0.9, spec=0.1), D.M("dr_tn_or", "#e2703e", 0.9, spec=0.1)
    pole, inn = D.M("dr_tn_pole", "#8c5c38", 0.7), D.M("dr_tn_in", "#7a3f34", 0.95)
    n = 8

    def P(i, r, zz):
        a = 2 * math.pi * (i + 0.5) / n + math.pi / 2 - 2 * math.pi / n
        return (x + r * math.cos(a), y + r * math.sin(a), z + zz)
    for i in range(n):
        vs, fs = B.parts.setdefault(ora if i % 2 else cr, ([], []))      # 지붕 조각 (굵은 줄)
        o = len(vs)
        vs += [P(i, 6.3, 4.3), P(i + 1, 6.3, 4.3), P(i + 1, 2.6, 6.6), P(i, 2.6, 6.6), P(i, 0.12, 9.4), P(i + 1, 0.12, 9.4)]
        fs += [(o, o + 1, o + 2, o + 3), (o + 3, o + 2, o + 5, o + 4)]
        vs, fs = B.parts.setdefault(cr if i % 2 else ora, ([], []))      # 처마 드림
        o = len(vs)
        vs += [P(i, 6.38, 4.36), P(i + 1, 6.38, 4.36), P(i + 1, 6.38, 3.5), P(i + 0.5, 6.2, 3.1), P(i, 6.38, 3.5)]
        fs.append((o, o + 4, o + 3, o + 2, o + 1))
        if i != 0:                                                       # 옆 천 (입구 한 칸 비움)
            vs, fs = B.parts.setdefault(cr, ([], []))
            o = len(vs)
            vs += [P(i, 5.7, -1.0), P(i + 1, 5.7, -1.0), P(i + 1, 5.7, 4.5), P(i, 5.7, 4.5)]
            fs.append((o, o + 1, o + 2, o + 3))
        a = P(i, 5.95, 0.0)
        D.cyl(B, (a[0], a[1], z - 1.0), (0, 0, 1), 0.2, 5.4, pole, sides=12)
    B.cone((x, y, z - 1.0), 5.0, 5.0, 5.0, inn, sides=24)                # 안쪽 어두운 덩어리
    D.cyl(B, (x, y, z + 9.0), (0, 0, 1), 0.2, 1.7, pole, sides=12)
    D.ball(B, (x, y, z + 10.8), 0.42, 0.42, 0.42, D.M("dr_tn_gold", "#ecb944", 0.4), 18, 10)


def build(rng, lk):
    rng = random.Random(2304)
    S.plane("dr_ds_far", -1600, -1600, 1600, 1600, -0.7, D.M("dr_ds_far", "#ecc27e", 0.95, spec=0.1))
    D.terrain("dr_ds_ground", height, -110, 110, -150, 60, 1.25, D.cached("dr_ds_sand", sand_mat))
    G, F = D.SB("dr_ds_cactus"), D.SB("dr_ds_flower")
    g1, g2 = D.M("dr_cc1", "#6bb476", 0.75, spec=0.15), D.M("dr_cc2", "#58a46c", 0.75, spec=0.15)
    cactus(G, F, 15.0, -12.0, 1.1, g1, ((1, 2.2, 2.4, 0.5), (-1, 3.0, 1.9, 0.46)))
    cactus(G, F, -15.5, -15.0, 1.3, g2, ((-1, 2.0, 2.7, 0.5), (1, 3.1, 1.6, 0.46)))
    cactus(G, F, -19.0, 3.0, 0.9, g1, ((1, 2.4, 2.0, 0.5),))
    cactus(G, F, 20.0, 2.0, 1.0, g2, ((-1, 2.4, 2.2, 0.5),))
    cactus(G, F, 6.0, -27.0, 1.2, g1, ((1, 2.0, 2.4, 0.5), (-1, 2.9, 2.0, 0.48)))
    G.build()
    F.build()
    R = D.SB("dr_ds_rock")
    rk = [D.M("dr_rk%d" % i, c, 0.9, spec=0.12) for i, c in enumerate(("#c98a62", "#b87a56", "#d79a70"))]
    for i, (x, y, r) in enumerate(((-13.5, -9.5, 1.5), (-15.6, -8.4, 0.95), (16.5, 9.0, 1.4), (18.4, 9.8, 0.9), (12.5, -19.0, 1.9), (15.2, -20.0, 1.2), (-20.0, -24.0, 2.3), (-15.5, 11.5, 1.1))):
        C.K.lump(R, (x, y, height(x, y) + r * 0.3), r * 1.25, r, r * 0.85, rk[i % 3], rng, 28, 16, 0.06)
    R.build()
    T = C.Batch("dr_ds_tent")
    tent(T, -15.0, -34.0)
    T.build()

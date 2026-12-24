"""wz_tower: 10편 각인의 탑 내부 (지팡이 수여식). 원통 석벽 안쪽 전체가 지팡이 꽂이 칸(벌집),
꼭대기 유리 돔으로 달빛이 기둥처럼 내려오고, 가운데 돌단 위에 수정 구슬(소품 crystal_orb)이 뜬다.

배우 무대: 원점 둘레 원형 바닥 (반지름 13). 돌단은 뒤(0, -6), 구슬은 돌단 위 z 3.4.
룩: wz_tower (기본). (engine_ext 2026-12)
"""
import math

import ng_kit as N
import sets as S
import wz_kit as Z
from sets import Batch, emit_mat, mat, plane

RIN = 14.0
H = 42.0


def build(rng, lk):
    plane("wzt_under", -200, -200, 200, 200, -0.05, Z.M("wzt_under", "#1a1820", 0.95))
    G = Batch("wzt_floor")
    G.cone((0, 0, 0), RIN + 1, RIN + 1, 0.1, Z.stone(), sides=48)
    tile = Z.M("wzt_tile", "#5a5660", 0.85)
    gold = Z.M("wzt_inlay", "#b8964a", 0.4)
    for r in (4.0, 8.0, 11.5):                                                     # 원형 금 상감
        for k in range(int(r * 6)):
            a = 2 * math.pi * k / int(r * 6)
            G.box((math.cos(a) * r, math.sin(a) * r, 0.11), (2 * math.pi * r / int(r * 6) * 0.9, 0.12, 0.02), gold,
                  math.degrees(a) + 90)
    for k in range(16):                                                            # 방사형 줄
        a = 2 * math.pi * k / 16
        G.box((math.cos(a) * 8, math.sin(a) * 8, 0.105), (7.0, 0.1, 0.02), tile, math.degrees(a))
    G.build(shadows=False)

    W = Batch("wzt_wall")
    wall = Z.stone_dark()
    cell = Z.M("wzt_cell", "#1e1a1c", 0.95)
    woods = [Z.M("wzt_w%d" % i, c, 0.6) for i, c in enumerate(("#f1ece2", "#2b2320", "#8a3f2a", "#8b6a44", "#9a8462",
                                                               "#6a4a30"))]
    tips = [emit_mat("wzt_tip_s", "#cfe8ff", 4.0), emit_mat("wzt_tip_a", "#ff6a4a", 3.0), emit_mat("wzt_tip_b", "#ffb060", 2.0)]
    ncol = 64
    for k in range(ncol):                                                          # 원통 벽 (판 64장)
        a = 2 * math.pi * (k + 0.5) / ncol
        W.box((math.cos(a) * (RIN + 0.6), math.sin(a) * (RIN + 0.6), H / 2), (2 * math.pi * RIN / ncol + 0.15, 1.2, H),
              wall, math.degrees(a) + 90)
    rows = 30
    for r in range(rows):
        z = 2.2 + r * 1.25
        for k in range(ncol):
            a = 2 * math.pi * (k + (0.5 if r % 2 else 0.0)) / ncol
            cx, cy = math.cos(a) * (RIN - 0.02), math.sin(a) * (RIN - 0.02)
            W.box((cx, cy, z), (1.0, 0.1, 0.95), cell, math.degrees(a) + 90)       # 어두운 칸
            if rng.random() < 0.9:
                g = rng.choices(range(6), weights=(1, 3, 4, 5, 5, 4))[0]
                L = 1.1
                dz = rng.uniform(-0.15, 0.15)
                W.box((math.cos(a) * (RIN - L / 2), math.sin(a) * (RIN - L / 2), z + dz),
                      (L, 0.15, 0.15), woods[g], math.degrees(a) + rng.uniform(-6, 6))
                if g < 3 and rng.random() < 0.7:
                    W.box((math.cos(a) * (RIN - L), math.sin(a) * (RIN - L), z + dz), (0.16, 0.16, 0.16), tips[g],
                          math.degrees(a))
    for z in (1.0, 20.0, H - 0.5):                                                 # 돌 띠
        for k in range(ncol):
            a = 2 * math.pi * (k + 0.5) / ncol
            W.box((math.cos(a) * (RIN - 0.3), math.sin(a) * (RIN - 0.3), z), (2 * math.pi * RIN / ncol + 0.2, 0.7, 0.8),
                  Z.stone(), math.degrees(a) + 90)
    W.build()

    B = Batch("wzt_room")
    st = Z.stone()
    B.cone((0, -6, 0), 3.4, 3.4, 0.5, st, sides=8)                                # 돌단 (3단)
    B.cone((0, -6, 0.5), 2.8, 2.8, 0.5, st, sides=8)
    B.cone((0, -6, 1.0), 2.0, 2.0, 0.5, Z.stone_dark(), sides=8)
    B.cone((0, -6, 1.5), 0.7, 0.5, 1.0, st, sides=8)                              # 받침
    B.cone((0, -6, 2.5), 1.1, 1.1, 0.2, gold, sides=8)
    # 꼭대기 유리 돔 + 달빛 기둥
    for k in range(48):                                                            # 돔 아래 돌 고리
        a = 2 * math.pi * k / 48
        B.box((math.cos(a) * (RIN * 0.88), math.sin(a) * (RIN * 0.88), H + 0.5), (2 * math.pi * RIN / 48 + 0.2, RIN * 0.3, 1.0),
              Z.stone_dark(), math.degrees(a) + 90)
    B.cone((0, 0, H + 1.0), RIN * 0.75, 2.0, 7.0, emit_mat("wzt_dome", "#9fb8ff", 1.6), sides=32)
    for k in range(12):
        a = 2 * math.pi * k / 12
        B.box((math.cos(a) * RIN * 0.4, math.sin(a) * RIN * 0.4, H + 4.0), (0.3, RIN * 0.75, 0.3), Z.M("wzt_rib", "#2a2a30", 0.6),
              math.degrees(a))
    B.cone((0, 0, H + 0.6), RIN * 0.78, RIN * 0.78, 0.1, emit_mat("wzt_glass", "#7a8ed8", 0.7), sides=32)
    # 벽 촛대 (12개) + 높이 떠 있는 초 무리
    lp = []
    for k in range(12):
        a = 2 * math.pi * k / 12 + 0.13
        x, y = math.cos(a) * (RIN - 0.8), math.sin(a) * (RIN - 0.8)
        B.box((x, y, 3.0), (0.5, 0.5, 0.25), gold, math.degrees(a))
        B.cone((x, y, 3.1), 0.12, 0.12, 0.5, Z.M("wzt_candle", "#f0e6d0", 0.8), sides=8)
        B.cone((x, y, 3.6), 0.07, 0.0, 0.22, emit_mat("wzt_flame", "#ffb050", 8.0), sides=6)
        lp.append((x * 0.95, y * 0.95, 3.9, 50.0))
    for k in range(22):
        a = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(4, 11)
        z = rng.uniform(12, 26)
        x, y = math.cos(a) * r, math.sin(a) * r
        B.cone((x, y, z), 0.1, 0.1, 0.4, Z.M("wzt_candle", "#f0e6d0", 0.8), sides=6)
        B.cone((x, y, z + 0.4), 0.06, 0.0, 0.18, emit_mat("wzt_flame", "#ffb050", 8.0), sides=6)
    # 입구 쪽 (카메라 뒤 +y) 아치 문
    B.box((0, RIN - 0.2, 3.5), (5.0, 1.0, 7.0), Z.M("wzt_door", "#3a2618", 0.8))
    B.build()
    N.lights(lp, color=(1.0, 0.7, 0.38), radius=0.2, shadow=False)
    N.lights([(0, -2, 18, 1400), (0, 6, 8, 600)], color=(0.62, 0.68, 1.0), radius=4.0, shadow=False)
    N.lights([(-8, 4, 6, 400), (8, 4, 6, 400), (0, -10, 8, 400)], color=(1.0, 0.72, 0.42), radius=3.0, shadow=False)
    N.lights([(0, -6, 30, 1600)], color=(0.75, 0.8, 1.0), radius=2.0, shadow=True)

"""gm_arena: 15편 서버 결승 원형 경기장. 가운데 반지름 12 모래 바닥 (0, 0), 둘레 낮은 돌 담 (반지름 12.6),
그 뒤 계단식 관중석 (반지름 14..24), 깃발 기둥, 뒤 (0, -19) 큰 순위 화면 받침 (글씨 순위표는 소품 leaderboard_* 가 -17.6 에),
소원 상자 받침대 (0, -9, 윗면 0.5). 밤에는 둘레 횃불. 룩: gm_day / gm_night / gm_sunset. (engine_ext 2026-12, 직접 모델링)
"""
import math

import gm_kit as K
import sets as S
from sets import Batch, plane


def build(rng, lk):
    night = bool(lk.get("night"))
    lp = []
    plane("gma_out", -400, -400, 400, 400, -0.04, K.grass())
    B = Batch("gma")
    sand = S._noise_mat("gma_sand", "#d8c49a", "#e0cca4", scale=6.0, rough=0.95, bump=0.04, detail=2.0)
    B.cone((0, 0, -0.2), 12.0, 12.0, 0.2, sand, sides=64)                     # 모래 바닥 윗면 0.0
    B.cone((0, 0, -0.2), 2.2, 2.2, 0.24, S.mat("gma_mark", "#c8a878", 0.9), sides=40)   # 가운데 표시 (0.04 위)
    wallm = S._noise_mat("gma_wall", "#cfc6b4", "#c4bba8", scale=5.0, rough=0.85, bump=0.04)
    for k in range(48):                                                         # 낮은 담 (조각 사이 겹치지 않게 살짝 틈)
        a = 2 * math.pi * k / 48
        B.box((math.cos(a) * 12.6, math.sin(a) * 12.6, 0.55), (0.9, 1.56, 1.3), wallm, math.degrees(a))
    trim = S.mat("gma_trim", "#b8463a", 0.6)
    for k in range(48):
        a = 2 * math.pi * k / 48
        B.box((math.cos(a) * 12.6, math.sin(a) * 12.6, 1.24), (1.0, 1.6, 0.14), trim, math.degrees(a))
    # 계단식 관중석 (뒤쪽 반원 + 옆, 앞(카메라 쪽 +y)은 비움)
    seat = S._noise_mat("gma_seat", "#bdb4a2", "#c6bdab", scale=5.0, rough=0.9, bump=0.03)
    for i in range(6):
        r0 = 14.0 + i * 1.8
        z = 0.9 + i * 1.1
        for k in range(40):
            a = math.pi * (1.0 + 1.25 * k / 39) - math.pi * 0.125
            B.box((math.cos(a) * (r0 + 0.9), math.sin(a) * (r0 + 0.9), z / 2 - 0.1), (1.9, 1.25 * math.pi * (r0 + 0.9) / 39 * 0.97, z + 0.2), seat, math.degrees(a))
    cols = ("#d8443a", "#3e7ad8", "#f0c040", "#4aa860")
    for k in range(10):                                                         # 깃발
        a = math.pi * (1.0 + k / 9) - 0.0
        K.banner(B, math.cos(a) * 25.5, math.sin(a) * 25.5, cols[k % 4], h=12.0, yaw=math.degrees(a) + 90)
    # 순위 화면 받침 (앞면 -18.6)
    B.box((0, -19.1, 10.0), (20.0, 1.0, 11.0), S.mat("gma_bframe", "#2e2a3a", 0.6))
    for sx in (-1, 1):
        B.box((sx * 10.6, -19.1, 8.0), (1.4, 1.4, 16.2), K.wood_dark())
    B.box((0, -19.1, 16.3), (23.0, 1.6, 0.6), trim)
    # 소원 상자 받침대 (0, -9): 윗면 0.5
    B.cone((0, -9, -0.1), 1.9, 1.9, 0.35, S.mat("gma_ped", "#8a8494", 0.5), sides=32)
    B.cone((0, -9, -0.1), 1.5, 1.5, 0.6, S.mat("gma_ped2", "#aaa4b4", 0.45), sides=32)
    B.cone((0, -9, -0.1), 1.65, 1.65, 0.42, K.glow("#ffd86a", 1.2), sides=32)
    # 횃불 기둥 (담 위)
    for k in range(8):
        a = 2 * math.pi * k / 8 + math.pi / 8
        x, y = math.cos(a) * 13.4, math.sin(a) * 13.4
        B.cone((x, y, -0.1), 0.35, 0.3, 3.2, S.mat("gma_tpost", "#5a5460", 0.6), sides=8)
        K.torch(B, x, y, 3.6, lk, lp)
    for (x, y, s) in ((-32, 12, 1.3), (32, 12, 1.3), (-30, 24, 1.2), (30, 24, 1.1), (-14, 30, 1.0), (14, 30, 1.0)):
        K.tree(B, x, y, s)
    B.build()
    F = Batch("gma_far")
    K.far_hills(F, rng, y0=-80.0)
    F.build(shadows=False)
    if night:
        K.lights(lp, color=(1.0, 0.66, 0.34), radius=0.3)
        K.lights([(0, 0, 16, 500.0)], color=(0.62, 0.68, 1.0), radius=3.0, shadow=True)
        K.lights([(0, -9, 2.5, 90.0)], color=(1.0, 0.86, 0.5), radius=0.8)
    else:
        K.lights([(0, -9, 2.5, 40.0)], color=(1.0, 0.86, 0.5), radius=0.8)

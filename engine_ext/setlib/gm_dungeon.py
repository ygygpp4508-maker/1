"""gm_dungeon: 15편 숨겨진 동굴 던전. 가운데 반지름 9 평평한 돌바닥, 둘레 울퉁불퉁한 동굴 벽, 벽 아래 빛나는 푸른 수정
무더기, 돌기둥 6개 (횃불), 위는 검은 동굴 천장(구멍 사이 작은 수정빛). 룩: gm_dungeon. (engine_ext 2026-12, 직접 모델링)
"""
import math

import gm_kit as K
import sets as S
from sets import Batch, plane


def build(rng, lk):
    lp = []
    plane("gmd_floor", -60, -60, 60, 60, 0.0, S._noise_mat("gmd_floor", "#4a4c5c", "#545868", scale=5.0, rough=0.85, bump=0.06, detail=2.0))
    B = Batch("gmd")
    # 가운데 둥근 판석 (바닥 위 0.05)
    B.cone((0, 0, -0.1), 12.0, 12.0, 0.15, S._noise_mat("gmd_slab", "#6a6c7a", "#72748a", scale=4.0, rough=0.8, bump=0.05), sides=40)
    B.cone((0, 0, -0.1), 3.0, 3.0, 0.2, K.glow("#5ac8ff", 0.7), sides=32)
    B.cone((0, 0, -0.1), 2.6, 2.6, 0.24, S.mat("gmd_core", "#3a4a6a", 0.5), sides=32)
    # 동굴 벽: 둘레 바위 덩어리 두 겹
    rd = K.rock_dark()
    for k in range(44):
        a = 2 * math.pi * k / 44 + rng.uniform(-0.04, 0.04)
        r = rng.uniform(22.0, 24.0)
        h = rng.uniform(12, 20)
        K.ball(B, (math.cos(a) * r, math.sin(a) * r, h * 0.35), rng.uniform(4.0, 5.5), rng.uniform(4.0, 5.5), h * 0.7, rd, seg=10, rings=6)
    # 천장 (어둡게, 그림자 없음은 아래 Batch)
    # 돌기둥 + 횃불
    for k in range(6):
        a = 2 * math.pi * k / 6 + math.pi / 6
        x, y = math.cos(a) * 15.0, math.sin(a) * 15.0
        B.cone((x, y, -0.1), 1.0, 0.8, 9.0, K.rock(), sides=8)
        K.torch(B, x - math.cos(a) * 1.0, y - math.sin(a) * 1.0, 4.2, lk, lp)
    # 수정 무더기
    cols = ("#7ad8ff", "#a88aff", "#6af0d0")
    for k in range(26):
        a = 2 * math.pi * rng.uniform(0, 1)
        r = rng.uniform(16.0, 17.8)
        x, y = math.cos(a) * r, math.sin(a) * r
        for j in range(3):
            K.crystal(B, x + rng.uniform(-0.6, 0.6), y + rng.uniform(-0.6, 0.6), rng.uniform(0.7, 1.5), cols[k % 3], tilt=rng.uniform(0, 3))
            lp.append((x, y, 1.5, 25.0)) if j == 0 and k % 3 == 0 else None
    # 작은 돌 부스러기
    for k in range(30):
        a, r = rng.uniform(0, 6.3), rng.uniform(12.6, 15.0)
        K.ball(B, (math.cos(a) * r, math.sin(a) * r, 0.05), rng.uniform(0.3, 0.7), rng.uniform(0.3, 0.7), 0.3, K.rock(), seg=8, rings=5)
    B.build()
    C = Batch("gmd_ceil")
    C.cone((0, 0, 19.0), 30.0, 12.0, 6.0, rd, sides=24)
    C.build(shadows=False)
    K.lights([p for p in lp if p[3] > 50], color=(1.0, 0.62, 0.3), radius=0.3, shadow=False)
    K.lights([p for p in lp if p[3] <= 50], color=(0.45, 0.75, 1.0), radius=0.6)
    K.lights([(0, 0, 9.0, 400.0)], color=(0.5, 0.7, 1.0), radius=3.0, shadow=True)
    K.lights([(0, 10, 5.0, 220.0), (-8, 4, 5.0, 120.0), (8, 4, 5.0, 120.0)], color=(0.7, 0.78, 1.0), radius=2.0)

"""gm_field: 15편 슬라임 들판. 평평한 풀밭 (x ±13, y -10..18), 가운데를 가로지르는 흙길, 뒤 (y -10) 나무 울타리,
오른쪽 뒤 (10, -4) 수풀 사이 숨겨진 길 입구 (빛나는 돌이 울타리 틈으로 이어짐), 왼쪽 뒤 표지판 (-9, -6),
둘레 둥근 나무·바위·꽃, 멀리 언덕과 마을 지붕. 룩: gm_day / gm_sunset. (engine_ext 2026-12, 직접 모델링)
"""
import math

import gm_kit as K
import sets as S
from sets import Batch, plane


def build(rng, lk):
    plane("gmf_grass", -400, -400, 400, 400, 0.0, K.grass())
    B = Batch("gmf")
    # 흙길 (바닥 위 0.04, 아랫면은 땅속)
    path = []
    for k in range(18):
        t = k / 17
        x = -34 + 68 * t
        y = 9.0 - 6.0 * math.sin(t * math.pi * 0.9)
        path.append((x, y))
    for (x0, y0), (x1, y1) in zip(path, path[1:]):
        L = math.hypot(x1 - x0, y1 - y0) + 0.6
        B.box(((x0 + x1) / 2, (y0 + y1) / 2, 0.0), (L, 3.2, 0.1), K.dirt(), math.degrees(math.atan2(y1 - y0, x1 - x0)))
    # 뒤 울타리 (가운데 오른쪽 틈 x 9..12 = 숨겨진 길)
    K.fence(B, -26, -10, 8.6, -10)
    K.fence(B, 12.6, -10, 26, -10)
    # 숨겨진 길: 수풀 두 덩어리 사이, 빛나는 디딤돌이 울타리 틈을 지나 뒤로
    for (x, y, r) in ((8.0, -5.2, 1.6), (7.6, -3.0, 1.2), (12.4, -5.0, 1.7), (12.8, -2.8, 1.2), (8.2, -8.2, 1.4), (12.6, -8.4, 1.5)):
        K.bush(B, x, y, r, "#3e8a3c")
    stone = K.glow("#9af0ff", 1.6)
    for k, (x, y) in enumerate(((10.2, -1.6), (10.0, -3.6), (10.4, -5.6), (10.1, -7.6), (10.5, -9.8), (10.8, -12.2), (11.4, -14.6))):
        B.cone((x, y, -0.05), 0.55 - 0.03 * k, 0.5 - 0.03 * k, 0.13, stone, sides=10)
    for k in range(5):
        K.tree(B, 7.5 + rng.uniform(-1, 1) - k * 0.5, -16 - k * 3.4, 1.0 + rng.uniform(0, 0.25))
        K.tree(B, 14.5 + rng.uniform(-1, 1) + k * 0.5, -16 - k * 3.4, 1.0 + rng.uniform(0, 0.25))
    # 표지판 (-9, -6)
    B.box((-9, -6, 1.1), (0.26, 0.26, 2.4), K.wood_dark())
    B.box((-9, -5.8, 2.0), (2.6, 0.1, 0.9), K.wood())
    K.text("슬라임 들판", (-9, -5.68, 2.0), 0.36, "#3a2414", emit=0.0)
    # 둘레 나무·바위·꽃
    for (x, y, s) in ((-18, -15, 1.2), (-10, -18, 1.0), (-2, -17, 1.1), (3, -21, 0.9), (20, -14, 1.1), (-22, 2, 1.2),
                      (22, 4, 1.1), (-20, 16, 1.0), (21, 17, 1.2), (-27, -6, 1.3), (28, -6, 1.3), (-6, 26, 1.0), (8, 27, 1.1)):
        K.tree(B, x, y, s)
    rk = K.rock()
    for (x, y, r) in ((-14, -3, 1.0), (16, 10, 1.2), (-6, -8.4, 0.7), (4, -8.0, 0.6), (-16, 12, 0.8)):
        K.ball(B, (x, y, 0.1), r * 1.2, r, r * 0.75, rk, seg=10, rings=6)
    cols = ("#f4f0f0", "#f0c840", "#e86a8a", "#a07ae0")
    for k in range(60):
        x, y = rng.uniform(-24, 24), rng.uniform(-9, 22)
        if abs(y - (9.0 - 6.0 * math.sin((x + 34) / 68 * math.pi * 0.9))) < 2.4 or (6 < x < 14 and y < 0):
            continue
        c = cols[k % 4]
        K.ball(B, (x, y, 0.22), 0.16, 0.16, 0.12, S.mat("gmf_fl%d" % (k % 4), c, 0.7), seg=8, rings=5)
        B.cone((x, y, -0.05), 0.04, 0.03, 0.2, S.mat("gmf_stem", "#3e7a34", 0.9), sides=5)
    B.build()
    F = Batch("gmf_far")
    K.far_hills(F, rng, y0=-70.0)
    for k in range(4):                                   # 멀리 마을 지붕
        K.house(F, -40 + k * 12, -55 - (k % 2) * 6, 0, w=7, d=6, h=4.6, lk=lk, door=False)
    F.build(shadows=False)

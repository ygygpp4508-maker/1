"""gr_shore: 18편 섬 해안, 마지막 새벽 (engine_ext 2026-12, 전부 직접 모델링).

배치 (x 오른쪽 +, y 카메라 쪽 +, 바닥 z=0, 캐릭터 키 약 5)
- 바닥 x -16..16, y -14..14: 모래·자갈 해변 (y < 6 은 z=0 평지), y 6 부터 바다 쪽으로 내려감. 물가 y=8 (바다 z -0.45).
  뒤(-y) 는 풀 덮인 언덕·바위 절벽 (y < -14 부터 솟음). 모래·자갈·풀은 한 장 지형 재질 안에서 섞음.
- 감독관의 배 (6, 14) 뱃머리 -x, 갑판 높이 2.2 (gr_court 의 배와 같은 디자인, 물에 잠기게 깊이만 다름).
  감독관이 서는 배 위 자리 (6, 13, 2.2).
- 씨앗 박는 바위 틈 (-6, -2, 1.2): 큰 바위 두 개 사이, 가운데 낮은 쐐기 바위 윗면 1.2 (씨앗 소품을 놓는 자리).
- 해변 큰 바위 몇 개, 떠밀려 온 통나무 하나.
룩: gr_dawn (기본) / gr_fog / gr_court.
"""
import math
import random

import gr_kit as K
from sets import plane

SEA_Z = -0.45


def _h(x, y):
    beach = -3.0 * K.smooth01((y - 6.0) / 9.0)
    dx = max(-22.0 - x, 0.0, x - 22.0)
    cliff = 9.0 * K.smooth01((-y - 14.0) / 10.0) * (0.75 + 0.15 * math.sin(x * 0.08) + 0.1 * math.sin(x * 0.21 + 1.0))
    side = 4.0 * K.smooth01(dx / 16.0) * K.smooth01((6.0 - y) / 10.0)
    far = 6.0 * K.smooth01((-y - 30.0) / 30.0) * (0.6 + 0.3 * math.sin(x * 0.04))
    return beach + cliff + side + far


H = _h


def build(rng, lk):
    rng = random.Random(1803)
    wither = bool(lk.get("wither"))
    gr = ("#a8904a", "#9a8442") if wither else ("#4e8a3c", "#447c36")
    gm = K.ground_mat("gr_shore_ground_%s" % ("w" if wither else "g"), "#d6c49a", "#c8b68c", scale=0.09, streak=2.0,
                      zones=(("r_lt", 7.0, -6.0, 3.0, 7.0, ("#9a968c", "#8a867e")),      # 자갈 띠 (큰 얼룩)
                             ("r_lt", -12.0, 2.0, 2.0, 6.0, ("#9a968c", "#8a867e")),
                             ("y_lt", -11.0, -15.0, gr),                            # 뒤 언덕 풀
                             ("y_gt", 6.5, 9.0, ("#a89a78", "#9c8e6e"))))           # 젖은 모래
    K.terrain("grs_ground", -150.0, 150.0, -160.0, 60.0, 1.5, _h, gm)
    plane("grs_sea", -900.0, -900.0, 900.0, 900.0, SEA_Z, K.water_mat())
    mats = K.grass_mats(lk)
    rk = K.rock_mat()
    B = K.Batch("grs")
    SB = K.SB("grs_s")
    # ---------------- 씨앗 박는 바위 틈 (-6, -2, 1.2)
    K.lump(SB, (-7.9, -2.0, 0.6), 1.7, 1.5, 1.6, rk, rng, 14, 9, 0.1)          # 왼 바위 (꼭대기 약 2.2)
    K.lump(SB, (-4.1, -2.2, 0.5), 1.6, 1.4, 1.45, rk, rng, 14, 9, 0.1)         # 오른 바위
    K.flat_rock(B, rng, -6.0, -2.0, 1.2, 1.0, 0.9, rk)                         # 가운데 쐐기 (윗면 1.2)
    # ---------------- 배 (6, 14) 갑판 2.2
    K.boat(B, 6.0, 14.0, 2.2, True, depth=3.2)
    # ---------------- 해변 바위, 통나무
    for (x, y, s) in ((12.0, -6.0, 1.6), (-13.0, 4.0, 1.4), (14.0, 3.0, 1.0), (-15.0, -9.0, 2.2), (9.0, -11.0, 1.8),
                      (-2.0, 9.5, 0.9), (16.0, 8.5, 1.3), (-11.0, 9.0, 1.1)):
        K.rock(SB, rng, x, y, _h(x, y), s, rk)
    for _ in range(14):
        x, y = rng.uniform(-18.0, 18.0), rng.uniform(-10.0, 7.0)
        if math.hypot(x + 6.0, y + 2.0) < 4.0 or abs(x) < 3.0:
            continue
        K.rock(SB, rng, x, y, _h(x, y), rng.uniform(0.3, 0.55), rk)
    K.cyl(B, (2.5, 2.5, 0.28), (1.0, 0.35, 0.0), 0.42, 5.0, K.noise("gr_driftwood", "#a8988a", "#988878", scale=2.0, rough=0.9), sides=10)
    # ---------------- 뒤 언덕 풀·덤불, 절벽 바위
    for _ in range(70):
        x, y = rng.uniform(-60.0, 60.0), rng.uniform(-60.0, -12.0)
        K.bush(SB, rng, x, y, _h(x, y), rng.uniform(1.2, 2.2), mats, tall=1.0)
    for _ in range(12):
        x, y = rng.uniform(-30.0, 30.0), rng.uniform(-20.0, -13.0)
        K.rock(SB, rng, x, y, _h(x, y), rng.uniform(1.6, 2.8), rk)
    n = 0
    while n < 14:
        x, y = rng.uniform(-16.0, 16.0), rng.uniform(-12.0, -6.0)
        if math.hypot(x + 6.0, y + 2.0) < 4.5:
            continue
        K.tuft(SB, rng, x, y, _h(x, y), rng.uniform(0.8, 1.1), mats)
        n += 1
    # 먼 바다 작은 바위섬 두 개
    K.lump(SB, (-60.0, 140.0, -3.0), 14.0, 9.0, 8.0, rk, rng, 12, 7, 0.15)
    K.lump(SB, (80.0, 190.0, -3.0), 18.0, 10.0, 10.0, rk, rng, 12, 7, 0.15)
    B.build()
    SB.build()
